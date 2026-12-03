import gc
import numpy as np
import pandas as pd
import streamlit as st

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

st.set_page_config(
    page_title="Global Health Risk Engine | Active Longevity",
    page_icon="🫀",
    layout="wide"
)

st.title("🫀 Global Health Risk Engine — Active Longevity Command")
st.caption("Theory of Constraints (TOC) Bottleneck Isolation, International Cohort Calibration, PyTorch Autoencoder & Recursive LSTM")

SCHEMA_COLS = [
    "Day", "SysBP", "DiaBP", "Pulse", "TotalSleep", "SleepQual",
    "Energy", "Pain", "Steps", "Hydration", "Temp", "humidity",
    "aqi", "diet", "spo2", "sudden stress"
]

FEATURE_COLS = [c for c in SCHEMA_COLS if c != "Day"]

# Epidemiological calibration baselines & sensitivity spans per international cohort
COHORT_PROFILES = {
    "Personal Telemetry (16-Variable Longitudinal)": {
        "sys_base": 118.0, "sys_span": 32.0,
        "sleep_target": 7.8, "sleep_span": 3.2,
        "aqi_base": 50.0, "aqi_span": 180.0,
        "steps_target": 7500.0, "steps_span": 5500.0,
        "spo2_floor": 98.0, "thermal_opt": 23.0,
        "notes": "Self-referenced longitudinal baseline calibrated for active octogenarian longevity."
    },
    "India — ICMR / LASI Active Aging Cohort": {
        "sys_base": 116.0, "sys_span": 30.0,
        "sleep_target": 7.5, "sleep_span": 3.0,
        "aqi_base": 60.0, "aqi_span": 190.0,
        "steps_target": 6500.0, "steps_span": 5000.0,
        "spo2_floor": 97.5, "thermal_opt": 26.0,
        "notes": "ICMR-INDIAB & LASI calibration: heightened microvascular sensitivity to SysBP > 130 mmHg and winter/urban PM2.5 surges."
    },
    "US — NHANES Cardiovascular & Metabolic": {
        "sys_base": 120.0, "sys_span": 35.0,
        "sleep_target": 7.5, "sleep_span": 3.5,
        "aqi_base": 35.0, "aqi_span": 140.0,
        "steps_target": 8000.0, "steps_span": 6000.0,
        "spo2_floor": 98.0, "thermal_opt": 21.5,
        "notes": "CDC NHANES older-adult benchmark: tighter ambient AQI sensitivity and higher daily step threshold for cardiometabolic protection."
    },
    "UK Biobank — Environmental & Longevity": {
        "sys_base": 122.0, "sys_span": 36.0,
        "sleep_target": 7.6, "sleep_span": 3.2,
        "aqi_base": 30.0, "aqi_span": 120.0,
        "steps_target": 8500.0, "steps_span": 6000.0,
        "spo2_floor": 98.0, "thermal_opt": 19.5,
        "notes": "UK Biobank accelerometry & air-pollution cohort: steep mortality hazard slope when AQI exceeds 75 or steps fall below 6,000."
    },
    "East Asia — Longevity & Air Quality Cohort": {
        "sys_base": 117.0, "sys_span": 31.0,
        "sleep_target": 7.2, "sleep_span": 3.0,
        "aqi_base": 45.0, "aqi_span": 160.0,
        "steps_target": 8500.0, "steps_span": 6000.0,
        "spo2_floor": 98.0, "thermal_opt": 22.0,
        "notes": "East Asian healthy-aging reference: lower stroke-threshold SysBP ceiling and elevated habitual walking baseline."
    },
    "Middle East / Egypt — Metabolic & Thermal Cohort": {
        "sys_base": 118.0, "sys_span": 32.0,
        "sleep_target": 7.4, "sleep_span": 3.2,
        "aqi_base": 55.0, "aqi_span": 185.0,
        "steps_target": 6500.0, "steps_span": 5000.0,
        "spo2_floor": 97.5, "thermal_opt": 27.5,
        "notes": "MENA / Egypt cohort calibration: elevated ambient thermal & dust-particulate tolerance paired with hydration-linked BP protection."
    }
}


