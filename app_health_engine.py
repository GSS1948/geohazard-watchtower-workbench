import gc
from io import StringIO
import numpy as np
import pandas as pd
import streamlit as st

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

# ---------------------------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Global Health Risk Engine | Active Longevity Command",
    page_icon="🫀",
    layout="wide",
)

st.title("🫀 Global Health Risk Engine: Active Longevity Command")
st.caption(
    "Zero-Cost Theory of Constraints (TOC) & Deep-Learning Multivariate Telemetry Engine | "
    "16-Channel Longitudinal Monitoring & Cross-Cohort Risk Matrix"
)

# ---------------------------------------------------------------------------
# Standardized 16-Column Schema & Built-In Sample Dataset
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
# 6 International Epidemiological Cohort Profiles
# ---------------------------------------------------------------------------
COHORT_PROFILES = {
    "Personal Longitudinal (Octogenarian Baseline)": {
        "sys_base": 118.0, "sys_span": 26.0, "sleep_target": 7.8,
        "steps_target": 7500.0, "hydration_target": 2.4, "aqi_base": 45.0,
        "temp_opt": 23.0, "notes": "Self-referenced active longevity baseline."
    },
    "India (ICMR / LASI Urban & Senior Cohort)": {
        "sys_base": 116.0, "sys_span": 24.0, "sleep_target": 7.5,
        "steps_target": 6500.0, "hydration_target": 2.5, "aqi_base": 55.0,
        "temp_opt": 25.0, "notes": "Heightened South Asian microvascular & PM2.5 sensitivity."
    },
    "US (NHANES Older Adult Benchmark)": {
        "sys_base": 120.0, "sys_span": 25.0, "sleep_target": 7.5,
        "steps_target": 8000.0, "hydration_target": 2.4, "aqi_base": 35.0,
        "temp_opt": 22.0, "notes": "CDC older-adult cardiometabolic & clean-air threshold."
    },
    "UK Biobank (Accelerometry & Pollution Cohort)": {
        "sys_base": 122.0, "sys_span": 26.0, "sleep_target": 7.6,
        "steps_target": 8500.0, "hydration_target": 2.2, "aqi_base": 35.0,
        "temp_opt": 20.5, "notes": "Steep hazard slope below 6,000 steps or AQI > 75."
    },
    "East Asia Longevity (Japan / South Korea)": {
        "sys_base": 117.0, "sys_span": 23.0, "sleep_target": 7.2,
        "steps_target": 8500.0, "hydration_target": 2.2, "aqi_base": 40.0,
        "temp_opt": 22.0, "notes": "Strict stroke-prevention systolic ceiling & high ambulatory volume."
    },
    "Middle East / Egypt (Arid & Thermal Cohort)": {
        "sys_base": 118.0, "sys_span": 25.0, "sleep_target": 7.4,
        "steps_target": 6500.0, "hydration_target": 2.8, "aqi_base": 60.0,
        "temp_opt": 27.5, "notes": "Elevated thermal tolerance paired with strict hydration & dust monitoring."
    },
}

