# AgriPredict-AI — Phase 3 Targeted Experiment Report: Dynamic Monsoon Onset & Lag Decoupling

**Document ID**: AGRI-EXP-ONSET-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/prediction_error_and_data_audit/`  
**Primary Baseline**: Six-District Thermal Ridge (`candidate_six_district_thermal`, $\alpha = 100.0$)  
**Targeted Hypothesis**: Does incorporating authentic dynamic monsoon onset day or decoupling the rolling lag from the feature matrix $X$ alleviate anchor hysteresis and improve out-of-fold yield prediction?  

---

## 1. Motivation & Agronomic Basis

The Phase 1 and Phase 2 error audits revealed that **almost 50% of cumulative absolute prediction error** stems from 4 macroeconomic/climatic shock years:
- **Drought / Pest Crashes (2014 & 2019)**: Delayed monsoon onset truncated the vegetative window and triggered severe pink bollworm infestations. The model overpredicted yields because the 3-year anchor carried prior bumper yields.
- **Post-Drought Surges (2016 & 2020)**: Prompt monsoon onset and ideal rainfall distribution drove bumper harvests, but the model underpredicted yields because the 3-year anchor was depressed by prior slump years.

To test whether genuine phenological timing can break this anchor lag without resorting to synthetic simulations, we extracted the **authentic dynamic monsoon onset day** from all 28 years (1997–2024) of daily gridded IMD rainfall binary grids (`ind1997_rfp25.grd` to `ind2024_rfp25.grd`).

### Onset Definition:
Following ICAR-CICR rainfed vertisol guidelines for Vidarbha, sowing onset is defined as the first day post-June 1 where cumulative district rainfall reaches $\ge 50$ mm with active rainfall.
- **Normal years**: Onset occurs around Day 12 to 18 (June 12–18).
- **2014 (Crash year)**: Onset was severely delayed to Day 37 (July 7 in Akola) and Day 42 (July 12 in Buldhana).
- **2020 (Bumper year)**: Onset occurred on schedule at Day 11–13 (June 11–13).

---

## 2. Experimental Candidate Formulations

All candidates were evaluated across the identical **13 expanding chronological folds (2011–2023, $N = 78$ test observations, 0 excluded)**:

1. **Baseline Thermal Ridge ($\alpha=100$)**:
   - 37 features (Base 35 + `extreme_heat_ratio` + `diurnal_range_kharif`).
   - Delta formulation: $\hat{y} = \text{anchor}_{3\text{yr}} + \text{Ridge}(X)$.
2. **Monsoon Onset Ridge ($\alpha=100$)**:
   - Baseline features + `monsoon_onset_june_day` (38 features).
3. **Monsoon Delay Interaction Ridge ($\alpha=100$)**:
   - Baseline features + `monsoon_onset_june_day` + `delayed_onset_indicator` ($>25$ days) + `onset_vegetative_interaction` (40 features).
4. **Decoupled Lag Monsoon Ridge ($\alpha=100$)**:
   - Removes `rolling_3yr_yield_mean_kg_ha` from the feature matrix $X$ so Ridge predicts the delta based strictly on environmental deviations rather than collinear lag terms.
5. **Monsoon Onset Ridge ($\alpha=50$)**:
   - Lower regularization to allow larger predicted deltas during extreme shock years.

---

## 3. Comparative Benchmark Results

| Candidate Configuration | Feature Count | $\alpha$ | Chronological CV MAE (kg/ha) | RMSE (kg/ha) | WAPE (%) | $R^2$ | Bias (kg/ha) | Within $\pm 10\%$ | Within $\pm 20\%$ | High-Yield MAE | Low-Yield MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Decoupled Lag Monsoon Ridge** | 38 | 100.0 | **104.56** | **137.98** | **32.22%** | **0.2319** | -24.09 | 19.2% | 35.9% | 156.21 | 85.73 |
| **Baseline Thermal Ridge (Sole Frontend)** | **37** | **100.0** | **104.75** | **138.10** | **32.28%** | **0.2305** | **-24.66** | **20.5%** | **35.9%** | **156.58** | **84.47** |
| **Monsoon Onset Ridge** | 38 | 100.0 | 105.22 | 138.76 | 32.42% | 0.2232 | -25.20 | 19.2% | 33.3% | 158.21 | 85.37 |
| **Monsoon Delay Interact Ridge** | 40 | 100.0 | 105.37 | 138.95 | 32.47% | 0.2211 | -25.59 | 17.9% | 32.1% | 159.24 | 85.07 |
| **Monsoon Onset Ridge ($\alpha=50$)** | 38 | 50.0 | 106.04 | 138.66 | 32.68% | 0.2244 | -27.89 | 14.1% | 34.6% | 158.72 | 85.76 |

---

## 4. Hypothesis Testing & Statistical Significance

### Paired Sample Tests ($N = 78$ paired test errors):
- Baseline MAE: **$104.75$ kg/ha**
- Monsoon Onset Ridge MAE: **$105.22$ kg/ha**
- Mean difference ($e_{\text{base}} - e_{\text{onset}}$): **$-0.47\text{ kg/ha}$**
- Paired $t$-test: $t = -1.359$, **$p = 0.1780$** (two-sided)
- Wilcoxon signed-rank test: $W = 1360.0$, **$p = 0.3686$**

*Verdict*: The dynamic monsoon onset feature does not yield a statistically significant improvement over Baseline Thermal Ridge ($p > 0.05$).

### District-Level Breakdown:
| District | Baseline Thermal Ridge MAE (kg/ha) | Monsoon Onset Ridge MAE (kg/ha) | Delta (Advantage) |
|---|---|---|---|
| **Akola** | 69.39 | 69.67 | -0.28 |
| **Amravati** | 161.47 | 161.33 | +0.14 |
| **Buldhana** | 128.38 | 129.88 | -1.49 |
| **Nagpur** | 70.46 | 71.18 | -0.72 |
| **Wardha** | 104.75 | 104.70 | +0.05 |
| **Washim** | 94.04 | 94.57 | -0.53 |

---

## 5. 2024 Operational Checkpoint ($N=6$)

| Candidate | 2024 MAE (kg/ha) | 2024 RMSE (kg/ha) | 2024 WAPE (%) |
|---|---|---|---|
| **Baseline Thermal Ridge ($\alpha=100$)** | 119.84 | 138.57 | 28.56% |
| **Monsoon Onset Ridge ($\alpha=100$)** | 119.97 | 138.90 | 28.60% |
| **Monsoon Onset Ridge ($\alpha=50$)** | 117.40 | 136.21 | 27.98% |

---

## 6. Analytical Conclusion & Final Architectural Decision

### Why Meteorological Predictors Encounter an Accuracy Ceiling:
1. **The Weather-Yield Variance Ceiling**: In rainfed cotton systems in Vidarbha, meteorological variables account for approximately **$23–25\%$ of temporal yield variance** ($R^2 \approx 0.23$).
2. **Unmodeled Non-Meteorological Drivers**: The remaining $\sim 75\%$ of yield fluctuation is governed by:
   - Biological pest infestation dynamics (pink bollworm and sucking pests).
   - Micro-irrigation access (farm-level borewells deployed during dry spells).
   - Soil depth and drainage gradients (*murrum* vs heavy black cotton soil).
   - Market seed purity variations.
3. **Architectural Recommendation**:
   - **Retain Six-District Thermal Ridge (`candidate_six_district_thermal`) as the single user-facing model on `/cotton`**.
   - Do **NOT** replace the model with Monsoon Onset Ridge or Decoupled Ridge, because the slight differences ($-0.47$ to $+0.19$ kg/ha) are well within fold noise and lack statistical significance ($p = 0.178$).
   - Thermal Ridge maintains exact compatibility with existing closed-form TreeSHAP/LinearSHAP explanation pipelines.
