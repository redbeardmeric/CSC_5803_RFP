"""
HealthAccessLA — Interactive Dashboard
CSC 580 | RFP HCA-026-005 | Spring 2026

Run with:
    pip install streamlit plotly folium streamlit-folium
    streamlit run Dashboard.py

Must be launched from the RFP/ root. Data files are read from Data/ subdirectories.
"""

import streamlit as st
import pandas as pd
import numpy as np
import geopandas as gpd
import json
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HealthAccessLA",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    fm       = pd.read_csv("Data/3 - engineered/louisiana_feature_matrix.csv", dtype={"parish_fips": str})
    shap_df  = pd.read_csv("Data/4 - analyzed/louisiana_shap_values.csv",      dtype={"parish_fips": str})
    scenario = pd.read_csv("Data/5 - simulation/louisiana_scenario_results.csv", dtype={"parish_fips": str})
    hyp      = pd.read_csv("Data/5 - simulation/louisiana_hypothesis_results.csv")
    parishes = gpd.read_file("Data/2 - prepared/louisiana_parishes.gpkg")
    parishes["parish_fips"] = parishes["parish_fips"].astype(str).str.zfill(5)

    # Keep only fips + geometry from parishes — all other fields come from fm,
    # avoiding _x/_y column collisions on the merge
    gdf = parishes[["parish_fips", "geometry"]].merge(fm, on="parish_fips", how="left")
    gdf = gdf.merge(scenario[["parish_fips","Av_s1","Av_s2","Av_s3",
                               "delta_Av_s1","delta_Av_s2","delta_Av_s3"]],
                    on="parish_fips", how="left")
    gdf = gdf.to_crs("EPSG:4326")
    return fm, shap_df, scenario, hyp, gdf

fm, shap_df, scenario, hyp, gdf = load_data()

SHAP_FEATURES = [c for c in shap_df.columns
                 if c not in ["parish_name","parish_fips",
                               "actual_prev_hosp_rate","predicted_prev_hosp_rate"]]

FEATURE_LABELS = {
    "broadband_subscription_rate": "Broadband subscription rate",
    "max_hpsa_score":              "HPSA shortage score",
    "median_income":               "Median household income",
    "pop_density_sqkm":            "Population density",
    "total_population":            "Total population",
    "coverage_rate":               "FCC broadband coverage",
    "diabetes":                    "Diabetes prevalence",
    "pct_no_vehicle":              "% households no vehicle",
    "disease_burden_index":        "Disease burden index",
    "hypertension":                "Hypertension prevalence",
    "hpsa_designated":             "HPSA designated",
    "uninsured_rate":              "Uninsured rate",
    "Ap_log":                      "Physical accessibility (Ap)",
    "has_high_needs":              "High needs designation",
    "availability_rate_2svca":     "Broadband availability (bk)",
    "land_area_sqkm":              "Land area (sq km)",
    "Av_log":                      "Virtual accessibility (Av)",
    "obesity":                     "Obesity prevalence",
    "poverty_rate":                "Poverty rate",
    "n_designations":              "# HPSA designations",
}

CLUSTER_COLORS = {
    0:   "#d62728",
    1:   "#ff7f0e",
    2:   "#9467bd",
    -1:  "#ffdd57",
    -99: "#eeeeee",
}
CLUSTER_NAMES = {
    0:   "Cluster 0: North Central",
    1:   "Cluster 1: Northwest",
    2:   "Cluster 2: Northeast",
    -1:  "Isolated desert",
    -99: "Non-desert",
}


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 HealthAccessLA")
    st.markdown("**CSC 580 | RFP HCA-026-005**")
    st.markdown("*Spring 2026*")
    st.divider()

    dark_mode = st.toggle("🌙 Dark mode", value=False, key="dark_mode")

    st.divider()

    page = st.radio("Navigation", [
        "📍 Parish Explorer",
        "🗺️ Desert Cluster Map",
        "📊 Scenario Simulation",
        "🔬 Hypothesis Results",
        "📈 Key Findings",
    ])

    st.divider()
    st.markdown("**Data vintage:** Jun 2025 (FCC), Apr 2026 (NPI)")
    st.markdown("**N parishes:** 64 (62 in model)")
    st.markdown("**Model:** XGBoost LOO-CV R²=0.326")


