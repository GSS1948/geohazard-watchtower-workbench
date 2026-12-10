import streamlit as st
import pandas as pd
import numpy as np

# ==============================================================================
# SOCIETAL, GOVERNANCE & HUMAN FLOURISHING TOC WATCHTOWER (v3.0 — 26 CHANNELS)
# Applies Eliyahu Goldratt's Theory of Constraints (TOC) across 5 Subsystems:
#   I.   Material & Human Capital Foundation (6 Channels)
#   II.  Institutional & Judicial Valves (5 Channels)
#   III. Political Renewal & Demographic Architecture (4 Channels)
#   IV.  Cultural Cohesion & Civic Discernment (5 Channels)
#   V.   Executive Accountability & Public Discourse (6 Channels)
# ==============================================================================

try:
    st.set_page_config(
        page_title="Societal & Governance TOC Watchtower (26-Channel v3.0)",
        page_icon="🌍",
        layout="wide",
    )
except Exception:
    pass

# ------------------------------------------------------------------------------
# 1. BENCHMARK DATASET (18 NATIONS x 26 OBSERVABLE INDICATORS)
# ------------------------------------------------------------------------------
# Indicator conventions:
#   - Higher = BETTER (0-100): edu_mix, infra_transit, liveability, rule_of_law,
#     happy_family, organic_empathy, citizen_discernment, eco_buffer,
#     media_independence, legislative_quality, electoral_autonomy,
#     second_tier_depth, discourse_quality
#   - Higher = WORSE / HIGHER LOAD: poverty_rate (%), top1_wealth (%),
#     social_spend_gdp (% GDP - higher is better), judicial_backlog (0-100),
#     civil_unrest (0-100), police_overhead (0-100), military_gdp (% GDP),
#     ruling_tenure_yrs (yrs), dynastic_concentration (0-100),
#     pop_millions (M), diversity_index (0-100), firearms_per_100 (per 100),
#     crony_concentration (0-100)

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
        "state_rx": "Maintain sovereign wealth transparency, decentralized municipal autonomy, and high-trust public institutions.",
        "citizen_rx": "Sustain high civic participation, cross-party dialogue, and family-community balance.",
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
        "state_rx": "Protect world-leading public education equity and open legislative committee scrutiny.",
        "citizen_rx": "Preserve media-literacy habits, civic modesty, and strong neighborhood solidarity.",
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
        "state_rx": "Keep local municipal governance nimble and guard strict anti-corruption procurement norms.",
        "citizen_rx": "Continue high civic association membership and pragmatic consensus building.",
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
        "state_rx": "Preserve cantonal subsidiarity and rotating collegial executive leadership as a model for diverse federations.",
        "citizen_rx": "Maintain direct-democracy civic preparation and multilingual mutual respect.",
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
        "state_rx": "Gradually widen independent press space and parliamentary opposition scrutiny while keeping administrative integrity.",
        "citizen_rx": "Balance hyper-competitive work culture with family warmth and spontaneous community empathy.",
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
        "state_rx": "Break hereditary political dynasties, open cabinet selection to fresh talent, and strengthen investigative press access.",
        "citizen_rx": "Counter demographic loneliness by revitalizing neighborhood and intergenerational family bonds.",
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
        "state_rx": "Curb chaebol conglomerate concentration, stabilize executive-legislative gridlock, and ease youth housing/work stress.",
        "citizen_rx": "Dial down hyper-polarized political discourse and rebuild family formation support.",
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
        "state_rx": "Modernize digital bureaucracy and rail reliability while preserving federal coalition accountability.",
        "citizen_rx": "Strengthen civic integration across diverse communities and resist populist polarization.",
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
        "state_rx": "Clear Crown Court backlogs, tighten public-procurement transparency, and reinvest in regional transit/NHS.",
        "citizen_rx": "Reward substantive policy competence over tabloid sensationalism.",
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
        "state_rx": "Expand housing supply, reduce oligopolistic telecom/grocery concentration, and strengthen parliamentary committee independence.",
        "citizen_rx": "Sustain pluralistic neighborliness and demand measurable execution from leadership.",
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
        "state_rx": "De-escalate civilian firearm saturation, curb campaign-finance/lobbying capture, and restore legislative deliberation.",
        "citizen_rx": "Reject algorithmic outrage, support local community/family cohesion, and judge leaders on character over tribalism.",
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
        "state_rx": "Multiply judge-to-citizen ratios, restore open press briefings & parliamentary committee scrutiny, guard Election Commission autonomy, and curb crony asset concentration.",
        "citizen_rx": "Protect intergenerational family warmth & organic empathy while refusing sectarian rhetoric or dynastic loyalty at the ballot box.",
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
        "state_rx": "Open independent judicial checks, press transparency, and institutional feedback valves so policy errors self-correct without coercion.",
        "citizen_rx": "Rebuild spontaneous social trust and organic neighborly empathy beyond state-directed channels.",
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
        "state_rx": "Streamline judicial appeals, curb legislative pork-barrel patronage, and reduce extreme wealth concentration.",
        "citizen_rx": "Channel family warmth and civic energy into demanding clean local governance over ideological polarization.",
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
        "state_rx": "End state-capture procurement corruption, stabilize power/rail infrastructure, and protect judicial & press independence.",
        "citizen_rx": "Use democratic coalition accountability to reward competence and cross-community solidarity.",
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
        "state_rx": "Guard anti-corruption commission independence, curb political dynasty building, and invest in outer-island schools/health.",
        "citizen_rx": "Preserve high mutual-aid culture (gotong royong) while demanding meritocratic leadership.",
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
        "state_rx": "Create domestic high-skill youth employment so young talent stays rooted while preserving ecological stewardship.",
        "citizen_rx": "Maintain Gross National Happiness family cohesion, mindful speech, and community compassion.",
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
        "state_rx": "Restore independent courts, free press, parliamentary oversight, and redirect military/oligarchic rents into civilian health & life expectancy.",
        "citizen_rx": "Rebuild independent civic associations, family stability, and critical information literacy.",
    },
}

