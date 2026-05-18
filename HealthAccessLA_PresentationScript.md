# HealthAccessLA — Presentation Script
**RFP HCA-026-005 | CSC 580 | James Henry | Spring 2026**

*Estimated total runtime: 18–22 minutes. Slide cues are marked with* **[SLIDE X]**.
*Pause markers are noted as* **[pause]**. *Transitions are italicized.*

---

## [SLIDE 1] — Title

Good [morning / afternoon] everyone. My name is James Henry, and the project I'm presenting today is called HealthAccessLA.

The full title is "A Spatial Analytics and Machine Learning Framework for Mapping Healthcare Access Disparities in Rural Louisiana." That's a mouthful, so let me give you the short version: we used publicly available federal data and a suite of data science methods to figure out where Louisiana residents are being left behind when it comes to getting healthcare — and more importantly, *why* — and *what to actually do about it.*

This is RFP project HCA-026-005, submitted for CSC 580, Data Mining, here at Louisiana Tech.

Let's get into it.

*[advance to Slide 2]*

---

## [SLIDE 2] — The Problem *(~2 min)*

Louisiana has a serious health problem — and it's not a secret. The state ranks 49th out of 50 in overall health outcomes. But the headline number hides something important: the crisis isn't spread evenly. It's concentrated in specific rural parishes, and it's getting worse in the places that can least afford it.

Look at the four numbers on this slide. **[pause]**

The state mean for preventable hospitalizations — meaning hospital admissions for conditions that good primary care should have caught and managed before they became emergencies — is 3,713 per 100,000 residents. That's already bad. Now look at East Carroll Parish: 8,444. More than double the state average, and the worst in Louisiana.

We identified **14 parishes** severe enough to classify as healthcare deserts by our analysis. And we found **3 parishes** with a specific policy problem I'll come back to repeatedly: they have no federal Health Professional Shortage Area designation — HPSA for short — despite being among the most underserved places in the state. HPSA designation is how the federal government identifies which areas need rural health funding. If you're not on the list, the money doesn't reach you.

The bottom of this slide tells you why that's happening. East Carroll has 8,444 hospitalizations per hundred thousand, a 52.5% hypertension rate, and only 67.2% of households subscribed to broadband — and it has *no* HPSA designation. Washington Parish fails on every single compound barrier we measured — all six — and is also not designated. The HPSA system uses single-variable metrics like physician-to-population ratios. It doesn't see multi-dimensional compounding. That's the gap this project is built to fill.

*[advance to Slide 3]*

---

## [SLIDE 3] — Approach *(~1.5 min)*

The analytical approach is a four-module pipeline — what's called a KDD pipeline, for Knowledge Discovery in Databases. Raw government data goes in one end; policy recommendations come out the other.

**Module 1** — Accessibility Scoring — takes nine public data sources and converts them into two scores for every Louisiana parish: a physical accessibility score measuring how easy it is to drive to a primary care provider, and a virtual accessibility score measuring whether residents can actually access telehealth. The methods are called 2SFCA and 2SVCA — I'll explain both in detail on the next few slides.

**Module 2** — Desert Detection — takes those scores and uses spatial statistics to identify which parishes cluster together as healthcare deserts. We used four spatial methods — LISA, Gi-star, DBSCAN, and K-means — and cross-validated them against each other.

**Module 3** — Outcome Prediction — trains five machine learning models to predict preventable hospitalization rates and uses a technique called SHAP to rank which features are driving bad outcomes.

**Module 4** — Policy Simulation — uses those model insights to simulate three policy interventions and quantify which one moves the equity needle furthest.

Everything in this pipeline runs on publicly available data. That matters for reproducibility, and it matters for adoption — policymakers can rerun this on next year's data without needing proprietary databases.

*[advance to Slide 4]*

---

## [SLIDE 4] — Data Plan *(~1.5 min)*

Nine data sources. No single federal database contains everything we need, so we had to integrate them carefully.

The table walks through each source — what it contains and the key decision we made when incorporating it. I want to flag three data quality issues that shaped the analysis.

First: the FCC's Broadband Data Collection overstates rural internet coverage. Providers report a census block as covered if they *could* serve it, not if any household is actually connected. We cross-validated FCC availability data against Census subscription rates — from ACS table B28002-004 — and corrected three parishes where the discrepancy was large enough to affect our results.