# ── Theme variables ───────────────────────────────────────────────────────────
if dark_mode:
    APP_BG        = "#0E1117"
    SIDEBAR_BG    = "#161B22"
    PLOT_BG       = "#0E1117"
    PAPER_BG      = "#0E1117"
    FONT_COLOR    = "#FAFAFA"
    SUBTEXT_COLOR = "#AAAAAA"
    VLINE_COLOR   = "#888888"
    GRID_COLOR    = "#2A3A4A"
    HEADER_COLOR  = "#4A9EDB"
    HEADER_BORDER = "#4A9EDB"
    MAP_STYLE     = "carto-darkmatter"
    PLOT_TEMPLATE = "plotly_dark"
    CARD_METRIC   = ("background:#1E2A3A", "border-left:4px solid #4A9EDB", "color:#FAFAFA")
    CARD_DESERT   = ("background:#2A1800", "border-left:4px solid #ff7f0e", "color:#FAFAFA")
    CARD_GAP      = ("background:#2A0A0A", "border-left:4px solid #ff4444", "color:#FAFAFA")
    CARD_GOOD     = ("background:#0A1A0A", "border-left:4px solid #4CAF50", "color:#FAFAFA")
    HYP_PASS_BG   = "#0A1A0A"
    HYP_FAIL_BG   = "#1A0A0A"
    HYP_PASS_BORDER = "#4CAF50"
    HYP_FAIL_BORDER = "#FF6B35"
    HYP_NOTE_COLOR  = "#AAAAAA"
else:
    APP_BG        = "#FFFFFF"
    SIDEBAR_BG    = "#F0F4F8"
    PLOT_BG       = "white"
    PAPER_BG      = "white"
    FONT_COLOR    = "#1F1F1F"
    SUBTEXT_COLOR = "#555555"
    VLINE_COLOR   = "black"
    GRID_COLOR    = "#E5E5E5"
    HEADER_COLOR  = "#1F4E79"
    HEADER_BORDER = "#2E75B6"
    MAP_STYLE     = "carto-positron"
    PLOT_TEMPLATE = "plotly_white"
    CARD_METRIC   = ("background:#f0f4f8", "border-left:4px solid #2E75B6", "color:inherit")
    CARD_DESERT   = ("background:#fff3cd", "border-left:4px solid #d62728", "color:inherit")
    CARD_GAP      = ("background:#fce4e4", "border-left:4px solid #C00000", "color:inherit")
    CARD_GOOD     = ("background:#e9f5e9", "border-left:4px solid #375623", "color:inherit")
    HYP_PASS_BG     = "#e9f5e9"
    HYP_FAIL_BG     = "#FCE4D6"
    HYP_PASS_BORDER = "#375623"
    HYP_FAIL_BORDER = "#833C00"
    HYP_NOTE_COLOR  = "#555555"

def card_style(bg, border, color):
    return f"{bg};{border};{color};border-radius:8px;padding:1rem;margin:0.5rem 0;"


# ── Theme CSS injection ───────────────────────────────────────────────────────
_INPUT_BG     = "#1E2A3A" if dark_mode else "#FFFFFF"
_INPUT_BORDER = "#4A9EDB" if dark_mode else "#CCCCCC"