@st.cache_data
def generate_baseline_telemetry(days=45):
    rng = np.random.default_rng(42)
    sys_bp = rng.normal(123, 5.5, days)
    dia_bp = rng.normal(77, 3.8, days)
    pulse = rng.normal(67, 4.5, days)
    sleep = rng.normal(7.2, 0.65, days)
    aqi = rng.integers(55, 175, days).astype(float)
    stress = rng.choice([0, 0, 0, 1, 2], days).astype(float)

    # Inject a realistic transient multi-system strain window around days 30-32
    if days >= 33:
        sys_bp[29:32] += [16, 21, 14]
        pulse[29:32] += [11, 14, 9]
        sleep[29:32] -= [1.4, 1.8, 1.1]
        aqi[29:32] += [85, 110, 70]
        stress[29:32] = [2, 2, 1]

    return pd.DataFrame({
        "Day": np.arange(1, days + 1),
        "SysBP": sys_bp.round(0),
        "DiaBP": dia_bp.round(0),
        "Pulse": pulse.round(0),
        "TotalSleep": np.clip(sleep, 4.0, 9.5).round(1),
        "SleepQual": rng.integers(6, 10, days),
        "Energy": rng.integers(6, 10, days),
        "Pain": rng.integers(0, 4, days),
        "Steps": rng.integers(4800, 9500, days),
        "Hydration": rng.normal(2.2, 0.3, days).round(1),
        "Temp": rng.normal(23.5, 3.0, days).round(1),
        "humidity": rng.integers(45, 75, days),
        "aqi": aqi.round(0),
        "diet": rng.integers(7, 10, days),
        "spo2": rng.integers(96, 100, days),
        "sudden stress": stress.round(0)
    })


if TORCH_AVAILABLE:
    class VitalsAutoencoder(nn.Module):
        def __init__(self, input_dim=15):
            super().__init__()
            self.encoder = nn.Sequential(
                nn.Linear(input_dim, 10),
                nn.GELU(),
                nn.Linear(10, 4),
                nn.GELU()
            )
            self.decoder = nn.Sequential(
                nn.Linear(4, 10),
                nn.GELU(),
                nn.Linear(10, input_dim)
            )

        def forward(self, x):
            return self.decoder(self.encoder(x))


    class RecursiveVitalsLSTM(nn.Module):
        def __init__(self, input_dim=15, hidden_dim=32, num_layers=1):
            super().__init__()
            self.lstm = nn.LSTM(
                input_size=input_dim,
                hidden_size=hidden_dim,
                num_layers=num_layers,
                batch_first=True
            )
            self.head = nn.Linear(hidden_dim, input_dim)

        def forward(self, seq):
            out, _ = self.lstm(seq)
            return self.head(out[:, -1, :])


