import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =====================================================================
# 🌐 GLOBAL HEALTH RISK ENGINE: UNIVERSAL COMMAND ROOM
# Architecture: 5 Macro-Corridors + N-of-1 Longitudinal Sentinel Sieve
# =====================================================================

st.set_page_config(
    page_title="Global Health Risk Engine | Universal Command Room",
    page_icon="🌍",
    layout="wide"
)

# 1. Sidebar: Global Corridor & Data Ingestion
st.sidebar.header("🌍 Global Command Controls")

macro_corridors = {
    "Eurasia & Australasia": {"sys_base": 122.0, "pulse_base": 70.0, "sleep_base": 6.8, "desc": "Temperate baseline, mixed dietary & seasonal thermal variance"},
    "East & South-East Asia": {"sys_base": 120.0, "pulse_base": 72.0, "sleep_base": 6.6, "desc": "High carbohydrate/sodium dietary load, urban AQI sensitivity"},
    "Sub-Saharan Africa": {"sys_base": 126.0, "pulse_base": 74.0, "sleep_base": 6.9, "desc": "Cardiovascular load dynamics & rapid urban transition stress"},
    "MENA": {"sys_base": 125.0, "pulse_base": 73.0, "sleep_base": 6.4, "desc": "High thermal stress, hydration sensitivity & metabolic load"},
    "Nordic & Circumpolar": {"sys_base": 121.0, "pulse_base": 68.0, "sleep_base": 7.2, "desc": "High circadian/photoperiod swing & cold thermogenesis"}
}

selected_corridor = st.sidebar.selectbox("Select Active Macro-Corridor:", list(macro_corridors.keys()))
corridor_info = macro_corridors[selected_corridor]

st.sidebar.markdown("---")
st.sidebar.subheader("📂 Longitudinal Telemetry Ingestion")
uploaded_file = st.sidebar.file_uploader(
    "Upload 16-Column Biometric CSV (Optional)",
    type=["csv"],
    help="Columns: Day, SysBP, DiaBP, Pulse, TotalSleep, SleepQual, Energy, Pain, Steps, Hydration, Temp, humidity, aqi, diet, spo2, sudden stress"
)

# Generate realistic fallback longitudinal series starting at Day 1 through Day 210
def generate_reference_series(n_days=210, base_sys=122.0, base_pulse=70.0, base_sleep=6.8):
    np.random.seed(42)
    days = np.arange(1, n_days + 1)
    return pd.DataFrame({
        "Day": days,
        "SysBP": np.round(base_sys + np.random.normal(0, 5.5, n_days), 1),
        "DiaBP": np.round(78.0 + np.random.normal(0, 4.0, n_days), 1),
        "Pulse": np.round(base_pulse + np.random.normal(0, 4.5, n_days), 1),
        "TotalSleep": np.round(base_sleep + np.random.normal(0, 0.7, n_days), 2),
        "spo2": np.round(np.clip(97.5 + np.random.normal(0, 0.8, n_days), 94, 100), 1),
        "aqi": np.round(np.clip(110 + np.random.normal(0, 35, n_days), 30, 300), 0),
        "Hydration": np.round(np.clip(2.2 + np.random.normal(0, 0.3, n_days), 1.0, 3.5), 2)
    })

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    df.columns = [c.strip() for c in df.columns]
    if "Day" not in df.columns:
        df.insert(0, "Day", np.arange(1, len(df) + 1))
    data_source_label = f"Uploaded Telemetry ({len(df)} Days)"
else:
    sim_days = st.sidebar.slider("Reference Window Length (Days)", 30, 365, 210)
    df = generate_reference_series(
        n_days=sim_days,
        base_sys=corridor_info["sys_base"],
        base_pulse=corridor_info["pulse_base"],
        base_sleep=corridor_info["sleep_base"]
    )
    data_source_label = f"Corridor Reference Baseline ({len(df)} Days)"

n_total_days = len(df)
day_series = pd.to_numeric(df["Day"], errors="coerce").dropna()
start_day = int(day_series.min()) if not day_series.empty else 1
end_day = int(day_series.max()) if not day_series.empty else n_total_days

# 2. Header & Methodology Expander
st.title("🌍 Global Health Risk Engine: Universal Command Room")
st.markdown(f"**Active Corridor:** `{selected_corridor}` — *{corridor_info['desc']}* | **Data Stream:** `{data_source_label}` (Day {start_day}–{end_day})")

with st.expander("📖 Methodology Guide: What are τ₁ / τ₂ and Theory of Constraints Triage?", expanded=False):
    st.markdown("""
    * **Personal Equilibrium (μ):** Your own longitudinal mean computed dynamically across all logged days (`N = len(df)`), replacing rigid population averages.
    * **Yellow Early-Warning Threshold (τ₁ = μ + 1.5σ):** Your personal physiological tripwire. Fluctuations below **τ₁** represent normal daily variance. Crossing **τ₁** signals emerging systemic drift before clinical symptoms appear.
    * **Red Escalation Threshold (τ₂ = μ + 2.5σ):** Acute deviation requiring immediate pacing adjustment or clinical review.
    * **Theory of Constraints (TOC) Bottleneck Sieve:** Instead of treating every minor fluctuation, the engine scans all sentinels simultaneously and isolates the **single highest Z-score constraint** governing system stability.
    """)

st.markdown("---")

# 3. Multi-Sentinel τ₁ / τ₂ Evaluation Engine
sentinels = [
    {"col": "SysBP", "label": "Systolic BP (mmHg)", "direction": "high"},
    {"col": "DiaBP", "label": "Diastolic BP (mmHg)", "direction": "high"},
    {"col": "Pulse", "label": "Resting Pulse (bpm)", "direction": "high"},
    {"col": "TotalSleep", "label": "Total Sleep (hrs)", "direction": "low"},
    {"col": "spo2", "label": "Blood Oxygen SpO₂ (%)", "direction": "low"},
]

