# HealthAccessLA — Presentation Notes
**RFP HCA-026-005 | CSC 580 | James Henry | Spring 2026**

---

## Slide 1 — Title

- Project: *"A Spatial Analytics and Machine Learning Framework for Mapping Healthcare Access Disparities in Rural Louisiana"*
- Goal: identify **where** Louisiana residents are underserved, **why**, and **what to do about it**
- Uses publicly available federal data — fully reproducible

---

## Slide 2 — The Problem

- Louisiana ranks **49th out of 50** in overall health outcomes
- Crisis is **concentrated in specific rural parishes**, not evenly distributed

**Key numbers:**
- State mean preventable hospitalizations: **3,713 per 100,000** residents
  - *Preventable hospitalization: a hospital admission for a condition that good primary care should have managed before it became an emergency*
- East Carroll Parish: **8,444** — more than double the state average, worst in Louisiana
- **14 parishes** classified as healthcare deserts
- **3 parishes** have no HPSA designation despite being the most underserved

**HPSA (Health Professional Shortage Area):**
- Federal designation that directs rural health funding
- Based on single-variable metrics (e.g., physician-to-population ratio)
- **Does not account for multi-dimensional, compounding barriers** — this is the core policy gap

**The compounding failure (no HPSA despite severe need):**
- East Carroll: 8,444 hospitalizations/100k, 52.5% hypertension rate, 67.2% broadband subscription — **no HPSA**
- Washington Parish: fails all **six** compound barrier indicators — **no HPSA**

---

## Slide 3 — Approach

**KDD Pipeline** *(Knowledge Discovery in Databases)*: raw government data → policy recommendations

Four modules:

| Module | Name | What it does |
|--------|------|-------------|
| 1 | Accessibility Scoring | Converts 9 public data sources into physical & virtual access scores for every parish |
| 2 | Desert Detection | Spatial statistics identify healthcare desert clusters |
| 3 | Outcome Prediction | ML models predict preventable hospitalization rates |
| 4 | Policy Simulation | Simulates 3 interventions and quantifies equity impact |

- All data is **publicly available** — no proprietary databases required
- Fully reproducible on future data releases

---

## Slide 4 — Data Plan

- **9 data sources** integrated into a **64-row × 38-column feature matrix** (one row per Louisiana parish)

**Three critical data quality decisions:**

1. **FCC broadband overcounting** — providers report a census block as "covered" if they *could* serve it, not if anyone is connected
   - Fix: cross-validated FCC availability against Census subscription rates (ACS table B28002-004); corrected 3 parishes

2. **Provider geocoding** — converted all **9,459 primary care providers'** addresses to GPS coordinates for realistic driving distance calculations
   - Skipping this step loses all spatial granularity

3. **Availability ≠ Affordability** — a household that can't pay the monthly internet bill gets zero telehealth benefit
   - Broadband *availability* (FCC): does a cable run past the house?
   - Broadband *affordability* (Census): can the household afford to subscribe?
   - Both are built into the virtual accessibility formula

---

## Slide 5 — Module 1: Accessibility Scoring

**Two scores produced for every parish:**

### Physical Accessibility (Ap) — E2SFCA method
- **E2SFCA** *(Enhanced Two-Step Floating Catchment Area)*: calculates supply-to-demand ratio for each provider within a 60-minute driving catchment, then sums all reachable provider ratios for each parish
- **Gaussian decay weighting**: providers closer to the parish count more; providers at the edge of the 60-min window barely count
- 60-minute threshold chosen by sweeping 30–120 min and selecting most stable value
- Score range: **0.022** (St. Bernard — effectively no access) to **9.497** (St. Charles, near metro)
- Mean across 64 parishes: **1.725**

### Virtual Accessibility (Av) — 2SVCA method
- **2SVCA** *(Two-Step Virtual Catchment Area)*: adjusts physical score by two broadband factors
  - **bₖ** = broadband availability (corrected FCC data)
  - **aₖ** = broadband affordability (Census subscription rate)
  - Av = Ap × bₖ × aₖ

