import sys
import os
import chromadb
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

# Carrega config
load_dotenv("../../.env")
PASTA_DB_VETORIAL = os.getenv("PASTA_DB_VETORIAL", "/app/data/banco_vetorial")

def testar_busca():
    print("🧠 Carregando Cérebro (ChromaDB + Model)...")
    try:
        # Conecta no mesmo banco que o ingestor criou
        client = chromadb.PersistentClient(path=PASTA_DB_VETORIAL)
        collection = client.get_collection("biblioteca_teologica")
        model = SentenceTransformer('all-MiniLM-L6-v2')
    except Exception as e:
        print(f"❌ Erro ao abrir o banco: {e}")
        return

    # Loop de perguntas
    print("\n" + "="*50)
    print("🤖 TESTE DE RAG - EKLESIA V2.0")
    print("="*50)
    print(f"📚 Documentos indexados: {collection.count()} chunks")
    
    while True:
        pergunta = input("\n❓ Faça uma pergunta (ou 'sair'): ")
        if pergunta.lower() in ['sair', 'exit']:
            break

        # 1. Converte pergunta em números
        query_emb = model.encode([pergunta]).tolist()

        # 2. Busca no banco
        results = collection.query(
            query_embeddings=query_emb,
            n_results=3 # Traz os 3 melhores trechos
        )

        # 3. Mostra o que achou
        print("\n🔎 O QUE EU ENCONTREI NA SUA BIBLIOTECA:")
        if not results['documents'][0]:
            print("   (Nada relevante encontrado)")
        
        for i, doc in enumerate(results['documents'][0]):
            meta = results['metadatas'][0][i]
            score = results['distances'][0][i] # Menor é melhor em distância cosseno
            print(f"\n📄 [Fonte: {meta.get('nome')}] (Distância: {score:.4f})")
            print(f"   \"{doc[:200]}...\"") # Mostra só o começo do texto

if __name__ == "__main__":
    testar_busca()