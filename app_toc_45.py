import streamlit as st
import pandas as pd
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

st.set_page_config(page_title="Geohazard Watchtower (45 Nodes)", layout="wide")
st.title("Geohazard Watchtower — 45-Node TOC War Room")

# 1. Load the live 45-node registry directly from GitHub
@st.cache_data(ttl=3600)
def load_nodes():
    url = "https://raw.githubusercontent.com/GSS1948/geohazard-watchtower-workbench/main/nodes_matrix.csv"
    df = pd.read_csv(url)
    if "territory_name" in df.columns and "corridor" not in df.columns:
        df = df.rename(columns={"territory_name": "corridor"})
    return df

nodes_df = load_nodes()
st.caption(f"Registry loaded: **{len(nodes_df)} unique corridors** from GitHub.")

# 2. Upload your latest sweep_df.csv from Colab
uploaded = st.file_uploader("Upload latest Colab `sweep_df.csv` (optional)", type="csv")
if uploaded:
    view_df = pd.read_csv(uploaded)
else:
    view_df = nodes_df.copy()
    view_df["tier"] = 0
    view_df["status"] = "GREEN"
    view_df["reasons"] = "NOMINAL"
    view_df["precip_3d_mm"] = 0.0

# 3. Top-line metrics
c1, c2, c3 = st.columns(3)
c1.metric("Total Corridors", len(view_df))
c2.metric("RED Alerts (Tier 3)", int((view_df["status"] == "RED").sum()))
c3.metric("Max 3-Day Rain (mm)", f"{view_df['precip_3d_mm'].max():.2f}" if "precip_3d_mm" in view_df else "N/A")

# 4. Interactive table
st.dataframe(
    view_df.sort_values(["tier", "node_id"], ascending=[False, True]),
    use_container_width=True,
    hide_index=True
)

# 5. One-click OASIS CAP v1.2 XML download
def build_cap_xml(df: pd.DataFrame) -> str:
    red_df = df[df["status"] == "RED"]
    alert = ET.Element("alert", xmlns="urn:oasis:names:tc:emergency:cap:1.2")
    ET.SubElement(alert, "identifier").text = f"WATCHTOWER-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    ET.SubElement(alert, "sender").text = "watchtower@geohazard-workbench.org"
    ET.SubElement(alert, "sent").text = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    ET.SubElement(alert, "status").text = "Actual"
    ET.SubElement(alert, "msgType").text = "Alert"
    ET.SubElement(alert, "scope").text = "Public"
    for _, row in red_df.iterrows():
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

if (view_df["status"] == "RED").any():
    st.download_button(
        label="Download OASIS CAP v1.2 XML",
        data=build_cap_xml(view_df),
        file_name="cap_red_alerts.xml",
        mime="application/xml"
    )
