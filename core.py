import os
import yaml
from datetime import datetime
from crewai import Agent, Task, Crew, Process, LLM
from pypdf import PdfReader
from dotenv import load_dotenv
from models import TaskOutput, CommitOutput

load_dotenv()

# Diretório para histórico
HISTORY_DIR = "history"

# Configuração da Knowledge Base
PDF_PATH = os.path.join("knowledge", "Documento de padronização de Branches, Commits e Pull Requests.pdf")

def read_pdf_content():
    """Lê o conteúdo textual do PDF de padrões."""
    if not os.path.exists(PDF_PATH):
        return "Arquivo de padrões não encontrado."
    
    try:
        reader = PdfReader(PDF_PATH)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Erro ao ler PDF: {str(e)}"

# Carrega conteúdo do PDF em memória na inicialização (Cache simples)
KNOWLEDGE_CONTENT = read_pdf_content()

def save_to_history(content: str, prefix: str = "output"):
    """Salva o conteúdo em um arquivo Markdown na pasta history."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{prefix}_{timestamp}.md"
    filepath = os.path.join(HISTORY_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath

def get_history_list() -> list:
    """Retorna lista de arquivos no histórico, ordenados por data (mais recente primeiro)."""
    if not os.path.exists(HISTORY_DIR):
        return []
    
    files = [f for f in os.listdir(HISTORY_DIR) if f.endswith('.md')]
    # Ordenar por data de modificação (reverse=True para mais recente primeiro)
    files.sort(key=lambda x: os.path.getmtime(os.path.join(HISTORY_DIR, x)), reverse=True)
    return files

def read_history_item(filename: str) -> str:
    """Lê o conteúdo de um item do histórico."""
    filepath = os.path.join(HISTORY_DIR, filename)
    if not os.path.exists(filepath):
        return "# Erro: Arquivo não encontrado."
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def update_knowledge_base(uploaded_file) -> str:
    """Atualiza o arquivo PDF da base de conhecimento, criando backup do anterior."""
    # Garante que o diretório knowledge existe
    knowledge_dir = os.path.dirname(PDF_PATH)
    os.makedirs(knowledge_dir, exist_ok=True)
    
    msg = ""
    
    # 1. Faz backup se já existir arquivo
    if os.path.exists(PDF_PATH):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}.pdf"
            backup_path = os.path.join(knowledge_dir, backup_name)
            
            # Renomeia (move) o arquivo atual para backup
            # Usando shutil.copy para garantir, depois sobrescrevemos
            import shutil
            shutil.copy2(PDF_PATH, backup_path)
            msg += f"Backup criado: {backup_name}. "
        except Exception as e:
            return f"Erro ao criar backup: {str(e)}"
    
    # 2. Salva o novo arquivo
    try:
        with open(PDF_PATH, "wb") as f:
            f.write(uploaded_file.getbuffer())
    except Exception as e:
        return f"Erro ao salvar novo arquivo: {str(e)}"
    
    # 3. Recarrega o conteúdo na memória
    global KNOWLEDGE_CONTENT
    KNOWLEDGE_CONTENT = read_pdf_content()
    
    return msg + "Base de conhecimento atualizada com sucesso!"

def load_yaml(file_path: str) -> dict:
    """Carrega configurações de um arquivo YAML."""
    with open(file_path, 'r', encoding='utf-8') as file:
        return yaml.safe_load(file)

def get_config_data():
    """Carrega todas as configurações necessárias."""
    return {
        'agents': load_yaml('config/agents.yaml'),
        'tasks': load_yaml('config/tasks.yaml')
    }

# Lista de modelos ordenados por preferência de fallback (maior quota primeiro para fallback)
GEMINI_MODELS = [
    "gemini-2.5-flash",       # Primary - balanced
    "gemini-2.5-flash-lite",  # Fallback 1 - high quota
]

# Modelo atual em uso (para tracking)
current_model_index = 0

def create_llm(model_name: str = None):
    """Cria e retorna a instância do LLM configurada."""
    global current_model_index
    model = model_name or GEMINI_MODELS[current_model_index]
    return LLM(
        model=model,
        api_key=os.getenv("GOOGLE_API_KEY"),
        base_url="https://generativelanguage.googleapis.com/v1",
    )

def get_current_model():
    """Retorna o nome do modelo atual."""
    return GEMINI_MODELS[current_model_index]

def switch_to_next_model():
    """Troca para o próximo modelo na lista de fallback. Retorna True se conseguiu, False se não há mais modelos."""
    global current_model_index
    if current_model_index < len(GEMINI_MODELS) - 1:
        current_model_index += 1
        return True
    return False

def reset_model():
    """Reseta para o modelo primário."""
    global current_model_index
    current_model_index = 0

def create_task_translator_crew(config, llm):
    """Cria a crew do Tradutor Técnico."""
    agent = Agent(
        role=config['agents']['task_architect']['role'].strip(),
        goal=config['agents']['task_architect']['goal'].strip(),
        backstory=config['agents']['task_architect']['backstory'].strip(),
        verbose=False,
        llm=llm
    )
    task = Task(
        description=config['tasks']['formulate_task']['description'].strip(),
        expected_output=config['tasks']['formulate_task']['expected_output'].strip(),
        output_pydantic=TaskOutput,
        agent=agent
    )
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=False)

def create_commit_generator_crew(config, llm):
    """Cria a crew do Gerador de Commits."""
    
    # Injetar conteúdo do PDF no backstory do agente
    base_backstory = config['agents']['commit_generator']['backstory'].strip()
    enhanced_backstory = f"{base_backstory}\n\n=== CONTEÚDO OFICIAL DA BASE DE CONHECIMENTO (PDF) ===\n{KNOWLEDGE_CONTENT}\n=================================================="
    
    agent = Agent(
        role=config['agents']['commit_generator']['role'].strip(),
        goal=config['agents']['commit_generator']['goal'].strip(),
        backstory=enhanced_backstory,
        verbose=False,
        llm=llm
    )
    task = Task(
        description=config['tasks']['generate_commit']['description'].strip(),
        expected_output=config['tasks']['generate_commit']['expected_output'].strip(),
        output_pydantic=CommitOutput,
        agent=agent
    )
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=False)

def create_reviewer_crew(config, llm, output_model):
    """Cria a crew do Revisor (QA)."""
    
    # Injetar conteúdo do PDF no backstory
    base_backstory = config['agents']['reviewer_agent']['backstory'].strip()
    enhanced_backstory = f"{base_backstory}\n\n=== REGRAS OFICIAIS ===\n{KNOWLEDGE_CONTENT}\n======================="
    
    agent = Agent(
        role=config['agents']['reviewer_agent']['role'].strip(),
        goal=config['agents']['reviewer_agent']['goal'].strip(),
        backstory=enhanced_backstory,
        verbose=False,
        llm=llm
    )
    
    task_def = config['tasks']['review_content']
    task = Task(
        description=task_def['description'].strip(),
        expected_output=task_def['expected_output'].strip(),
        output_pydantic=output_model,
        agent=agent
    )
    
    return Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=False)