Second: we geocoded all 9,459 primary care providers. That means converting every provider's street address into GPS coordinates so we can calculate realistic driving distances to each parish centroid. If you skip this step and just use county-level provider counts, you lose all the spatial granularity.

Third — and this is conceptually important: we separated broadband *availability* from broadband *affordability*. The FCC tells you whether a cable runs past a house. The Census tells you whether the household can afford to subscribe. A household that can't pay the monthly bill gets zero telehealth benefit, regardless of what the coverage map shows. We built both into the virtual accessibility formula.

The result of all nine sources: a 64-row by 38-column feature matrix. One row for each Louisiana parish, 38 variables per parish. That's the foundation for everything that follows.

*[advance to Slide 5]*

---

## [SLIDE 5] — Module 1: Accessibility Scoring *(~2 min)*

Module 1 produces two scores. Let me walk through each.

**Physical accessibility — Ap** — uses the Enhanced Two-Step Floating Catchment Area method, or E2SFCA. Here's the intuition: for each primary care provider, we draw a 60-minute driving catchment zone and ask how many potential patients live within it. That gives us a supply-to-demand ratio for each provider. Then for each parish centroid, we sum all the provider ratios reachable within 60 minutes — but we weight them by distance, using what's called Gaussian decay. Providers right next to a parish count fully; providers at the far edge of the catchment window barely count at all.

We chose 60 minutes as the threshold by running a sweep from 30 to 120 minutes and selecting the value with the most stable results across parishes. The correlation between Ap and hospitalization rates is not significant at the parish level — and that's expected. We're averaging over very large geographic units. The method is sound; it's the resolution that's coarse.

**Virtual accessibility — Av** — follows the 2SVCA formula from Wang et al. 2023. It takes the physical score and adjusts it by two broadband factors: availability — bₖ, from the corrected FCC data — and affordability — aₖ, the Census subscription rate. Multiply them together, and you get a score that reflects not just whether broadband exists, but whether people are actually using it.

The gap between the two scores — we call it delta-A — quantifies the telehealth equity deficit. Where delta-A is large, physical and virtual access are well-matched. Where it's small or negative, broadband barriers are suppressing telehealth access below what geography alone would predict.

The four callout numbers at the bottom ground this in real data. Physical access scores range from 0.022 in St. Bernard — effectively no access — to 9.497 in St. Charles, which is adjacent to a well-served metro area. The mean across all 64 parishes is 1.725.

*[advance to Slide 6]*

---

## [SLIDE 6] — Module 2: Spatial Analysis *(~2 min)*

Module 2 asks: are bad health outcomes geographically random, or do they cluster? And if they cluster, exactly where?

We start with **Global Moran's I** — think of it as a spatial correlation coefficient. A value near 1 means high-rate parishes tend to neighbor other high-rate parishes. A value near 0 means random. Ours is 0.313 for preventable hospitalization rates, with p less than 0.001 across 9,999 permutations. Three stars. That is not random. Disease burden shows the same pattern at I equals 0.266. Physical access scores don't reach significance at parish level — and again, that's the expected consequence of working at this coarse resolution.

**LISA** — Local Indicators of Spatial Association — zooms in and labels each parish by cluster type. The three rows in the table correspond to: High-High, meaning a parish with high hospitalization rates surrounded by other high-rate parishes — that's your most urgent intervention zone; Low-High, moderate rates but surrounded by high-rate neighbors — a spillover risk; and Low-Low, low rates surrounded by low rates — the well-protected areas around the Baton Rouge metro.

The **Gi-star** analysis on the right column cross-validates LISA with an independent method. It confirmed six hospitalization hotspots — but not before we caught a data error. The spatial weight matrix had a non-zero diagonal, meaning each parish was inadvertently listed as its own neighbor. Caldwell Parish looked like a hotspot because of this artifact. After zeroing the diagonal, Caldwell drops out. That's exactly why we run multiple spatial methods: they catch each other's errors.

The 19 broadband coldspot parishes listed at the bottom become the intervention targets for Scenario 1 in Module 4.

*[advance to Slide 7]*

---

## [SLIDE 7] — Module 2: Desert Detection *(~1.5 min)*

Now that we know spatial patterns exist, we need a formal definition of a healthcare desert.

