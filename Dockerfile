# Usa Python 3.11 Bookworm (Robustez Máxima)
FROM python:3.11-bookworm

WORKDIR /app

# 1. Instala dependências e GIT (Essencial agora)
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    libsqlite3-dev \
    libmagic-dev \
    && rm -rf /var/lib/apt/lists/*

# 2. Atualiza o PIP
RUN pip install --upgrade pip setuptools wheel

# 3. INSTALAÇÃO HÍBRIDA (A SOLUÇÃO)

# A) Instala as dependências que sabemos que funcionam
RUN pip install --no-cache-dir \
    google-generativeai \
    langchain \
    langchain-community \
    chromadb \
    tiktoken \
    fastapi \
    uvicorn \
    requests \
    httpx \
    python-dotenv \
    pydantic \
    streamlit \
    streamlit-extras \
    streamlit-pydantic \
    pypdf \
    pymupdf \
    python-docx \
    beautifulsoup4 \
    markdown \
    edge-tts \
    supabase \
    stripe \
    pandas \
    psutil \
    tqdm \
    sentence-transformers \
    loguru

# B) O PULO DO GATO: Instala o pacote problemático direto do GitHub
# Isso ignora o erro de "versão não encontrada" do PIP
RUN pip install --no-cache-dir git+https://github.com/langchain-ai/langchain-google.git#subdirectory=libs/genai

# 4. Configuração Final
COPY . .
ENV PYTHONPATH=/app

# Comando de Início
CMD ["sh", "-c", "uvicorn src.api.app_api:app --host 0.0.0.0 --port 8000 & streamlit run src/frontend/app_ui.py --server.port 8502 --server.address 0.0.0.0"]
