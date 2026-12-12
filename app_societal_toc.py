import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(
    page_title="Societal & Governance TOC Watchtower (v3.3)",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

COUNTRY_DATA = {
    "Norway": {
        "archetype": "I. Compact High-Trust Democracy",
        "poverty_rate": 4.2, "top1_wealth": 21.5, "edu_mix": 90, "social_spend_gdp": 18.4,
        "infra_transit": 91, "liveability": 93, "rule_of_law": 94, "judicial_backlog": 12,
        "civil_unrest": 8, "police_overhead": 16, "military_gdp": 1.7, "ruling_tenure_yrs": 4,
        "dynastic_concentration": 14, "pop_millions": 5.5, "diversity_index": 20,
        "happy_family": 84, "organic_empathy": 85, "firearms_per_100": 28.8,
        "citizen_discernment": 90, "eco_buffer": 92,
        "media_independence": 94, "legislative_quality": 91, "electoral_autonomy": 95,
        "crony_concentration": 15, "second_tier_depth": 89, "discourse_quality": 90,
    },
    "Finland": {
        "archetype": "I. Compact High-Trust Democracy",
        "poverty_rate": 4.5, "top1_wealth": 22.0, "edu_mix": 92, "social_spend_gdp": 17.9,
        "infra_transit": 89, "liveability": 92, "rule_of_law": 93, "judicial_backlog": 14,
        "civil_unrest": 9, "police_overhead": 15, "military_gdp": 2.4, "ruling_tenure_yrs": 3,
        "dynastic_concentration": 15, "pop_millions": 5.6, "diversity_index": 18,
        "happy_family": 83, "organic_empathy": 84, "firearms_per_100": 32.4,
        "citizen_discernment": 89, "eco_buffer": 91,
        "media_independence": 92, "legislative_quality": 90, "electoral_autonomy": 94,
        "crony_concentration": 16, "second_tier_depth": 88, "discourse_quality": 89,
    },
    "Denmark": {
        "archetype": "I. Compact High-Trust Democracy",
        "poverty_rate": 4.8, "top1_wealth": 23.1, "edu_mix": 90, "social_spend_gdp": 18.1,
        "infra_transit": 92, "liveability": 93, "rule_of_law": 95, "judicial_backlog": 13,
        "civil_unrest": 10, "police_overhead": 16, "military_gdp": 2.0, "ruling_tenure_yrs": 5,
        "dynastic_concentration": 16, "pop_millions": 5.9, "diversity_index": 22,
        "happy_family": 85, "organic_empathy": 86, "firearms_per_100": 9.9,
        "citizen_discernment": 90, "eco_buffer": 89,
        "media_independence": 93, "legislative_quality": 91, "electoral_autonomy": 95,
        "crony_concentration": 14, "second_tier_depth": 88, "discourse_quality": 88,
    },
    "Switzerland": {
        "archetype": "I. Compact High-Trust Democracy",
        "poverty_rate": 5.1, "top1_wealth": 26.5, "edu_mix": 91, "social_spend_gdp": 15.6,
        "infra_transit": 95, "liveability": 94, "rule_of_law": 92, "judicial_backlog": 15,
        "civil_unrest": 7, "police_overhead": 17, "military_gdp": 0.8, "ruling_tenure_yrs": 1,
        "dynastic_concentration": 12, "pop_millions": 8.9, "diversity_index": 46,
        "happy_family": 82, "organic_empathy": 81, "firearms_per_100": 27.6,
        "citizen_discernment": 91, "eco_buffer": 90,
        "media_independence": 90, "legislative_quality": 92, "electoral_autonomy": 94,
        "crony_concentration": 20, "second_tier_depth": 91, "discourse_quality": 89,
    },
    "Singapore": {
        "archetype": "IV. Technocratic City-State",
        "poverty_rate": 4.0, "top1_wealth": 29.0, "edu_mix": 93, "social_spend_gdp": 11.2,
        "infra_transit": 96, "liveability": 90, "rule_of_law": 91, "judicial_backlog": 11,
        "civil_unrest": 5, "police_overhead": 24, "military_gdp": 2.8, "ruling_tenure_yrs": 60,
        "dynastic_concentration": 42, "pop_millions": 6.0, "diversity_index": 64,
        "happy_family": 79, "organic_empathy": 74, "firearms_per_100": 0.3,
        "citizen_discernment": 82, "eco_buffer": 78,
        "media_independence": 46, "legislative_quality": 58, "electoral_autonomy": 64,
        "crony_concentration": 26, "second_tier_depth": 80, "discourse_quality": 76,
    },
    "Japan": {
        "archetype": "V. Mature High-Cohesion Industrial State",
        "poverty_rate": 7.8, "top1_wealth": 24.5, "edu_mix": 89, "social_spend_gdp": 16.2,
        "infra_transit": 95, "liveability": 89, "rule_of_law": 88, "judicial_backlog": 22,
        "civil_unrest": 6, "police_overhead": 18, "military_gdp": 1.4, "ruling_tenure_yrs": 12,
        "dynastic_concentration": 46, "pop_millions": 124.0, "diversity_index": 12,
        "happy_family": 75, "organic_empathy": 80, "firearms_per_100": 0.3,
        "citizen_discernment": 79, "eco_buffer": 84,
        "media_independence": 73, "legislative_quality": 74, "electoral_autonomy": 85,
        "crony_concentration": 28, "second_tier_depth": 72, "discourse_quality": 82,
    },
    "South Korea": {
        "archetype": "V. Mature High-Cohesion Industrial State",
        "poverty_rate": 8.5, "top1_wealth": 28.2, "edu_mix": 91, "social_spend_gdp": 13.8,
        "infra_transit": 93, "liveability": 85, "rule_of_law": 83, "judicial_backlog": 28,
        "civil_unrest": 24, "police_overhead": 22, "military_gdp": 2.7, "ruling_tenure_yrs": 3,
        "dynastic_concentration": 38, "pop_millions": 51.7, "diversity_index": 14,
        "happy_family": 71, "organic_empathy": 73, "firearms_per_100": 0.2,
        "citizen_discernment": 81, "eco_buffer": 76,
        "media_independence": 75, "legislative_quality": 72, "electoral_autonomy": 86,
        "crony_concentration": 48, "second_tier_depth": 74, "discourse_quality": 66,
    },
    "Germany": {
        "archetype": "V. Mature High-Cohesion Industrial State",
        "poverty_rate": 8.2, "top1_wealth": 27.8, "edu_mix": 87, "social_spend_gdp": 17.5,
        "infra_transit": 86, "liveability": 88, "rule_of_law": 89, "judicial_backlog": 26,
        "civil_unrest": 18, "police_overhead": 21, "military_gdp": 1.6, "ruling_tenure_yrs": 4,
        "dynastic_concentration": 18, "pop_millions": 84.4, "diversity_index": 38,
        "happy_family": 78, "organic_empathy": 79, "firearms_per_100": 19.6,
        "citizen_discernment": 83, "eco_buffer": 83,
        "media_independence": 87, "legislative_quality": 86, "electoral_autonomy": 91,
        "crony_concentration": 22, "second_tier_depth": 82, "discourse_quality": 80,
    },
    "United Kingdom": {
        "archetype": "V. Mature High-Cohesion Industrial State",
        "poverty_rate": 10.4, "top1_wealth": 29.5, "edu_mix": 85, "social_spend_gdp": 16.4,
        "infra_transit": 81, "liveability": 83, "rule_of_law": 85, "judicial_backlog": 38,
        "civil_unrest": 26, "police_overhead": 24, "military_gdp": 2.3, "ruling_tenure_yrs": 2,
        "dynastic_concentration": 25, "pop_millions": 68.3, "diversity_index": 44,
        "happy_family": 75, "organic_empathy": 80, "firearms_per_100": 4.6,
        "citizen_discernment": 78, "eco_buffer": 80,
        "media_independence": 81, "legislative_quality": 82, "electoral_autonomy": 88,
        "crony_concentration": 32, "second_tier_depth": 79, "discourse_quality": 72,
    },
    "Canada": {
        "archetype": "V. Mature High-Cohesion Industrial State",
        "poverty_rate": 8.9, "top1_wealth": 26.8, "edu_mix": 88, "social_spend_gdp": 16.0,
        "infra_transit": 82, "liveability": 88, "rule_of_law": 87, "judicial_backlog": 31,
        "civil_unrest": 16, "police_overhead": 20, "military_gdp": 1.3, "ruling_tenure_yrs": 9,
        "dynastic_concentration": 28, "pop_millions": 40.1, "diversity_index": 56,
        "happy_family": 79, "organic_empathy": 83, "firearms_per_100": 34.7,
        "citizen_discernment": 82, "eco_buffer": 88,
        "media_independence": 85, "legislative_quality": 80, "electoral_autonomy": 90,
        "crony_concentration": 27, "second_tier_depth": 78, "discourse_quality": 79,
    },
    "United States": {
        "archetype": "II. Mega-Scale Pluralistic Democracy",
        "poverty_rate": 11.5, "top1_wealth": 34.8, "edu_mix": 85, "social_spend_gdp": 14.2,
        "infra_transit": 76, "liveability": 81, "rule_of_law": 79, "judicial_backlog": 36,
        "civil_unrest": 42, "police_overhead": 35, "military_gdp": 3.4, "ruling_tenure_yrs": 4,
        "dynastic_concentration": 32, "pop_millions": 340.0, "diversity_index": 68,
        "happy_family": 71, "organic_empathy": 81, "firearms_per_100": 120.5,
        "citizen_discernment": 66, "eco_buffer": 77,
        "media_independence": 77, "legislative_quality": 64, "electoral_autonomy": 76,
        "crony_concentration": 46, "second_tier_depth": 75, "discourse_quality": 54,
    },
    "India": {
        "archetype": "II. Mega-Scale Pluralistic Democracy",
        "poverty_rate": 16.4, "top1_wealth": 40.1, "edu_mix": 65, "social_spend_gdp": 7.8,
        "infra_transit": 67, "liveability": 64, "rule_of_law": 53, "judicial_backlog": 86,
        "civil_unrest": 48, "police_overhead": 42, "military_gdp": 2.4, "ruling_tenure_yrs": 11,
        "dynastic_concentration": 56, "pop_millions": 1450.0, "diversity_index": 88,
        "happy_family": 82, "organic_empathy": 78, "firearms_per_100": 5.3,
        "citizen_discernment": 62, "eco_buffer": 58,
        "media_independence": 44, "legislative_quality": 48, "electoral_autonomy": 62,
        "crony_concentration": 66, "second_tier_depth": 46, "discourse_quality": 45,
    },
    "China": {
        "archetype": "III. High-Speed Developmental State",
        "poverty_rate": 6.5, "top1_wealth": 31.2, "edu_mix": 83, "social_spend_gdp": 10.6,
        "infra_transit": 89, "liveability": 76, "rule_of_law": 50, "judicial_backlog": 38,
        "civil_unrest": 22, "police_overhead": 52, "military_gdp": 1.7, "ruling_tenure_yrs": 76,
        "dynastic_concentration": 82, "pop_millions": 1410.0, "diversity_index": 22,
        "happy_family": 76, "organic_empathy": 64, "firearms_per_100": 3.6,
        "citizen_discernment": 55, "eco_buffer": 62,
        "media_independence": 14, "legislative_quality": 22, "electoral_autonomy": 15,
        "crony_concentration": 58, "second_tier_depth": 48, "discourse_quality": 38,
    },
    "Brazil": {
        "archetype": "II. Mega-Scale Pluralistic Democracy",
        "poverty_rate": 18.2, "top1_wealth": 41.8, "edu_mix": 63, "social_spend_gdp": 12.4,
        "infra_transit": 61, "liveability": 63, "rule_of_law": 52, "judicial_backlog": 74,
        "civil_unrest": 54, "police_overhead": 48, "military_gdp": 1.1, "ruling_tenure_yrs": 3,
        "dynastic_concentration": 48, "pop_millions": 216.0, "diversity_index": 66,
        "happy_family": 79, "organic_empathy": 77, "firearms_per_100": 8.3,
        "citizen_discernment": 60, "eco_buffer": 74,
        "media_independence": 68, "legislative_quality": 61, "electoral_autonomy": 78,
        "crony_concentration": 62, "second_tier_depth": 60, "discourse_quality": 52,
    },
    "South Africa": {
        "archetype": "II. Mega-Scale Pluralistic Democracy",
        "poverty_rate": 28.5, "top1_wealth": 44.0, "edu_mix": 58, "social_spend_gdp": 13.1,
        "infra_transit": 54, "liveability": 56, "rule_of_law": 55, "judicial_backlog": 64,
        "civil_unrest": 66, "police_overhead": 52, "military_gdp": 0.7, "ruling_tenure_yrs": 31,
        "dynastic_concentration": 54, "pop_millions": 60.4, "diversity_index": 82,
        "happy_family": 73, "organic_empathy": 76, "firearms_per_100": 9.7,
        "citizen_discernment": 63, "eco_buffer": 68,
        "media_independence": 74, "legislative_quality": 67, "electoral_autonomy": 76,
        "crony_concentration": 68, "second_tier_depth": 58, "discourse_quality": 59,
    },
    "Indonesia": {
        "archetype": "II. Mega-Scale Pluralistic Democracy",
        "poverty_rate": 13.8, "top1_wealth": 36.5, "edu_mix": 67, "social_spend_gdp": 8.4,
        "infra_transit": 66, "liveability": 68, "rule_of_law": 56, "judicial_backlog": 58,
        "civil_unrest": 34, "police_overhead": 36, "military_gdp": 0.8, "ruling_tenure_yrs": 2,
        "dynastic_concentration": 58, "pop_millions": 279.0, "diversity_index": 80,
        "happy_family": 83, "organic_empathy": 84, "firearms_per_100": 0.3,
        "citizen_discernment": 65, "eco_buffer": 71,
        "media_independence": 61, "legislative_quality": 62, "electoral_autonomy": 70,
        "crony_concentration": 60, "second_tier_depth": 56, "discourse_quality": 68,
    },
    "Bhutan": {
        "archetype": "I. Compact High-Trust Democracy",
        "poverty_rate": 9.2, "top1_wealth": 25.0, "edu_mix": 72, "social_spend_gdp": 13.5,
        "infra_transit": 68, "liveability": 79, "rule_of_law": 74, "judicial_backlog": 24,
        "civil_unrest": 8, "police_overhead": 18, "military_gdp": 0.5, "ruling_tenure_yrs": 3,
        "dynastic_concentration": 28, "pop_millions": 0.8, "diversity_index": 34,
        "happy_family": 86, "organic_empathy": 87, "firearms_per_100": 0.8,
        "citizen_discernment": 78, "eco_buffer": 95,
        "media_independence": 70, "legislative_quality": 74, "electoral_autonomy": 82,
        "crony_concentration": 26, "second_tier_depth": 72, "discourse_quality": 85,
    },
    "Russia": {
        "archetype": "VI. Centralized Security-Heavy State",
        "poverty_rate": 13.5, "top1_wealth": 47.5, "edu_mix": 79, "social_spend_gdp": 11.4,
        "infra_transit": 72, "liveability": 61, "rule_of_law": 34, "judicial_backlog": 52,
        "civil_unrest": 44, "police_overhead": 68, "military_gdp": 6.2, "ruling_tenure_yrs": 26,
        "dynastic_concentration": 84, "pop_millions": 144.0, "diversity_index": 48,
        "happy_family": 67, "organic_empathy": 62, "firearms_per_100": 12.3,
        "citizen_discernment": 48, "eco_buffer": 64,
        "media_independence": 16, "legislative_quality": 20, "electoral_autonomy": 18,
        "crony_concentration": 82, "second_tier_depth": 35, "discourse_quality": 30,
    },
}


def clip100(val):
    return round(float(np.clip(val, 0.0, 100.0)), 1)


def extract_channels(raw):
    r = raw.copy()
    return {
        "01. Poverty & Deprivation Load": clip100((r["poverty_rate"] - 3.5) / 24.5 * 100),
        "02. Top-1% Wealth Concentration": clip100((r["top1_wealth"] - 20.0) / 22.0 * 100),
        "03. Education Quality Deficit": clip100((95.0 - r["edu_mix"]) / 40.0 * 100),
        "04. Public Social Spend Deficit": clip100((18.0 - r["social_spend_gdp"]) / 12.0 * 100),
        "05. Transit & Infrastructure Deficit": clip100((95.0 - r["infra_transit"]) / 45.0 * 100),
        "06. Daily Liveability Deficit": clip100((95.0 - r["liveability"]) / 45.0 * 100),
        "07. Rule of Law & Anti-Corruption Deficit": clip100((95.0 - r["rule_of_law"]) / 60.0 * 100),
        "08. Judicial Docket Backlog": clip100((r["judicial_backlog"] - 10.0) / 75.0 * 100),
        "09. Civil Unrest & Street Friction": clip100((r["civil_unrest"] - 5.0) / 65.0 * 100),
        "10. Reactive Policing Overhead": clip100((r["police_overhead"] - 15.0) / 55.0 * 100),
        "11. Military Crowding-Out Load": clip100((r["military_gdp"] - 0.8) / 4.7 * 100),
        "12. Ruling Tenure Rigidity": clip100((r["ruling_tenure_yrs"] - 4.0) / 46.0 * 100),
        "13. Dynastic / Concentrated Power": clip100((r["dynastic_concentration"] - 12.0) / 68.0 * 100),
        "14. Population Scale Coordination Load": clip100(np.log10(max(1.0, r["pop_millions"])) / np.log10(1450.0) * 100),
        "15. Religious & Ethnic Pluralism Load": clip100(r["diversity_index"]),
        "16. Happy Family Cohesion Deficit": clip100((90.0 - r["happy_family"]) / 28.0 * 100),
        "17. Organic Societal Empathy Deficit": clip100((90.0 - r["organic_empathy"]) / 32.0 * 100),
        "18. Civilian Firearm Saturation": clip100((r["firearms_per_100"] - 3.0) / 57.0 * 100),
        "19. Citizen Leadership Discernment Deficit": clip100((90.0 - r["citizen_discernment"]) / 40.0 * 100),
        "20. Ecological Peace Buffer Deficit": clip100((95.0 - r["eco_buffer"]) / 40.0 * 100),
        "21. Media Independence & Press Access Deficit": clip100((95.0 - r["media_independence"]) / 80.0 * 100),
        "22. Parliamentary Deliberation Deficit": clip100((95.0 - r["legislative_quality"]) / 75.0 * 100),
        "23. Electoral & Regulatory Autonomy Deficit": clip100((95.0 - r["electoral_autonomy"]) / 80.0 * 100),
        "24. State Asset & Crony Concentration": clip100((r["crony_concentration"] - 14.0) / 66.0 * 100),
        "25. Second-Tier Leadership Depth Deficit": clip100((92.0 - r["second_tier_depth"]) / 57.0 * 100),
        "26. Leadership Public Discourse Polarization": clip100((92.0 - r["discourse_quality"]) / 62.0 * 100),
    }


def fit_scale_diversity_ols():
    X_rows = []
    y_vals = []
    for _, rdata in COUNTRY_DATA.items():
        ch = extract_channels(rdata)
        actionable = [v for k, v in ch.items() if not k.startswith(("14.", "15."))]
        gov_score = 100.0 - float(np.mean(actionable))
        X_rows.append([1.0, ch["14. Population Scale Coordination Load"], ch["15. Religious & Ethnic Pluralism Load"]])
        y_vals.append(gov_score)
    beta, _, _, _ = np.linalg.lstsq(np.array(X_rows), np.array(y_vals), rcond=None)
    return beta


OLS_BETA = fit_scale_diversity_ols()


def compute_26_strains(raw):
    channels = extract_channels(raw)
    actionable = {k: v for k, v in channels.items() if not k.startswith(("14.", "15."))}
    sorted_bn = sorted(actionable.items(), key=lambda x: x[1], reverse=True)
    mean_strain = round(float(np.mean(list(actionable.values()))), 1)
    gov_score = round(100.0 - mean_strain, 1)

    expected_gov = float(
        OLS_BETA[0]
        + OLS_BETA[1] * channels["14. Population Scale Coordination Load"]
        + OLS_BETA[2] * channels["15. Religious & Ethnic Pluralism Load"]
    )
    expected_gov = round(float(np.clip(expected_gov, 10.0, 96.0)), 1)
    benchmark_score = clip100(50.0 + (gov_score - expected_gov))

    checks_strain = np.mean([
        channels["21. Media Independence & Press Access Deficit"],
        channels["22. Parliamentary Deliberation Deficit"],
        channels["23. Electoral & Regulatory Autonomy Deficit"],
        channels["24. State Asset & Crony Concentration"],
        channels["26. Leadership Public Discourse Polarization"],
    ])
    checks_health = round(100.0 - float(checks_strain), 1)

    mirrors = {
        "1. Empowerment vs. Dependency (Rights vs. Handouts)": round(
            100.0 - np.mean([
                channels["01. Poverty & Deprivation Load"],
                channels["03. Education Quality Deficit"],
                channels["04. Public Social Spend Deficit"],
                channels["07. Rule of Law & Anti-Corruption Deficit"],
            ]), 1
        ),
        "2. Freedom to Follow Curiosity (TU Delft Opportunity)": round(
            100.0 - np.mean([
                channels["02. Top-1% Wealth Concentration"],
                channels["03. Education Quality Deficit"],
                channels["24. State Asset & Crony Concentration"],
                channels["25. Second-Tier Leadership Depth Deficit"],
            ]), 1
        ),
        "3. Public Luxury, Private Sufficiency (Shared Commons)": round(
            100.0 - np.mean([
                channels["05. Transit & Infrastructure Deficit"],
                channels["06. Daily Liveability Deficit"],
                channels["20. Ecological Peace Buffer Deficit"],
            ]), 1
        ),
        "4. Pluralism Without Dogma (Scientific Temper & Harmony)": round(
            100.0 - np.mean([
                channels["17. Organic Societal Empathy Deficit"],
                channels["19. Citizen Leadership Discernment Deficit"],
                channels["26. Leadership Public Discourse Polarization"],
            ]), 1
        ),
        "5. City-to-Village Comfort (Local Courts & Infra)": round(
            100.0 - np.mean([
                channels["05. Transit & Infrastructure Deficit"],
                channels["06. Daily Liveability Deficit"],
                channels["08. Judicial Docket Backlog"],
            ]), 1
        ),
    }

    return {
        "channels": channels,
        "sorted_bottlenecks": sorted_bn,
        "top_bottleneck": sorted_bn[0],
        "mean_strain": mean_strain,
        "gov_score": gov_score,
        "expected_gov": expected_gov,
        "benchmark_score": benchmark_score,
        "checks_health": checks_health,
        "mirrors": mirrors,
    }


def health_badge(score):
    if score >= 75.0:
        return f"🟢 Strong ({score:.0f}/100)"
    elif score >= 48.0:
        return f"🟡 Friction ({score:.0f}/100)"
    else:
        return f"🔴 Weak / Choked ({score:.0f}/100)"


def checks_status(score):
    if score >= 75.0:
        return "Strong Watchdogs"
    elif score >= 48.0:
        return "Moderate Friction"
    else:
        return "Weak / Pressured"


st.sidebar.title("🧭 TOC Watchtower v3.3")
st.sidebar.caption("26 Channels · 5 Citizen Mirrors · Plain-English Edition")

view_mode = st.sidebar.radio(
    "Select View",
    [
        "0. Citizen's 5-Mirror Report Card (Layer 1)",
        "1. Single Country Choke-Point Diagnosis (Layer 2)",
        "2. Side-by-Side Comparison (Layer 2)",
        "3. 18-Nation Ranking & Benchmark (Layer 2)",
    ],
)

country_list = list(COUNTRY_DATA.keys())
primary_country = st.sidebar.selectbox(
    "Primary Country", country_list, index=country_list.index("India")
)

compare_country = None
if view_mode == "2. Side-by-Side Comparison (Layer 2)":
    compare_country = st.sidebar.selectbox(
        "Comparison Country", country_list, index=country_list.index("China")
    )

st.sidebar.markdown("---")
st.sidebar.subheader("🛠️ What-If Policy & Civic Simulator")
st.sidebar.caption("Test reforms & citizen awakening on Primary Country:")

discernment_boost = st.sidebar.slider("Raise Citizen Civic Accounting (+pts)", 0, 25, 0)
accountability_boost = st.sidebar.slider("Strengthen Press, Parliament & Crony Checks (+pts)", 0, 30, 0)
judicial_relief = st.sidebar.slider("Unclog Judicial Backlog (-pts)", 0, 45, 0)
social_edu_boost = st.sidebar.slider("Upgrade Public Schools & Social Spend (+pts)", 0, 20, 0)

sim_raw = COUNTRY_DATA[primary_country].copy()
sim_raw["citizen_discernment"] = min(98, sim_raw["citizen_discernment"] + discernment_boost)
sim_raw["media_independence"] = min(98, sim_raw["media_independence"] + accountability_boost)
sim_raw["legislative_quality"] = min(98, sim_raw["legislative_quality"] + accountability_boost)
sim_raw["discourse_quality"] = min(98, sim_raw["discourse_quality"] + accountability_boost)
sim_raw["crony_concentration"] = max(12, sim_raw["crony_concentration"] - int(accountability_boost * 0.6))
sim_raw["judicial_backlog"] = max(8, sim_raw["judicial_backlog"] - judicial_relief)
sim_raw["edu_mix"] = min(98, sim_raw["edu_mix"] + social_edu_boost)
sim_raw["social_spend_gdp"] = min(20.0, sim_raw["social_spend_gdp"] + social_edu_boost * 0.25)

base_res = compute_26_strains(COUNTRY_DATA[primary_country])
sim_res = compute_26_strains(sim_raw)
any_sim = (discernment_boost + accountability_boost + judicial_relief + social_edu_boost) > 0

st.title("🧭 Societal & Governance Watchtower (v3.3)")
st.markdown(
    "**State of the Country vs. State of the Nation** — *A plain-English mirror of lived citizen dignity, "
    "curiosity without fear, and institutional accountability across 26 coupled channels.*"
)

if view_mode == "0. Citizen's 5-Mirror Report Card (Layer 1)":
    st.subheader(f"🪞 Citizen's 5-Mirror Report Card: {primary_country}")
    st.caption(
        f"Structural Archetype: **{COUNTRY_DATA[primary_country]['archetype']}** | "
        f"Population: **{COUNTRY_DATA[primary_country]['pop_millions']}M** | "
        f"Pluralism Index: **{COUNTRY_DATA[primary_country]['diversity_index']}/100**"
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Everyday Governance Score",
        f"{sim_res['gov_score']}/100",
        delta=f"{sim_res['gov_score'] - base_res['gov_score']:+.1f}" if any_sim else None,
        help="0-100 score measuring how smoothly public schools, clinics, transit, and courts serve ordinary citizens.",
    )
    c2.metric(
        "Size & Diversity Benchmark",
        f"{sim_res['benchmark_score']}/100",
        delta=f"{sim_res['gov_score'] - sim_res['expected_gov']:+.1f} vs Expected ({sim_res['expected_gov']})",
        help="50.0 = global trend line for a country of this exact population size and diversity. Above 50 means outperforming peers of similar scale.",
    )
    c3.metric(
        "#1 Choke Point",
        sim_res["top_bottleneck"][0].split(". ", 1)[1],
        delta=f"{sim_res['top_bottleneck'][1]:.0f}% Strain",
        delta_color="inverse",
        help="Under Theory of Constraints, this single tightest choke point caps everyday progress more than any other factor.",
    )
    c4.metric(
        "Checks & Balances Health",
        f"{sim_res['checks_health']}/100",
        delta=checks_status(sim_res["checks_health"]),
        delta_color="normal" if sim_res["checks_health"] >= 75 else "inverse",
        help="0-100 direct health score of independent press, parliamentary oversight, election autonomy, anti-crony rules, and unifying discourse.",
    )

    sorted_mirrors = sorted(sim_res["mirrors"].items(), key=lambda x: x[1], reverse=True)
    best_mirror, best_m_score = sorted_mirrors[0]
    weakest_mirror, weak_m_score = sorted_mirrors[-1]

    st.info(
        f"📖 **Plain-English Diagnosis for {primary_country}:**\n\n"
        f"• **Size & Diversity Context:** Based on the global trend line across 18 nations, a country of {primary_country}'s population size "
        f"({COUNTRY_DATA[primary_country]['pop_millions']}M) and pluralism ({COUNTRY_DATA[primary_country]['diversity_index']}/100) is expected to score "
        f"**{sim_res['expected_gov']}/100**. {primary_country}'s actual Everyday Governance Score is **{sim_res['gov_score']}/100** "
        f"({sim_res['gov_score'] - sim_res['expected_gov']:+.1f} pts vs. expected, giving a Benchmark Score of **{sim_res['benchmark_score']}/100**).\n\n"
        f"• **Strongest Citizen Asset:** *{best_mirror}* (**{best_m_score:.0f}/100**) — where everyday human life feels most supported.\n\n"
        f"• **Sharpest Citizen Pain Point:** *{weakest_mirror}* (**{weak_m_score:.0f}/100**) — secondary schemes will not make ordinary citizens feel in good hands until this choke point is relieved."
    )

    st.markdown("### 1. The 5-Point Citizen's Litmus Test: Am I in Good Hands?")

    mirror_descriptions = [
        (
            "1. Empowerment vs. Dependency (Rights vs. Handouts)",
            "Strong public schools, healthcare, and clean housing by birthright—never keeping citizens poor and under-educated so they stay grateful for survival handouts.",
        ),
        (
            "2. Freedom to Follow Curiosity (TU Delft Opportunity)",
            "Narrow wage cliffs and open credit allow youth to pursue pure science, crafts, arts, or enterprise out of passion rather than survival fear.",
        ),
        (
            "3. Public Luxury, Private Sufficiency (Shared Commons)",
            "Shared public parks, forests, libraries, and mass transit feel calmer and cleaner than private gated mansions.",
        ),
        (
            "4. Pluralism Without Dogma (Scientific Temper & Harmony)",
            "All faiths flourish in peace while leadership steers public discourse toward rational inquiry and no-dogma-attached learning.",
        ),
        (
            "5. City-to-Village Comfort (Local Courts & Infra)",
            "A megacity resident can comfortably live in a small village—and a villager enjoys clean clinics, broadband, and fast local courts.",
        ),
    ]

    mirror_rows = []
    for m_title, m_desc in mirror_descriptions:
        score_now = sim_res["mirrors"][m_title]
        score_base = base_res["mirrors"][m_title]
        mirror_rows.append({
            "Citizen's Mirror": m_title,
            "Current State of the Country": health_badge(score_now),
            "Simulator Shift": f"{score_now - score_base:+.1f} pts" if any_sim else "Baseline",
            "What Citizens See on the Ground": m_desc,
        })

    st.dataframe(pd.DataFrame(mirror_rows), use_container_width=True, hide_index=True)

    chart_records = []
    nor_mirrors = compute_26_strains(COUNTRY_DATA["Norway"])["mirrors"]
    for m_title, val in sim_res["mirrors"].items():
        short_label = m_title.split(" (")[0]
        chart_records.append({"Citizen Mirror": short_label, "Country": primary_country, "Health Score": val})
        if primary_country != "Norway":
            chart_records.append({"Citizen Mirror": short_label, "Country": "Norway (Benchmark)", "Health Score": nor_mirrors[m_title]})

    chart_df = pd.DataFrame(chart_records)
    mirror_chart = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=alt.X("Health Score:Q", scale=alt.Scale(domain=[0, 100]), title="Citizen Mirror Health Score (0-100, Longer Bar = Better Lived Reality)"),
            y=alt.Y("Citizen Mirror:N", sort=None, title=""),
            color=alt.Color("Country:N", scale=alt.Scale(range=["#E06D1B", "#1E8449"])),
            yOffset="Country:N",
            tooltip=["Citizen Mirror", "Country", "Health Score"],
        )
        .properties(height=300, title=f"Citizen's 5-Mirror Health Profile: {primary_country} vs. Benchmark")
    )
    st.altair_chart(mirror_chart, use_container_width=True)

    st.markdown("---")
    st.markdown("### 2. The 3-Horizon Non-Violent Exit: Moving the Choke Point Without Chaos")
    r1, r2, r3 = st.columns(3)
    with r1:
        st.info(
            "**Horizon 1 — Today (Citizen Civic Accounting)**\n\n"
            "• **Break Fear Isolation:** Talk calmly with neighbors, teachers, doctors, and youth.\n\n"
            "• **Reject the Handout Trap:** Ask what happened to the local government school, clinic, and lower court before applauding a freebie."
        )
    with r2:
        st.warning(
            "**Horizon 2 — 1 to 3 Years (Open Oversight Valves)**\n\n"
            "• **Restore Referees:** Protect independent press, active parliamentary committees, transparent funding, and anti-monopoly rules.\n\n"
            "• **Local Self-Rule:** Unclog lower courts and grant progressive states/municipalities Swiss-style local autonomy."
        )
    with r3:
        st.success(
            "**Horizon 3 — Generational (Shared Commons)**\n\n"
            "• **Build Public Luxury:** Ring-fence budgets for public schools, preventive health, clean rivers/forests, and mass transit.\n\n"
            "• **No-Dogma Learning:** Steer public conversation toward curiosity, scientific temper, and research excellence."
        )

