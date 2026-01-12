import os
import time
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="Bank NLP Assistant",
    page_icon="🏦",
    layout="wide"
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
st.write("API_URL utilisée :", API_URL)

LOGIN_CLIENT_USER = os.getenv("CLIENT_USER", "client")
LOGIN_CLIENT_PASS = os.getenv("CLIENT_PASS", "client123")
LOGIN_BANK_USER = os.getenv("BANK_USER", "bank")
LOGIN_BANK_PASS = os.getenv("BANK_PASS", "bank123")

# =========================
# PROFESSIONAL BANKING STYLING
# =========================
st.markdown(
    """
    <style>
    /* Main container adjustments */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a5f 0%, #2c5282 100%);
    }
    
    [data-testid="stSidebar"] .css-1d391kg {
        padding-top: 2rem;
    }
    
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] code {
        color: #e2e8f0 !important;
    }
    
    /* Card styling - using container approach */
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        transform: translateY(-2px);
    }
    
    .panel-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 28px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
        margin-bottom: 20px;
    }
    
    /* Badge styling */
    .badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        border: 1px solid;
        margin-right: 8px;
        margin-bottom: 4px;
        letter-spacing: 0.3px;
    }
    
    .badge-high {
        border-color: #fca5a5;
        background: linear-gradient(135deg, #fee2e2 0%, #fef2f2 100%);
        color: #991b1b;
    }
    
    .badge-medium {
        border-color: #fcd34d;
        background: linear-gradient(135deg, #fef3c7 0%, #fffbeb 100%);
        color: #92400e;
    }
    
    .badge-low {
        border-color: #86efac;
        background: linear-gradient(135deg, #d1fae5 0%, #f0fdf4 100%);
        color: #166534;
    }
    
    .badge-neutral {
        border-color: #cbd5e1;
        background: #f1f5f9;
        color: #475569;
    }
    
    /* Typography improvements */
    h1 {
        color: #1e293b !important;
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }
    
    h2 {
        color: #334155 !important;
        font-weight: 600 !important;
    }
    
    h3 {
        color: #475569 !important;
        font-weight: 600 !important;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Input styling */
    .stSelectbox > div > div, .stTextInput > div > div > input {
        border-radius: 8px;
        border: 1px solid #cbd5e1;
    }
    
    .stSelectbox > div > div:focus, .stTextInput > div > div > input:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Login page cards */
    .login-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 32px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    /* Status indicators */
    .status-online {
        color: #10b981;
        font-weight: 600;
    }
    
    .status-offline {
        color: #ef4444;
        font-weight: 600;
    }
    
    /* Muted text */
    .muted {
        color: #64748b;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)

# =========================
# STATE INIT
# =========================
if "auth" not in st.session_state:
    st.session_state.auth = {"logged_in": False, "role": None, "user": None}

if "chat" not in st.session_state or not isinstance(st.session_state.chat, list):
    st.session_state.chat = []

if "events" not in st.session_state or not isinstance(st.session_state.events, list):
    st.session_state.events = []

# =========================
# HELPERS
# =========================
def api_health() -> bool:
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

def call_analyze(text: str) -> dict:
    payload = {"text": text}
    r = requests.post(f"{API_URL}/analyze", json=payload, timeout=120)
    r.raise_for_status()
    return r.json()

def login_view():
    # Header
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 1rem 0;">
            <h1 style="font-size: 3rem; margin-bottom: 0.5rem;
                       background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
                       -webkit-background-clip: text;
                       -webkit-text-fill-color: transparent;">
                🏦 Bank NLP Platform
            </h1>
           
        </div>
        """,
        unsafe_allow_html=True
    )

    # 👉 Une seule colonne centrée
    col_left, col_center, col_right = st.columns([1, 2, 1])

    with col_center:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.markdown('<h2 style="margin-bottom: 1rem; color: #1e293b;">Connexion</h2>', unsafe_allow_html=True)
        st.markdown(
            '<p style="color: #64748b; margin-bottom: 1.5rem;">'
            'Veuillez vous authentifier pour accéder à la plateforme</p>',
            unsafe_allow_html=True
        )

        role = st.selectbox("Rôle", ["Client", "Banque"], index=0)
        role_key = "client" if role == "Client" else "bank"

        username = st.text_input("Nom d'utilisateur")
        password = st.text_input("Mot de passe", type="password")

        ok = st.button("Se connecter", use_container_width=True, type="primary")
        st.markdown('</div>', unsafe_allow_html=True)

    if ok:
        if role_key == "client" and username == LOGIN_CLIENT_USER and password == LOGIN_CLIENT_PASS:
            st.session_state.auth = {"logged_in": True, "role": "client", "user": username}
            st.rerun()
        elif role_key == "bank" and username == LOGIN_BANK_USER and password == LOGIN_BANK_PASS:
            st.session_state.auth = {"logged_in": True, "role": "bank", "user": username}
            st.rerun()
        else:
            st.error("❌ Identifiants invalides.")