st.markdown(f"""
<style>
    /* ── App & sidebar backgrounds ── */
    .stApp {{
        background-color: {APP_BG};
        color: {FONT_COLOR};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {SIDEBAR_BG};
    }}
    section[data-testid="stSidebar"] * {{
        color: {FONT_COLOR} !important;
    }}

    /* ── Top toolbar / header bar (rerun menu) ── */
    header[data-testid="stHeader"] {{
        background-color: {APP_BG} !important;
    }}
    [data-testid="stToolbar"] {{
        background-color: {APP_BG} !important;
    }}
    [data-testid="stToolbar"] * {{
        color: {FONT_COLOR} !important;
    }}
    [data-testid="stDecoration"] {{
        background-color: {HEADER_BORDER} !important;
    }}
    /* Status / rerun popup */
    [data-testid="stStatusWidget"] {{
        color: {FONT_COLOR} !important;
    }}
    [data-testid="stAppViewBlockContainer"] {{
        background-color: {APP_BG};
    }}

    /* ── General text ── */
    .stMarkdown, .stText, p, li, h1, h2, h3, h4, h5, h6 {{
        color: {FONT_COLOR} !important;
    }}

    /* ── Selectbox & multiselect ── */
    [data-baseweb="select"] > div,
    [data-baseweb="select"] > div:hover {{
        background-color: {_INPUT_BG} !important;
        border-color: {_INPUT_BORDER} !important;
    }}
    [data-baseweb="select"] span,
    [data-baseweb="select"] div {{
        color: {FONT_COLOR} !important;
        background-color: {_INPUT_BG} !important;
    }}
    /* Dropdown list panel — portal renders outside normal DOM, needs wildcard */
    [data-baseweb="popover"],
    [data-baseweb="popover"] *,
    [data-baseweb="menu"],
    [data-baseweb="menu"] *,
    [data-baseweb="menu-item"],
    [data-baseweb="menu-item"] *,
    [role="listbox"],
    [role="listbox"] *,
    [role="option"],
    [role="option"] * {{
        background-color: {_INPUT_BG} !important;
        color: {FONT_COLOR} !important;
    }}
    /* Hover highlight */
    [role="option"]:hover,
    [role="option"]:hover *,
    [data-baseweb="option"]:hover,
    [data-baseweb="option"]:hover * {{
        background-color: {_INPUT_BORDER}33 !important;
    }}

    /* ── Radio buttons ── */
    [data-testid="stRadio"] label {{
        color: {FONT_COLOR} !important;
    }}
    [data-testid="stRadio"] div[role="radiogroup"] > label > div:first-child {{
        border-color: {_INPUT_BORDER} !important;
    }}

    /* ── Toggle ── */
    [data-testid="stToggle"] span {{
        color: {FONT_COLOR} !important;
    }}

    /* ── Metric values and labels ── */
    [data-testid="stMetricValue"] {{
        color: {FONT_COLOR} !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {FONT_COLOR} !important;
    }}
    /* Delta badge — don't override color (breaks red/green distinction).
       Use filter to make Streamlit's own green/red more vivid in dark mode. */
    [data-testid="stMetricDelta"] {{
        filter: {"brightness(1.4) saturate(1.5)" if dark_mode else "none"};
    }}

    /* ── DataFrame ── */
    [data-testid="stDataFrame"] {{
        background-color: {_INPUT_BG};
        color: {FONT_COLOR};
    }}

    /* ── Info / success / warning boxes ── */
    [data-testid="stNotification"] {{
        color: {FONT_COLOR} !important;
    }}

    /* ── Plotly chart: title, axis labels, tick text (SVG fills) ── */
    .js-plotly-plot .gtitle text,
    .js-plotly-plot .gtitle {{
        fill: {FONT_COLOR} !important;
    }}
    .js-plotly-plot .g-xtitle text,
    .js-plotly-plot .g-ytitle text,
    .js-plotly-plot .xtick text,
    .js-plotly-plot .ytick text,
    .js-plotly-plot .legendtext {{
        fill: {FONT_COLOR} !important;
    }}

    /* ── Plotly modebar (zoom / camera / download icon strip) ── */
    .js-plotly-plot .modebar {{
        background-color: transparent !important;
    }}
    .js-plotly-plot .modebar-btn path,
    .js-plotly-plot .modebar-btn rect,
    .js-plotly-plot .modebar-btn line {{
        fill: {FONT_COLOR} !important;
        stroke: {FONT_COLOR} !important;
    }}
    .js-plotly-plot .modebar-btn:hover {{
        background-color: {_INPUT_BORDER}44 !important;
        border-radius: 4px;
    }}

    /* ── Custom components ── */
    .main-header {{
        font-size: 2rem; font-weight: 700;
        color: {HEADER_COLOR};
        border-bottom: 3px solid {HEADER_BORDER};
        padding-bottom: 0.5rem;
    }}
    .shap-bar {{ height: 18px; border-radius: 4px; margin: 2px 0; }}
</style>
""", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 1: PARISH EXPLORER
# ════════════════════════════════════════════════════════════════════════════════
if page == "📍 Parish Explorer":
    st.markdown('<div class="main-header">Parish Explorer</div>', unsafe_allow_html=True)
    st.markdown("Select a parish to view its accessibility profile, SHAP-driven risk factors, and scenario impact.")

    col1, col2 = st.columns([1, 2])

    with col1:
        parish_list = sorted(fm["parish_name"].dropna().unique().tolist())
        selected = st.selectbox("Select parish", parish_list, index=parish_list.index("East Carroll"))
        row = fm[fm["parish_name"] == selected].iloc[0]

        is_desert  = int(row.get("is_desert", 0))
        n_barriers = int(row.get("n_barriers", 0))
        gap_flag   = int(row.get("hpsa_policy_gap_flag", 0))
        hpsa_des   = int(row.get("hpsa_designated", 0))

        if gap_flag:
            st.markdown(f'<div style="{card_style(*CARD_GAP)}">⚠️ <b>HPSA Policy Gap Parish</b><br>{n_barriers}/6 barriers — not HPSA designated</div>', unsafe_allow_html=True)
        elif is_desert:
            st.markdown(f'<div style="{card_style(*CARD_DESERT)}">🔴 <b>Healthcare Desert</b><br>{n_barriers}/6 compound barriers</div>', unsafe_allow_html=True)
        elif hpsa_des:
            st.markdown(f'<div style="{card_style(*CARD_METRIC)}">🟡 <b>HPSA Designated</b><br>Score: {row.get("max_hpsa_score",0):.0f}/25</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div style="{card_style(*CARD_GOOD)}">🟢 <b>Not a Healthcare Desert</b><br>{n_barriers}/6 barriers</div>', unsafe_allow_html=True)

        st.divider()

        st.markdown("#### Key Metrics")
        metrics = [
            ("Preventable hosp. rate", f"{row['prev_hosp_rate']:,.0f}/100k", "State mean: 3,713"),
            ("Physical access (Ap)", f"{row['Ap_score']:.3f}", "PCPs per 1,000"),
            ("Virtual access (Av)", f"{row['Av_score']:.3f}", "PCPs per 1,000"),
            ("Broadband subscription", f"{row['broadband_subscription_rate']*100:.1f}%", "Households"),
            ("Poverty rate", f"{row['poverty_rate']:.1f}%", "Below poverty line"),
            ("Hypertension", f"{row['hypertension']:.1f}%", "Age-adjusted"),
        ]
        for label, val, sub in metrics:
            st.metric(label, val, sub)

    with col2:
        st.markdown("#### What drives hospitalization rates in this parish?")
        if selected in shap_df["parish_name"].values:
            shap_row = shap_df[shap_df["parish_name"] == selected].iloc[0]
            actual   = shap_row["actual_prev_hosp_rate"]
            pred     = shap_row["predicted_prev_hosp_rate"]

            st.markdown(f"**Actual rate:** {actual:,.0f}/100k &nbsp;|&nbsp; **Model prediction:** {pred:,.0f}/100k")

            shap_vals = [(FEATURE_LABELS.get(f, f), float(shap_row[f]))
                         for f in SHAP_FEATURES if f in shap_row.index]
            shap_vals.sort(key=lambda x: abs(x[1]), reverse=True)
            top10 = shap_vals[:10]

            labels = [x[0] for x in top10]
            values = [x[1] for x in top10]
            colors = ["#C00000" if v > 0 else "#2E75B6" for v in values]

            fig = go.Figure(go.Bar(
                x=values, y=labels, orientation="h",
                marker_color=colors,
                text=[f"+{v:.0f}" if v > 0 else f"{v:.0f}" for v in values],
                textposition="outside",
            ))
            fig.update_layout(
                template=PLOT_TEMPLATE,
                title="Top 10 SHAP Feature Contributions",
                xaxis_title="SHAP value (positive = increases hospitalization rate)",
                height=400, margin=dict(l=10,r=80,t=40,b=10),
                yaxis=dict(autorange="reversed"),
                plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
                font=dict(color=FONT_COLOR),
            )
            fig.add_vline(x=0, line_color=VLINE_COLOR, line_width=1)
            st.plotly_chart(fig, width='stretch')

            top3 = shap_vals[:3]
            st.markdown("#### Plain-language summary")
            lines = []
            for feat, val in top3:
                direction = "is driving hospitalization rates **up**" if val > 0 else "is keeping hospitalization rates **down**"
                raw_col = [k for k,v in FEATURE_LABELS.items() if v==feat]
                if raw_col and raw_col[0] in row.index:
                    raw_val = row[raw_col[0]]
                    if isinstance(raw_val, float) and 0 < raw_val < 1:
                        val_str = f"({raw_val*100:.1f}%)"
                    elif isinstance(raw_val, float):
                        val_str = f"({raw_val:.1f})"
                    else:
                        val_str = f"({raw_val})"
                else:
                    val_str = ""
                lines.append(f"• **{feat}** {val_str} {direction}")
            st.markdown("\n".join(lines))
        else:
            st.info("SHAP values not available for this parish (excluded from model training).")

        st.divider()
        st.markdown("#### Scenario simulation impact on virtual accessibility (Av)")
        sc_row = scenario[scenario["parish_fips"] == row["parish_fips"]]
        if not sc_row.empty:
            sc = sc_row.iloc[0]
            sc_data = pd.DataFrame({
                "Scenario": ["Baseline","S1: Broadband","S2: Clinics","S3: Combined"],
                "Av_score": [sc["Av_base"], sc["Av_s1"], sc["Av_s2"], sc["Av_s3"]],
            })
            fig2 = px.bar(sc_data, x="Scenario", y="Av_score",
                          color="Scenario",
                          color_discrete_sequence=["#AAAAAA","#2E75B6","#ff7f0e","#C00000"],
                          title=f"Virtual Accessibility (Av) under each scenario — {selected}",
                          template=PLOT_TEMPLATE)
            fig2.update_layout(showlegend=False, height=300,
                                plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
                                font=dict(color=FONT_COLOR))
            st.plotly_chart(fig2, width='stretch')


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 2: DESERT CLUSTER MAP
# ════════════════════════════════════════════════════════════════════════════════
elif page == "🗺️ Desert Cluster Map":
    st.markdown('<div class="main-header">Healthcare Desert Cluster Map</div>', unsafe_allow_html=True)
    st.markdown("14 parishes qualify as healthcare deserts (≥3 compound barriers). Three spatially contiguous DBSCAN clusters identified.")

    col1, col2 = st.columns([3, 1])

    with col1:
        map_var = st.selectbox("Color parishes by:", [
            "Desert cluster",
            "Preventable hospitalization rate",
            "Physical accessibility (Ap)",
            "Virtual accessibility (Av)",
            "Broadband subscription rate",
            "Disease burden index",
            "Poverty rate",
        ])

        gdf_plot = gdf.copy()
        gdf_plot["geometry"] = gdf_plot.geometry.simplify(0.01)
        gdf_json = json.loads(gdf_plot.to_json())

        # Non-desert cluster color — lighter in dark mode for contrast
        cluster_colors_themed = {**CLUSTER_COLORS, -99: "#333333" if dark_mode else "#eeeeee"}

        if map_var == "Desert cluster":
            gdf_plot["cluster_label"] = gdf_plot["dbscan_cluster"].map(CLUSTER_NAMES).fillna("Non-desert")
            fig = px.choropleth_map(
                gdf_plot, geojson=gdf_json,
                locations=gdf_plot.index,
                color="cluster_label",
                color_discrete_map={v: cluster_colors_themed[k] for k,v in CLUSTER_NAMES.items()},
                map_style=MAP_STYLE,
                center={"lat": 31.0, "lon": -92.0}, zoom=5.5,
                opacity=0.75,
                hover_name="parish_name",
                hover_data={"n_barriers": True, "prev_hosp_rate": True, "cluster_label": False},
                labels={"n_barriers": "Barriers", "prev_hosp_rate": "Hosp. rate/100k"},
                title="Healthcare Desert Clusters — DBSCAN",
            )
        else:
            col_map = {
                "Preventable hospitalization rate": "prev_hosp_rate",
                "Physical accessibility (Ap)":      "Ap_score",
                "Virtual accessibility (Av)":       "Av_score",
                "Broadband subscription rate":      "broadband_subscription_rate",
                "Disease burden index":             "disease_burden_index",
                "Poverty rate":                     "poverty_rate",
            }
            col = col_map[map_var]
            fig = px.choropleth_map(
                gdf_plot, geojson=gdf_json,
                locations=gdf_plot.index,
                color=col,
                color_continuous_scale="RdYlBu_r",
                map_style=MAP_STYLE,
                center={"lat": 31.0, "lon": -92.0}, zoom=5.5,
                opacity=0.75,
                hover_name="parish_name",
                hover_data={col: True, "prev_hosp_rate": True},
                title=map_var,
            )

        fig.update_layout(
            height=550, margin=dict(l=0,r=0,t=40,b=0),
            paper_bgcolor=PAPER_BG,
            font=dict(color=FONT_COLOR),
        )
        st.plotly_chart(fig, width='stretch')

    with col2:
        st.markdown("#### Desert parishes")
        desert_df = fm[fm["is_desert"]==1].sort_values("n_barriers", ascending=False)
        for _, r in desert_df.iterrows():
            cluster = int(r.get("dbscan_cluster", -99))
            color   = CLUSTER_COLORS.get(cluster, "#eeeeee")
            label   = CLUSTER_NAMES.get(cluster, "Unknown")
            text_color = FONT_COLOR
            st.markdown(
                f'<div style="background:{color}33;border-left:4px solid {color};'
                f'color:{text_color};padding:6px 10px;margin:4px 0;border-radius:4px;">'
                f'<b>{r["parish_name"]}</b><br>'
                f'<small>{r["n_barriers"]}/6 barriers &bull; {label}</small>'
                f'</div>', unsafe_allow_html=True
            )

        st.divider()
        st.markdown("#### HPSA policy gap parishes")
        gap_df = fm[fm["hpsa_policy_gap_flag"]==1].sort_values("n_barriers", ascending=False)
        for _, r in gap_df.iterrows():
            st.markdown(
                f'<div style="{card_style(*CARD_GAP)}">'
                f'<b>{r["parish_name"]}</b><br>'
                f'<small>{r["n_barriers"]}/6 barriers, 0 HPSA designations<br>'
                f'Hosp. rate: {r["prev_hosp_rate"]:,.0f}/100k</small>'
                f'</div>', unsafe_allow_html=True
            )


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 3: SCENARIO SIMULATION
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📊 Scenario Simulation":
    st.markdown('<div class="main-header">Policy Scenario Simulation</div>', unsafe_allow_html=True)
    st.markdown("Compare the equity impact of broadband expansion vs. clinic placement interventions.")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Baseline Av variance", "2.192", help="Inter-parish variance of virtual accessibility scores")
    with col2:
        st.metric("S1: Broadband expansion", "−1.09%", -1.09, delta_color="inverse",
                  help="Variance reduction — lower = more equitable")
    with col3:
        st.metric("S2: Clinic placement", "−0.33%", -0.33, delta_color="inverse",
                  help="Variance reduction — lower = more equitable")
    with col4:
        st.metric("S3: Combined", "−1.41%", -1.41, delta_color="inverse",
                  help="Variance reduction — lower = more equitable")

    st.info("💡 **Key finding:** Broadband expansion is approximately 3× more effective than clinic placement per intervention unit. "
            "S1 targets the 10 lowest-subscription parishes; S2 adds 5 providers to each of the 3 HPSA policy gap parishes.")

    st.divider()

    scenario_choice = st.radio(
        "Compare scenarios:",
        ["S1 vs Baseline", "S2 vs Baseline", "S3 vs Baseline", "S1 vs S2"],
        horizontal=True,
    )

    col_map_s = {
        "S1 vs Baseline": ("delta_Av_s1", "S1: Broadband expansion"),
        "S2 vs Baseline": ("delta_Av_s2", "S2: Clinic placement"),
        "S3 vs Baseline": ("delta_Av_s3", "S3: Combined"),
        "S1 vs S2":       None,
    }

    if scenario_choice != "S1 vs S2":
        delta_col, label = col_map_s[scenario_choice]
        plot_df = scenario.sort_values(delta_col, ascending=False)

        fig = px.bar(
            plot_df, x="parish_name", y=delta_col,
            color=delta_col,
            color_continuous_scale=["#AAAAAA","#AAAAAA","#2E75B6","#C00000"],
            color_continuous_midpoint=0,
            title=f"Change in Virtual Accessibility (Av) — {label}",
            labels={delta_col: "ΔAv", "parish_name": "Parish"},
            template=PLOT_TEMPLATE,
        )
        fig.update_layout(
            xaxis_tickangle=-45, height=450,
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
            coloraxis_showscale=False,
            font=dict(color=FONT_COLOR),
        )
        fig.add_hline(y=0, line_color=VLINE_COLOR, line_width=1)
        st.plotly_chart(fig, width='stretch')
    else:
        plot_df = scenario
        fig = go.Figure()
        fig.add_trace(go.Bar(name="S1: Broadband", x=plot_df["parish_name"],
                             y=plot_df["delta_Av_s1"], marker_color="#2E75B6"))
        fig.add_trace(go.Bar(name="S2: Clinics", x=plot_df["parish_name"],
                             y=plot_df["delta_Av_s2"], marker_color="#ff7f0e"))
        fig.update_layout(
            template=PLOT_TEMPLATE,
            barmode="group", title="S1 vs S2 — per-parish Av gain comparison",
            xaxis_tickangle=-45, height=450,
            plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
            font=dict(color=FONT_COLOR),
        )
        st.plotly_chart(fig, width='stretch')

    st.markdown("#### Top 10 parishes by Av gain (S3: Combined)")
    top10 = scenario.merge(fm[["parish_fips","broadband_subscription_rate","prev_hosp_rate"]],
                           on="parish_fips") \
                    .sort_values("delta_Av_s3", ascending=False).head(10)
    top10_disp = top10[["parish_name","n_barriers","broadband_subscription_rate",
                         "prev_hosp_rate","Av_base","Av_s3","delta_Av_s3"]].copy()
    top10_disp.columns = ["Parish","Barriers","BB subscription","Hosp. rate/100k",
                           "Av baseline","Av combined","ΔAv"]
    top10_disp["BB subscription"] = (top10_disp["BB subscription"]*100).round(1).astype(str)+"%"
    top10_disp["Hosp. rate/100k"] = top10_disp["Hosp. rate/100k"].map("{:,.0f}".format)
    tbl = top10_disp.reset_index(drop=True)
    if dark_mode:
        tbl = tbl.style.set_properties(subset=None, **{
            "background-color": _INPUT_BG,
            "color": FONT_COLOR,
            "border": f"1px solid {_INPUT_BORDER}",
        }).set_table_styles([
            {"selector": "th",
             "props": [("background-color", SIDEBAR_BG), ("color", FONT_COLOR),
                       ("border", f"1px solid {_INPUT_BORDER}"), ("text-align", "left")]},
            {"selector": "td",
             "props": [("border", f"1px solid {_INPUT_BORDER}")]},
            {"selector": "table",
             "props": [("border-collapse", "collapse"), ("width", "100%")]},
        ])
    st.table(tbl)


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 4: HYPOTHESIS RESULTS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "🔬 Hypothesis Results":
    st.markdown('<div class="main-header">Hypothesis Test Results</div>', unsafe_allow_html=True)
    st.markdown("Formal results for all 6 pre-registered hypotheses (H1–H6). Tests run in Week 4.")

    for _, row in hyp.iterrows():
        supported = "NOT" not in str(row["result"])
        bg     = HYP_PASS_BG     if supported else HYP_FAIL_BG
        border = HYP_PASS_BORDER if supported else HYP_FAIL_BORDER
        icon   = "✔" if supported else "✗"
        p_str  = f"p={row['p_value']:.4f}" if pd.notna(row["p_value"]) else "see RMSE"

        st.markdown(
            f'<div style="background:{bg};border-left:4px solid {border};color:{FONT_COLOR};'
            f'padding:12px 16px;margin:8px 0;border-radius:6px;">'
            f'<b style="color:{border}">{icon} {row["hypothesis"]}: {row["description"]}</b><br>'
            f'<small><b>Test:</b> {row["test"]} &nbsp;|&nbsp; <b>{p_str}</b> &nbsp;|&nbsp; <b>Result:</b> {row["result"]}</small><br>'
            f'<small style="color:{HYP_NOTE_COLOR};">{row["note"]}</small>'
            f'</div>', unsafe_allow_html=True
        )

    st.divider()
    st.markdown("#### Summary")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Hypotheses supported", "2/6", "H3 and H4")
    with col2:
        st.metric("Hypotheses not supported", "4/6", "H1, H2, H5, H6")

    st.markdown("""
    **Note on unsupported hypotheses:** H1 and H5 failed primarily due to low statistical power at
    parish level (N=26 HPSA parishes, N=4 majority-Black rural parishes). H2 showed a direction
    reversal that is a documented parish-centroid scale artifact. H6 found pop_density redundant
    at parish scale. All four are expected to be supported at block-group level (future work).
    """)


# ════════════════════════════════════════════════════════════════════════════════
# PAGE 5: KEY FINDINGS
# ════════════════════════════════════════════════════════════════════════════════
elif page == "📈 Key Findings":
    st.markdown('<div class="main-header">Key Findings — HealthAccessLA</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🏥 Healthcare Desert Detection")
        st.markdown("""
        - **14 parishes** qualify as healthcare deserts (≥3/6 compound barriers)
        - **3 spatially contiguous clusters** identified by DBSCAN
        - **3 HPSA policy gap parishes**: Washington (6/6), St. Helena (5/6), East Carroll (4/6) — all undesignated
        - Desert parishes have **31.4% higher median** preventable hospitalization rate (p=0.0008)
        """)

        st.markdown("### 📡 Broadband as the Dominant Driver")
        st.markdown("""
        - Broadband subscription rate is the **#1 SHAP predictor** (mean |SHAP|=223)
        - Outweighs poverty (12), disease burden (82), and HPSA score (220) combined
        - Low-subscription parishes (West Carroll 63.9%, Richland 68%, East Carroll 67%) drive highest rates
        - High-subscription parishes (W. Baton Rouge 91%, E. Baton Rouge 90%) drive lowest rates
        """)

        st.markdown("### 🎯 Scenario Simulation")
        fig_sc = px.bar(
            x=["S1: Broadband", "S2: Clinics", "S3: Combined"],
            y=[1.09, 0.33, 1.41],
            color=["S1: Broadband", "S2: Clinics", "S3: Combined"],
            color_discrete_sequence=["#2E75B6","#ff7f0e","#C00000"],
            labels={"x":"Scenario","y":"Equity improvement (%)"},
            title="Equity improvement by scenario",
            template=PLOT_TEMPLATE,
        )
        fig_sc.update_layout(showlegend=False, height=250,
                              plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
                              font=dict(color=FONT_COLOR))
        st.plotly_chart(fig_sc, width='stretch')

    with col2:
        st.markdown("### 📊 Model Performance")
        perf_df = pd.DataFrame({
            "Model": ["Baseline (poverty OLS)", "Random Forest", "XGBoost (SHAP)", "Ridge (primary)"],
            "R²": [0.046, 0.322, 0.326, 0.384],
            "RMSE": [1176.7, 991.8, 989.3, 945.1],
        })
        fig_p = px.bar(perf_df, x="Model", y="RMSE",
                       color="Model",
                       color_discrete_sequence=["#AAAAAA","#AAAAAA","#AAAAAA","#2E75B6"],
                       title="LOO-CV RMSE: all 4 models",
                       text="RMSE",
                       template=PLOT_TEMPLATE)
        fig_p.update_traces(texttemplate="%{text:.0f}", textposition="outside")
        fig_p.update_layout(showlegend=False, height=280,
                             plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
                             font=dict(color=FONT_COLOR))
        st.plotly_chart(fig_p, width='stretch')

        st.markdown("### 🔑 SHAP Top 5 Features")
        shap_global = pd.DataFrame({
            "Feature": [FEATURE_LABELS.get(f,f) for f in
                        ["broadband_subscription_rate","max_hpsa_score","median_income",
                         "pop_density_sqkm","total_population"]],
            "Mean |SHAP|": [223.4, 219.9, 210.8, 120.2, 108.1],
        })
        fig_shap = px.bar(shap_global, x="Mean |SHAP|", y="Feature",
                          orientation="h", color="Mean |SHAP|",
                          color_continuous_scale="Blues",
                          title="Global SHAP importance (top 5)",
                          template=PLOT_TEMPLATE)
        fig_shap.update_layout(showlegend=False, height=280, coloraxis_showscale=False,
                                plot_bgcolor=PLOT_BG, paper_bgcolor=PAPER_BG,
                                font=dict(color=FONT_COLOR),
                                yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_shap, width='stretch')

        st.markdown("### 📋 Policy Recommendation")
        st.success("""
        **Priority action:** Expand broadband affordability programs (ACP/Lifeline enrollment) in the 10 lowest-subscription parishes. Broadband produces 3× the equity improvement per intervention unit. **Note: clinic placement has a hard equity ceiling at 8 providers/gap parish — equity worsens beyond this point.** Ridge regression (primary model, R²=0.384) and XGBoost SHAP both confirm broadband subscription rate as the dominant predictor.
        """)