triage_rows = []
for s in sentinels:
    col_name = s["col"]
    if col_name in df.columns:
        series = pd.to_numeric(df[col_name], errors="coerce").dropna()
        if len(series) > 2:
            mu = series.mean()
            sigma = series.std()
            latest = series.iloc[-1]
            if s["direction"] == "high":
                tau1 = mu + 1.5 * sigma
                tau2 = mu + 2.5 * sigma
                z_score = (latest - mu) / sigma if sigma > 0 else 0.0
            else:
                tau1 = mu - 1.5 * sigma
                tau2 = mu - 2.5 * sigma
                z_score = (mu - latest) / sigma if sigma > 0 else 0.0

            if z_score >= 2.5:
                status = "🔴 RED ALERT (> τ₂)"
            elif z_score >= 1.5:
                status = "🟡 YELLOW WATCH (> τ₁)"
            else:
                status = "🟢 NOMINAL (Within Envelope)"

            triage_rows.append({
                "Sentinel": s["label"],
                "Equilibrium (μ)": round(mu, 1),
                "Yellow Threshold (τ₁)": round(tau1, 1),
                "Red Threshold (τ₂)": round(tau2, 1),
                "Latest Reading": round(latest, 1),
                "Stress Index (Z)": round(z_score, 2),
                "Status": status
            })

triage_df = pd.DataFrame(triage_rows)

# Identify Primary Systemic Bottleneck
if not triage_df.empty:
    top_constraint_row = triage_df.sort_values(by="Stress Index (Z)", ascending=False).iloc[0]
    if top_constraint_row["Stress Index (Z)"] >= 1.5:
        bottleneck_name = top_constraint_row["Sentinel"]
        bottleneck_delta = f"Z = +{top_constraint_row['Stress Index (Z)']:.2f}σ"
    else:
        bottleneck_name = "None (System Paced)"
        bottleneck_delta = f"Max Z = {top_constraint_row['Stress Index (Z)']:.2f}σ"
else:
    bottleneck_name = "Awaiting Valid Columns"
    bottleneck_delta = "N/A"

# 4. Top 4-Card Command Summary
c1, c2, c3, c4 = st.columns(4)
c1.metric("Longitudinal Window", f"{n_total_days} Days", delta=f"Day {start_day} to Day {end_day}")
c2.metric("Active Macro-Corridors", "5 Global Zones", delta="Universal Scale", delta_color="off")
c3.metric("Primary Systemic Bottleneck", bottleneck_name, delta=bottleneck_delta)
c4.metric("Watchtower Status", "Active Sentinel", delta="τ₁ / τ₂ Armed")

st.markdown("---")

# 5. Multi-Sentinel Triage Matrix + Visual Envelope
left_col, right_col = st.columns([1.15, 1])

with left_col:
    st.subheader("🧭 Multi-Sentinel Bottleneck Triage Matrix")
    st.dataframe(triage_df, use_container_width=True, hide_index=True)

with right_col:
    st.subheader("📈 Longitudinal τ₁ / τ₂ Trajectory")
    available_cols = [s["col"] for s in sentinels if s["col"] in df.columns]
    chosen_metric = st.selectbox("Inspect Sentinel Trajectory:", available_cols, index=0)

    plot_df = df[["Day", chosen_metric]].dropna()
    x_vals = pd.to_numeric(plot_df["Day"], errors="coerce")
    y_vals = pd.to_numeric(plot_df[chosen_metric], errors="coerce")

    mu_p = y_vals.mean()
    sig_p = y_vals.std()
    is_low_bad = chosen_metric in ["TotalSleep", "spo2"]
    tau1_p = mu_p - 1.5 * sig_p if is_low_bad else mu_p + 1.5 * sig_p
    tau2_p = mu_p - 2.5 * sig_p if is_low_bad else mu_p + 2.5 * sig_p

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x_vals, y_vals, color="#1f77b4", linewidth=1.6, label="Daily Telemetry")
    ax.axhline(mu_p, color="green", linestyle="-", linewidth=1.8, label=f"Equilibrium μ ({mu_p:.1f})")
    ax.axhline(tau1_p, color="darkorange", linestyle="--", linewidth=1.8, label=f"Yellow τ₁ ({tau1_p:.1f})")
    ax.axhline(tau2_p, color="crimson", linestyle=":", linewidth=1.8, label=f"Red τ₂ ({tau2_p:.1f})")
    ax.set_xlim(start_day, end_day)
    ax.set_title(f"{chosen_metric} Envelope (Day {start_day}–{end_day})", fontsize=10, weight="bold")
    ax.set_xlabel("Day Index", fontsize=9)
    ax.set_ylabel(chosen_metric, fontsize=9)
    ax.legend(loc="best", fontsize=8)
    sns.despine()
    st.pyplot(fig)

# 6. Actionable Clinical Decision Path
st.markdown("---")
st.subheader("🎯 Actionable Clinical Decision Path (Theory of Constraints)")
st.info(f"""
* **Identified Systemic Bottleneck:** **{bottleneck_name}** ({bottleneck_delta}) within the **{selected_corridor}** corridor across **{n_total_days} logged days** (Day {start_day}–{end_day}).
* **Prescribed Clinical Action:** Focus intervention strictly on the governing constraint if **τ₁** is breached. When all sentinels remain inside their personal **τ₁** envelope, maintain current pacing and avoid unnecessary medication or multi-variable changes.
""")
