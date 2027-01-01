import streamlit as st
import pandas as pd
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

st.set_page_config(
    page_title="Geohazard Watchtower — 45-Node War Room",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- 1. Load live 45-node registry from GitHub ---
@st.cache_data(ttl=3600)
def load_nodes():
    url = "https://raw.githubusercontent.com/GSS1948/geohazard-watchtower-workbench/main/nodes_matrix.csv"
    df = pd.read_csv(url)
    if "territory_name" in df.columns and "corridor" not in df.columns:
        df = df.rename(columns={"territory_name": "corridor"})
    return df

nodes_df = load_nodes()

# --- 2. Header & File Upload ---
st.title("🛰️ Geohazard Watchtower — 45-Node TOC War Room")
st.caption(f"Live registry: **{len(nodes_df)} unique corridors** | Last refresh: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")

with st.sidebar:
    st.header("Operator Controls")
    uploaded = st.file_uploader("Upload Colab `sweep_df.csv`", type="csv")
    status_filter = st.multiselect(
        "Filter by Alert Status",
        options=["RED", "AMBER", "YELLOW", "GREEN"],
        default=["RED", "AMBER", "YELLOW", "GREEN"],
    )
    search_term = st.text_input("Search corridor name", placeholder="e.g. Sumatra, Pir Panjal...")

# --- 3. Merge telemetry with registry coordinates ---
if uploaded:
    view_df = pd.read_csv(uploaded)
    if "lat" not in view_df.columns and {"node_id", "lat", "lon"}.issubset(nodes_df.columns):
        view_df = view_df.merge(nodes_df[["node_id", "lat", "lon"]], on="node_id", how="left")
else:
    view_df = nodes_df.copy()
    view_df["tier"] = 0
    view_df["status"] = "GREEN"
    view_df["reasons"] = "NOMINAL"
    view_df["precip_3d_mm"] = 0.0

if "precip_3d_mm" not in view_df.columns:
    view_df["precip_3d_mm"] = 0.0
view_df["status"] = view_df["status"].astype(str).str.upper()

# --- 4. 3:00 AM Operator Alert Banner ---
red_df = view_df[view_df["status"] == "RED"]
if not red_df.empty:
    red_names = ", ".join(red_df["corridor"].astype(str).tolist())
    st.error(f"🚨 **ACTION REQUIRED — {len(red_df)} RED ALERT(S) ACTIVE:** {red_names}")
else:
    st.success("✅ **ALL CLEAR:** No Tier 3 RED alerts across the 45 monitored corridors.")

# --- 5. Top-Line KPI Strip ---
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Corridors", len(view_df))
k2.metric("RED Alerts (Tier 3)", len(red_df))
k3.metric("Non-Green Watch", int((view_df["status"] != "GREEN").sum()))
k4.metric("Max 3-Day Rain (mm)", f"{view_df['precip_3d_mm'].max():.2f}")

# --- 6. Visual Row: Global Map + Top-10 Rainfall Chart ---
col_map, col_chart = st.columns([1.3, 1])

with col_map:
    st.subheader("Global Corridor Status Map")
    if {"lat", "lon"}.issubset(view_df.columns):
        map_df = view_df.dropna(subset=["lat", "lon"]).copy()
        color_map = {
            "RED": "#FF2B2B",
            "AMBER": "#FF8C00",
            "YELLOW": "#FFD700",
            "GREEN": "#00C853",
        }
        map_df["color"] = map_df["status"].map(color_map).fillna("#00C853")
        st.map(map_df, latitude="lat", longitude="lon", color="color", size=120)
    else:
        st.info("Latitude/longitude columns not found in registry for map plotting.")

with col_chart:
    st.subheader("Top 10 Corridors — 3-Day Rainfall (mm)")
    top_rain = (
        view_df.sort_values("precip_3d_mm", ascending=False)
        .head(10)
        .set_index("corridor")["precip_3d_mm"]
    )
    st.bar_chart(top_rain)

# --- 7. Filtered, Color-Coded Operator Table ---
st.subheader("Live Corridor Status Matrix")
filtered_df = view_df[view_df["status"].isin(status_filter)]
if search_term:
    filtered_df = filtered_df[filtered_df["corridor"].astype(str).str.contains(search_term, case=False, na=False)]
filtered_df = filtered_df.sort_values(["tier", "precip_3d_mm", "node_id"], ascending=[False, False, True])

def style_status(val):
    palette = {
        "RED": "background-color: #7f1d1d; color: #ffffff; font-weight: bold;",
        "AMBER": "background-color: #7c2d12; color: #ffffff; font-weight: bold;",
        "YELLOW": "background-color: #713f12; color: #ffffff; font-weight: bold;",
        "GREEN": "background-color: #14532d; color: #bbf7d0;",
    }
    return palette.get(str(val).upper(), "")

st.dataframe(
    filtered_df.style.map(style_status, subset=["status"]),
    use_container_width=True,
    hide_index=True,
)

# --- 8. OASIS CAP v1.2 XML & Filtered CSV Downloads ---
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