### Delta-A (Δ-A) — Telehealth Equity Deficit
- Gap between physical and virtual access scores
- Large Δ-A: physical and virtual access are well-matched
- Small or negative Δ-A: broadband barriers are suppressing telehealth access below what geography alone predicts

---

## Slide 6 — Module 2: Spatial Analysis

**Are bad outcomes geographically random, or clustered?**

### Global Moran's I
- *Spatial correlation coefficient — value near 1 means high-rate areas neighbor other high-rate areas; near 0 means random*
- Preventable hospitalization rates: **I = 0.313, p < 0.001** (9,999 permutations) → **not random**
- Disease burden: **I = 0.266**
- Physical access scores: not significant at parish level (expected at coarse resolution)

### LISA *(Local Indicators of Spatial Association)*
- Labels each parish by cluster type:
  - **High-High**: high hospitalization rates surrounded by high-rate neighbors → **most urgent intervention zone**
  - **Low-High**: moderate rates surrounded by high-rate neighbors → spillover risk
  - **Low-Low**: low rates surrounded by low rates → well-protected (Baton Rouge metro area)

### Gi-Star Analysis
- Independent spatial method; cross-validates LISA results
- Confirmed 6 hospitalization hotspots
- **Caught a data error**: spatial weight matrix had a non-zero diagonal (each parish listed as its own neighbor) → Caldwell Parish appeared as a false hotspot; fixed by zeroing the diagonal

- **19 broadband coldspot parishes** identified → become Scenario 1 intervention targets in Module 4

---

## Slide 7 — Module 2: Desert Detection

**Definition of a healthcare desert:**
- Parish scores in the worst quartile on **at least 3 of 6** compound barrier indicators

**Six compound barrier indicators:**
1. Low physical accessibility
2. Low virtual accessibility
3. High disease burden
4. Low physician density
5. High poverty rate
6. High uninsured rate

**Clustering methods:**

### DBSCAN *(Density-Based Spatial Clustering of Applications with Noise)*
- Groups desert parishes by geographic proximity
- Epsilon (neighborhood search radius) swept from 75–200 km; **150 km** was the only stable value
- Three geographic clusters: **North Central, Northwest, Northeast Louisiana**
- Four isolated deserts: Washington, St. Helena, Avoyelles, Morehouse

### K-means (K=4)
- Groups parishes by **barrier profile similarity** (not geography)
- **ARI** *(Adjusted Rand Index)* between DBSCAN and K-means ≈ 0 — expected; they optimize different things
- Together: geographic clusters + barrier-profile subgroups

**Critical finding — the three HPSA gap parishes:**
| Parish | Barriers Failed | Hospitalizations/100k | HPSA? |
|--------|----------------|----------------------|-------|
| Washington | 6/6 | 4,756 | No |
| St. Helena | 5/6 | 4,862 | No |
| East Carroll | 4/6 | 8,444 | No |

**This is a systematic failure of the federal designation system.**

---

## Slide 8 — Module 3: Outcome Prediction

**Goal:** predict preventable hospitalization rates from the 38-feature matrix

### Validation Method: LOO-CV *(Leave-One-Out Cross-Validation)*
- Train on 61 parishes, predict the 62nd — rotate 62 times
- Most rigorous approach at this sample size; no data wasted on a held-out test set
- 2 parishes excluded (Cameron, West Feliciana): outcome data suppressed for small-population privacy

**Five models compared:**
- Ridge Regression, LASSO, Random Forest, XGBoost, Spatial Lag

**Key result:** All four model types beat the naive baseline by **15.7–19.7%** RMSE reduction
- *RMSE (Root Mean Square Error): average prediction error in hospitalizations per 100,000*
- *Naive baseline: predict the mean hospitalization rate for every parish*
- A consistent 4-point spread across completely different algorithms = **the patterns are real and model-agnostic**