We defined it this way: a parish is a healthcare desert if it scores in the worst quartile on at least **three of six** compound barrier indicators. The six indicators are low physical accessibility, low virtual accessibility, high disease burden, low physician density, high poverty rate, and high uninsured rate. The number in parentheses after each parish name — Claiborne(5), for example — is the number of barriers that parish fails.

**DBSCAN** — Density-Based Spatial Clustering of Applications with Noise — groups the desert parishes by geographic proximity. The key parameter is epsilon, the neighborhood search radius. We swept from 75 to 200 kilometers and found that 150 km was the only value producing stable, interpretable clusters. Three clusters emerge: North Central, Northwest, and Northeast Louisiana. Parishes that don't fit any cluster — Washington, St. Helena, Avoyelles, and Morehouse — become isolated deserts.

**K-means** with K equals 4 runs independently on the feature vectors, grouping parishes by barrier profile similarity rather than geography. The Adjusted Rand Index — ARI — between DBSCAN and K-means is near zero, which is expected and correct. They're optimizing different things. Together they give us both geographic clusters and barrier-profile subgroups.

Now look at the warning row at the bottom. **[pause]**

Washington Parish fails all six barriers and has 4,756 preventable hospitalizations per hundred thousand. St. Helena fails five of six at 4,862. East Carroll fails four of six at 8,444. None of the three has an HPSA designation. The federal funding system is passing over the three most severely underserved parishes we identified. That's not an edge case — that's a systematic failure.

*[advance to Slide 8]*

---

## [SLIDE 8] — Module 3: Outcome Prediction *(~1.5 min)*

Module 3 builds machine learning models to predict preventable hospitalization rates from our 38-feature matrix.

We used **Leave-One-Out Cross-Validation** — LOO-CV. The process: train on 61 parishes, predict the 62nd, then rotate. Repeat 62 times. This is the most rigorous validation we can do at this sample size without wasting data on a held-out test set. Two parishes — Cameron and West Feliciana — are excluded because their outcome data are suppressed by the data provider for small-population privacy protection.

Four model types were compared. All four beat the naive baseline — predicting the mean hospitalization rate for every parish — by between 15.7% and 19.7% in RMSE reduction. Root Mean Square Error is the average prediction error in the original units: hospitalizations per hundred thousand.

That four-point spread across four completely different algorithms is the key signal here. It means the predictive patterns in the data are real and model-agnostic. One algorithm getting lucky doesn't explain a consistent result across Ridge Regression, LASSO, Random Forest, XGBoost, and spatial lag models.

**Ridge Regression** — a linear model with regularization — is the primary model because it achieves the highest accuracy at N equals 62 with correlated predictors. **XGBoost** — Extreme Gradient Boosting — is the interpretability model: it supports SHAP analysis, which is the next slide.

*[advance to Slide 9]*

---

## [SLIDE 9] — Module 3: Feature Attribution *(~2 min)*

This is arguably the most important slide in the deck.

The four callouts confirm the model results. Ridge R-squared equals 0.384 — the model explains 38% of the variance in hospitalization rates across 62 parishes. For social science data at this scale, with many unmeasured confounders, that's meaningful. Ridge RMSE of 945 versus a baseline of 1,177 is that 19.7% improvement. XGBoost comes in at 15.9% — slightly lower accuracy, but we keep it for SHAP.

**SHAP** stands for SHapley Additive exPlanations. The idea comes from cooperative game theory: treat each feature as a player in a team and ask what's each player's fair contribution to the outcome. The mean absolute SHAP value for each feature — shown in the bar chart — tells us how much that feature shifts predictions across all 62 parishes on average. Taller bar, more influence.

**Broadband subscription rate is number one. By a clear margin.** SHAP value 223. For context, the Ridge coefficient for broadband subscription is negative 479 — every one-percentage-point increase in the fraction of households subscribed predicts 479 fewer preventable hospitalizations per hundred thousand residents. That is an enormous effect size.

It outranks the HPSA shortage score. It outranks median household income. It outranks physician density and disease burden. *Combined.*

Why? Our interpretation: broadband enables remote management of chronic conditions — diabetes, hypertension, obesity — which are exactly the conditions that generate preventable hospitalizations when they go unmanaged. Rural Louisiana has very high prevalence of all three. A patient who can video-call their provider monthly doesn't need to be hospitalized for a complication that built up over six months of no contact.

