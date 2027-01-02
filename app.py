from datetime import datetime, timezone
import pandas as pd
import streamlit as st

from engine import (
    FIXED_SIGMA_GATE,
    evaluate_all_corridors,
    load_territory_matrix,
    rank_safe_havens,
)

st.set_page_config(
    page_title="Geohazard Watchtower — Tactical Command Room",
    page_icon="🛰️",
    layout="wide",
)

TIER_ORDER = {
    "RED / CRITICAL ESCALATION": 0,
    "ORANGE / HIGH ALERT": 1,
    "YELLOW / WATCH": 2,
    "NO DATA / UNMONITORED": 3,
    "GREEN / NORMAL": 4,
    "SAFE HAVEN": 5,
}


@st.cache_data(ttl=300)
def cached_matrix():
    return load_territory_matrix("nodes_matrix.csv")


@st.cache_data(ttl=180)
def cached_evaluation(feed_mode: str, now_bucket_iso: str, matrix_sig: tuple):
    df_zones = cached_matrix()
    now_utc = datetime.fromisoformat(now_bucket_iso).replace(tzinfo=timezone.utc)
    live_mode = feed_mode == "Live Multi-Hazard (USGS + Open-Meteo)"
    hindcast_mode = feed_mode == "Historical Hindcast (2024 Archive)"
    return evaluate_all_corridors(
        df_zones,
        live_mode=live_mode,
        now_utc=now_utc,
        hindcast_mode=hindcast_mode,
    )


def has_strain_column(df: pd.DataFrame) -> bool:
    return any(
        col in df.columns
        for col in ("strain_2yr_mm", "cumulative_strain_mm", "insar_velocity_mm_yr")
    )


