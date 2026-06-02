import streamlit as st
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from urllib import error, request

# ── analytics import (faylda bo'lsa) ──────────────────────────────────────────
try:
    from analytics import CrowdAnalytics, generate_ai_insights
except ImportError:
    # Demo fallback – analytics.py yo'q bo'lganda
    
    class CrowdAnalytics:
        def __init__(self, *a): pass
        def get_statistics(self): return {'total':0,'avg':0,'max':0,'min':0,'std':0,'count':0,'peak_hour':'N/A','trend':0}
        def get_crowd_density(self): return 0, 0, 0
        def get_crowd_level(self, v): return 'N/A', '#95a5a6'
        def get_risk_score(self): return 0.0
        def get_anomaly_score(self): return 0.0
        def detect_anomalies(self, sensitivity=2.0): return pd.DataFrame()
        def get_hourly_distribution(self): return pd.DataFrame()
        def forecast_crowd(self, hours_ahead=2): return None
    def generate_ai_insights(a): return ["Ma'lumot yetarli emas."]

# ── Streamlit config ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TrafficSense Pro",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS (dark theme, sidebar hidden) ────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* hide sidebar completely */
[data-testid="stSidebar"]          { display: none !important; }
[data-testid="collapsedControl"]   { display: none !important; }

/* page background */
.stApp {
    background-color: #0a0e1a !important;
    color: #e2e8f2;
    font-family: 'Space Grotesk', sans-serif;
}

/* remove default top padding */
.block-container { padding-top: 0 !important; }

/* ── Top bar ── */
.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 28px;
    background: #0d1221;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 24px;
}
.topbar-left  { display: flex; align-items: center; gap: 12px; }
.logo-dot     { width:10px; height:10px; border-radius:50%; background:#00e5a0;
                box-shadow:0 0 0 3px rgba(0,229,160,.15);
                animation: pulse 2s infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.4} }
