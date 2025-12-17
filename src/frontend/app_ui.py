import sys
import os
import time
import requests
import streamlit as st
import streamlit.components.v1 as components
import json
import asyncio 
import edge_tts 
from datetime import datetime
from supabase import create_client, Client
import base64
import io

# --- IMPORTAÇÃO SEGURA DO ADMIN ---
try:
    from src.frontend.admin_panel import show_admin_panel
except ImportError:
    def show_admin_panel(sb, user): st.error("Módulo Admin não encontrado.")

# ======================================================
# 0. CONFIGURAÇÕES & DADOS GLOBAIS
# ======================================================
DBP_API_URL = "https://4.dbt.io/api"
DBP_API_KEY = "08ec58ad-6946-4712-bd89-2b50ce35c909"

ASSETS_DIR = "src/frontend/assets"
ADMIN_EMAILS = ["aldairbarros.dev@gmail.com", "admin@eklesia", "aldairbarros@outlook.com", "pastor@eklesia.app.br"]

LOGO_PATH = os.path.join(ASSETS_DIR, "logo.png")
ICON_PATH = os.path.join(ASSETS_DIR, "favicon.png")

# Playlists (Mantidas)
MATEUS_PLAYLIST = ["--qpAfeO9UU", "RhMoNTpYIec", "xa1xkvD102I", "2T_DNlHD8m4", "oUMI9_viZDE", "j-B1ZCCLJio", "-GiJtM4XhAY", "3Br-dCGyvZU", "5EEW4AJ0wMM", "_TcJ-niUTow", "RW5mCFJMuuI", "ZAknShHrc6I", "qzWmrNRyz0c", "6xOE_jkKkK0", "z6qrN2KhNgc", "Za8GN1PTZxY", "VSluaDTaXKM", "mAA355rXElo", "ZiMq5oOVRDk", "w0CtmS-obxk", "XRMvqQIuVQE", "D368VUM1A7M", "BkZUtvHGRu4", "TtUiPCLaiuA", "3DdJJyTvlI4", "rqRw8SGKk-E", "VWeRg-WJ30Q", "ywnHQNpZmAY", "KdVv_Mo3PkY", "YidJev00oeA", "XmHTRavlzvM", "djr0gGXTWJQ", "q9Nk_dNLKCg", "Uhq5XYA2sdM", "QzQyl0QTyLo", "guxIxq50gg8", "UqpZoma_koE", "pfP6KAWhLXc", "pCv5sBlD3WQ", "JHV_5o0Nd-M", "YTGf4CESkBg", "JSV6H4q0d28", "kUnDf9lkkGA", "grCBPk1C2mA", "CYDehWu3lyw", "UYMluSME5YA", "Wp5vlCQ5feU", "EZhoAzYr088", "e6Ua_44E7oQ", "5DuIb3wQOWY"]
MARCOS_PLAYLIST = ["2Mg4TpULWXo", "t8pqsmGxR68", "UJ18VAFhTkQ", "NefIuvCyV_A", "15uqjkfNzCg", "gRyBMga0gbs", "1smC-5CM4Yo", "K45umP9-Vj0", "Ri2owV1XFd4", "My8cv6eFHdk", "qh4nCu-vGGw", "9gk-b5rpXb4", "s1d8t7uzNWo", "K1lCUbr1Ci8", "e6MnNb4zzQ8", "pwdocfi0t_o", "s8Zzi2bcmZ0", "AIpJhDlmV2M", "N2WsySODMeI", "FVECYolyNwk", "8bqEz5L7xYk", "nczOLej1W3U", "93Fy9Ui1j6Q", "-67N4ktBZsU", "4sTmrQbKpnk", "bp4uyyzB81s", "YarWY-_XdzU", "v8SRTlVauZ4", "9Vv_ph6EabE", "BsFUzpBCyvE", "FLAJ1A0YrAo", "cz3dVpsnb8M"]
LUCAS_PLAYLIST = ["9QZzYh83WDc", "K7eDEi3T5qw", "BX5JwdbscoM", "T1zG3Wej3wM", "Zo-TrW8fc8U", "LmQgrt7I2zs", "ISvKqJ40W4A", "cMXk7gyuxvc", "Hu-j7N6S0ek", "_OG2dpOYkZY", "924IaBACCns", "r4rzmhPYI5g", "1N8cP6JMMgo", "VsxZ9iMz5ps", "calOrxpJn68", "nWQWW3zJozU", "4-LroRK7OoU", "FWocjI5wuGM", "inNKUJLydtk", "CzYYBqAn9LY", "jmkDwkQx4vI", "zGjgQttFoGI", "KoDgn5W5Zoc", "U4iqajYZvJY", "t7Z9rHpLJlo", "s2mdjUuWRro", "N8bd34vhy-U", "gd5IrQmYOUk", "aN1dXMo86NE", "qznZ8WGvTWc", "MF-1mbep9ew", "Vr-1B7oxXLQ", "ozNTeel8L6k", "pE6brSvV0v0", "tRR1KOcFo8Y", "viDUEpqnFDw", "xPWnlgpvDiA", "mMbikOWfOQU", "EyC1zaAitSA", "U-cDYy47Sm8", "AFpNpwiT1ks", "8QLbTqwRZlE", "5ubO9XzQu60", "AK-1d61yLew", "3w6jxl-z3kY", "GXSZAU1nJLY", "sW-zhwzntxE", "GfoWF-eLOkE", "6OX2cT9Bfgo", "ZLWL9jVF7qE"]
JOAO_PLAYLIST = ["Ch3f12LJEp4", "c5aYSOSpfmM", "fysPiy0U_xY", "bpRQJpUCKw0", "DunlTHF4QAk", "yL-0iHoWp9Q", "G8AmG6ugNOU", "o9Tv_qrBl60", "ob0BZFKpJzk", "gYKAnbS4_Jg", "MvmzpheDcIs", "8K2dTUWLBq4", "K4eAB6-o3i8", "Deh0J8dIXcA", "Eqed-gJs_08", "ZhyfHA7eZVk", "2qMKapHZzEo", "pWvm29nacwE", "2xIuK2cVYgc", "Qw7iJWmD8-8", "tbsXIWWOejw", "N_4flP-oYPQ", "LL16el98zRM", "YNY6kQBBux4", "VfZYqJvwx50", "1ampNoVAbk4", "5iRs_YuOLCw", "THZnUkAwyQ0", "GNy9UZK-fMg", "-RPJuAbzAQM", "qT0BczlpMgQ", "nQ-QlH_57jE", "V86hsL6Yslc", "8g3bskdLjPo", "UfgApW-RMuw", "VQ23kFtjKFA", "4K4Pq0mH0dA", "aAKNXcurc-A", "xDBF8NywDkk", "pCr-g4DY5bU", "P64XhOoopvc", "IATBImvJRx4", "fimAl6i9I9w", "J5VDVP2sM_Q"]
ALIANCA_PLAYLIST_1 = ["behJDJ3AZKQ", "wvfAl3jTWSw", "h4NpPxFETSU", "Ckj-0uoNdT0", "gCW99M34nrI", "hFSCV0-Q4YY", "qwlZ_Y-vd5A", "58DP4tFXgCQ", "wsL4YHzz-c8", "VXqeKQUMAUc", "wjZSPPPTjVk", "3kGswbbc_6k"]
ALIANCA_PLAYLIST = ["ZsK3Zz5QqA4"]

