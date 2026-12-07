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
st.caption("Unity in Physiological Laws • Diversity Across Global Populations & Personal N-of-1 Baselines")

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
# Inclusive Global & Personal Phenotype Profiles
# ---------------------------------------------------------------------------
DIVERSITY_PROFILES = {
    "South Asian (ICMR-INDIAB & LASI)": {
        "cohort": "ICMR-INDIAB (N = 113,043) & LASI (N = 73,396)",
        "is_personal": False,
        "sys_base": 115.0, "dia_base": 75.0, "pulse_base": 68.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.6, "aqi_base": 55.0, "temp_base": 24.5,
        "spo2_base": 98.0, "sugar_base": 98.0,
        "sensitivities": {
            "SysBP": 1.35, "DiaBP": 1.25, "BloodSugar": 1.40, "MetabolicLoad": 1.35,
            "Steps": 1.30, "diet": 1.30, "aqi": 1.25, "TotalSleep": 1.15,
        },
        "context_note": "Earlier vascular & glycemic inflection (~115 mmHg SysBP; >98 mg/dL fasting glucose); post-meal movement (Steps) and carbohydrate balance are high-leverage controls.",
    },
    "African / Afro-Caribbean (AWI-Gen & H3Africa)": {
        "cohort": "AWI-Gen / H3Africa & Jackson Heart Study (N > 25,000)",
        "is_personal": False,
        "sys_base": 115.0, "dia_base": 75.0, "pulse_base": 68.0, "sleep_base": 7.4,
        "steps_base": 7500.0, "hyd_base": 2.6, "aqi_base": 50.0, "temp_base": 25.0,
        "spo2_base": 98.0, "sugar_base": 100.0,
        "sensitivities": {
            "SysBP": 1.40, "DiaBP": 1.35, "Hydration": 1.25,
            "BloodSugar": 1.25, "MetabolicLoad": 1.20, "TotalSleep": 1.15,
        },
        "context_note": "Heightened vascular & sodium-volume sensitivity; systolic/diastolic pressure control, steady hydration, and sleep regularity are primary levers.",
    },
    "Latin American / High-Altitude (ENSANUT & MCPS)": {
        "cohort": "ENSANUT & Mexico City Prospective Study (N > 150,000)",
        "is_personal": False,
        "sys_base": 117.0, "dia_base": 76.0, "pulse_base": 69.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.5, "aqi_base": 50.0, "temp_base": 22.0,
        "spo2_base": 95.0, "sugar_base": 100.0,
        "sensitivities": {
            "BloodSugar": 1.40, "MetabolicLoad": 1.35, "Steps": 1.30,
            "diet": 1.30, "aqi": 1.25, "Hydration": 1.20, "spo2": 1.20,
        },
        "context_note": "High-altitude resting SpO2 equilibrium (~94–96%) with strong metabolic sensitivity to glycemic load, movement, and urban air quality.",
    },
    "East Asian (KoGES & Japan NDB)": {
        "cohort": "Korean Genome & Epidemiology Study (N > 210,000)",
        "is_personal": False,
        "sys_base": 116.0, "dia_base": 75.0, "pulse_base": 67.0, "sleep_base": 7.2,
        "steps_base": 8500.0, "hyd_base": 2.2, "aqi_base": 40.0, "temp_base": 22.0,
        "spo2_base": 98.0, "sugar_base": 100.0,
        "sensitivities": {
            "SysBP": 1.35, "DiaBP": 1.30, "BloodSugar": 1.25, "MetabolicLoad": 1.20,
            "TotalSleep": 1.20, "Steps": 1.15, "sudden stress": 1.15,
        },
        "context_note": "Steep cerebrovascular slope per +10 mmHg rise in systolic BP; blood pressure stability and restorative sleep govern vascular protection.",
    },
    "European / Temperate (UK Biobank)": {
        "cohort": "UK Biobank Prospective Cohort (N = 502,411)",
        "is_personal": False,
        "sys_base": 122.0, "dia_base": 78.0, "pulse_base": 68.0, "sleep_base": 7.6,
        "steps_base": 8500.0, "hyd_base": 2.2, "aqi_base": 35.0, "temp_base": 20.5,
        "spo2_base": 98.0, "sugar_base": 102.0,
        "sensitivities": {
            "Steps": 1.25, "TotalSleep": 1.20, "aqi": 1.25,
            "SysBP": 1.15, "BloodSugar": 1.20, "MetabolicLoad": 1.15,
        },
        "context_note": "Accelerometry and metabolic curves highlight daily movement (< 6,000 steps), glycemic balance, and sleep consistency.",
    },
    "Personal N-of-1 Equilibrium (Respects Your Long-Term Normal)": {
        "cohort": "Self-Calibrated Individual Baseline (N = 1 Longitudinal History)",
        "is_personal": True,
        "sys_base": 118.0, "dia_base": 76.0, "pulse_base": 67.0, "sleep_base": 7.5,
        "steps_base": 7500.0, "hyd_base": 2.4, "aqi_base": 45.0, "temp_base": 23.0,
        "spo2_base": 98.0, "sugar_base": 100.0,
        "sensitivities": {},
        "context_note": "Anchored strictly to YOUR personal multi-day median—so a steady, long-standing personal plateau is respected as your normal equilibrium.",
    },
}

