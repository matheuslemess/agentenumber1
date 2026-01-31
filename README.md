# 🤖 Assistente de Desenvolvimento COTIN

Bem-vindo ao **Assistente de Desenvolvimento COTIN**, uma ferramenta inteligente projetada para padronizar e agilizar o fluxo de trabalho de desenvolvimento. Este projeto utiliza agentes de IA (CrewAI + Gemini) para transformar anotações informais em documentação formal e commits padronizados.

## 🚀 Funcionalidades

- **Tradutor Técnico**: Converte anotações rápidas e informais em descrições de tarefas formais e bem estruturadas (padrão Pydantic).
- **Gerador de Commits**: Cria mensagens de commit semânticas e descrições de Pull Requests baseadas no padrão Conventional Commits e nas regras da sua base de conhecimento.
- **Pipeline Completo**: Executa o fluxo de ponta a ponta: Anotação -> Task Formal -> Commit & PR.
- **Interface Web (Streamlit)**: Uma UI moderna e amigável para interagir com os agentes.
- **CLI (Command Line Interface)**: Modo terminal para execução rápida.

## 🛠️ Instalação

Certifique-se de ter o Python 3.10+ instalado.

1.  **Clone o repositório** (se aplicável) ou navegue até a pasta do projeto.

2.  **Crie e ative um ambiente virtual**:

    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

3.  **Instale as dependências**:
    ```bash
    pip install -r requirements.txt
    ```

## ⚙️ Configuração

1.  Crie um arquivo `.env` na raiz do projeto (baseado no exemplo abaixo ou solicite a chave API).
2.  Adicione sua chave da API do Google Gemini:

    ```env
    GOOGLE_API_KEY=sua_chave_aqui
    ```

## 📖 Como Usar

### 🖥️ Interface Web (Recomendado)

Para uma experiência visual completa com histórico e feedback em tempo real:

```bash
streamlit run app.py
```

O navegador abrirá automaticamente em `http://localhost:8501`.

### 💻 Linha de Comando (CLI)

Para interagir via terminal:

```bash
python main.py
```

Siga as instruções do menu interativo.

### ✅ Rodando Testes

Para verificar se tudo está funcionando corretamente:

```bash
python tests/test_integration.py
```

## 📂 Estrutura do Projeto

- `core.py`: Lógica principal e configuração dos agentes CrewAI.
- `models.py`: Definições dos modelos de dados (Pydantic) para saídas estruturadas.
- `app.py`: Interface Web construída com Streamlit.
- `main.py`: Ponto de entrada para a CLI.
- `config/`: Arquivos YAML de configuração dos agentes e tasks.
- `knowledge/`: Base de conhecimento (PDFs) para os agentes.
- `history/`: Logs de tasks e commits gerados (Markdown).

## 📄 Licença

Este projeto é de uso interno para padronização de desenvolvimento.
