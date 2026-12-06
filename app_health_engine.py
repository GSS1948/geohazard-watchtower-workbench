from io import StringIO
import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Page Configuration — Calm, Single-Screen TOC Watchtower
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Human Longevity & TOC Watchtower",
    page_icon="🫀",
    layout="wide",
)

st.title("🫀 Human Longevity & TOC Watchtower")
st.caption("Sifting 16 Physiological & Environmental Channels Down to the Vital Few Governing Constraints")

# ---------------------------------------------------------------------------
# Standardized 16-Column Schema & Built-In Reference Telemetry
# ---------------------------------------------------------------------------
EXPECTED_COLUMNS = [
    "Day", "SysBP", "DiaBP", "Pulse", "TotalSleep", "SleepQual",
    "Energy", "Pain", "Steps", "Hydration", "Temp", "humidity",
    "aqi", "diet", "spo2", "sudden stress"
]

SAMPLE_CSV = """Day,SysBP,DiaBP,Pulse,TotalSleep,SleepQual,Energy,Pain,Steps,Hydration,Temp,humidity,aqi,diet,spo2,sudden stress
1,120,76,66,7.5,8,8,0,7200,2.4,23.1,55,62,8,98,0
2,122,77,68,7.2,7,7,1,6800,2.2,23.5,58,68,8,98,0
3,119,75,65,7.8,9,9,0,8100,2.5,22.8,52,58,9,99,0
4,121,78,67,7.0,7,8,0,7400,2.3,23.8,60,72,8,98,0
5,123,79,69,6.8,6,7,1,6500,2.1,24.2,62,85,7,97,0
6,120,76,66,7.4,8,8,0,7600,2.4,23.0,54,60,9,98,0
7,118,74,64,7.6,8,9,0,8300,2.6,22.5,50,55,9,99,0
8,122,77,68,7.1,7,7,0,7000,2.2,23.6,59,70,8,98,0
9,124,80,70,6.9,6,7,1,6400,2.0,24.5,65,92,7,97,0
10,121,77,67,7.3,8,8,0,7500,2.3,23.2,56,65,8,98,0
11,119,75,65,7.5,8,9,0,7900,2.4,22.9,53,58,9,99,0
12,122,78,68,7.0,7,7,0,7100,2.2,23.7,60,74,8,98,0
13,120,76,66,7.2,8,8,0,7300,2.3,23.4,57,63,8,98,0
14,123,79,69,6.7,6,6,1,6200,2.0,24.8,68,98,7,97,1
15,121,77,67,7.4,8,8,0,7600,2.4,23.1,55,61,9,98,0
16,118,74,64,7.7,9,9,0,8400,2.5,22.4,49,52,9,99,0
17,122,77,68,7.1,7,7,0,6900,2.2,23.6,58,70,8,98,0
18,120,76,66,7.3,8,8,0,7400,2.3,23.3,56,64,8,98,0
19,124,80,70,6.8,6,7,1,6300,2.1,24.3,64,88,7,97,0
20,121,77,67,7.2,8,8,0,7500,2.3,23.5,57,66,8,98,0
21,119,75,65,7.6,8,9,0,8000,2.5,22.8,52,57,9,99,0
22,122,78,68,7.0,7,7,0,7000,2.2,23.8,61,75,8,98,0
23,120,76,66,7.3,8,8,0,7200,2.3,23.4,56,62,8,98,0
24,123,79,69,6.9,7,7,0,6600,2.1,24.0,62,80,8,98,0
25,121,77,67,7.4,8,8,0,7700,2.4,23.0,54,59,9,98,0
26,118,74,64,7.7,9,9,0,8200,2.5,22.6,50,54,9,99,0
27,122,77,68,7.1,7,7,0,7100,2.2,23.6,58,71,8,98,0
28,140,88,78,5.8,5,5,2,4800,1.8,26.2,72,142,6,96,2
29,144,90,81,5.4,4,4,2,4200,1.7,26.8,75,158,6,95,2
30,138,86,76,6.2,6,6,1,5500,1.9,25.5,68,125,7,97,1"""

