import streamlit as st
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & CLINICAL STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Human Longevity & TOC Watchtower",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .alert-red { background-color: #fee2e2; border-left: 6px solid #dc2626; padding: 16px; border-radius: 6px; color: #7f1d1d; margin-bottom: 16px; }
    .alert-amber { background-color: #fef3c7; border-left: 6px solid #d97706; padding: 16px; border-radius: 6px; color: #78350f; margin-bottom: 16px; }
    .alert-green { background-color: #dcfce7; border-left: 6px solid #16a34a; padding: 16px; border-radius: 6px; color: #14532d; margin-bottom: 16px; }
    .metric-card { background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px; }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. TRUE 2D EPIDEMIOLOGICAL MATRIX (COHORT x AGE STRATIFIED)
# Format per cell:
#   sys_inflect, sys_crit, dia_inflect, dia_crit, glu_inflect, glu_crit,
#   spo2_min, sleep_target, steps_target, hydro_target, aqi_inflect,
#   sim_sys_base, sim_dia_base, sim_aqi_base, sim_steps_base, sim_hydro_base, sim_spo2_base
# -----------------------------------------------------------------------------
COHORT_AGE_MATRIX = {
    "South Asian (ICMR-INDIAB & LASI)": {
        "study_note": "Earlier vascular & glycemic inflection; heightened air-quality and warm-climate hydration sensitivity.",
        "Adult (30–59 yrs)": {
            "sys": (115, 138), "dia": (75, 88), "glu": (98, 140), "spo2_min": 96.0,
            "sleep": 7.2, "steps": 7500, "hydro": 2.6, "aqi": (65, 160),
            "sim": {"SysBP": 124, "DiaBP": 81, "Pulse": 74, "TotalSleep": 6.5, "SleepQual": 7.0,
                    "Energy": 7.0, "Pain": 2.0, "Steps": 6200, "Hydration": 2.1, "Temp": 31.0,
                    "humidity": 68, "aqi": 118, "diet": 6.8, "spo2": 97.5, "sudden stress": 3.5}
        },
        "Nordic / High-Latitude (HUNT, FINRISK & SCAPIS)": {
        "study_note": "High cardiometabolic & psychological resilience; strong circadian/sleep sensitivity and ultra-clean air baseline.",
        "Adult (30–59 yrs)": {
            "sys": (120, 142), "dia": (76, 90), "glu": (102, 146), "spo2_min": 97.0,
            "sleep": 7.6, "steps": 9000, "hydro": 2.2, "aqi": (25, 85),
            "sim": {"SysBP": 118, "DiaBP": 75, "Pulse": 64, "TotalSleep": 7.4, "SleepQual": 7.9,
                    "Energy": 8.0, "Pain": 1.5, "Steps": 8900, "Hydration": 2.1, "Temp": 10.0,
                    "humidity": 65, "aqi": 22, "diet": 8.0, "spo2": 98.6, "sudden stress": 2.2}
        },
        "Senior (60–74 yrs)": {
            "sys": (124, 146), "dia": (75, 88), "glu": (106, 154), "spo2_min": 96.5,
            "sleep": 7.4, "steps": 7500, "hydro": 2.1, "aqi": (25, 85),
            "sim": {"SysBP": 125, "DiaBP": 76, "Pulse": 64, "TotalSleep": 7.2, "SleepQual": 7.6,
                    "Energy": 7.6, "Pain": 2.0, "Steps": 7400, "Hydration": 2.0, "Temp": 9.5,
                    "humidity": 66, "aqi": 24, "diet": 8.1, "spo2": 98.2, "sudden stress": 2.0}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (128, 150), "dia": (73, 86), "glu": (110, 160), "spo2_min": 96.0,
            "sleep": 7.2, "steps": 6000, "hydro": 2.0, "aqi": (25, 80),
            "sim": {"SysBP": 131, "DiaBP": 75, "Pulse": 63, "TotalSleep": 7.0, "SleepQual": 7.4,
                    "Energy": 7.2, "Pain": 2.4, "Steps": 5800, "Hydration": 1.9, "Temp": 9.0,
                    "humidity": 66, "aqi": 25, "diet": 8.2, "spo2": 97.8, "sudden stress": 1.9}
        },
        "Senior (60–74 yrs)": {
            "sys": (118, 142), "dia": (74, 86), "glu": (102, 150), "spo2_min": 95.5,
            "sleep": 7.0, "steps": 6000, "hydro": 2.4, "aqi": (60, 150),
            "sim": {"SysBP": 131, "DiaBP": 82, "Pulse": 72, "TotalSleep": 6.3, "SleepQual": 6.8,
                    "Energy": 6.5, "Pain": 2.8, "Steps": 5100, "Hydration": 2.0, "Temp": 30.5,
                    "humidity": 66, "aqi": 122, "diet": 7.0, "spo2": 97.0, "sudden stress": 3.0}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (122, 146), "dia": (72, 85), "glu": (106, 160), "spo2_min": 95.0,
            "sleep": 6.8, "steps": 4500, "hydro": 2.2, "aqi": (55, 140),
            "sim": {"SysBP": 136, "DiaBP": 80, "Pulse": 70, "TotalSleep": 6.1, "SleepQual": 6.6,
                    "Energy": 6.2, "Pain": 3.2, "Steps": 3900, "Hydration": 1.85, "Temp": 30.0,
                    "humidity": 65, "aqi": 125, "diet": 7.2, "spo2": 96.5, "sudden stress": 2.8}
        }
    },       
    "European / Temperate (UK Biobank)": {
        "study_note": "Standard temperate vascular curves; systolic inflection at 122 mmHg; moderate ambient tolerance.",
        "Adult (30–59 yrs)": {
            "sys": (122, 145), "dia": (78, 92), "glu": (105, 150), "spo2_min": 96.5,
            "sleep": 7.5, "steps": 8000, "hydro": 2.3, "aqi": (50, 130),
            "sim": {"SysBP": 121, "DiaBP": 78, "Pulse": 69, "TotalSleep": 7.1, "SleepQual": 7.5,
                    "Energy": 7.4, "Pain": 1.8, "Steps": 7600, "Hydration": 2.1, "Temp": 18.0,
                    "humidity": 60, "aqi": 48, "diet": 7.2, "spo2": 98.2, "sudden stress": 3.0}
        },
        "Senior (60–74 yrs)": {
            "sys": (126, 150), "dia": (76, 90), "glu": (108, 158), "spo2_min": 96.0,
            "sleep": 7.2, "steps": 6500, "hydro": 2.1, "aqi": (45, 125),
            "sim": {"SysBP": 129, "DiaBP": 79, "Pulse": 68, "TotalSleep": 6.8, "SleepQual": 7.1,
                    "Energy": 6.9, "Pain": 2.5, "Steps": 6100, "Hydration": 1.95, "Temp": 17.5,
                    "humidity": 62, "aqi": 52, "diet": 7.4, "spo2": 97.6, "sudden stress": 2.6}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (130, 154), "dia": (74, 88), "glu": (112, 165), "spo2_min": 95.5,
            "sleep": 7.0, "steps": 5000, "hydro": 2.0, "aqi": (45, 120),
            "sim": {"SysBP": 135, "DiaBP": 77, "Pulse": 67, "TotalSleep": 6.6, "SleepQual": 6.9,
                    "Energy": 6.4, "Pain": 3.0, "Steps": 4600, "Hydration": 1.8, "Temp": 17.0,
                    "humidity": 62, "aqi": 55, "diet": 7.5, "spo2": 97.0, "sudden stress": 2.4}
        }
    },
    "East Asian (KoGES)": {
        "study_note": "Steep cerebrovascular sensitivity per +10 mmHg systolic rise; high dependence on restorative sleep.",
        "Adult (30–59 yrs)": {
            "sys": (116, 136), "dia": (75, 86), "glu": (100, 142), "spo2_min": 96.5,
            "sleep": 7.3, "steps": 8000, "hydro": 2.3, "aqi": (55, 145),
            "sim": {"SysBP": 119, "DiaBP": 77, "Pulse": 70, "TotalSleep": 6.4, "SleepQual": 6.9,
                    "Energy": 7.1, "Pain": 1.8, "Steps": 7800, "Hydration": 2.0, "Temp": 21.0,
                    "humidity": 58, "aqi": 76, "diet": 7.6, "spo2": 98.0, "sudden stress": 3.4}
        },
        "Senior (60–74 yrs)": {
            "sys": (120, 140), "dia": (74, 85), "glu": (104, 150), "spo2_min": 96.0,
            "sleep": 7.0, "steps": 6500, "hydro": 2.1, "aqi": (50, 140),
            "sim": {"SysBP": 126, "DiaBP": 78, "Pulse": 69, "TotalSleep": 6.2, "SleepQual": 6.7,
                    "Energy": 6.7, "Pain": 2.4, "Steps": 6200, "Hydration": 1.9, "Temp": 20.0,
                    "humidity": 58, "aqi": 82, "diet": 7.8, "spo2": 97.5, "sudden stress": 2.9}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (124, 144), "dia": (72, 84), "glu": (108, 158), "spo2_min": 95.5,
            "sleep": 6.8, "steps": 5000, "hydro": 2.0, "aqi": (50, 135),
            "sim": {"SysBP": 132, "DiaBP": 76, "Pulse": 68, "TotalSleep": 6.0, "SleepQual": 6.5,
                    "Energy": 6.3, "Pain": 2.9, "Steps": 4700, "Hydration": 1.8, "Temp": 19.5,
                    "humidity": 59, "aqi": 85, "diet": 7.8, "spo2": 97.0, "sudden stress": 2.5}
        }
    },
    "African / Afro-Caribbean (AWI-Gen & H3Africa)": {
        "study_note": "Heightened sodium-volume hemodynamic responsiveness; hydration and pulse-pressure sensitive.",
        "Adult (30–59 yrs)": {
            "sys": (116, 138), "dia": (76, 88), "glu": (102, 145), "spo2_min": 96.0,
            "sleep": 7.2, "steps": 7500, "hydro": 2.7, "aqi": (60, 150),
            "sim": {"SysBP": 127, "DiaBP": 83, "Pulse": 73, "TotalSleep": 6.7, "SleepQual": 7.1,
                    "Energy": 7.3, "Pain": 2.0, "Steps": 7100, "Hydration": 2.1, "Temp": 29.0,
                    "humidity": 64, "aqi": 72, "diet": 7.0, "spo2": 97.8, "sudden stress": 3.1}
        },
        "Senior (60–74 yrs)": {
            "sys": (120, 142), "dia": (75, 87), "glu": (105, 154), "spo2_min": 95.5,
            "sleep": 7.0, "steps": 6000, "hydro": 2.5, "aqi": (55, 145),
            "sim": {"SysBP": 134, "DiaBP": 84, "Pulse": 71, "TotalSleep": 6.5, "SleepQual": 6.9,
                    "Energy": 6.8, "Pain": 2.6, "Steps": 5600, "Hydration": 1.95, "Temp": 28.5,
                    "humidity": 63, "aqi": 78, "diet": 7.1, "spo2": 97.2, "sudden stress": 2.8}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (124, 146), "dia": (74, 86), "glu": (108, 162), "spo2_min": 95.0,
            "sleep": 6.8, "steps": 4500, "hydro": 2.3, "aqi": (55, 140),
            "sim": {"SysBP": 139, "DiaBP": 83, "Pulse": 70, "TotalSleep": 6.3, "SleepQual": 6.7,
                    "Energy": 6.3, "Pain": 3.1, "Steps": 4200, "Hydration": 1.85, "Temp": 28.0,
                    "humidity": 62, "aqi": 80, "diet": 7.2, "spo2": 96.7, "sudden stress": 2.5}
        }
    },
    "Latin American / High-Altitude (ENSANUT & MCPS)": {
        "study_note": "Altitude-adapted SpO2 baseline (93–95% normal at ~2,240m); metabolic-glycemic sensitivity.",
        "Adult (30–59 yrs)": {
            "sys": (118, 140), "dia": (76, 88), "glu": (100, 142), "spo2_min": 93.0,
            "sleep": 7.2, "steps": 7500, "hydro": 2.5, "aqi": (60, 150),
            "sim": {"SysBP": 122, "DiaBP": 79, "Pulse": 75, "TotalSleep": 6.8, "SleepQual": 7.1,
                    "Energy": 7.2, "Pain": 2.0, "Steps": 6900, "Hydration": 2.1, "Temp": 22.0,
                    "humidity": 52, "aqi": 88, "diet": 6.7, "spo2": 94.5, "sudden stress": 3.2}
        },
        "Senior (60–74 yrs)": {
            "sys": (122, 144), "dia": (75, 87), "glu": (104, 150), "spo2_min": 92.5,
            "sleep": 7.0, "steps": 6000, "hydro": 2.3, "aqi": (55, 145),
            "sim": {"SysBP": 128, "DiaBP": 80, "Pulse": 74, "TotalSleep": 6.6, "SleepQual": 6.9,
                    "Energy": 6.7, "Pain": 2.6, "Steps": 5500, "Hydration": 1.95, "Temp": 21.5,
                    "humidity": 50, "aqi": 92, "diet": 6.9, "spo2": 94.0, "sudden stress": 2.8}
        },
        "Elder Longevity (75+ yrs)": {
            "sys": (126, 148), "dia": (74, 86), "glu": (108, 158), "spo2_min": 92.0,
            "sleep": 6.8, "steps": 4500, "hydro": 2.1, "aqi": (55, 140),
            "sim": {"SysBP": 133, "DiaBP": 78, "Pulse": 72, "TotalSleep": 6.4, "SleepQual": 6.7,
                    "Energy": 6.2, "Pain": 3.0, "Steps": 4200, "Hydration": 1.85, "Temp": 21.0,
                    "humidity": 50, "aqi": 95, "diet": 7.0, "spo2": 93.5, "sudden stress": 2.5}
        }
    }
}

# -----------------------------------------------------------------------------
# 3. SYNTHETIC COHORT TRAJECTORY GENERATOR (DYNAMICALLY TIED TO COHORT x AGE)
# -----------------------------------------------------------------------------
def generate_cohort_reference_series(cohort_name: str, age_group: str, days: int = 30) -> pd.DataFrame:
    seed_val = abs(hash((cohort_name, age_group))) % (2**32)
    rng = np.random.default_rng(seed_val)
    base = COHORT_AGE_MATRIX[cohort_name][age_group]["sim"]
    
    rows = []
    for d in range(1, days + 1):
        # Introduce a mild physiological perturbation on Days 28-30 to demonstrate coupling
        surge = 1.0 if d >= 28 else 0.0
        rows.append({
            "Day": d,
            "SysBP": round(base["SysBP"] + rng.normal(0, 2.2) + surge * 7.5, 1),
            "DiaBP": round(base["DiaBP"] + rng.normal(0, 1.5) + surge * 4.5, 1),
            "Pulse": round(base["Pulse"] + rng.normal(0, 2.0) + surge * 3.0, 1),
            "TotalSleep": round(max(4.5, base["TotalSleep"] + rng.normal(0, 0.35) - surge * 0.4), 2),
            "SleepQual": round(np.clip(base["SleepQual"] + rng.normal(0, 0.4) - surge * 0.5, 1, 10), 1),
            "Energy": round(np.clip(base["Energy"] + rng.normal(0, 0.4) - surge * 0.5, 1, 10), 1),
            "Pain": round(np.clip(base["Pain"] + rng.normal(0, 0.3) + surge * 0.4, 0, 10), 1),
            "Steps": int(max(1000, base["Steps"] + rng.normal(0, 450) - surge * 700)),
            "Hydration": round(max(1.0, base["Hydration"] + rng.normal(0, 0.15) - surge * 0.25), 2),
            "Temp": round(base["Temp"] + rng.normal(0, 1.1), 1),
            "humidity": round(np.clip(base["humidity"] + rng.normal(0, 3.5), 25, 95), 1),
            "aqi": round(max(15, base["aqi"] + rng.normal(0, 8.0) + surge * 28.0), 1),
            "diet": round(np.clip(base["diet"] + rng.normal(0, 0.4), 1, 10), 1),
            "spo2": round(np.clip(base["spo2"] + rng.normal(0, 0.35) - surge * 0.3, 88, 100), 1),
            "sudden stress": round(np.clip(base["sudden stress"] + rng.normal(0, 0.5) + surge * 1.2, 0, 10), 1),
        })
    return pd.DataFrame(rows)

# -----------------------------------------------------------------------------
# 4. STRAIN COMPUTATION ENGINE (COHORT x AGE + N-OF-1 PERSONAL EQUILIBRIUM)
# -----------------------------------------------------------------------------
def norm_high(val, low_thresh, high_thresh):
    if high_thresh <= low_thresh:
        return 0.0
    return float(np.clip((val - low_thresh) / (high_thresh - low_thresh) * 100.0, 0.0, 100.0))

def norm_low(val, crit_low, target_ok):
    if target_ok <= crit_low:
        return 0.0
    return float(np.clip((target_ok - val) / (target_ok - crit_low) * 100.0, 0.0, 100.0))

def evaluate_toc_constraints(df: pd.DataFrame, cohort_name: str, age_group: str,
                             use_n_of_1: bool, spot_glucose: float, personal_glu_norm: float):
    spec = COHORT_AGE_MATRIX[cohort_name][age_group]
    latest = df.iloc[-1]
    
    # Optional N-of-1 median blending (respects long-standing personal equilibrium)
    if use_n_of_1 and len(df) >= 7:
        med_sys = float(df["SysBP"].median())
        med_dia = float(df["DiaBP"].median())
        sys_low = max(spec["sys"][0], med_sys + 2.0)
        sys_high = max(spec["sys"][1], med_sys + 16.0)
        dia_low = max(spec["dia"][0], med_dia + 1.5)
        dia_high = max(spec["dia"][1], med_dia + 10.0)
    else:
        sys_low, sys_high = spec["sys"]
        dia_low, dia_high = spec["dia"]

    # Derived Metabolic & Glycemic Load (when spot blood sugar is not entered)
    step_deficit = norm_low(latest["Steps"], 1500, spec["steps"])
    diet_strain = norm_low(latest["diet"], 3.0, 8.5)
    sleep_deficit = norm_low(latest["TotalSleep"], 4.5, spec["sleep"])
    pulse_strain = norm_high(latest["Pulse"], 68, 98)
    derived_metabolic = round(0.35 * step_deficit + 0.30 * diet_strain + 0.20 * sleep_deficit + 0.15 * pulse_strain, 1)

    channels = [
        ("Systolic BP (mmHg)", "SysBP", latest["SysBP"], norm_high(latest["SysBP"], sys_low, sys_high),
         "Prioritize calm rest, slow breathing, sodium moderation, and clinician BP review."),
        ("Diastolic BP (mmHg)", "DiaBP", latest["DiaBP"], norm_high(latest["DiaBP"], dia_low, dia_high),
         "Reduce evening stimulants, prioritize vascular relaxation, and monitor morning readings."),
        ("Air Quality Index (AQI)", "aqi", latest["aqi"], norm_high(latest["aqi"], spec["aqi"][0], spec["aqi"][1]),
         "Limit outdoor exertion during peak AQI hours and use indoor air filtration."),
        ("Hydration Intake (L)", "Hydration", latest["Hydration"], norm_low(latest["Hydration"], 1.1, spec["hydro"]),
         f"Increase steady water intake toward the {spec['hydro']:.1f} L cohort-age target."),
        ("Physical Activity (Steps)", "Steps", latest["Steps"], step_deficit,
         f"Add light post-meal walking toward the {spec['steps']:,} steps/day cohort target."),
        ("Sleep Duration (hrs)", "TotalSleep", latest["TotalSleep"], sleep_deficit,
         f"Protect a consistent wind-down routine toward {spec['sleep']:.1f} hrs of sleep."),
        ("Sleep Quality (1–10)", "SleepQual", latest["SleepQual"], norm_low(latest["SleepQual"], 4.0, 8.0),
         "Minimize late screen exposure and keep bedroom cool and quiet."),
        ("Resting Pulse (bpm)", "Pulse", latest["Pulse"], pulse_strain,
         "Assess hydration, fever/infection signs, and autonomic recovery."),
        ("Oxygen Saturation (SpO2 %)", "spo2", latest["spo2"], norm_low(latest["spo2"], spec["spo2_min"] - 3.5, spec["spo2_min"] + 1.5),
         "Perform slow diaphragmatic breathing and verify pulse-oximeter warmth/fit."),
        ("Sudden Stress (0–10)", "sudden stress", latest["sudden stress"], norm_high(latest["sudden stress"], 2.0, 8.0),
         "Step away from cognitive load and practice 10 minutes of paced relaxation."),
        ("Pain Level (0–10)", "Pain", latest["Pain"], norm_high(latest["Pain"], 1.5, 7.5),
         "Log pain location/triggers and discuss targeted relief with your physician."),
        ("Subjective Energy (1–10)", "Energy", latest["Energy"], norm_low(latest["Energy"], 3.5, 8.0),
         "Balance light movement with scheduled daytime rest."),
        ("Nutrition / Diet Score (1–10)", "diet", latest["diet"], diet_strain,
         "Favor low-glycemic, fiber-rich, lower-sodium meals."),
        ("Ambient Temp (°C)", "Temp", latest["Temp"], norm_high(latest["Temp"], 28.0, 39.0),
         "Avoid midday heat exposure and maintain electrolyte balance."),
        ("Ambient Humidity (%)", "humidity", latest["humidity"], norm_high(latest["humidity"], 65.0, 92.0),
         "Use indoor dehumidification/ventilation to reduce cardiopulmonary strain."),
    ]

    # Channel 16: Either Measured Blood Sugar (mg/dL) or Transparent Derived Metabolic Load (%)
    if spot_glucose > 0:
        g_low = personal_glu_norm if personal_glu_norm > 0 else spec["glu"][0]
        g_high = max(g_low + 35.0, spec["glu"][1])
        channels.append((
            "Measured Blood Sugar (mg/dL)", None, spot_glucose, norm_high(spot_glucose, g_low, g_high),
            "Review carbohydrate load, take a 15-minute post-meal walk, and follow your clinician's glycemic plan."
        ))
    else:
        channels.append((
            "Derived Metabolic & Glycemic Load (%)", None, derived_metabolic, derived_metabolic,
            "Combine light post-meal walking with balanced meal timing to ease metabolic load."
        ))

    res_df = pd.DataFrame(channels, columns=["Channel", "ColName", "Current", "Strain_Pct", "Action"])
    res_df["Strain_Pct"] = res_df["Strain_Pct"].round(1)
    total_strain = res_df["Strain_Pct"].sum()
    res_df["Share_Pct"] = np.where(total_strain > 0, (res_df["Strain_Pct"] / total_strain * 100.0).round(1), 0.0)
    res_df = res_df.sort_values(by=["Strain_Pct", "Share_Pct"], ascending=False).reset_index(drop=True)
    return res_df

# -----------------------------------------------------------------------------
# 5. SIDEBAR CONTROLS (NO HARDCODED INDEX BUGS!)
# -----------------------------------------------------------------------------
st.sidebar.header("🌍 Epidemiological & Personal Calibration")

cohort_choice = st.sidebar.selectbox(
    "1. Regional Epidemiological Cohort",
    list(COHORT_AGE_MATRIX.keys())
)

age_choice = st.sidebar.selectbox(
    "2. Age Stratification",
    ["Adult (30–59 yrs)", "Senior (60–74 yrs)", "Elder Longevity (75+ yrs)"]
)

use_n1 = st.sidebar.checkbox(
    "3. Anchor to Personal N-of-1 Equilibrium",
    value=False,
    help="Blends cohort boundaries with the individual's multi-day personal median so long-term stable plateaus do not trigger false alarms."
)

st.sidebar.markdown("---")
uploaded_file = st.sidebar.file_uploader("📂 Upload Personal 16-Column CSV (Optional)", type=["csv"])

st.sidebar.markdown("---")
st.sidebar.subheader("🩸 Optional: Spot Blood Sugar Calibration")
spot_glu = st.sidebar.number_input("Today's Blood Sugar (mg/dL, 0 = not measured)", min_value=0.0, max_value=500.0, value=0.0, step=1.0)
pers_glu = st.sidebar.number_input("Personal Steady Normal (mg/dL, 0 = use cohort)", min_value=0.0, max_value=300.0, value=0.0, step=1.0)

# -----------------------------------------------------------------------------
# 6. DATA LOADING & ACTIVE REFERENCE DISPLAY
# -----------------------------------------------------------------------------
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    data_mode = f"Personal Longitudinal Dataset ({len(df)} days uploaded)"
else:
    df = generate_cohort_reference_series(cohort_choice, age_choice, days=30)
    data_mode = f"Cohort Reference Simulation — {cohort_choice} | {age_choice}"

spec_active = COHORT_AGE_MATRIX[cohort_choice][age_choice]
ranked_df = evaluate_toc_constraints(df, cohort_choice, age_choice, use_n1, spot_glu, pers_glu)

# -----------------------------------------------------------------------------
# 7. MAIN WATCHTOWER DASHBOARD
# -----------------------------------------------------------------------------
st.title("🫀 Human Longevity & TOC Watchtower")
st.caption(f"**Active Reference:** {cohort_choice} • **{age_choice}** | **Data Source:** {data_mode}")
st.info(
    f"**Cohort × Age Reference Boundaries:** Systolic Inflection **{spec_active['sys'][0]} mmHg** (Critical {spec_active['sys'][1]}) • "
    f"Diastolic Inflection **{spec_active['dia'][0]} mmHg** (Critical {spec_active['dia'][1]}) • "
    f"Glucose Inflection **{spec_active['glu'][0]} mg/dL** • SpO2 Floor **{spec_active['spo2_min']}%** • "
    f"Hydration Target **{spec_active['hydro']} L** • Steps Target **{spec_active['steps']:,}/day**\n\n"
    f"*{COHORT_AGE_MATRIX[cohort_choice]['study_note']}*"
)

# Top #1 Governing Constraint Banner
top1 = ranked_df.iloc[0]
if top1["Strain_Pct"] >= 75.0:
    banner_cls, status_lbl = "alert-red", "RED WATCHTOWER ALERT"
elif top1["Strain_Pct"] >= 45.0:
    banner_cls, status_lbl = "alert-amber", "AMBER WATCHTOWER CAUTION"
else:
    banner_cls, status_lbl = "alert-green", "GREEN SYSTEM EQUILIBRIUM"

st.markdown(
    f"<div class='{banner_cls}'>"
    f"<strong>{status_lbl} — Governing Constraint: {top1['Channel']} ({top1['Strain_Pct']}% Strain | {top1['Share_Pct']}% Share of Total Load)</strong><br>"
    f"<em>Recommended Priority Lever:</em> {top1['Action']}"
    f"</div>",
    unsafe_allow_html=True
)

# Top 3 Governing Constraints Cards
st.subheader("🎯 Vital Few: Top 3 Governing Constraints")
cols = st.columns(3)
for idx in range(3):
    row = ranked_df.iloc[idx]
    col_key = row["ColName"]
    if col_key and col_key in df.columns:
        avg_7d = df[col_key].tail(7).mean()
        avg_txt = f"7-Day Avg: {avg_7d:.1f}"
    else:
        avg_txt = "Derived / Spot Metric"
    with cols[idx]:
        st.metric(
            label=f"#{idx+1} {row['Channel']}",
            value=f"{row['Current']}",
            delta=f"{row['Strain_Pct']}% Strain | {row['Share_Pct']}% Share | {avg_txt}",
            delta_color="inverse"
        )

# Normalized Trajectory of Top 3 Time-Series Parameters
st.subheader("📈 Trajectory of Governing Time-Series Parameters (% of Personal/Cohort Mean)")
ts_candidates = [r["ColName"] for _, r in ranked_df.iterrows() if r["ColName"] and r["ColName"] in df.columns][:3]
if ts_candidates:
    norm_chart_df = pd.DataFrame({"Day": df["Day"] if "Day" in df.columns else range(1, len(df) + 1)})
    for c in ts_candidates:
        mean_val = df[c].mean()
        norm_chart_df[c] = (df[c] / mean_val * 100.0).round(1) if mean_val != 0 else 100.0
    st.line_chart(norm_chart_df.set_index("Day"))

# Full 16-Channel Sifted Drill-Down Table
with st.expander("🔍 Drill Down: View All 16 Sifted Channels (Ranked by Strain %)", expanded=True):
    display_cols = ["Channel", "Current", "Strain_Pct", "Share_Pct", "Action"]
    st.dataframe(ranked_df[display_cols], use_container_width=True, hide_index=True)