elif view_mode == "1. Single Country Choke-Point Diagnosis (Layer 2)":
    st.subheader(f"🔍 All 26 Channels & Choke Points: {primary_country}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Everyday Governance Score", f"{sim_res['gov_score']}/100")
    c2.metric("Size & Diversity Benchmark", f"{sim_res['benchmark_score']}/100", f"{sim_res['gov_score'] - sim_res['expected_gov']:+.1f} vs Expected")
    c3.metric("#1 Choke Point", sim_res["top_bottleneck"][0].split(". ", 1)[1], f"{sim_res['top_bottleneck'][1]:.0f}% Strain", delta_color="inverse")
    c4.metric("Checks & Balances Health", f"{sim_res['checks_health']}/100", checks_status(sim_res["checks_health"]))

    top3_names = [f"**{k.split('. ', 1)[1]}** ({v:.0f}%)" for k, v in sim_res["sorted_bottlenecks"][:3]]
    st.info(
        f"🧭 **How to Read All 26 Channels:** Under Goldratt's Theory of Constraints, a nation's lived wellbeing is capped by its "
        f"tightest active choke points—not its average score. For **{primary_country}**, the top three choke points are "
        f"{', '.join(top3_names)}. Green bars (under 35% strain) indicate strong pillars; red bars (above 70% strain) show urgent choke points."
    )

    st.markdown("#### Complete List of All 26 Channels (Ranked from Tightest Choke Point to Healthiest Pillar)")
    all_ranked_rows = []
    for idx, (k, v) in enumerate(sim_res["sorted_bottlenecks"], start=1):
        status = "🔴 Critical Choke Point" if v >= 70 else ("🟡 Active Friction" if v >= 40 else "🟢 Healthy Pillar")
        all_ranked_rows.append({
            "Rank": idx,
            "Channel": k,
            "Normalized Strain (%)": v,
            "Health Score (0-100)": round(100.0 - v, 1),
            "Status": status,
        })
    for boundary_k in ["14. Population Scale Coordination Load", "15. Religious & Ethnic Pluralism Load"]:
        bv = sim_res["channels"][boundary_k]
        all_ranked_rows.append({
            "Rank": "—",
            "Channel": f"{boundary_k} [Structural Boundary]",
            "Normalized Strain (%)": bv,
            "Health Score (0-100)": round(100.0 - bv, 1),
            "Status": "🧭 Boundary Condition",
        })
    st.dataframe(pd.DataFrame(all_ranked_rows), use_container_width=True, hide_index=True)

    all_ch_df = pd.DataFrame(
        [{"Channel": k, "Strain (%)": v} for k, v in sim_res["channels"].items()]
    )
    ch_chart = (
        alt.Chart(all_ch_df)
        .mark_bar()
        .encode(
            x=alt.X("Strain (%):Q", scale=alt.Scale(domain=[0, 100]), title="Normalized Strain (%) [0% = Smooth Flow, 100% = Critical Choke Point]"),
            y=alt.Y("Channel:N", sort=None, title=""),
            color=alt.Color("Strain (%):Q", scale=alt.Scale(domain=[0, 50, 100], range=["#1E8449", "#F1C40F", "#C0392B"])),
            tooltip=["Channel", "Strain (%)"],
        )
        .properties(height=740, title=f"All 26 Channels — Normalized Strain Profile ({primary_country})")
    )
    st.altair_chart(ch_chart, use_container_width=True)