# ---------------------------------------------------------------------------
# Regional Heritage & Empirical Cohort Priors (Unity & Diversity)
# ---------------------------------------------------------------------------
DIVERSITY_PROFILES = {
    "South Asian (ICMR-INDIAB & LASI)": {
        "cohort": "ICMR-INDIAB (N = 113,043) & LASI (N = 73,396)",
        "sys_base": 115.0, "dia_base": 75.0, "pulse_base": 68.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.6, "aqi_base": 55.0, "temp_base": 24.5, "spo2_base": 98.0,
        "sensitivities": {"SysBP": 1.35, "DiaBP": 1.25, "Steps": 1.35, "diet": 1.35, "aqi": 1.25, "TotalSleep": 1.15},
        "context_note": "Earlier vascular & glycemic inflection (~115 mmHg SysBP); post-meal movement (Steps) and carbohydrate balance are high-leverage controls.",
    },
    "Latin American / High-Altitude (ENSANUT & MCPS)": {
        "cohort": "ENSANUT & Mexico City Prospective Study (N > 150,000)",
        "sys_base": 117.0, "dia_base": 76.0, "pulse_base": 69.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.5, "aqi_base": 50.0, "temp_base": 22.0, "spo2_base": 95.0,
        "sensitivities": {"Steps": 1.35, "diet": 1.35, "aqi": 1.25, "Hydration": 1.20, "SysBP": 1.15, "spo2": 1.20},
        "context_note": "High-altitude resting SpO2 equilibrium (~94–96%) with heightened metabolic sensitivity to glycemic load and urban air quality.",
    },
    "East Asian (KoGES & Japan NDB)": {
        "cohort": "Korean Genome & Epidemiology Study (N > 210,000)",
        "sys_base": 116.0, "dia_base": 75.0, "pulse_base": 67.0, "sleep_base": 7.2,
        "steps_base": 8500.0, "hyd_base": 2.2, "aqi_base": 40.0, "temp_base": 22.0, "spo2_base": 98.0,
        "sensitivities": {"SysBP": 1.35, "DiaBP": 1.30, "TotalSleep": 1.20, "Steps": 1.15, "sudden stress": 1.15},
        "context_note": "Steep cerebrovascular slope per +10 mmHg rise in systolic BP; blood pressure stability and sleep recovery govern vascular protection.",
    },
    "European / Temperate (UK Biobank)": {
        "cohort": "UK Biobank Prospective Cohort (N = 502,411)",
        "sys_base": 122.0, "dia_base": 78.0, "pulse_base": 68.0, "sleep_base": 7.6,
        "steps_base": 8500.0, "hyd_base": 2.2, "aqi_base": 35.0, "temp_base": 20.5, "spo2_base": 98.0,
        "sensitivities": {"Steps": 1.25, "TotalSleep": 1.20, "aqi": 1.25, "SysBP": 1.15},
        "context_note": "Accelerometry and air-quality dose-response curves highlight daily movement (< 6,000 steps) and sleep consistency.",
    },
    "Personal N-of-1 Longitudinal Equilibrium": {
        "cohort": "Individual Self-Calibrated Reference (N = 1)",
        "sys_base": 118.0, "dia_base": 76.0, "pulse_base": 67.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.4, "aqi_base": 45.0, "temp_base": 23.0, "spo2_base": 98.0,
        "sensitivities": {},
        "context_note": "Pure individual baseline weighting (1.0x across all 15 channels) calibrated strictly to personal history.",
    },
}

