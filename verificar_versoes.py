import requests
import os
from dotenv import load_dotenv

# Carrega a chave do arquivo .env
load_dotenv(".env")

API_KEY = os.getenv("BIBLE_API_KEY")
BASE_URL = "https://4.dbt.io/api"

def listar_versoes_portugues():
    print("🕵️ Investigando suas Bíblias na API (DBP)...")
    
    if not API_KEY:
        print("❌ ERRO: Chave BIBLE_API_KEY não encontrada no arquivo .env")
        return

    url = f"{BASE_URL}/bibles"
    params = {
        "key": API_KEY,
        "v": 4,
        "language_code": "por", # 'por' = Português
        "limit": 100
    }
    
    try:
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            dados = response.json()
            lista = dados.get('data', [])
            
            print(f"\n✅ SUCESSO! Encontradas {len(lista)} Bíblias em Português:")
            print("=" * 60)
            print(f"{'ID (Abbr)':<15} | {'Nome da Bíblia'}")
            print("-" * 60)
            
            # Lista todas as bíblias encontradas
            ids_encontrados = []
            for biblia in lista:
                abbr = biblia.get('abbr', 'N/A')
                name = biblia.get('name', 'Sem Nome')
                print(f"{abbr:<15} | {name}")
                ids_encontrados.append(abbr)
                
            print("=" * 60)
            print("\n💡 DICA: Atualize seu arquivo 'src/core/bible_service.py' com estes IDs acima.")
            
        elif response.status_code == 401 or response.status_code == 403:
            print(f"❌ ERRO DE PERMISSÃO ({response.status_code}): Sua chave de API não é válida ou não tem acesso.")
        else:
            print(f"❌ Erro na API: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")

if __name__ == "__main__":
    listar_versoes_portugues()