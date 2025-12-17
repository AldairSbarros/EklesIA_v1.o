import requests
import os
import time
import re

# --- CONFIGURAÇÕES ---
PASTA_DESTINO = "data/biblioteca_bruta/dominio_publico"
os.makedirs(PASTA_DESTINO, exist_ok=True)

# Lista de Tópicos/Estantes para baixar (Adicione ou remova conforme quiser)
TOPICOS_ALVO = [
    "Christianity", 
    "Theology", 
    "Religion", 
    "Christian Fiction", 
    "Reformed", 
    "Puritan",
    "Biblical",
    "Church History"
]

# Idiomas permitidos ('en' = Inglês, 'pt' = Português)
IDIOMAS = ['en', 'pt']

# LIMITE DE LIVROS POR TÓPICO (Para não encher seu HD de uma vez)
# Coloque 0 para baixar TUDO (Cuidado: são milhares de livros!)
LIMITE_POR_TOPICO = 50 

def limpar_nome(nome):
    """Remove caracteres proibidos para nomes de arquivo"""
    return re.sub(r'[\\/*?:"<>|]', "", nome)[:100]

def baixar_livro(url_txt, titulo, autor, id_livro):
    nome_arquivo = f"{id_livro} - {limpar_nome(autor)} - {limpar_nome(titulo)}.txt"
    caminho = os.path.join(PASTA_DESTINO, nome_arquivo)
    
    if os.path.exists(caminho):
        print(f"   ⚡ Já existe: {nome_arquivo}")
        return True

    try:
        r = requests.get(url_txt, timeout=60)
        if r.status_code == 200:
            # Verifica se é um texto válido do Gutenberg (evita HTML disfarçado)
            if "PROJECT GUTENBERG" in r.text[:1000] or len(r.text) > 1000:
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(r.text)
                print(f"   ✅ Baixado: {nome_arquivo}")
                return True
            else:
                print(f"   ⚠️ Conteúdo inválido/curto: {titulo}")
    except Exception as e:
        print(f"   ❌ Erro download: {e}")
    
    return False

def minerar_topico(topico):
    print(f"\n📚 INICIANDO ESTANTE: {topico.upper()}")
    url_api = f"https://gutendex.com/books?topic={topico}&sort=popular"
    
    baixados_no_topico = 0
    pagina = 1

    while url_api:
        if LIMITE_POR_TOPICO > 0 and baixados_no_topico >= LIMITE_POR_TOPICO:
            print(f"   🛑 Limite de {LIMITE_POR_TOPICO} livros atingido para '{topico}'.")
            break

        print(f"   ... Processando página {pagina} da API ...")
        
        try:
            r = requests.get(url_api, timeout=30)
            if r.status_code != 200:
                print("   ❌ Erro na API. Parando tópico.")
                break
                
            dados = r.json()
            livros = dados.get('results', [])
            
            if not livros:
                break # Acabou

            for livro in livros:
                # 1. Filtro de Idioma
                if not any(lang in livro['languages'] for lang in IDIOMAS):
                    continue
                
                # 2. Filtro de Formato (Só queremos Texto Puro)
                url_txt = livro['formats'].get('text/plain; charset=utf-8') or \
                          livro['formats'].get('text/plain') or \
                          livro['formats'].get('text/plain; charset=us-ascii')
                
                if url_txt:
                    titulo = livro['title']
                    autor = livro['authors'][0]['name'] if livro['authors'] else "Desconhecido"
                    id_livro = livro['id']
                    
                    sucesso = baixar_livro(url_txt, titulo, autor, id_livro)
                    if sucesso:
                        baixados_no_topico += 1
                        
                    # Pausa suave para não bloquear o IP
                    time.sleep(0.5) 
            
            # Pega o link da PRÓXIMA página (Paginação automática)
            url_api = dados.get('next')
            pagina += 1
            
        except Exception as e:
            print(f"   ❌ Erro crítico na mineração: {e}")
            break

if __name__ == "__main__":
    print("--- ⛏️ MINERADOR EKLESIA v3.0 (AUTOMÁTICO) ---")
    print(f"Salvando em: {PASTA_DESTINO}\n")
    
    total_geral = 0
    for topico in TOPICOS_ALVO:
        minerar_topico(topico)
    
    print("\n🏁 GARIMPO CONCLUÍDO! Rode o 'ingestor_v2.py' agora.")