**Primary model: Ridge Regression** — highest accuracy at N=62 with correlated predictors; L2 regularization improves stability

**Interpretability model: XGBoost** *(Extreme Gradient Boosting)* — used for SHAP analysis

---

## Slide 9 — Module 3: Feature Attribution

**Model performance:**
- Ridge R² = **0.384** — explains 38% of hospitalization rate variance (strong for social science data at this scale)
- Ridge RMSE: 945 vs. baseline 1,177 → **19.7% improvement**
- XGBoost: **15.9% improvement**

### SHAP *(SHapley Additive exPlanations)*
- From cooperative game theory: treats each feature as a player and asks "what is each player's fair contribution to the outcome?"
- Mean absolute SHAP value = average influence of that feature across all 62 parishes
- *Higher SHAP → more influence on predictions*

**Top finding: Broadband subscription rate is #1 — by a clear margin**
- SHAP value: **223**
- Ridge coefficient: **−479** — every 1 percentage-point increase in household broadband subscription predicts **479 fewer preventable hospitalizations** per 100,000
- **Outranks:** HPSA shortage score, median household income, physician density, and disease burden — *combined*

**Why broadband dominates:**
- Broadband enables remote chronic disease management (diabetes, hypertension, obesity)
- These are exactly the conditions that generate preventable hospitalizations when unmanaged
- A patient who can video-call their provider monthly avoids hospitalizations from unmanaged complications

**Consistency check:** ranking holds across both Ridge and XGBoost; both Ap and Av appear in top 10 features

---

## Slide 10 — Module 4: Policy Simulation

**Equity metric:** reduction in **Gini coefficient** of virtual accessibility across all 64 parishes
- *Gini coefficient: measures inequality in a distribution — lower = more equal*

**Three scenarios simulated:**

| Scenario | Intervention | Equity Improvement |
|----------|-------------|-------------------|
| S1 | Raise broadband subscription to 80% in 10 lowest-subscription parishes | **−1.09% Gini** |
| S2 | Add 5 primary care providers to each of 3 HPSA gap parishes | **−0.33% Gini** |
| S3 | Both simultaneously | **−1.41% Gini** |

**Broadband is ~3× more effective than clinic placement per unit of intervention**

**S1 implementation:** enroll residents in existing federal programs:
- **ACP** *(Affordable Connectivity Program)*: subsidizes monthly internet costs for qualifying low-income households
- **Lifeline**: similar FCC subsidy program
- No new infrastructure required

**Key sensitivity findings:**
- Even at 70% subscription target, broadband already outperforms S2 at *any* clinic count — the advantage is not threshold-dependent
- Equity worsens beyond **10 clinics per gap parish** — flooding a small-population parish creates a statistical outlier that widens the distribution
- East Carroll gains the most from S3: **Δ-Av = +0.391** (largest single-parish improvement)

---

## Slide 11 — Validation

- All 6 hypotheses **pre-registered** before analysis (prevents cherry-picking)

**Load-bearing results:**
- **H3:** Desert parishes have **31.4% higher** median hospitalization rates, **p = 0.0008** — validates the compound-barrier classification
- **H4:** Ap and Av reduce Ridge RMSE by 19.7% and appear in top SHAP features — validates Module 1 added real predictive value

**Four unsupported hypotheses — why:**
- Root cause: **N = 64 is not enough statistical power** to detect moderate-sized effects
- H1: only 26 HPSA parishes → small subgroup within a small dataset
- H2: direction reversal = **MAUP** *(Modifiable Areal Unit Problem)* — real effects at neighborhood level can reverse when averaged to parish level
- H5: only 4 qualifying majority-Black parishes
- H6: removing population density slightly improves RMSE — rurality is already captured by correlated features

**These are null results due to statistical power, not evidence of absence.** Expected to emerge at census tract/block-group level where N is in the thousands.