# ---------------------------------------------------------------------------
# Theory of Constraints (TOC) Bottleneck Isolation Engine
# ---------------------------------------------------------------------------
def compute_toc_bottlenecks(row: pd.Series, profile: dict) -> dict:
    cardio = np.clip(
        ((row["SysBP"] - profile["sys_base"]) / profile["sys_span"]) * 70.0
        + max(0.0, (row["DiaBP"] - 76.0) / 16.0) * 20.0
        + max(0.0, (row["Pulse"] - 68.0) / 18.0) * 10.0,
        0.0, 100.0,
    )
    recovery = np.clip(
        max(0.0, (profile["sleep_target"] - row["TotalSleep"]) / 2.8) * 65.0
        + max(0.0, (8.0 - row["SleepQual"]) / 5.0) * 35.0,
        0.0, 100.0,
    )
    env_stress = np.clip(
        max(0.0, (row["aqi"] - profile["aqi_base"]) / 115.0) * 65.0
        + (abs(row["Temp"] - profile["temp_opt"]) / 8.0) * 20.0
        + max(0.0, (row["humidity"] - 60.0) / 25.0) * 15.0,
        0.0, 100.0,
    )
    autonomic = np.clip(
        (row["sudden stress"] / 2.0) * 60.0
        + max(0.0, (98.0 - row["spo2"]) / 4.0) * 40.0,
        0.0, 100.0,
    )
    mobility = np.clip(
        max(0.0, (profile["steps_target"] - row["Steps"]) / 4000.0) * 60.0
        + max(0.0, (profile["hydration_target"] - row["Hydration"]) / 1.0) * 40.0,
        0.0, 100.0,
    )

    subsystems = {
        "Cardiovascular Load": round(float(cardio), 1),
        "Recovery Deficit": round(float(recovery), 1),
        "Environmental & Thermal Stress": round(float(env_stress), 1),
        "Autonomic & Hypoxic Spike": round(float(autonomic), 1),
        "Mobility & Hydration Gap": round(float(mobility), 1),
    }
    governing = max(subsystems, key=subsystems.get)
    return {
        "governing_bottleneck": governing,
        "peak_strain_pct": subsystems[governing],
        "subsystems": subsystems,
    }

# ---------------------------------------------------------------------------
# PyTorch Baseline-Anchored Autoencoder & Recursive LSTM
# ---------------------------------------------------------------------------
if TORCH_AVAILABLE:
    class VitalsAutoencoder(nn.Module):
        def __init__(self, input_dim: int = 15):
            super().__init__()
            self.encoder = nn.Sequential(
                nn.Linear(input_dim, 10), nn.GELU(),
                nn.Linear(10, 4), nn.GELU()
            )
            self.decoder = nn.Sequential(
                nn.Linear(4, 10), nn.GELU(),
                nn.Linear(10, input_dim)
            )

        def forward(self, x):
            return self.decoder(self.encoder(x))

    class RecursiveVitalsLSTM(nn.Module):
        def __init__(self, input_dim: int = 15, hidden_dim: int = 32):
            super().__init__()
            self.lstm = nn.LSTM(input_size=input_dim, hidden_size=hidden_dim, batch_first=True)
            self.head = nn.Linear(hidden_dim, input_dim)

        def forward(self, seq):
            out, _ = self.lstm(seq)
            return self.head(out[:, -1, :])