# ------------------------------------------------------------------------------
# 2. 26-CHANNEL TOC STRAIN & AUTOENCODER DECOUPLING ENGINE
# ------------------------------------------------------------------------------
def compute_26_channel_strain(
    raw: dict,
    backlog_cut_pct: float = 0.0,
    social_boost_gdp: float = 0.0,
    firearm_cut_pct: float = 0.0,
    discernment_boost: float = 0.0,
    cohesion_boost: float = 0.0,
    accountability_boost: float = 0.0,
) -> dict:
    """Computes normalized strain (0-100%) across all 26 channels + Autoencoder decoupling."""
    r = raw.copy()
    r["judicial_backlog"] = max(5.0, r["judicial_backlog"] * (1.0 - backlog_cut_pct / 100.0))
    r["social_spend_gdp"] = min(22.0, r["social_spend_gdp"] + social_boost_gdp)
    r["firearms_per_100"] = max(0.2, r["firearms_per_100"] * (1.0 - firearm_cut_pct / 100.0))
    r["citizen_discernment"] = min(98.0, r["citizen_discernment"] + discernment_boost)
    r["happy_family"] = min(98.0, r["happy_family"] + cohesion_boost * 0.7)
    r["organic_empathy"] = min(98.0, r["organic_empathy"] + cohesion_boost)

    # Subsystem V What-If boost (Media, Legislative, Electoral, Second-Tier, Discourse, Crony cut)
    r["media_independence"] = min(98.0, r["media_independence"] + accountability_boost)
    r["legislative_quality"] = min(98.0, r["legislative_quality"] + accountability_boost)
    r["electoral_autonomy"] = min(98.0, r["electoral_autonomy"] + accountability_boost * 0.8)
    r["second_tier_depth"] = min(98.0, r["second_tier_depth"] + accountability_boost * 0.8)
    r["discourse_quality"] = min(98.0, r["discourse_quality"] + accountability_boost)
    r["crony_concentration"] = max(10.0, r["crony_concentration"] - accountability_boost * 0.9)

    def clip100(val):
        return round(float(np.clip(val, 0.0, 100.0)), 1)

    channels = {
        # Subsystem I: Material & Human Capital Foundation (6)
        "01. Poverty & Deprivation Load": clip100((r["poverty_rate"] - 3.5) / (28.0 - 3.5) * 100),
        "02. Top-1% Wealth Concentration": clip100((r["top1_wealth"] - 20.0) / (42.0 - 20.0) * 100),
        "03. Education Quality Deficit": clip100((95.0 - r["edu_mix"]) / (95.0 - 55.0) * 100),
        "04. Public Social Spend Deficit": clip100((18.0 - r["social_spend_gdp"]) / (18.0 - 6.0) * 100),
        "05. Transit & Infrastructure Deficit": clip100((95.0 - r["infra_transit"]) / (95.0 - 50.0) * 100),
        "06. Daily Liveability Deficit": clip100((95.0 - r["liveability"]) / (95.0 - 50.0) * 100),

        # Subsystem II: Institutional & Judicial Valves (5)
        "07. Rule of Law & Anti-Corruption Deficit": clip100((95.0 - r["rule_of_law"]) / (95.0 - 35.0) * 100),
        "08. Judicial Docket Backlog": clip100((r["judicial_backlog"] - 10.0) / (85.0 - 10.0) * 100),
        "09. Civil Unrest & Street Friction": clip100((r["civil_unrest"] - 5.0) / (70.0 - 5.0) * 100),
        "10. Reactive Policing Overhead": clip100((r["police_overhead"] - 15.0) / (70.0 - 15.0) * 100),
        "11. Military Crowding-Out Load": clip100((r["military_gdp"] - 0.8) / (5.5 - 0.8) * 100),

        # Subsystem III: Political Renewal & Demographic Architecture (4)
        "12. Ruling Tenure Rigidity": clip100((r["ruling_tenure_yrs"] - 4.0) / (50.0 - 4.0) * 100),
        "13. Dynastic / Concentrated Power": clip100((r["dynastic_concentration"] - 12.0) / (80.0 - 12.0) * 100),
        "14. Population Scale Coordination Load": clip100(np.log10(max(1.0, r["pop_millions"])) / np.log10(1450.0) * 100),
        "15. Religious & Ethnic Pluralism Load": clip100(r["diversity_index"]),

        # Subsystem IV: Cultural Cohesion & Civic Discernment (5)
        "16. Happy Family Cohesion Deficit": clip100((90.0 - r["happy_family"]) / (90.0 - 62.0) * 100),
        "17. Organic Societal Empathy Deficit": clip100((90.0 - r["organic_empathy"]) / (90.0 - 58.0) * 100),
        "18. Civilian Firearm Saturation": clip100((r["firearms_per_100"] - 3.0) / (60.0 - 3.0) * 100),
        "19. Citizen Leadership Discernment Deficit": clip100((90.0 - r["citizen_discernment"]) / (90.0 - 50.0) * 100),
        "20. Ecological Peace Buffer Deficit": clip100((95.0 - r["eco_buffer"]) / (95.0 - 55.0) * 100),

        # Subsystem V: Executive Accountability & Public Discourse (6 NEW CHANNELS)
        "21. Media Independence & Press Access Deficit": clip100((95.0 - r["media_independence"]) / (95.0 - 15.0) * 100),
        "22. Parliamentary Deliberation Deficit": clip100((95.0 - r["legislative_quality"]) / (95.0 - 20.0) * 100),
        "23. Electoral & Regulatory Autonomy Deficit": clip100((95.0 - r["electoral_autonomy"]) / (95.0 - 15.0) * 100),
        "24. State Asset & Crony Concentration": clip100((r["crony_concentration"] - 14.0) / (80.0 - 14.0) * 100),
        "25. Second-Tier Leadership Depth Deficit": clip100((92.0 - r["second_tier_depth"]) / (92.0 - 35.0) * 100),
        "26. Leadership Public Discourse Polarization": clip100((92.0 - r["discourse_quality"]) / (92.0 - 30.0) * 100),
    }

    # Exclude structural boundary conditions (14 & 15) when ranking actionable policy bottlenecks
    actionable = {k: v for k, v in channels.items() if not k.startswith(("14.", "15."))}
    sorted_bn = sorted(actionable.items(), key=lambda x: x[1], reverse=True)
    mean_strain = round(float(np.mean(list(actionable.values()))), 1)
    flow_score = round(100.0 - mean_strain, 1)

    # Autoencoder Structural Decoupling Metric:
    # Measures divergence between formal institutional surface (Subsystems I-II)
    # and de facto executive accountability / discourse (Subsystem V)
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
    decoupling_anomaly = round(max(0.0, accountability_mean - formal_mean), 1)

    return {
        "channels": channels,
        "top_bottlenecks": sorted_bn[:5],
        "mean_strain": mean_strain,
        "flow_score": flow_score,
        "decoupling_anomaly": decoupling_anomaly,
        "raw": r,
    }


