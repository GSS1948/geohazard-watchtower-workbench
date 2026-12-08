import streamlit as st
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Societal & Governance TOC Watchtower v2.0",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .alert-red { background-color: #fee2e2; border-left: 6px solid #dc2626; padding: 16px; border-radius: 6px; color: #7f1d1d; margin-bottom: 16px; }
    .alert-amber { background-color: #fef3c7; border-left: 6px solid #d97706; padding: 16px; border-radius: 6px; color: #78350f; margin-bottom: 16px; }
    .alert-green { background-color: #dcfce7; border-left: 6px solid #16a34a; padding: 16px; border-radius: 6px; color: #14532d; margin-bottom: 16px; }
    .rx-state { background-color: #eff6ff; border-left: 6px solid #2563eb; padding: 16px; border-radius: 6px; color: #1e3a8a; margin-bottom: 14px; }
    .rx-citizen { background-color: #f0fdf4; border-left: 6px solid #059669; padding: 16px; border-radius: 6px; color: #064e3b; margin-bottom: 14px; }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. BENCHMARKED 18-COUNTRY x 20-CHANNEL DATASET (STRUCTURAL + SOCIAL FABRIC)
# Channels 1-14: Institutional, Economic & Rule-of-Law Flow
# Channels 15-20: Demographic Scale, Pluralism, Happy Family, Organic Empathy,
#                 Civilian Firearms & Citizen Leadership Discernment
# -----------------------------------------------------------------------------
COUNTRY_DATA = {
    "Norway": {
        "region": "Nordic / Europe",
        "archetype": "Archetype I: High-Trust Compact Democracy",
        "context": "Compact, high-trust democracy; sovereign wealth reinvested into universal health, education, and clean transit.",
        "poverty_pct": 4.2, "top1_wealth_pct": 21.5, "edu_quality_idx": 91.0,
        "social_spend_gdp": 18.4, "infra_transit_idx": 89.0, "liveability_idx": 95.5,
        "rule_of_law_idx": 93.0, "court_backlog_idx": 12.0, "civil_unrest_idx": 8.0,
        "police_per_100k": 185, "military_gdp_pct": 1.7, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 8.0, "civic_peace_idx": 91.0,
        "pop_millions": 5.5, "diversity_idx": 24.0, "happy_family_idx": 84.0,
        "empathy_idx": 82.0, "firearms_per_100": 28.8, "voter_discernment_idx": 89.0
    },
    "Finland": {
        "region": "Nordic / Europe",
        "archetype": "Archetype I: High-Trust Compact Democracy",
        "context": "World-leading public education equity, low corruption, and strong institutional trust.",
        "poverty_pct": 4.8, "top1_wealth_pct": 22.0, "edu_quality_idx": 94.0,
        "social_spend_gdp": 17.9, "infra_transit_idx": 88.5, "liveability_idx": 94.8,
        "rule_of_law_idx": 92.5, "court_backlog_idx": 14.0, "civil_unrest_idx": 9.0,
        "police_per_100k": 137, "military_gdp_pct": 2.4, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 9.0, "civic_peace_idx": 90.5,
        "pop_millions": 5.6, "diversity_idx": 18.0, "happy_family_idx": 83.0,
        "empathy_idx": 79.0, "firearms_per_100": 32.4, "voter_discernment_idx": 90.0
    },
    "Germany": {
        "region": "Western Europe",
        "archetype": "Archetype I-B: Mature Constitutional Industrial Democracy",
        "context": "Post-war constitutional republic built on dual vocational/university education, strong courts, and rail transit.",
        "poverty_pct": 7.5, "top1_wealth_pct": 27.5, "edu_quality_idx": 87.0,
        "social_spend_gdp": 16.5, "infra_transit_idx": 84.0, "liveability_idx": 91.5,
        "rule_of_law_idx": 86.0, "court_backlog_idx": 24.0, "civil_unrest_idx": 19.0,
        "police_per_100k": 310, "military_gdp_pct": 1.6, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 12.0, "civic_peace_idx": 86.0,
        "pop_millions": 84.0, "diversity_idx": 32.0, "happy_family_idx": 77.0,
        "empathy_idx": 76.0, "firearms_per_100": 19.6, "voter_discernment_idx": 84.0
    },
    "Singapore": {
        "region": "Southeast Asia",
        "archetype": "Archetype I-C: High-Efficiency Pluralistic City-State",
        "context": "City-state benchmark for clean rule of law, mass transit, strict firearm control, and meritocratic administration.",
        "poverty_pct": 3.5, "top1_wealth_pct": 29.0, "edu_quality_idx": 95.0,
        "social_spend_gdp": 11.8, "infra_transit_idx": 96.0, "liveability_idx": 93.0,
        "rule_of_law_idx": 90.0, "court_backlog_idx": 10.0, "civil_unrest_idx": 6.0,
        "police_per_100k": 180, "military_gdp_pct": 2.7, "regime_tenure_yrs": 60,
        "dynastic_auto_idx": 48.0, "civic_peace_idx": 89.0,
        "pop_millions": 6.0, "diversity_idx": 64.0, "happy_family_idx": 79.0,
        "empathy_idx": 74.0, "firearms_per_100": 0.3, "voter_discernment_idx": 83.0
    },
    "Australia": {
        "region": "Oceania",
        "archetype": "Archetype I-B: Mature Constitutional Industrial Democracy",
        "context": "High liveability, strong rule of law, strict post-1996 firearm reform, and high civic giving.",
        "poverty_pct": 6.8, "top1_wealth_pct": 24.5, "edu_quality_idx": 89.0,
        "social_spend_gdp": 15.6, "infra_transit_idx": 83.0, "liveability_idx": 93.5,
        "rule_of_law_idx": 85.0, "court_backlog_idx": 21.0, "civil_unrest_idx": 14.0,
        "police_per_100k": 255, "military_gdp_pct": 2.0, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 11.0, "civic_peace_idx": 87.5,
        "pop_millions": 27.0, "diversity_idx": 45.0, "happy_family_idx": 80.0,
        "empathy_idx": 85.0, "firearms_per_100": 14.5, "voter_discernment_idx": 82.0
    },
    "Canada": {
        "region": "North America",
        "archetype": "Archetype I-B: Mature Constitutional Industrial Democracy",
        "context": "High educational attainment, multicultural pluralism, and strong organic altruism; housing/healthcare wait-times are secondary drags.",
        "poverty_pct": 7.4, "top1_wealth_pct": 25.0, "edu_quality_idx": 90.0,
        "social_spend_gdp": 16.8, "infra_transit_idx": 81.5, "liveability_idx": 92.8,
        "rule_of_law_idx": 84.5, "court_backlog_idx": 26.0, "civil_unrest_idx": 16.0,
        "police_per_100k": 188, "military_gdp_pct": 1.3, "regime_tenure_yrs": 9,
        "dynastic_auto_idx": 15.0, "civic_peace_idx": 88.5,
        "pop_millions": 41.0, "diversity_idx": 58.0, "happy_family_idx": 79.0,
        "empathy_idx": 84.0, "firearms_per_100": 34.7, "voter_discernment_idx": 81.0
    },
    "South Korea": {
        "region": "East Asia",
        "archetype": "Archetype I-B: Mature Constitutional Industrial Democracy",
        "context": "Rapid post-war rise via elite education, high-speed rail, and near-zero firearm circulation; family/demographic pressure persists.",
        "poverty_pct": 8.2, "top1_wealth_pct": 26.0, "edu_quality_idx": 93.0,
        "social_spend_gdp": 14.2, "infra_transit_idx": 92.0, "liveability_idx": 89.5,
        "rule_of_law_idx": 78.0, "court_backlog_idx": 25.0, "civil_unrest_idx": 22.0,
        "police_per_100k": 245, "military_gdp_pct": 2.8, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 22.0, "civic_peace_idx": 81.0,
        "pop_millions": 51.7, "diversity_idx": 12.0, "happy_family_idx": 67.0,
        "empathy_idx": 71.0, "firearms_per_100": 0.2, "voter_discernment_idx": 79.0
    },
    "USA": {
        "region": "North America",
        "archetype": "Archetype II: Mega-Scale Pluralistic Democracy",
        "context": "Unmatched research universities and innovation, but strained by top-1% wealth concentration, civilian firearm saturation, and polarized discernment.",
        "poverty_pct": 11.5, "top1_wealth_pct": 34.8, "edu_quality_idx": 85.0,
        "social_spend_gdp": 14.5, "infra_transit_idx": 78.0, "liveability_idx": 86.5,
        "rule_of_law_idx": 76.0, "court_backlog_idx": 34.0, "civil_unrest_idx": 38.0,
        "police_per_100k": 240, "military_gdp_pct": 3.4, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 24.0, "civic_peace_idx": 72.0,
        "pop_millions": 340.0, "diversity_idx": 68.0, "happy_family_idx": 71.0,
        "empathy_idx": 81.0, "firearms_per_100": 120.5, "voter_discernment_idx": 66.0
    },
    "Bhutan": {
        "region": "South Asia / Himalayas",
        "archetype": "Archetype I-D: Ecological & Cultural Cohesion Model",
        "context": "Gross National Happiness ethos with high family/community warmth and ecological peace, constrained by small-economy scale.",
        "poverty_pct": 12.4, "top1_wealth_pct": 24.0, "edu_quality_idx": 66.0,
        "social_spend_gdp": 12.5, "infra_transit_idx": 62.0, "liveability_idx": 74.0,
        "rule_of_law_idx": 71.0, "court_backlog_idx": 22.0, "civil_unrest_idx": 9.0,
        "police_per_100k": 210, "military_gdp_pct": 1.1, "regime_tenure_yrs": 2,
        "dynastic_auto_idx": 35.0, "civic_peace_idx": 88.0,
        "pop_millions": 0.8, "diversity_idx": 48.0, "happy_family_idx": 86.0,
        "empathy_idx": 83.0, "firearms_per_100": 0.8, "voter_discernment_idx": 72.0
    },
    "Vietnam": {
        "region": "Southeast Asia",
        "archetype": "Archetype III: High-Speed Developmental State",
        "context": "Strong family cohesion, rapid education/poverty gains, and low firearm crime; single-party governance and court autonomy remain constraints.",
        "poverty_pct": 9.8, "top1_wealth_pct": 27.0, "edu_quality_idx": 76.0,
        "social_spend_gdp": 10.4, "infra_transit_idx": 68.0, "liveability_idx": 73.5,
        "rule_of_law_idx": 54.0, "court_backlog_idx": 42.0, "civil_unrest_idx": 18.0,
        "police_per_100k": 340, "military_gdp_pct": 2.2, "regime_tenure_yrs": 50,
        "dynastic_auto_idx": 68.0, "civic_peace_idx": 78.0,
        "pop_millions": 100.0, "diversity_idx": 28.0, "happy_family_idx": 81.0,
        "empathy_idx": 73.0, "firearms_per_100": 1.6, "voter_discernment_idx": 61.0
    },
    "China": {
        "region": "East Asia",
        "archetype": "Archetype III: High-Speed Developmental State",
        "context": "Mega-scale infrastructure/transit execution and strict gun control, constrained by indefinite single-party rule and limited civic feedback loops.",
        "poverty_pct": 6.5, "top1_wealth_pct": 31.5, "edu_quality_idx": 83.0,
        "social_spend_gdp": 10.8, "infra_transit_idx": 89.0, "liveability_idx": 78.5,
        "rule_of_law_idx": 50.0, "court_backlog_idx": 38.0, "civil_unrest_idx": 26.0,
        "police_per_100k": 310, "military_gdp_pct": 1.7, "regime_tenure_yrs": 76,
        "dynastic_auto_idx": 82.0, "civic_peace_idx": 68.0,
        "pop_millions": 1410.0, "diversity_idx": 22.0, "happy_family_idx": 76.0,
        "empathy_idx": 64.0, "firearms_per_100": 3.6, "voter_discernment_idx": 55.0
    },
    "India": {
        "region": "South Asia",
        "archetype": "Archetype II: Mega-Scale Pluralistic Democracy",
        "context": "1.45B civilizational democracy with strong family bonds and organic empathy, bottlenecked by judicial backlog, low social spend % GDP, and inequality.",
        "poverty_pct": 16.4, "top1_wealth_pct": 40.1, "edu_quality_idx": 65.0,
        "social_spend_gdp": 7.8, "infra_transit_idx": 67.0, "liveability_idx": 66.5,
        "rule_of_law_idx": 53.0, "court_backlog_idx": 86.0, "civil_unrest_idx": 48.0,
        "police_per_100k": 152, "military_gdp_pct": 2.4, "regime_tenure_yrs": 11,
        "dynastic_auto_idx": 34.0, "civic_peace_idx": 64.0,
        "pop_millions": 1450.0, "diversity_idx": 88.0, "happy_family_idx": 82.0,
        "empathy_idx": 78.0, "firearms_per_100": 5.3, "voter_discernment_idx": 62.0
    },
    "Albania": {
        "region": "Balkans / Europe",
        "archetype": "Archetype IV: Transitional & Institutional Reform State",
        "context": "Strong family solidarity and European integration momentum; judicial vetting backlog, corruption perception, and youth emigration are core constraints.",
        "poverty_pct": 14.5, "top1_wealth_pct": 26.5, "edu_quality_idx": 71.0,
        "social_spend_gdp": 9.2, "infra_transit_idx": 63.0, "liveability_idx": 72.0,
        "rule_of_law_idx": 51.0, "court_backlog_idx": 64.0, "civil_unrest_idx": 29.0,
        "police_per_100k": 355, "military_gdp_pct": 1.8, "regime_tenure_yrs": 12,
        "dynastic_auto_idx": 38.0, "civic_peace_idx": 75.0,
        "pop_millions": 2.8, "diversity_idx": 26.0, "happy_family_idx": 78.0,
        "empathy_idx": 70.0, "firearms_per_100": 12.0, "voter_discernment_idx": 64.0
    },
    "Morocco": {
        "region": "North Africa",
        "archetype": "Archetype III: High-Speed Developmental State",
        "context": "Strong family cohesion and flagship rail/renewable projects; rural education gaps and concentrated executive authority limit grassroots throughput.",
        "poverty_pct": 15.2, "top1_wealth_pct": 33.0, "edu_quality_idx": 61.0,
        "social_spend_gdp": 10.6, "infra_transit_idx": 69.0, "liveability_idx": 68.0,
        "rule_of_law_idx": 52.0, "court_backlog_idx": 54.0, "civil_unrest_idx": 31.0,
        "police_per_100k": 240, "military_gdp_pct": 3.9, "regime_tenure_yrs": 26,
        "dynastic_auto_idx": 64.0, "civic_peace_idx": 71.0,
        "pop_millions": 38.0, "diversity_idx": 44.0, "happy_family_idx": 79.0,
        "empathy_idx": 72.0, "firearms_per_100": 4.8, "voter_discernment_idx": 58.0
    },
    "Turkey": {
        "region": "Eurasia",
        "archetype": "Archetype IV: Transitional & Institutional Reform State",
        "context": "Strong family networks and industrial capacity, strained by prolonged executive centralization, judicial erosion, and high polarization.",
        "poverty_pct": 13.8, "top1_wealth_pct": 37.0, "edu_quality_idx": 74.0,
        "social_spend_gdp": 10.1, "infra_transit_idx": 75.0, "liveability_idx": 73.0,
        "rule_of_law_idx": 43.0, "court_backlog_idx": 68.0, "civil_unrest_idx": 52.0,
        "police_per_100k": 385, "military_gdp_pct": 2.6, "regime_tenure_yrs": 22,
        "dynastic_auto_idx": 62.0, "civic_peace_idx": 56.0,
        "pop_millions": 86.0, "diversity_idx": 46.0, "happy_family_idx": 75.0,
        "empathy_idx": 68.0, "firearms_per_100": 16.5, "voter_discernment_idx": 63.0
    },
    "South Africa": {
        "region": "Sub-Saharan Africa",
        "archetype": "Archetype II: Mega-Scale Pluralistic Democracy",
        "context": "Vibrant constitutional judiciary and pluralism, severely bottlenecked by extreme inequality, unemployment, firearm crime, and civil unrest.",
        "poverty_pct": 28.5, "top1_wealth_pct": 43.5, "edu_quality_idx": 62.0,
        "social_spend_gdp": 13.8, "infra_transit_idx": 58.0, "liveability_idx": 64.0,
        "rule_of_law_idx": 57.0, "court_backlog_idx": 58.0, "civil_unrest_idx": 68.0,
        "police_per_100k": 310, "military_gdp_pct": 0.8, "regime_tenure_yrs": 31,
        "dynastic_auto_idx": 32.0, "civic_peace_idx": 58.0,
        "pop_millions": 63.0, "diversity_idx": 84.0, "happy_family_idx": 66.0,
        "empathy_idx": 74.0, "firearms_per_100": 9.7, "voter_discernment_idx": 65.0
    },
    "Egypt": {
        "region": "North Africa / Middle East",
        "archetype": "Archetype IV: Transitional & Institutional Reform State",
        "context": "High family solidarity and infrastructure investment contrasted with poverty pressure, heavy policing overhead, and concentrated governance.",
        "poverty_pct": 29.7, "top1_wealth_pct": 36.5, "edu_quality_idx": 59.0,
        "social_spend_gdp": 7.4, "infra_transit_idx": 64.0, "liveability_idx": 62.0,
        "rule_of_law_idx": 38.0, "court_backlog_idx": 72.0, "civil_unrest_idx": 55.0,
        "police_per_100k": 450, "military_gdp_pct": 1.2, "regime_tenure_yrs": 12,
        "dynastic_auto_idx": 76.0, "civic_peace_idx": 55.0,
        "pop_millions": 114.0, "diversity_idx": 30.0, "happy_family_idx": 76.0,
        "empathy_idx": 69.0, "firearms_per_100": 4.1, "voter_discernment_idx": 54.0
    },
    "Pakistan": {
        "region": "South Asia",
        "archetype": "Archetype IV: Transitional & Institutional Reform State",
        "context": "Strong extended-family solidarity, severely choked by multidimensional poverty, dynastic political cycles, firearm circulation, and low education spend.",
        "poverty_pct": 39.4, "top1_wealth_pct": 35.0, "edu_quality_idx": 48.0,
        "social_spend_gdp": 5.2, "infra_transit_idx": 51.0, "liveability_idx": 52.0,
        "rule_of_law_idx": 39.0, "court_backlog_idx": 84.0, "civil_unrest_idx": 74.0,
        "police_per_100k": 230, "military_gdp_pct": 3.6, "regime_tenure_yrs": 16,
        "dynastic_auto_idx": 72.0, "civic_peace_idx": 46.0,
        "pop_millions": 245.0, "diversity_idx": 74.0, "happy_family_idx": 75.0,
        "empathy_idx": 71.0, "firearms_per_100": 22.3, "voter_discernment_idx": 51.0
    }
}

# -----------------------------------------------------------------------------
# 3. 20-CHANNEL TOC EVALUATION & COUNTRY-SPECIFIC PRESCRIPTION ENGINE
# -----------------------------------------------------------------------------
def norm_high(val, low_ok, high_crit):
    if high_crit <= low_ok:
        return 0.0
    return float(np.clip((val - low_ok) / (high_crit - low_ok) * 100.0, 0.0, 100.0))

def norm_low(val, crit_low, target_ok):
    if target_ok <= crit_low:
        return 0.0
    return float(np.clip((target_ok - val) / (target_ok - crit_low) * 100.0, 0.0, 100.0))

def evaluate_country_toc(metrics: dict) -> pd.DataFrame:
    # Note: Population Scale & Diversity are structural complexity amplifiers (not "flaws"),
    # measured here as Governance Coordination Load (higher scale/diversity = requires more decentralization).
    channels = [
        ("1. Poverty & Deprivation Rate (%)", f"{metrics['poverty_pct']:.1f}%",
         norm_high(metrics["poverty_pct"], 5.0, 38.0),
         "Raise baseline nutrition, preventive health, and skill-linked income floors."),
        ("2. Top 1% Wealth Concentration (%)", f"{metrics['top1_wealth_pct']:.1f}%",
         norm_high(metrics["top1_wealth_pct"], 22.0, 42.0),
         "Dismantle rent-seeking monopolies and broaden asset ownership so wealth circulates."),
        ("3. Education Standards & Tier Mix", f"{metrics['edu_quality_idx']:.0f}/100",
         norm_low(metrics["edu_quality_idx"], 48.0, 92.0),
         "Pair universal foundational literacy with vocational & research university excellence."),
        ("4. Social Spend (Health+Edu+Transit % GDP)", f"{metrics['social_spend_gdp']:.1f}%",
         norm_low(metrics["social_spend_gdp"], 5.5, 17.5),
         "Ring-fence public investment in primary healthcare, public schools, and mass transit."),
        ("5. Public Infrastructure & Mass Transit", f"{metrics['infra_transit_idx']:.0f}/100",
         norm_low(metrics["infra_transit_idx"], 50.0, 92.0),
         "Build reliable rail, urban mass transit, and clean utility grids to reduce daily friction."),
        ("6. Citizen Liveability & Well-Being", f"{metrics['liveability_idx']:.0f}/100",
         norm_low(metrics["liveability_idx"], 52.0, 94.0),
         "Prioritize clean air, affordable housing, and green civic spaces."),
        ("7. Rule of Law & Anti-Corruption", f"{metrics['rule_of_law_idx']:.0f}/100",
         norm_low(metrics["rule_of_law_idx"], 38.0, 90.0),
         "Enforce transparent digital procurement and independent anti-corruption watchdogs."),
        ("8. Judicial Backlog & Case Stagnation", f"{metrics['court_backlog_idx']:.0f}/100",
         norm_high(metrics["court_backlog_idx"], 12.0, 82.0),
         "Multiply judge-to-population ratios, digitize dockets, and enforce strict case timelines."),
        ("9. Civil Unrest, Riots & Casualties", f"{metrics['civil_unrest_idx']:.0f}/100",
         norm_high(metrics["civil_unrest_idx"], 8.0, 72.0),
         "Create local grievance-redressal valves before economic/identity stress spills onto streets."),
        ("10. Police-to-Population Overhead", f"{metrics['police_per_100k']}/100k",
         norm_high(metrics["police_per_100k"], 180.0, 440.0),
         "Transition from heavy reactive policing to community trust and civic self-regulation."),
        ("11. Armed Forces Spend (% of GDP)", f"{metrics['military_gdp_pct']:.1f}%",
         norm_high(metrics["military_gdp_pct"], 1.3, 3.8),
         "Use regional diplomacy to keep defense spending from crowding out human capital."),
        ("12. Ruling Party / Leader Tenure (Yrs)", f"{metrics['regime_tenure_yrs']} yrs",
         norm_high(metrics["regime_tenure_yrs"], 6.0, 45.0),
         "Protect institutional term renewal and independent checks to avoid policy sclerosis."),
        ("13. Dynastic vs. Pluralistic Governance", f"{metrics['dynastic_auto_idx']:.0f}/100",
         norm_high(metrics["dynastic_auto_idx"], 12.0, 80.0),
         "Replace dynastic/centralized patronage with meritocratic local self-government."),
        ("14. Ecological & Civic Peace Buffer", f"{metrics['civic_peace_idx']:.0f}/100",
         norm_low(metrics["civic_peace_idx"], 46.0, 90.0),
         "Safeguard ecological reserves and social cohesion as long-term national insurance."),
        ("15. Population Scale Coordination Load", f"{metrics['pop_millions']:.1f}M",
         norm_high(np.log10(max(metrics["pop_millions"], 1.0)), 0.7, 3.15),
         "Decentralize fiscal & administrative power to states/municipalities—supertankers fail under hyper-centralization."),
        ("16. Religious & Ethnic Pluralism Load", f"{metrics['diversity_idx']:.0f}/100",
         norm_high(metrics["diversity_idx"], 20.0, 88.0),
         "Practice active constitutional pluralism and cross-community dialogue so diversity remains a strength, not a fault line."),
        ("17. Happy Family & Household Cohesion", f"{metrics['happy_family_idx']:.0f}/100",
         norm_low(metrics["happy_family_idx"], 62.0, 88.0),
         "Support intergenerational family care, work-family balance, and community belonging alongside economic growth."),
        ("18. Organic Societal Empathy & Mutual Aid", f"{metrics['empathy_idx']:.0f}/100",
         norm_low(metrics["empathy_idx"], 60.0, 88.0),
         "Cultivate neighborhood mutual aid, volunteering, and civic compassion—not cold state bureaucracy alone."),
        ("19. Civilian Firearm Circulation (/100 pop)", f"{metrics['firearms_per_100']:.1f}",
         norm_high(metrics["firearms_per_100"], 3.0, 60.0),
         "Enforce licensing, background checks, and disarm civilian lethality so disputes do not turn fatal."),
        ("20. Citizen Leadership Discernment", f"{metrics['voter_discernment_idx']:.0f}/100",
         norm_low(metrics["voter_discernment_idx"], 50.0, 90.0),
         "Educate citizens to judge leaders by integrity, competence, and policy record—rejecting dynastic or sectarian appeals.")
    ]

    df = pd.DataFrame(channels, columns=["Channel", "Observed", "Strain_Pct", "TOC_Lever"])
    df["Strain_Pct"] = df["Strain_Pct"].round(1)
    total = df["Strain_Pct"].sum()
    df["Share_Pct"] = np.where(total > 0, (df["Strain_Pct"] / total * 100.0).round(1), 0.0)
    df = df.sort_values(by=["Strain_Pct", "Share_Pct"], ascending=False).reset_index(drop=True)
    return df

def generate_tailored_prescription(country: str, m: dict, ranked_df: pd.DataFrame):
    top_3 = ranked_df.head(3)["Channel"].tolist()
    top_levers = ranked_df.head(3)["TOC_Lever"].tolist()

    # Tailor State Practice based on Archetype + Scale + Diversity
    if m["pop_millions"] >= 200 or m["diversity_idx"] >= 65:
        scale_note = (
            f"Because <strong>{country}</strong> operates at massive demographic scale ({m['pop_millions']:.0f}M) "
            f"and/or deep religious-ethnic pluralism (Diversity {m['diversity_idx']:.0f}/100), copying a small homogeneous "
            f"Nordic state directly will fail. <strong>Decentralized federalism, local municipal empowerment, and rapid dispute-resolution courts</strong> "
            f"are non-negotiable shock absorbers."
        )
    elif m["dynastic_auto_idx"] >= 60 or m["regime_tenure_yrs"] >= 25:
        scale_note = (
            f"<strong>{country}</strong> possesses strong execution or family cohesion, but suffers from prolonged power concentration "
            f"({m['regime_tenure_yrs']} yrs tenure). Its #1 structural imperative is opening <strong>independent judicial valves and institutional feedback loops</strong> "
            f"before policy rigidity accumulates."
        )
    else:
        scale_note = (
            f"With compact scale ({m['pop_millions']:.1f}M) and strong baseline institutions, <strong>{country}</strong> should avoid "
            f"bureaucratic complacency—focusing on <strong>family/demographic vitality ({m['happy_family_idx']:.0f}/100), organic community empathy, "
            f"and democratic renewal</strong>."
        )

    state_actions = f"""
    <div class="rx-state">
        <h4>🏛️ Tailored State & Institutional Prescription for {country} ({m['archetype']})</h4>
        <p>{scale_note}</p>
        <ul>
            <li><strong>Primary Structural Fix ({top_3[0].split('. ')[1]}):</strong> {top_levers[0]}</li>
            <li><strong>Secondary Structural Fix ({top_3[1].split('. ')[1]}):</strong> {top_levers[1]}</li>
            <li><strong>Tertiary Structural Fix ({top_3[2].split('. ')[1]}):</strong> {top_levers[2]}</li>
        </ul>
    </div>
    """

    # Tailor Citizen & Cultural Practice
    citizen_points = []
    if m["voter_discernment_idx"] < 75:
        citizen_points.append(
            f"<strong>Elevate Civic Discernment (Current: {m['voter_discernment_idx']:.0f}/100):</strong> Citizens must demand transparent track records, "
            f"educational/administrative competence, and ethical integrity from candidates—refusing dynastic or identity-based vote banks."
        )
    else:
        citizen_points.append(
            f"<strong>Guard High Civic Discernment ({m['voter_discernment_idx']:.0f}/100):</strong> Maintain independent public media, civic fact-checking, "
            f"and constructive accountability across party lines."
        )

    if m["happy_family_idx"] >= 78 and m["empathy_idx"] >= 75:
        citizen_points.append(
            f"<strong>Protect Your Cultural Superpower (Family {m['happy_family_idx']:.0f}/100 | Empathy {m['empathy_idx']:.0f}/100):</strong> "
            f"Preserve intergenerational family support and spontaneous neighborly mutual aid so modernization does not breed social isolation."
        )
    else:
        citizen_points.append(
            f"<strong>Rebuild Organic Empathy & Family Warmth (Family {m['happy_family_idx']:.0f}/100 | Empathy {m['empathy_idx']:.0f}/100):</strong> "
            f"State welfare alone cannot cure loneliness or polarization—invest in community volunteering, elder care, and family time."
        )

    if m["firearms_per_100"] >= 15.0:
        citizen_points.append(
            f"<strong>De-escalate Lethal Friction ({m['firearms_per_100']:.1f} firearms/100 citizens):</strong> Civic culture must prioritize "
            f"responsible gun stewardship, mental-health outreach, and non-violent conflict resolution."
        )

    citizen_html = f"""
    <div class="rx-citizen">
        <h4>🧭 What the Citizens of {country} Should Practice & Cultivate</h4>
        <ul>
            {''.join(f'<li>{pt}</li>' for pt in citizen_points)}
        </ul>
    </div>
    """
    return state_actions + citizen_html

# -----------------------------------------------------------------------------
# 4. SIDEBAR NAVIGATION & WHAT-IF SIMULATION
# -----------------------------------------------------------------------------
st.sidebar.header("🌍 Societal TOC Watchtower v2.0")
view_mode = st.sidebar.radio(
    "Select Analysis View",
    [
        "1. Country Diagnosis & Tailored Prescription",
        "2. Side-by-Side Nation Comparison",
        "3. Global 18-Nation Synthesis & Archetypes"
    ]
)

st.sidebar.markdown("---")
selected_country = st.sidebar.selectbox("Primary Country", list(COUNTRY_DATA.keys()), index=11)  # Default: India

if view_mode == "2. Side-by-Side Nation Comparison":
    compare_country = st.sidebar.selectbox("Benchmark Country", list(COUNTRY_DATA.keys()), index=7)  # Default: USA

st.sidebar.markdown("---")
st.sidebar.subheader("🛠️ TOC 'What-If' Policy & Civic Simulator")
sim_court_cut = st.sidebar.slider("Reduce Judicial Backlog (%)", 0, 80, 0, step=10)
sim_social_boost = st.sidebar.slider("Increase Social Spend (+% GDP)", 0.0, 6.0, 0.0, step=0.5)
sim_discernment_boost = st.sidebar.slider("Raise Citizen Leadership Discernment (+pts)", 0, 25, 0, step=5)
sim_empathy_boost = st.sidebar.slider("Raise Organic Empathy & Family Cohesion (+pts)", 0, 15, 0, step=3)
sim_firearm_cut = st.sidebar.slider("Reduce Civilian Firearm Saturation (%)", 0, 80, 0, step=10)

active_metrics = dict(COUNTRY_DATA[selected_country])
active_metrics["court_backlog_idx"] = max(5.0, active_metrics["court_backlog_idx"] * (1.0 - sim_court_cut / 100.0))
active_metrics["social_spend_gdp"] = min(22.0, active_metrics["social_spend_gdp"] + sim_social_boost)
active_metrics["voter_discernment_idx"] = min(96.0, active_metrics["voter_discernment_idx"] + sim_discernment_boost)
active_metrics["empathy_idx"] = min(96.0, active_metrics["empathy_idx"] + sim_empathy_boost)
active_metrics["happy_family_idx"] = min(96.0, active_metrics["happy_family_idx"] + sim_empathy_boost * 0.7)
active_metrics["firearms_per_100"] = max(0.2, active_metrics["firearms_per_100"] * (1.0 - sim_firearm_cut / 100.0))

ranked_primary = evaluate_country_toc(active_metrics)
avg_strain = round(ranked_primary["Strain_Pct"].mean(), 1)

# -----------------------------------------------------------------------------
# 5. MAIN DASHBOARD VIEWS
# -----------------------------------------------------------------------------
st.title("🌍 Governance, Social Fabric & Well-Being TOC Watchtower (v2.0)")
st.caption("20-Channel Country-Specific TOC Prescription Engine: Institutions, Demographics, Empathy, Firearms & Civic Discernment")

if view_mode == "1. Country Diagnosis & Tailored Prescription":
    st.subheader(f"{selected_country} — {active_metrics['archetype']}")
    st.info(f"**Structural & Cultural Profile:** {active_metrics['context']}")

    top1 = ranked_primary.iloc[0]
    if top1["Strain_Pct"] >= 75.0:
        b_cls, b_lbl = "alert-red", "RED PRIMARY BOTTLENECK"
    elif top1["Strain_Pct"] >= 45.0:
        b_cls, b_lbl = "alert-amber", "AMBER STRUCTURAL FRICTION"
    else:
        b_cls, b_lbl = "alert-green", "GREEN HIGH-COHESION EQUILIBRIUM"

    st.markdown(
        f"<div class='{b_cls}'>"
        f"<strong>{b_lbl} — #1 Governing Constraint: {top1['Channel']} ({top1['Strain_Pct']}% Strain)</strong><br>"
        f"<em>Immediate Leverage Point:</em> {top1['TOC_Lever']}"
        f"</div>",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Overall Friction", f"{avg_strain}%", help="Mean strain across all 20 structural & social-fabric channels.")
    c2.metric("Population / Diversity", f"{active_metrics['pop_millions']:.1f}M", f"Pluralism {active_metrics['diversity_idx']:.0f}/100", delta_color="off")
    c3.metric("Happy Family / Empathy", f"{active_metrics['happy_family_idx']:.0f}/100", f"Empathy {active_metrics['empathy_idx']:.0f}/100", delta_color="off")
    c4.metric("Civilian Firearms", f"{active_metrics['firearms_per_100']:.1f}/100", "Guns per 100 people", delta_color="off")
    c5.metric("Leader Discernment", f"{active_metrics['voter_discernment_idx']:.0f}/100", "Citizen voter literacy", delta_color="off")

    st.markdown(generate_tailored_prescription(selected_country, active_metrics, ranked_primary), unsafe_allow_html=True)

    st.subheader("📊 20-Channel Structural & Social-Fabric Strain Profile")
    st.bar_chart(ranked_primary[["Channel", "Strain_Pct"]].set_index("Channel"))

    with st.expander("🔍 Drill Down: All 20 Channels & Tailored Levers", expanded=True):
        st.dataframe(ranked_primary[["Channel", "Observed", "Strain_Pct", "Share_Pct", "TOC_Lever"]],
                     use_container_width=True, hide_index=True)

elif view_mode == "2. Side-by-Side Nation Comparison":
    st.subheader(f"⚖️ Structural & Social-Fabric Comparison: {selected_country} vs. {compare_country}")
    ranked_comp = evaluate_country_toc(COUNTRY_DATA[compare_country])

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"### {selected_country}")
        st.caption(f"**{active_metrics['archetype']}** — {active_metrics['context']}")
        st.metric("Mean 20-Channel Friction", f"{avg_strain}%")
        st.markdown(f"**#1 Constraint:** {ranked_primary.iloc[0]['Channel']} (**{ranked_primary.iloc[0]['Strain_Pct']}%**)")
    with col_b:
        cm = COUNTRY_DATA[compare_country]
        st.markdown(f"### {compare_country}")
        st.caption(f"**{cm['archetype']}** — {cm['context']}")
        st.metric("Mean 20-Channel Friction", f"{round(ranked_comp['Strain_Pct'].mean(), 1)}%")
        st.markdown(f"**#1 Constraint:** {ranked_comp.iloc[0]['Channel']} (**{ranked_comp.iloc[0]['Strain_Pct']}%**)")

    merged = pd.merge(
        ranked_primary[["Channel", "Observed", "Strain_Pct"]],
        ranked_comp[["Channel", "Observed", "Strain_Pct"]],
        on="Channel",
        suffixes=(f" ({selected_country})", f" ({compare_country})")
    )
    st.dataframe(merged, use_container_width=True, hide_index=True)

else:
    st.subheader("🏆 Global 18-Country Synthesis: Why Every Nation Needs Its Own TOC Prescription")
    summary_rows = []
    for cname, m in COUNTRY_DATA.items():
        rdf = evaluate_country_toc(m)
        mean_fr = round(rdf["Strain_Pct"].mean(), 1)
        summary_rows.append({
            "Country": cname,
            "Archetype": m["archetype"].split(": ")[1],
            "Flow Score": round(100.0 - mean_fr, 1),
            "Pop (M)": m["pop_millions"],
            "Pluralism": int(m["diversity_idx"]),
            "Family / Empathy": f"{int(m['happy_family_idx'])} / {int(m['empathy_idx'])}",
            "Guns/100": m["firearms_per_100"],
            "Voter Discernment": int(m["voter_discernment_idx"]),
            "#1 Governing Constraint": rdf.iloc[0]["Channel"].split(". ")[1]
        })
    global_df = pd.DataFrame(summary_rows).sort_values(by="Flow Score", ascending=False).reset_index(drop=True)
    global_df.index = global_df.index + 1
    st.dataframe(global_df, use_container_width=True)

    st.markdown("""
    <div class="rx-state">
        <h4>🧭 The Meta-Mantra: Why One Template Cannot Fit All Nations</h4>
        <p>Comparing 18 nations across 20 institutional and cultural channels reveals why copying another country's blueprint blindly fails:</p>
        <ul>
            <li><strong>Scale & Pluralism Dictate Architecture:</strong> A compact, homogeneous nation (Norway, Finland) thrives with centralized consensus; a 1.45B pluralistic civilization (India) or 340M diverse federation (USA) requires <strong>deep decentralization, fast local courts, and active constitutional pluralism</strong>.</li>
            <li><strong>Organic Empathy & Happy Families Beat Cold Welfare:</strong> Nations with high family cohesion and neighborly mutual aid (Bhutan, India, Nordic states) buffer social shocks far better than societies relying purely on state bureaucracy.</li>
            <li><strong>Civilian Disarmament & Citizen Discernment Are Force Multipliers:</strong> Keeping small arms out of civilian circulation and cultivating citizens who judge leaders by integrity—not dynastic or sectarian loyalty—prevents political stress from turning violent.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