The note at the bottom confirms consistency: this ranking holds across both Ridge and XGBoost. And both Ap and Av appear in the top 10, validating that our Module 1 work added real predictive value beyond what existing government metrics already captured.

*[advance to Slide 10]*

---

## [SLIDE 10] — Module 4: Policy Simulation *(~2 min)*

Module 4 turns findings into policy scenarios.

We simulated three interventions.

**Scenario 1 — Broadband expansion:** raise subscription rates to 80% in the 10 parishes with the lowest current subscription rates. In practice, this means enrolling residents in the Affordable Connectivity Program — ACP — which subsidizes monthly internet costs for qualifying low-income households, or Lifeline, a similar FCC program. This is entirely achievable through existing federal infrastructure; it doesn't require building anything new.

**Scenario 2 — Clinic placement:** add five new primary care providers to each of the three HPSA policy-gap parishes — Washington, St. Helena, and East Carroll — and recalculate the physical accessibility score.

**Scenario 3 — Combined:** run both simultaneously.

The equity metric is the reduction in the Gini coefficient of virtual accessibility across all 64 parishes. Lower Gini means more equal distribution of telehealth access.

**S1 reduces the equity gap by 1.09%. S2 by 0.33%. S3 by 1.41%.** Broadband is roughly three times more effective than clinic placement per unit of intervention.

Two sensitivity findings matter. First, even at a 70% subscription target — below the S1 target of 80% — broadband already outperforms S2 at any clinic count. The broadband advantage is not threshold-dependent. Second — and this is counterintuitive — equity actually *worsens* beyond 10 clinics per gap parish. When you flood a small-population desert parish with clinics, its Av score becomes a statistical outlier, which widens the distribution rather than narrowing it. More clinics is not always better.

East Carroll gains the most from the combined scenario: a delta-Av of positive 0.391, the largest single-parish improvement in the analysis.

*[advance to Slide 11]*

---

## [SLIDE 11] — Validation *(~1.5 min)*

We pre-registered all six hypotheses before running the analysis. This is a standard scientific practice to prevent cherry-picking — you commit to what you're testing before you see the outcome.

**H3 and H4 are the load-bearing results.**

H3: desert parishes have 31.4% higher median hospitalization rates, p equals 0.0008. This validates the entire desert-detection methodology. If the compound-barrier classification predicted nothing about health outcomes, the method would be meaningless. It predicts a lot.

H4: our accessibility scores — Ap and Av — reduce Ridge RMSE by 19.7% and appear in the top SHAP features. This validates that Module 1 added something real beyond what existing government variables already capture.

The four unsupported hypotheses all share the same root cause: **64 data points is not enough statistical power to detect moderate-sized effects.** H1 tests only the 26 HPSA parishes — a small subgroup within an already small dataset. H2's direction reversal is a known artifact of coarse geographic aggregation called the Modifiable Areal Unit Problem — effects that are real at the neighborhood level can reverse when you average them to the parish level. H5 has only four qualifying majority-Black parishes. H6 finds that removing population density slightly improves RMSE because rurality is already captured by correlated features.

These are null results due to statistical power, not evidence of absence. All four are expected to emerge when this analysis moves to census tract or block-group level, where N is in the thousands rather than the sixties.

*[advance to Slide 12]*

---

## [SLIDE 12] — Dashboard *(~1 min)*

The primary deliverable for non-technical stakeholders is an interactive Streamlit dashboard. Streamlit is a Python library that turns a data script into a web application — no web development required to run or extend it.

Five pages, one for each module plus a summary.

**Parish Explorer** is the most useful for policymakers. You pick any of the 64 parishes from a dropdown, and the app shows you: which features are driving that parish's hospitalization rate above or below the mean, according to SHAP; how the parish compares to its neighbors; and exactly how much each of the three policy scenarios would improve that specific parish's virtual accessibility.

**Desert Cluster Map** is an interactive Folium choropleth — you can toggle between seven different variables as the fill color, zoom in, click individual parishes, and see where the three HPSA policy-gap parishes sit relative to the desert clusters.

The remaining three pages — Scenario Simulation, Hypothesis Results, and Key Findings — correspond directly to Modules 4, validation, and the summary you're about to see.

