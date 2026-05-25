"""
AgriGuard — Frontend Streamlit
Lancer : streamlit run frontend/app.py
"""

import streamlit as st
import requests
from PIL import Image
import io
import os

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
API_URL = os.environ.get("AGRIGUARD_API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="AgriGuard – الحارس الزراعي",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

    :root {
        --vert-nuit:   #0d2018;
        --vert-fonce:  #163324;
        --vert-mid:    #1f4d35;
        --vert-vif:    #2e7d52;
        --vert-clair:  #52b788;
        --beige:       #f4ede4;
        --sable:       #e8ddd0;
        --or:          #c9a84c;
        --terre:       #9b6b47;
        --blanc:       #fdfaf6;
        --texte:       #1a1a1a;
        --gris:        #6b7280;
        --rouge-soft:  #dc6b6b;
        --jaune-soft:  #d4a843;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: var(--beige);
        color: var(--texte);
    }

    .stApp {
        background: var(--beige);
    }

    /* ── Header ─────────────────────────────────────────────── */
    .agriguard-header {
        background: linear-gradient(160deg, var(--vert-nuit) 0%, var(--vert-fonce) 55%, var(--vert-mid) 100%);
        padding: 2.5rem 3rem 2rem;
        border-radius: 0 0 2.5rem 2.5rem;
        margin: -1rem -1rem 2rem -1rem;
        position: relative;
        overflow: hidden;
        box-shadow: 0 12px 40px rgba(13,32,24,0.25);
    }

    .agriguard-header::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 280px; height: 280px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(201,168,76,0.12) 0%, transparent 70%);
    }

    .agriguard-header::after {
        content: '';
        position: absolute;
        bottom: -40px; left: 10%;
        width: 180px; height: 180px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(82,183,136,0.08) 0%, transparent 70%);
    }

    .header-eyebrow {
        font-size: 0.72rem;
        font-weight: 500;
        letter-spacing: 0.18em;
        text-transform: uppercase;
        color: var(--vert-clair);
        margin: 0 0 0.5rem;
        position: relative; z-index: 1;
    }

    .header-title-fr {
        font-family: 'Playfair Display', serif;
        font-size: 2.8rem;
        font-weight: 900;
        color: var(--blanc);
        margin: 0;
        line-height: 1.05;
        position: relative; z-index: 1;
    }

    .header-title-ar {
        font-size: 1.5rem;
        font-weight: 300;
        color: var(--or);
        margin: 0.4rem 0 0;
        direction: rtl;
        position: relative; z-index: 1;
    }

    .header-dot {
        display: inline-block;
        width: 8px; height: 8px;
        background: var(--vert-clair);
        border-radius: 50%;
        margin: 0 6px;
        animation: pulse-dot 2s infinite;
    }

    @keyframes pulse-dot {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%       { opacity: 0.5; transform: scale(0.7); }
    }

    /* ── Cards ───────────────────────────────────────────────── */
    .card {
        background: var(--blanc);
        border-radius: 1.4rem;
        padding: 1.8rem;
        box-shadow: 0 2px 20px rgba(13,32,24,0.06);
        border: 1px solid rgba(46,125,82,0.10);
        margin-bottom: 1.2rem;
    }

    .card-result {
        background: var(--blanc);
        border-radius: 1.4rem;
        padding: 2rem;
        box-shadow: 0 4px 28px rgba(13,32,24,0.10);
        border-top: 4px solid var(--vert-vif);
        margin-bottom: 1.2rem;
    }

    /* ── Badge culture ───────────────────────────────────────── */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.9rem;
        border-radius: 99px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 0.8rem;
    }
    .badge-rice     { background:#d4edda; color:#1a5c2e; }
    .badge-sorghum  { background:#fff3cd; color:#7d5a00; }
    .badge-tomato   { background:#ffe0e0; color:#8b1a1a; }
    .badge-unknown  { background:#e9ecef; color:#495057; }

    /* ── Confidence bar ──────────────────────────────────────── */
    .conf-track {
        background: #e8e8e8;
        border-radius: 99px;
        height: 8px;
        overflow: hidden;
        margin: 0.4rem 0 1.2rem;
    }
    .conf-fill {
        height: 100%;
        border-radius: 99px;
        background: linear-gradient(90deg, var(--vert-vif), var(--or));
        transition: width 1s ease;
    }

    /* ── Treatment boxes ─────────────────────────────────────── */
    .tbox {
        border-radius: 1rem;
        padding: 1.2rem 1.4rem;
        margin-bottom: 0.8rem;
        border-left: 4px solid;
    }
    .tbox-sain     { background:#edf7f0; border-color:#2e7d52; }
    .tbox-bacterie { background:#fffbea; border-color:#c9a84c; }
    .tbox-insecte  { background:#fff1e8; border-color:#9b6b47; }
    .tbox-fongique { background:#f0f4ff; border-color:#5a7fcc; }

    .tbox-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: var(--gris);
        margin-bottom: 0.4rem;
    }

    .tbox-text {
        font-size: 0.95rem;
        line-height: 1.7;
        color: var(--texte);
    }

    .tbox-text-ar {
        direction: rtl;
        text-align: right;
        font-size: 1rem;
        line-height: 1.9;
    }

    /* ── Nom maladie ─────────────────────────────────────────── */
    .disease-name {
        font-family: 'Playfair Display', serif;
        font-size: 1.55rem;
        font-weight: 700;
        color: var(--vert-fonce);
        margin-bottom: 0.2rem;
    }

    /* ── Placeholder ─────────────────────────────────────────── */
    .placeholder {
        background: var(--blanc);
        border-radius: 1.4rem;
        padding: 3.5rem 2rem;
        text-align: center;
        box-shadow: 0 2px 16px rgba(13,32,24,0.05);
        border: 2px dashed rgba(46,125,82,0.2);
        color: var(--gris);
    }

    /* ── Language buttons ────────────────────────────────────── */
    .stButton > button {
        background: var(--vert-mid);
        color: white;
        border: none;
        border-radius: 99px;
        padding: 0.45rem 1.3rem;
        font-size: 0.85rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        transition: background 0.2s, transform 0.15s;
        box-shadow: 0 2px 10px rgba(31,77,53,0.25);
    }
    .stButton > button:hover {
        background: var(--vert-vif);
        transform: translateY(-1px);
    }

    /* ── Uploader ────────────────────────────────────────────── */
    div[data-testid="stFileUploader"] {
        background: var(--beige);
        border: 2px dashed rgba(46,125,82,0.4);
        border-radius: 1rem;
        padding: 0.5rem;
    }

    /* ── Demo banner ─────────────────────────────────────────── */
    .demo-banner {
        background: linear-gradient(90deg, #fff8e1, #fffde7);
        border: 1px solid var(--or);
        border-radius: 0.7rem;
        padding: 0.6rem 1rem;
        font-size: 0.82rem;
        color: #7d5a00;
        margin-bottom: 1rem;
        text-align: center;
    }

    /* ── Separator ───────────────────────────────────────────── */
    hr { border-color: rgba(46,125,82,0.12); }

    footer, #MainMenu, header { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="agriguard-header">
        <p class="header-eyebrow"><span class="header-dot"></span> Système de diagnostic phytosanitaire</p>
        <p class="header-title-fr">🌾 AgriGuard</p>
        <p class="header-title-ar">الحارس الزراعي</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sélecteur de langue
# ---------------------------------------------------------------------------
if "langue" not in st.session_state:
    st.session_state.langue = "FR"

col_l1, col_l2, col_l3 = st.columns([6, 1, 1])
with col_l2:
    if st.button("🇫🇷 FR"):
        st.session_state.langue = "FR"
with col_l3:
    if st.button("🇲🇦 AR"):
        st.session_state.langue = "AR"

AR = st.session_state.langue == "AR"

# ---------------------------------------------------------------------------
# Layout principal
# ---------------------------------------------------------------------------
col_g, col_d = st.columns([1, 1], gap="large")

# ── Colonne gauche : upload ─────────────────────────────────────────────────
with col_g:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    if AR:
        st.markdown("### 📷 رفع صورة النبات")
    else:
        st.markdown("### 📷 Charger une image")

    fichier = st.file_uploader(
        "image",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed",
    )

    if fichier is not None:
        img_pil = Image.open(fichier)
        st.image(img_pil, use_column_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    analyser = False
    if fichier is not None:
        label_btn = "تحليل الصورة 🔍" if AR else "Analyser l'image 🔍"
        analyser = st.button(label_btn, use_container_width=True)

# ── Colonne droite : résultats ──────────────────────────────────────────────
with col_d:
    if analyser and fichier is not None:
        with st.spinner("Analyse en cours…" if not AR else "جارٍ التحليل…"):
            try:
                fichier.seek(0)
                reponse = requests.post(
                    f"{API_URL}/predict",
                    files={
                        "fichier": (
                            fichier.name,
                            fichier.read(),
                            fichier.type,
                        )
                    },
                    timeout=30,
                )
                reponse.raise_for_status()
                res = reponse.json()

                classe       = res["classe"]
                confiance    = res["confiance"]
                trt          = res["traitement_ar"] if AR else res["traitement_fr"]
                conseils     = res["conseils_preventifs"]
                mode_demo    = res.get("mode_demo", False)

                # Dériver culture & maladie
                culture_raw = classe.split("___")[0].split("_")[0]  # Rice / Sorghum / Tomato
                maladie_raw = (
                    classe.replace(f"{culture_raw}___", "")
                         .replace(f"{culture_raw}_", "")
                         .replace("_", " ")
                )

                # Badge couleur
                badge_cls = {
                    "Rice": "badge-rice",
                    "Sorghum": "badge-sorghum",
                    "Tomato": "badge-tomato",
                }.get(culture_raw, "badge-unknown")

                # Style boîte traitement
                est_sain     = "healthy" in classe.lower()
                est_bact     = "bacterial" in classe.lower() or "blight" in classe.lower()
                est_insecte  = "hispa" in classe.lower() or "dead_heart" in classe.lower()

                tbox_cls = (
                    "tbox-sain"     if est_sain    else
                    "tbox-bacterie" if est_bact    else
                    "tbox-insecte"  if est_insecte else
                    "tbox-fongique"
                )

                if mode_demo:
                    st.markdown(
                        '<div class="demo-banner">⚠️ Mode démo — modèle non chargé, résultats simulés</div>'
                        if not AR else
                        '<div class="demo-banner">⚠️ وضع تجريبي — النموذج غير محمّل، النتائج وهمية</div>',
                        unsafe_allow_html=True,
                    )

                st.markdown('<div class="card-result">', unsafe_allow_html=True)

                st.markdown(
                    f'<span class="badge {badge_cls}">{culture_raw}</span>',
                    unsafe_allow_html=True,
                )

                if AR:
                    st.markdown(
                        f'<p class="disease-name tbox-text-ar">{maladie_raw}</p>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**نسبة الثقة:** {confiance}%")
                else:
                    st.markdown(
                        f'<p class="disease-name">{maladie_raw}</p>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Confiance :** {confiance}%")

                st.markdown(
                    f'<div class="conf-track"><div class="conf-fill" style="width:{confiance}%"></div></div>',
                    unsafe_allow_html=True,
                )

                # Boîte traitement
                texte_cls = "tbox-text-ar" if AR else "tbox-text"
                lbl_trt  = "💊 التوصية العلاجية" if AR else "💊 Traitement recommandé"
                lbl_prv  = "🛡️ نصائح وقائية"    if AR else "🛡️ Conseils préventifs"

                st.markdown(
                    f"""
                    <div class="tbox {tbox_cls}">
                        <div class="tbox-label">{lbl_trt}</div>
                        <div class="{texte_cls}">{trt}</div>
                    </div>
                    <div class="tbox tbox-fongique" style="border-color:#aaa; background:#f8f8f8;">
                        <div class="tbox-label">{lbl_prv}</div>
                        <div class="{texte_cls}">{conseils}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown("</div>", unsafe_allow_html=True)

            except requests.exceptions.ConnectionError:
                msg = (
                    f"❌ Impossible de joindre l'API ({API_URL}). "
                    "Vérifiez que le backend tourne : `uvicorn backend.app:app --port 8000`"
                    if not AR else
                    f"❌ تعذّر الاتصال بالخادم ({API_URL}). تأكد من تشغيل الخادم الخلفي."
                )
                st.error(msg)
            except requests.exceptions.HTTPError as e:
                st.error(f"Erreur HTTP {e.response.status_code} : {e.response.text}")
            except Exception as e:
                st.error(f"Erreur inattendue : {e}" if not AR else f"خطأ غير متوقع: {e}")

    elif fichier is None:
        st.markdown(
            """
            <div class="placeholder">
                <div style="font-size:3.5rem; margin-bottom:1rem;">🔬</div>
                <p style="font-size:1rem; font-weight:300; margin:0;">
                    Les résultats apparaîtront ici<br>
                    <span style="direction:rtl; display:block; margin-top:0.4rem;
                                 font-size:0.9rem; color:#9ca3af;">
                        ستظهر النتائج هنا
                    </span>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; color:#9ca3af; font-size:0.78rem; padding:0.8rem 0 2rem;">
        AgriGuard  Détection intelligente des maladies agricoles
        · الكشف الذكي عن أمراض المحاصيل
    </div>
    """,
    unsafe_allow_html=True,
)