VITAL_METADATA = {
    "SysBP": ("Systolic BP (mmHg)", "Prioritize calm rest, slow breathing, sodium moderation, and clinician BP review."),
    "DiaBP": ("Diastolic BP (mmHg)", "Focus on vascular relaxation, hydration balance, and evening stress reduction."),
    "BloodSugar": ("Measured Blood Sugar (mg/dL)", "Compare against your personal baseline; a gentle 15-minute post-meal walk and balanced carbs ease glycemic load."),
    "MetabolicLoad": ("Derived Metabolic & Glycemic Load (%)", "Computed from Steps, Diet, Sleep & Pulse (when glucose isn't measured): gentle post-meal walking and meal regularity ease metabolic strain."),
    "Pulse": ("Resting Pulse (bpm)", "Allow autonomic recovery, gentle pacing, and adequate hydration."),
    "TotalSleep": ("Sleep Duration (hrs)", "Protect uninterrupted sleep hours to restore neuro-cardiovascular and glycemic balance."),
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
# Derive Transparent Metabolic & Glycemic Load Series From Non-Invasive Vitals
# ---------------------------------------------------------------------------
def compute_metabolic_load_series(df: pd.DataFrame, steps_ref: float, sleep_ref: float, pulse_ref: float) -> pd.Series:
    step_load = np.clip((steps_ref - df["Steps"]) / 4500.0, 0.0, 1.0) * 40.0
    diet_load = np.clip((8.5 - df["diet"]) / 4.5, 0.0, 1.0) * 35.0
    sleep_load = np.clip((sleep_ref - df["TotalSleep"]) / 2.8, 0.0, 1.0) * 15.0
    pulse_load = np.clip((df["Pulse"] - pulse_ref) / 20.0, 0.0, 1.0) * 10.0
    return np.round(np.clip(step_load + diet_load + sleep_load + pulse_load, 0.0, 100.0), 1)

# ---------------------------------------------------------------------------
# Background Sifting Engine: Evaluates All Active Channels -> Ranks Top 3
# ---------------------------------------------------------------------------
def sift_all_vitals(
    df: pd.DataFrame,
    profile: dict,
    age_factor: float,
    spot_sugar: float,
    personal_sugar_norm: float,
) -> pd.DataFrame:
    row = df.iloc[-1]
    sens = profile["sensitivities"]

    # If Personal N-of-1 mode is selected, calibrate baselines to the user's own historical median
    if profile["is_personal"] and len(df) >= 5:
        sys_b = float(df["SysBP"].median())
        dia_b = float(df["DiaBP"].median())
        pulse_b = float(df["Pulse"].median())
        sleep_b = float(df["TotalSleep"].median())
        steps_b = float(df["Steps"].median())
        hyd_b = float(df["Hydration"].median())
        aqi_b = float(df["aqi"].median())
        temp_b = float(df["Temp"].median())
        spo2_b = float(df["spo2"].median())
        diet_b = float(df["diet"].median())
    else:
        sys_b, dia_b, pulse_b = profile["sys_base"], profile["dia_base"], profile["pulse_base"]
        sleep_b, steps_b, hyd_b = profile["sleep_base"], profile["steps_base"], profile["hyd_base"]
        aqi_b, temp_b, spo2_b = profile["aqi_base"], profile["temp_base"], profile["spo2_base"]
        diet_b = 8.5

    raw_strain = {
        "SysBP": max(0.0, (row["SysBP"] - sys_b) / 24.0) * 100.0 * age_factor,
        "DiaBP": max(0.0, (row["DiaBP"] - dia_b) / 16.0) * 100.0 * age_factor,
        "Pulse": max(0.0, (row["Pulse"] - pulse_b) / 20.0) * 100.0,
        "TotalSleep": max(0.0, (sleep_b - row["TotalSleep"]) / 2.8) * 100.0,
        "SleepQual": max(0.0, (8.0 - row["SleepQual"]) / 5.0) * 100.0,
        "Energy": max(0.0, (8.0 - row["Energy"]) / 5.0) * 100.0,
        "Pain": (row["Pain"] / 3.0) * 100.0,
        "Steps": max(0.0, (steps_b - row["Steps"]) / 4500.0) * 100.0,
        "Hydration": max(0.0, (hyd_b - row["Hydration"]) / 1.1) * 100.0,
        "Temp": (abs(row["Temp"] - temp_b) / 9.0) * 100.0,
        "humidity": max(0.0, (row["humidity"] - 65.0) / 25.0) * 100.0,
        "aqi": max(0.0, (row["aqi"] - aqi_b) / 115.0) * 100.0,
        "diet": max(0.0, (diet_b - row["diet"]) / 4.5) * 100.0,
        "spo2": max(0.0, (spo2_b - row["spo2"]) / 4.0) * 100.0,
        "sudden stress": (row["sudden stress"] / 2.0) * 100.0,
        "MetabolicLoad": float(row["MetabolicLoad"]),
    }

    current_vals = {col: row[col] for col in raw_strain}

    # Include Measured Blood Sugar only if present in CSV or entered in sidebar
    sugar_val = None
    if "BloodSugar" in row.index and pd.notna(row["BloodSugar"]) and float(row["BloodSugar"]) > 0:
        sugar_val = float(row["BloodSugar"])
    elif spot_sugar > 0:
        sugar_val = float(spot_sugar)

    if sugar_val is not None:
        sugar_ref = float(personal_sugar_norm) if personal_sugar_norm > 0 else profile["sugar_base"]
        raw_strain["BloodSugar"] = max(0.0, (sugar_val - sugar_ref) / 65.0) * 100.0
        current_vals["BloodSugar"] = sugar_val

    records = []
    for col, val in raw_strain.items():
        w = sens.get(col, 1.0)
        weighted = float(np.clip(val * w, 0.0, 100.0))
        label, advice = VITAL_METADATA[col]
        records.append({
            "Channel": col,
            "Parameter": label,
            "Current": current_vals[col],
            "Strain_Pct": round(weighted, 1),
            "Advice": advice,
        })

    ranked = pd.DataFrame(records).sort_values("Strain_Pct", ascending=False).reset_index(drop=True)
    total_strain = ranked["Strain_Pct"].sum()
    ranked["Share_Pct"] = np.round((ranked["Strain_Pct"] / total_strain * 100.0), 1) if total_strain > 0 else 0.0
    return ranked

# ---------------------------------------------------------------------------
# Sidebar — Clean, Inclusive Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🌍 Unity & Diversity Controls")
    selected_region = st.selectbox("1. Population Cohort or Personal N-of-1", list(DIVERSITY_PROFILES.keys()), index=0)
    age_bracket = st.selectbox(
        "2. Age Group",
        ["Adult (30–59 yrs)", "Senior (60–74 yrs)", "Elder Longevity (75+ yrs)"],
        index=0,
    )
    age_mult = {"Adult (30–59 yrs)": 1.00, "Senior (60–74 yrs)": 1.06, "Elder Longevity (75+ yrs)": 1.10}[age_bracket]
    uploaded_file = st.file_uploader("3. Upload Your Vitals CSV (Optional)", type=["csv"])

    with st.expander("🩸 Optional: Blood Sugar & Personal Normal"):
        spot_sugar = st.number_input("Today's Blood Sugar (mg/dL — 0 = Not Measured)", 0, 500, 0, 5)
        personal_sugar_norm = st.number_input("Your Long-Term Personal Normal Sugar (mg/dL — 0 = Use Cohort)", 0, 300, 0, 5)

profile = DIVERSITY_PROFILES[selected_region]
df = pd.read_csv(uploaded_file) if uploaded_file is not None else pd.read_csv(StringIO(SAMPLE_CSV))
source_label = uploaded_file.name if uploaded_file is not None else "Built-In 30-Day Reference"

missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
if missing:
    st.error(f"Missing columns in CSV: {missing}")
    st.stop()

df["MetabolicLoad"] = compute_metabolic_load_series(
    df, profile["steps_base"], profile["sleep_base"], profile["pulse_base"]
)

latest_row = df.iloc[-1]
ranked_vitals = sift_all_vitals(df, profile, age_mult, spot_sugar, personal_sugar_norm)
top3 = ranked_vitals.head(3)
top1 = top3.iloc[0]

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
        f"🟢 **GREEN EQUILIBRIUM — All Channels Stable (Peak Strain: {top1['Strain_Pct']}%)**\n\n"
        f"**Clinical & Patient Action:** No single vital is creating a bottleneck today."
    )