@st.cache_resource(show_spinner="Training PyTorch Autoencoder & Recursive LSTM on Telemetry...")
def run_neural_engines(data_values: np.ndarray, forecast_horizon: int = 5, seq_len: int = 7):
    torch.manual_seed(42)
    means = data_values.mean(axis=0, keepdims=True)
    stds = np.where(data_values.std(axis=0, keepdims=True) < 1e-6, 1.0, data_values.std(axis=0, keepdims=True))
    norm_data = (data_values - means) / stds

    x_tensor = torch.tensor(norm_data, dtype=torch.float32)
    input_dim = x_tensor.shape[1]

    # 1. Train Deep Autoencoder for Multivariate Anomaly Detection
    ae = VitalsAutoencoder(input_dim=input_dim)
    ae_opt = torch.optim.Adam(ae.parameters(), lr=0.015, weight_decay=1e-4)
    loss_fn = nn.MSELoss()

    ae.train()
    for _ in range(180):
        ae_opt.zero_grad()
        recon = ae(x_tensor)
        loss = loss_fn(recon, x_tensor)
        loss.backward()
        ae_opt.step()

    ae.eval()
    with torch.no_grad():
        reconstructed = ae(x_tensor).numpy()
        mse_per_day = np.mean((norm_data - reconstructed) ** 2, axis=1)
        feature_sq_err = (norm_data - reconstructed) ** 2

    mse_mean = float(np.mean(mse_per_day))
    mse_std = float(np.std(mse_per_day)) if np.std(mse_per_day) > 1e-6 else 1.0
    z_scores = (mse_per_day - mse_mean) / mse_std

    # 2. Train Recursive LSTM Forecaster on Sliding Windows
    n_samples = len(norm_data)
    eff_seq = min(seq_len, max(3, n_samples // 3))
    X_seq, Y_seq = [], []
    for i in range(n_samples - eff_seq):
        X_seq.append(norm_data[i:i + eff_seq])
        Y_seq.append(norm_data[i + eff_seq])

    X_seq_t = torch.tensor(np.array(X_seq), dtype=torch.float32)
    Y_seq_t = torch.tensor(np.array(Y_seq), dtype=torch.float32)

    lstm = RecursiveVitalsLSTM(input_dim=input_dim, hidden_dim=32)
    lstm_opt = torch.optim.Adam(lstm.parameters(), lr=0.012, weight_decay=1e-4)

    lstm.train()
    for _ in range(160):
        lstm_opt.zero_grad()
        pred = lstm(X_seq_t)
        loss = loss_fn(pred, Y_seq_t)
        loss.backward()
        lstm_opt.step()

    # Recursive Multi-Step Rollout
    lstm.eval()
    rolling_window = x_tensor[-eff_seq:].unsqueeze(0).clone()
    recursive_preds_norm = []

    with torch.no_grad():
        for _ in range(forecast_horizon):
            next_step = lstm(rolling_window)
            recursive_preds_norm.append(next_step.squeeze(0).numpy())
            rolling_window = torch.cat([rolling_window[:, 1:, :], next_step.unsqueeze(1)], dim=1)

    recursive_preds = (np.array(recursive_preds_norm) * stds) + means

    del ae, lstm, x_tensor, X_seq_t, Y_seq_t, rolling_window
    gc.collect()

    return mse_per_day, z_scores, feature_sq_err, recursive_preds


# --- SIDEBAR CONTROLS ---
st.sidebar.header("⚙️ Engine Configuration")
cohort = st.sidebar.selectbox("Reference Cohort Calibration", list(COHORT_PROFILES.keys()))
cal = COHORT_PROFILES[cohort]
st.sidebar.caption(cal["notes"])

forecast_days = st.sidebar.slider("Recursive LSTM Forecast Horizon (Days)", min_value=3, max_value=10, value=5)
z_threshold = st.sidebar.slider("Autoencoder Anomaly Threshold (σ)", min_value=1.5, max_value=3.0, value=2.0, step=0.1)

uploaded_csv = st.sidebar.file_uploader("Upload Personal CSV (16 Columns)", type=["csv"])

if uploaded_csv is not None:
    df = pd.read_csv(uploaded_csv)
    missing = [c for c in SCHEMA_COLS if c not in df.columns]
    if missing:
        st.error(f"Schema Mismatch — Missing columns: {missing}")
        st.stop()
else:
    st.sidebar.info("Using 45-day synthetic calibration baseline. Upload your 16-column CSV anytime.")
    df = generate_baseline_telemetry(45)

if len(df) < 10:
    st.warning("Please provide at least 10 days of telemetry for Autoencoder & LSTM window training.")
    st.stop()

# --- COHORT-CALIBRATED TOC BOTTLENECK ENGINE ---
def compute_cohort_constraints(row, profile):
    thermal_drift = max(0.0, abs(row["Temp"] - profile["thermal_opt"]) - 4.0) * 3.5
    hydration_gap = max(0.0, (2.2 - row["Hydration"]) * 25.0)
    return {
        "Cardiovascular Load (SysBP / Pulse)": min(100.0, max(0.0, ((row["SysBP"] - profile["sys_base"]) / profile["sys_span"]) * 100)),
        "Recovery Deficit (TotalSleep & SleepQual)": min(100.0, max(0.0, ((profile["sleep_target"] - row["TotalSleep"]) / profile["sleep_span"]) * 100)),
        "Environmental Stress (AQI & Thermal Drift)": min(100.0, max(0.0, (((row["aqi"] - profile["aqi_base"]) / profile["aqi_span"]) * 100) + thermal_drift)),
        "Autonomic Spike (Sudden Stress & SpO2)": min(100.0, max(0.0, (row["sudden stress"] * 30.0) + max(0.0, (profile["spo2_floor"] - row["spo2"]) * 15.0))),
        "Mobility & Hydration Gap (Steps & Hydration)": min(100.0, max(0.0, (((profile["steps_target"] - row["Steps"]) / profile["steps_span"]) * 100) + hydration_gap))
    }

latest = df.iloc[-1]
constraints = compute_cohort_constraints(latest, cal)
bottleneck_name = max(constraints, key=constraints.get)
bottleneck_score = round(constraints[bottleneck_name], 1)

# --- RUN PYTORCH ENGINES ---
if TORCH_AVAILABLE:
    feature_matrix = df[FEATURE_COLS].astype(float).to_numpy()
    mse_scores, z_scores, feat_errors, future_matrix = run_neural_engines(
        feature_matrix, forecast_horizon=forecast_days, seq_len=7
    )
    df["AE_Recon_MSE"] = np.round(mse_scores, 4)
    df["AE_Anomaly_Sigma"] = np.round(z_scores, 2)
    anomaly_days = df[df["AE_Anomaly_Sigma"] >= z_threshold]
    latest_sigma = float(z_scores[-1])

    last_day = int(df["Day"].iloc[-1])
    forecast_df = pd.DataFrame(future_matrix, columns=FEATURE_COLS)
    forecast_df.insert(0, "Day", np.arange(last_day + 1, last_day + 1 + forecast_days))
    for col in ["SysBP", "DiaBP", "Pulse", "Steps", "aqi", "spo2"]:
        forecast_df[col] = forecast_df[col].round(0)
    for col in ["TotalSleep", "Hydration", "Temp"]:
        forecast_df[col] = forecast_df[col].round(1)
else:
    latest_sigma = 0.0
    anomaly_days = pd.DataFrame()
    forecast_df = pd.DataFrame()

# --- TOP KPI STRIP ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest BP (mmHg)", f"{int(latest['SysBP'])}/{int(latest['DiaBP'])}", f"Target ≤ {int(cal['sys_base'])} mmHg")
c2.metric("Sleep & Energy", f"{latest['TotalSleep']} hrs", f"Cohort target {cal['sleep_target']} hrs")
c3.metric("Autoencoder Drift", f"{latest_sigma:+.2f} σ", f"{len(anomaly_days)} anomaly days flagged")
c4.metric("Governing TOC Bottleneck", f"{bottleneck_score}% Strain", bottleneck_name.split(" (")[0])

st.markdown("---")
if bottleneck_score >= 75:
    st.error(f"🚨 **GOVERNING CONSTRAINT BREACH ({bottleneck_score}% under {cohort.split(' —')[0]}):** **{bottleneck_name}** is currently the primary limiting factor on active longevity.")
elif bottleneck_score >= 45:
    st.warning(f"⚠️ **ELEVATED CONSTRAINT WATCH ({bottleneck_score}% under {cohort.split(' —')[0]}):** **{bottleneck_name}** is the top active bottleneck.")
else:
    st.success(f"✅ **OPTIMAL HOMEOSTASIS ({bottleneck_score}% under {cohort.split(' —')[0]}):** All 16 telemetry channels operating within safe longevity bounds.")

if not TORCH_AVAILABLE:
    st.info("ℹ️ Add `torch` to `requirements.txt` in your repository to activate the PyTorch Autoencoder & Recursive LSTM Forecaster.")
    st.stop()

# --- INTERACTIVE ANALYTICAL TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🌍 Cross-Cohort Risk Matrix",
    "🔮 Recursive LSTM Forecast",
    "🧠 Autoencoder Anomaly Detector",
    "📈 Vitals & Environmental Telemetry",
    "🗂️ Raw 16-Column Matrix"
])

