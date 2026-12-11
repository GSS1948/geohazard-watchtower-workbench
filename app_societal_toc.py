import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(
    page_title="Societal & Governance TOC Watchtower (v3.2)",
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


def compute_26_strains(raw):
    r = raw.copy()
    channels = {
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

    actionable = {k: v for k, v in channels.items() if not k.startswith(("14.", "15."))}
    sorted_bn = sorted(actionable.items(), key=lambda x: x[1], reverse=True)
    mean_strain = round(float(np.mean(list(actionable.values()))), 1)
    flow_score = round(100.0 - mean_strain, 1)

    boundary_load = round(
        (channels["14. Population Scale Coordination Load"] + channels["15. Religious & Ethnic Pluralism Load"]) / 2.0, 1
    )
    scale_adj_score = round(flow_score + 0.20 * boundary_load, 1)

    formal_mean = np.mean([
        channels["05. Transit & Infrastructure Deficit"],
        channels["06. Daily Liveability Deficit"],
        channels["07. Rule of Law & Anti-Corruption Deficit"],
    ])
    accountability_mean = np.mean([
        channels["21. Media Independence & Press Access Deficit"],
        channels["22. Parliamentary Deliberation Deficit"],
        channels["23. Electoral & Regulatory Autonomy Deficit"],
        channels["24. State Asset & Crony Concentration"],
        channels["26. Leadership Public Discourse Polarization"],
    ])
    defacto_drift = round(max(0.0, accountability_mean - formal_mean), 1)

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
