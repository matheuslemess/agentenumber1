# 🤖 Assistente de Desenvolvimento

Bem-vindo ao **Assistente de Desenvolvimento**, uma ferramenta inteligente projetada para padronizar e agilizar o fluxo de trabalho de desenvolvimento. Este projeto utiliza agentes de IA (CrewAI + Gemini) para transformar anotações informais em documentação formal e commits padronizados.

## 🚀 Funcionalidades

- **Tradutor Técnico**: Converte anotações rápidas e informais em descrições de tarefas formais e bem estruturadas.
- **Gerador de Commits**: Cria mensagens de commit semânticas e descrições de Pull Requests no padrão Conventional Commits.
- **Pipeline Completo**: Executa o fluxo de ponta a ponta: Anotação → Task Formal → Commit & PR.
- **Agente Revisor** _(opcional)_: Valida e refina o output de cada agente antes de exibir o resultado final.
- **Fallback automático de modelos**: Em caso de quota esgotada, troca automaticamente para o modelo de backup e aguarda a liberação.
- **Duas interfaces disponíveis**: CLI no terminal ou UI visual no navegador (Streamlit) — escolhida ao iniciar.

## 🛠️ Instalação

Certifique-se de ter o Python 3.10+ instalado.

1. **Clone o repositório** ou navegue até a pasta do projeto.

2. **Crie e ative um ambiente virtual**:

   ```bash
   python -m venv .venv
   # Windows CMD
   .venv\Scripts\activate
   # Git Bash / Linux / Mac
   source .venv/Scripts/activate
   ```

3. **Instale as dependências**:

   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuração

1. Crie um arquivo `.env` na raiz do projeto.
2. Adicione sua chave da API do Google Gemini:

   ```env
   GOOGLE_API_KEY=sua_chave_aqui
   ```

## 📖 Como Usar

### ▶️ Iniciando (recomendado)

Use os scripts de atalho — eles ativam o ambiente virtual automaticamente e perguntam qual interface abrir:

```bash
# Git Bash
bash start.sh

# Windows CMD
start.bat
```

Ao iniciar, aparece o menu de escolha:

```
  1  Terminal (CLI)        — roda direto no CMD
  2  Navegador (Streamlit) — abre interface visual no browser
  0  Sair
```

### 💻 CLI — Linha de Comando

Execução direta no terminal (com venv ativo):

```bash
python run.py
```

> **Dica de input multi-linha:** nos campos de anotação, você pode colar textos com múltiplas linhas normalmente. Pressione **Enter duas vezes** (linha em branco) para confirmar a entrada.

### 🖥️ Streamlit (Interface Web)

Para abrir diretamente no browser:

```bash
streamlit run app.py
```

O navegador abrirá em `http://localhost:8501`.

### ✅ Rodando Testes

```bash
python tests/test_integration.py
```

## 📂 Estrutura do Projeto

| Arquivo / Pasta | Descrição                                                            |
| --------------- | -------------------------------------------------------------------- |
| `run.py`        | **Ponto de entrada principal** — menu para escolher CLI ou Streamlit |
| `start.bat`     | Atalho Windows CMD: ativa o `.venv` e chama `run.py`                 |
| `start.sh`      | Atalho Git Bash: ativa o `.venv` e chama `run.py`                    |
| `main.py`       | Lógica completa da CLI interativa                                    |
| `app.py`        | Interface Web (Streamlit)                                            |
| `core.py`       | Lógica dos agentes CrewAI, fallback de modelos e utilitários         |
| `models.py`     | Modelos de dados Pydantic para saídas estruturadas                   |
| `config/`       | Arquivos YAML de configuração dos agentes e tasks                    |

## 📄 Licença

Este projeto é de uso interno para padronização de desenvolvimento.