To run it: four pip installs, then `streamlit run Dashboard.py` from the project root.

*[advance to Slide 13]*

---

## [SLIDE 13] — Summary *(~1.5 min)*

Five findings.

**Number one:** Broadband subscription is the single most important modifiable predictor of preventable hospitalization rates. SHAP of 223, Ridge coefficient of negative 479 per percentage-point of subscription. Consistent across two model types. It outweighs poverty, disease burden, and federal shortage scores combined. And — critically — it's a policy lever. Unlike geography or age structure, subscription rates can be changed through targeted subsidy programs.

**Number two:** Fourteen desert parishes in three DBSCAN clusters, confirmed stable. K-means adds barrier profile subgrouping so policy can be tailored by cluster type. Three parishes — Washington, St. Helena, East Carroll — urgently need HPSA designation review.

**Number three:** The spatial signal is real and multi-method convergent. Desert parishes have 31.4% higher hospitalization rates. Gi-star, LISA, and DBSCAN independently identify the same northeast Louisiana corridor as highest risk.

**Number four:** All four models achieve 15 to 20 percent RMSE reduction. Model-agnostic signal. The patterns are in the data, not the algorithm.

**Number five:** Clinic placement hits a hard equity ceiling at 8 per gap parish — beyond that, equity worsens. Broadband at 70% subscription already beats S2 at its maximum. The recommendation is clear: ACP and Lifeline enrollment first, then targeted clinic placement in the three HPSA gap parishes.

*[advance to Slide 14]*

---

## [SLIDE 14] — Conclusions & Future Work *(~1 min)*

To close.

This project delivered a complete, reproducible KDD pipeline: five sequential Jupyter notebooks, 31 output files, a full data acquisition log. Anyone with the same software environment can re-run the full analysis on next year's data releases in a matter of hours.

The most immediately actionable finding is the HPSA policy gap. Updating Washington, St. Helena, and East Carroll's designation status is an administrative process managed by HRSA — the Health Resources and Services Administration. It doesn't require new legislation or new funding. It requires a review, supported by the evidence this project provides.

The most surprising finding is the dominance of broadband subscription as a predictor. Policy has focused on clinic construction for decades. Our simulation says broadband is roughly three times more effective per intervention dollar. That's worth examining seriously.

Three directions for future work. Moving to block-group level would replace N equals 64 with thousands of data points, recovering the spatial signal and resolving the four underpowered hypotheses. FTE-weighted provider supply — replacing the current assumption that every provider equals one unit of capacity regardless of hours worked — would improve Module 1 accuracy. And expanded racial disparity analysis requires block-group level majority-Black population data, since only four qualifying parishes exist at the parish scale.

Thank you. I'm happy to take questions.

---

## Q&A Preparation Notes

**"Why parish level instead of census tract?"**
Parish-level data is the finest granularity at which preventable hospitalization rates are publicly released without suppression. Moving to tract level requires either a data-sharing agreement with the Louisiana Department of Health or a modeled estimate. That's the highest-priority future work.

**"Why is R² only 0.384?"**
Social outcomes are driven by many factors outside any model — individual behavior, weather events, hospital quality, insurance coverage decisions. An R² of 0.384 with 62 data points and 38 features is strong evidence of real signal. The LOO-CV validation confirms it generalizes rather than overfitting.

**"What does ACP enrollment actually cost?"**
ACP provides up to $30/month per qualifying household; the federal government funds it. The administrative cost of outreach and enrollment is modest compared to clinic construction, which runs $2–5 million per site. This is part of why S1 dominates S2 in the simulation.

**"Why did you use Ridge as primary instead of XGBoost?"**
At N = 62 with correlated predictors, Ridge's L2 regularization is more stable than tree-based methods. XGBoost requires more data to avoid overfitting. Ridge achieves higher LOO-CV R² at this sample size while remaining fully interpretable through its coefficients.

**"Are the three HPSA gap parishes getting any federal support at all?"**
They receive some support through other programs — FQHC funding, Medicaid, and general rural health grants — but HPSA designation specifically unlocks National Health Service Corps loan repayment for providers, J-1 visa waiver slots for international providers, and enhanced Medicare/Medicaid reimbursement. All three are missing from Washington, St. Helena, and East Carroll.