@st.cache_data(show_spinner=False)
def run_neural_engines(df_values: np.ndarray, feature_cols: list, horizon: int = 5):
    if not TORCH_AVAILABLE or len(df_values) < 10:
        return np.zeros(len(df_values)), ["N/A"] * len(df_values), None

    torch.manual_seed(42)
    train_cut = max(14, int(len(df_values) * 0.8))
    train_cut = min(train_cut, len(df_values))

    base_means = df_values[:train_cut].mean(axis=0, keepdims=True)
    base_stds = np.where(
        df_values[:train_cut].std(axis=0, keepdims=True) < 1e-6,
        1.0,
        df_values[:train_cut].std(axis=0, keepdims=True),
    )

    norm_all = (df_values - base_means) / base_stds
    x_all = torch.tensor(norm_all, dtype=torch.float32)
    x_base = x_all[:train_cut]

    # 1. Baseline-Anchored Autoencoder
    ae = VitalsAutoencoder(input_dim=x_all.shape[1])
    opt = torch.optim.Adam(ae.parameters(), lr=0.015, weight_decay=1e-4)
    loss_fn = nn.MSELoss()

    for _ in range(200):
        opt.zero_grad()
        loss = loss_fn(ae(x_base), x_base)
        loss.backward()
        opt.step()

    with torch.no_grad():
        recon_all = ae(x_all).numpy()
        sq_err = (norm_all - recon_all) ** 2
        mse_all = np.mean(sq_err, axis=1)
        base_mse_mean = mse_all[:train_cut].mean()
        base_mse_std = max(mse_all[:train_cut].std(), 1e-4)
        z_scores = (mse_all - base_mse_mean) / base_mse_std
        top_drivers = [feature_cols[int(np.argmax(row_err))] for row_err in sq_err]

    # 2. Recursive Multi-Step LSTM Forecaster
    seq_len = min(7, len(norm_all) - 2)
    X_seq, Y_seq = [], []
    for i in range(len(norm_all) - seq_len):
        X_seq.append(norm_all[i:i + seq_len])
        Y_seq.append(norm_all[i + seq_len])

    lstm = RecursiveVitalsLSTM(input_dim=x_all.shape[1], hidden_dim=32)
    lstm_opt = torch.optim.Adam(lstm.parameters(), lr=0.012, weight_decay=1e-4)
    X_t = torch.tensor(np.array(X_seq), dtype=torch.float32)
    Y_t = torch.tensor(np.array(Y_seq), dtype=torch.float32)

    for _ in range(160):
        lstm_opt.zero_grad()
        loss = loss_fn(lstm(X_t), Y_t)
        loss.backward()
        lstm_opt.step()

    window = x_all[-seq_len:].unsqueeze(0).clone()
    preds_norm = []
    with torch.no_grad():
        for _ in range(horizon):
            nxt = lstm(window)
            preds_norm.append(nxt.squeeze(0).numpy())
            window = torch.cat([window[:, 1:, :], nxt.unsqueeze(1)], dim=1)

    preds = (np.array(preds_norm) * base_stds) + base_means

    del ae, lstm, x_all, x_base, X_t, Y_t, window
    gc.collect()

    return np.round(z_scores, 2), top_drivers, preds

# ---------------------------------------------------------------------------
# Sidebar Controls & CSV Ingestion
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Telemetry & Cohort Controls")
    uploaded_file = st.file_uploader("Upload Personal 16-Column CSV", type=["csv"])
    selected_cohort = st.selectbox("Primary Reference Cohort", list(COHORT_PROFILES.keys()))
    sigma_threshold = st.slider("Autoencoder Anomaly Threshold (σ)", 1.5, 4.0, 2.0, 0.25)
    forecast_horizon = st.slider("Recursive LSTM Forecast Horizon (Days)", 3, 10, 5)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    data_source_label = f"Uploaded File: {uploaded_file.name}"
else:
    df = pd.read_csv(StringIO(SAMPLE_CSV))
    data_source_label = "Built-In 30-Day Validation Telemetry (with Days 28–30 Strain Test)"

missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
if missing_cols:
    st.error(f"Missing required schema columns: {missing_cols}")
    st.stop()

st.info(f"**Active Dataset:** {data_source_label} ({len(df)} Days | 16 Channels Verified)")

# ---------------------------------------------------------------------------
# Execute TOC Bottleneck & Neural Models
# ---------------------------------------------------------------------------
feature_cols = [c for c in EXPECTED_COLUMNS if c != "Day"]
raw_vals = df[feature_cols].astype(float).to_numpy()
z_scores, top_drivers, preds = run_neural_engines(raw_vals, feature_cols, horizon=forecast_horizon)

df["AE_Anomaly_Sigma"] = z_scores
df["Primary_Anomaly_Driver"] = top_drivers

active_profile = COHORT_PROFILES[selected_cohort]
toc_results = [compute_toc_bottlenecks(row, active_profile) for _, row in df.iterrows()]
df["Governing_Bottleneck"] = [r["governing_bottleneck"] for r in toc_results]
df["Peak_Strain_Pct"] = [r["peak_strain_pct"] for r in toc_results]

latest_row = df.iloc[-1]
latest_toc = toc_results[-1]

