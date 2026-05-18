
---

## Week 5 Extended Analysis Results

### New Findings from 5_-_ExtendedAnalysis.ipynb

**2SFCA Catchment Sensitivity (d₀ sweep 30–120 min):**
No catchment threshold produces significant ρ(Ap, hosp_rate) at parish level (range: −0.004 to +0.175, all p>0.16). Confirms scale-dependency as a fundamental limitation of parish-centroid 2SFCA. d₀=60 min retained as best balance of pair coverage (9.2%) and score variance (CV=0.717). Output: `louisiana_catchment_sensitivity.csv`

**Getis-Ord Gi* (corrected diagonal):**
- Hospitalization hotspots (corrected): 6 parishes — East Carroll, West Carroll, Richland, Madison, Morehouse, Bienville. Caldwell was false positive in uncorrected analysis.
- Broadband subscription coldspots: 13 parishes — exactly matching S1 scenario intervention targets.
- Washington and St. Helena appear as broadband hotspots (surrounded by lower-subscription neighbors) — their barriers are physical access and disease burden, not broadband clustering.
Output: `louisiana_gi_results.csv`

**DBSCAN Sensitivity + K-means:**
- eps sweep (75–200 km): eps=150 km is the unique stable point producing 3 interpretable clusters.
- Barrier threshold sensitivity: threshold=3 is the natural inflection (14→5 parishes at threshold 3→4).
- K-means K=4 (silhouette=0.296): ARI≈0 vs DBSCAN (expected — complementary methods). DBSCAN=geographic proximity; K-means=barrier profile similarity.
Output: `louisiana_desert_clusters.csv` (updated with kmeans_k3, kmeans_k4 columns)

**Multi-Model Comparison:**
| Model | R² (LOO-CV) | RMSE | RMSE Reduction |
|-------|-------------|------|----------------|
| Baseline (poverty OLS) | 0.046 | 1,176.7 | — |
| Ridge regression (PRIMARY) | 0.384 | 945.1 | 19.7% |
| Random Forest | 0.322 | 991.8 | 15.7% |
| XGBoost (interpretability) | 0.326 | 989.3 | 15.9% |
| XGBoost + spatial lags | 0.326 | 988.8 | 16.0% |

Ridge outperforms XGBoost at N=62. All 4 non-baseline models within 4 RMSE points — signal is model-agnostic. Ridge adopted as primary model; XGBoost retained for SHAP.

**Scenario Sensitivity:**
- S1 (broadband target sweep): Monotonic improvement from −0.12% (60% target) to −1.59% (95%). 70% target already exceeds S2 maximum.
- S2 (clinic count sweep): Hard ceiling at 8 clinics/parish (−0.35%). Equity worsens beyond 10 — small-population gap parishes become high-Av outliers increasing inter-parish variance.
- Breakeven: S1 at 80% CANNOT be matched by any S2 clinic count.
Output: `louisiana_s1_sensitivity.csv`, `louisiana_s2_sensitivity.csv`, `scenario_sensitivity.png`

### Documents Updated from Extended Analysis
- `RFP5_HealthAccessLA_Proposal.docx` — Ridge as primary model throughout; Gi* added to A3; S2 ceiling in A3/A8; catchment sensitivity in A6
- `HealthAccessLA_Presentation.pptx` — Slide 8 updated to multi-model comparison table; slide 10 updated with S2 ceiling callout
- `Week5_Canvas_Page.html` — Modeling direction updated with Ridge primary
- `app.py` — Key Findings model bar updated to show all 5 models
- `louisiana_model_performance.csv` — Updated with all 5 models