elif view_mode == "2. Side-by-Side Comparison (Layer 2)":
    res_a = sim_res
    res_b = compute_26_strains(COUNTRY_DATA[compare_country])

    st.subheader(f"⚖️ Side-by-Side Comparison: {primary_country} vs. {compare_country}")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"### {primary_country}")
        st.write(f"**Everyday Governance:** {res_a['gov_score']}/100 | **Size & Diversity Benchmark:** {res_a['benchmark_score']}/100")
        st.write(f"**Checks & Balances:** {res_a['checks_health']}/100 | **#1 Choke Point:** {res_a['top_bottleneck'][0]} ({res_a['top_bottleneck'][1]}%)")
    with col_b:
        st.markdown(f"### {compare_country}")
        st.write(f"**Everyday Governance:** {res_b['gov_score']}/100 | **Size & Diversity Benchmark:** {res_b['benchmark_score']}/100")
        st.write(f"**Checks & Balances:** {res_b['checks_health']}/100 | **#1 Choke Point:** {res_b['top_bottleneck'][0]} ({res_b['top_bottleneck'][1]}%)")

    comp_rows = []
    long_rows = []
    for ch in res_a["channels"]:
        comp_rows.append({
            "Channel": ch,
            primary_country: res_a["channels"][ch],
            compare_country: res_b["channels"][ch],
            "Gap (A - B)": round(res_a["channels"][ch] - res_b["channels"][ch], 1),
        })
        long_rows.append({"Channel": ch, "Nation": primary_country, "Strain (%)": res_a["channels"][ch]})
        long_rows.append({"Channel": ch, "Nation": compare_country, "Strain (%)": res_b["channels"][ch]})

    comp_df = pd.DataFrame(comp_rows)
    actionable_comp = comp_df[~comp_df["Channel"].str.startswith(("14.", "15."))]
    a_better = actionable_comp.sort_values(by="Gap (A - B)").iloc[0]
    b_better = actionable_comp.sort_values(by="Gap (A - B)", ascending=False).iloc[0]

    st.info(
        f"⚖️ **What This Comparison Conveys:** Shorter bars mean healthier, lower-strain performance.\n\n"
        f"• **Where {primary_country} Outperforms {compare_country} Most:** *{a_better['Channel'].split('. ', 1)[1]}* "
        f"({a_better[primary_country]:.0f}% strain vs. {a_better[compare_country]:.0f}%).\n\n"
        f"• **Where {compare_country} Outperforms {primary_country} Most:** *{b_better['Channel'].split('. ', 1)[1]}* "
        f"({b_better[compare_country]:.0f}% strain vs. {b_better[primary_country]:.0f}%)."
    )

    long_df = pd.DataFrame(long_rows)
    comp_chart = (
        alt.Chart(long_df)
        .mark_bar()
        .encode(
            x=alt.X("Strain (%):Q", scale=alt.Scale(domain=[0, 100]), title="Normalized Strain (%) [Shorter Bar = Healthier]"),
            y=alt.Y("Channel:N", sort=None, title=""),
            color=alt.Color("Nation:N", scale=alt.Scale(range=["#E06D1B", "#2471A3"])),
            yOffset="Nation:N",
            tooltip=["Channel", "Nation", "Strain (%)"],
        )
        .properties(height=840, title=f"26-Channel Strain Comparison: {primary_country} vs. {compare_country}")
    )
    st.altair_chart(comp_chart, use_container_width=True)
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