.logo-title   { font-size:17px; font-weight:600; letter-spacing:-.3px; color:#f0f4ff; }
.live-badge   { font-family:'JetBrains Mono',monospace; font-size:11px;
                padding:3px 10px; border-radius:20px;
                background:rgba(0,229,160,.1); color:#00e5a0;
                border:1px solid rgba(0,229,160,.2); }
.topbar-right { display: flex; align-items: center; gap: 10px; font-size: 12px; color:#6b7a99; }
.ts-pill      { display:inline-flex; align-items:center; gap:5px;
                padding:4px 12px; border-radius:20px; font-size:11px;
                background:rgba(0,229,160,.1); color:#00e5a0;
                border:1px solid rgba(0,229,160,.2); }

/* ── KPI cards ── */
.kpi-grid { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; margin-bottom:20px; }
.kpi-card {
    background:#111827;
    border:1px solid rgba(255,255,255,.07);
    border-radius:12px;
    padding:16px 18px;
    position:relative; overflow:hidden;
}
.kpi-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:2px;
    background: var(--acc);
}
.kpi-label { font-size:11px; font-weight:500; color:#6b7a99;
             letter-spacing:.5px; text-transform:uppercase; margin-bottom:8px; }
.kpi-val   { font-family:'JetBrains Mono',monospace; font-size:26px;
             font-weight:500; color:#f0f4ff; line-height:1; }
.kpi-sub   { font-size:11px; color:#6b7a99; margin-top:6px; }

/* Streamlit metric override */
div[data-testid="metric-container"] {
    background:#111827 !important;
    border:1px solid rgba(255,255,255,.07) !important;
    border-radius:12px !important;
    padding:16px 18px !important;
    box-shadow: none !important;
    border-top: 2px solid #00e5a0 !important;
}
[data-testid="stMetricValue"] { font-family:'JetBrains Mono',monospace !important;
                                 font-size:26px !important; color:#f0f4ff !important; font-weight:500 !important; }
[data-testid="stMetricLabel"] { font-size:11px !important; color:#6b7a99 !important;
                                 text-transform:uppercase; letter-spacing:.5px !important; }
[data-testid="stMetricDelta"] { font-size:11px !important; color:#00e5a0 !important; }

/* ── Cards ── */
.db-card {
    background:#111827;
    border:1px solid rgba(255,255,255,.07);
    border-radius:12px;
    padding:20px 22px;
    margin-bottom:16px;
}
.card-title {
    font-size:13px; font-weight:600; color:#a0aec0;
    letter-spacing:.3px; margin-bottom:14px;
    border-bottom:1px solid rgba(255,255,255,.06);
    padding-bottom:10px;
}

/* ── Alert items ── */
.alert-item {
    display:flex; align-items:center; gap:10px;
    padding:9px 12px; border-radius:8px;
    background:rgba(255,255,255,.03);
    border:1px solid rgba(255,255,255,.05);
    margin-bottom:8px; font-size:12px; color:#c9d4e8;
}
.adot-red    { width:7px;height:7px;border-radius:50%;background:#f87171;flex-shrink:0; }
.adot-amber  { width:7px;height:7px;border-radius:50%;background:#f59e0b;flex-shrink:0; }
.adot-green  { width:7px;height:7px;border-radius:50%;background:#00e5a0;flex-shrink:0; }
.atime { font-family:'JetBrains Mono',monospace; color:#6b7a99; font-size:11px; margin-left:auto; }

/* ── Risk bars ── */
.risk-row  { display:flex; align-items:center; gap:10px; margin-bottom:10px; font-size:13px; }
.risk-lbl  { color:#a0aec0; min-width:90px; }
.rbar-bg   { flex:1; height:6px; background:rgba(255,255,255,.08); border-radius:3px; overflow:hidden; }
.rbar-fill { height:100%; border-radius:3px; }
.risk-num  { font-family:'JetBrains Mono',monospace; font-size:12px; color:#f0f4ff; min-width:36px; text-align:right; }

/* ── Plotly charts ── */
.js-plotly-plot .plotly { background: transparent !important; }

/* ── Streamlit elements dark override ── */
.stSelectbox > div > div,
.stSlider > div { background: transparent !important; }
.stSelectbox label, .stSlider label { color:#a0aec0 !important; font-size:13px !important; }
div[data-baseweb="select"] > div {
    background:#141929 !important;
    border:1px solid rgba(255,255,255,.1) !important;
    border-radius:8px !important;
    color:#e2e8f2 !important;
}
.stTextInput > div > div > input,
.stChatInput textarea {
    background:#141929 !important;
    border:1px solid rgba(255,255,255,.1) !important;
    color:#e2e8f2 !important;
    border-radius:8px !important;
}
.stButton > button {
    background:rgba(0,229,160,.12) !important;
    border:1px solid rgba(0,229,160,.3) !important;
    color:#00e5a0 !important;
    border-radius:8px !important;
    font-family:'Space Grotesk',sans-serif !important;
    font-weight:500 !important;
}
.stButton > button:hover { background:rgba(0,229,160,.22) !important; }
.stChatMessage { background:#111827 !important; border:1px solid rgba(255,255,255,.07) !important; border-radius:10px !important; }
.stDivider { border-color: rgba(255,255,255,.07) !important; }
p, li, span { color:#c9d4e8; }
h1,h2,h3,h4 { color:#f0f4ff !important; font-family:'Space Grotesk',sans-serif !important; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def _default_stats():
    return {'total':0,'avg':0,'max':0,'min':0,'std':0,'count':0,'peak_hour':'N/A','trend':0}

def _get_openai_api_key():
    api_key = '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'
    try:
        secret = st.secrets.get("OPENAI_API_KEY","")
        if secret: api_key = str(secret).strip()
    except Exception: pass
    typed = st.session_state.get("openai_api_key","").strip()
    if typed: api_key = typed
    return api_key

def _call_openai_chat(api_key, model, messages):
    payload = {"model":model,"messages":messages,"temperature":0.2,"max_tokens":600}
    req = request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Authorization":f"Bearer {api_key}","Content-Type":"application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode())
    except error.HTTPError as e:
        raise RuntimeError(f"OpenAI {e.code}: {e.read().decode(errors='ignore')}") from e
    except error.URLError as e:
        raise RuntimeError(f"Ulanish xatosi: {e.reason}") from e
    choices = result.get("choices",[])
    if not choices: raise RuntimeError("OpenAI bo'sh javob qaytardi")
    content = choices[0].get("message",{}).get("content","")
    if isinstance(content,list):
        content = "".join(p.get("text","") for p in content if isinstance(p,dict))
    return str(content).strip()

def _generate_ai_reply(prompt, context, history, model):
    msgs = [
        {"role":"system","content":(
            "Siz TrafficSense Pro dashboard uchun AI analitikasiz. "
            "Faqat berilgan dashboard konteksti va chat tarixiga tayangan holda o'zbek tilida javob bering. "
            "Javob qisqa, aniq va amaliy bo'lsin."
        )},
        {"role":"system","content":f"Dashboard ma'lumotlari:\n{context}"},
    ]
    for m in history[-8:]:
        if m.get("role") in {"user","assistant"} and m.get("content"):
            msgs.append({"role":m["role"],"content":m["content"]})
    msgs.append({"role":"user","content":prompt})
    return _call_openai_chat(_get_openai_api_key(), model, msgs)

def _build_context(location, df, stats, current, density, peak, level, risk, anom_score, anomalies, hourly):
    recent = []
    if not df.empty:
        for _,r in df.tail(15).iterrows():
            recent.append({"Timestamp":r["Timestamp"].strftime("%Y-%m-%d %H:%M:%S") if pd.notna(r["Timestamp"]) else None,"People":int(r["People"])})
    hourly_rows = hourly.sort_values("Hour").head(12).to_dict(orient="records") if (hourly is not None and not hourly.empty) else []
    anom_rows = []
    if anomalies is not None and not anomalies.empty:
        tmp = anomalies[['Timestamp','People']].tail(10).copy()
        tmp['Timestamp'] = tmp['Timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
        anom_rows = tmp.to_dict(orient="records")
    ctx = {
        "location":location,"current":int(current),"density":float(density),"peak":int(peak),
        "level":level,"risk_score":float(risk),"anomaly_score":float(anom_score),
        "statistics":{k:(int(v) if k in ('total','max','min','count') else (float(v) if k!='peak_hour' else v)) for k,v in stats.items()},
        "recent_records":recent,"hourly_distribution":hourly_rows,"anomalies":anom_rows,
    }
    return json.dumps(ctx, ensure_ascii=False, indent=2, default=str)


# ── Load data ─────────────────────────────────────────────────────────────────
analytics = CrowdAnalytics("data_log.csv")
status = "🟢 Online"
try:
    if os.path.exists("data_log.csv") and os.path.getsize("data_log.csv") > 20:
        df = pd.read_csv("data_log.csv")
        if 'Vehicles' in df.columns and 'People' not in df.columns:
            df = df.rename(columns={'Vehicles':'People'})
        if not df.empty:
            df['Timestamp'] = pd.to_datetime(df['Timestamp'])
            stats = analytics.get_statistics()
            current, density, peak = analytics.get_crowd_density()
            current_level, level_color = analytics.get_crowd_level(current)
        else:
            df = pd.DataFrame(columns=["Timestamp","People"])
            current, density, peak = 0, 0, 0
            current_level, level_color = "N/A", "#95a5a6"
            stats = _default_stats()
    else:
        df = pd.DataFrame(columns=["Timestamp","People"])
        current, density, peak = 0, 0, 0
        current_level, level_color = "N/A", "#95a5a6"
        stats = _default_stats()
        status = "🔴 Offline"
except Exception:
    df = pd.DataFrame(columns=["Timestamp","People"])
    current, density, peak = 0, 0, 0
    current_level, level_color = "N/A", "#95a5a6"
    stats = _default_stats()
    status = "🔴 Error"

risk_score   = analytics.get_risk_score()
anom_score   = analytics.get_anomaly_score()
anomalies    = analytics.detect_anomalies(sensitivity=2.0)
hourly       = analytics.get_hourly_distribution()


# ══════════════════════════════════════════════════════════════════════════════
#  TOP BAR
# ══════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="topbar">
  <div class="topbar-left">
    <div class="logo-dot"></div>
    <span class="logo-title">📡 TrafficSense Pro</span>
    <span class="live-badge">LIVE</span>
  </div>
  <div class="topbar-right">
    <span>Oxirgi yangilanish: <b style="color:#f0f4ff">{datetime.now().strftime('%H:%M:%S')}</b></span>
    <span class="ts-pill">● {status.replace('🟢 ','').replace('🔴 ','')}</span>
  </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CONTROLS ROW  (location + model + api key)
# ══════════════════════════════════════════════════════════════════════════════
ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([2, 1.2, 1.8, 1])
with ctrl1:
    location = st.selectbox("📍 Lokatsiya", ["Walworth Road, London (Live)", "Universities", "Public Streets"], label_visibility="collapsed")
with ctrl2:
    ai_model = st.selectbox("🤖 Model", ["gpt-4o-mini","gpt-4.1-mini"], label_visibility="collapsed")
with ctrl3:
    st.text_input("🔑 OpenAI API Key", type="password", key="openai_api_key",
                  value=os.getenv("OPENAI_API_KEY",""), label_visibility="collapsed",
                  placeholder="OpenAI API key (ixtiyoriy)")
with ctrl4:
    do_refresh = st.button("🔄 Yangilash", use_container_width=True)

if do_refresh:
    st.rerun()

st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  KPI METRICS
# ══════════════════════════════════════════════════════════════════════════════
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("🚗 Joriy Transport",   int(current),        current_level)
k2.metric("📊 O'rtacha Oqim",     f"{density:.1f}",    "vehicle/10min")
k3.metric("📈 Maksimal Pik",      int(peak),           f"{stats['max']} bugun")
k4.metric("🎯 Jami Transport",    f"{int(stats['total']):,}", f"Trend: {stats['trend']:+.1f}%")
k5.metric("⚠️ Anomaliyalar",      len(anomalies),      f"Skor: {anom_score:.1f}/5")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN CHART  +  RISK PANEL
# ══════════════════════════════════════════════════════════════════════════════
import plotly.graph_objects as go
import plotly.express as px

CHART_DARK = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Grotesk", color="#a0aec0"),
)

col_chart, col_risk = st.columns([3, 1])

with col_chart:
    st.markdown('<div class="db-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📈 Real-time Traffic Trend</div>', unsafe_allow_html=True)
    if not df.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df['Timestamp'], y=df['People'],
            mode='lines+markers', name='Transport',
            line=dict(color='#00e5a0', width=2.5),
            marker=dict(size=4, color='#00e5a0'),
            fill='tozeroy', fillcolor='rgba(0,229,160,0.08)',
        ))
        if len(df) > 2:
            fig.add_hline(y=df['People'].mean(), line_dash="dash", line_color="rgba(245,158,11,0.6)",
                          annotation_text="O'rtacha", annotation_font_color="#f59e0b")
        fig.update_layout(**CHART_DARK, height=280, margin=dict(l=0,r=0,t=0,b=0),
                          hovermode="x unified", showlegend=False,
                          xaxis=dict(gridcolor='rgba(255,255,255,0.05)', zeroline=False),
                          yaxis=dict(gridcolor='rgba(255,255,255,0.05)', zeroline=False))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📊 Ma'lumot yo'q. `python live_monitoring.py` ni ishga tushiring.")
    st.markdown('</div>', unsafe_allow_html=True)

with col_risk:
    st.markdown('<div class="db-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🛡️ Xavf Monitori</div>', unsafe_allow_html=True)

    def rbar(label, pct, color, display):
        st.markdown(f"""
        <div class="risk-row">
          <span class="risk-lbl">{label}</span>
          <div class="rbar-bg"><div class="rbar-fill" style="width:{pct:.0f}%;background:{color}"></div></div>
          <span class="risk-num">{display}</span>
        </div>""", unsafe_allow_html=True)

    rbar("Risk skori",  risk_score,        "linear-gradient(90deg,#00e5a0,#00b37a)", f"{risk_score:.0f}%")
    rbar("Anomaliya",   anom_score/5*100,  "linear-gradient(90deg,#f59e0b,#d97706)", f"{anom_score:.1f}/5")
    rbar("Zichlik",     min(density,100),  "linear-gradient(90deg,#4d9fff,#2563eb)", f"{density:.0f}")
    trend_pct = min(abs(stats['trend']), 100)
    rbar("Trend",       trend_pct,         "linear-gradient(90deg,#a78bfa,#7c3aed)", f"{stats['trend']:+.1f}%")

    # Risk level badge
    if risk_score > 70:
        st.markdown('<div class="alert-item"><span class="adot-red"></span> Yuqori xavf darajasi</div>', unsafe_allow_html=True)
    elif risk_score > 40:
        st.markdown('<div class="alert-item"><span class="adot-amber"></span> O\'rta xavf darajasi</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="alert-item"><span class="adot-green"></span> Xavfsiz daraja</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ANOMALY LOG  +  HOURLY CHART  +  DISTRIBUTION
# ══════════════════════════════════════════════════════════════════════════════
b1, b2, b3 = st.columns(3)

with b1:
    st.markdown('<div class="db-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🚨 Anomaly Log</div>', unsafe_allow_html=True)
    if not anomalies.empty:
        for _, row in anomalies[['Timestamp','People']].tail(5).iterrows():
            ts = row['Timestamp'].strftime('%H:%M:%S')
            v  = int(row['People'])
            dot = "adot-red" if v > stats['max']*0.9 else "adot-amber"
            st.markdown(f'<div class="alert-item"><span class="{dot}"></span>'
                        f'Transport: <b style="color:#f0f4ff">{v}</b>'
                        f'<span class="atime">{ts}</span></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="alert-item"><span class="adot-green"></span> Anomaliya aniqlangan yo\'q ✅</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with b2:
    st.markdown('<div class="db-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🕐 Soatlik Taqsimot</div>', unsafe_allow_html=True)
    if not hourly.empty:
        fig_h = px.bar(hourly, x='Hour', y='Average',
                       color='Average', color_continuous_scale=[[0,'#141929'],[0.5,'#00875a'],[1,'#00e5a0']])
        fig_h.update_layout(**CHART_DARK, height=220, margin=dict(l=0,r=0,t=0,b=0),
                            showlegend=False, coloraxis_showscale=False,
                            xaxis=dict(gridcolor='rgba(255,255,255,0.04)', title=''),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.04)', title=''))
        fig_h.update_traces(marker_line_width=0)
        st.plotly_chart(fig_h, use_container_width=True)
    else:
        st.info("Ma'lumot yo'q")
    st.markdown('</div>', unsafe_allow_html=True)

with b3:
    st.markdown('<div class="db-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📊 Taqsimot Histogramm</div>', unsafe_allow_html=True)
    if not df.empty:
        fig_d = go.Figure()
        fig_d.add_trace(go.Histogram(x=df['People'], nbinsx=20,
                                     marker_color='rgba(77,159,255,0.7)',
                                     marker_line_color='rgba(77,159,255,0.9)',
                                     marker_line_width=1))
        fig_d.update_layout(**CHART_DARK, height=220, margin=dict(l=0,r=0,t=0,b=0),
                            showlegend=False,
                            xaxis=dict(gridcolor='rgba(255,255,255,0.04)', title=''),
                            yaxis=dict(gridcolor='rgba(255,255,255,0.04)', title=''))
        st.plotly_chart(fig_d, use_container_width=True)
    else:
        st.info("Ma'lumot yo'q")
    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  FORECAST  (collapsible)
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("🔮 Bashorat (Forecast)", expanded=False):
    hours_ahead = st.slider("Bashorat davomi (soat)", 1, 6, 2)
    forecast_df = analytics.forecast_crowd(hours_ahead=hours_ahead)
    if forecast_df is not None and not forecast_df.empty:
        fig_f = go.Figure()
        if not df.empty:
            fig_f.add_trace(go.Scatter(x=df['Timestamp'], y=df['People'],
                                       mode='lines', name='Haqiqiy',
                                       line=dict(color='#00e5a0', width=2)))
        fig_f.add_trace(go.Scatter(x=forecast_df['Hour'], y=forecast_df['Forecast'],
                                   mode='lines', name='Bashorat',
                                   line=dict(color='#f59e0b', width=2, dash='dash')))
        if 'Upper' in forecast_df and 'Lower' in forecast_df:
            fig_f.add_trace(go.Scatter(x=forecast_df['Hour'], y=forecast_df['Upper'],
                                       fill=None, mode='lines', line=dict(width=0), showlegend=False))
            fig_f.add_trace(go.Scatter(x=forecast_df['Hour'], y=forecast_df['Lower'],
                                       fill='tonexty', mode='lines', name='Oraliq',
                                       line=dict(width=0), fillcolor='rgba(245,158,11,0.12)'))
        fig_f.update_layout(**CHART_DARK, height=320, hovermode="x unified",
                            margin=dict(l=0,r=0,t=0,b=0))
        st.plotly_chart(fig_f, use_container_width=True)
    else:
        st.info("Bashorat uchun yetarli ma'lumot yo'q.")


# ══════════════════════════════════════════════════════════════════════════════
#  REPORTS  (collapsible)
# ══════════════════════════════════════════════════════════════════════════════
with st.expander("📄 Hisobot", expanded=False):
    rc1, rc2, rc3, rc4 = st.columns(4)
    rc1.metric("Jami",     f"{stats['total']:,.0f}")
    rc2.metric("O'rtacha", f"{stats['avg']:.1f}")
    rc3.metric("Maksimal", f"{stats['max']}")
    rc4.metric("Trend",    f"{stats['trend']:+.1f}%")

    st.subheader("🔍 Tahlil natijalari")
    insights = generate_ai_insights(analytics)
    for ins in insights:
        st.write(f"• {ins}")

    if stats['trend'] > 25:
        st.warning("⬆️ Transport oqimi tezda o'smoqda — qo'shimcha kuzatuv tavsiya etiladi")
    if risk_score > 60:
        st.error("🚨 Xavf darajasi yuqori — qo'shimcha monitoring talab etiladi")
    if not anomalies.empty:
        st.warning("⚠️ Onormal faoliyat aniqlandi — diqqat bilan kuzatilsin")

    if st.button("📥 JSON Hisobot Yaratish"):
        report = {
            "Generated": datetime.now().isoformat(),
            "Location": location,
            "Statistics": stats,
            "CurrentStatus": {"Vehicles": int(current), "Level": current_level},
            "RiskScore": float(risk_score),
            "Anomalies": len(anomalies),
            "Insights": insights,
        }
        st.download_button(
            label="📥 JSON Yuklab Olish",
            data=json.dumps(report, ensure_ascii=False, indent=2, default=str),
            file_name=f"trafficsense_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
        )


# ══════════════════════════════════════════════════════════════════════════════
#  AI CHAT
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="db-card" style="margin-top:8px">', unsafe_allow_html=True)
st.markdown('<div class="card-title">🤖 AI Data Chat — dashboard ma\'lumotlari asosida savol bering</div>', unsafe_allow_html=True)

if "dashboard_chat" not in st.session_state:
    st.session_state.dashboard_chat = []

clr_col, _ = st.columns([1, 6])
with clr_col:
    if st.button("🧹 Chatni tozalash"):
        st.session_state.dashboard_chat = []
        st.rerun()

for msg in st.session_state.dashboard_chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Masalan: oxirgi trendni tahlil qil, anomaliyalar haqida ayt…")
if prompt:
    st.session_state.dashboard_chat.append({"role":"user","content":prompt})
    api_key = _get_openai_api_key()
    if not api_key:
        reply = "OpenAI API key topilmadi. Yuqoridagi maydondan kalitni kiriting yoki OPENAI_API_KEY muhit o'zgaruvchisini sozlang."
    else:
        ctx = _build_context(location, df, stats, current, density, peak,
                             current_level, risk_score, anom_score, anomalies, hourly)
        try:
            reply = _generate_ai_reply(prompt, ctx, st.session_state.dashboard_chat[:-1], ai_model)
        except Exception as e:
            reply = f"AI xatosi: {e}"
    st.session_state.dashboard_chat.append({"role":"assistant","content":reply})
    st.rerun()

st.markdown('</div>', unsafe_allow_html=True)