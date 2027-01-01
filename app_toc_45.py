import streamlit as st
import pandas as pd
import numpy as np
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

st.set_page_config(
    page_title="Geohazard Watchtower — 24/7 Tactical Command Room",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- 1. Load live 45-node registry from GitHub ---
@st.cache_data(ttl=3600)
def load_nodes():
    url = "https://raw.githubusercontent.com/GSS1948/geohazard-watchtower-workbench/main/nodes_matrix.csv"
    df = pd.read_csv(url)
    # Normalize common column names
    rename_map = {}
    for col in df.columns:
        lc = col.strip().lower()
        if lc in ("territory_name", "name", "region") and "corridor" not in df.columns:
            rename_map[col] = "corridor"
        elif lc in ("latitude", "lat_deg", "y"):
            rename_map[col] = "lat"
        elif lc in ("longitude", "lon_deg", "lng", "long", "x"):
            rename_map[col] = "lon"
    if rename_map:
        df = df.rename(columns=rename_map)
    return df

nodes_df = load_nodes()

# --- 2. Sidebar Operator Controls ---
with st.sidebar:
    st.header("Telemetry Feed Mode")
    uploaded = st.file_uploader("Upload Colab `sweep_df.csv`", type="csv")
    status_filter = st.multiselect(
        "Filter by Alert Status",
        options=["RED", "ORANGE", "AMBER", "YELLOW", "GREEN"],
        default=["RED", "ORANGE", "AMBER", "YELLOW", "GREEN"],
    )
    search_term = st.text_input("Search corridor name", placeholder="e.g. Himalayan, Sumatra...")
    st.divider()
    st.header("War Room CAP v1.2 Pack")
    cap_placeholder = st.empty()

# --- 3. Merge Telemetry + Coordinates ---
if uploaded:
    view_df = pd.read_csv(uploaded)
    # Normalize coordinate columns in uploaded CSV too
    ren = {}
    for col in view_df.columns:
        lc = col.strip().lower()
        if lc in ("latitude", "lat_deg", "y"):
            ren[col] = "lat"
        elif lc in ("longitude", "lon_deg", "lng", "long", "x"):
            ren[col] = "lon"
        elif lc in ("territory_name", "name") and "corridor" not in view_df.columns:
            ren[col] = "corridor"
    if ren:
        view_df = view_df.rename(columns=ren)
    if ("lat" not in view_df.columns or "lon" not in view_df.columns) and {"node_id", "lat", "lon"}.issubset(nodes_df.columns):
        view_df = view_df.merge(nodes_df[["node_id", "lat", "lon"]], on="node_id", how="left")
else:
    view_df = nodes_df.copy()
    view_df["tier"] = 0
    view_df["status"] = "GREEN"
    view_df["reasons"] = "NOMINAL"
    view_df["precip_3d_mm"] = 0.0

if "precip_3d_mm" not in view_df.columns:
    view_df["precip_3d_mm"] = 0.0
if "tier" not in view_df.columns:
    view_df["tier"] = 0
if "reasons" not in view_df.columns:
    view_df["reasons"] = "NOMINAL"
if "corridor" not in view_df.columns:
    view_df["corridor"] = view_df.iloc[:, 0].astype(str)
view_df["status"] = view_df["status"].astype(str).str.upper()

# --- 4. Header & Priority Dispatch Banner ---
st.title("🛰️ Geohazard Watchtower — 24/7 Tactical Command Room")
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
red_df = view_df[view_df["status"] == "RED"]
elevated_df = view_df[view_df["status"].isin(["RED", "ORANGE", "AMBER", "YELLOW"])]
st.caption(
    f"LIVE WATCH CLOCK: **{now_utc}** | **{len(view_df)} Corridors** | "
    f"🔴 {len(red_df)} RED | 🟠 {len(view_df[view_df['status'].isin(['ORANGE','AMBER'])])} WATCH | "
    f"🟢 {len(view_df[view_df['status']=='GREEN'])} NORMAL"
)

if not elevated_df.empty:
    lines = [
        f"• **[{r['status']} / Tier {r['tier']}] {r['corridor']}** — {r.get('reasons','ALERT')} (3d Rain: {float(r.get('precip_3d_mm',0)):.2f} mm)"
        for _, r in elevated_df.sort_values(["tier", "precip_3d_mm"], ascending=[False, False]).iterrows()
    ]
    st.markdown(
        f"""
        <div style="background-color:#2b0a0a; border:1px solid #ef4444; border-radius:8px; padding:14px 18px; color:#fecaca; margin-bottom:14px;">
          <div style="font-weight:700; font-size:15px; margin-bottom:6px;">
            🚨 ACTIVE GLOBAL WATCH & PRIORITY DISPATCH ({len(elevated_df)} ELEVATED)
          </div>
          <div style="font-size:13px; line-height:1.6;">
            {"<br>".join(lines)}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.success("✅ **ALL CLEAR:** No elevated watches or RED alerts across the 45 monitored corridors.")

# --- 5. Full-Width Color-Coded Tactical Status Table ---
filtered_df = view_df[view_df["status"].isin(status_filter)]
if search_term:
    filtered_df = filtered_df[filtered_df["corridor"].astype(str).str.contains(search_term, case=False, na=False)]
filtered_df = filtered_df.sort_values(["tier", "precip_3d_mm"], ascending=[False, False])

def highlight_row(row):
    s = str(row.get("status", "GREEN")).upper()
    if s == "RED":
        bg, fg = "#991b1b", "#ffffff"
    elif s in ("ORANGE", "AMBER"):
        bg, fg = "#c2410c", "#ffffff"
    elif s == "YELLOW":
        bg, fg = "#a16207", "#ffffff"
    else:
        bg, fg = "#14532d", "#dcfce7"
    return [f"background-color: {bg}; color: {fg}; font-weight: 500;" for _ in row]

st.dataframe(
    filtered_df.style.apply(highlight_row, axis=1),
    use_container_width=True,
    hide_index=True,
    height=290,
)

# --- 6. Sector Deep-Dive Selector ---
st.divider()
corridor_options = filtered_df["corridor"].astype(str).tolist() or view_df["corridor"].astype(str).tolist()
selected_name = st.selectbox("🎯 Sector Deep-Dive (Select any corridor to inspect)", corridor_options)
sel = view_df[view_df["corridor"].astype(str) == selected_name].iloc[0]

st.subheader(f"Sector Deep-Dive: {selected_name}  `[{sel['status']} / TIER {sel['tier']}]`")

max_rain = max(float(view_df["precip_3d_mm"].max()), 1.0)
sel_rain = float(sel.get("precip_3d_mm", 0.0))
saturation_pct = min(100.0, (sel_rain / 60.0) * 100.0)
sigma_val = float(sel.get("sigma", sel.get("anomaly_sigma", round((sel_rain / max_rain) * 3.5, 2))))

m1, m2, m3, m4 = st.columns(4)
m1.metric("Current Anomaly Gate (σ)", f"{sigma_val:.2f}σ")
m2.metric("3-Day Rainfall (mm)", f"{sel_rain:.2f} mm")
m3.metric("Saturation vs 60mm Ceiling", f"{saturation_pct:.1f}%")
m4.metric("Trigger / Status", str(sel.get("reasons", "NOMINAL")))

# --- 7. Map + 72-Hour Rainfall / Anomaly Chart ---
col_map, col_chart = st.columns([1.25, 1])

with col_map:
    st.markdown("**Spatial Contagion & Corridor Map**")
    if {"lat", "lon"}.issubset(view_df.columns) and view_df["lat"].notna().any():
        map_df = view_df.dropna(subset=["lat", "lon"]).copy()
        color_map = {
            "RED": "#FF2B2B",
            "ORANGE": "#FF6D00",
            "AMBER": "#FF8C00",
            "YELLOW": "#FFD700",
            "GREEN": "#00C853",
        }
        map_df["color"] = map_df["status"].map(color_map).fillna("#00C853")
        st.map(map_df, latitude="lat", longitude="lon", color="color", size=140)
    else:
        st.info("No `lat`/`lon` columns found in `nodes_matrix.csv` or uploaded CSV. Add `lat` and `lon` columns to enable the global map.")

with col_chart:
    st.markdown("**Top 10 Corridors — 3-Day Rainfall (mm)**")
    top_rain = (
        view_df.sort_values("precip_3d_mm", ascending=False)
        .head(10)
        .set_index("corridor")["precip_3d_mm"]
    )
    st.bar_chart(top_rain)

# --- 8. Duty Officer Command Directives & SITREP ---
st.subheader("📋 Duty Officer Command Directives & SITREP")
if sel["status"] == "RED":
    directive_text = (
        f"**Immediate Action:** Escalate **{selected_name}** via OASIS CAP v1.2 dispatch. "
        f"Verify downstream drainage corridors and local sensor telemetry immediately."
    )
    st.error(directive_text)
elif sel["status"] in ("ORANGE", "AMBER", "YELLOW"):
    directive_text = (
        f"**Watch Status:** Maintain heightened 6-hour monitoring on **{selected_name}**. "
        f"Cross-check rainfall acceleration against regional threshold."
    )
    st.warning(directive_text)
else:
    directive_text = (
        f"**Baseline Routine:** **{selected_name}** is operating within nominal parameters. "
        f"No evacuation or priority dispatch required."
    )
    st.success(directive_text)

with st.expander("View Full SITREP & Telemetry Breakdown", expanded=True):
    st.markdown(
        f"""
**1. Telemetry Breakdown for {selected_name}**
- **Status / Tier:** `{sel['status']}` (Tier `{sel['tier']}`)
- **3-Day Cumulative Rainfall:** `{sel_rain:.2f} mm` (`{saturation_pct:.1f}%` of 60 mm reference ceiling)
- **Trigger Gate / Notes:** `{sel.get('reasons', 'NOMINAL')}`

**2. Likely Situation & Scenario on the Ground**
- Corridors above 40 mm / 3-day or flagged `RED` should be reviewed for flash-flood, slope-saturation, or secondary cascade risk in steep terrain.
- Use the **Download OASIS CAP v1.2 XML** button in the left sidebar (or below) to transmit standardized alerts to downstream partners.
        """
    )

# --- 9. OASIS CAP v1.2 XML & CSV Downloads ---
def build_cap_xml(df: pd.DataFrame) -> str:
    alert = ET.Element("alert", xmlns="urn:oasis:names:tc:emergency:cap:1.2")
    ET.SubElement(alert, "identifier").text = f"WATCHTOWER-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    ET.SubElement(alert, "sender").text = "watchtower@geohazard-workbench.org"
    ET.SubElement(alert, "sent").text = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    ET.SubElement(alert, "status").text = "Actual"
    ET.SubElement(alert, "msgType").text = "Alert"
    ET.SubElement(alert, "scope").text = "Public"
    for _, row in df.iterrows():
        info = ET.SubElement(alert, "info")
        ET.SubElement(info, "category").text = "Geo"
        ET.SubElement(info, "event").text = str(row.get("reasons", "ALERT"))
        ET.SubElement(info, "urgency").text = "Immediate"
        ET.SubElement(info, "severity").text = "Extreme"
        ET.SubElement(info, "headline").text = f"RED ALERT (Tier {row['tier']}): {row['corridor']}"
        area = ET.SubElement(info, "area")
        ET.SubElement(area, "areaDesc").text = str(row["corridor"])
    ET.indent(alert, space="  ")
    return ET.tostring(alert, encoding="unicode", xml_declaration=True)

if not red_df.empty:
    cap_placeholder.download_button(
        label="🚨 Download CAP v1.2 XML",
        data=build_cap_xml(red_df),
        file_name="cap_red_alerts.xml",
        mime="application/xml",
    )

d1, d2 = st.columns(2)
if not red_df.empty:
    d1.download_button(
        label="🚨 Download OASIS CAP v1.2 XML (RED Alerts)",
        data=build_cap_xml(red_df),
        file_name="cap_red_alerts.xml",
        mime="application/xml",
    )
d2.download_button(
    label="📄 Download Filtered Table (CSV)",
    data=filtered_df.to_csv(index=False),
    file_name="watchtower_45_report.csv",
    mime="text/csv",
)