def main():
    try:
        df_zones = cached_matrix()
    except Exception as exc:
        st.error(f"Failed to load territory matrix: {exc}")
        st.stop()

    strain_present = has_strain_column(df_zones)

    with st.sidebar:
        st.subheader("Telemetry Feed Mode")
        feed_mode = st.radio(
            "Source",
            [
                "Live Multi-Hazard (USGS + Open-Meteo)",
                "Historical Hindcast (2024 Archive)",
                "Stress-Test Drill (Simulated)",
            ],
            index=0,
        )

        st.caption("Optional reference overlay (does not mask missing live/strain data)")
        overlay_file = st.file_uploader("Upload sweep_df.csv (reference only)", type=["csv"])

        now_utc = datetime.now(timezone.utc)
        now_bucket = now_utc.replace(minute=0, second=0, microsecond=0).isoformat()
        matrix_sig = (len(df_zones), tuple(df_zones.columns))

        with st.spinner("Evaluating corridors via engine.py..."):
            telemetry_map, triage_df = cached_evaluation(feed_mode, now_bucket, matrix_sig)

        ranked_corridors = triage_df["Corridor"].tolist() if not triage_df.empty else []
        st.caption(f"Loaded rows: {len(df_zones)} | Ranked: {len(ranked_corridors)}")

        st.subheader("Active Surveillance Sector")
        selected_corridor = st.selectbox(
            "Select Monitored Corridor (Ranked by Severity)",
            options=ranked_corridors if ranked_corridors else df_zones["territory_name"].tolist(),
        )

        st.subheader("Fixed Physical-Statistical Gates")
        st.markdown(
            f"- **Anomaly Gate (σ):** {FIXED_SIGMA_GATE:.1f}σ\n"
            "- **τ₁ Limit:** Physical drainage saturation threshold\n"
            "- **τ₂ Ceiling:** Irreversible cascade failure limit"
        )

    # Compute summary counts honestly
    statuses = [v["alert_tier"] for k, v in telemetry_map.items() if v["alert_tier"] != "SAFE HAVEN"]
    red_count = sum(1 for s in statuses if "RED" in s or "ORANGE" in s)
    watch_count = sum(1 for s in statuses if "YELLOW" in s)
    unmonitored_count = sum(1 for s in statuses if "NO DATA" in s)
    normal_count = sum(1 for s in statuses if "GREEN" in s)

    st.title("🛰️ Geohazard Watchtower — 24/7 Tactical Command Room")
    st.caption(
        f"LIVE WATCH CLOCK: {now_utc.strftime('%Y-%m-%d %H:%M UTC')} | "
        f"{len(statuses)} Corridors | 🔴 {red_count} RED/ORANGE | "
        f"🟡 {watch_count} WATCH | ⚪ {unmonitored_count} UNMONITORED | 🟢 {normal_count} NORMAL"
    )

    if not strain_present:
        st.warning(
            "Multi-year strain / InSAR column (`strain_2yr_mm`, `cumulative_strain_mm`, or "
            "`insar_velocity_mm_yr`) is **not present** in `nodes_matrix.csv`. Slow upper-reach "
            "deformation is not being scored—do not treat GREEN as verified safe."
        )

    if red_count > 0:
        st.error(f"ACTIVE ESCALATION: {red_count} corridor(s) at RED/ORANGE threshold.")
    elif watch_count > 0:
        st.warning(f"ELEVATED WATCH: {watch_count} corridor(s) in YELLOW watch.")
    elif not strain_present or feed_mode.startswith("Stress-Test"):
        st.info(
            "PARTIAL COVERAGE: No active RED/WATCH trigger from short-term feed, "
            "but long-term strain telemetry is incomplete or simulated."
        )
    else:
        st.success("No RED/ORANGE/WATCH triggers in current 72h feed (verify strain coverage separately).")

    # Attention / Triage Table — always shows all corridors, filterable, never silently hiding Gurez
    st.subheader("Corridor Triage & Attention List")
    filter_mode = st.radio(
        "Filter view",
        ["All Corridors (Severity Order)", "Elevated Only (RED/ORANGE/YELLOW)", "Search Corridor"],
        horizontal=True,
    )
    view_df = triage_df.drop(columns=["_score"], errors="ignore").copy()
    if filter_mode == "Elevated Only (RED/ORANGE/YELLOW)":
        view_df = view_df[view_df["Status"].str.contains("RED|ORANGE|YELLOW", case=False, na=False)]
    elif filter_mode == "Search Corridor":
        query = st.text_input("Corridor substring", value="Gurez")
        if query.strip():
            view_df = view_df[view_df["Corridor"].str.contains(query.strip(), case=False, na=False)]

    if overlay_file is not None:
        try:
            sweep_df = pd.read_csv(overlay_file)
            st.caption(f"Reference overlay loaded: {len(sweep_df)} rows (kept separate from engine triage).")
        except Exception as exc:
            st.caption(f"Could not parse overlay CSV: {exc}")

    st.dataframe(view_df, use_container_width=True, hide_index=True)

    # Selected corridor telemetry & Safe Havens
    if selected_corridor in telemetry_map:
        tm = telemetry_map[selected_corridor]
        st.subheader(f"Corridor Telemetry: {selected_corridor}")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Status", tm["alert_tier"])
        c2.metric("Now σ / 72h Peak σ", f"{tm['current_sigma']:.2f} / {tm['peak_sigma']:.2f}")
        c3.metric("Rain 72h (mm)", f"{tm['total_rain_72h']:.1f}")
        c4.metric("Saturation %", f"{tm['saturation_pct']:.1f}% (τ₁ {tm['tau_1']:.1f}%)")
        st.caption(tm["source_summary"])

        active_rows = df_zones[df_zones["territory_name"] == selected_corridor]
        if not active_rows.empty:
            havens_df = rank_safe_havens(df_zones, active_rows.iloc[0], telemetry_map=telemetry_map)
            if not havens_df.empty:
                st.markdown("**Ranked Safe Havens**")
                st.dataframe(havens_df.head(6), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