st.subheader(f"🎯 Sifted Result: Top 3 Fundamental Vitals Governing Today (Day {int(latest_row['Day'])})")
st.caption(f"Calibration: **{profile['cohort']}** — {profile['context_note']}")

cols = st.columns(3)
for i in range(3):
    item = top3.iloc[i]
    ch = item["Channel"]
    val_str = (
        f"{item['Current']:.1f}"
        if ch in ["TotalSleep", "Hydration", "Temp", "MetabolicLoad"]
        else f"{int(round(item['Current']))}"
    )
    if ch in df.columns:
        avg_7 = df[ch].tail(7).mean()
        delta_text = f"{item['Strain_Pct']}% Strain | 7-Day Avg: {avg_7:.1f}"
    else:
        delta_text = f"{item['Strain_Pct']}% Strain | Spot Reading"
    cols[i].metric(
        f"#{i+1} Constraint: {item['Parameter']}",
        val_str,
        delta_text,
    )

st.subheader(f"📈 Trajectory of Governing Time-Series Parameters ({source_label} • {len(df)} Days)")
plot_cols = [c for c in top3["Channel"].tolist() if c in df.columns]
if plot_cols:
    means = df[plot_cols].mean().replace(0, 1.0)
    norm_df = (df.set_index("Day")[plot_cols] / means) * 100.0
    norm_df.columns = [f"{VITAL_METADATA[c][0]} (% of Mean)" for c in plot_cols]
    st.line_chart(norm_df)

with st.expander(f"🔍 Drill Down: View All {len(ranked_vitals)} Sifted Channels (Ranked Highest to Lowest Strain)"):
    st.dataframe(
        ranked_vitals[["Parameter", "Current", "Strain_Pct", "Share_Pct", "Advice"]],
        use_container_width=True,
        hide_index=True,
    )