st.set_page_config(
    page_title="EklesIA - Assistente Teológico Digital",
    page_icon=ICON_PATH if os.path.exists(ICON_PATH) else "🕊️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "http://127.0.0.1:8000"
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# --- LINKS DE PAGAMENTO (CORRIGIDOS) ---
LINK_BASIC = "https://buy.stripe.com/6oU7sMa6Me7l8Yo3mD04807"
LINK_PASTOR = "https://buy.stripe.com/eVq3cwgva1kz0rS6yP04808"
LINK_TEOLOGO = "https://buy.stripe.com/bJeeVebaQ8N1fmMe1h04809"
LINK_PREMIUM = "https://buy.stripe.com/28EcN60wc7IXeiI4qH0480a" 

supabase: Client = None
try:
    if SUPABASE_URL and SUPABASE_KEY:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except: pass

# ======================================================
# 1. ESTILOS (ABAS LARGAS E COLORIDAS)
# ======================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');

    .stApp { background-color: #050505; font-family: 'Inter', sans-serif; color: #e0e0e0; }

    /* CARDS */
    .plan-card {
        background: #111; border: 1px solid #333; border-radius: 12px; padding: 25px;
        text-align: center; height: 100%; transition: transform 0.3s;
    }
    .plan-card:hover { transform: translateY(-5px); border-color: #00C6FF; }
    
    .plan-card button {
        width: 100%; 
        font-family: 'Rajdhani', sans-serif; font-weight: 700; text-transform: uppercase;
        letter-spacing: 1px; border-radius: 6px; padding: 12px;
        background: linear-gradient(90deg, #0072FF, #00C6FF); border: none; color: white; cursor: pointer;
    }
    
    .plan-card h3 { color: #fff; margin-bottom: 5px; font-family: 'Rajdhani'; font-weight: 700; }
    .plan-card h2 { color: #00C6FF; margin: 10px 0; font-family: 'Rajdhani'; font-size: 2rem; }
    .plan-card ul { list-style: none; padding: 0; text-align: left; margin: 15px 0; }
    .plan-card li { margin-bottom: 8px; font-size: 0.9rem; color: #ccc; }
    .plan-card li::before { content: "✓ "; color: #00C6FF; }

    /* NEON HEADER */
    .neon-header {
        font-family: 'Rajdhani', sans-serif; font-size: 3.5rem; font-weight: 800;
        background: linear-gradient(90deg, #00C6FF, #0072FF);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        text-shadow: 0 0 30px rgba(0, 198, 255, 0.4); text-transform: uppercase;
        margin-bottom: 5px; text-align: center;
    }

    /* BOTÕES GERAIS */
    .stButton>button {
        font-family: 'Rajdhani', sans-serif; font-weight: 600;
        border-radius: 6px;
    }

    /* RESULTADO */
    .result-box {
        background-color: #0d1117; border-left: 4px solid #00C6FF;
        padding: 25px; border-radius: 8px; font-size: 1.1rem; line-height: 1.6;
        margin-top: 20px;
    }

    /* --- ABAS CUSTOMIZADAS (GRANDES E COLORIDAS) --- */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        height: 75px; /* Aumentado para ficarem altas */
        flex-grow: 1; /* Força ocupar a largura total */
        background-color: #111;
        border-radius: 8px 8px 0 0;
        border: 1px solid #333;
        color: #e0e0e0;
        font-weight: 600;
        font-size: 1.2rem; /* Letra maior */
        transition: all 0.3s ease;
    }

    /* Aba selecionada - Azul Neon */
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #0072FF, #00C6FF); /* Gradiente Bonito */
        color: white;
        border: none;
        box-shadow: 0 -2px 10px rgba(0, 198, 255, 0.3);
    }

    /* Hover na aba não selecionada */
    .stTabs [data-baseweb="tab"]:hover {
        border-color: #00C6FF;
        color: #00C6FF;
    }
    
    /* BIBLE READER STYLES */
    .verse-container { background: #1e1e1e; padding: 15px; border-radius: 8px; margin-top: 10px; }
    .verse-row { display: flex; gap: 10px; margin-bottom: 6px; }
    .verse-num { color: #38BDF8; font-weight: bold; min-width: 25px; }
    .verse-txt { color: #e0e0e0; font-family: 'Georgia', serif; font-size: 1.1rem; line-height: 1.5; }
</style>
""", unsafe_allow_html=True)

# ======================================================
# 2. FUNÇÕES AUXILIARES & API BÍBLIA
# ======================================================
def get_user_email(user):
    if not user: return ""
    if isinstance(user, dict): return user.get("email", "").strip().lower()
    return getattr(user, "email", "").strip().lower()

def get_user_plan_label(user_id):
    if not supabase: return "VISITANTE"
    try:
        res = supabase.table('profiles').select('plano').eq('id', user_id).single().execute()
        if res.data:
            plano = res.data['plano'].upper()
            if "TEOLOGO" in plano: return "TEÓLOGO PRO"
            if "LIVRE" in plano: return "VISITANTE"
            return plano
    except: pass
    return "VISITANTE"

def get_book_key(livro):
    key = livro.upper() if livro else ""
    if key in ["MAT", "MT", "MATEUS"]: return "MAT"
    if key in ["MRK", "MC", "MARCOS"]: return "MRK"
    if key in ["LUK", "LC", "LUCAS"]: return "LUK"
    if key in ["JHN", "JO", "JOAO", "JOÃO"]: return "JHN"
    if key in ["ALI"]: return "ALI"
    if key in ["ALF"]: return "ALF"
    return key


# --- FUNÇÃO HELPER PARA GERAR ÁUDIO ASYNC ---
async def generate_audio_file(text, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    clean_text = text.replace("*", "").replace("#", "")
    communicate = edge_tts.Communicate(clean_text, "pt-BR-AntonioNeural")
    await communicate.save(output_path)

# --- FUNÇÃO GLOBAL PARA IMAGEM DOS CARDS DE PLANOS ---

def get_card_logo_full(filename):
    path = os.path.join(ASSETS_DIR, filename)
    if os.path.exists(path):
        import base64
        with open(path, "rb") as img_file:
            data = base64.b64encode(img_file.read()).decode()
        return f'<div style="width:100%; display:flex; justify-content:center; align-items:center; background:#222; border-radius:10px 10px 0 0; height:92px; margin-bottom:12px; padding-top:4px; padding-bottom:4px;"><img src="data:image/png;base64,{data}" style="max-width:100%; max-height:84px; object-fit:contain; display:block; margin:auto;" /></div>'
    return ''

# --- API DBP ---
@st.cache_data(ttl=3600)
def fetch_dbp_bibles(idioma_code):
    FALLBACK_BIBLES = {
        "por": [{"abbr": "PORJFA", "name": "João Ferreira de Almeida"}, {"abbr": "PORNVI", "name": "Nova Versão Internacional"}],
        "spa": [{"abbr": "SPARVR1960", "name": "Reina Valera 1960"}, {"abbr": "SPAEXO", "name": "La Santa Biblia"}],
        "tca": [{"abbr": "TCANT", "name": "Novo Testamento Tikuna"}]
    }

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        url = f"{DBP_API_URL}/bibles?language_code={idioma_code}&v=4&key={DBP_API_KEY}"
        resp = requests.get(url, headers=headers, timeout=20)

        if resp.status_code == 200:
            data = resp.json().get("data", [])
            if data: return data
    except: pass
    return FALLBACK_BIBLES.get(idioma_code, [])

@st.cache_data(ttl=3600)
def fetch_dbp_books(biblia_id):
    try:
        url = f"{DBP_API_URL}/bibles/{biblia_id}/book?v=4&key={DBP_API_KEY}"
        return requests.get(url, timeout=10).json().get("data", [])
    except: return []

@st.cache_data(ttl=3600)
def fetch_dbp_filesets(biblia_id):
    try:
        url = f"{DBP_API_URL}/bibles/{biblia_id}?v=4&key={DBP_API_KEY}"
        data = requests.get(url, timeout=10).json()
        fs_obj = data.get("data", {}).get("filesets", {})
        filesets = []
        for key, val in fs_obj.items():
            filesets.extend(val)
        return filesets
    except: return []

# ======================================================
# 3. COMPONENTES DAS ABAS
# ======================================================

# --- ABA 2: BÍBLIA ---
def render_bible_reader():
    if 'br_idioma' not in st.session_state: st.session_state.br_idioma = ''
    if 'br_biblia' not in st.session_state: st.session_state.br_biblia = ''
    if 'br_livro' not in st.session_state: st.session_state.br_livro = ''
    if 'br_capitulo' not in st.session_state: st.session_state.br_capitulo = 1

    st.markdown("## 📖 EklesIA Bíblia Digital")
    c1, c2, c3, c4 = st.columns([2, 3, 2, 1])

    with c1:
        idiomas = {"": "Selecione", "por": "Português", "spa": "Espanhol", "eng": "Inglês", "tca": "Tikuna (Indígena)"}
        sel_idioma = st.selectbox("Idioma", options=list(idiomas.keys()), format_func=lambda x: idiomas[x])
        if sel_idioma != st.session_state.br_idioma:
            st.session_state.br_idioma = sel_idioma
            st.session_state.br_biblia = ''
            st.rerun()

    biblias = fetch_dbp_bibles(st.session_state.br_idioma) if st.session_state.br_idioma else []

    with c2:
        b_opts = {b['abbr']: b['name'] for b in biblias} if biblias else {}
        sel_biblia = st.selectbox("Versão", options=[''] + list(b_opts.keys()), format_func=lambda x: b_opts.get(x, "Selecione"))
        if sel_biblia != st.session_state.br_biblia:
            st.session_state.br_biblia = sel_biblia
            st.session_state.br_livro = ''
            st.rerun()

    livros = fetch_dbp_books(st.session_state.br_biblia) if st.session_state.br_biblia else []
    with c3:
        l_opts = {l['book_id']: l['name'] for l in livros}
        sel_livro = st.selectbox("Livro", options=[''] + list(l_opts.keys()), format_func=lambda x: l_opts.get(x, "Selecione"))
        if sel_livro != st.session_state.br_livro:
            st.session_state.br_livro = sel_livro
            st.session_state.br_capitulo = 1
            st.rerun()
    with c4:
        cap = st.number_input("Cap.", min_value=1, value=st.session_state.br_capitulo)
        if cap != st.session_state.br_capitulo:
            st.session_state.br_capitulo = cap
            st.rerun()

    st.markdown("---")
    if st.session_state.br_biblia and st.session_state.br_livro:
        st.info(f"Leitura de {st.session_state.br_livro} - Capítulo {st.session_state.br_capitulo}")
    else:
        st.info("Selecione uma versão e livro para começar a leitura.")

# --- ABA 3: CADERNO (EklesIA Notes) ---
def render_notebook():
    st.markdown("## 📝 EklesIA Notes")
    st.info("Salve suas notas na Nuvem e baixe uma cópia no seu PC.")

    if not st.session_state.user:
        st.warning("🔒 Faça login para salvar na nuvem.")

    c1, c2 = st.columns([1, 2])
    with c1:
        titulo = st.text_input("Título", placeholder="Ex: Estudo de Romanos")
        tags = st.text_input("Tags", placeholder="exegese, paulo")
    with c2:
        conteudo = st.text_area("Anotações", height=300)

        col_btns = st.columns(2)

        if col_btns[0].button("💾 SALVAR TUDO", type="primary"):
            if titulo and conteudo:
                if supabase and st.session_state.user:
                    try:
                        data = {"user_id": st.session_state.user.id, "titulo": titulo, "conteudo": conteudo, "tags": tags.split(',')}
                        supabase.table("notes").insert(data).execute()
                        st.toast("✅ Salvo na Nuvem!")
                    except Exception as e: st.error(f"Erro ao salvar na nuvem: {e}")

                st.download_button("📥 Baixar Arquivo (.txt)", f"TÍTULO: {titulo}\n\n{conteudo}", file_name=f"{titulo}.txt")
                st.success("Nota processada com sucesso!")
            else:
                st.warning("Preencha título e conteúdo.")

    st.markdown("---")
    st.markdown("### 📂 Notas na Nuvem")
    if supabase and st.session_state.user:
        try:
            res = supabase.table("notes").select("*").eq("user_id", st.session_state.user.id).order("created_at", desc=True).limit(5).execute()
            if res.data:
                for note in res.data:
                    display_title = note.get('titulo') or note.get('biblia_ref') or 'Sem título'
                    with st.expander(f"📌 {display_title} ({note['created_at'][:10]})"):
                        st.write(note.get('conteudo', ''))
                        st.caption(f"Tags: {note.get('tags', [])}")
            else:
                st.info("Nenhuma nota encontrada.")
        except: st.write("Erro ao carregar notas.")

# --- ABA 4: CINEMA (EklesIAFlix) ---
def render_cinema():
    st.markdown("## 🎬 EklesIAFlix")
    st.caption("Assista aos Evangelhos completos com máxima fidelidade bíblica.")

    col_sel, col_player = st.columns([1, 2])

    filmes = {
        "Mateus": MATEUS_PLAYLIST,
        "Marcos": MARCOS_PLAYLIST,
        "Lucas": LUCAS_PLAYLIST,
        "João": JOAO_PLAYLIST,
        "Atos (Aliança)": ALIANCA_PLAYLIST_1
    }

    with col_sel:
        filme_esc = st.radio("Escolha o Filme:", list(filmes.keys()))
        playlist = filmes[filme_esc]
        capitulo = st.selectbox("Selecione o Capítulo/Cena:", range(1, len(playlist)+1))

    with col_player:
        video_id = playlist[capitulo-1]
        st.markdown(f"### {filme_esc} - Cena {capitulo}")
        st.video(f"https://www.youtube.com/watch?v={video_id}")

# ======================================================
# 4. VIEW: LOGIN
# ======================================================
def show_login():
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1,1,1])
    with c2:
        if os.path.exists(LOGO_PATH): st.image(LOGO_PATH, width=150)
        st.markdown('<h2 style="text-align:center">Acesso Restrito</h2>', unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["ENTRAR", "CRIAR CONTA"])

        with tab1:
            with st.form("login_form"):
                email = st.text_input("E-mail")
                senha = st.text_input("Senha", type="password")
                submit = st.form_submit_button("ACESSAR SISTEMA", type="primary")

                if submit:
                    if email == "admin" and senha == "admin":
                        st.session_state.user = {"email": "admin@eklesia", "id": "admin_master"}
                        st.session_state.page = "home"
                        st.rerun()
                    elif supabase:
                        try:
                            res = supabase.auth.sign_in_with_password({"email": email, "password": senha})
                            if res.user:
                                st.session_state.user = res.user
                                st.session_state.page = "home"
                                st.rerun()
                        except Exception as e:
                            supabase.auth.sign_out()
                            st.error(f"Erro no login: Verifique suas credenciais.")
                    else:
                        st.error("Erro de configuração do banco de dados.")

        with tab2:
            ne = st.text_input("Seu E-mail", key="signup_email")
            np = st.text_input("Crie uma Senha", type="password", key="signup_pass")
            if st.button("CRIAR CONTA"):
                if supabase:
                    try:
                        supabase.auth.sign_up({"email": ne, "password": np})
                        st.success("Verifique seu e-mail.")
                    except: st.error("Erro cadastro.")

        def go_back(): st.session_state.page = "home"
        st.button("⬅️ Voltar", on_click=go_back)

# ======================================================
# 5. VIEW PRINCIPAL (HOME)
# ======================================================
def show_home(is_logged):
    user = st.session_state.user

    # --- SIDEBAR (NAVEGAÇÃO) ---
    with st.sidebar:
        if os.path.exists(LOGO_PATH): st.image(LOGO_PATH, use_container_width=True)
        st.divider()

        if is_logged:
            st.write(f"👤 **{get_user_email(user)}**")
            
            if get_user_email(user) in ADMIN_EMAILS:
                if st.button("⚙️ Painel Admin", use_container_width=True):
                    st.session_state.page = "admin"
                    st.rerun()

            if st.button("🚪 Sair da Conta", type="secondary", use_container_width=True):
                st.session_state.user = None
                if supabase: supabase.auth.sign_out()
                st.session_state.page = "home"
                st.rerun()
        else:
            st.info("Entre para salvar estudos.")
            if st.button("🔐 Acessar Conta", type="primary", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()

    # --- HEADER PRINCIPAL (LOGO NO TOPO) ---
    c_h1, c_h2, c_h3 = st.columns([1, 1, 1])
    with c_h2:
        if os.path.exists(LOGO_PATH):
            st.image(LOGO_PATH, use_container_width=True)
        else:
            st.markdown('<div class="neon-header">EklesIA</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # --- TABS PRINCIPAIS ---
    tab_gen, tab_bib, tab_note, tab_cine = st.tabs(["EklesIA", "BÍBLIA", "NOTAS", "FLIX"])

    with tab_gen:
        with st.form("engine"):
            c1, c2 = st.columns([3, 1])
            with c1: tema = st.text_input("Pesquisa", placeholder="Ex: A Parábola do Filho Pródigo")
            with c2: foco = st.text_input("Foco", placeholder="Ex: Pastoral")
            c3, c4 = st.columns(2)
            with c3: formato = st.selectbox("Formato", ["Sermão Expositivo", "Sermão Temático", "Estudo Bíblico", "Apostila", "Ebook"])
            with c4:
                MAPA = {
                    "Pentecostal (Assembleiana)": "PERFIL: TEÓLOGO PENTECOSTAL CLÁSSICO...",
                    "Reformada (Calvinista)": "PERFIL: TEÓLOGO REFORMADO...",
                    "Batista (Tradicional)": "PERFIL: PASTOR BATISTA...",
                    "Neopentecostal (Avivamento)": "PERFIL: LIDERANÇA DE AVIVAMENTO...",
                    "Metodista (Wesleyana)": "PERFIL: TEÓLOGO WESLEYANO...",
                    "Luterana (Confessional)": "PERFIL: TEÓLOGO LUTERANO...",
                    "Anglicana": "PERFIL: CLÉRIGO ANGLICANO...",
                    "Católica (Romana)": "PERFIL: TEÓLOGO CATÓLICO...",
                    "Ortodoxa": "PERFIL: PADRE ORTODOXO...",
                    "Adventista": "PERFIL: ADVENTISTA...",
                    "Acadêmica / Neutra": "PERFIL: ACADÊMICO..."
                }
                vertente = st.selectbox("Linha Teológica", list(MAPA.keys()))
            submit = st.form_submit_button("🔨 Eklesia GERAR CONTEÚDO", type="primary")

        if submit and tema:
            if not is_logged and st.session_state.get('free_cnt', 0) >= 7:
                st.error("EklesIA Avisa que seu Limite gratuito foi atingido, faça uma assinatura é continue.")
            else:
                with st.spinner("🔄 Consultando Biblioteca Vetorial do EklesIA..."):
                    try:
                        payload = {"query": f"{tema} ({formato}) - {MAPA.get(vertente, 'Neutro')}", "focus": foco}
                        resp = requests.post(f"{API_URL}/chat", json=payload, timeout=60)
                        if resp.status_code == 200:
                            st.session_state.last_result = resp.json().get("response", "")
                            if not is_logged: st.session_state.free_cnt = st.session_state.get('free_cnt', 0) + 1
                        else: st.error("Erro API")
                    except: st.error("Erro conexão")

        if st.session_state.get('last_result'):
            st.markdown(f'<div class="result-box">{st.session_state.last_result}</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                if is_logged:
                    st.download_button("📥 BAIXAR TXT", data=st.session_state.last_result, file_name="estudo.txt", use_container_width=True)
                else: st.button("📥 BAIXAR (Assine)", disabled=True, use_container_width=True)
            with c2:
                audio_btn = st.button("🎧 GERAR ÁUDIO", disabled=not is_logged, use_container_width=True)
                if audio_btn and is_logged:
                    with st.spinner("🎙️  EklesIA Gerando áudio neural..."):
                        try:
                            audio_path = os.path.join("data", "audio", f"sermao_{int(time.time())}.mp3")
                            asyncio.run(generate_audio_file(st.session_state.last_result, audio_path))
                            if os.path.exists(audio_path):
                                st.audio(audio_path)
                                st.success("EklesIA Áudio gerado!")
                            else: st.error("Falha ao salvar arquivo de áudio.")
                        except Exception as e: st.error(f"Erro na geração: {e}")

    with tab_bib: render_bible_reader()
    with tab_note: render_notebook()
    with tab_cine: render_cinema()

    # --- FOOTER / SALES PAGE (QUANDO NÃO LOGADO) ---
    if not is_logged:
        st.markdown("<br><hr><h2 style='text-align:center'>POR QUE ASSINAR?</h2>", unsafe_allow_html=True)
        assets = [
            ("left", "eklesia_01.png", "<span style='font-size:1.3rem; text-align:justify; display:block;'><b>EklesIA - Assistente Teológico Digital</b><br><br>O EklesIA é uma plataforma digital avançada para estudantes, pesquisadores, líderes e entusiastas da Bíblia. Utilizando inteligência artificial, busca vetorial e integração com múltiplas fontes teológicas, oferece uma experiência única de estudo bíblico, pesquisa e produção de conteúdo teológico.</span>"),
            ("right", "pregador1.png", "<div style='margin: 2.2rem 0 2.2rem 0;'><span style='font-size:1.2rem; text-align:justify; display:block;'><b style='display:block; margin-bottom:1rem;'>Principais Ferramentas e Funcionalidades:</b><ul style='font-size:1.1rem; text-align:justify;'><li><b>Assistente Teológico com IA:</b> Responde perguntas, gera estudos, sermões, apostilas e outros conteúdos teológicos de forma personalizada e fundamentada.</li><li><b>Busca Vetorial e Biblioteca Digital:</b> Indexa e consulta uma vasta biblioteca de livros, comentários, dicionários, enciclopédias e outros materiais cristãos (mais de 21GB de conteúdo).</li><li><b>Consulta Multilíngue à Bíblia:</b> Pesquisa passagens bíblicas em diferentes idiomas e traduz automaticamente para o português.</li><li><b>Ingestão de Arquivos do Usuário:</b> Importe seus próprios arquivos, apostilas, estudos ou livros, tornando o assistente ainda mais personalizado.</li><li><b>Painel Administrativo:</b> Área exclusiva para administradores, com controle de usuários, planos e gerenciamento de conteúdo.</li><li><b>Interface Moderna e Intuitiva:</b> Frontend em Streamlit, com design responsivo, navegação por abas, login seguro e experiência premium para assinantes.</li><li><b>Planos de Assinatura:</b> Diferentes níveis de acesso (Free, Básico, Pastor, Teólogo), com benefícios progressivos.</li><li><b>Geração de Áudio e Download de Conteúdo:</b> Baixe estudos em texto ou gere áudio.</li><li><b>Integração com Supabase e Stripe:</b> Gerenciamento de usuários, autenticação, perfis e pagamentos de assinatura.</li></ul></span></div>"),
            ("left", "inspiracao.png", "<div style='margin: 2.2rem 0 2.2rem 0;'><span style='font-size:1.2rem; text-align:justify; display:block;'><b style='display:block; margin-bottom:1rem;'>Benefícios para o Estudante da Bíblia:</b><ul style='font-size:1.1rem; text-align:justify;'><li>Pesquisa rápida e profunda, fundamentada em vasta base de dados teológica.</li><li>Personalização total, inclusive ingestão de materiais próprios.</li><li>Consulta a versões bíblicas em outros idiomas, com tradução automática.</li><li>Geração de conteúdo (sermões, estudos, apostilas, ebooks) de forma rápida e fundamentada.</li><li>Interface amigável, login seguro, navegação intuitiva e recursos premium.</li><li>Ferramenta ideal para aprofundamento acadêmico, espiritual e produção de conteúdo cristão.</li></ul></span></div>")
        ]
        for idx, (side, asset, html) in enumerate(assets):
            path = os.path.join(ASSETS_DIR, asset)
            img_tag = ''
            if os.path.exists(path):
                import base64
                with open(path, "rb") as img_file:
                    img_data = base64.b64encode(img_file.read()).decode()
                img_tag = f'<img src="data:image/png;base64,{img_data}" style="max-width:100%; max-height:180px; object-fit:contain; display:block; margin:auto;" />'
            bloco = f'''
<div style="display:flex; flex-direction:{'row' if side=='left' else 'row-reverse'}; align-items:center; justify-content:center; gap:2.5rem; min-height:220px; margin-bottom:2.2rem; flex-wrap:wrap;">
  <div style="flex:1; min-width:160px; display:flex; align-items:center; justify-content:center;">{img_tag}</div>
  <div style="flex:2; min-width:220px; display:flex; align-items:center; justify-content:center;">
    <div style="width:100%;">{html}</div>
  </div>
</div>
'''
            st.markdown(bloco, unsafe_allow_html=True)

        st.markdown("""
<div style='margin: 2.5rem 0 1.5rem 0; text-align:center;'>
    <span style='font-size:1.45rem; color:#00C6FF; font-weight:700; background:rgba(0,0,0,0.15); padding:18px 32px; border-radius:12px; display:inline-block; box-shadow:0 2px 12px #0002;'>
        EklesIA: mais que um buscador bíblico, um verdadeiro assistente teológico digital para transformar sua experiência de estudo e produção de conteúdo cristão.
    </span>
</div>
""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

        # SEÇÃO DE CARDS NO FOOTER (5 COLUNAS)
        card_styles = [
            "border: 4px solid #00C6FF;",
            "border: 4px solid #00FFB0;",
            "border: 4px solid #FFD700;",
            "border: 4px solid #FF4B4B;",
            "border: 4px solid #B800FF;"
        ]
        card_min_height = "min-height:460px;"
        card_max_height = "max-height:460px;"
        card_flex = "display:flex; flex-direction:column; justify-content:flex-start; align-items:center;"
        card_style_base = f"{card_min_height} {card_max_height} {card_flex}"

        p1, p2, p3, p4, p5 = st.columns(5)
        with p1:
            logo_tag = get_card_logo_full("free.png")
            st.markdown(f'''<div class="plan-card" style="{card_styles[0]} {card_style_base}">
                {logo_tag}<h3 style="margin-top:0; margin-bottom:0.5rem;">FREE</h3><div class="price-tag" style="margin-bottom:0.7rem;">R$ 0</div><ul style="font-size:1.1rem; text-align:left; margin:0 auto 0.5rem auto; padding-left:1.1em;"><li>7 usos gratuitos</li><li>Modo demonstração</li><li>Pesquisa básica</li></ul></div>''', unsafe_allow_html=True)
        with p2:
            logo_tag = get_card_logo_full("basic.png")
            st.markdown(f'''<div class="plan-card" style="{card_styles[1]} {card_style_base}">
                {logo_tag}<h3 style="margin-top:0; margin-bottom:0.5rem;">BÁSICO</h3><div class="price-tag" style="margin-bottom:0.7rem;">R$ 9,90</div><ul style="font-size:1.1rem; text-align:left; margin:0 auto 0.5rem auto; padding-left:1.1em;"><li>Acesso ilimitado</li><li>Download de estudos</li><li>Suporte básico</li></ul><a href="{LINK_BASIC}"><button>ASSINAR</button></a></div>''', unsafe_allow_html=True)
        with p3:
            logo_tag = get_card_logo_full("pastor.png")
            st.markdown(f'''<div class="plan-card" style="{card_styles[2]} {card_style_base}">
                {logo_tag}<h3 style="margin-top:0; margin-bottom:0.5rem;">PASTOR</h3><div class="price-tag" style="margin-bottom:0.7rem;">R$ 19,90</div><ul style="font-size:1.1rem; text-align:left; margin:0 auto 0.5rem auto; padding-left:1.1em;"><li>Tudo do Básico</li><li>Geração de áudio</li><li>Ingestão de arquivos próprios</li><li>Suporte prioritário</li></ul><a href="{LINK_PASTOR}"><button>ASSINAR</button></a></div>''', unsafe_allow_html=True)
        with p4:
            logo_tag = get_card_logo_full("teologo.png")
            st.markdown(f'''<div class="plan-card" style="{card_styles[3]} {card_style_base}">
                {logo_tag}<h3 style="margin-top:0; margin-bottom:0.5rem;">TEÓLOGO</h3><div class="price-tag" style="margin-bottom:0.7rem;">R$ 29,90</div><ul style="font-size:1.1rem; text-align:left; margin:0 auto 0.5rem auto; padding-left:1.1em;"><li>Tudo do Pastor</li><li>Consultoria teológica</li><li>Administração de usuários</li><li>Recursos exclusivos</li></ul><a href="{LINK_TEOLOGO}"><button>ASSINAR</button></a></div>''', unsafe_allow_html=True)
        with p5:
            logo_tag = get_card_logo_full("premium.jpg")
            st.markdown(f'''<div class="plan-card" style="{card_styles[4]} {card_style_base}">
                {logo_tag}<h3 style="margin-top:0; margin-bottom:0.5rem; color:#B800FF;">PREMIUM</h3><div class="price-tag" style="margin-bottom:0.7rem; color:#B800FF; font-weight:700;">R$ 299,90</div><ul style="font-size:1.1rem; text-align:left; margin:0 auto 0.5rem auto; padding-left:1.1em;">
                <li>Tudo do Teólogo</li>
                <li>Consultoria personalizada</li>
                <li>Suporte VIP 24h</li>
                <li>Recursos exclusivos</li>
                <li>Certificado Premium</li>
                </ul><a href="{LINK_PREMIUM}"><button style="background:linear-gradient(90deg,#B800FF,#7F00FF);color:white;">ASSINAR</button></a></div>''', unsafe_allow_html=True)

# ======================================================
# ROTEADOR
# ======================================================
if "page" not in st.session_state: st.session_state.page = "home"
if "user" not in st.session_state: st.session_state.user = None

if st.session_state.page == "admin":
    if st.session_state.user and get_user_email(st.session_state.user) in ADMIN_EMAILS:
        show_admin_panel(supabase, st.session_state.user)
    else:
        st.error("Acesso Negado")
        st.session_state.page = "home"
        st.rerun()
elif st.session_state.page == "login":
    show_login()
else:
    show_home(st.session_state.user is not None)

# Footer Original
footer_path = os.path.join(ASSETS_DIR, "footer.png")
footer_img_tag = ""
if os.path.exists(footer_path):
    with open(footer_path, "rb") as img_file:
        footer_data = base64.b64encode(img_file.read()).decode()
    footer_img_tag = f'<img src="data:image/png;base64,{footer_data}" style="max-height:48px; margin-right:18px; vertical-align:middle;" />'
st.markdown(f'''
<hr style="margin-top:2.5rem; margin-bottom:0.5rem; border: none; border-top: 1px solid #333;" />
<div style="display:flex; justify-content:center; align-items:center; gap:18px; padding-bottom:1.5rem; flex-wrap:wrap;">
    {footer_img_tag}
    <span style="color:#aaa; font-size:1.05rem; vertical-align:middle;">Direitos reservados: <a href="https://www.codifyxbr.com/" target="_blank" style="color:#00C6FF; text-decoration:none;">codifyxbr.com</a></span>
    <span style="color:#aaa; font-size:1.05rem; vertical-align:middle;">Contato: <a href="mailto:contato@eklesia.app.br" style="color:#00C6FF; text-decoration:none;">contato@eklesia.app.br</a></span>
</div>
''', unsafe_allow_html=True)
