# src/core/ingestor_turbo.py
import os
import time
import logging
from src.core.database import get_db_connection # ou sua conexão Chroma
# Importe sua lógica de ingestão atual aqui
# Exemplo fictício baseado no seu código:
from src.core.chat_service import EklesiaChat 

# Configura logs para arquivo (para você ler depois)
logging.basicConfig(
    filename='/app/data/logs/ingestao.log', 
    level=logging.INFO,
    format='%(asctime)s - %(message)s'
)

def processar_biblioteca():
    pasta = "/app/data/biblioteca_bruta"
    processados_dir = "/app/data/biblioteca_processada"
    os.makedirs(processados_dir, exist_ok=True)
    
    # Inicializa o sistema
    sistema = EklesiaChat() 
    
    arquivos = [f for f in os.listdir(pasta) if f.endswith('.pdf')]
    total = len(arquivos)
    
    logging.info(f"🚀 INICIANDO INGESTÃO DE {total} ARQUIVOS...")
    
    for i, arquivo in enumerate(arquivos):
        caminho_origem = os.path.join(pasta, arquivo)
        caminho_destino = os.path.join(processados_dir, arquivo)
        
        try:
            logging.info(f"[{i+1}/{total}] Lendo: {arquivo}")
            
            # --- AQUI VAI SUA LÓGICA DE INGESTÃO ---
            # sistema.vector_db.add_documents(...) 
            # ---------------------------------------
            
            # Mover para pasta de processados para não ler de novo
            os.rename(caminho_origem, caminho_destino)
            logging.info(f"✅ Sucesso: {arquivo}")
            
        except Exception as e:
            logging.error(f"❌ Erro em {arquivo}: {e}")
            
if __name__ == "__main__":
    processar_biblioteca()