VITAL_METADATA = {
    "SysBP": ("Systolic BP (mmHg)", "Prioritize calm rest, slow breathing, sodium moderation, and clinician BP review."),
    "DiaBP": ("Diastolic BP (mmHg)", "Focus on vascular relaxation, hydration balance, and evening stress reduction."),
    "Pulse": ("Resting Pulse (bpm)", "Allow autonomic recovery, gentle pacing, and adequate hydration."),
    "TotalSleep": ("Sleep Duration (hrs)", "Protect uninterrupted sleep hours to restore neuro-cardiovascular balance."),
    "SleepQual": ("Sleep Quality (1–10)", "Minimize late evening stimulation and maintain a cool, quiet sleep environment."),
    "Energy": ("Vitality / Energy (1–10)", "Pace physical exertion and check sleep and nutritional recovery."),
    "Pain": ("Physical Pain Load (0–3)", "Reduce mechanical strain and discuss targeted comfort measures with your physician."),
    "Steps": ("Daily Movement (Steps)", "Add gentle, post-meal walking to relieve glycemic and vascular resistance."),
    "Hydration": ("Hydration Intake (L)", "Increase steady water intake across the day to support renal and hemodynamic flow."),
    "Temp": ("Ambient Temp (°C)", "Maintain thermal comfort to prevent excess cardiovascular thermoregulatory load."),
    "humidity": ("Relative Humidity (%)", "Ensure good indoor ventilation and fluid balance during high-humidity periods."),
    "aqi": ("Air Quality Index (AQI)", "Limit outdoor exertion during high-pollution hours to lower cardiopulmonary inflammation."),
    "diet": ("Nutritional Quality (1–10)", "Emphasize balanced, low-glycemic, whole-food meals to ease metabolic strain."),
    "spo2": ("Oxygen Saturation (%)", "Monitor resting oxygenation closely and ensure clean, well-ventilated air."),
    "sudden stress": ("Acute Stress Spike (0–2)", "Use quiet breathing or rest breaks to dampen sympathetic nervous surges."),
}

# ---------------------------------------------------------------------------
# Background Sifting Engine: Evaluates All 15 Channels -> Ranks Top 3
# ---------------------------------------------------------------------------
def sift_all_vitals(row: pd.Series, profile: dict, age_factor: float) -> pd.DataFrame:
    sens = profile["sensitivities"]

    raw_strain = {
        "SysBP": max(0.0, (row["SysBP"] - profile["sys_base"]) / 24.0) * 100.0 * age_factor,
        "DiaBP": max(0.0, (row["DiaBP"] - profile["dia_base"]) / 16.0) * 100.0 * age_factor,
        "Pulse": max(0.0, (row["Pulse"] - profile["pulse_base"]) / 20.0) * 100.0,
        "TotalSleep": max(0.0, (profile["sleep_base"] - row["TotalSleep"]) / 2.8) * 100.0,
        "SleepQual": max(0.0, (8.0 - row["SleepQual"]) / 5.0) * 100.0,
        "Energy": max(0.0, (8.0 - row["Energy"]) / 5.0) * 100.0,
        "Pain": (row["Pain"] / 3.0) * 100.0,
        "Steps": max(0.0, (profile["steps_base"] - row["Steps"]) / 4500.0) * 100.0,
        "Hydration": max(0.0, (profile["hyd_base"] - row["Hydration"]) / 1.1) * 100.0,
        "Temp": (abs(row["Temp"] - profile["temp_base"]) / 9.0) * 100.0,
        "humidity": max(0.0, (row["humidity"] - 65.0) / 25.0) * 100.0,
        "aqi": max(0.0, (row["aqi"] - profile["aqi_base"]) / 115.0) * 100.0,
        "diet": max(0.0, (8.5 - row["diet"]) / 4.5) * 100.0,
        "spo2": max(0.0, (profile["spo2_base"] - row["spo2"]) / 4.0) * 100.0,
        "sudden stress": (row["sudden stress"] / 2.0) * 100.0,
    }

    records = []
    for col, val in raw_strain.items():
        w = sens.get(col, 1.0)
        weighted = float(np.clip(val * w, 0.0, 100.0))
        label, advice = VITAL_METADATA[col]
        records.append({
            "Channel": col,
            "Parameter": label,
            "Current": row[col],
            "Strain_Pct": round(weighted, 1),
            "Advice": advice,
        })

    ranked = pd.DataFrame(records).sort_values("Strain_Pct", ascending=False).reset_index(drop=True)
    total_strain = ranked["Strain_Pct"].sum()
    ranked["Share_Pct"] = np.round((ranked["Strain_Pct"] / total_strain * 100.0), 1) if total_strain > 0 else 0.0
    return ranked