# ---------------------------------------------------------------------------
# Top KPI Cards
# ---------------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Governing Bottleneck", latest_toc["governing_bottleneck"], f"{latest_toc['peak_strain_pct']}% Strain")
col2.metric("Latest Systolic / Diastolic", f"{int(latest_row['SysBP'])}/{int(latest_row['DiaBP'])} mmHg", f"Pulse {int(latest_row['Pulse'])} bpm")
col3.metric("Latest Sleep & AQI", f"{latest_row['TotalSleep']} hrs", f"AQI {int(latest_row['aqi'])}")
col4.metric("Autoencoder Anomaly Score", f"{latest_row['AE_Anomaly_Sigma']} σ", f"Driver: {latest_row['Primary_Anomaly_Driver']}")

if latest_toc["peak_strain_pct"] >= 70.0:
    st.warning(
        f"⚠️ **Active Theory-of-Constraints Alert:** **{latest_toc['governing_bottleneck']}** is currently at "
        f"**{latest_toc['peak_strain_pct']}%** strain under the **{selected_cohort}** calibration."
    )

# ---------------------------------------------------------------------------
# Tabs: TOC & Trends | Deep Autoencoder & LSTM | 6-Cohort Matrix
# ---------------------------------------------------------------------------
tab1, tab2, tab3 = st.tabs([
    "🎯 TOC Bottleneck & Vitals Trajectory",
    "🧠 Deep Autoencoder & Recursive LSTM Forecast",
    "🌍 6-Cohort Cross-Epidemiological Matrix"
])

with tab1:
    st.subheader(f"Subsystem Strain Breakdown — Day {int(latest_row['Day'])} ({selected_cohort})")
    st.caption(active_profile["notes"])
    sub_df = pd.DataFrame({
        "Subsystem": list(latest_toc["subsystems"].keys()),
        "Strain (%)": list(latest_toc["subsystems"].values())
    }).set_index("Subsystem")
    st.bar_chart(sub_df)

    st.subheader("Longitudinal Systolic BP & Ambient AQI Trajectory")
    st.line_chart(df.set_index("Day")[["SysBP", "DiaBP", "aqi"]])

with tab2:
    st.subheader(f"Baseline-Anchored Deep Autoencoder Anomalies (> {sigma_threshold}σ)")
    anomalies = df[df["AE_Anomaly_Sigma"] >= sigma_threshold]
    if len(anomalies) > 0:
        st.dataframe(
            anomalies[["Day", "AE_Anomaly_Sigma", "Primary_Anomaly_Driver", "Governing_Bottleneck", "SysBP", "TotalSleep", "aqi", "sudden stress"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.success(f"No days exceeded {sigma_threshold}σ departure from baseline.")

    if preds is not None:
        st.subheader(f"{forecast_horizon}-Day Recursive LSTM Trajectory Forecast")
        start_day = int(df["Day"].iloc[-1]) + 1
        df_forecast = pd.DataFrame(preds, columns=feature_cols)
        df_forecast.insert(0, "Day", np.arange(start_day, start_day + forecast_horizon))
        st.dataframe(
            df_forecast[["Day", "SysBP", "DiaBP", "Pulse", "TotalSleep", "aqi", "spo2"]].round(1),
            use_container_width=True,
            hide_index=True,
        )

with tab3:
    st.subheader(f"Cross-Cohort Risk Comparison on Latest Telemetry (Day {int(latest_row['Day'])})")
    matrix_rows = []
    for cohort_name, c_prof in COHORT_PROFILES.items():
        res = compute_toc_bottlenecks(latest_row, c_prof)
        matrix_rows.append({
            "Epidemiological Cohort": cohort_name,
            "Governing Bottleneck": res["governing_bottleneck"],
            "Peak Strain (%)": res["peak_strain_pct"],
            "Cardio (%)": res["subsystems"]["Cardiovascular Load"],
            "Recovery (%)": res["subsystems"]["Recovery Deficit"],
            "Env/AQI (%)": res["subsystems"]["Environmental & Thermal Stress"],
            "Cohort Calibration Focus": c_prof["notes"],
        })
    st.dataframe(pd.DataFrame(matrix_rows), use_container_width=True, hide_index=True)
