import os
import logging
import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
import ast

# Configuração de Log
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("EklesiaChat")

class EklesiaChat:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.error("❌ ERRO: Chave de API não encontrada.")
            return

        genai.configure(api_key=self.api_key)

        # --- 1. CÉREBRO (ATUALIZADO PARA A GERAÇÃO 2.5) ---
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="models/gemini-2.5-flash", # <--- AQUI ESTÁ A MÁGICA!
                google_api_key=self.api_key,
                temperature=0.7,
                convert_system_message_to_human=True
            )
            logger.info("✅ Cérebro EklesIA Conectado (Gemini 2.5 Flash)!")
        except Exception as e:
            logger.error(f"Erro ao iniciar EklesIA: {e}")
            self.llm = None

        # --- 2. MEMÓRIA (RAG) ---
        try:
            # Mantivemos o embedding antigo por enquanto para não quebrar o banco já existente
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
                logger.warning("⚠️ Biblioteca vazia. O EklesIA usará apenas conhecimento bíblico.")
                self.vector_db = None
        except Exception as e:
            logger.error(f"❌ Erro ao conectar Biblioteca: {e}")
            self.vector_db = None

    def gerar_conteudo_complexo(self, tema: str, tipo: str = "estudo", subtema: str = None, personalidade: str = "neutro"):
        if not self.llm:
            return {"resposta": "⚠️ Erro: EklesIA desconectado.", "texto": "Erro", "fontes_rag": []}

        fontes_utilizadas = []
        contexto_rag = ""

        # Busca na Biblioteca
        if self.vector_db:
            try:
                docs = self.vector_db.similarity_search(tema, k=4)
                
                # Formata contexto com citação clara da fonte
                trechos = []
                for d in docs:
                    fonte = d.metadata.get("source", "Desconhecido")
                    # Limpa o nome do arquivo para ficar bonito
                    nome_livro = os.path.basename(fonte).replace(".pdf", "").replace(".txt", "").replace("_", " ")
                    fontes_utilizadas.append(nome_livro)
                    trechos.append(f"--- FONTE: {nome_livro} ---\n{d.page_content}\n")
                
                contexto_rag = "\n".join(trechos)
                fontes_utilizadas = list(set(fontes_utilizadas)) # Remove duplicatas visualmente

            except Exception as e:
                logger.error(f"⚠️ Erro na busca: {e}")

        # --- PROMPT ---
        prompt_final = f"""
        Você é o **EklesIA**, um assistente teológico especializado no perfil doutrinário **{personalidade.upper()}**.

        TEMA CENTRAL: {tema}
        FOCO HOMILÉTICO/EXEGÉTICO: {subtema if subtema else 'Análise Doutrinária Fundamental'}

        ACERVO DA BIBLIOTECA (Baseie-se nisto prioritariamente):
        {contexto_rag}

        INSTRUÇÕES:
        1. **Título Formal:** Inicie com H1 ou H2.
        2. **Exegese:** Analise termos originais (Grego/Hebraico).
        3. **Identidade:** Mantenha a linha teológica **{personalidade.upper()}**.
        4. **Citações:** - Bíblia: (Livro Cap:Verso).
           - Biblioteca: Se usar o Acervo acima, cite explicitamente "Segundo [Nome do Livro]...".
        5. **Estrutura:** Markdown completo para leitura agradável.

        TAREFA: Gere um estudo profundo sobre o tema.
        """

        try:
            resultado = self.llm.invoke(prompt_final)

            # --- LIMPEZA ---
            texto_limpo = str(getattr(resultado, 'content', resultado))
            if texto_limpo.strip().startswith("[") and "type" in texto_limpo:
                try:
                    dados = ast.literal_eval(texto_limpo)
                    if isinstance(dados, list) and dados and 'text' in dados[0]:
                        texto_limpo = dados[0]['text']
                except: pass

            return {
                "resposta": texto_limpo,
                "texto": texto_limpo,
                "fontes_rag": fontes_utilizadas
            }

        except Exception as e:
            logger.error(f"Erro na geração: {e}")
            return {
                "resposta": f"⚠️ Erro técnico: {str(e)}",
                "texto": "Erro",
                "fontes_rag": []
            }