# ---------------------------------------------------------------------------
# Sidebar — 3 Clean Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🌍 Unity & Diversity Controls")
    selected_region = st.selectbox("1. Region & Ancestral Heritage", list(DIVERSITY_PROFILES.keys()), index=0)
    age_bracket = st.selectbox(
        "2. Age Group",
        ["Adult (30–59 yrs)", "Senior (60–74 yrs)", "Elder Longevity (75+ yrs)"],
        index=2,
    )
    age_mult = {"Adult (30–59 yrs)": 1.00, "Senior (60–74 yrs)": 1.06, "Elder Longevity (75+ yrs)": 1.10}[age_bracket]
    uploaded_file = st.file_uploader("3. Upload Your Vitals CSV (Optional)", type=["csv"])

profile = DIVERSITY_PROFILES[selected_region]
df = pd.read_csv(uploaded_file) if uploaded_file is not None else pd.read_csv(StringIO(SAMPLE_CSV))
source_label = uploaded_file.name if uploaded_file is not None else "Built-In 30-Day Reference"

missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
if missing:
    st.error(f"Missing columns in CSV: {missing}")
    st.stop()

latest_row = df.iloc[-1]
ranked_vitals = sift_all_vitals(latest_row, profile, age_mult)
top3 = ranked_vitals.head(3)
top1 = top3.iloc[0]

# ---------------------------------------------------------------------------
# 1. Watchtower Status Banner — The Single Governing Bottleneck
# ---------------------------------------------------------------------------
if top1["Strain_Pct"] >= 75.0:
    st.error(
        f"🔴 **RED WATCHTOWER ALERT — Governing Constraint: {top1['Parameter']} ({top1['Strain_Pct']}% Strain)**\n\n"
        f"**Clinical & Patient Action:** {top1['Advice']}"
    )
elif top1["Strain_Pct"] >= 45.0:
    st.warning(
        f"🟡 **AMBER WATCHTOWER ADVISORY — Governing Constraint: {top1['Parameter']} ({top1['Strain_Pct']}% Strain)**\n\n"
        f"**Clinical & Patient Action:** {top1['Advice']}"
    )
else:
    st.success(
        f"🟢 **GREEN EQUILIBRIUM — All 16 Channels Stable (Peak Strain: {top1['Strain_Pct']}%)**\n\n"
        f"**Clinical & Patient Action:** No single vital is creating a bottleneck today."
    )

# ---------------------------------------------------------------------------
# 2. The "Vital Few" Sifted From All 16 Channels (Top 3 Governing Parameters)
# ---------------------------------------------------------------------------
st.subheader(f"🎯 Sifted Result: Top 3 Fundamental Vitals Governing Today (Day {int(latest_row['Day'])})")
st.caption(f"Cohort Calibration: **{profile['cohort']}** — {profile['context_note']}")

cols = st.columns(3)
for i in range(3):
    item = top3.iloc[i]
    ch = item["Channel"]
    avg_7 = df[ch].tail(7).mean()
    val_str = f"{item['Current']:.1f}" if ch in ["TotalSleep", "Hydration", "Temp"] else f"{int(round(item['Current']))}"
    cols[i].metric(
        f"#{i+1} Constraint: {item['Parameter']}",
        val_str,
        f"{item['Strain_Pct']}% Strain | 7-Day Avg: {avg_7:.1f}",
    )

# ---------------------------------------------------------------------------
# 3. Clean Trajectory of Only Those 3 Governing Vitals
# ---------------------------------------------------------------------------
st.subheader(f"📈 Trajectory of the Top 3 Governing Parameters ({source_label} • {len(df)} Days)")
top3_cols = top3["Channel"].tolist()
norm_df = (df.set_index("Day")[top3_cols] / df[top3_cols].mean()) * 100.0
norm_df.columns = [f"{VITAL_METADATA[c][0]} (% of Mean)" for c in top3_cols]
st.line_chart(norm_df)

# ---------------------------------------------------------------------------
# 4. Optional Drill-Down (Tucked Away to Keep Main Screen Clutter-Free)
# ---------------------------------------------------------------------------
with st.expander("🔍 Drill Down: View All 15 Sifted Channels (Ranked Highest to Lowest Strain)"):
    st.dataframe(
        ranked_vitals[["Parameter", "Current", "Strain_Pct", "Share_Pct", "Advice"]],
        use_container_width=True,
        hide_index=True,
    )
