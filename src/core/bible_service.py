# import os
# import requests
# import logging
# from dotenv import load_dotenv
from googletrans import Translator

# load_dotenv("../../.env")
# logger = logging.getLogger("EklesiaBible")

# class BibleService:
#     def __init__(self):
#         self.api_url = os.getenv("BIBLE_API_URL", "https://4.dbt.io/api")
#         self.api_key = os.getenv("BIBLE_API_KEY")
        
#         # --- LISTA COMPLETA DAS 13 VERSÕES LIBERADAS ---
#         # Mapeamos todos os IDs que o seu script 'verificar_versoes.py' encontrou.
#         self.versions = {
#             "PORARA": "ARA (Almeida Revista e Atualizada)",
#             "PORARC": "ARC (Almeida Revista e Corrigida)",
#             "PORACF": "ACF (Almeida Corrigida Fiel)",
#             "PORBBS": "NAA (Nova Almeida Atualizada)",
#             "PORTHF": "NVT (Nova Versão Transformadora)",
#             "PORNLH": "NTLH (Nova Tradução na Linguagem de Hoje)",
#             "PORTLH": "NTLH (Nova Tradução - Edição SBB)", # Variação da NTLH
#             "PORWTC": "VFL (Versão Fácil de Ler)",
#             "PORJFA": "JFA (João Ferreira de Almeida Antiga)",
#             "PORFAA": "AA (Almeida Atualizada)",
#             "PORB09": "BPT (A Bíblia Para Todos)",
#             "PORALM": "Sertanejo (Bíblia de Taipa)", # Versão cultural interessante
#             "PORCOV": "Covenant (Versão da Aliança)"
#         }

#     def buscar_referencias(self, termo):
#         """Busca versículos contendo o termo em todas as 13 versões disponíveis"""
#         resultados = {}
        
#         if not self.api_key:
#             logger.error("❌ SEM CHAVE DE API DA BÍBLIA")
#             return {}

        self.translator = Translator()
        # Mapas de versões por idioma (exemplo, pode ser expandido)
        self.versions_by_lang = {
            "pt": {
                "PORARA": "ARA (Almeida Revista e Atualizada)",
                "PORARC": "ARC (Almeida Revista e Corrigida)",
                "PORACF": "ACF (Almeida Corrigida Fiel)",
                "PORBBS": "NAA (Nova Almeida Atualizada)",
                "PORTHF": "NVT (Nova Versão Transformadora)",
                "PORNLH": "NTLH (Nova Tradução na Linguagem de Hoje)",
                "PORTLH": "NTLH (Nova Tradução - Edição SBB)",
                "PORWTC": "VFL (Versão Fácil de Ler)",
                "PORJFA": "JFA (João Ferreira de Almeida Antiga)",
                "PORFAA": "AA (Almeida Atualizada)",
                "PORB09": "BPT (A Bíblia Para Todos)",
                "PORALM": "Sertanejo (Bíblia de Taipa)",
                "PORCOV": "Covenant (Versão da Aliança)"
            },
            "en": {
                "ENGESV": "ESV (English Standard Version)",
                "ENGKJV": "KJV (King James Version)",
                "ENGNIV": "NIV (New International Version)"
            },
            "es": {
                "SPA-RVR1960": "RVR1960 (Reina-Valera 1960)",
                "SPA-SEV": "SEV (Sagradas Escrituras 1569)"
            },
            "fr": {
                "FREBDS": "BDS (Bible du Semeur)",
                "FRELSG": "LSG (Louis Segond)"
            },
            "la": {
                "VUL": "Vulgata Latina (VUL)"
            },
            "gr": {
                "GRKWH": "Westcott-Hort Greek New Testament"
            },
            "he": {
                "HEB": "Biblia Hebraica Stuttgartensia"
            }
        }
                
#                 # Timeout curto (2s) por requisição para não demorar muito, já que são 13 chamadas
#                 response = requests.get(url, params=params, timeout=2)
                
#                 if response.status_code == 200:
#                     data = response.json()
#                     versiculos_encontrados = []
                    
#                     # Tratamento flexível do JSON da DBP
#                     lista_raw = data.get('verses', {}).get('data', []) or data.get('data', [])

#                     for item in lista_raw:
#                         livro = item.get('book_name') or item.get('book_id')
#                         cap = item.get('chapter')
#                         verso = item.get('verse_start')
#                         texto = item.get('verse_text', '').strip()
                        
#                         # Limpa quebras de linha
#                         texto = texto.replace('\r', '').replace('\n', ' ')
                        
#                         if texto:
#                             versiculos_encontrados.append(f"📖 {livro} {cap}:{verso} - \"{texto}\"")
                    
#                     if versiculos_encontrados:
#                         resultados[nome_versao] = versiculos_encontrados
                        
#             except Exception:
#                 # Se uma versão falhar ou demorar, pula para a próxima sem travar o sistema
#                 continue 
        
#         # return resultados

# --- NOVA VERSÃO HÍBRIDA: LangChain + BibleService + Prompt Avançado ---
import os
import logging
import ast
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from src.core.prompts import get_system_prompt
from src.core.bible_service import BibleService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("EklesiaChat")

