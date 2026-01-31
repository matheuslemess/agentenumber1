FROM python:3.10-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    software-properties-common \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copiar arquivos de dependência
COPY requirements.txt .

# Instalar dependências Python
RUN pip3 install -r requirements.txt

# Copiar código fonte
COPY . .

# Expor porta do Streamlit
EXPOSE 8501

# Checagem de saúde
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Comando de entrada
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