def logout_button():
    st.markdown(
        """
        <style>
        .stButton > button[kind="secondary"] {
            background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
            color: white;
            font-weight: 600;
            border: none;
            border-radius: 8px;
            width: 100%;
        }
        .stButton > button[kind="secondary"]:hover {
            background: linear-gradient(135deg, #b91c1c 0%, #dc2626 100%);
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    if st.sidebar.button("Déconnexion", use_container_width=True):
        st.session_state.auth = {"logged_in": False, "role": None, "user": None}
        st.rerun()

def header_sidebar():
    role_display = "Administrateur" if st.session_state.auth["role"] == "bank" else "Client"
    st.sidebar.markdown(
        """
        <div style="padding: 1rem 0 2rem 0;">
            <h2 style="color: #ffffff; font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem;">
                🏦 BANQUE PREMIUM
            </h2>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.sidebar.markdown(f'<p style="color: #cbd5e1; margin-bottom: 0.25rem;"><strong>{role_display}</strong></p>', unsafe_allow_html=True)
    st.sidebar.markdown(f'<p style="color: #94a3b8; font-size: 0.9rem;">{st.session_state.auth["user"]}</p>', unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    st.sidebar.markdown('<p style="color: #e2e8f0; font-weight: 600; margin-bottom: 0.5rem;">API</p>', unsafe_allow_html=True)
    st.sidebar.code(API_URL, language="")
    ok = api_health()
    status_text = "🟢 En ligne" if ok else "🔴 Hors ligne"
    status_color = "#10b981" if ok else "#ef4444"
    st.sidebar.markdown(f'<p style="color: {status_color}; font-weight: 600;">{status_text}</p>', unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    logout_button()

def client_view():
    # Header amélioré pour la vue client
    st.markdown(
        """
        <div style="margin-bottom: 2rem;">
            <h1 style="color: #1e293b; font-size: 2.5rem; font-weight: 700; margin-bottom: 0.5rem;">
                💬 Assistant Bancaire
            </h1>
            <p style="color: #64748b; font-size: 1rem; margin-top: 0;">
                Écrivez votre message. Vous recevrez une réponse sûre et naturelle.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # chat history
    for msg in st.session_state.chat:
        with st.chat_message(msg.get("role", "assistant")):
            st.write(msg.get("content", ""))

    prompt = st.chat_input("Tapez votre message…")
    if prompt:
        st.session_state.chat.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyse en cours…"):
                try:
                    result = call_analyze(prompt)
                    reply = result.get("response", "Merci. Un conseiller bancaire vous assistera sous peu.")
                    st.write(reply)

                    st.session_state.events.append({
                        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "text": prompt,
                        "sentiment_raw": result.get("sentiment_raw"),
                        "sentiment": result.get("sentiment"),
                        "sentiment_confidence": result.get("sentiment_confidence"),
                        "emotion": result.get("emotion"),
                        "emotion_confidence": result.get("emotion_confidence"),
                        "intent": result.get("intent"),
                        "intent_confidence": result.get("intent_confidence"),
                        "risk_score": result.get("risk_score"),
                        "response": result.get("response"),
                    })

                    st.session_state.chat.append({"role": "assistant", "content": reply})

                except Exception as e:
                    st.error("❌ Nous rencontrons un problème technique. Veuillez réessayer.")
                    st.session_state.events.append({
                        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "text": prompt,
                        "error": str(e),
                    })

def risk_badge(score: int) -> str:
    if score is None:
        return '<span class="badge badge-neutral">risk: n/a</span>'
    if score >= 80:
        return f'<span class="badge badge-high">High risk • {score}</span>'
    if score >= 50:
        return f'<span class="badge badge-medium">Medium risk • {score}</span>'
    return f'<span class="badge badge-low">Low risk • {score}</span>'

def metric_card(title: str, value: str, description: str = ""):
    """Create a professional metric card"""
    st.markdown(
        f"""
        <div class="metric-card">
            <div style="color: #64748b; font-size: 0.875rem; font-weight: 500; margin-bottom: 8px;">
                {title}
            </div>
            <div style="color: #1e293b; font-size: 2rem; font-weight: 700; line-height: 1.2;">
                {value}
            </div>
            {f'<div style="color: #94a3b8; font-size: 0.75rem; margin-top: 4px;">{description}</div>' if description else ''}
        </div>
        """,
        unsafe_allow_html=True
    )

def bank_view():
    # Header amélioré
    st.markdown(
        """
        <div style="margin-bottom: 2rem;">
            <h1 style="color: #1e293b; font-size: 2.5rem; font-weight: 700; margin-bottom: 0.5rem;">
                📊 Tableau de Bord Administrateur
            </h1>
            <p style="color: #64748b; font-size: 1rem; margin-top: 0;">
                Aide à la décision basée sur l'analyse NLP et le risque. Non visible pour les clients.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.events:
        st.info("ℹ️ Aucun message analysé pour le moment. Demandez au client d'envoyer un message d'abord.")
        return

    df = pd.DataFrame(st.session_state.events)

    # SAFE analyzed selection (no df.get().notna() risk)
    if "risk_score" in df.columns:
        analyzed = df[df["risk_score"].notna()].copy()
    else:
        analyzed = pd.DataFrame()

    # Top KPIs avec nouvelles cartes
    colA, colB, colC, colD = st.columns(4, gap="large")
    with colA:
        metric_card("Total des Requêtes", str(len(df)))
    with colB:
        metric_card("Analysées", str(len(analyzed)))
    with colC:
        avg_risk = float(analyzed["risk_score"].mean()) if len(analyzed) and "risk_score" in analyzed.columns else 0.0
        metric_card("Risque Moyen", f"{avg_risk:.1f}")
    with colD:
        high = int((analyzed["risk_score"] >= 80).sum()) if len(analyzed) and "risk_score" in analyzed.columns else 0
        metric_card("Alertes Risque Élevé (≥80)", str(high))

    st.markdown("<br>", unsafe_allow_html=True)

    # Filters + Visuals only if analyzed not empty
    if len(analyzed) == 0:
        st.warning("⚠️ Aucune ligne analysée (pas de risk_score présent). Envoyez un message client d'abord.")
        return

    left, right = st.columns([1, 2], gap="large")
    
    with left:
        # Section Filtres avec container
        with st.container():
            st.markdown(
                """
                <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; 
                            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);">
                """,
                unsafe_allow_html=True
            )
            st.markdown('<h3 style="color: #1e293b; margin-bottom: 1.5rem;">🔍 Filtres</h3>', unsafe_allow_html=True)
            
            intents = sorted([x for x in analyzed["intent"].dropna().unique().tolist()]) if "intent" in analyzed.columns else []
            emotions = sorted([x for x in analyzed["emotion"].dropna().unique().tolist()]) if "emotion" in analyzed.columns else []

            sel_intent = st.multiselect("Intention", intents, default=intents)
            sel_emotion = st.multiselect("Émotion", emotions, default=emotions)
            min_risk = st.slider("Risque minimum", 0, 100, 0, 5)
            
            st.markdown("</div>", unsafe_allow_html=True)

    with right:
        # Section Visualisations avec container
        with st.container():
            st.markdown(
                """
                <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 24px; 
                            box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);">
                """,
                unsafe_allow_html=True
            )
            st.markdown('<h3 style="color: #1e293b; margin-bottom: 1.5rem;">📈 Visualisations</h3>', unsafe_allow_html=True)

            f = analyzed.copy()
            if sel_intent and "intent" in f.columns:
                f = f[f["intent"].isin(sel_intent)]
            if sel_emotion and "emotion" in f.columns:
                f = f[f["emotion"].isin(sel_emotion)]
            if "risk_score" in f.columns:
                f = f[f["risk_score"] >= min_risk]

            if f.empty:
                st.warning("⚠️ Aucune donnée après filtres.")
            else:
                c1, c2 = st.columns(2, gap="large")
                with c1:
                    fig1 = px.histogram(f, x="risk_score", nbins=10, title="Distribution du Score de Risque",
                                      color_discrete_sequence=["#3b82f6"])
                    fig1.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                    st.plotly_chart(fig1, use_container_width=True)
                with c2:
                    fig2 = px.pie(f, names="intent", title="Répartition par Intention",
                                color_discrete_sequence=px.colors.qualitative.Set3) if "intent" in f.columns else None
                    if fig2 is not None:
                        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                        st.plotly_chart(fig2, use_container_width=True)
                    else:
                        st.info("Pas de colonne intention à afficher.")

                c3, c4 = st.columns(2, gap="large")
                with c3:
                    fig3 = px.pie(f, names="emotion", title="Répartition par Émotion",
                                color_discrete_sequence=px.colors.qualitative.Pastel) if "emotion" in f.columns else None
                    if fig3 is not None:
                        fig3.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                        st.plotly_chart(fig3, use_container_width=True)
                    else:
                        st.info("Pas de colonne émotion à afficher.")
                with c4:
                    if "sentiment" in f.columns:
                        fig4 = px.box(f, y="risk_score", x="sentiment", title="Risque par Sentiment",
                                    color_discrete_sequence=["#3b82f6"])
                        fig4.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                        st.plotly_chart(fig4, use_container_width=True)
                    else:
                        st.info("Pas de colonne sentiment à afficher.")
            
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<h2 style="color: #1e293b; margin-bottom: 1rem;">🧾 Messages Analysés Récemment</h2>', unsafe_allow_html=True)
    view = analyzed.tail(30).copy()
    view = view.sort_values("ts", ascending=False)

    cols_show = [c for c in ["ts", "intent", "emotion", "sentiment", "risk_score", "text"] if c in view.columns]
    
    # Style amélioré pour le dataframe
    st.markdown(
        """
        <style>
        .dataframe {
            border-radius: 8px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    st.dataframe(view[cols_show], use_container_width=True, height=320)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<h3 style="color: #334155; margin-bottom: 1rem;">🔎 Détail du Message</h3>', unsafe_allow_html=True)
    
    idx = st.number_input(
        "Sélectionnez l'index de la ligne (dans le tableau ci-dessus)",
        min_value=0,
        max_value=max(0, len(view) - 1),
        value=0,
        step=1
    )

    if len(view) > 0:
        row = view.iloc[int(idx)].to_dict()

        # Card de détail avec style amélioré
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
                        border: 1px solid #e2e8f0; border-radius: 12px; padding: 28px;
                        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);">
            """,
            unsafe_allow_html=True
        )
        
        st.markdown(f'<p style="color: #64748b; margin-bottom: 1rem;"><strong>Horodatage :</strong> {row.get("ts", "-")}</p>', unsafe_allow_html=True)
        
        st.markdown(
            f"""
            <div style="margin-bottom: 1.5rem;">
                {risk_badge(int(row.get('risk_score', 0)) if row.get('risk_score') is not None else None)}
                <span class="badge badge-neutral">intention: {row.get("intent","-")}</span>
                <span class="badge badge-neutral">émotion: {row.get("emotion","-")}</span>
                <span class="badge badge-neutral">sentiment: {row.get("sentiment","-")}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown('<p style="color: #1e293b; font-weight: 600; margin-bottom: 0.5rem;">Message client :</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="background: #f8fafc; padding: 1rem; border-radius: 8px; border-left: 4px solid #3b82f6; margin-bottom: 1.5rem;">{row.get("text", "")}</div>',
            unsafe_allow_html=True
        )

        st.markdown('<p style="color: #1e293b; font-weight: 600; margin-bottom: 0.5rem;">Réponse du système :</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="background: #f0fdf4; padding: 1rem; border-radius: 8px; border-left: 4px solid #10b981;">{row.get("response", "")}</div>',
            unsafe_allow_html=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    colx, coly = st.columns([1, 1], gap="large")
    with colx:
        if st.button(" Effacer les logs de session", use_container_width=True):
            st.session_state.events = []
            st.session_state.chat = []
            st.success("Logs effacés avec succès.")
            st.rerun()
    with coly:
        out = pd.DataFrame(st.session_state.events).to_csv(index=False).encode("utf-8")
        st.download_button("⬇Exporter CSV", out, "events.csv", "text/csv", use_container_width=True)

# =========================
# MAIN ROUTER (MANDATORY)
# =========================
if "auth" not in st.session_state:
    st.session_state.auth = {"logged_in": False, "role": None, "user": None}

if not st.session_state.auth["logged_in"]:
    login_view()
else:
    header_sidebar()
    if st.session_state.auth["role"] == "client":
        client_view()
    else:
        bank_view()