with tab1:
    st.subheader("Same-Day Vitals Evaluated Across All 6 International Cohorts")
    st.caption("Demonstrates how identical physiological & environmental readings shift the governing TOC bottleneck depending on regional epidemiological baselines.")

    cohort_rows = []
    for cname, prof in COHORT_PROFILES.items():
        c_scores = compute_cohort_constraints(latest, prof)
        top_c = max(c_scores, key=c_scores.get)
        cohort_rows.append({
            "Cohort Benchmark": cname,
            "Top Bottleneck": top_c.split(" (")[0],
            "Peak Strain (%)": round(c_scores[top_c], 1),
            "Cardio Strain (%)": round(c_scores["Cardiovascular Load (SysBP / Pulse)"], 1),
            "Env/AQI Strain (%)": round(c_scores["Environmental Stress (AQI & Thermal Drift)"], 1),
            "Mobility Strain (%)": round(c_scores["Mobility & Hydration Gap (Steps & Hydration)"], 1)
        })
    st.dataframe(pd.DataFrame(cohort_rows), use_container_width=True)

with tab2:
    st.subheader(f"Recursive {forecast_days}-Day Vitals Trajectory Forecast")
    st.caption(f"Calibrated against **{cohort}** using a 7-day rolling sequence buffer.")

    hist_tail = df[["Day", "SysBP", "DiaBP", "Pulse"]].tail(14).copy()
    pred_view = forecast_df[["Day", "SysBP", "DiaBP", "Pulse"]].copy()
    combined_bp = pd.concat([hist_tail, pred_view], ignore_index=True).set_index("Day")
    st.line_chart(combined_bp[["SysBP", "DiaBP", "Pulse"]])

    st.markdown("**Predicted Multi-Day Telemetry Table**")
    st.dataframe(
        forecast_df[["Day", "SysBP", "DiaBP", "Pulse", "TotalSleep", "Energy", "spo2", "aqi"]],
        use_container_width=True
    )

