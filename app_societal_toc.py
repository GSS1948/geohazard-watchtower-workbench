import streamlit as st
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & STYLING
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Societal & Governance TOC Watchtower",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .alert-red { background-color: #fee2e2; border-left: 6px solid #dc2626; padding: 16px; border-radius: 6px; color: #7f1d1d; margin-bottom: 16px; }
    .alert-amber { background-color: #fef3c7; border-left: 6px solid #d97706; padding: 16px; border-radius: 6px; color: #78350f; margin-bottom: 16px; }
    .alert-green { background-color: #dcfce7; border-left: 6px solid #16a34a; padding: 16px; border-radius: 6px; color: #14532d; margin-bottom: 16px; }
    .mantra-box { background-color: #eff6ff; border-left: 6px solid #2563eb; padding: 18px; border-radius: 6px; color: #1e3a8a; margin-bottom: 16px; }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. BENCHMARKED 18-COUNTRY x 14-CHANNEL DATASET
# Indicators grounded in World Bank, UNDP, WID, WJP, SIPRI, EIU & ACLED proxies:
#   poverty_pct        : % population below multidimensional/national poverty line
#   top1_wealth_pct    : % of national wealth controlled by top 1%
#   edu_quality_idx    : Composite education attainment & quality score (0-100)
#   social_spend_gdp   : Public spend on Health + Education + Mass Transit (% GDP)
#   infra_transit_idx  : Public infrastructure & mass transit quality (0-100)
#   liveability_idx    : Composite Liveability & Human Development index (0-100)
#   rule_of_law_idx    : Rule of Law & Anti-Corruption integrity score (0-100, higher=cleaner)
#   court_backlog_idx  : Judicial stagnation & pending-case latency (0-100, higher=worse backlog)
#   civil_unrest_idx   : Annual riots, protests & civil casualties friction (0-100, higher=more unrest)
#   police_per_100k    : Police personnel per 100,000 population
#   military_gdp_pct   : Armed forces expenditure as % of GDP
#   regime_tenure_yrs  : Continuous years single leader or ruling party has held power
#   dynastic_auto_idx  : Concentration of power / dynastic or non-pluralistic rule (0-100, higher=less pluralistic)
#   civic_peace_idx    : Ecological sustainability & Global Peace composite (0-100, higher=more peaceful)
# -----------------------------------------------------------------------------
COUNTRY_DATA = {
    "Norway": {
        "region": "Nordic / Europe",
        "context": "High-trust parliamentary democracy; sovereign wealth reinvested into universal health, education, and clean transit.",
        "poverty_pct": 4.2, "top1_wealth_pct": 21.5, "edu_quality_idx": 91.0,
        "social_spend_gdp": 18.4, "infra_transit_idx": 89.0, "liveability_idx": 95.5,
        "rule_of_law_idx": 93.0, "court_backlog_idx": 12.0, "civil_unrest_idx": 8.0,
        "police_per_100k": 185, "military_gdp_pct": 1.7, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 8.0, "civic_peace_idx": 91.0
    },
    "Finland": {
        "region": "Nordic / Europe",
        "context": "World-leading public education equity, low corruption, and strong institutional trust despite geopolitical border pressures.",
        "poverty_pct": 4.8, "top1_wealth_pct": 22.0, "edu_quality_idx": 94.0,
        "social_spend_gdp": 17.9, "infra_transit_idx": 88.5, "liveability_idx": 94.8,
        "rule_of_law_idx": 92.5, "court_backlog_idx": 14.0, "civil_unrest_idx": 9.0,
        "police_per_100k": 137, "military_gdp_pct": 2.4, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 9.0, "civic_peace_idx": 90.5
    },
    "Germany": {
        "region": "Western Europe",
        "context": "Post-war constitutional democracy built on dual vocational/university education, strong courts, and rail transit—now modernizing aging infrastructure.",
        "poverty_pct": 7.5, "top1_wealth_pct": 27.5, "edu_quality_idx": 87.0,
        "social_spend_gdp": 16.5, "infra_transit_idx": 84.0, "liveability_idx": 91.5,
        "rule_of_law_idx": 86.0, "court_backlog_idx": 24.0, "civil_unrest_idx": 19.0,
        "police_per_100k": 310, "military_gdp_pct": 1.6, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 12.0, "civic_peace_idx": 86.0
    },
    "Singapore": {
        "region": "Southeast Asia",
        "context": "City-state benchmark for ultra-clean rule of law, world-class mass transit, and human capital—balanced against long single-party continuity.",
        "poverty_pct": 3.5, "top1_wealth_pct": 29.0, "edu_quality_idx": 95.0,
        "social_spend_gdp": 11.8, "infra_transit_idx": 96.0, "liveability_idx": 93.0,
        "rule_of_law_idx": 90.0, "court_backlog_idx": 10.0, "civil_unrest_idx": 6.0,
        "police_per_100k": 180, "military_gdp_pct": 2.7, "regime_tenure_yrs": 60,
        "dynastic_auto_idx": 48.0, "civic_peace_idx": 89.0
    },
    "Australia": {
        "region": "Oceania",
        "context": "High liveability, strong rule of law, and robust tertiary education; housing affordability and geographic transit distances remain secondary drags.",
        "poverty_pct": 6.8, "top1_wealth_pct": 24.5, "edu_quality_idx": 89.0,
        "social_spend_gdp": 15.6, "infra_transit_idx": 83.0, "liveability_idx": 93.5,
        "rule_of_law_idx": 85.0, "court_backlog_idx": 21.0, "civil_unrest_idx": 14.0,
        "police_per_100k": 255, "military_gdp_pct": 2.0, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 11.0, "civic_peace_idx": 87.5
    },
    "Canada": {
        "region": "North America",
        "context": "High educational attainment and civic peace; healthcare wait-times and urban transit expansion are key operational constraints.",
        "poverty_pct": 7.4, "top1_wealth_pct": 25.0, "edu_quality_idx": 90.0,
        "social_spend_gdp": 16.8, "infra_transit_idx": 81.5, "liveability_idx": 92.8,
        "rule_of_law_idx": 84.5, "court_backlog_idx": 26.0, "civil_unrest_idx": 16.0,
        "police_per_100k": 188, "military_gdp_pct": 1.3, "regime_tenure_yrs": 9,
        "dynastic_auto_idx": 15.0, "civic_peace_idx": 88.5
    },
    "South Korea": {
        "region": "East Asia",
        "context": "Rapid post-war rise via elite education, high-speed rail, and universal healthcare; demographic stress and high-stakes social competition persist.",
        "poverty_pct": 8.2, "top1_wealth_pct": 26.0, "edu_quality_idx": 93.0,
        "social_spend_gdp": 14.2, "infra_transit_idx": 92.0, "liveability_idx": 89.5,
        "rule_of_law_idx": 78.0, "court_backlog_idx": 25.0, "civil_unrest_idx": 22.0,
        "police_per_100k": 245, "military_gdp_pct": 2.8, "regime_tenure_yrs": 3,
        "dynastic_auto_idx": 22.0, "civic_peace_idx": 81.0
    },
    "USA": {
        "region": "North America",
        "context": "Global leader in top-tier universities and economic scale, but constrained by top-1% wealth concentration, healthcare cost/access gaps, and defense overhead.",
        "poverty_pct": 11.5, "top1_wealth_pct": 34.8, "edu_quality_idx": 85.0,
        "social_spend_gdp": 14.5, "infra_transit_idx": 78.0, "liveability_idx": 86.5,
        "rule_of_law_idx": 76.0, "court_backlog_idx": 34.0, "civil_unrest_idx": 38.0,
        "police_per_100k": 240, "military_gdp_pct": 3.4, "regime_tenure_yrs": 4,
        "dynastic_auto_idx": 24.0, "civic_peace_idx": 72.0
    },
    "Bhutan": {
        "region": "South Asia / Himalayas",
        "context": "Unique Gross National Happiness model with extraordinary ecological peace and low crime, constrained by small-economy scale and youth out-migration.",
        "poverty_pct": 12.4, "top1_wealth_pct": 24.0, "edu_quality_idx": 66.0,
        "social_spend_gdp": 12.5, "infra_transit_idx": 62.0, "liveability_idx": 74.0,
        "rule_of_law_idx": 71.0, "court_backlog_idx": 22.0, "civil_unrest_idx": 9.0,
        "police_per_100k": 210, "military_gdp_pct": 1.1, "regime_tenure_yrs": 2,
        "dynastic_auto_idx": 35.0, "civic_peace_idx": 88.0
    },
    "Vietnam": {
        "region": "Southeast Asia",
        "context": "Post-war economic and educational climb with steep poverty reduction and manufacturing growth; single-party governance and court independence remain constraints.",
        "poverty_pct": 9.8, "top1_wealth_pct": 27.0, "edu_quality_idx": 76.0,
        "social_spend_gdp": 10.4, "infra_transit_idx": 68.0, "liveability_idx": 73.5,
        "rule_of_law_idx": 54.0, "court_backlog_idx": 42.0, "civil_unrest_idx": 18.0,
        "police_per_100k": 340, "military_gdp_pct": 2.2, "regime_tenure_yrs": 50,
        "dynastic_auto_idx": 68.0, "civic_peace_idx": 78.0
    },
    "China": {
        "region": "East Asia",
        "context": "Unmatched speed in mass transit/infrastructure buildout and extreme-poverty eradication; constrained by indefinite single-party rule, civil liberties, and wealth concentration.",
        "poverty_pct": 6.5, "top1_wealth_pct": 31.5, "edu_quality_idx": 83.0,
        "social_spend_gdp": 10.8, "infra_transit_idx": 89.0, "liveability_idx": 78.5,
        "rule_of_law_idx": 50.0, "court_backlog_idx": 38.0, "civil_unrest_idx": 26.0,
        "police_per_100k": 310, "military_gdp_pct": 1.7, "regime_tenure_yrs": 76,
        "dynastic_auto_idx": 82.0, "civic_peace_idx": 68.0
    },
    "India": {
        "region": "South Asia",
        "context": "Vibrant electoral democracy and rapidly expanding digital/transport infrastructure; primary bottlenecks are massive judicial case backlogs, low public health/education % GDP, and wealth inequality.",
        "poverty_pct": 16.4, "top1_wealth_pct": 40.1, "edu_quality_idx": 65.0,
        "social_spend_gdp": 7.8, "infra_transit_idx": 67.0, "liveability_idx": 66.5,
        "rule_of_law_idx": 53.0, "court_backlog_idx": 86.0, "civil_unrest_idx": 48.0,
        "police_per_100k": 152, "military_gdp_pct": 2.4, "regime_tenure_yrs": 11,
        "dynastic_auto_idx": 34.0, "civic_peace_idx": 64.0
    },
    "Albania": {
        "region": "Balkans / Europe",
        "context": "Post-isolation European candidate improving infrastructure and tourism; judicial vetting backlogs, corruption perception, and brain drain remain central constraints.",
        "poverty_pct": 14.5, "top1_wealth_pct": 26.5, "edu_quality_idx": 71.0,
        "social_spend_gdp": 9.2, "infra_transit_idx": 63.0, "liveability_idx": 72.0,
        "rule_of_law_idx": 51.0, "court_backlog_idx": 64.0, "civil_unrest_idx": 29.0,
        "police_per_100k": 355, "military_gdp_pct": 1.8, "regime_tenure_yrs": 12,
        "dynastic_auto_idx": 38.0, "civic_peace_idx": 75.0
    },
    "Morocco": {
        "region": "North Africa",
        "context": "Strong high-speed rail and renewable infrastructure investments; rural poverty, educational disparities, and concentrated executive authority constrain throughput.",
        "poverty_pct": 15.2, "top1_wealth_pct": 33.0, "edu_quality_idx": 61.0,
        "social_spend_gdp": 10.6, "infra_transit_idx": 69.0, "liveability_idx": 68.0,
        "rule_of_law_idx": 52.0, "court_backlog_idx": 54.0, "civil_unrest_idx": 31.0,
        "police_per_100k": 240, "military_gdp_pct": 3.9, "regime_tenure_yrs": 26,
        "dynastic_auto_idx": 64.0, "civic_peace_idx": 71.0
    },
    "Turkey": {
        "region": "Eurasia",
        "context": "Modern industrial base and strong healthcare/transit reach, strained by prolonged executive centralization, judicial erosion, inflation, and high defense spend.",
        "poverty_pct": 13.8, "top1_wealth_pct": 37.0, "edu_quality_idx": 74.0,
        "social_spend_gdp": 10.1, "infra_transit_idx": 75.0, "liveability_idx": 73.0,
        "rule_of_law_idx": 43.0, "court_backlog_idx": 68.0, "civil_unrest_idx": 52.0,
        "police_per_100k": 385, "military_gdp_pct": 2.6, "regime_tenure_yrs": 22,
        "dynastic_auto_idx": 62.0, "civic_peace_idx": 56.0
    },
    "South Africa": {
        "region": "Sub-Saharan Africa",
        "context": "Strong constitutional courts and pluralistic democracy, severely bottlenecked by extreme wealth inequality, unemployment/poverty, infrastructure decay, and civil unrest.",
        "poverty_pct": 28.5, "top1_wealth_pct": 43.5, "edu_quality_idx": 62.0,
        "social_spend_gdp": 13.8, "infra_transit_idx": 58.0, "liveability_idx": 64.0,
        "rule_of_law_idx": 57.0, "court_backlog_idx": 58.0, "civil_unrest_idx": 68.0,
        "police_per_100k": 310, "military_gdp_pct": 0.8, "regime_tenure_yrs": 31,
        "dynastic_auto_idx": 32.0, "civic_peace_idx": 58.0
    },
    "Egypt": {
        "region": "North Africa / Middle East",
        "context": "Major state infrastructure projects contrasted with high poverty pressure, heavy security/police overhead, judicial constraints, and concentrated governance.",
        "poverty_pct": 29.7, "top1_wealth_pct": 36.5, "edu_quality_idx": 59.0,
        "social_spend_gdp": 7.4, "infra_transit_idx": 64.0, "liveability_idx": 62.0,
        "rule_of_law_idx": 38.0, "court_backlog_idx": 72.0, "civil_unrest_idx": 55.0,
        "police_per_100k": 450, "military_gdp_pct": 1.2, "regime_tenure_yrs": 12,
        "dynastic_auto_idx": 76.0, "civic_peace_idx": 55.0
    },
    "Pakistan": {
        "region": "South Asia",
        "context": "High demographic potential severely choked by multidimensional poverty, low education/health spend, dynastic political cycles, judicial backlog, and security/unrest friction.",
        "poverty_pct": 39.4, "top1_wealth_pct": 35.0, "edu_quality_idx": 48.0,
        "social_spend_gdp": 5.2, "infra_transit_idx": 51.0, "liveability_idx": 52.0,
        "rule_of_law_idx": 39.0, "court_backlog_idx": 84.0, "civil_unrest_idx": 74.0,
        "police_per_100k": 230, "military_gdp_pct": 3.6, "regime_tenure_yrs": 16,
        "dynastic_auto_idx": 72.0, "civic_peace_idx": 46.0
    }
}

# -----------------------------------------------------------------------------
# 3. TOC CONSTRAINT EVALUATION ENGINE (14 STRUCTURAL CHANNELS)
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
    channels = [
        ("1. Poverty & Deprivation Rate (%)", f"{metrics['poverty_pct']:.1f}%",
         norm_high(metrics["poverty_pct"], 5.0, 38.0),
         "Expand targeted nutrition, primary healthcare, and vocational income floors to energize the base."),
        ("2. Top 1% Wealth Concentration (%)", f"{metrics['top1_wealth_pct']:.1f}%",
         norm_high(metrics["top1_wealth_pct"], 22.0, 42.0),
         "Curb rent-seeking monopolies and broaden asset/capital ownership so wealth circulates rather than pools."),
        ("3. Education Standards & Tier Mix", f"{metrics['edu_quality_idx']:.0f}/100",
         norm_low(metrics["edu_quality_idx"], 48.0, 92.0),
         "Upgrade foundational schooling alongside technical/vocational and university research capacity."),
        ("4. Social Spend (Health+Edu+Transit % GDP)", f"{metrics['social_spend_gdp']:.1f}%",
         norm_low(metrics["social_spend_gdp"], 5.5, 17.5),
         "Reallocate fiscal budget toward preventive public health, public schools, and mass transit."),
        ("5. Public Infrastructure & Mass Transit", f"{metrics['infra_transit_idx']:.0f}/100",
         norm_low(metrics["infra_transit_idx"], 50.0, 92.0),
         "Prioritize reliable rail, urban mass transit, clean water, and power grids to cut daily friction."),
        ("6. Citizen Liveability & Well-Being", f"{metrics['liveability_idx']:.0f}/100",
         norm_low(metrics["liveability_idx"], 52.0, 94.0),
         "Focus policy directly on housing affordability, clean air, and work-life civic quality."),
        ("7. Rule of Law & Anti-Corruption", f"{metrics['rule_of_law_idx']:.0f}/100",
         norm_low(metrics["rule_of_law_idx"], 38.0, 90.0),
         "Enforce transparent procurement, independent oversight, and zero-tolerance anti-corruption valves."),
        ("8. Judicial Backlog & Case Stagnation", f"{metrics['court_backlog_idx']:.0f}/100",
         norm_high(metrics["court_backlog_idx"], 12.0, 82.0),
         "Expand judicial capacity, digitize dockets, and enforce strict time-bound case resolution."),
        ("9. Civil Unrest, Riots & Casualties", f"{metrics['civil_unrest_idx']:.0f}/100",
         norm_high(metrics["civil_unrest_idx"], 8.0, 72.0),
         "Open institutional grievance channels and address cost-of-living triggers before street escalation."),
        ("10. Police-to-Population Overhead", f"{metrics['police_per_100k']}/100k",
         norm_high(metrics["police_per_100k"], 180.0, 440.0),
         "Shift from heavy reactive policing toward community trust and preventive social stability."),
        ("11. Armed Forces Spend (% of GDP)", f"{metrics['military_gdp_pct']:.1f}%",
         norm_high(metrics["military_gdp_pct"], 1.3, 3.8),
         "Pursue regional diplomacy to prevent defense overhead from crowding out human development."),
        ("12. Ruling Party / Leader Tenure (Yrs)", f"{metrics['regime_tenure_yrs']} yrs",
         norm_high(metrics["regime_tenure_yrs"], 6.0, 45.0),
         "Strengthen institutional renewal and term/accountability checks to prevent policy stagnation."),
        ("13. Dynastic vs. Pluralistic Governance", f"{metrics['dynastic_auto_idx']:.0f}/100",
         norm_high(metrics["dynastic_auto_idx"], 12.0, 80.0),
         "Deepen meritocratic representation and local self-governance so feedback loops stay responsive."),
        ("14. Ecological & Civic Peace Buffer", f"{metrics['civic_peace_idx']:.0f}/100",
         norm_low(metrics["civic_peace_idx"], 46.0, 90.0),
         "Protect ecological commons and social cohesion as long-term national resilience reserves.")
    ]

    df = pd.DataFrame(channels, columns=["Channel", "Observed", "Strain_Pct", "TOC_Lever"])
    df["Strain_Pct"] = df["Strain_Pct"].round(1)
    total = df["Strain_Pct"].sum()
    df["Share_Pct"] = np.where(total > 0, (df["Strain_Pct"] / total * 100.0).round(1), 0.0)
    df = df.sort_values(by=["Strain_Pct", "Share_Pct"], ascending=False).reset_index(drop=True)
    return df

# -----------------------------------------------------------------------------
# 4. SIDEBAR NAVIGATION & WHAT-IF SIMULATION
# -----------------------------------------------------------------------------
st.sidebar.header("🌍 Societal TOC Watchtower")
view_mode = st.sidebar.radio(
    "Select Analysis View",
    ["1. Single-Country Bottleneck Diagnosis", "2. Side-by-Side Nation Comparison", "3. Global Ranking & TOC Mantra"]
)

st.sidebar.markdown("---")
selected_country = st.sidebar.selectbox("Primary Country", list(COUNTRY_DATA.keys()), index=11)  # Default: India

if view_mode == "2. Side-by-Side Nation Comparison":
    compare_country = st.sidebar.selectbox("Benchmark Country", list(COUNTRY_DATA.keys()), index=0)  # Default: Norway

st.sidebar.markdown("---")
st.sidebar.subheader("🛠️ TOC 'What-If' Policy Simulator")
st.sidebar.caption("Test relieving key constraints for the Primary Country:")
sim_court_cut = st.sidebar.slider("Reduce Judicial Backlog (%)", 0, 80, 0, step=10)
sim_social_boost = st.sidebar.slider("Increase Social Spend (+% GDP)", 0.0, 6.0, 0.0, step=0.5)
sim_corruption_boost = st.sidebar.slider("Strengthen Rule of Law (+pts)", 0, 30, 0, step=5)
sim_wealth_cut = st.sidebar.slider("Reduce Top-1% Wealth Share (-pts)", 0.0, 12.0, 0.0, step=1.0)

# Apply What-If adjustments to a copy of primary country metrics
active_metrics = dict(COUNTRY_DATA[selected_country])
active_metrics["court_backlog_idx"] = max(5.0, active_metrics["court_backlog_idx"] * (1.0 - sim_court_cut / 100.0))
active_metrics["social_spend_gdp"] = min(22.0, active_metrics["social_spend_gdp"] + sim_social_boost)
active_metrics["rule_of_law_idx"] = min(98.0, active_metrics["rule_of_law_idx"] + sim_corruption_boost)
active_metrics["top1_wealth_pct"] = max(18.0, active_metrics["top1_wealth_pct"] - sim_wealth_cut)

ranked_primary = evaluate_country_toc(active_metrics)
avg_strain = round(ranked_primary["Strain_Pct"].mean(), 1)

# -----------------------------------------------------------------------------
# 5. MAIN DASHBOARD VIEWS
# -----------------------------------------------------------------------------
st.title("🌍 Governance & Societal Well-Being TOC Watchtower")
st.caption("Applying Eliyahu Goldratt’s Theory of Constraints to National Flourishing, Institutional Flow & Peace")

if view_mode == "1. Single-Country Bottleneck Diagnosis":
    st.subheader(f"Country Diagnosis: {selected_country} ({active_metrics['region']})")
    st.info(f"**Structural Profile:** {active_metrics['context']}")

    top1 = ranked_primary.iloc[0]
    if top1["Strain_Pct"] >= 75.0:
        b_cls, b_lbl = "alert-red", "RED STRUCTURAL BOTTLENECK"
    elif top1["Strain_Pct"] >= 45.0:
        b_cls, b_lbl = "alert-amber", "AMBER INSTITUTIONAL FRICTION"
    else:
        b_cls, b_lbl = "alert-green", "GREEN HIGH-FLOW EQUILIBRIUM"

    st.markdown(
        f"<div class='{b_cls}'>"
        f"<strong>{b_lbl} — #1 Governing Constraint: {top1['Channel']} ({top1['Strain_Pct']}% Strain | {top1['Share_Pct']}% of National Friction)</strong><br>"
        f"<em>Primary TOC Leverage Point:</em> {top1['TOC_Lever']}"
        f"</div>",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Overall System Friction", f"{avg_strain}%", help="Mean strain across all 14 structural channels (lower = healthier societal flow).")
    for idx, col in enumerate([c2, c3, c4]):
        row = ranked_primary.iloc[idx]
        col.metric(
            label=f"#{idx+1} Bottleneck",
            value=row["Observed"],
            delta=f"{row['Channel'].split('. ')[1]} ({row['Strain_Pct']}%)",
            delta_color="inverse"
        )

    st.subheader("📊 14-Channel Structural Strain Profile")
    chart_df = ranked_primary[["Channel", "Strain_Pct"]].set_index("Channel")
    st.bar_chart(chart_df)

    with st.expander("🔍 Drill Down: All 14 Governance & Societal Channels (Ranked by Bottleneck Severity)", expanded=True):
        st.dataframe(ranked_primary[["Channel", "Observed", "Strain_Pct", "Share_Pct", "TOC_Lever"]],
                     use_container_width=True, hide_index=True)

elif view_mode == "2. Side-by-Side Nation Comparison":
    st.subheader(f"⚖️ Structural Comparison: {selected_country} vs. {compare_country}")
    ranked_comp = evaluate_country_toc(COUNTRY_DATA[compare_country])

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"### {selected_country}")
        st.caption(active_metrics["context"])
        st.metric("Mean Structural Friction", f"{avg_strain}%")
        st.markdown(f"**#1 Governing Constraint:** {ranked_primary.iloc[0]['Channel']} (**{ranked_primary.iloc[0]['Strain_Pct']}%**)")
    with col_b:
        st.markdown(f"### {compare_country}")
        st.caption(COUNTRY_DATA[compare_country]["context"])
        st.metric("Mean Structural Friction", f"{round(ranked_comp['Strain_Pct'].mean(), 1)}%")
        st.markdown(f"**#1 Governing Constraint:** {ranked_comp.iloc[0]['Channel']} (**{ranked_comp.iloc[0]['Strain_Pct']}%**)")

    merged = pd.merge(
        ranked_primary[["Channel", "Observed", "Strain_Pct"]],
        ranked_comp[["Channel", "Observed", "Strain_Pct"]],
        on="Channel",
        suffixes=(f" ({selected_country})", f" ({compare_country})")
    )
    st.dataframe(merged, use_container_width=True, hide_index=True)

else:
    st.subheader("🏆 Global 18-Country TOC Ranking & The Mantra for Peace")
    summary_rows = []
    for cname, m in COUNTRY_DATA.items():
        rdf = evaluate_country_toc(m)
        mean_fr = round(rdf["Strain_Pct"].mean(), 1)
        flow_score = round(100.0 - mean_fr, 1)
        summary_rows.append({
            "Country": cname,
            "Region": m["region"],
            "Societal Flow Score (0–100)": flow_score,
            "Mean Friction (%)": mean_fr,
            "#1 Governing Constraint": rdf.iloc[0]["Channel"].split(". ")[1],
            "Top Bottleneck Strain (%)": rdf.iloc[0]["Strain_Pct"]
        })
    global_df = pd.DataFrame(summary_rows).sort_values(by="Societal Flow Score (0–100)", ascending=False).reset_index(drop=True)
    global_df.index = global_df.index + 1
    st.dataframe(global_df, use_container_width=True)

    st.markdown("""
    <div class="mantra-box">
        <h4>🧭 The Empirical TOC Mantra for National Well-Being & Peace</h4>
        <p>Across all 18 nations analyzed, high citizen well-being and civic peace do <strong>not</strong> come from maximizing GDP or police/military force. Instead, high-flow nations obey four universal Theory of Constraints principles:</p>
        <ol>
            <li><strong>Unclog the Justice & Rule-of-Law Valve First:</strong> Fast, impartial courts and low corruption prevent disputes and capital from stagnating.</li>
            <li><strong>Keep Wealth Circulating, Not Pooling:</strong> Societies where the top 1% hoard &gt;35% of wealth starve the base of the pyramid and trigger civil unrest.</li>
            <li><strong>Reinvest in Human Throughput (Health, Education & Mass Transit):</strong> Devoting 15–18% of GDP to universal education, preventive health, and public transit yields compounding civic peace.</li>
            <li><strong>Replace Coercion Overhead with Institutional Trust:</strong> High-trust democracies need fewer police per capita and lower military overhead, freeing energy for human flourishing.</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