# ------------------------------------------------------------------------------
# 3. STREAMLIT UI & INTERACTIVE CONTROLS
# ------------------------------------------------------------------------------
st.title("🌍 Societal, Governance & Human Flourishing TOC Watchtower (v3.0)")
st.caption(
    "26-Channel Theory of Constraints (TOC) Engine • Incorporating Executive Accountability, "
    "Media Independence, Parliamentary Quality, Crony Concentration & Leadership Discourse"
)

with st.sidebar:
    st.header("🧭 Watchtower Navigation")
    view_mode = st.radio(
        "Select View",
        [
            "1. Country Diagnosis & Dual Prescription",
            "2. Side-by-Side Nation Comparison",
            "3. Global 18-Nation Synthesis & Meta-Mantra",
        ],
    )

    st.markdown("---")
    st.subheader("🎛️ What-If Policy & Civic Simulator")
    st.caption("Test Goldratt's TOC leverage on the primary country:")
    sim_backlog_cut = st.slider("Reduce Judicial Backlog (%)", 0, 80, 0, 5)
    sim_social_boost = st.slider("Increase Social Spend (+% GDP)", 0.0, 6.0, 0.0, 0.5)
    sim_firearm_cut = st.slider("Reduce Civilian Firearms (%)", 0, 80, 0, 5)
    sim_discernment = st.slider("Raise Voter Discernment (+pts)", 0, 25, 0, 1)
    sim_cohesion = st.slider("Raise Family & Empathy (+pts)", 0, 20, 0, 1)
    sim_accountability = st.slider(
        "Strengthen Press, Parliament & Discourse (+pts)", 0, 30, 0, 2
    )

