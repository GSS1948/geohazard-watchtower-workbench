import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

st.set_page_config(
    page_title="Societal & Governance TOC Watchtower (v3.4)",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

COUNTRY_DATA = {
    "Norway": {
        "archetype": "I. Compact High-Trust Democracy",
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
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
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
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
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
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
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
        "poverty_rate": 5.1, "top1_wealth": 26.5, "edu_mix": 91, "social_spend_gdp": 15.6,
        "infra_transit": 95, "liveability": 94, "rule_of_law": 92, "judicial_backlog": 15,
        "civil_unrest": 7, "police_overhead": 17, "military_gdp": 0.8, "ruling_tenure_yrs": 1,
        "dynastic_concentration": 12, "pop_millions": 8.9, "diversity_index": 46,
        "happy_family": 82, "organic_empathy": 81, "firearms_per_100": 27.6,
        "citizen_discernment": 91, "eco_buffer": 90,
        "media_independence": 90, "legislative_quality": 92, "electoral_autonomy": 94,
        "crony_concentration": 20, "second_tier_depth": 91, "discourse_quality": 89,
    },
    "Bhutan": {
        "archetype": "I. Compact High-Trust Democracy",
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
        "poverty_rate": 9.2, "top1_wealth": 25.0, "edu_mix": 72, "social_spend_gdp": 13.5,
        "infra_transit": 68, "liveability": 79, "rule_of_law": 74, "judicial_backlog": 24,
        "civil_unrest": 8, "police_overhead": 18, "military_gdp": 0.5, "ruling_tenure_yrs": 3,
        "dynastic_concentration": 28, "pop_millions": 0.8, "diversity_index": 34,
        "happy_family": 86, "organic_empathy": 87, "firearms_per_100": 0.8,
        "citizen_discernment": 78, "eco_buffer": 95,
        "media_independence": 70, "legislative_quality": 74, "electoral_autonomy": 82,
        "crony_concentration": 26, "second_tier_depth": 72, "discourse_quality": 85,
    },
    "Singapore": {
        "archetype": "IV. Technocratic City-State",
        "peer_group": "Compact High-Trust Democracies (<15M)",
        "brics": False,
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
        "peer_group": "Mature Industrial States (40M-130M)",
        "brics": False,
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
        "peer_group": "Mature Industrial States (40M-130M)",
        "brics": False,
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
        "peer_group": "Mature Industrial States (40M-130M)",
        "brics": False,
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
        "peer_group": "Mature Industrial States (40M-130M)",
        "brics": False,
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
        "peer_group": "Mature Industrial States (40M-130M)",
        "brics": False,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": False,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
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
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
        "poverty_rate": 13.8, "top1_wealth": 36.5, "edu_mix": 67, "social_spend_gdp": 8.4,
        "infra_transit": 66, "liveability": 68, "rule_of_law": 56, "judicial_backlog": 58,
        "civil_unrest": 34, "police_overhead": 36, "military_gdp": 0.8, "ruling_tenure_yrs": 2,
        "dynastic_concentration": 58, "pop_millions": 279.0, "diversity_index": 80,
        "happy_family": 83, "organic_empathy": 84, "firearms_per_100": 0.3,
        "citizen_discernment": 65, "eco_buffer": 71,
        "media_independence": 61, "legislative_quality": 62, "electoral_autonomy": 70,
        "crony_concentration": 60, "second_tier_depth": 56, "discourse_quality": 68,
    },
    "Russia": {
        "archetype": "VI. Centralized Security-Heavy State",
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
        "poverty_rate": 13.5, "top1_wealth": 47.5, "edu_mix": 79, "social_spend_gdp": 11.4,
        "infra_transit": 72, "liveability": 61, "rule_of_law": 34, "judicial_backlog": 52,
        "civil_unrest": 44, "police_overhead": 68, "military_gdp": 6.2, "ruling_tenure_yrs": 26,
        "dynastic_concentration": 84, "pop_millions": 144.0, "diversity_index": 48,
        "happy_family": 67, "organic_empathy": 62, "firearms_per_100": 12.3,
        "citizen_discernment": 48, "eco_buffer": 64,
        "media_independence": 16, "legislative_quality": 20, "electoral_autonomy": 18,
        "crony_concentration": 82, "second_tier_depth": 35, "discourse_quality": 30,
    },
    "United Arab Emirates": {
        "archetype": "IV. Technocratic Resource-Rich Federation",
        "peer_group": "BRICS+ & Emerging Partners",
        "brics": True,
        "poverty_rate": 4.2, "top1_wealth": 38.0, "edu_mix": 84, "social_spend_gdp": 10.5,
        "infra_transit": 94, "liveability": 89, "rule_of_law": 74, "judicial_backlog": 22,
        "civil_unrest": 6, "police_overhead": 34, "military_gdp": 5.4, "ruling_tenure_yrs": 54,
        "dynastic_concentration": 88, "pop_millions": 10.2, "diversity_index": 76,
        "happy_family": 81, "organic_empathy": 77, "firearms_per_100": 16.7,
        "citizen_discernment": 68, "eco_buffer": 60,
        "media_independence": 24, "legislative_quality": 28, "electoral_autonomy": 22,
        "crony_concentration": 64, "second_tier_depth": 62, "discourse_quality": 64,
    },
    "Egypt": {
        "archetype": "VI. Centralized Security-Heavy State",
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
        "poverty_rate": 24.5, "top1_wealth": 39.5, "edu_mix": 61, "social_spend_gdp": 8.9,
        "infra_transit": 64, "liveability": 58, "rule_of_law": 41, "judicial_backlog": 68,
        "civil_unrest": 46, "police_overhead": 62, "military_gdp": 1.3, "ruling_tenure_yrs": 12,
        "dynastic_concentration": 78, "pop_millions": 114.0, "diversity_index": 26,
        "happy_family": 76, "organic_empathy": 75, "firearms_per_100": 4.1,
        "citizen_discernment": 54, "eco_buffer": 54,
        "media_independence": 20, "legislative_quality": 26, "electoral_autonomy": 24,
        "crony_concentration": 74, "second_tier_depth": 42, "discourse_quality": 44,
    },
    "Ethiopia": {
        "archetype": "VI. Centralized Security-Heavy State",
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
        "poverty_rate": 27.0, "top1_wealth": 35.0, "edu_mix": 52, "social_spend_gdp": 6.8,
        "infra_transit": 48, "liveability": 50, "rule_of_law": 42, "judicial_backlog": 66,
        "civil_unrest": 74, "police_overhead": 56, "military_gdp": 2.1, "ruling_tenure_yrs": 8,
        "dynastic_concentration": 66, "pop_millions": 129.0, "diversity_index": 86,
        "happy_family": 74, "organic_empathy": 76, "firearms_per_100": 0.4,
        "citizen_discernment": 56, "eco_buffer": 62,
        "media_independence": 30, "legislative_quality": 34, "electoral_autonomy": 32,
        "crony_concentration": 68, "second_tier_depth": 44, "discourse_quality": 40,
    },
    "Iran": {
        "archetype": "VI. Centralized Security-Heavy State",
        "peer_group": "Mega-Scale & Emerging Nations (>60M)",
        "brics": True,
        "poverty_rate": 21.5, "top1_wealth": 38.5, "edu_mix": 74, "social_spend_gdp": 9.4,
        "infra_transit": 65, "liveability": 57, "rule_of_law": 36, "judicial_backlog": 62,
        "civil_unrest": 68, "police_overhead": 70, "military_gdp": 2.6, "ruling_tenure_yrs": 46,
        "dynastic_concentration": 86, "pop_millions": 89.0, "diversity_index": 58,
        "happy_family": 70, "organic_empathy": 74, "firearms_per_100": 7.3,
        "citizen_discernment": 64, "eco_buffer": 52,
        "media_independence": 15, "legislative_quality": 24, "electoral_autonomy": 20,
        "crony_concentration": 80, "second_tier_depth": 40, "discourse_quality": 34,
    },
}

CHANNEL_META = [
    ("01. Poverty & Deprivation Load", "poverty_rate", "Tier A — World Bank Poverty & Inequality Platform", "Linear: 3.5% -> 0 strain; 28.0% -> 100 strain"),
    ("02. Top-1% Wealth Concentration", "top1_wealth", "Tier A — World Inequality Database (WID.world)", "Linear: 20.0% -> 0 strain; 42.0% -> 100 strain"),
    ("03. Education Quality Deficit", "edu_mix", "Tier A — UNESCO / OECD PISA & Literacy Mix", "Linear: 95/100 -> 0 strain; 55/100 -> 100 strain"),
    ("04. Public Social Spend Deficit", "social_spend_gdp", "Tier A — IMF / OECD Social Expenditure % GDP", "Linear: 18.0% GDP -> 0 strain; 6.0% -> 100 strain"),
    ("05. Transit & Infrastructure Deficit", "infra_transit", "Tier B — World Bank Logistics & Infra Index", "Linear: 95/100 -> 0 strain; 50/100 -> 100 strain"),
    ("06. Daily Liveability Deficit", "liveability", "Tier B — Economist / Mercer Urban Liveability", "Linear: 95/100 -> 0 strain; 50/100 -> 100 strain"),
    ("07. Rule of Law & Anti-Corruption Deficit", "rule_of_law", "Tier B — World Justice Project (WJP) Index", "Linear: 95/100 -> 0 strain; 35/100 -> 100 strain"),
    ("08. Judicial Docket Backlog", "judicial_backlog", "Tier A/B — National Court Registries & WJP Civil Justice", "Linear: 10/100 -> 0 strain; 85/100 -> 100 strain"),
    ("09. Civil Unrest & Street Friction", "civil_unrest", "Tier B — ACLED Conflict & Protest Tracker", "Linear: 5/100 -> 0 strain; 70/100 -> 100 strain"),
    ("10. Reactive Policing Overhead", "police_overhead", "Tier B — UNODC & Internal Security Burden", "Linear: 15/100 -> 0 strain; 70/100 -> 100 strain"),
    ("11. Military Crowding-Out Load", "military_gdp", "Tier A — SIPRI Military Expenditure % GDP", "Linear: 0.8% GDP -> 0 strain; 5.5% -> 100 strain"),
    ("12. Ruling Tenure Rigidity", "ruling_tenure_yrs", "Tier A — Constitutional & Electoral Timeline", "Linear: 4 yrs -> 0 strain; 50+ yrs -> 100 strain"),
    ("13. Dynastic / Concentrated Power", "dynastic_concentration", "Tier B — V-Dem Executive Constraints Index", "Linear: 12/100 -> 0 strain; 80/100 -> 100 strain"),
    ("14. Population Scale Coordination Load", "pop_millions", "Tier A — UN Population Division (Log Scale)", "Boundary: log10(Pop) / log10(1450M) * 100"),
    ("15. Religious & Ethnic Pluralism Load", "diversity_index", "Tier A/B — Pew / Alesina Fractionalization", "Boundary: Direct 0-100 Pluralism Index"),
    ("16. Happy Family Cohesion Deficit", "happy_family", "Tier B — UN World Happiness Social Support", "Linear: 90/100 -> 0 strain; 62/100 -> 100 strain"),
    ("17. Organic Societal Empathy Deficit", "organic_empathy", "Tier B — World Giving Index & Mutual Aid", "Linear: 90/100 -> 0 strain; 58/100 -> 100 strain"),
    ("18. Civilian Firearm Saturation", "firearms_per_100", "Tier A — Small Arms Survey (Geneva)", "Linear: 3.0 per 100 -> 0 strain; 60+ -> 100 strain"),
    ("19. Citizen Leadership Discernment Deficit", "citizen_discernment", "Tier B — V-Dem Civic Literacy & Critical Media", "Linear: 90/100 -> 0 strain; 50/100 -> 100 strain"),
    ("20. Ecological Peace Buffer Deficit", "eco_buffer", "Tier B — Yale Environmental Performance Index (EPI)", "Linear: 95/100 -> 0 strain; 55/100 -> 100 strain"),
    ("21. Media Independence & Press Access Deficit", "media_independence", "Tier B — Reporters Without Borders (RSF)", "Linear: 95/100 -> 0 strain; 15/100 -> 100 strain"),
    ("22. Parliamentary Deliberation Deficit", "legislative_quality", "Tier B — V-Dem Legislative Constraints Index", "Linear: 95/100 -> 0 strain; 20/100 -> 100 strain"),
    ("23. Electoral & Regulatory Autonomy Deficit", "electoral_autonomy", "Tier B — V-Dem Clean Elections & EMB Autonomy", "Linear: 95/100 -> 0 strain; 15/100 -> 100 strain"),
    ("24. State Asset & Crony Concentration", "crony_concentration", "Tier B — Economist Crony-Capitalism & V-Dem", "Linear: 14/100 -> 0 strain; 80/100 -> 100 strain"),
    ("25. Second-Tier Leadership Depth Deficit", "second_tier_depth", "Tier B — V-Dem Party Institutionalization", "Linear: 92/100 -> 0 strain; 35/100 -> 100 strain"),
    ("26. Leadership Public Discourse Polarization", "discourse_quality", "Tier B — V-Dem Political Polarization Index", "Linear: 92/100 -> 0 strain; 30/100 -> 100 strain"),
]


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
    gov_score = round(100.0 - mean_strain, 1)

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


st.sidebar.title("🧭 TOC Watchtower v3.4")
st.sidebar.caption("22 Nations (All 10 BRICS+) · Glass-Box Audit · Zero Black-Box Math")

view_mode = st.sidebar.radio(
    "Select Presentation View",
    [
        "0. Citizen's 5-Mirror Report Card (Stage 1)",
        "1. Single Country All 26 Channels (Stage 2)",
        "2. Side-by-Side Comparison (Stage 3)",
        "3. 22-Nation & BRICS+ Peer Ranking (Stage 4)",
        "4. Glass-Box Calculation & Source Audit (Colab View)",
    ],
)

country_list = list(COUNTRY_DATA.keys())
primary_country = st.sidebar.selectbox(
    "Primary Country", country_list, index=country_list.index("India")
)

compare_country = None
if view_mode == "2. Side-by-Side Comparison (Stage 3)":
    compare_country = st.sidebar.selectbox(
        "Comparison Country", country_list, index=country_list.index("Brazil")
    )

st.sidebar.markdown("---")
st.sidebar.subheader("🛠️ What-If Policy & Civic Simulator")
st.sidebar.caption("Live demo on stage — test reforms on Primary Country:")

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

all_results = {}
for cname, rdata in COUNTRY_DATA.items():
    all_results[cname] = compute_26_strains(sim_raw if cname == primary_country else rdata)

base_res = compute_26_strains(COUNTRY_DATA[primary_country])
sim_res = all_results[primary_country]
any_sim = (discernment_boost + accountability_boost + judicial_relief + social_edu_boost) > 0

peer_grp = COUNTRY_DATA[primary_country]["peer_group"]
peer_nations = [c for c, d in COUNTRY_DATA.items() if d["peer_group"] == peer_grp]
peer_sorted = sorted(peer_nations, key=lambda c: all_results[c]["gov_score"], reverse=True)
peer_rank = peer_sorted.index(primary_country) + 1
peer_avg = round(float(np.mean([all_results[c]["gov_score"] for c in peer_nations])), 1)

st.title("🧭 Societal & Governance Watchtower (v3.4)")
st.markdown(
    "**State of the Country vs. State of the Nation** — *A glass-box, plain-English mirror of lived citizen dignity, "
    "curiosity without fear, and institutional accountability across 22 nations (including all 10 BRICS+ members).*"
)

if view_mode == "0. Citizen's 5-Mirror Report Card (Stage 1)":
    brics_tag = " · 🌐 **BRICS+ Member**" if COUNTRY_DATA[primary_country]["brics"] else ""
    st.subheader(f"🪞 Citizen's 5-Mirror Report Card: {primary_country}")
    st.caption(
        f"Peer Bracket: **{peer_grp}**{brics_tag} | "
        f"Population: **{COUNTRY_DATA[primary_country]['pop_millions']}M** | "
        f"Pluralism Index: **{COUNTRY_DATA[primary_country]['diversity_index']}/100**"
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Everyday Governance Score",
        f"{sim_res['gov_score']}/100",
        delta=f"{sim_res['gov_score'] - base_res['gov_score']:+.1f}" if any_sim else None,
        help="Simple average health (0-100) across all 24 actionable channels—no hidden regression weights.",
    )
    c2.metric(
        "Peer-Group Standing",
        f"#{peer_rank} of {len(peer_nations)}",
        delta=f"{sim_res['gov_score'] - peer_avg:+.1f} vs Peer Avg ({peer_avg})",
        help=f"Compares {primary_country} directly against its natural structural peers ({peer_grp}).",
    )
    c3.metric(
        "#1 Choke Point",
        sim_res["top_bottleneck"][0].split(". ", 1)[1],
        delta=f"{sim_res['top_bottleneck'][1]:.0f}% Strain",
        delta_color="inverse",
        help="Under Goldratt's Theory of Constraints, this single tightest choke point caps everyday progress.",
    )
    c4.metric(
        "Checks & Balances Health",
        f"{sim_res['checks_health']}/100",
        delta=checks_status(sim_res["checks_health"]),
        delta_color="normal" if sim_res["checks_health"] >= 75 else "inverse",
        help="Simple 0-100 average of press freedom, legislative scrutiny, election autonomy, anti-crony rules, and unifying discourse.",
    )

    sorted_mirrors = sorted(sim_res["mirrors"].items(), key=lambda x: x[1], reverse=True)
    best_mirror, best_m_score = sorted_mirrors[0]
    weakest_mirror, weak_m_score = sorted_mirrors[-1]

    st.info(
        f"🎙️ **Executive Summary for {primary_country}:**\n\n"
        f"• **Fair Peer Comparison:** Instead of comparing apples with oranges, {primary_country} is benchmarked against **{peer_grp}** "
        f"(where it ranks **#{peer_rank} of {len(peer_nations)}**, with a peer average of **{peer_avg}/100**).\n\n"
        f"• **Strongest Citizen Asset:** *{best_mirror}* (**{best_m_score:.0f}/100**) — where everyday life feels most supported.\n\n"
        f"• **Sharpest Citizen Pain Point:** *{weakest_mirror}* (**{weak_m_score:.0f}/100**) — secondary schemes will not make citizens feel in good hands until this choke point is relieved."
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
    nor_mirrors = all_results["Norway"]["mirrors"]
    for m_title, val in sim_res["mirrors"].items():
        short_label = m_title.split(" (")[0]
        chart_records.append({"Citizen Mirror": short_label, "Country": primary_country, "Health Score": val})
        if primary_country != "Norway":
            chart_records.append({"Citizen Mirror": short_label, "Country": "Norway (Reference)", "Health Score": nor_mirrors[m_title]})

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
        .properties(height=300, title=f"Citizen's 5-Mirror Health Profile: {primary_country} vs. Reference")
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

elif view_mode == "1. Single Country All 26 Channels (Stage 2)":
    st.subheader(f"🔍 All 26 Governance Channels & Choke Points: {primary_country}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Everyday Governance Score", f"{sim_res['gov_score']}/100")
    c2.metric("Peer-Group Standing", f"#{peer_rank} of {len(peer_nations)}", f"{sim_res['gov_score'] - peer_avg:+.1f} vs Peer Avg")
    c3.metric("#1 Choke Point", sim_res["top_bottleneck"][0].split(". ", 1)[1], f"{sim_res['top_bottleneck'][1]:.0f}% Strain", delta_color="inverse")
    c4.metric("Checks & Balances Health", f"{sim_res['checks_health']}/100", checks_status(sim_res["checks_health"]))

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

elif view_mode == "2. Side-by-Side Comparison (Stage 3)":
    res_a = sim_res
    res_b = all_results[compare_country]

    st.subheader(f"⚖️ Side-by-Side Comparison: {primary_country} vs. {compare_country}")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"### {primary_country}")
        st.write(f"**Everyday Governance:** {res_a['gov_score']}/100 | **Checks & Balances:** {res_a['checks_health']}/100")
        st.write(f"**#1 Choke Point:** {res_a['top_bottleneck'][0]} ({res_a['top_bottleneck'][1]}%)")
    with col_b:
        st.markdown(f"### {compare_country}")
        st.write(f"**Everyday Governance:** {res_b['gov_score']}/100 | **Checks & Balances:** {res_b['checks_health']}/100")
        st.write(f"**#1 Choke Point:** {res_b['top_bottleneck'][0]} ({res_b['top_bottleneck'][1]}%)")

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

elif view_mode == "3. 22-Nation & BRICS+ Peer Ranking (Stage 4)":
    st.subheader("🌍 22-Nation & Full BRICS+ Evaluation: Everyday Governance vs. Checks & Balances")
    filter_choice = st.radio(
        "Filter Country Group:",
        ["All 22 Nations", "All 10 BRICS+ Members Only", f"Same Peer Group as {primary_country} ({peer_grp})"],
        horizontal=True,
    )

    synth_rows = []
    for cname, rdata in COUNTRY_DATA.items():
        if filter_choice == "All 10 BRICS+ Members Only" and not rdata["brics"]:
            continue
        if filter_choice.startswith("Same Peer Group") and rdata["peer_group"] != peer_grp:
            continue
        res = all_results[cname]
        synth_rows.append({
            "Nation": cname,
            "BRICS+": "Yes" if rdata["brics"] else "—",
            "Peer Group": rdata["peer_group"],
            "Pop (M)": rdata["pop_millions"],
            "Pluralism": rdata["diversity_index"],
            "Everyday Governance": res["gov_score"],
            "Checks & Balances": res["checks_health"],
            "#1 Choke Point": res["top_bottleneck"][0].split(". ", 1)[1],
            "Max Strain (%)": res["top_bottleneck"][1],
        })

    synth_df = pd.DataFrame(synth_rows).sort_values(by="Everyday Governance", ascending=False).reset_index(drop=True)
    synth_df.insert(0, "Rank", synth_df.index + 1)
    st.dataframe(synth_df, use_container_width=True, hide_index=True)

    scatter_base = alt.Chart(synth_df).encode(
        x=alt.X("Everyday Governance:Q", scale=alt.Scale(domain=[15, 100]), title="Everyday Governance Score (0-100, Further Right = Better Delivery)"),
        y=alt.Y("Checks & Balances:Q", scale=alt.Scale(domain=[-2, 102]), title="Checks & Balances Health (0-100, Higher = Stronger Watchdogs)"),
        color="Peer Group:N",
        tooltip=["Nation", "BRICS+", "Peer Group", "Everyday Governance", "Checks & Balances", "#1 Choke Point"],
    )
    points = scatter_base.mark_circle(size=160)
    labels = scatter_base.mark_text(align="left", dx=8, dy=-4, fontSize=11).encode(text="Nation:N")
    st.altair_chart((points + labels).properties(height=480, title="Everyday Governance vs. Checks & Balances Health"), use_container_width=True)

else:
    st.subheader(f"🔬 Glass-Box Calculation & Source Audit (Colab Cell View): {primary_country}")
    st.info(
        "🎙️ **For Stage Q&A & Skeptical Critics:** Every single number in this Watchtower comes from a transparent 4-cell pipeline. "
        "Nothing is hidden behind a black-box regression or secret weights. You can even override any input below live on stage to test whether the #1 Choke Point changes."
    )

    st.markdown("### Cell 1 & Cell 2: Raw Input Data, Official Source Ledger & Linear 0–100 Scaling")
    audit_rows = []
    for ch_name, raw_key, src_cite, formula_txt in CHANNEL_META:
        raw_val = sim_raw[raw_key]
        strain_val = sim_res["channels"][ch_name]
        audit_rows.append({
            "Channel": ch_name,
            "Raw Value": raw_val,
            "Primary Data Source": src_cite,
            "Scaling Formula (0 to 100)": formula_txt,
            "Computed Strain (%)": strain_val,
            "Health (100 - Strain)": round(100.0 - strain_val, 1),
        })
    st.dataframe(pd.DataFrame(audit_rows), use_container_width=True, hide_index=True)

    st.markdown("### Cell 3: Exact Arithmetic Behind the 5 Citizen Mirrors")
    st.code(
        f"""# Exact Simple Averages for {primary_country} (Zero Hidden Weights):
Mirror 1 (Rights vs. Handouts)   = 100 - mean(Ch01={sim_res['channels']['01. Poverty & Deprivation Load']}, Ch03={sim_res['channels']['03. Education Quality Deficit']}, Ch04={sim_res['channels']['04. Public Social Spend Deficit']}, Ch07={sim_res['channels']['07. Rule of Law & Anti-Corruption Deficit']}) = {sim_res['mirrors']['1. Empowerment vs. Dependency (Rights vs. Handouts)']}
Mirror 2 (Curiosity / TU Delft)  = 100 - mean(Ch02={sim_res['channels']['02. Top-1% Wealth Concentration']}, Ch03={sim_res['channels']['03. Education Quality Deficit']}, Ch24={sim_res['channels']['24. State Asset & Crony Concentration']}, Ch25={sim_res['channels']['25. Second-Tier Leadership Depth Deficit']}) = {sim_res['mirrors']['2. Freedom to Follow Curiosity (TU Delft Opportunity)']}
Mirror 3 (Public Luxury)         = 100 - mean(Ch05={sim_res['channels']['05. Transit & Infrastructure Deficit']}, Ch06={sim_res['channels']['06. Daily Liveability Deficit']}, Ch20={sim_res['channels']['20. Ecological Peace Buffer Deficit']}) = {sim_res['mirrors']['3. Public Luxury, Private Sufficiency (Shared Commons)']}
Mirror 4 (Pluralism & Science)   = 100 - mean(Ch17={sim_res['channels']['17. Organic Societal Empathy Deficit']}, Ch19={sim_res['channels']['19. Citizen Leadership Discernment Deficit']}, Ch26={sim_res['channels']['26. Leadership Public Discourse Polarization']}) = {sim_res['mirrors']['4. Pluralism Without Dogma (Scientific Temper & Harmony)']}
Mirror 5 (City-to-Village)       = 100 - mean(Ch05={sim_res['channels']['05. Transit & Infrastructure Deficit']}, Ch06={sim_res['channels']['06. Daily Liveability Deficit']}, Ch08={sim_res['channels']['08. Judicial Docket Backlog']}) = {sim_res['mirrors']['5. City-to-Village Comfort (Local Courts & Infra)']}
""",
        language="python",
    )

    st.markdown("### Cell 4: Live 'Challenge the Number' Test (Answer Any Bureaucrat on Stage)")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        test_key = st.selectbox(
            "Pick any input a critic challenges:",
            [m[1] for m in CHANNEL_META if m[1] not in ("pop_millions", "diversity_index")],
            index=7,
        )
    with col_t2:
        override_val = st.number_input(
            f"Enter critic's preferred value for '{test_key}' (Current = {sim_raw[test_key]}):",
            value=float(sim_raw[test_key]),
        )
    test_dict = sim_raw.copy()
    test_dict[test_key] = override_val
    test_res = compute_26_strains(test_dict)
    st.success(
        f"**Result of Live Override:** Everyday Governance moves from **{sim_res['gov_score']}** → **{test_res['gov_score']}** | "
        f"#1 Choke Point becomes **{test_res['top_bottleneck'][0]} ({test_res['top_bottleneck'][1]}% Strain)**."
    )
