import os
import sys
import sqlite3
import hashlib
import logging
import gc
import signal
from datetime import datetime
from pathlib import Path

# Bibliotecas de IA
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm
from dotenv import load_dotenv

# Leitor Seguro
from pypdf import PdfReader
import docx
from bs4 import BeautifulSoup

# --- CONFIGURAÇÕES ---
load_dotenv()
DATA_DIR = "/app/data"
LOG_DIR = os.path.join(DATA_DIR, 'logs')
LOG_FILE_PATH = os.path.join(LOG_DIR, "ingestao.log")
Path(LOG_DIR).mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler(LOG_FILE_PATH), logging.StreamHandler()]
)
logger = logging.getLogger("IngestorV7_FastResume")

PASTA_ARQUIVOS = os.getenv("PASTA_ARQUIVOS", os.path.join(DATA_DIR, "biblioteca_bruta"))
PASTA_DB_VETORIAL = os.getenv("PASTA_DB_VETORIAL", os.path.join(DATA_DIR, "banco_vetorial"))
DB_CONTROLE = os.path.join(DATA_DIR, "ingestao_controle.db")

# AJUSTE CRÍTICO: 500MB e 1 HORA (3600s)
MAX_FILE_SIZE_MB = 500
TIMEOUT_SECONDS = 3600

def timeout_handler(signum, frame):
    raise TimeoutError("Tempo limite excedido")

class EklesiaIngestor:
    def __init__(self):
        self.setup_sqlite()
        self.setup_chroma()
        self.splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)

    def setup_sqlite(self):
        Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(DB_CONTROLE)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS arquivos (
                caminho TEXT PRIMARY KEY,
                hash TEXT,
                status TEXT,
                data_processamento TIMESTAMP
            )
        ''')
        self.conn.commit()

    def setup_chroma(self):
        logger.info("🧠 Carregando IA...")
        # device='cpu' força o uso de CPU para evitar erros de memória em VPS pequena
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
        self.chroma_client = chromadb.PersistentClient(path=PASTA_DB_VETORIAL)
        self.collection = self.chroma_client.get_or_create_collection(name="biblioteca_teologica")

    # --- OTIMIZAÇÃO: Verifica apenas pelo caminho antes de ler o arquivo ---
    def caminho_ja_registrado(self, caminho):
        try:
            self.cursor.execute('SELECT 1 FROM arquivos WHERE caminho = ? AND status = "sucesso"', (str(caminho),))
            return self.cursor.fetchone() is not None
        except: return False

    def registrar_sucesso(self, caminho, file_hash):
        try:
            self.cursor.execute('INSERT OR REPLACE INTO arquivos VALUES (?, ?, ?, ?)',
                                (str(caminho), file_hash, 'sucesso', datetime.now()))
            self.conn.commit()
        except Exception as e:
            logger.error(f"Erro SQL: {e}")

    def gerar_hash_arquivo(self, caminho):
        hash_md5 = hashlib.md5()
        with open(caminho, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def processar_pdf_em_lotes(self, caminho, file_hash):
        reader = PdfReader(caminho)
        total_paginas = len(reader.pages)
        buffer_texto = ""
        paginas_por_lote = 10

        chunks_processados = 0

        for i, page in enumerate(reader.pages):
            texto_pag = page.extract_text()
            if texto_pag: buffer_texto += texto_pag + "\n"

            if (i + 1) % paginas_por_lote == 0 or (i + 1) == total_paginas:
                if not buffer_texto.strip(): continue

                chunks = self.splitter.split_text(buffer_texto)
                if chunks:
                    embeddings = self.embedding_model.encode(chunks).tolist()
                    ids = [f"{file_hash}_{i}_{k}" for k in range(len(chunks))]
                    metadatas = [{"caminho": str(caminho), "nome": os.path.basename(caminho), "pag_aprox": i} for _ in chunks]

                    self.collection.add(documents=chunks, embeddings=embeddings, metadatas=metadatas, ids=ids)
                    chunks_processados += len(chunks)

                buffer_texto = ""
                gc.collect()

        return chunks_processados > 0

    def processar_arquivo_generico(self, caminho, file_hash):
        texto = ""
        ext = os.path.splitext(caminho)[1].lower()

        if ext == '.docx':
            doc = docx.Document(caminho)
            texto = "\n".join([p.text for p in doc.paragraphs])
        elif ext in ['.html', '.htm']:
            with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
                texto = BeautifulSoup(f, 'html.parser').get_text(separator='\n')
        elif ext in ['.txt', '.md']:
            with open(caminho, 'r', encoding='utf-8', errors='ignore') as f:
                texto = f.read()

        if not texto.strip(): return False

        chunks = self.splitter.split_text(texto)
        if not chunks: return False

        batch_size = 50
        for i in range(0, len(chunks), batch_size):
            lote = chunks[i:i + batch_size]
            embeddings = self.embedding_model.encode(lote).tolist()
            ids = [f"{file_hash}_{i+k}" for k in range(len(lote))]
            metadatas = [{"caminho": str(caminho), "nome": os.path.basename(caminho)} for _ in lote]
            self.collection.add(documents=lote, embeddings=embeddings, metadatas=metadatas, ids=ids)

        return True

    def rodar(self):
        arquivos = []
        print(f"📂 Mapeando arquivos em: {PASTA_ARQUIVOS}")

        extensoes = ('.pdf', '.docx', '.txt', '.html', '.htm', '.md')

        for r, _, f in os.walk(PASTA_ARQUIVOS):
            for file in f:
                if file.lower().endswith(extensoes):
                    arquivos.append(os.path.join(r, file))

        print(f"📋 Total encontrado: {len(arquivos)}")
        if not arquivos: return

        # Barra de progresso
        pbar = tqdm(arquivos)
        
        for arq in pbar:
            nome = os.path.basename(arq)
            
            # --- OTIMIZAÇÃO: Verifica SQLite ANTES de qualquer leitura pesada ---
            if self.caminho_ja_registrado(arq):
                pbar.set_description(f"⏩ Pulando: {nome[:15]}")
                continue
            
            pbar.set_description(f"🧠 Lendo: {nome[:15]}")

            tamanho = os.path.getsize(arq) / (1024*1024)
            if tamanho > MAX_FILE_SIZE_MB:
                logger.warning(f"⏩ Arquivo muito grande: {nome} ({tamanho:.1f}MB)")
                continue

            # Agora sim calculamos o hash, pois sabemos que vamos processar
            try:
                file_hash = self.gerar_hash_arquivo(arq)
            except Exception as e:
                logger.error(f"Erro ao ler arquivo {nome}: {e}")
                continue

            # Inicia monitor de timeout
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(TIMEOUT_SECONDS)

            try:
                if arq.lower().endswith('.pdf'):
                    ok = self.processar_pdf_em_lotes(arq, file_hash)
                else:
                    ok = self.processar_arquivo_generico(arq, file_hash)

                if ok:
                    self.registrar_sucesso(arq, file_hash)
                else:
                    # Registra erro mas não trava o processo
                    logger.warning(f"⚠️ Vazio/OCR necessário: {nome}")

            except TimeoutError:
                logger.error(f"⏰ Timeout em {nome}")
            except Exception as e:
                logger.error(f"❌ Erro em {nome}: {e}")
            finally:
                signal.alarm(0)
                gc.collect()

if __name__ == "__main__":
    EklesiaIngestor().rodar()