# ------------------------------------------------------------------------------
# VIEW 1: SINGLE COUNTRY DIAGNOSIS & DUAL PRESCRIPTION
# ------------------------------------------------------------------------------
if view_mode == "1. Country Diagnosis & Dual Prescription":
    c_list = list(COUNTRY_DATA.keys())
    default_idx = c_list.index("India") if "India" in c_list else 0
    selected_country = st.selectbox("Select Nation to Diagnose", c_list, index=default_idx)

    raw = COUNTRY_DATA[selected_country]
    base_res = compute_26_channel_strain(raw)
    sim_res = compute_26_channel_strain(
        raw,
        backlog_cut_pct=sim_backlog_cut,
        social_boost_gdp=sim_social_boost,
        firearm_cut_pct=sim_firearm_cut,
        discernment_boost=sim_discernment,
        cohesion_boost=sim_cohesion,
        accountability_boost=sim_accountability,
    )

    st.markdown(f"### {selected_country} — *{raw['archetype']}*")

    m1, m2, m3, m4 = st.columns(4)
    delta_flow = round(sim_res["flow_score"] - base_res["flow_score"], 1)
    m1.metric(
        "Systemic TOC Flow Score",
        f"{sim_res['flow_score']} / 100",
        delta=f"{delta_flow:+.1f} pts" if delta_flow != 0 else None,
    )
    m2.metric(
        "#1 Governing Constraint",
        sim_res["top_bottlenecks"][0][0].split(". ", 1)[1],
        f"{sim_res['top_bottlenecks'][0][1]}% strain",
        delta_color="inverse",
    )
    m3.metric(
        "Autoencoder De-Facto Drift",
        f"{sim_res['decoupling_anomaly']} pts",
        help="Measures divergence between formal infrastructure/rules and de facto press, legislative & discourse accountability.",
    )
    m4.metric(
        "Scale & Pluralism Load",
        f"{raw['pop_millions']}M · Div {raw['diversity_index']}/100",
    )

    st.markdown("#### Top 5 Active Systemic Bottlenecks (Governing Constraints)")
    bn_df = pd.DataFrame(
        sim_res["top_bottlenecks"], columns=["Channel", "Normalized Strain (%)"]
    )
    st.dataframe(bn_df, use_container_width=True, hide_index=True)

    col_state, col_cit = st.columns(2)
    with col_state:
        st.info(f"**🏛️ Institutional & State Practice:**\n\n{raw['state_rx']}")
    with col_cit:
        st.success(f"**🧭 Citizen & Civic Practice:**\n\n{raw['citizen_rx']}")

    with st.expander("🔍 Drill Down: All 26 Governance, Accountability & Societal Channels", expanded=True):
        all_df = pd.DataFrame(
            [
                {
                    "Channel": k,
                    "Baseline Strain (%)": base_res["channels"][k],
                    "Simulated Strain (%)": sim_res["channels"][k],
                    "Status": (
                        "🔴 Critical Bottleneck"
                        if sim_res["channels"][k] >= 70
                        else ("🟡 Elevated Friction" if sim_res["channels"][k] >= 40 else "🟢 Healthy Flow")
                    ),
                }
                for k in sim_res["channels"]
            ]
        )
        st.dataframe(all_df, use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# VIEW 2: SIDE-BY-SIDE NATION COMPARISON
# ------------------------------------------------------------------------------
elif view_mode == "2. Side-by-Side Nation Comparison":
    c_list = list(COUNTRY_DATA.keys())
    col_a, col_b = st.columns(2)
    with col_a:
        country_a = st.selectbox("Nation A", c_list, index=c_list.index("India"))
    with col_b:
        country_b = st.selectbox("Nation B", c_list, index=c_list.index("China"))

    res_a = compute_26_channel_strain(COUNTRY_DATA[country_a])
    res_b = compute_26_channel_strain(COUNTRY_DATA[country_b])

    s1, s2, s3 = st.columns(3)
    s1.metric(f"{country_a} Flow Score", f"{res_a['flow_score']} / 100", f"Drift: {res_a['decoupling_anomaly']} pts")
    s2.metric(f"{country_b} Flow Score", f"{res_b['flow_score']} / 100", f"Drift: {res_b['decoupling_anomaly']} pts")
    s3.metric(
        "Primary Bottleneck Contrast",
        f"{country_a}: {res_a['top_bottlenecks'][0][0].split('. ', 1)[1]}",
        f"{country_b}: {res_b['top_bottlenecks'][0][0].split('. ', 1)[1]}",
    )

    comp_rows = []
    for k in res_a["channels"]:
        va = res_a["channels"][k]
        vb = res_b["channels"][k]
        comp_rows.append(
            {
                "26-Channel Dimension": k,
                f"{country_a} Strain (%)": va,
                f"{country_b} Strain (%)": vb,
                "Gap (A - B)": round(va - vb, 1),
            }
        )
    st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

# ------------------------------------------------------------------------------
# VIEW 3: GLOBAL 18-NATION SYNTHESIS & META-MANTRA
# ------------------------------------------------------------------------------
else:
    st.markdown("### 🌐 Global 18-Nation 26-Channel TOC Synthesis")
    rows = []
    for cname, rdata in COUNTRY_DATA.items():
        res = compute_26_channel_strain(rdata)
        rows.append(
            {
                "Nation": cname,
                "Structural Archetype": rdata["archetype"],
                "TOC Flow Score": res["flow_score"],
                "De-Facto Drift": res["decoupling_anomaly"],
                "#1 Governing Bottleneck": res["top_bottlenecks"][0][0].split(". ", 1)[1],
                "Press Indep.": rdata["media_independence"],
                "Parliament Qual.": rdata["legislative_quality"],
                "Discourse Qual.": rdata["discourse_quality"],
                "Family & Empathy": round((rdata["happy_family"] + rdata["organic_empathy"]) / 2, 1),
            }
        )
    synth_df = pd.DataFrame(rows).sort_values(by="TOC Flow Score", ascending=False)
    st.dataframe(synth_df, use_container_width=True, hide_index=True)

    st.markdown(
        """
        ---
        ### 📜 The Meta-Mantra: Why One Template Cannot Fit All Nations
        1. **De Jure Constitutions Need De Facto Valves:** Written laws alone do not prevent centralization drift. Open press conferences, parliamentary committee scrutiny, independent election bodies, and unifying leadership discourse are the real-time feedback valves that keep democracies self-correcting.
        2. **Architecture Must Match Scale & Pluralism:** Compact states (Norway, Finland) thrive on centralized consensus; mega-scale pluralistic democracies (India, USA) survive only through **subsidiarity, fast local courts, and decentralized power**.
        3. **Organic Empathy & Happy Families Outperform Cold Welfare:** Intergenerational family warmth and neighborly mutual aid absorb shocks that state bureaucracy alone cannot heal—provided citizens also practice **voter discernment** over dynastic or sectarian loyalty.
        """
    )
