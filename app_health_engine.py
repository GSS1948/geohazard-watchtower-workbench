import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

# --- Page Configuration ---
st.set_page_config(
    page_title="Global & N-of-1 Health Risk Engine: Clinical & Longevity Command",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 1. Epidemiological & Physiological Phenotype Profiles ---
# Restores multi-domain sensitivity without artificial racial/geographic stereotypes:
# Calibrates subsystem amplification based on clinical vulnerability phenotypes.
PHENOTYPE_PROFILES = {
    "Unadjusted N-of-1 Personal Baseline": {
        "desc": "Pure statistical deviation against the individual's own historical baseline (1.0x uniform weighting).",
        "weights": {"cardio": 1.0, "metabolic": 1.0, "respiratory": 1.0, "recovery": 1.0, "musculoskeletal": 1.0, "autonomic": 1.0, "hydration": 1.0},
        "primary_flags": ["SysBP", "TotalSleep", "Pain"]
    },
    "Metabolic & Glycemic Vulnerability Profile": {
        "desc": "Amplifies glycemic/dietary load, sedentary step deficits, and vascular-metabolic coupling.",
        "weights": {"cardio": 1.20, "metabolic": 1.45, "respiratory": 1.00, "recovery": 1.15, "musculoskeletal": 1.05, "autonomic": 1.15, "hydration": 1.20},
        "primary_flags": ["diet", "Steps", "SysBP", "Glucose"]
    },
    "Cardiopulmonary & Environmental Exposure Profile": {
        "desc": "Heightens sensitivity to particulate/AQI spikes, SpO2 dips, heat-humidity index, and systolic load.",
        "weights": {"cardio": 1.35, "metabolic": 1.00, "respiratory": 1.45, "recovery": 1.10, "musculoskeletal": 1.00, "autonomic": 1.20, "hydration": 1.25},
        "primary_flags": ["aqi", "spo2", "SysBP", "Temp"]
    },
    "Adiposity & Sedentary Load Profile": {
        "desc": "Weights low daily step volume, dietary inflammatory load, sleep fragmentation, and joint/lumbar strain.",
        "weights": {"cardio": 1.25, "metabolic": 1.35, "respiratory": 1.15, "recovery": 1.20, "musculoskeletal": 1.35, "autonomic": 1.10, "hydration": 1.15},
        "primary_flags": ["Steps", "diet", "Pain", "SleepQual"]
    },
    "Active Longevity & Neuro-Musculoskeletal Profile": {
        "desc": "Prioritizes sleep architecture (nocturia/fragmentation), lumbar pain coupling, orthostatic/pulse stability, and recovery.",
        "weights": {"cardio": 1.20, "metabolic": 1.10, "respiratory": 1.15, "recovery": 1.35, "musculoskeletal": 1.40, "autonomic": 1.25, "hydration": 1.20},
        "primary_flags": ["Pain", "SleepQual", "TotalSleep", "Pulse"]
    }
}

# --- 2. Baseline Data Loader (16-Column Schema + Optional Clinical Labs) ---
@st.cache_data
def load_default_telemetry():
    np.random.seed(42)
    days = pd.date_range(end=pd.Timestamp.today(), periods=210, freq="D")
    data = {
        "Day": days,
        "SysBP": np.random.normal(124, 7, 210),
        "DiaBP": np.random.normal(79, 5, 210),
        "Pulse": np.random.normal(70, 5, 210),
        "TotalSleep": np.random.normal(6.7, 0.85, 210),
        "SleepQual": np.random.choice([2.0, 3.0, 4.0, 5.0], size=210, p=[0.22, 0.33, 0.35, 0.10]),
        "Energy": np.random.normal(6.8, 1.3, 210),
        "Pain": np.random.choice([0, 1, 2, 3], size=210, p=[0.45, 0.30, 0.18, 0.07]),
        "Steps": np.random.normal(6200, 1400, 210),
        "Hydration": np.random.normal(2.3, 0.45, 210),
        "Temp": np.random.normal(30.2, 1.6, 210),
        "humidity": np.random.normal(66.0, 10.0, 210),
        "aqi": np.random.normal(115, 28, 210),
        "diet": np.random.choice([1, 2, 3], size=210, p=[0.65, 0.25, 0.10]),
        "spo2": np.random.normal(97.3, 0.9, 210),
        "sudden stress": np.random.choice([0, 1], size=210, p=[0.88, 0.12]),
    }
    return pd.DataFrame(data)

# --- 3. Left Sidebar: Clinical & Telemetry Controls ---
with st.sidebar:
    st.header("⚙️ Clinical & Telemetry Controls")
    
    selected_profile = st.selectbox(
        "Epidemiological / Vulnerability Phenotype",
        list(PHENOTYPE_PROFILES.keys()),
        index=0
    )
    profile_cfg = PHENOTYPE_PROFILES[selected_profile]
    st.caption(profile_cfg["desc"])
    
    st.divider()
    uploaded_file = st.file_uploader(
        "Upload Telemetry / Clinical CSV",
        type=["csv"],
        help="Supports your 16-column schema (Day, SysBP, DiaBP, Pulse, TotalSleep, SleepQual, Energy, Pain, Steps, Hydration, Temp, humidity, aqi, diet, spo2, sudden stress) plus optional Glucose/BMI."
    )
    
    lookback_days = st.slider("Analysis Lookback Window (Days)", min_value=14, max_value=120, value=30, step=1)
    sigma_threshold = st.slider("Multivariate Anomaly Threshold (Sigma)", min_value=1.2, max_value=3.5, value=2.0, step=0.1)
    
    st.divider()
    st.markdown("**Active Phenotype Priority Flags:**")
    st.code(", ".join(profile_cfg["primary_flags"]))

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    if "Day" in df.columns:
        df["Day"] = pd.to_datetime(df["Day"], errors="coerce")
else:
    df = load_default_telemetry()

# --- 4. Rigorous 7-Subsystem Physiological & Metabolic Engine ---
def compute_subsystem_strains(row, df_hist, weights):
    def robust_z_strain(val, col, higher_is_worse=True):
        if col not in df_hist.columns or pd.isna(val):
            return 20.0
        s = pd.to_numeric(df_hist[col], errors="coerce").dropna()
        if len(s) < 5:
            return 20.0
        # Use Median & MAD (Median Absolute Deviation) fallback for outlier-resistant baseline
        med = s.median()
        mad = np.median(np.abs(s - med))
        scale = max(1.4826 * mad, s.std(), 1e-5)
        z = (float(val) - med) / scale if higher_is_worse else (med - float(val)) / scale
        return float(np.clip(25.0 + z * 22.0, 0.0, 98.0))

    # 1. Cardiovascular & Hemodynamic Load (SysBP + DiaBP + Pulse pressure coupling)
    sys_s = robust_z_strain(row.get("SysBP", 120), "SysBP", True)
    dia_s = robust_z_strain(row.get("DiaBP", 80), "DiaBP", True)
    pulse_s = robust_z_strain(row.get("Pulse", 70), "Pulse", True)
    cardio = (0.55 * sys_s + 0.25 * dia_s + 0.20 * pulse_s) * weights["cardio"]

    # 2. Metabolic, Glycemic & Sedentary Load (Steps deficit + Dietary load + optional Glucose/BMI)
    step_s = robust_z_strain(row.get("Steps", 6500), "Steps", False)
    diet_s = robust_z_strain(row.get("diet", 1), "diet", True)
    if "Glucose" in df_hist.columns and pd.notna(row.get("Glucose")):
        gluc_s = robust_z_strain(row.get("Glucose"), "Glucose", True)
        metabolic_raw = 0.45 * gluc_s + 0.30 * step_s + 0.25 * diet_s
    else:
        metabolic_raw = 0.55 * step_s + 0.45 * diet_s
    metabolic = metabolic_raw * weights["metabolic"]

    # 3. Cardiopulmonary & Environmental Load (AQI + SpO2 dip + Heat/Humidity stress)
    aqi_s = robust_z_strain(row.get("aqi", 100), "aqi", True)
    spo2_s = robust_z_strain(row.get("spo2", 98), "spo2", False)
    temp_s = robust_z_strain(row.get("Temp", 28), "Temp", True)
    respiratory = (0.50 * aqi_s + 0.35 * spo2_s + 0.15 * temp_s) * weights["respiratory"]

    # 4. Sleep Architecture & Recovery Deficit (Duration + Quality fragmentation + Energy)
    dur_s = robust_z_strain(row.get("TotalSleep", 7.0), "TotalSleep", False)
    qual_s = robust_z_strain(row.get("SleepQual", 4.0), "SleepQual", False)
    eng_s = robust_z_strain(row.get("Energy", 7.0), "Energy", False)
    recovery = (0.45 * dur_s + 0.35 * qual_s + 0.20 * eng_s) * weights["recovery"]

    # 5. Musculoskeletal & Lumbar Pain Load (Pain + Nocturnal Sleep Disruption Coupling)
    pain_val = float(row.get("Pain", 0))
    pain_base = robust_z_strain(pain_val, "Pain", True) if pain_val > 0 else 10.0
    nocturnal_coupling = 16.0 if (pain_val >= 2 and float(row.get("SleepQual", 4.0)) <= 3.0) else 0.0
    musculoskeletal = (pain_base + nocturnal_coupling) * weights["musculoskeletal"]

    # 6. Hydration & Thermoregulatory Balance (Hydration deficit + Ambient Humidity/Temp)
    hyd_s = robust_z_strain(row.get("Hydration", 2.4), "Hydration", False)
    hum_s = robust_z_strain(row.get("humidity", 60), "humidity", True)
    hydration = (0.75 * hyd_s + 0.25 * hum_s) * weights["hydration"]

    # 7. Acute Autonomic & Neuro-Endocrine Stress
    stress_flag = float(row.get("sudden stress", 0))
    autonomic = ((stress_flag * 55.0) + (0.25 * pulse_s)) * weights["autonomic"]

    strains = {
        "Cardiovascular & Hemodynamic": round(float(np.clip(cardio, 0, 100)), 1),
        "Metabolic & Glycemic Load": round(float(np.clip(metabolic, 0, 100)), 1),
        "Cardiopulmonary & Environmental": round(float(np.clip(respiratory, 0, 100)), 1),
        "Sleep & Recovery Deficit": round(float(np.clip(recovery, 0, 100)), 1),
        "Musculoskeletal & Lumbar Load": round(float(np.clip(musculoskeletal, 0, 100)), 1),
        "Hydration & Thermoregulation": round(float(np.clip(hydration, 0, 100)), 1),
        "Autonomic Stress": round(float(np.clip(autonomic, 0, 100)), 1),
    }
    bottleneck = max(strains, key=strains.get)
    return strains, bottleneck, strains[bottleneck]

# Compute latest day & rolling 7-day average strains to eliminate single-day noise
latest = df.iloc[-1]
strains_now, top_bottleneck, top_strain_val = compute_subsystem_strains(latest, df, profile_cfg["weights"])

# Compute 7-day rolling subsystem strains for clinical stability verification
recent_7 = df.tail(7)
rolling_strains_list = [compute_subsystem_strains(r, df, profile_cfg["weights"])[0] for _, r in recent_7.iterrows()]
rolling_avg_strains = pd.DataFrame(rolling_strains_list).mean().round(1).to_dict()
sustained_bottleneck = max(rolling_avg_strains, key=rolling_avg_strains.get)

# Multivariate Anomaly Index (Robust MAD-scaled Z-scores across all active telemetry)
candidate_cols = [
    c for c in ["SysBP", "DiaBP", "Pulse", "TotalSleep", "SleepQual", "Energy", "Pain", "Steps", "Hydration", "aqi", "diet", "spo2", "Glucose"]
    if c in df.columns
]
z_latest = {}
for c in candidate_cols:
    s = pd.to_numeric(df[c], errors="coerce").dropna()
    med = s.median()
    scale = max(1.4826 * np.median(np.abs(s - med)), s.std(), 1e-5)
    z_latest[c] = abs((float(latest[c]) - med) / scale)

driver_col = max(z_latest, key=z_latest.get) if z_latest else "SysBP"
anomaly_sigma = round(float(np.sqrt(np.mean([v**2 for v in z_latest.values()])) * 1.45), 2) if z_latest else 1.5

# --- 5. Main Clinical Dashboard Header & KPI Strip ---
st.title("🛡️ Multi-Domain Health Risk Engine: Clinical & Longevity Command")
st.markdown(f"**Active Calibration:** `{selected_profile}` | **Sample Depth:** `{len(df)} Days`")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Acute Bottleneck (Today)", top_bottleneck, f"{top_strain_val}% Strain")
kpi2.metric("Sustained Bottleneck (7-Day Avg)", sustained_bottleneck, f"{rolling_avg_strains[sustained_bottleneck]}% Avg")
kpi3.metric(
    "Multivariate Anomaly Index",
    f"{anomaly_sigma} Sigma",
    "Clinical Flag Triggered" if anomaly_sigma >= sigma_threshold else "Within Baseline",
    delta_color="inverse" if anomaly_sigma >= sigma_threshold else "normal"
)
kpi4.metric("Primary Statistical Driver", driver_col, f"Z = {round(z_latest.get(driver_col, 0), 2)}")

st.divider()

# --- 6. Subsystem Comparison: Acute (Today) vs. Sustained (7-Day Mean) ---
st.subheader("📊 7-Subsystem Strain Matrix: Acute vs. 7-Day Sustained Load")
comp_df = pd.DataFrame({
    "Subsystem": list(strains_now.keys()),
    "Today (Acute %)": list(strains_now.values()),
    "7-Day Mean (%)": [rolling_avg_strains[k] for k in strains_now.keys()]
})
comp_melted = comp_df.melt(id_vars=["Subsystem"], var_name="Window", value_name="Strain (%)")

strain_chart = (
    alt.Chart(comp_melted)
    .mark_bar()
    .encode(
        x=alt.X("Subsystem:N", sort="-y", title="Physiological Subsystem"),
        y=alt.Y("Strain (%):Q", scale=alt.Scale(domain=[0, 100]), title="Normalized Strain (%)"),
        color=alt.Color("Window:N", scale=alt.Scale(range=["#1f77b4", "#ff7f0e"])),
        xOffset="Window:N",
        tooltip=["Subsystem", "Window", "Strain (%)"]
    )
    .properties(height=340)
)
st.altair_chart(strain_chart, use_container_width=True)

# --- 7. Multi-Domain Longitudinal Trends (Properly Scaled Panels) ---
st.subheader(f"📈 {lookback_days}-Day Multi-Domain Telemetry Trends")
recent_df = df.tail(lookback_days).copy()

t_col1, t_col2, t_col3 = st.columns(3)

with t_col1:
    st.markdown("**1. Hemodynamic Load (SysBP / DiaBP)**")
    bp_m = recent_df.melt(id_vars=["Day"], value_vars=["SysBP", "DiaBP"], var_name="Metric", value_name="mmHg")
    bp_c = alt.Chart(bp_m).mark_line(point=True).encode(
        x="Day:T", y=alt.Y("mmHg:Q", scale=alt.Scale(zero=False)), color="Metric:N"
    ).properties(height=260)
    st.altair_chart(bp_c, use_container_width=True)

with t_col2:
    st.markdown("**2. Sleep Quality & Lumbar Pain (0–5)**")
    sp_m = recent_df.melt(id_vars=["Day"], value_vars=["SleepQual", "Pain"], var_name="Metric", value_name="Score")
    sp_c = alt.Chart(sp_m).mark_line(point=True).encode(
        x="Day:T", y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 5])), color="Metric:N"
    ).properties(height=260)
    st.altair_chart(sp_c, use_container_width=True)

