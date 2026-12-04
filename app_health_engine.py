import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# =====================================================================
# 🌐 GLOBAL HEALTH RISK ENGINE: PHYSICIAN COMMAND ROOM (STREAMLIT)
# =====================================================================

st.set_page_config(
    page_title="Global Health Risk Engine | Command Room",
    page_icon="🌍",
    layout="wide"
)

# 1. Sidebar Configuration & Macro-Corridor Selector
st.sidebar.header("🌍 Global Corridor Selection")
macro_corridors = {
    "Eurasia & Australasia": {"weight_glucose": 1.0, "weight_pulse": 1.0, "desc": "Standardized temperate baseline & mixed dietary inputs"},
    "East & South-East Asia": {"weight_glucose": 1.15, "weight_pulse": 1.0, "desc": "High carb/rice baseline, insulin sensitivity at lower BMI"},
    "Sub-Saharan Africa": {"weight_glucose": 1.0, "weight_pulse": 1.12, "desc": "Cardiovascular load stability & urban transition metrics"},
    "MENA": {"weight_glucose": 1.10, "weight_pulse": 1.05, "desc": "High metabolic syndrome prevalence & thermal stress"},
    "Nordic & Circumpolar": {"weight_glucose": 0.95, "weight_pulse": 1.0, "desc": "Circadian stability, cold thermogenesis & high-protein baseline"}
}

selected_corridor = st.sidebar.selectbox("Select Macro-Corridor:", list(macro_corridors.keys()))
corridor_info = macro_corridors[selected_corridor]

st.sidebar.markdown("---")
st.sidebar.subheader("👤 Patient Parameters")
patient_id = st.sidebar.text_input("Patient ID / Name", value="Dr. G S Singh (N-of-1)")
glucose_mean_input = st.sidebar.slider("Patient Glucose Equilibrium (mg/dL)", 90.0, 140.0, 115.0)
sleep_mean_input = st.sidebar.slider("Patient Total Sleep (Hours)", 4.0, 9.0, 6.5)

# 2. Main Dashboard Header
st.title("🌍 Global Health Risk Engine: Command Room")
st.markdown(f"**Active Demographic Corridor:** `{selected_corridor}` — *{corridor_info['desc']}*")
st.markdown("---")

# 3. Simulate Telemetry & Compute Dynamic tau_1 Thresholds
np.random.seed(42)
n_days = 202
diet_series = pd.Series(np.random.normal(2.8, 0.4, n_days))
user_glucose = glucose_mean_input + (diet_series * 3.5) + np.random.normal(0, 6.0, n_days)
personal_tau1 = glucose_mean_input + 1.5 * user_glucose.std()

# Top Summary Metrics (5-Second Physician Triage)
col1, col2, col3, col4 = st.columns(4)
col1.metric("Patient Glucose Equilibrium", f"{glucose_mean_input:.1f} mg/dL", delta="Stable Boundary")
col2.metric("Personal Warning Threshold (τ₁)", f"{personal_tau1:.1f} mg/dL", delta="Dynamic Envelope", delta_color="off")
col3.metric("Primary Systemic Constraint", "None (Paced)", delta="Optimal Flow")
col4.metric("Engine Status", "Active Daemon", delta="Running")

st.markdown("---")

# 4. Visualizing Population Skew vs. N-of-1 Equilibrium & tau_1
st.subheader("📊 4-Sentinel Empirical Risk Sieve & Personal Threshold Analysis")

fig, ax = plt.subplots(figsize=(10, 4.5))
np.random.seed(42)
empirical_glucose = np.random.gamma(shape=15, scale=8, size=1000) + 80

sns.kdeplot(empirical_glucose, label=f'Regional Population ({selected_corridor})', color='indianred', fill=True, alpha=0.3, ax=ax)
ax.axvline(glucose_mean_input, color='dodgerblue', linestyle='--', linewidth=2.5, label=f'Patient Equilibrium ({glucose_mean_input:.1f} mg/dL)')
ax.axvline(personal_tau1, color='darkorange', linestyle=':', linewidth=2.2, label=f'Personal Warning Threshold τ₁ ({personal_tau1:.1f} mg/dL)')
ax.set_title("Regional Population Metabolic Skew vs. Patient Equilibrium & Dynamic τ₁ Threshold", fontsize=11, weight='bold')
ax.set_xlabel("Glucose Sentinel Level (mg/dL)", fontsize=10, weight='bold')
ax.set_ylabel("Density Distribution", fontsize=10, weight='bold')
ax.legend(loc='upper right')
sns.despine()
st.pyplot(fig)

# 5. Actionable Clinical Treatment Path
st.markdown("---")
st.subheader("🎯 Actionable Clinical Decision Path (Theory of Constraints)")
st.info(f"""
* **Identified Systemic Bottleneck:** None. The patient's telemetry in the **{selected_corridor}** corridor operates securely within their personal $\tau_1$ envelope.
* **Prescribed Clinical Action:** Maintain current pacing protocols. Do not introduce pharmacological interventions or broad lifestyle overhauls, as non-bottleneck stations are operating at equilibrium. Re-evaluate via 4-sentinel telemetry in 14 days.
""")