else:
    st.subheader("🌍 18-Nation Overall Evaluation: Everyday Governance vs. Checks & Balances")
    st.info(
        "🌍 **How to Read These Rankings & Chart:**\n\n"
        "• **Everyday Governance Score (0–100):** Measures frictionless delivery across 24 actionable channels.\n\n"
        "• **Size & Diversity Benchmark (50.0 = Expected Trend Line):** Compares each country's actual governance score against what the global trend line predicts for its population size and cultural pluralism. Scores above 50 mean a country is outperforming its structural difficulty.\n\n"
        "• **Vertical Axis (Checks & Balances Health):** Directly shows the health of press freedom, parliamentary scrutiny, election autonomy, anti-crony rules, and unifying discourse (higher = stronger watchdogs)."
    )

    synth_rows = []
    for cname, rdata in COUNTRY_DATA.items():
        res = sim_res if cname == primary_country else compute_26_strains(rdata)
        synth_rows.append({
            "Nation": cname,
            "Archetype": rdata["archetype"].split(". ", 1)[1],
            "Everyday Governance": res["gov_score"],
            "Expected for Size/Div": res["expected_gov"],
            "Benchmark Score": res["benchmark_score"],
            "Checks & Balances": res["checks_health"],
            "#1 Choke Point": res["top_bottleneck"][0].split(". ", 1)[1],
            "Max Strain (%)": res["top_bottleneck"][1],
        })

    synth_df = pd.DataFrame(synth_rows).sort_values(by="Everyday Governance", ascending=False).reset_index(drop=True)
    synth_df.insert(0, "Gov Rank", synth_df.index + 1)
    synth_df.insert(4, "Bench Rank", synth_df["Benchmark Score"].rank(ascending=False, method="min").astype(int))

    st.dataframe(synth_df, use_container_width=True, hide_index=True)

    scatter_base = alt.Chart(synth_df).encode(
        x=alt.X("Everyday Governance:Q", scale=alt.Scale(domain=[15, 100]), title="Everyday Governance Score (0-100, Further Right = Better Delivery)"),
        y=alt.Y("Checks & Balances:Q", scale=alt.Scale(domain=[-2, 102]), title="Checks & Balances Health (0-100, Higher = Stronger Watchdogs)"),
        color="Archetype:N",
        tooltip=["Nation", "Archetype", "Everyday Governance", "Benchmark Score", "Checks & Balances", "#1 Choke Point"],
    )
    points = scatter_base.mark_circle(size=160)
    labels = scatter_base.mark_text(align="left", dx=8, dy=-4, fontSize=11).encode(text="Nation:N")
    st.altair_chart((points + labels).properties(height=480, title="Everyday Governance vs. Checks & Balances Health (18 Nations)"), use_container_width=True)

with st.expander("📐 Appendix: Mathematical & Statistical Formulation (For Researchers)"):
    st.markdown(
        "1. **26-Channel Normalized Strain & Goldratt Throughput:** Each indicator across 24 actionable channels is normalized onto [0, 100] "
        "(0 = smooth flow, 100 = critical choke point). Systemic governance throughput is governed by the tightest active choke point.\n\n"
        "2. **Empirical OLS Size & Diversity Benchmark:** An Ordinary Least Squares regression across all 18 benchmark nations estimates "
        "Expected Everyday Governance Score from Channel 14 (log-population) and Channel 15 (cultural pluralism). The Benchmark Score equals "
        "50.0 + (Actual Score - Expected Score), rewarding nations that outperform their scale and diversity difficulty without giving misrule a free pass.\n\n"
        "3. **Checks & Balances Health:** Direct mean health (100 - Strain) across the five executive accountability channels "
        "(Channels 21, 22, 23, 24, and 26)."
    )
