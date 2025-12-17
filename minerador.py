import requests
import os
import time

# --- CONFIGURAÇÃO ---
PASTA_DESTINO = "data/biblioteca_bruta/dominio_publico"
os.makedirs(PASTA_DESTINO, exist_ok=True)

# O que você quer minerar hoje? (Pode adicionar mais)
TERMOS_DE_BUSCA = [
    "Christianity", "Theology", "Reformed", "Puritan", 
    "Martin Luther", "John Calvin", "Spurgeon", "John Wesley",
    "Saint Augustine", "Chesterton", "Bunyan"
]

# Idiomas: 'en' (Inglês - acervo gigante), 'pt' (Português - acervo menor)
IDIOMAS = ['en', 'pt'] 

def buscar_livros(termo):
    """Pergunta ao Gutendex quais livros existem sobre o tema"""
    print(f"\n🔍 Buscando ouro sobre: '{termo}'...")
    
    # API do Gutendex (Catálogo do Gutenberg)
    url = f"https://gutendex.com/books?search={termo}"
    
    try:
        response = requests.get(url, timeout=10)
        dados = response.json()
        livros = dados.get('results', [])
        print(f"   Encontrados {len(livros)} livros potenciais.")
        return livros
    except Exception as e:
        print(f"   Erro na busca: {e}")
        return []

def baixar_texto(url_texto, titulo, autor):
    """Baixa o arquivo de texto puro"""
    nome_arquivo = f"{autor} - {titulo}.txt".replace("/", "-").replace(":", "-")
    caminho = os.path.join(PASTA_DESTINO, nome_arquivo)
    
    if os.path.exists(caminho):
        print(f"   ⚡ Já temos: {nome_arquivo}")
        return

    try:
        r = requests.get(url_texto, timeout=30)
        if r.status_code == 200:
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(r.text)
            print(f"   ✅ Baixado: {nome_arquivo}")
        else:
            print(f"   ❌ Erro download: {titulo}")
    except Exception as e:
        print(f"   ❌ Falha download: {e}")

def minerar():
    total_baixados = 0
    
    for termo in TERMOS_DE_BUSCA:
        livros = buscar_livros(termo)
        
        for livro in livros:
            # Filtra idioma
            if not any(lang in livro['languages'] for lang in IDIOMAS):
                continue
            
            # Pega o link do texto puro (.txt)
            formatos = livro['formats']
            url_txt = formatos.get('text/plain; charset=utf-8') or formatos.get('text/plain')
            
            if url_txt:
                titulo = livro['title'][:50] # Encurta nome longo
                autor = livro['authors'][0]['name'] if livro['authors'] else "Desconhecido"
                
                baixar_texto(url_txt, titulo, autor)
                total_baixados += 1
                time.sleep(0.5) # Gentileza com o servidor
            else:
                pass # Ignora livros que não tem TXT fácil

    print(f"\n💎 MINERAÇÃO CONCLUÍDA! {total_baixados} livros novos na biblioteca.")

if __name__ == "__main__":
    minerar()