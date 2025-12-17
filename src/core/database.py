import streamlit as st
from supabase import create_client, Client

# Inicializa a conexão pegando as chaves do secrets.toml
# O @st.cache_resource garante que conectamos só uma vez para não travar o app
@st.cache_resource
def init_connection():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

supabase: Client = init_connection()

# --- FUNÇÕES DE AUTENTICAÇÃO ---

def login_usuario(email, senha):
    try:
        response = supabase.auth.sign_in_with_password({"email": email, "password": senha})
        return response.user, None # Retorna (Usuario, Erro)
    except Exception as e:
        return None, str(e)

def criar_usuario(email, senha, nome_completo):
    try:
        # Cria usuário e já salva o nome nos metadados para a trigger funcionar
        response = supabase.auth.sign_up({
            "email": email, 
            "password": senha,
            "options": {
                "data": {"full_name": nome_completo}
            }
        })
        return response.user, None
    except Exception as e:
        return None, str(e)

def logout_usuario():
    supabase.auth.sign_out()

# --- FUNÇÕES DE DADOS (HISTÓRICO) ---

def salvar_geracao(user_id, tema, tipo, conteudo, bibliografia):
    """Salva o sermão gerado no banco de dados da nuvem"""
    try:
        data = {
            "user_id": user_id,
            "tema": tema,
            "tipo_conteudo": tipo,
            "conteudo_texto": conteudo,
            "bibliografia": bibliografia # O Supabase aceita JSON direto
        }
        supabase.table("historico_geracoes").insert(data).execute()
        return True
    except Exception as e:
        print(f"Erro ao salvar: {e}")
        return False

def buscar_historico(user_id):
    """Busca apenas os sermões deste usuário específico"""
    try:
        response = supabase.table("historico_geracoes")\
            .select("id, tema, created_at")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .execute()
        return response.data
    except Exception:
        return []

def buscar_conteudo_completo(id_sermao):
    """Recupera um sermão específico pelo ID"""
    try:
        response = supabase.table("historico_geracoes")\
            .select("*")\
            .eq("id", id_sermao)\
            .single()\
            .execute()
        return response.data
    except Exception:
        return None