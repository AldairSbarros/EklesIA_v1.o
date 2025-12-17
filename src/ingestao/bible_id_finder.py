import os
import sys
import requests
import logging
from dotenv import load_dotenv
from typing import List, Dict

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("BibleFinder")

# Carrega o .env da raiz do projeto
load_dotenv("/app/.env")

class BibleFinder:
    def __init__(self):
        self.api_key = os.getenv("BIBLE_API_KEY") 
        self.base_url = "https://4.dbt.io/api/"

        if not self.api_key:
            logger.error("❌ ERRO: BIBLE_API_KEY não configurada no arquivo .env.")
            sys.exit(1)
        
        logger.info("✅ Cliente DBP configurado.")

    def search_bibles(self, search_text: str):
        """Busca por versões usando o endpoint de busca da DBP v4."""
        
        # Endpoint explícito para busca: /bibles/search/{search_text}
        endpoint = f"bibles/search/{search_text}" 
        
        params = {
            "key": self.api_key,
            "v": 4,  # Versão 4 da API
        }
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json().get('data', [])
            
            print(f"\n========================================================")
            print(f"🔎 RESULTADOS DE BUSCA PARA: '{search_text.upper()}' ({len(data)} Versões)")
            print(f"========================================================")

            if not data:
                 print(f"Nenhum resultado encontrado para '{search_text}'.")
            
            for bible in data:
                # O endpoint de busca V4 retorna uma lista minimizada
                name = bible.get('name', '')
                iso = bible.get('language_id', 'N/A') # ISO no V4 de busca é language_id
                
                print(f"[{iso:<3}] ID: {bible.get('abbr'):<8} | {name}")

        except requests.exceptions.HTTPError as e:
            logger.error(f"❌ Erro HTTP (Código {response.status_code}): O endpoint pode estar incorreto ou a chave não tem permissão para esta rota V4.")
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro de Conexão: {e}")


if __name__ == "__main__":
    finder = BibleFinder()
    
    # BUSCAS PRIORITÁRIAS
    finder.search_bibles("grc")     # Grego
    finder.search_bibles("heb")     # Hebraico
    finder.search_bibles("latin")   # Latim
    finder.search_bibles("kjv")     # King James Version
