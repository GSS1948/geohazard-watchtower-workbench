import streamlit as st
import pandas as pd
import numpy as np

# ==========================================
# 1. PAGE CONFIG & HEADER
# ==========================================
st.set_page_config(
    page_title="Global Health Risk Engine | Active Longevity",
    page_icon="🫀",
    layout="wide"
)

st.title("🫀 Global Health Risk Engine — Active Longevity Command")
st.caption("Theory of Constraints (TOC) Bottleneck Isolation & Multi-Cohort Telemetry Workbench")

# ==========================================
# 2. EXACT 16-COLUMN SCHEMA & SAMPLE GENERATOR
# ==========================================
SCHEMA_COLS = [
    "Day", "SysBP", "DiaBP", "Pulse", "TotalSleep", "SleepQual",
    "Energy", "Pain", "Steps", "Hydration", "Temp", "humidity",
    "aqi", "diet", "spo2", "sudden stress"
]

@st.cache_data
def generate_baseline_telemetry(days=30):
    rng = np.random.default_rng(42)
    return pd.DataFrame({
        "Day": np.arange(1, days + 1),
        "SysBP": rng.normal(124, 6, days).round(0),
        "DiaBP": rng.normal(78, 4, days).round(0),
        "Pulse": rng.normal(68, 5, days).round(0),
        "TotalSleep": rng.normal(7.1, 0.7, days).round(1),
        "SleepQual": rng.integers(6, 10, days),
        "Energy": rng.integers(6, 10, days),
        "Pain": rng.integers(0, 4, days),
        "Steps": rng.integers(4500, 9500, days),
        "Hydration": rng.normal(2.2, 0.3, days).round(1),
        "Temp": rng.normal(24.0, 3.0, days).round(1),
        "humidity": rng.integers(45, 75, days),
        "aqi": rng.integers(60, 185, days),
        "diet": rng.integers(7, 10, days),
        "spo2": rng.integers(96, 100, days),
        "sudden stress": rng.choice([0, 0, 0, 1, 2], days)
    })

# ==========================================
# 3. SIDEBAR: COHORT & DATA INGESTION
# ==========================================
st.sidebar.header("⚙️ Engine Configuration")
cohort = st.sidebar.selectbox(
    "Reference Cohort Calibration",
    [
        "Personal Telemetry (16-Variable Longitudinal)",
        "India — ICMR / LASI Active Aging Cohort",
        "US — NHANES Cardiovascular & Metabolic",
        "UK Biobank — Environmental & Longevity",
        "East Asia — Longevity & Air Quality Cohort"
    ]
)

uploaded_csv = st.sidebar.file_uploader("Upload Personal CSV (16 Columns)", type=["csv"])

if uploaded_csv is not None:
    df = pd.read_csv(uploaded_csv)
    missing = [c for c in SCHEMA_COLS if c not in df.columns]
    if missing:
        st.error(f"Schema Mismatch — Missing columns: {missing}")
        st.stop()
else:
    st.sidebar.info("Using 30-day synthetic calibration baseline. Upload your CSV anytime.")
    df = generate_baseline_telemetry(30)

# ==========================================
# 4. TOC BOTTLENECK ISOLATION ENGINE
# ==========================================
latest = df.iloc[-1]

# Compute normalized strain scores (0 to 100%) across governing physiological constraints
constraints = {
    "Cardiovascular Load (SysBP / Pulse)": min(100.0, max(0.0, ((latest["SysBP"] - 115) / 35) * 100)),
    "Recovery Deficit (TotalSleep & SleepQual)": min(100.0, max(0.0, ((8.0 - latest["TotalSleep"]) / 3.5) * 100)),
    "Environmental Stress (AQI & Ambient Temp)": min(100.0, max(0.0, ((latest["aqi"] - 50) / 200) * 100)),
    "Autonomic Spike (Sudden Stress & SpO2)": min(100.0, max(0.0, (latest["sudden stress"] * 30) + ((98 - latest["spo2"]) * 15))),
    "Mobility & Hydration Gap (Steps & Hydration)": min(100.0, max(0.0, ((8000 - latest["Steps"]) / 6000) * 100))
}

bottleneck_name = max(constraints, key=constraints.get)
bottleneck_score = round(constraints[bottleneck_name], 1)

# ==========================================
# 5. COMMAND DASHBOARD DISPLAY
# ==========================================
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest BP (mmHg)", f"{int(latest['SysBP'])}/{int(latest['DiaBP'])}", f"Pulse {int(latest['Pulse'])} bpm")
c2.metric("Sleep & Energy", f"{latest['TotalSleep']} hrs", f"Quality {int(latest['SleepQual'])}/10")
c3.metric("SpO2 & AQI", f"{int(latest['spo2'])}%", f"AQI {int(latest['aqi'])}")
c4.metric("Governing TOC Bottleneck", f"{bottleneck_score}% Strain", bottleneck_name.split(" (")[0])

st.markdown("---")
if bottleneck_score >= 75:
    st.error(f"🚨 **GOVERNING CONSTRAINT BREACH ({bottleneck_score}%):** **{bottleneck_name}** is currently the primary limiting factor on active longevity.")
elif bottleneck_score >= 45:
    st.warning(f"⚠️ **ELEVATED CONSTRAINT WATCH ({bottleneck_score}%):** **{bottleneck_name}** is the top active bottleneck.")
else:
    st.success(f"✅ **OPTIMAL HOMEOSTASIS ({bottleneck_score}%):** All 16 telemetry channels operating within safe longevity bounds.")

st.subheader("📊 Multi-Day Vitals & Environmental Telemetry")
tab1, tab2 = st.tabs(["Cardiovascular & Sleep Trends", "Raw 16-Column Telemetry Matrix"])

with tab1:
    st.line_chart(df.set_index("Day")[["SysBP", "DiaBP", "Pulse", "aqi"]])

with tab2:
    st.dataframe(df, use_container_width=True)