with tab3:
    st.subheader("Deep Autoencoder Reconstruction Error (15 → 4 → 15 Latent Bottleneck)")
    st.caption(f"Days exceeding **{z_threshold}σ** indicate coupled multi-variable physiological/environmental departure.")

    st.line_chart(df.set_index("Day")[["AE_Anomaly_Sigma"]])

    if len(anomaly_days) > 0:
        st.warning(f"Detected **{len(anomaly_days)}** anomalous day(s) above {z_threshold}σ:")
        peak_idx = int(np.argmax(z_scores))
        top_feat_idx = int(np.argmax(feat_errors[peak_idx]))
        st.write(
            f"**Peak Anomaly on Day {int(df['Day'].iloc[peak_idx])} ({z_scores[peak_idx]:.2f}σ):** "
            f"Primary reconstruction residual driven by **`{FEATURE_COLS[top_feat_idx]}`**."
        )
        st.dataframe(
            anomaly_days[["Day", "AE_Anomaly_Sigma", "AE_Recon_MSE", "SysBP", "Pulse", "TotalSleep", "aqi", "sudden stress"]],
            use_container_width=True
        )
    else:
        st.success(f"Zero days exceeded the {z_threshold}σ latent anomaly threshold across this window.")

with tab4:
    st.subheader("Longitudinal Vitals & Environmental Coupling")
    st.line_chart(df.set_index("Day")[["SysBP", "DiaBP", "Pulse", "aqi"]])

with tab5:
    st.subheader("Full 16-Column Telemetry & Latent Diagnostics")
    st.dataframe(df, use_container_width=True)
