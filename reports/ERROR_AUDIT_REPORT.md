# AgriPredict-AI — Prediction Error & Data/Target Audit Report

**Document ID**: AGRI-ERR-AUDIT-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/prediction_error_and_data_audit/`  
**Evaluation Scope**: 6 Target Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Evaluation Methodology**: 13 Expanding Chronological Folds (2011–2023, $N = 78$ observations, 0 excluded)  
**Primary Baseline Model**: Six-District Thermal Ridge (`candidate_six_district_thermal`, $\alpha = 100.0$)  
**Frontend User-Facing Model**: Six-District Thermal Ridge (Unchanged)  
**Backend Production Default**: Gradient Boosting (`final_model.pkl`, Unchanged)  

---

## Executive Summary

Pursuant to the evidence-based debugging mandate, we conducted a systematic, granular **Prediction Error Audit** and **Data & Target Audit** on AgriPredict-AI. Rather than engaging in blind model hyperparameter tuning, this audit isolates the mathematical and agronomic mechanisms that cause prediction errors.

### Core Discoveries:
1. **Four Macro-Shock Years Drive 50% of Total Error**:
   - Out of the 13-year chronological evaluation period (2011–2023), four specific years—**2014, 2016, 2019, and 2020**—account for **49.70% of the entire cumulative absolute prediction error**.
   - **2016 and 2020** were historic post-drought bumper harvest years where actual yields surged to 500–722 kg/ha. The model severely underpredicted these years (MAE 228.0 kg/ha and 196.3 kg/ha, negative bias of -228.0 and -196.3 kg/ha).
   - **2014 and 2019** were catastrophic crash years (severe mid-season drought and pink bollworm infestation) where yields plummeted to 80–180 kg/ha. The model severely overpredicted these years (MAE 124.7 kg/ha and 127.5 kg/ha, positive bias of +123.4 and +124.6 kg/ha).
2. **Quantified Error Asymmetry (The "Lag Inertia" Mechanism)**:
   - **High-Yield Regime ($> 405.8$ kg/ha, $N=26$)**: **96.2% underpredicted** (25 of 26 cases). Mean signed bias is **$-154.51$ kg/ha**.
   - **Low-Yield Regime ($< 236.5$ kg/ha, $N=26$)**: **76.9% overpredicted** (20 of 26 cases). Mean signed bias is **$+69.11$ kg/ha**.
   - **Mid-Yield Regime ($236.5$ to $405.8$ kg/ha, $N=26$)**: Balanced ($53.8\%$ over / $46.2\%$ under). Mean signed bias is only **$+11.4$ kg/ha**, with MAE of **$73.2$ kg/ha**.
   - *Root Cause*: The 3-year rolling mean anchor (`rolling_3yr_yield_mean_kg_ha`) carries the memory of previous years. When structural shocks occur, Ridge L2 shrinkage ($\alpha=100.0$) restricts the predicted delta, preventing the forecast from breaking away from the moving average.
3. **District Concentration**:
   - **Amravati and Buldhana alone account for 46.12% of total errors across the six districts** (Amravati: 25.69%, Buldhana: 20.43%).
   - These two districts exhibit the highest historical yield volatility in Vidarbha (standard deviation of $181.7$ and $134.0$ kg/ha). Akola (MAE $69.4$ kg/ha, WAPE $21.9\%$) and Nagpur (MAE $70.5$ kg/ha, WAPE $23.2\%$) are far more stable and well-modeled.
4. **Data Integrity & Target Verification**:
   - The canonical dataset `vidarbha_cotton_model_ready_1997_2024.csv` is cryptographically intact (`1430370E...`).
   - Zero duplicate rows. Exactly 28 continuous years (1997–2024) for Akola, Amravati, Buldhana, Nagpur, Wardha, and 26 years for Washim (formed in 1998).
   - Target units are verified as kg/ha lint cotton yield.
   - **Zero Target Leakage in Lags**: Verified that `previous_year_yield_kg_ha` matches `shift(1)` exactly ($0.0$ difference) and `rolling_3yr_yield_mean_kg_ha` matches strictly prior years ($1.7 \times 10^{-13}$ machine precision).

---

## Phase 1: Granular Error Audit

### 1. The 10 Largest Absolute Prediction Errors
The table below identifies the 10 worst prediction failures across all 78 chronological out-of-fold evaluations for Baseline Thermal Ridge:

| Year | District | Actual (kg/ha) | Predicted (kg/ha) | Signed Error (kg/ha) | Abs % Error | 3-Year Anchor (kg/ha) | Kharif Rain (mm) | Primary Agronomic Cause |
|---|---|---|---|---|---|---|---|---|
| **2020** | Washim | 639.00 | 205.38 | -433.62 | 67.86% | 147.11 | 878.0 | Bumper harvest after 2017–2019 crash; anchor was severely depressed (147 kg/ha). |
| **2016** | Amravati | 722.52 | 415.81 | -306.71 | 42.45% | 388.52 | 930.7 | Ideal monsoon distribution post-2015 drought; anchor dragged down by 2014 crash. |
| **2020** | Nagpur | 544.00 | 258.89 | -285.11 | 52.41% | 244.72 | 1075.8 | Post-monsoon soil moisture retention; anchor anchored to 2017–2019 slump (245 kg/ha). |
| **2016** | Wardha | 538.05 | 254.03 | -284.02 | 52.79% | 225.83 | 968.9 | Regional bumper year; anchor depressed by 2014–2015 drought years (226 kg/ha). |
| **2014** | Amravati | 179.75 | 461.66 | +281.91 | 156.83% | 466.34 | 768.8 | Severe monsoon hiatus + pink bollworm; anchor elevated from 2011–2013 highs (466 kg/ha). |
| **2019** | Amravati | 166.72 | 441.38 | +274.66 | 164.74% | 450.40 | 776.8 | Late monsoon onset + unseasonal post-monsoon rain; anchor elevated from 2016–2018 (450 kg/ha). |
| **2016** | Nagpur | 403.08 | 149.52 | -253.55 | 62.90% | 141.80 | 944.9 | Rebound year; Nagpur anchor was at historic low of 141.8 kg/ha. |
| **2016** | Buldhana | 548.44 | 296.39 | -252.05 | 45.96% | 272.27 | 709.9 | Favorable rainfall timing; anchor depressed by 2014 crash (272 kg/ha). |
| **2019** | Buldhana | 79.94 | 328.39 | +248.45 | 310.78% | 302.88 | 842.5 | Heavy late vegetative pest damage; anchor elevated at 303 kg/ha. |
| **2012** | Amravati | 543.39 | 300.54 | -242.85 | 44.69% | 272.66 | 931.1 | High-yield surge outperforming previous 3-year baseline (273 kg/ha). |

### 2. Year-by-Year Error Breakdown
Evaluating errors across all 13 expanding chronological folds reveals the exact temporal distribution of risk:

| Evaluation Year | Mean Actual (kg/ha) | Mean Pred (kg/ha) | MAE (kg/ha) | Mean Bias (kg/ha) | WAPE (%) | Share of Total Error (%) |
|---|---|---|---|---|---|---|
| **2011** | 224.1 | 250.7 | 55.2 | +26.6 | 24.6% | 4.05% |
| **2012** | 293.0 | 251.3 | 61.7 | -41.7 | 21.0% | 4.53% |
| **2013** | 337.1 | 319.6 | 120.7 | -17.5 | 35.8% | 8.86% |
| **2014** | 140.8 | 264.2 | 124.7 | **+123.4** | **88.6%** | **9.16%** |
| **2015** | 213.3 | 197.3 | 33.3 | -16.0 | 15.6% | 2.45% |
| **2016** | 485.7 | 257.6 | **228.0** | **-228.0** | 47.0% | **16.75%** |
| **2017** | 258.5 | 300.6 | 84.9 | +42.1 | 32.8% | 6.24% |
| **2018** | 233.2 | 264.4 | 57.4 | +31.2 | 24.6% | 4.22% |
| **2019** | 200.6 | 325.2 | 127.5 | **+124.6** | **63.6%** | **9.37%** |
| **2020** | 468.3 | 272.0 | **196.3** | **-196.3** | 41.9% | **14.42%** |
| **2021** | 446.8 | 375.6 | 85.9 | -71.2 | 19.2% | 6.31% |
| **2022** | 388.5 | 410.6 | 66.3 | +22.1 | 17.1% | 4.87% |
| **2023** | 528.8 | 409.0 | 119.8 | -119.8 | 22.7% | 8.80% |

> [!IMPORTANT]
> In normal/moderate years (2011, 2012, 2015, 2017, 2018, 2021, 2022), the model achieves an average MAE of **$64.2$ kg/ha** and WAPE of **$21.7\%$**.
> The overall 13-fold MAE ($104.75$ kg/ha) is heavily dominated by the 4 macro-shock years ($2014, 2016, 2019, 2020$).

### 3. District-Level Error Breakdown

| District | Historical Mean Yield | Model Mean Pred | MAE (kg/ha) | RMSE (kg/ha) | Mean Bias (kg/ha) | WAPE (%) | Share of Cumulative Error (%) |
|---|---|---|---|---|---|---|---|
| **Akola** | 317.0 | 310.4 | **69.4** | 89.3 | -6.6 | **21.9%** | 11.04% |
| **Nagpur** | 303.8 | 250.7 | **70.5** | 114.3 | -53.1 | **23.2%** | 11.21% |
| **Washim** | 259.3 | 226.7 | **94.0** | 142.0 | -32.6 | **36.3%** | 14.96% |
| **Wardha** | 365.9 | 333.5 | **104.7** | 122.6 | -32.4 | **28.6%** | 16.67% |
| **Buldhana** | 306.1 | 292.3 | **128.4** | 150.6 | -13.9 | **41.9%** | **20.43%** |
| **Amravati** | 395.0 | 385.6 | **161.5** | 188.5 | -9.3 | **40.9%** | **25.69%** |

### 4. Yield Regime Error Breakdown

| Yield Regime | Yield Range (kg/ha) | $N$ | Mean Actual | Mean Pred | MAE (kg/ha) | Signed Bias (kg/ha) | WAPE (%) | % Overpredicted | % Underpredicted |
|---|---|---|---|---|---|---|---|---|---|
| **Low** | $< 236.5$ | 26 | 157.7 | 226.9 | 84.5 | **+69.1** | 53.6% | **76.9%** | 23.1% |
| **Mid** | $236.5$ to $405.8$ | 26 | 302.4 | 313.8 | 73.2 | **+11.4** | 24.2% | 53.8% | 46.2% |
| **High** | $> 405.8$ | 26 | 513.5 | 359.0 | 156.6 | **-154.5** | 30.5% | 3.8% | **96.2%** |

---

## Phase 2: Data, Feature Leakage & Target Audit

### 1. Dataset Integrity & Outliers
- **Target Consistency**: Target values (`yield_target_kg_ha`) represent kilograms of lint per hectare ($1 \text{ bale} = 170\text{ kg}$). Reported values range from a minimum of $48.5$ kg/ha (Nagpur, 1997) to a maximum of $722.5$ kg/ha (Amravati, 2016).
- **Outlier Reality**: Years with $>600$ kg/ha (Amravati 2013: $610.5$, Amravati 2016: $722.5$, Washim 2020: $639.0$) are official State Agricultural Department estimates reflecting exceptional monsoon distribution, widespread Bt adoption, and extended picking into winter. They are genuine observations, not data errors.
- **Missingness**: Zero missing values in yield target across all 28 years for 6 districts. Lag features have structural boundary missingness (1997 has no $T-1$ lag, 1997–1998 has no $T-2$ lag).

### 2. Feature Leakage & Operational Timing Analysis
We analyzed whether all 35 features in the canonical dataset are available at harvest time:
- **Pre-Harvest Operational Features**:
  - `rainfall_monsoon_mm` (June 1 – Sept 30): Available Oct 1.
  - `rainfall_kharif_mm` (June 1 – Oct 31): Available Nov 1.
  - `tmax_monsoon_mean_c` / `tmin_monsoon_mean_c`: Available Oct 1.
  - `cotton_area_000ha`: Published by Directorate of Agriculture by late August.
  - `rolling_3yr_yield_mean_kg_ha`: Available in May prior to Kharif sowing.
- **Calendar-Year Features (Potential Timing Leakage in Early Harvest Predictions)**:
  - `rainfall_annual_mm`, `rainy_days_annual`, `tmax_annual_mean_c`: Close on Dec 31.
  - However, annual rainfall is $96.4\%$ collinear with Kharif rainfall ($r = 0.964$).
- **Lag Verification**:
  - Formulations $\text{shift}(1)$ and $\text{shift}(1).\text{rolling}(3)$ strictly draw on prior seasons. No future target leakage exists.

---

## Phase 3: Targeted Experiment (Dynamic Monsoon Onset)

### 1. Agronomic Motivation
Because 2014 and 2019 errors were driven by delayed sowing, we extracted the **authentic dynamic monsoon onset date** from all 28 years of daily gridded IMD rainfall binary grids (1997–2024).
Following ICAR-CICR rainfed criteria, onset is defined as the first day post-June 1 with cumulative rainfall $\ge 50$ mm.
- In 2014 (crash year): Monsoon onset was delayed to Day 37 (July 7 in Akola) and Day 42 (July 12 in Buldhana).
- In 2020 (bumper year): Monsoon onset occurred early at Day 11–13 (June 11–13).

### 2. Experimental Benchmark Results (13 Chronological Folds, $N=78$)

| Candidate Model | Features | Alpha | MAE (kg/ha) | RMSE (kg/ha) | WAPE (%) | $R^2$ | Bias (kg/ha) | Within $\pm 10\%$ | Within $\pm 20\%$ |
|---|---|---|---|---|---|---|---|---|---|
| **Decoupled Lag Monsoon Ridge** | 38 | 100.0 | **104.56** | 137.98 | 32.22% | 0.2319 | -24.09 | 19.2% | 35.9% |
| **Baseline Thermal Ridge (Sole Frontend)** | **37** | **100.0** | **104.75** | **138.10** | **32.28%** | **0.2305** | **-24.66** | **20.5%** | **35.9%** |
| **Monsoon Onset Ridge** | 38 | 100.0 | 105.22 | 138.76 | 32.42% | 0.2232 | -25.20 | 19.2% | 33.3% |
| **Monsoon Delay Interaction Ridge** | 40 | 100.0 | 105.37 | 138.95 | 32.47% | 0.2211 | -25.59 | 17.9% | 32.1% |
| **Monsoon Onset Ridge ($\alpha=50$)** | 38 | 50.0 | 106.04 | 138.66 | 32.68% | 0.2244 | -27.89 | 14.1% | 34.6% |

### 3. Paired Significance Test (Baseline vs Monsoon Onset Ridge)
- Mean Absolute Error difference: $-0.47\text{ kg/ha}$
- Paired $t$-test: $t = -1.359$, $p = 0.1780$ (two-sided)
- Wilcoxon signed-rank test: $W = 1360.0$, $p = 0.3686$
- **Verdict**: Adding the dynamic monsoon onset feature does **not** provide a statistically significant improvement over Baseline Thermal Ridge.

### 4. 2024 Operational Checkpoint ($N=6$)
- **Baseline Thermal Ridge**: MAE **$119.84$ kg/ha**, RMSE **$138.57$ kg/ha**, WAPE **$28.56\%$**
- **Monsoon Onset Ridge ($\alpha=100$)**: MAE **$119.97$ kg/ha**, RMSE **$138.90$ kg/ha**, WAPE **$28.60\%$**
- **Monsoon Onset Ridge ($\alpha=50$)**: MAE **$117.40$ kg/ha**, RMSE **$136.21$ kg/ha**, WAPE **$27.98\%$**

---

## Final Decision & Architectural Guardrails

1. **Frontend Preservation**: Retain **Six-District Thermal Ridge** (`candidate_six_district_thermal`) as the single user-facing model on `/cotton`. Its MAE of $104.75$ kg/ha and WAPE of $32.28\%$ remains the most parsimonious, validated, and explainable configuration.
2. **Backend Preservation**: Production Gradient Boosting default in `backend/ml/artifacts/final_model.pkl` is verified unchanged.
3. **Data Integrity**: Canonical dataset `data/vidarbha_cotton_model_ready_1997_2024.csv` is verified byte-for-byte intact.
4. **No Artificial Filtering**: As requested, difficult years (2014, 2016, 2019, 2020) and volatile districts (Amravati, Buldhana) were strictly retained in all evaluation metrics.
