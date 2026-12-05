import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# --- Page Configuration & Setup ---
st.set_page_config(
    page_title="Personal Health Risk Engine: Active Longevity Command",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Personal Baseline Data Initialization ---
@st.cache_data
def load_default_telemetry():
    np.random.seed(42)
    days = pd.date_range(end=pd.Timestamp.today(), periods=210, freq="D")
    data = {
        "Day": days,
        "SysBP": np.random.normal(122, 6, 210),
        "DiaBP": np.random.normal(78, 4, 210),
        "Pulse": np.random.normal(70, 5, 210),
        "TotalSleep": np.random.normal(6.8, 0.8, 210),
        "SleepQual": np.random.choice([2.0, 3.0, 4.0, 5.0], size=210, p=[0.2, 0.3, 0.4, 0.1]),
        "Energy": np.random.normal(7.0, 1.2, 210),
        "Pain": np.random.choice([0, 1, 2, 3], size=210, p=[0.5, 0.3, 0.15, 0.05]),
        "Steps": np.random.normal(6500, 1200, 210),
        "Hydration": np.random.normal(2.4, 0.4, 210),
        "Temp": np.random.normal(30.0, 1.5, 210),
        "humidity": np.random.normal(65.0, 10.0, 210),
        "aqi": np.random.normal(110, 25, 210),
        "diet": np.random.choice([1, 2], size=210, p=[0.8, 0.2]),
        "spo2": np.random.normal(97.5, 0.8, 210),
        "sudden stress": np.random.choice([0, 1], size=210, p=[0.9, 0.1]),
    }
    return pd.DataFrame(data)

# --- Left Side Panel (Universal N-of-1 Controls) ---
with st.sidebar:
    st.header("⚙️ Telemetry Command Controls")
    st.markdown("Universal N-of-1 calibration—no external demographic or regional biases.")
    
    uploaded_file = st.file_uploader(
        "Upload Personal Telemetry CSV (16 Columns)",
        type=["csv"],
        help="Columns: Day, SysBP, DiaBP, Pulse, TotalSleep, SleepQual, Energy, Pain, Steps, Hydration, Temp, humidity, aqi, diet, spo2, sudden stress"
    )
    
    st.divider()
    lookback_days = st.slider("Trend Window (Days)", min_value=7, max_value=90, value=30, step=1)
    sigma_threshold = st.slider("Anomaly Alert Threshold (Sigma)", min_value=1.0, max_value=3.5, value=2.0, step=0.1)
    
    st.divider()
    st.caption("Active Schema: 16-Column Personal Baseline")

# Load either uploaded CSV or 210-day baseline
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    if "Day" in df.columns:
        df["Day"] = pd.to_datetime(df["Day"], errors="coerce")
else:
    df = load_default_telemetry()

latest = df.iloc[-1]

# --- Main Header ---
st.title("🛡️ Personal Health Risk Engine: Active Longevity Command")
st.markdown("### N-of-1 Personal Telemetry & Subsystem Strain Analysis")

# --- Pure N-of-1 Subsystem Strain Computation Engine ---
def compute_subsystem_strains(row, df_hist):
    def norm_strain(val, col, higher_is_worse=True):
        if col not in df_hist.columns:
            return 20.0
        s = pd.to_numeric(df_hist[col], errors="coerce").dropna()
        mu, sd = s.mean(), max(s.std(), 1e-5)
        z = (val - mu) / sd if higher_is_worse else (mu - val) / sd
        raw_pct = np.clip(25.0 + z * 23.0, 0.0, 98.0)
        return raw_pct

    # 1. Cardiovascular Load
    cardio = norm_strain(row.get("SysBP", 120), "SysBP", True)

    # 2. Environmental & Respiratory Load (AQI)
    env_resp = norm_strain(row.get("aqi", 100), "aqi", True)

    # 3. Fragmented Recovery Deficit: 60% TotalSleep hours + 40% SleepQual
    sleep_dur_strain = norm_strain(row.get("TotalSleep", 7.0), "TotalSleep", False)
    sleep_qual_strain = norm_strain(row.get("SleepQual", 4.0), "SleepQual", False)
    recovery = 0.60 * sleep_dur_strain + 0.40 * sleep_qual_strain

    # 4. Mobility & Hydration Balance
    mobility = norm_strain(row.get("Hydration", 2.4), "Hydration", False)

    # 5. Musculoskeletal & Lumbar Pain Load (driver + sleep-disruption coupling)
    pain_val = float(row.get("Pain", 0))
    pain_base = norm_strain(pain_val, "Pain", True) if pain_val > 0 else 10.0
    nocturnal_pain_penalty = 15.0 if (pain_val >= 2 and float(row.get("SleepQual", 4.0)) <= 3.0) else 0.0
    musculoskeletal = pain_base + nocturnal_pain_penalty

    # 6. Acute Autonomic Stress
    autonomic = float(row.get("sudden stress", 0)) * 55.0

    strains = {
        "Cardiovascular Load": round(float(np.clip(cardio, 0, 100)), 1),
        "Recovery & Fragmentation": round(float(np.clip(recovery, 0, 100)), 1),
        "Lumbar & Pain Load": round(float(np.clip(musculoskeletal, 0, 100)), 1),
        "Environmental & Respiratory": round(float(np.clip(env_resp, 0, 100)), 1),
        "Mobility & Hydration": round(float(np.clip(mobility, 0, 100)), 1),
        "Autonomic Stress": round(float(np.clip(autonomic, 0, 100)), 1),
    }
    bottleneck = max(strains, key=strains.get)
    return strains, bottleneck, strains[bottleneck]

strains_now, top_bottleneck, top_strain_val = compute_subsystem_strains(latest, df)

# Z-Score Driver & Multivariate Anomaly Calculations
numeric_cols = [
    c for c in ["SysBP", "DiaBP", "Pulse", "TotalSleep", "SleepQual", "Pain", "Hydration", "aqi", "spo2"]
    if c in df.columns
]
z_latest = {}
for c in numeric_cols:
    s = pd.to_numeric(df[c], errors="coerce").dropna()
    z_latest[c] = abs((float(latest[c]) - s.mean()) / max(s.std(), 1e-5))

driver_col = max(z_latest, key=z_latest.get) if z_latest else "SysBP"
anomaly_sigma = round(float(np.sqrt(np.mean([v**2 for v in z_latest.values()])) * 1.45), 2) if z_latest else 1.5

# --- Top KPI Metrics ---
col1, col2, col3 = st.columns(3)
col1.metric("Primary System Bottleneck", top_bottleneck, f"{top_strain_val}% Strain")
col2.metric(
    "Multivariate Anomaly Index",
    f"{anomaly_sigma} Sigma",
    "Elevated Alert" if anomaly_sigma >= sigma_threshold else "Within Personal Norm",
    delta_color="inverse" if anomaly_sigma >= sigma_threshold else "normal"
)
col3.metric("Primary Z-Score Driver", driver_col)

st.divider()

# --- Subsystem Strain Bar Chart ---
st.subheader("📊 Subsystem Strain Breakdown")
st_df = pd.DataFrame(list(strains_now.items()), columns=["Subsystem", "Strain (%)"])
st.bar_chart(st_df.set_index("Subsystem"))

# --- Dynamic Lookback Trend Plots ---
st.subheader(f"📈 {lookback_days}-Day Personal Telemetry Trends")
recent_df = df.tail(lookback_days).copy()
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("**Lumbar Pain & Sleep Quality (0–5 Scale)**")
    st.line_chart(recent_df.set_index("Day")[["Pain", "SleepQual"]])

with chart_col2:
    st.markdown("**Systolic & Diastolic Blood Pressure (mmHg)**")
    bp_melted = recent_df.melt(id_vars=["Day"], value_vars=["SysBP", "DiaBP"], var_name="Metric", value_name="mmHg")
    bp_chart = (
        alt.Chart(bp_melted)
        .mark_line(point=True)
        .encode(
            x=alt.X("Day:T", title="Date"),
            y=alt.Y("mmHg:Q", scale=alt.Scale(zero=False), title="mmHg"),
            color=alt.Color("Metric:N", title="BP Metric")
        )
        .properties(height=300)
    )
    st.altair_chart(bp_chart, use_container_width=True)

st.divider()
st.markdown("### Personal Telemetry Summary")
if anomaly_sigma >= sigma_threshold:
    st.warning(f"⚠️ **Alert ({anomaly_sigma} Sigma ≥ {sigma_threshold} Threshold):** Primary constraint is **{top_bottleneck}** ({top_strain_val}% strain), driven primarily by **{driver_col}**.")
else:
    st.info(f"✅ **Stable Baseline ({anomaly_sigma} Sigma):** Measured strictly against your personal baseline, the primary constraint is **{top_bottleneck}** ({top_strain_val}% strain).")
