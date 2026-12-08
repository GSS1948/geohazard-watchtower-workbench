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
# 2. TRUE 2D EPIDEMIOLOGICAL MATRIX (6 COHORTS x 3 AGE STRATA)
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
            "sim": {"SysBP": 128, "DiaBP": 80, "Pulse": 7
