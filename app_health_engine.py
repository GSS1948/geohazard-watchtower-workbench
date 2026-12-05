import streamlit as st
import pandas as pd
import numpy as np

# --- Page Configuration & Setup ---
st.set_page_config(
    page_title="Global Health Risk Engine: Active Longevity Command",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Global Health Risk Engine: Active Longevity Command")
st.markdown("### N-of-1 Personal Telemetry & Subsystem Strain Analysis")

# --- Sample Data Initialization (Fallback if CSV not loaded) ---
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

# --- Cohort Configuration Weights ---
regional_cohorts = {
    "Mumbai Metropolitan Corridor": {"sys_w": 1.1, "env_w": 1.2, "rec_w": 1.0, "mob_w": 1.0, "aut_w": 1.1},
    "General Baseline": {"sys_w": 1.0, "env_w": 1.0, "rec_w": 1.0, "mob_w": 1.0, "aut_w": 1.0}
}

life_stage_cohorts = {
    "Active Longevity (Senior Tier)": {"mult": 1.15},
    "Standard Adult": {"mult": 1.0}
}

selected_region = st.sidebar.selectbox("Select Regional Corridor", list(regional_cohorts.keys()))
selected_stage = st.sidebar.selectbox("Select Life Stage Tier", list(life_stage_cohorts.keys()))

reg_cfg = regional_cohorts[selected_region]
stage_cfg = life_stage_cohorts[selected_stage]

# --- Subsystem Strain Computation Engine ---
def compute_subsystem_strains(row, df_hist, reg_cfg, stage_mult):
    def norm_strain(val, col, higher_is_worse=True):
        if col not in df_hist.columns:
            return 20.0
        s = pd.to_numeric(df_hist[col], errors="coerce").dropna()
        mu, sd = s.mean(), max(s.std(), 1e-5)
        z = (val - mu) / sd if higher_is_worse else (mu - val) / sd
        raw_pct = np.clip(25.0 + z * 23.0, 0.0, 98.0)
        return raw_pct

    # 1. Cardiovascular Load
    cardio = norm_strain(row.get("SysBP", 120), "SysBP", True) * reg_cfg["sys_w"] * stage_mult

    # 2. Environmental & Respiratory Load (AQI)
    env_resp = norm_strain(row.get("aqi", 100), "aqi", True) * reg_cfg["env_w"] * stage_mult

    # 3. Fragmented Recovery Deficit: 60% TotalSleep hours + 40% SleepQual
    sleep_dur_strain = norm_strain(row.get("TotalSleep", 7.0), "TotalSleep", False)
    sleep_qual_strain = norm_strain(row.get("SleepQual", 4.0), "SleepQual", False)
    recovery = (0.60 * sleep_dur_strain + 0.40 * sleep_qual_strain) * reg_cfg["rec_w"] * stage_mult

    # 4. Mobility & Hydration Balance
    mobility = norm_strain(row.get("Hydration", 2.4), "Hydration", False) * reg_cfg["mob_w"] * stage_mult

    # 5. Musculoskeletal & Lumbar Pain Load
    pain_val = float(row.get("Pain", 0))
    pain_base = norm_strain(pain_val, "Pain", True) if pain_val > 0 else 10.0
    nocturnal_pain_penalty = 15.0 if (pain_val >= 2 and float(row.get("SleepQual", 4.0)) <= 3.0) else 0.0
    musculoskeletal = (pain_base + nocturnal_pain_penalty) * reg_cfg["aut_w"] * stage_mult

    # 6. Acute Autonomic Stress
    autonomic = (float(row.get("sudden stress", 0)) * 55.0) * reg_cfg["aut_w"] * stage_mult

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

strains_now, top_bottleneck, top_strain_val = compute_subsystem_strains(latest, df, reg_cfg, stage_cfg["mult"])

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

# Historical Trend Plot for Lumbar Pain & Sleep Quality
st.subheader("📈 30-Day Lumbar Pain & Sleep Fragmentation Trend")
trend_df = df.tail(30).set_index("Day")[["Pain", "SleepQual", "SysBP"]]
st.line_chart(trend_df)

st.divider()
st.markdown("### Physician Summary & Telemetry Insights")
st.info(f"Analysis indicates primary elevation in **{top_bottleneck}** ({top_strain_val}% strain). Lumbar & Pain Load and Sleep Quality fragmentation have been successfully factored into baseline subsystem weighting and visual telemetry panels.")
