import os
import yaml
from datetime import datetime
from crewai import Agent, Task, Crew, Process, LLM

from dotenv import load_dotenv
from models import TaskOutput, CommitOutput

load_dotenv()

# Diretório para histórico
HISTORY_DIR = "history"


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
    
    backstory = config['agents']['commit_generator']['backstory'].strip()
    
    agent = Agent(
        role=config['agents']['commit_generator']['role'].strip(),
        goal=config['agents']['commit_generator']['goal'].strip(),
        backstory=backstory,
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
    
    backstory = config['agents']['reviewer_agent']['backstory'].strip()
    
    agent = Agent(
        role=config['agents']['reviewer_agent']['role'].strip(),
        goal=config['agents']['reviewer_agent']['goal'].strip(),
        backstory=backstory,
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
