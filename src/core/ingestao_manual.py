import os
import sys
# Garante que o Python ache as pastas
sys.path.append('/app')

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
# Tenta importar seu banco vetorial. Se der erro no nome, me avise.
try:
    from src.core.database import get_vector_store # Ajuste conforme seu código real
except ImportError:
    print("ERRO: Não achei 'get_vector_store' em src.core.database")
    sys.exit(1)

def ingerir_pasta():
    pasta = "/app/data/biblioteca_bruta"
    db = get_vector_store() # Conecta no ChromaDB
    
    arquivos = [f for f in os.listdir(pasta) if f.endswith('.pdf')]
    total = len(arquivos)
    print(f"🚀 INICIANDO LEITURA DE {total} LIVROS...")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    
    for i, arquivo in enumerate(arquivos):
        caminho = os.path.join(pasta, arquivo)
        try:
            print(f"[{i+1}/{total}] Lendo: {arquivo}")
            loader = PyPDFLoader(caminho)
            docs = loader.load_and_split(text_splitter)
            
            # Adiciona ao banco
            db.add_documents(docs)
            print(f"   ✅ Processado ({len(docs)} fragmentos)")
            
            # Opcional: Mover para pasta 'processados' para não ler de novo
            # os.rename(caminho, caminho.replace("biblioteca_bruta", "biblioteca_processada"))
            
        except Exception as e:
            print(f"   ❌ Erro em {arquivo}: {e}")

if __name__ == "__main__":
    ingerir_pasta()
