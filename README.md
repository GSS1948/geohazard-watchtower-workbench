# 🌍 Geohazard Watchtower — Global Tactical Command Room (`v1.1-patch`)

**Status:** Active Development / Institutional Shadow Validation  
**Author:** Dr. G S Singh (Hon. Professor, Guru Nanak Dev University, Amritsar)  
**License:** Open-Source Civic & Research Release (MIT)

> **Disclaimer:** Watchtower model scores ($\sigma$ and saturation) reflect regional corridor and indicator modeling and can miss events outside monitored zones or below magnitude or saturation gates. Confirmed high-casualty events (50+ fatalities) are surfaced separately as verified ground-truth entries and do not replace official disaster-agency advisories.

---

### Executive Overview
The **Geohazard Watchtower** is a low-cost, open-access early-warning and situational awareness platform built on **Eliyahu M. Goldratt’s Theory of Constraints (TOC)** and multi-physics / satellite telemetry (**GRACE**, **CHIRPS**, **MODIS**, and multi-channel physical indicators).

Following expansion from 34 to **37 monitored regions** (adding **Myanmar**, **Chile**, and **Ethiopia**), this update adds **Northwest China (Gansu / Haiyuan–Liupanshan Belt)** coverage and a **50+ Fatality Ground-Truth Override** so major disasters—including inland or moderate-magnitude high-casualty events such as the **December 14, 2026 Huining County, Gansu earthquake** (M 5.8 CENC / Mw 5.4 USGS, ~10 km depth, 62+ fatalities)—are reported truthfully alongside regional model outputs.

### Core Architecture & Reliability Controls (`app.py`)
* **Expanded Regional Registry + NW China Coverage:** Tracks the expanded regional set (including Myanmar, Chile, and Ethiopia) plus **Northwest China (Gansu / Haiyuan–Liupanshan Belt)** around `~35.79°N, 105.38°E` (Gansu–Ningxia border / northeastern Tibetan Plateau margin).
* **50+ Fatality Ground-Truth Override:** Surfaces confirmed high-casualty disasters (50+ deaths) in a dedicated ground-truth section even if an event occurs outside a mapped corridor or below a magnitude/saturation threshold, while stating clearly when model metrics are unchanged across a run cycle.
* **Safe-Haven Proximity Matrix:** Evaluates elevation, road-network accessibility, and hazard buffer zones to rank nearest viable evacuation shelters in real time.
* **OASIS CAP v1.2 Interoperability:** Generates standardized Common Alerting Protocol (CAP v1.2 XML) payloads with HMAC-SHA256 verification for Emergency Operations Centers (EOCs).
* **Zero-Cost Stack:** Engineered to run on modest local hardware or free cloud tiers using Python, NumPy, Pandas, Streamlit, and Google Earth Engine (`punjab-water-model`).

### Institutional Shadow Trial Protocol
Disaster management agencies (e.g., ICIMOD, NDRRMA, State DMAs) may evaluate the Watchtower in parallel with existing control room systems at zero infrastructure cost:
1. **View-Only Monitoring:** Track live corridor status, metric deltas, and ground-truth overrides directly in the browser UI.
2. **Webhook Sandbox Ingestion:** Point a staging HTTPS endpoint to receive signed OASIS CAP v1.2 XML test alerts.
3. **Contact:** Reach out via GitHub Issues or direct academic correspondence for technical queries.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/GSS1948/geohazard-watchtower-workbench/blob/main/Global_Workbench_for_Macro_Disaster_Studies_Prediction_and_Amelioration.ipynb)

## Quick Launch Options
1. **Interactive Notebook:** Click the **Open in Colab** badge above to run the predictive pipeline in your browser.
2. **War Room Dashboard:** Run `streamlit run app.py` locally or deploy it to Streamlit Community Cloud to launch the interactive 3D telemetry war room.
