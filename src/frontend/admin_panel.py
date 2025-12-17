import streamlit as st
import pandas as pd
import time
from datetime import datetime

# --- ESTILO DOS ÍCONES GRANDES ---
def card_style():
    st.markdown("""
    <style>
        .admin-card {
            background: linear-gradient(145deg, #1e1e1e, #252525);
            border: 1px solid #333;
            border-radius: 15px;
            padding: 20px;
            text-align: center;
            height: 220px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            transition: transform 0.2s;
        }
        .admin-card:hover {
            border-color: #FF4B4B;
            transform: scale(1.02);
        }
        .card-icon { font-size: 3.5rem; margin-bottom: 15px; }
        .card-title { font-size: 1.2rem; font-weight: 700; color: #fff; text-transform: uppercase; letter-spacing: 1px; }
        .card-desc { font-size: 0.9rem; color: #888; }
        
        /* Força o botão a cobrir o card (simulação de clique) */
        .stButton button {
            width: 100%;
            border: 1px solid #444;
            background-color: #2b2b2b;
            color: white;
            font-weight: bold;
            padding: 10px;
            margin-top: 10px;
        }
        .stButton button:hover {
            background-color: #FF4B4B;
            border-color: #FF4B4B;
        }
    </style>
    """, unsafe_allow_html=True)

def log_action(supabase, action, detail, admin_email):
    try:
        supabase.table("logs_sistema").insert({
            "acao": action, "detalhe": detail, "admin_email": admin_email
        }).execute()
    except: pass

def show_admin_panel(supabase, admin_user):
    card_style()
    
    # Controle de Navegação
    if "admin_view" not in st.session_state:
        st.session_state.admin_view = "dashboard"

    # Header
    c1, c2 = st.columns([5, 1])
    with c1:
        st.markdown(f"## 🛡️ CENTRAL DE COMANDO")
        st.caption(f"Logado como: {admin_user.email}")
    with c2:
        if st.button("SAIR", type="primary"):
            st.session_state.user = None
            st.rerun()

    st.markdown("---")

    # =========================================================
    # DASHBOARD (MENU PRINCIPAL)
    # =========================================================
    if st.session_state.admin_view == "dashboard":
        # Métricas Rápidas (Corrigido para 'profiles')
        try:
            users_count = supabase.table("profiles").select("id", count="exact").execute().count
            logs_count = supabase.table("historico_conteudo").select("id", count="exact").execute().count
        except: 
            users_count = 0
            logs_count = 0

        # KPIs
        k1, k2, k3 = st.columns(3)
        k1.metric("Membros Totais", users_count)
        k2.metric("Conteúdos Gerados", logs_count)
        k3.metric("Status do Sistema", "ONLINE 🟢")

        st.markdown("<br>", unsafe_allow_html=True)

        # GRID DE ÍCONES
        c1, c2, c3, c4 = st.columns(4)
        
        with c1:
            st.markdown('<div class="admin-card"><div class="card-icon">👥</div><div class="card-title">USUÁRIOS</div><div class="card-desc">Gerenciar Planos</div></div>', unsafe_allow_html=True)
            if st.button("ACESSAR >", key="btn_users"): st.session_state.admin_view = "usuarios"
            
        with c2:
            st.markdown('<div class="admin-card"><div class="card-icon">📚</div><div class="card-title">CONTEÚDO</div><div class="card-desc">Auditoria Teológica</div></div>', unsafe_allow_html=True)
            if st.button("ACESSAR >", key="btn_content"): st.session_state.admin_view = "conteudo"

        with c3:
            st.markdown('<div class="admin-card"><div class="card-icon">📜</div><div class="card-title">LOGS</div><div class="card-desc">Segurança</div></div>', unsafe_allow_html=True)
            if st.button("ACESSAR >", key="btn_logs"): st.session_state.admin_view = "logs"

        with c4:
            st.markdown('<div class="admin-card"><div class="card-icon">⚙️</div><div class="card-title">CONFIG</div><div class="card-desc">Sistema</div></div>', unsafe_allow_html=True)
            if st.button("ACESSAR >", key="btn_config"): st.session_state.admin_view = "config"

    # =========================================================
    # BOTÃO VOLTAR
    # =========================================================
    if st.session_state.admin_view != "dashboard":
        if st.button("⬅️ VOLTAR AO PAINEL"):
            st.session_state.admin_view = "dashboard"
            st.rerun()
        st.markdown("---")

    # =========================================================
    # 1. GESTÃO DE USUÁRIOS (CORRIGIDO PARA 'profiles')
    # =========================================================
    if st.session_state.admin_view == "usuarios":
        st.subheader("👥 Base de Membros")
        search = st.text_input("Filtrar por email:", placeholder="Digite...")
        
        try:
            # CORREÇÃO: Tabela 'profiles'
            res = supabase.table("profiles").select("*").execute()
            if not res.data:
                st.warning("Nenhum usuário encontrado na tabela 'profiles'.")
            else:
                df = pd.DataFrame(res.data)
                if search:
                    df = df[df['email'].str.contains(search, case=False, na=False)]

                # Editor
                edited_df = st.data_editor(
                    df,
                    column_config={
                        "plano": st.column_config.SelectboxColumn(
                            "Plano (Clique p/ mudar)",
                            options=["livre", "basico", "pastor", "teologo_pro"],
                            required=True,
                            width="medium"
                        ),
                        "id": st.column_config.TextColumn("ID", disabled=True),
                        "email": st.column_config.TextColumn("Email", disabled=True)
                    },
                    hide_index=True,
                    use_container_width=True
                )

                if st.button("💾 SALVAR ALTERAÇÕES", type="primary"):
                    with st.spinner("Salvando..."):
                        for index, row in edited_df.iterrows():
                            # CORREÇÃO: Update em 'profiles'
                            supabase.table("profiles").update({"plano": row['plano']}).eq("id", row['id']).execute()
                        
                        st.success("Atualizado!")
                        log_action(supabase, "Update Planos", "Admin editou tabela profiles", admin_user.email)
                        time.sleep(1)
                        st.rerun()
        except Exception as e:
            st.error(f"Erro técnico: {e}")

    # =========================================================
    # 2. CONTEÚDO
    # =========================================================
    elif st.session_state.admin_view == "conteudo":
        st.subheader("📚 Auditoria de Gerações")
        try:
            res = supabase.table("historico_conteudo").select("*").order("created_at", desc=True).limit(50).execute()
            for c in res.data:
                with st.expander(f"{c.get('created_at')[:10]} | {c.get('email')} | {c.get('tema')}"):
                    st.write(f"**Tipo:** {c.get('tipo')}")
                    st.code(c.get('conteudo')[:600], language="text")
                    if st.button("🗑️ Excluir", key=c['id']):
                        supabase.table("historico_conteudo").delete().eq("id", c['id']).execute()
                        st.rerun()
        except: st.info("Sem dados.")

    # =========================================================
    # 3. LOGS
    # =========================================================
    elif st.session_state.admin_view == "logs":
        st.subheader("📜 Logs de Atividade")
        try:
            res = supabase.table("logs_sistema").select("*").order("created_at", desc=True).limit(100).execute()
            st.dataframe(res.data, use_container_width=True)
        except: st.info("Sem logs.")