with t_col3:
    st.markdown("**3. Metabolic Mobility (Daily Steps)**")
    st_c = alt.Chart(recent_df).mark_area(opacity=0.4, line=True, color="#2ca02c").encode(
        x="Day:T", y=alt.Y("Steps:Q", scale=alt.Scale(zero=False))
    ).properties(height=260)
    st.altair_chart(st_c, use_container_width=True)

# --- 8. Dual Clinical & Patient Actionable Interpretation ---
st.divider()
st.subheader("🩺 Clinical & Patient Decision Support Brief")

c_left, c_right = st.columns(2)
with c_left:
    st.markdown("#### 👤 Patient Takeaway (Daily Self-Regulation)")
    st.info(
        f"**Immediate Focus:** Today's highest strain is **{top_bottleneck}** ({top_strain_val}%), "
        f"while your 7-day sustained bottleneck is **{sustained_bottleneck}** ({rolling_avg_strains[sustained_bottleneck]}%).\n\n"
        f"**Actionable Signal:** Primary statistical deviation is in **{driver_col}**. "
        f"Monitor whether acute spikes settle within 48 hours or persist into your 7-day rolling baseline."
    )

with c_right:
    st.markdown("#### ⚕️ Physician Takeaway (Diagnostic & Recovery Plan)")
    active_flags = [k for k, v in rolling_avg_strains.items() if v >= 60.0]
    flag_summary = ", ".join(active_flags) if active_flags else "No subsystems exceeding 60% sustained strain"
    st.warning(
        f"**Phenotype Lens:** `{selected_profile}`\n\n"
        f"**Sustained Clinical Flags (≥60% 7-Day Strain):** {flag_summary}.\n\n"
        f"**Diagnostic Guidance:** Differentiate transient single-day spikes (`{top_bottleneck}`) from chronic multi-day drift (`{sustained_bottleneck}`) before adjusting pharmacotherapy or rehabilitation load."
    )