class EklesiaChat:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.error("❌ ERRO: Chave de API não encontrada.")
            self.llm = None
            self.vector_db = None
            self.bible = BibleService()
            return

        # Inicializa LLM (LangChain Gemini)
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="models/gemini-flash-latest",
                google_api_key=self.api_key,
                temperature=0.7,
                convert_system_message_to_human=True
            )
            logger.info("✅ Gemini (LangChain) conectado!")
        except Exception as e:
            logger.error(f"Erro ao iniciar LLM: {e}")
            self.llm = None

        # Inicializa RAG (Chroma)
        try:
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",
                google_api_key=self.api_key
            )
            persist_directory = "./data/banco_vetorial"
            if os.path.exists(persist_directory) and os.listdir(persist_directory):
                self.vector_db = Chroma(
                    persist_directory=persist_directory,
                    embedding_function=self.embeddings
                )
                logger.info(f"✅ Biblioteca EklesIA Conectada em {persist_directory}")
            else:
                logger.warning("⚠️ Biblioteca vetorial não encontrada ou vazia. O RAG não funcionará.")
                self.vector_db = None
        except Exception as e:
            logger.error(f"❌ Erro ao conectar Biblioteca: {e}")
            self.vector_db = None

        self.bible = BibleService()

    def gerar_conteudo_complexo(self, tema: str, tipo: str = "estudo", subtema: str = None, personalidade: str = "neutro"):
        if not self.llm:
            return {"texto": "⚠️ Erro: IA não inicializada. Verifique a API Key.", "fontes_rag": [], "fontes_biblia": []}

        fontes_utilizadas = []
        contexto_rag = ""

        # Busca na Biblioteca (RAG)
        if self.vector_db:
            try:
                docs = self.vector_db.similarity_search(tema, k=4)
                contexto_rag = "\n\n".join([d.page_content[:600] for d in docs])
                fontes_utilizadas = list(set([d.metadata.get("source", "Desconhecido") for d in docs]))
            except Exception as e:
                logger.error(f"⚠️ Erro na busca RAG: {e}")

        # Busca Bíblia
        texto_biblico_formatado = self.bible.buscar_referencias(tema)

        # PROMPT AVANÇADO: EXEGESE, ABNT, IDENTIDADE
        prompt_final = f"""
Você é o **EklesIA**, um assistente teológico especializado no perfil doutrinário **{personalidade.upper()}**.

TEMA CENTRAL: {tema}
FOCO HOMILÉTICO/EXEGÉTICO: {subtema if subtema else 'Análise Doutrinária Fundamental'}

ACERVO DA BIBLIOTECA (Baseie-se neste contexto para profundidade, se relevante):
{contexto_rag}

REFERÊNCIAS BÍBLICAS:
{texto_biblico_formatado}

INSTRUÇÕES DE FORMATO E PESQUISA:
1. **Comece imediatamente** com um título formal (H1 ou H2) e o nome do EklesIA. Não use saudações genéricas como 'Saudações'.
2. **Use Exegese Profunda:** Sempre que possível, cite e analise termos-chave nos idiomas originais (Grego, Hebraico) para enriquecer a explicação. Use a transliteração e o termo original (Exemplo: A palavra 'poder' (**Dynamis** - δύναμις)).
3. **Fidelidade Doutrinária:** Mantenha a resposta 100% alinhada com a linha teológica **{personalidade.upper()}**.
4. **Citação Bíblica (ABNT/Teológica):** Cite a Escritura em bloco (com recuo de parágrafo no Markdown) ou em itálico, e coloque a referência completa entre parênteses ao final (ex: (João 3:16, NVI)).
5. **Estrutura:** Use tópicos (I, II, A, B) e Markdown (Bold, Itálico) para um sermão/artigo pronto para uso.

⚠️ REGRA DE OURO PARA EVITAR BLOQUEIO DE COPYRIGHT:
Não recite poemas longos, letras de músicas inteiras ou trechos extensos de livros modernos palavra por palavra.
Se precisar citar, faça paráfrases ou citações curtas e analise o conteúdo.
Use sua própria voz teológica baseada nas fontes acima.

TAREFA: Gere um {tipo} sobre o tema, com profundidade exegética.

RESPOSTA:
"""

        try:
            resultado = self.llm.invoke(prompt_final)
            texto_limpo = str(getattr(resultado, 'content', resultado))

            # Limpeza de lista de objetos (caso Gemini retorne JSON)
            if texto_limpo.strip().startswith("[") and "type" in texto_limpo:
                try:
                    dados = ast.literal_eval(texto_limpo)
                    if isinstance(dados, list) and dados and 'text' in dados[0]:
                        texto_limpo = dados[0]['text']
                except:
                    pass

            # Filtro de bloqueio de copyright (heurístico)
            if "direitos autorais" in texto_limpo.lower() or "bloqueado" in texto_limpo.lower():
                return {
                    "texto": (
                        "⚠️ **CONTEÚDO BLOQUEADO PELA IA** ⚠️\n\n"
                        "O sistema detectou uma tentativa de recitação de material protegido por direitos autorais "
                        "(provavelmente uma letra de música famosa ou trecho longo de livro moderno).\n\n"
                        "**Dica:** Tente mudar o tema para algo mais conceitual ou peça uma 'análise' em vez do texto em si."
                    ),
                    "fontes_rag": fontes_utilizadas,
                    "fontes_biblia": ["Bloqueado"]
                }

            return {
                "texto": texto_limpo,
                "fontes_rag": fontes_utilizadas,
                "fontes_biblia": ["Bíblia Sagrada"]
            }

        except Exception as e:
            logger.error(f"Erro na geração: {e}")
            return {
                "texto": f"⚠️ Erro técnico: {str(e)}",
                "fontes_rag": [],
                "fontes_biblia": []
            }