---

## Slide 12 — Dashboard

- **Streamlit** interactive web dashboard — Python library that converts a data script into a web app; no web development required
- **Five pages:** Parish Explorer, Desert Cluster Map, Scenario Simulation, Hypothesis Results, Key Findings

**Most useful pages for policymakers:**

- **Parish Explorer:** select any of 64 parishes → see SHAP drivers of that parish's hospitalization rate, comparison to neighbors, policy scenario impact
- **Desert Cluster Map:** interactive **Folium choropleth** — toggle between 7 variables, zoom, click parishes, see HPSA gap parishes relative to desert clusters

**To run:** `pip install` four packages, then `streamlit run Dashboard.py`

---

## Slide 13 — Summary (Five Findings)

1. **Broadband subscription is the #1 modifiable predictor** — SHAP 223, Ridge coefficient −479/percentage-point; consistent across two model types; outweighs poverty + disease burden + federal shortage scores combined; it is a direct policy lever

2. **14 desert parishes** in 3 DBSCAN clusters; 3 parishes (Washington, St. Helena, East Carroll) urgently need HPSA designation review

3. **Spatial signal is real and multi-method convergent** — desert parishes have 31.4% higher hospitalization rates; Gi-star, LISA, and DBSCAN independently identify the same northeast Louisiana corridor

4. **All 4 models achieve 15–20% RMSE reduction** — model-agnostic signal; patterns are in the data, not the algorithm

5. **Clinic placement hits a hard equity ceiling at 8 per gap parish** — beyond that, equity worsens; broadband at 70% already beats S2; recommendation: **ACP/Lifeline enrollment first, then targeted clinic placement in the 3 HPSA gap parishes**

---

## Slide 14 — Conclusions & Future Work

**What was delivered:**
- Complete reproducible KDD pipeline: 5 sequential Jupyter notebooks, 31 output files, full data acquisition log
- Anyone can rerun on next year's data releases in hours

**Most immediately actionable finding:**
- HPSA policy gap — updating Washington, St. Helena, and East Carroll's designation is **an administrative process managed by HRSA** *(Health Resources and Services Administration)*
  - No new legislation or funding required — only a review
  - Designation unlocks: NHSC loan repayment for providers, J-1 visa waiver slots, enhanced Medicare/Medicaid reimbursement

**Most surprising finding:**
- Broadband subscription dominates as a predictor — policy has focused on clinic construction for decades; simulation says **broadband is ~3× more effective per intervention dollar**

**Three future work directions:**
1. **Block-group level** — replace N=64 with thousands of data points; resolves 4 underpowered hypotheses
2. **FTE-weighted provider supply** — replace assumption that every provider = 1 unit of capacity regardless of hours worked
3. **Expanded racial disparity analysis** — requires block-group data; only 4 qualifying majority-Black parishes exist at parish scale

---

## Q&A Quick Reference

| Question | Key Answer |
|----------|-----------|
| Why parish level? | Finest granularity for publicly released hospitalization rates without suppression; tract level requires data-sharing agreement with Louisiana DoH |
| Why R² = 0.384 only? | Social outcomes have many unmeasured confounders; 0.384 with 62 data points is strong; LOO-CV confirms generalization, not overfitting |
| What does ACP enrollment cost? | ACP provides up to $30/month per household (federally funded); outreach cost is modest vs. clinic construction ($2–5M per site) |
| Why Ridge over XGBoost as primary? | At N=62 with correlated predictors, Ridge L2 regularization is more stable; XGBoost needs more data to avoid overfitting; Ridge achieves higher LOO-CV R² |
| Are the 3 HPSA gap parishes getting any federal support? | Some (FQHC, Medicaid, rural grants) — but HPSA specifically unlocks NHSC loan repayment, J-1 visa waivers, and enhanced reimbursement, all missing from these 3 parishes |
