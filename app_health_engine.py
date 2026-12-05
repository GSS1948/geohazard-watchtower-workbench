import streamlit as st
import pandas as pd
import numpy as np

# --- Page Configuration & Setup ---
st.set_page_config(
    page_title="Personal Health Risk Engine: Active Longevity Command",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Personal Health Risk Engine: Active Longevity Command")
st.markdown("### N-of-1 Personal Telemetry & Subsystem Strain Analysis")

# --- Personal Baseline Data Initialization ---
@st.cache_data
def load_telemetry_data():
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

df = load_telemetry_data()
latest = df.iloc[-1]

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

    # 1. Cardiovascular Load (SysBP against personal baseline)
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

# --- UI Panels & Visual Plots ---
col1, col2, col3 = st.columns(3)
col1.metric("Primary System Bottleneck", top_bottleneck, f"{top_strain_val}% Strain")
col2.metric("Multivariate Anomaly Index", f"{anomaly_sigma} Sigma")
col3.metric("Primary Z-Score Driver", driver_col)

st.divider()

# Visual Subsystem Strain Bar Chart
st.subheader("📊 Subsystem Strain Breakdown")
st_df = pd.DataFrame(list(strains_now.items()), columns=["Subsystem", "Strain (%)"])
st.bar_chart(st_df.set_index("Subsystem"))

# Split 30-Day Trend Plots for Clean Scaling
st.subheader("📈 30-Day Personal Telemetry Trends")
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("**Lumbar Pain & Sleep Quality (0–5 Scale)**")
    st.line_chart(df.tail(30).set_index("Day")[["Pain", "SleepQual"]])

with chart_col2:
    st.markdown("**Systolic & Diastolic Blood Pressure (mmHg)**")
    st.line_chart(df.tail(30).set_index("Day")[["SysBP", "DiaBP"]])

st.divider()
st.markdown("### Personal Telemetry Summary")
st.info(f"Measured strictly against your personal baseline, the primary constraint is **{top_bottleneck}** ({top_strain_val}% strain). Lumbar & Pain Load and Sleep Quality fragmentation are directly integrated without external cohort adjustments.")
