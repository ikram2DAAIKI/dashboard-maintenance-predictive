# -*- coding: utf-8 -*-
"""
Dashboard Maintenance Prédictive — Station de Remplissage Industrielle

"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import joblib
import os
import time
import requests
import json
from datetime import datetime, timedelta

# ═══════════════════════════════════════════════════════════════
# CONFIG
# ═══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Maintenance Prédictive  | ZONE DE REMPLISSAGE",
    page_icon="renault.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ═══════════════════════════════════════════════════════════════
# CSS — Design Renault Group : gris clair + touches jaune
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

.stApp {
    background: #e5e7eb !important;
    font-family: 'Inter', sans-serif;
}
[data-testid="stSidebar"] {
    background: #1a1a2e !important;
    border-right: 3px solid #f5c518;
}
[data-testid="stSidebar"] * { color: #e5e7eb !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stToggle label { color: #9ca3af !important; font-size: 0.78rem !important; }

[data-testid="metric-container"] {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 20px !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    border-left: 4px solid #f5c518;
}
[data-testid="metric-container"] label {
    color: #6b7280 !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.9rem !important;
    font-weight: 700 !important;
    color: #1a1a2e !important;
}
[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 0.8rem !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: #ffffff;
    border-radius: 10px;
    gap: 6px;
    padding: 6px;
    border-bottom: none;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.stTabs [data-baseweb="tab"] {
    color: #6b7280 !important;
    font-size: 0.82rem;
    font-weight: 500;
    padding: 8px 18px;
    border-radius: 8px;
}
.stTabs [aria-selected="true"] {
    background: #1a1a2e !important;
    color: #f5c518 !important;
    font-weight: 700 !important;
}

.card {
    background: #ffffff;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    border: 1px solid #f3f4f6;
}
.card-dark {
    background: #1a1a2e;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 16px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.18);
}

.header-main {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
    border-radius: 14px;
    padding: 24px 32px;
    margin-bottom: 24px;
    border-left: 5px solid #f5c518;
    box-shadow: 0 4px 24px rgba(0,0,0,0.15);
}

.section-title {
    font-size: 0.72rem;
    font-weight: 700;
    color: #6b7280;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    margin: 20px 0 12px 0;
    padding-left: 10px;
    border-left: 3px solid #f5c518;
}

.alert-crit {
    background: linear-gradient(135deg, #fff1f2, #ffe4e6);
    border-left: 4px solid #ef4444;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 6px 0;
    font-size: 0.84rem;
    color: #1f2937;
}
.alert-warn {
    background: linear-gradient(135deg, #fffbeb, #fef3c7);
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 6px 0;
    font-size: 0.84rem;
    color: #1f2937;
}
.alert-info {
    background: linear-gradient(135deg, #eff6ff, #dbeafe);
    border-left: 4px solid #3b82f6;
    border-radius: 8px;
    padding: 14px 18px;
    margin: 6px 0;
    font-size: 0.84rem;
    color: #1f2937;
}

.badge-ok   { background:#dcfce7; color:#166534; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:700; }
.badge-warn { background:#fef3c7; color:#92400e; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:700; }
.badge-crit { background:#fee2e2; color:#991b1b; padding:3px 10px; border-radius:20px; font-size:0.72rem; font-weight:700; }
.badge-sim  { background:#fef3c7; color:#92400e; padding:4px 12px; border-radius:20px; font-size:0.75rem; font-weight:700; border:1px dashed #f59e0b; }

.stButton > button {
    background: #f5c518 !important;
    color: #1a1a2e !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    padding: 8px 20px !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: #e6b800 !important;
    box-shadow: 0 4px 12px rgba(245,197,24,0.35) !important;
}

[data-testid="stDataFrame"] {
    background: #ffffff;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}

hr { border-color: #e5e7eb !important; }
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #e5e7eb; }
::-webkit-scrollbar-thumb { background: #9ca3af; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# CONSTANTES & CONFIG MÉTIER
# ═══════════════════════════════════════════════════════════════
EQUIPEMENTS = ["Pompe Vide CA", "Vanne YV165AC/YD164AC", "Vannes YV122BK / YV124BK",
               "Pompe VP1CL / VP2CL", "Vanne V3CL (Glycol)", "Vannes YV541/542" , "Réservoir Glycol/ Niveau SL0CL"]

CAPTEURS_AFFICHAGE = [
    "Température (°C)", "Vibration (mm/s)", "Pression (bar)",
    "Courant (A)", "Tension (V)", "Bruit (dB)", "Charge (%)"
]

MODEL_FEATURES = [
    "Température (°C)", "Vibration (mm/s)", "Pression (bar)",
    "Courant (A)", "Tension (V)", "Bruit (dB)", "Charge (%)",
    "Température (°C)_moy_5", "Vibration (mm/s)_moy_5", "Pression (bar)_moy_5",
    "Courant (A)_moy_5",
    "Température (°C)_std_5", "Vibration (mm/s)_std_5",
    "zscore_Température (°C)", "zscore_Vibration (mm/s)", "zscore_Pression (bar)",
    "zscore_Courant (A)",
    "heure", "jour_semaine"
]

CAPTEURS_ROLLING = [
    "Température (°C)", "Vibration (mm/s)", "Pression (bar)", "Courant (A)"
]

SEUILS = {
    "Température (°C)":  {"warn": 70,   "crit": 85},
    "Vibration (mm/s)":  {"warn": 5.0,  "crit": 8.0},
    "Pression (bar)":    {"warn": 3.5,  "crit": 2.5},
    "Courant (A)":       {"warn": 12,   "crit": 15},
    "Tension (V)":       {"warn": 400,  "crit": 385},
    "Bruit (dB)":        {"warn": 80,   "crit": 88},
    "Charge (%)":        {"warn": 85,   "crit": 95},
}
CAPTEURS_INVERSES = {"Pression (bar)", "Tension (V)"}

MODEL_PATH = "xgboost_model.pkl"

# ── CONFIGURATION WEBHOOK N8N ──
WEBHOOK_URL = "https://daaiki.app.n8n.cloud/webhook/alertes-maintenance"
WEBHOOK_TIMEOUT = 10

LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#374151", size=11),
    margin=dict(l=10, r=15, t=35, b=10),
)

N_HIST = 80

def sec(txt):
    st.markdown(f"<div class='section-title'>{txt}</div>", unsafe_allow_html=True)

def rgba(h, a=0.12):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{a})"


# ═══════════════════════════════════════════════════════════════
# ═══ FONCTIONS N8N WEBHOOK ═══
# ═══════════════════════════════════════════════════════════════

def envoyer_alerte_n8n(payload: dict) -> dict:
    """
    Envoie une alerte critique vers le webhook n8n via HTTP POST.
    """
    try:
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "MaintenancePredictive/1.0"
        }
        response = requests.post(
            WEBHOOK_URL,
            json=payload,
            headers=headers,
            timeout=WEBHOOK_TIMEOUT
        )
        if response.status_code in (200, 201, 202):
            return {
                "success": True,
                "status_code": response.status_code,
                "message": f"Webhook OK ({response.status_code})"
            }
        else:
            return {
                "success": False,
                "status_code": response.status_code,
                "message": f"Erreur webhook: {response.status_code} - {response.text[:200]}"
            }
    except requests.exceptions.ConnectionError:
        return {"success": False, "status_code": 0, "message": "Connexion refusee — n8n n'est pas accessible"}
    except requests.exceptions.Timeout:
        return {"success": False, "status_code": 0, "message": f"Timeout apres {WEBHOOK_TIMEOUT}s"}
    except Exception as e:
        return {"success": False, "status_code": 0, "message": f"Exception: {str(e)}"}


def construire_payload_n8n(alerte: dict) -> dict:
    """
    Construit le payload JSON standardise pour le webhook n8n.
    """
    ts = alerte.get("Timestamp")
    if ts is not None:
        if isinstance(ts, pd.Timestamp):
            timestamp_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        elif isinstance(ts, datetime):
            timestamp_str = ts.strftime("%Y-%m-%d %H:%M:%S")
        else:
            timestamp_str = str(ts)[:19]
    else:
        timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return {
        "equipement": str(alerte.get("Equipement", "Inconnu")),
        "etat": str(alerte.get("Etat", "Non defini")),
        "cause": str(alerte.get("Cause", "—")),
        "temperature": float(alerte.get("Temperature (°C)", 0)) if alerte.get("Temperature (°C)") is not None else 0.0,
        "vibration": float(alerte.get("Vibration (mm/s)", 0)) if alerte.get("Vibration (mm/s)") is not None else 0.0,
        "pression": float(alerte.get("Pression (bar)", 0)) if alerte.get("Pression (bar)") is not None else 0.0,
        "courant": float(alerte.get("Courant (A)", 0)) if alerte.get("Courant (A)") is not None else 0.0,
        "timestamp": timestamp_str
    }


def est_alerte_deja_envoyee(alerte: dict, historique: set) -> bool:
    """
    Verifie si une alerte a deja ete envoyee (anti-duplication).
    """
    ts = alerte.get("Timestamp")
    if ts is not None:
        if isinstance(ts, (pd.Timestamp, datetime)):
            ts_key = ts.strftime("%Y%m%d%H%M")
        else:
            ts_key = str(ts)[:16].replace("-", "").replace(" ", "").replace(":", "")
    else:
        ts_key = datetime.now().strftime("%Y%m%d%H%M")

    cle_unique = f"{alerte.get('Equipement', 'UNK')}|{alerte.get('Cause', 'UNK')}|{ts_key}"

    if cle_unique in historique:
        return True

    historique.add(cle_unique)
    return False


def envoyer_alertes_critiques_n8n(alertes_critiques: list, historique_envoi: set, activer_envoi: bool) -> list:
    """
    Envoie uniquement les alertes critiques vers n8n avec anti-duplication.
    """
    logs = []

    if not activer_envoi:
        logs.append({
            "alerte": "GLOBAL",
            "result": {"success": False, "message": "Envoi desactive par l'utilisateur"}
        })
        return logs

    if not alertes_critiques:
        logs.append({
            "alerte": "GLOBAL",
            "result": {"success": True, "message": "Aucune alerte critique a envoyer"}
        })
        return logs

    for alerte in alertes_critiques:
        if est_alerte_deja_envoyee(alerte, historique_envoi):
            logs.append({
                "alerte": alerte.get("Equipement", "?"),
                "result": {"success": True, "message": "Alerte deja envoyee (deduplication)"}
            })
            continue

        payload = construire_payload_n8n(alerte)
        result = envoyer_alerte_n8n(payload)

        logs.append({
            "alerte": f"{alerte.get('Equipement', '?')} — {alerte.get('Etat', '?')}",
            "result": result
        })

    return logs


# ═══════════════════════════════════════════════════════════════
# SESSION STATE
# ═══════════════════════════════════════════════════════════════
for k, v in [
    ("auto_refresh", False),
    ("refresh_count", 0),
    ("mode_simulation", True),
    ("alertes_envoyees_n8n", set()),
    ("envoi_n8n_actif", False),
    ("logs_n8n", []),
]:
    if k not in st.session_state:
        st.session_state[k] = v


# ═══════════════════════════════════════════════════════════════
# CALCUL DES FEATURES MODELE
# ═══════════════════════════════════════════════════════════════
def calculer_features_model(df: pd.DataFrame) -> pd.DataFrame:
    groupes = []
    for eq, grp in df.groupby("Equipement"):
        grp = grp.copy().reset_index(drop=True)
        for cap in CAPTEURS_ROLLING:
            if cap in grp.columns:
                grp[f"{cap}_moy_5"] = grp[cap].rolling(5, min_periods=1).mean().round(3)
                grp[f"{cap}_std_5"] = grp[cap].rolling(5, min_periods=1).std().fillna(0).round(3)
        for cap in CAPTEURS_ROLLING:
            if cap in grp.columns:
                mu, sigma = grp[cap].mean(), grp[cap].std()
                grp[f"zscore_{cap}"] = ((grp[cap] - mu) / sigma).round(3) if sigma > 0 else 0.0
        grp["heure"]        = grp["Timestamp"].dt.hour
        grp["jour_semaine"] = grp["Timestamp"].dt.dayofweek
        groupes.append(grp)
    return pd.concat(groupes).sort_values("Timestamp").reset_index(drop=True)


# ═══════════════════════════════════════════════════════════════
# CALCUL PROBABILITE SANS MODELE (fallback heuristique)
# ═══════════════════════════════════════════════════════════════
def _calc_proba_heuristique(df: pd.DataFrame) -> pd.Series:
    scores = []
    for _, row in df.iterrows():
        s = 0.0
        for cap, w in [("Température (°C)", 0.25), ("Vibration (mm/s)", 0.25),
                       ("Courant (A)", 0.15), ("Bruit (dB)", 0.10), ("Charge (%)", 0.10)]:
            if cap in row and not pd.isna(row[cap]):
                warn = SEUILS[cap]["warn"]
                crit = SEUILS[cap]["crit"]
                val  = row[cap]
                if val >= crit:
                    s += w * 1.0
                elif val >= warn:
                    s += w * ((val - warn) / (crit - warn)) * 0.7
        for cap, w in [("Pression (bar)", 0.10), ("Tension (V)", 0.05)]:
            if cap in row and not pd.isna(row[cap]):
                warn = SEUILS[cap]["warn"]
                crit = SEUILS[cap]["crit"]
                val  = row[cap]
                if val <= crit:
                    s += w * 1.0
                elif val <= warn:
                    s += w * ((warn - val) / (warn - crit)) * 0.7
        if "_degradation" in row:
            s = s * 0.6 + row["_degradation"] * 0.4
        scores.append(min(s, 1.0))
    return pd.Series(scores, index=df.index)

# ═══════════════════════════════════════════════════════════════
# CHARGEMENT DONNEES REELLES
# ═══════════════════════════════════════════════════════════════
def _charger_donnees_reelles() -> pd.DataFrame | None:
    for path in ["station_data.csv", "station_data.xlsx", "Dataset_Maintenance.xlsx"]:
        if not os.path.exists(path):
            continue
        try:
            if path.endswith(".csv"):
                df = pd.read_csv(path, parse_dates=True)
            else:
                df = pd.read_excel(path)
            df.columns = [c.strip() for c in df.columns]
            ts_candidates = ["Timestamp", "timestamp", "Date", "date", "datetime"]
            for tc in ts_candidates:
                if tc in df.columns:
                    df.rename(columns={tc: "Timestamp"}, inplace=True)
                    break
            if "Timestamp" not in df.columns:
                df["Timestamp"] = pd.date_range(end=datetime.now(), periods=len(df), freq="10min")
            eq_candidates = ["Equipement", "Equipement", "Equipment", "equipement"]
            for ec in eq_candidates:
                if ec in df.columns:
                    df.rename(columns={ec: "Equipement"}, inplace=True)
                    break
            if "Equipement" not in df.columns:
                df["Equipement"] = EQUIPEMENTS[0]
            df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
            df = df.dropna(subset=["Timestamp"]).drop_duplicates().sort_values("Timestamp").reset_index(drop=True)
            defaults = {
                "Température (°C)": 55, "Vibration (mm/s)": 2.0, "Pression (bar)": 5.0,
                "Courant (A)": 8.0, "Tension (V)": 410, "Bruit (dB)": 68, "Charge (%)": 60
            }
            for col, val in defaults.items():
                if col not in df.columns:
                    df[col] = val + np.random.normal(0, val * 0.04, len(df))
            return df
        except Exception:
            continue
    return None


# ═══════════════════════════════════════════════════════════════
# PIPELINE PRINCIPAL
# ═══════════════════════════════════════════════════════════════
@st.cache_data(ttl=30)
def charger_donnees(mode_simulation: bool, sim_seed: int = 0):
    source = "simulation"
    if not mode_simulation:
        df_raw = _charger_donnees_reelles()
        if df_raw is not None:
            source = "reel"
        else:
            df_raw = _generer_simulation(seed=sim_seed)
            source = "simulation (fallback)"
    else:
        df_raw = _generer_simulation(seed=sim_seed)
    df = calculer_features_model(df_raw)
    modele_charge = False
    if os.path.exists(MODEL_PATH):
        try:
            model = joblib.load(MODEL_PATH)
            feats_dispo = [f for f in MODEL_FEATURES if f in df.columns]
            if len(feats_dispo) == model.n_features_in_:
                X = df[feats_dispo].fillna(0)
                df["probabilite_panne"] = model.predict_proba(X)[:, 1]
                modele_charge = True
        except Exception:
            pass
    if not modele_charge:
        df["probabilite_panne"] = _calc_proba_heuristique(df)
    df["prediction"] = (df["probabilite_panne"] > 0.5).astype(int)
    df["niveau_risque"] = pd.cut(
        df["probabilite_panne"],
        bins=[0, .35, .65, 1.],
        labels=["OK", "Warning", "Critique"]
    ).astype(str)
    def top_cause(row):
        scores = {}
        for cap in CAPTEURS_AFFICHAGE:
            if cap not in row or pd.isna(row[cap]):
                continue
            s_warn = SEUILS.get(cap, {}).get("warn")
            s_crit = SEUILS.get(cap, {}).get("crit")
            if s_warn is None:
                continue
            val = row[cap]
            if cap in CAPTEURS_INVERSES:
                scores[cap] = (s_warn - val) / max(s_warn - s_crit, 1)
            else:
                scores[cap] = (val - s_warn) / max(s_crit - s_warn, 1)
        return max(scores, key=scores.get) if scores else "—"
    df["top_cause"] = df.apply(top_cause, axis=1)
    df["source"]    = source
    return df, source, modele_charge


# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════
def get_last(df, eq):
    sub = df[df["Equipement"] == eq]
    return sub.iloc[-1] if len(sub) > 0 else None

def status_color(niv):
    return {"OK": "#16a34a", "Warning": "#f59e0b", "Critique": "#ef4444"}.get(niv, "#6b7280")

def status_icon(niv):
    return {"OK": "🟢", "Warning": "🟡", "Critique": "🔴"}.get(niv, "⚪")

def temps_restant(proba):
    if proba < 0.35: return "> 30 jours"
    elif proba < 0.50: return "15–30 jours"
    elif proba < 0.65: return "7–15 jours"
    elif proba < 0.80: return "2–7 jours"
    else: return "< 48 heures"

def badge_source(source):
    if "reel" in source:
        return "<span style='background:#dcfce7;color:#166534;padding:4px 12px;border-radius:20px;font-size:0.72rem;font-weight:700;'>● DONNEES REELLES</span>"
    else:
        return "<span class='badge-sim'>.</span>"


# ═══════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════
with st.sidebar:

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        st.image("renault.png", width=80)

    st.markdown("""
    <div style='text-align:center; padding:10px 0 24px;'>
        <div style='font-size:2.1rem;font-weight:800;color:#f5c518;letter-spacing:0.05em;margin-top:6px;'>
            RENAULT
        </div>
        <div style='font-size:1.1rem;color:#9ca3af;letter-spacing:0.2em;margin-top:4px;'>
           Somaca
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<div style='font-size:0.68rem;color:#9ca3af;letter-spacing:0.15em;font-weight:600;'>🔧 FILTRES</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    eq_select    = st.selectbox("Équipement", ["Tous"] + EQUIPEMENTS)
    risk_filter  = st.multiselect("Niveau de risque", ["OK", "Warning", "Critique"], default=["OK", "Warning", "Critique"])
    seuil_alerte = st.slider("Seuil alerte  (%)", 30, 90, 65, 5)

    st.markdown("---")
    st.markdown("<br>", unsafe_allow_html=True)

    mode_simulation = st.toggle("Mode Simulation", value=st.session_state.mode_simulation)
    st.session_state.mode_simulation = mode_simulation

    if mode_simulation:
        sim_seed = st.slider("Graine simulation", 0, 999, 42, 1,
                             help="Changer la graine pour obtenir un scénario différent")

    else:
        sim_seed = 42
        st.markdown("""
        <div style='font-size:0.72rem;color:#9ca3af;margin-top:4px;'>
            Lecture depuis <b>station_data.csv</b> ou <b>.xlsx</b>.<br>
            Fallback auto vers simulation si absent.
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("<div style='font-size:0.68rem;color:#9ca3af;letter-spacing:0.15em;font-weight:600;'>⚡ RAFRAÎCHISSEMENT</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    auto_refresh = st.toggle("Auto-refresh (30s)", value=st.session_state.auto_refresh)
    st.session_state.auto_refresh = auto_refresh

    if st.button("🔄 Actualiser maintenant"):
        st.cache_data.clear()
        st.rerun()

    

# ═══════════════════════════════════════════════════════════════
# CHARGEMENT
# ═══════════════════════════════════════════════════════════════
df, source_label, modele_charge = charger_donnees(mode_simulation, sim_seed if mode_simulation else 42)
equipements = sorted(df["Equipement"].unique().tolist())

# Sidebar — stats bas
with st.sidebar:
    model_badge = "XGBoost ✅" if modele_charge else "Heuristique ⚠️"
    st.markdown("---")
    st.markdown(f"""
    <div style='font-size:0.62rem;color:#6b7280;text-align:center;line-height:2;'>
        {len(equipements)} équipements<br>
        <span style='color:#4b5563;'>{datetime.now().strftime('%d/%m/%Y %H:%M')}</span>
    </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# FILTRAGE
# ─────────────────────────────────────────────
fdf = df.copy()
if eq_select != "Tous":
    fdf = fdf[fdf["Equipement"] == eq_select]
if risk_filter:
    fdf = fdf[fdf["niveau_risque"].isin(risk_filter)]

last_by_eq = {eq: get_last(df, eq) for eq in equipements}


# ═══════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════
n_ok   = sum(1 for r in last_by_eq.values() if r is not None and r["niveau_risque"] == "OK")
n_warn = sum(1 for r in last_by_eq.values() if r is not None and r["niveau_risque"] == "Warning")
n_crit = sum(1 for r in last_by_eq.values() if r is not None and r["niveau_risque"] == "Critique")
health_score = round((n_ok * 100 + n_warn * 55) / max(len(equipements), 1))

source_html = badge_source(source_label)

st.markdown(f"""
<div class='header-main'>
    <div style='display:flex;align-items:center;justify-content:space-between;'>
        <div>
            <div style='font-size:1.5rem;font-weight:800;color:#ffffff;'>
                Maintenance Prédictive <span style='color:#f5c518;'>| Zone de Remplissage</span>
            </div>
            <div style='font-size:0.75rem;color:#9ca3af;margin-top:6px;letter-spacing:0.08em;'>
                CAPTEURS INDUSTRIELS · ANALYSE TEMPS RÉEL · {len(equipements)} ÉQUIPEMENTS
            </div>
        <div style='text-align:right;'>
            <div style='font-size:0.62rem;color:#6b7280;margin-top:2px;'>{datetime.now().strftime('%d %b %Y — %H:%M:%S')}</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "  Vue Globale",
    "  Monitoring Temps Réel",
    "  Prédictions & Risques",
    " Alertes Intelligentes",
])


# ════════════════════════════════════════════════════════════════
# TAB 1 — VUE GLOBALE
# ════════════════════════════════════════════════════════════════
with tab1:

    sec("INDICATEURS GLOBAUX")
    k1, k2, k3, k4, k5 = st.columns(5)

    k1.metric("🟢 Health Score", f"{health_score}%",
              delta="Système nominal" if health_score >= 70 else "Dégradé")
    k2.metric("🟢 Équip. OK",    f"{n_ok}",  delta=f"/ {len(equipements)} total")
    k3.metric("🟡 En Warning",   f"{n_warn}", delta_color="inverse")
    k4.metric("🔴 Critiques",    f"{n_crit}", delta_color="inverse")
    alertes_actives = int((df["probabilite_panne"] >= seuil_alerte / 100).sum())
    k5.metric("⚠️ Alertes Actives", f"{alertes_actives}",
              delta=f"Seuil {seuil_alerte}%", delta_color="inverse")

    st.markdown("<br>", unsafe_allow_html=True)

    col_gauge, col_status = st.columns([1, 2])

    with col_gauge:
        sec("HEALTH SCORE GLOBAL")
        color_hs = "#16a34a" if health_score >= 70 else "#f59e0b" if health_score >= 40 else "#ef4444"
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=health_score,
            delta={"reference": 100, "decreasing": {"color": "#ef4444"}, "suffix": "%"},
            number={"suffix": "%", "font": {"size": 42, "color": color_hs, "family": "Inter"}},
            gauge={
                "axis": {"range": [0, 100], "tickfont": {"color": "#6b7280", "size": 10}},
                "bar":  {"color": color_hs, "thickness": 0.28},
                "bgcolor": "#f3f4f6",
                "steps": [
                    {"range": [0, 40],   "color": "#fee2e2"},
                    {"range": [40, 70],  "color": "#fef3c7"},
                    {"range": [70, 100], "color": "#dcfce7"},
                ],
                "threshold": {"line": {"color": "#1a1a2e", "width": 3}, "thickness": 0.8, "value": 70},
            }
        ))
        fig_gauge.update_layout(**LAYOUT, height=260)
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col_status:
        sec("ÉTAT PAR ÉQUIPEMENT")
        for eq in equipements:
            last = last_by_eq.get(eq)
            if last is None:
                continue
            niv       = last["niveau_risque"]
            proba     = last["probabilite_panne"] * 100
            cause     = last.get("top_cause", "—")
            col_eq    = status_color(niv)
            icon      = status_icon(niv)
            badge_cls = f"badge-{'ok' if niv == 'OK' else 'warn' if niv == 'Warning' else 'crit'}"
            st.markdown(f"""
            <div style='background:#fff;border-radius:10px;padding:12px 18px;margin:5px 0;
                        border:1px solid #e5e7eb;border-left:4px solid {col_eq};
                        display:flex;align-items:center;justify-content:space-between;'>
                <div>
                    <span style='font-weight:700;color:#1a1a2e;font-size:0.88rem;'>{icon} {eq}</span>
                    <span style='color:#6b7280;font-size:0.75rem;margin-left:12px;'>Cause : {cause}</span>
                </div>
                <div style='display:flex;align-items:center;gap:12px;'>
                    <span style='font-size:0.82rem;font-weight:700;color:{col_eq};'>{proba:.1f}%</span>
                    <span class='{badge_cls}'>{niv}</span>
                </div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    sec("DISTRIBUTION DES NIVEAUX DE RISQUE")
    col_pie, col_bar = st.columns(2)

    with col_pie:
        rc = df.groupby("niveau_risque")["probabilite_panne"].count().reset_index()
        rc.columns = ["niveau", "count"]
        colors_map = {"OK": "#16a34a", "Warning": "#f59e0b", "Critique": "#ef4444"}
        fig_pie = go.Figure(go.Pie(
            labels=rc["niveau"], values=rc["count"], hole=0.62,
            marker=dict(colors=[colors_map.get(l, "#888") for l in rc["niveau"]],
                        line=dict(color="#e5e7eb", width=2)),
            textfont=dict(family="Inter", size=11)))
        fig_pie.update_layout(**LAYOUT, height=260, showlegend=True,
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#374151")),
            annotations=[dict(
                text=f"<b>{len(df):,}</b><br><span style='font-size:10px'>obs.</span>",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16, color="#1a1a2e", family="Inter"))])
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_bar:
        eq_risk = df.groupby("Equipement")["probabilite_panne"].mean().reset_index()
        eq_risk["pct"] = eq_risk["probabilite_panne"] * 100
        eq_risk = eq_risk.sort_values("pct", ascending=True)
        bar_cols = ["#ef4444" if v >= seuil_alerte else "#f59e0b" if v >= 35 else "#16a34a"
                    for v in eq_risk["pct"]]
        fig_bar2 = go.Figure(go.Bar(
            x=eq_risk["pct"], y=eq_risk["Equipement"], orientation="h",
            marker=dict(color=bar_cols),
            text=[f"{v:.1f}%" for v in eq_risk["pct"]],
            textposition="outside",
            textfont=dict(family="Inter", color="#374151", size=11)))
        fig_bar2.add_vline(x=seuil_alerte, line_dash="dash", line_color="#ef4444", opacity=0.7,
                           annotation_text=f"Seuil {seuil_alerte}%",
                           annotation_font_color="#ef4444")
        fig_bar2.update_layout(**LAYOUT, height=260,
            xaxis=dict(gridcolor="#e5e7eb", range=[0, 105], title="Risque moyen (%)"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig_bar2, use_container_width=True)


# ════════════════════════════════════════════════════════════════
# TAB 2 — MONITORING TEMPS RÉEL
# ════════════════════════════════════════════════════════════════
with tab2:
    sec("SÉLECTION ÉQUIPEMENT & CAPTEUR")
    col_eq_sel, col_cap_sel = st.columns([1, 1])
    with col_eq_sel:
        eq_mon  = st.selectbox("Équipement", equipements, key="eq_mon")
    with col_cap_sel:
        cap_mon = st.selectbox("Capteur à zoomer", CAPTEURS_AFFICHAGE, key="cap_mon")

    df_mon = df[df["Equipement"] == eq_mon].tail(N_HIST).copy()

    if len(df_mon) == 0:
        st.warning("Aucune donnée disponible pour cet équipement.")
    else:
        last_mon = df_mon.iloc[-1]
        niv_mon  = last_mon["niveau_risque"]

        sec(f"DERNIÈRE LECTURE — {eq_mon}")
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric(" Température",  f"{last_mon['Température (°C)']:.1f} °C")
        mc2.metric(" Vibration",    f"{last_mon['Vibration (mm/s)']:.2f} mm/s")
        mc3.metric(" Pression",     f"{last_mon['Pression (bar)']:.2f} bar")
        mc4.metric(" Courant",      f"{last_mon['Courant (A)']:.1f} A")

        mc5, mc6, mc7, _ = st.columns(4)
        mc5.metric(" Tension",      f"{last_mon['Tension (V)']:.0f} V")
        mc6.metric("Bruit",        f"{last_mon['Bruit (dB)']:.1f} dB")
        mc7.metric("Charge",       f"{last_mon['Charge (%)']:.1f} %")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Graphiques 4 capteurs principaux ──
        sec("COURBES CAPTEURS — HISTORIQUE")
        fig_multi = make_subplots(
            rows=2, cols=2,
            subplot_titles=["Température (°C)", "Vibration (mm/s)", "Pression (bar)", "Courant (A)"],
            vertical_spacing=0.18, horizontal_spacing=0.10)

        cfg_plots = [
            ("Température (°C)",  "#ef4444", 1, 1, SEUILS["Température (°C)"]["warn"],  SEUILS["Température (°C)"]["crit"]),
            ("Vibration (mm/s)",  "#a855f7", 1, 2, SEUILS["Vibration (mm/s)"]["warn"],  SEUILS["Vibration (mm/s)"]["crit"]),
            ("Pression (bar)",    "#3b82f6", 2, 1, SEUILS["Pression (bar)"]["warn"],    SEUILS["Pression (bar)"]["crit"]),
            ("Courant (A)",       "#f5c518", 2, 2, SEUILS["Courant (A)"]["warn"],       SEUILS["Courant (A)"]["crit"]),
        ]
        for cap, color, row, col, warn, crit in cfg_plots:
            fig_multi.add_trace(go.Scatter(
                x=df_mon["Timestamp"], y=df_mon[cap],
                mode="lines", line=dict(color=color, width=2),
                fill="tozeroy", fillcolor=rgba(color, 0.08),
                showlegend=False), row=row, col=col)
            fig_multi.add_hline(y=warn, line_dash="dot",  line_color="#f59e0b", opacity=0.6, row=row, col=col)
            fig_multi.add_hline(y=crit, line_dash="dash", line_color="#ef4444", opacity=0.7, row=row, col=col)

        fig_multi.update_layout(**LAYOUT, height=420)
        for ann in fig_multi.layout.annotations:
            ann.font.color = "#6b7280"; ann.font.family = "Inter"; ann.font.size = 11
        fig_multi.update_xaxes(gridcolor="#e5e7eb")
        fig_multi.update_yaxes(gridcolor="#e5e7eb")
        st.plotly_chart(fig_multi, use_container_width=True)

        # ── Tension, Bruit, Charge ──
        sec("CAPTEURS COMPLÉMENTAIRES")
        fig_comp = make_subplots(
            rows=1, cols=3,
            subplot_titles=["Tension (V)", "Bruit (dB)", "Charge (%)"],
            horizontal_spacing=0.10)

        cfg_comp = [
            ("Tension (V)", "#06b6d4", 1, 1, SEUILS["Tension (V)"]["warn"],  SEUILS["Tension (V)"]["crit"]),
            ("Bruit (dB)",  "#f97316", 1, 2, SEUILS["Bruit (dB)"]["warn"],   SEUILS["Bruit (dB)"]["crit"]),
            ("Charge (%)",  "#8b5cf6", 1, 3, SEUILS["Charge (%)"]["warn"],   SEUILS["Charge (%)"]["crit"]),
        ]
        for cap, color, row, col, warn, crit in cfg_comp:
            fig_comp.add_trace(go.Scatter(
                x=df_mon["Timestamp"], y=df_mon[cap],
                mode="lines", line=dict(color=color, width=2),
                fill="tozeroy", fillcolor=rgba(color, 0.08),
                showlegend=False), row=row, col=col)
            if cap in CAPTEURS_INVERSES:
                fig_comp.add_hline(y=warn, line_dash="dot",  line_color="#f59e0b", opacity=0.6, row=row, col=col)
                fig_comp.add_hline(y=crit, line_dash="dash", line_color="#ef4444", opacity=0.7, row=row, col=col)
            else:
                fig_comp.add_hline(y=warn, line_dash="dot",  line_color="#f59e0b", opacity=0.6, row=row, col=col)
                fig_comp.add_hline(y=crit, line_dash="dash", line_color="#ef4444", opacity=0.7, row=row, col=col)

        fig_comp.update_layout(**LAYOUT, height=240)
        for ann in fig_comp.layout.annotations:
            ann.font.color = "#6b7280"; ann.font.family = "Inter"; ann.font.size = 11
        fig_comp.update_xaxes(gridcolor="#e5e7eb")
        fig_comp.update_yaxes(gridcolor="#e5e7eb")
        st.plotly_chart(fig_comp, use_container_width=True)

        # ── Zoom capteur sélectionné ──
        sec(f"ZOOM — {cap_mon}")
        seuil_w = SEUILS[cap_mon]["warn"]
        seuil_c = SEUILS[cap_mon]["crit"]
        fig_zoom = go.Figure()
        fig_zoom.add_trace(go.Scatter(
            x=df_mon["Timestamp"], y=df_mon[cap_mon],
            mode="lines+markers",
            line=dict(color="#1a1a2e", width=2.2),
            marker=dict(size=4, color="#1a1a2e"),
            fill="tozeroy", fillcolor=rgba("#1a1a2e", 0.05),
            name=cap_mon))

        y_max = df_mon[cap_mon].max() * 1.15 if len(df_mon) > 0 else seuil_c * 1.2

        if cap_mon in CAPTEURS_INVERSES:
            fig_zoom.add_hrect(y0=seuil_c, y1=seuil_w,
                               fillcolor=rgba("#f59e0b", 0.12), line_width=0,
                               annotation_text="⚠️ Warning")
            fig_zoom.add_hrect(y0=0, y1=seuil_c,
                               fillcolor=rgba("#ef4444", 0.10), line_width=0,
                               annotation_text="🔴 Critique")
        else:
            fig_zoom.add_hrect(y0=seuil_w, y1=seuil_c,
                               fillcolor=rgba("#f59e0b", 0.12), line_width=0,
                               annotation_text="⚠️ Warning")
            fig_zoom.add_hrect(y0=seuil_c, y1=y_max,
                               fillcolor=rgba("#ef4444", 0.10), line_width=0,
                               annotation_text="🔴 Critique")

        fig_zoom.add_hline(y=seuil_w, line_dash="dot",  line_color="#f59e0b", opacity=0.8)
        fig_zoom.add_hline(y=seuil_c, line_dash="dash", line_color="#ef4444", opacity=0.8)
        fig_zoom.update_layout(**LAYOUT, height=280,
            xaxis=dict(gridcolor="#e5e7eb"),
            yaxis=dict(gridcolor="#e5e7eb", title=cap_mon),
            legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig_zoom, use_container_width=True)


# ════════════════════════════════════════════════════════════════
# TAB 3 — PRÉDICTIONS & RISQUES
# ════════════════════════════════════════════════════════════════
with tab3:
    sec("PRÉDICTIONS PAR ÉQUIPEMENT")

    cols_pred = st.columns(min(len(equipements), 3))
    for idx, eq in enumerate(equipements):
        last = last_by_eq.get(eq)
        if last is None:
            continue
        proba = last["probabilite_panne"] * 100
        niv   = last["niveau_risque"]
        cause = last.get("top_cause", "—")
        tr    = temps_restant(last["probabilite_panne"])
        col_c = status_color(niv)
        with cols_pred[idx % len(cols_pred)]:
            st.markdown(f"""
            <div style='background:#fff;border-radius:12px;padding:18px;margin:6px 0;
                        border:1px solid #e5e7eb;border-top:4px solid {col_c};
                        box-shadow:0 2px 12px rgba(0,0,0,0.06);'>
                <div style='font-weight:700;color:#1a1a2e;font-size:0.9rem;margin-bottom:10px;'>{status_icon(niv)} {eq}</div>
                <div style='font-size:2rem;font-weight:800;color:{col_c};'>{proba:.1f}%</div>
                <div style='font-size:0.68rem;color:#6b7280;margin-bottom:10px;'>PROBABILITÉ DE PANNE</div>
                <div style='font-size:0.75rem;color:#374151;margin-bottom:4px;'> Statut : <b style="color:{col_c}">{niv}</b></div>
                <div style='font-size:0.75rem;color:#374151;margin-bottom:4px;'> Cause : <b>{cause}</b></div>
                <div style='font-size:0.75rem;color:#374151;'> Délai estimé : <b>{tr}</b></div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    sec("PROBABILITÉS DE PANNE — COMPARAISON")
    proba_eq = pd.DataFrame([{
        "Equipement": eq,
        "Probabilité (%)": (last_by_eq[eq]["probabilite_panne"] * 100) if last_by_eq[eq] is not None else 0,
        "Niveau": last_by_eq[eq]["niveau_risque"] if last_by_eq[eq] is not None else "OK"
    } for eq in equipements])
    proba_eq  = proba_eq.sort_values("Probabilité (%)", ascending=False)
    bar_colors2 = [status_color(n) for n in proba_eq["Niveau"]]

    fig_proba = go.Figure(go.Bar(
        x=proba_eq["Equipement"], y=proba_eq["Probabilité (%)"],
        marker=dict(color=bar_colors2, line=dict(color="rgba(0,0,0,0)")),
        text=[f"{v:.1f}%" for v in proba_eq["Probabilité (%)"]],
        textposition="outside",
        textfont=dict(family="Inter", color="#374151", size=11)))
    fig_proba.add_hline(y=seuil_alerte, line_dash="dash", line_color="#ef4444", opacity=0.7,
                        annotation_text=f"Seuil alerte {seuil_alerte}%",
                        annotation_font_color="#ef4444")
    fig_proba.update_layout(**LAYOUT, height=320,
        xaxis=dict(gridcolor="rgba(0,0,0,0)", tickangle=-20),
        yaxis=dict(gridcolor="#e5e7eb", range=[0, 105], title="Probabilité de panne (%)"))
    st.plotly_chart(fig_proba, use_container_width=True)

    sec("ÉVOLUTION TEMPORELLE DU RISQUE")
    eq_pred = st.selectbox("Équipement", equipements, key="eq_pred")
    df_pred = df[df["Equipement"] == eq_pred].tail(N_HIST)

    fig_evol = go.Figure()
    fig_evol.add_trace(go.Scatter(
        x=df_pred["Timestamp"], y=df_pred["probabilite_panne"] * 100,
        mode="lines", line=dict(color="#1a1a2e", width=2.5),
        fill="tozeroy", fillcolor=rgba("#1a1a2e", 0.06), name="Probabilité panne"))
    fig_evol.add_hrect(y0=0,            y1=35,           fillcolor=rgba("#16a34a", 0.07), line_width=0)
    fig_evol.add_hrect(y0=35,           y1=seuil_alerte, fillcolor=rgba("#f59e0b", 0.07), line_width=0)
    fig_evol.add_hrect(y0=seuil_alerte, y1=100,          fillcolor=rgba("#ef4444", 0.07), line_width=0)
    fig_evol.add_hline(y=35,            line_dash="dot",  line_color="#16a34a", opacity=0.5)
    fig_evol.add_hline(y=seuil_alerte,  line_dash="dash", line_color="#ef4444", opacity=0.7,
                       annotation_text=f"Seuil {seuil_alerte}%", annotation_font_color="#ef4444")
    fig_evol.update_layout(**LAYOUT, height=300,
        xaxis=dict(gridcolor="#e5e7eb"),
        yaxis=dict(gridcolor="#e5e7eb", range=[0, 105], title="Probabilité (%)"),
        legend=dict(bgcolor="rgba(0,0,0,0)"))
    st.plotly_chart(fig_evol, use_container_width=True)

    sec("CORRÉLATION CAPTEUR → RISQUE DE PANNE")
    cap_scatter = st.selectbox("Capteur", CAPTEURS_AFFICHAGE, key="cap_scatter")
    sample_sc   = fdf.sample(min(400, len(fdf)), random_state=42) if len(fdf) > 0 else fdf
    fig_sc = go.Figure(go.Scatter(
        x=sample_sc[cap_scatter], y=sample_sc["probabilite_panne"] * 100,
        mode="markers",
        marker=dict(
            color=sample_sc["probabilite_panne"],
            colorscale=[[0, "#16a34a"], [0.5, "#f59e0b"], [1, "#ef4444"]],
            size=6, opacity=0.7, showscale=True,
            colorbar=dict(title="Risque", tickfont=dict(family="Inter", color="#6b7280")))))
    fig_sc.add_hline(y=seuil_alerte, line_dash="dash", line_color="#ef4444", opacity=0.6)
    fig_sc.update_layout(**LAYOUT, height=290,
        xaxis=dict(gridcolor="#e5e7eb", title=cap_scatter),
        yaxis=dict(gridcolor="#e5e7eb", title="Probabilité de panne (%)"))
    st.plotly_chart(fig_sc, use_container_width=True)


# ════════════════════════════════════════════════════════════════
# TAB 4 — ALERTES INTELLIGENTES + N8N
# ════════════════════════════════════════════════════════════════
with tab4:
    sec("GÉNÉRATION DES ALERTES")
    alertes =  []
    for eq in equipements:
        last = last_by_eq.get(eq)
        if last is None:
            continue

        proba = last["probabilite_panne"]
        cause = last.get("top_cause", "—")
        niv_eq = last["niveau_risque"]

        temp = last.get("Température (°C)", None)
        vib  = last.get("Vibration (mm/s)", None)
        pres = last.get("Pression (bar)", None)
        curr = last.get("Courant (A)", None)

        # ── Alerte XGBoost ──
        if proba >= seuil_alerte / 100:
            niveau_a = "Critique" if proba >= 0.80 else "Important"

            alertes.append({
                "Timestamp": last.get("Timestamp"),
                "Niveau": niveau_a,
                "Equipement": eq,
                "Etat": "Panne probable",
                "Cause": f"{cause} | T={temp:.1f}°C | V={vib:.2f} | P={pres:.2f} | I={curr:.2f}",
                "Température (°C)": temp,
                "Vibration (mm/s)": vib,
                "Pression (bar)": pres,
                "Courant (A)": curr,
                "Risque": proba
            })

        # ── Capteurs ──
        for cap in CAPTEURS_AFFICHAGE:
            val = last.get(cap)
            if val is None or pd.isna(val):
                continue

            s = SEUILS.get(cap, {})
            warn = s.get("warn")
            crit = s.get("crit")
            if warn is None:
                continue

            def add_alert(niv, etat):
                alertes.append({
                    "Timestamp": last.get("Timestamp"),
                    "Niveau": niv,
                    "Equipement": eq,
                    "Etat": etat,
                    "Cause": f"{cap} = {val}",
                    "Température (°C)": temp,
                    "Vibration (mm/s)": vib,
                    "Pression (bar)": pres,
                    "Courant (A)": curr,
                    "Risque": 1.0 if niv == "Critique" else 0.6
                })

            if cap in CAPTEURS_INVERSES:
                if val <= crit:
                    add_alert("Critique", f"{cap} critique")
                elif val <= warn:
                    add_alert("Important", f"{cap} dégradé")
            else:
                if val >= crit:
                    add_alert("Critique", f"{cap} critique")
                elif val >= warn:
                    add_alert("Important", f"{cap} élevé")

    # ── Dédoublonnage ──
    seen = set()
    alertes_uniq = []
    for a in alertes:
        key = (a["Equipement"], a["Cause"])
        if key not in seen:
            seen.add(key)
            alertes_uniq.append(a)

    ordre = {"Critique": 0, "Important": 1}
    alertes_uniq.sort(key=lambda x: ordre.get(x["Niveau"], 2))

    # ── KPIs ──
    n_crit_a = sum(1 for a in alertes_uniq if a["Niveau"] == "Critique")
    n_imp_a  = sum(1 for a in alertes_uniq if a["Niveau"] == "Important")

    al1, al2, al3 = st.columns(3)
    al1.metric("⚠️ Total Alertes", len(alertes_uniq))
    al2.metric("🔴 Critiques", n_crit_a)
    al3.metric("🟡 Importantes", n_imp_a)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── CARTES ──
    if len(alertes_uniq) == 0:
        st.markdown("""
        <div class='info-box'>
            ✅ Aucune alerte — Tous les équipements sont stables
        </div>
        """, unsafe_allow_html=True)

    else:
        sec("LISTE DES ALERTES ACTIVES")

        for a in alertes_uniq:
            niv = a["Niveau"]
            box = "alert-crit" if niv == "Critique" else "alert-warn"
            icon = "🔴" if niv == "Critique" else "🟡"

            st.markdown(f"""
            <div class='{box}'>
                <b>{icon} {a['Equipement']}</b>
                &nbsp;|&nbsp; {a['Etat']}
                <br>
                📅 {str(a['Timestamp'])[:16]}
                <br>
                 {a['Cause']}
                <br>
                 {a['Température (°C)']}°C |
                 {a['Vibration (mm/s)']} mm/s |
                 {a['Pression (bar)']} bar |
                 {a['Courant (A)']} A
            </div>
            """, unsafe_allow_html=True)

    # ═══ NOUVEAU : ENVOI AUTOMATIQUE N8N ═══
    # Filtrer uniquement les alertes CRITIQUES
    alertes_critiques = [a for a in alertes_uniq if a["Niveau"] == "Critique"]

    # Envoi automatique vers n8n (avec anti-duplication)
    logs_n8n = envoyer_alertes_critiques_n8n(
        alertes_critiques,
        st.session_state.alertes_envoyees_n8n,
       True
    )

    # Stocker les logs dans le session state
    st.session_state.logs_n8n = logs_n8n


            # Tableau détaillé des logs
with st.expander("📋 Voir les logs détaillés", expanded=False):
                for log in logs_n8n:
                    if log["alerte"] == "GLOBAL":
                        continue
                    success = log["result"]["success"]
                    msg = log["result"]["message"]
                    color = "#16a34a" if success else "#ef4444"
                    icon = "✅" if success else "❌"
                    st.markdown(f"""
                    <div style='font-size:0.78rem;padding:6px 10px;margin:2px 0;border-radius:6px;background:{"#dcfce7" if success else "#fee2e2"};'>
                        <b>{icon}</b> <span style='color:{color};font-weight:600;'>{log["alerte"]}</span>
                        <br><span style='color:#6b7280;'>{msg}</span>
                    </div>
                    """, unsafe_allow_html=True)

    # ── TABLEAU DÉTAILLÉ ──
      sec("TABLEAU DÉTAILLÉ")
    if len(alertes_uniq) > 0:
        df_al = pd.DataFrame(alertes_uniq)[[
            "Timestamp",
            "Equipement",
            "Risque",
            "Niveau",
            "Cause",
            "Température (°C)",
            "Vibration (mm/s)",
            "Pression (bar)",
            "Courant (A)"
        ]].copy()

        df_al["Risque"] = (df_al["Risque"] * 100).round(1).astype(str) + "%"

        st.dataframe(df_al, use_container_width=True, hide_index=True)

        import io
        from datetime import datetime

        output = io.BytesIO()

        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df_al.to_excel(writer, index=False, sheet_name="Alertes")

            worksheet = writer.sheets["Alertes"]

            for column_cells in worksheet.columns:
                length = max(len(str(cell.value)) for cell in column_cells)
                worksheet.column_dimensions[column_cells[0].column_letter].width = length + 2

        processed_data = output.getvalue()

        st.download_button(
            
            "⬇️ Exporter en Excel",
            data=processed_data,
            file_name=f"alertes_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
# ═══════════════════════════════════════════════════════════════
# AUTO-REFRESH
# ═══════════════════════════════════════════════════════════════
if st.session_state.auto_refresh:
    st.markdown("""
    <div style='position:fixed;bottom:18px;right:22px;background:#1a1a2e;
                color:#f5c518;border-radius:20px;padding:6px 16px;
                font-size:0.72rem;font-weight:700;border:1px solid #f5c518;
                box-shadow:0 2px 12px rgba(0,0,0,0.2);z-index:999;'>
        ⚡ Auto-refresh actif — 30s
    </div>""", unsafe_allow_html=True)
    time.sleep(30)
    st.cache_data.clear()
    st.rerun()
