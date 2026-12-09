# AgriPredict-AI — Historical Crop-Stage Weather & Night-Time Temperature Investigation Report

**Document ID**: AGRI-STAGE-EVAL-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/crop_stage_weather_investigation/`  
**Evaluation Scope**: 6 Target Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Evaluation Set**: 13 Expanding Chronological Folds (2011–2023, $N = 78$ test evaluations, 0 excluded observations)  
**Frontend User-Facing Model**: Six-District Thermal Ridge (`candidate_six_district_thermal`)  
**Backend Default Model**: Production Gradient Boosting (`final_model.pkl`)

---

## Executive Summary

Pursuant to the recommendations of the Data Audit Report, we conducted an empirical investigation into authentic **crop-stage phenological rainfall** and **night-time temperature stress** features for rainfed cotton in Vidarbha.

Rather than relying on synthetic estimates or partial time slices, we successfully staged and processed **28 complete years (1997–2024)** of official daily gridded binary datasets directly from the India Meteorological Department (IMD) Pune:
1. `ind1997_rfp25.grd` through `ind2024_rfp25.grd` (28 daily rainfall grids, 0.25° × 0.25° resolution, 680 MB total raw payload).
2. `MinT_1997.GRD` through `MinT_2024.GRD` (28 daily minimum temperature grids, 1.0° × 1.0° resolution, 37.5 MB total raw payload).

### Core Findings & Conclusions:
1. **Feature Extraction Feasibility**:
   We successfully extracted and validated all 5 prioritized candidate features for every target district across all 28 harvest seasons without missing values or synthetic approximations:
   - `rainfall_sowing_june_mm` (June 1 – June 30: sowing & germination window)
   - `rainfall_vegetative_jul_aug_mm` (July 1 – August 31: vegetative growth & squaring)
   - `rainfall_flowering_sept_mm` (September 1 – September 30: flowering & boll retention)
   - `rainfall_harvest_oct_mm` (October 1 – October 31: boll opening & picking)
   - `tmin_warm_nights_ge24_kharif` (Count of Kharif nights with $T_{\text{min}} \ge 24^\circ$C)
2. **Empirical Out-of-Sample Performance on Identical Folds (13 Folds: 2011–2023, $N=78$)**:
   - **Baseline Six-District Thermal Ridge**: **104.75 kg/ha MAE**, 138.10 kg/ha RMSE, 32.28% WAPE, $R^2 = 0.2305$, 20.5% within $\pm 10\%$.
   - **Stage-Enhanced Ridge (All 5 Features)**: **104.29 kg/ha MAE**, 138.09 kg/ha RMSE, 32.14% WAPE, $R^2 = 0.2307$, 20.5% within $\pm 10\%$.
   - **Phenological Rainfall Only Ridge**: **104.03 kg/ha MAE**, 137.77 kg/ha RMSE, 32.06% WAPE, $R^2 = 0.2343$, 19.2% within $\pm 10\%$.
3. **Statistical Significance Testing**:
   - Mean observation-level error difference: **$+0.46\text{ kg/ha}$** ($\sigma = 6.58\text{ kg/ha}$).
   - Paired Student's t-test: $t = 0.614$, **$p = 0.5413$** (two-sided).
   - Wilcoxon Signed-Rank Test: $W = 1490.0$, **$p = 0.8014$**.
   - *Verdict*: The $0.46\text{ kg/ha}$ error reduction is **not statistically significant** ($p \gg 0.05$). The confidence intervals overlap almost completely.
4. **Implementation Decision**:
   - Because the statistical gain is marginal ($0.44\%$ relative MAE reduction) and not statistically defensible, **Six-District Thermal Ridge remains the sole user-facing frontend model**.
   - Preserves system parsimony, closed-form SHAP waterfall additivity, and prevents feature bloat.
   - All staged raw grids, extraction code, and enhanced derived datasets are preserved in the experiment directory for academic traceability.

---

## 1. Inspection & Cryptographic Asset Protections

All evaluations and data processing strictly maintained the integrity of protected production assets:

| Protected Asset | File Path | SHA-256 Digest | Status |
| :--- | :--- | :--- | :---: |
| **Canonical Dataset** | `data/vidarbha_cotton_model_ready_1997_2024.csv` | `1430370E066B41431CC164FB6F12759F7D1E97BB1CB4F590F77CAD2B4EE53091` | **Pristine** |
| **Production Model** | `backend/ml/artifacts/final_model.pkl` | `3B0C2FDA194CD923E4957B4637F3A97E5DF3FD885623C9EB182588DCA816BD8E` | **Pristine** |

- **Backend Production Default**: Maintained as `production` (Gradient Boosting).
- **Frontend Single-Model UX**: Maintained as `candidate_six_district_thermal`.
- **Git State**: Zero commits or pushes executed.

---

## 2. Real Data Availability & Provenance Audit

Authentic daily gridded weather observations were successfully accessed and staged directly from official government repositories:

| Feature Name | Primary Source & Portal | Raw File Format & Grid | Spatial Resolution | Temporal Scope | Missingness | Units | Available at Prediction Time? |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `rainfall_sowing_june_mm` | IMD Pune CMPG (`rainfall.php`) | Binary direct-access float (`indYYYY_rfp25.grd`) | 0.25° × 0.25° (~27 km) | 1997–2024 (28 years) | **0.0%** | mm | Yes (post-harvest, Oct 31) |
| `rainfall_vegetative_jul_aug_mm` | IMD Pune CMPG (`rainfall.php`) | Binary direct-access float (`indYYYY_rfp25.grd`) | 0.25° × 0.25° (~27 km) | 1997–2024 (28 years) | **0.0%** | mm | Yes (post-harvest, Oct 31) |
| `rainfall_flowering_sept_mm` | IMD Pune CMPG (`rainfall.php`) | Binary direct-access float (`indYYYY_rfp25.grd`) | 0.25° × 0.25° (~27 km) | 1997–2024 (28 years) | **0.0%** | mm | Yes (post-harvest, Oct 31) |
| `rainfall_harvest_oct_mm` | IMD Pune CMPG (`rainfall.php`) | Binary direct-access float (`indYYYY_rfp25.grd`) | 0.25° × 0.25° (~27 km) | 1997–2024 (28 years) | **0.0%** | mm | Yes (post-harvest, Oct 31) |
| `tmin_warm_nights_ge24_kharif` | IMD Pune CRS (`mintemp.php`) | Binary direct-access float (`MinT_YYYY.GRD`) | 1.0° × 1.0° (~100 km) | 1997–2024 (28 years) | **0.0%** | Days | Yes (post-harvest, Oct 31) |

### Access & Licensing:
- **Provider**: India Meteorological Department (IMD), Pune (Climate Monitoring & Prediction Group).
- **Access Protocol**: HTTP POST via IMD Pune Data Delivery portal. Open academic access for research verification.
- **Reachability Status**: Verified 100% accessible; 56 files (28 rainfall + 28 min temp) downloaded without corruption.

---

## 3. Non-Destructive Feature Engineering Pipeline

A dedicated extraction pipeline was implemented in:
[`backend/ml/experiments/crop_stage_weather_investigation/step3_extract_crop_stage_features.py`](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/ml/experiments/crop_stage_weather_investigation/step3_extract_crop_stage_features.py)

### Aggregation & Preprocessing Methodology:
1. **Binary Grid Layout**:
   - Rainfall: 135 (longitude: 66.5°E to 100.0°E, step 0.25°) $\times$ 129 (latitude: 6.5°N to 38.5°N, step 0.25°).
   - Min Temperature: 31 (longitude: 67.5°E to 97.5°E, step 1.0°) $\times$ 31 (latitude: 7.5°N to 37.5°N, step 1.0°).
   - Day dimension: 366 days for leap years (2000, 2004, 2008, 2012, 2016, 2020, 2024), 365 days for standard years.
2. **Spatial Aggregation**:
   - Rainfall: Mean across all grid points within a $\pm 0.50^\circ$ bounding box centered on each district's geographic centroid.
   - Temperature: Nearest neighbor grid point to district centroid.
3. **Phenological Day Slices**:
   - Sowing window: June 1 to June 30 (30 days).
   - Vegetative window: July 1 to August 31 (62 days).
   - Flowering window: September 1 to September 30 (30 days).
   - Harvest window: October 1 to October 31 (31 days).
   - Warm nights: Kharif days where daily $T_{\text{min}} \ge 24.0^\circ$C.
4. **Dataset Storage**:
   - Saved to: [`backend/ml/experiments/crop_stage_weather_investigation/data/vidarbha_cotton_six_districts_stage_enhanced_1997_2024.csv`](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/ml/experiments/crop_stage_weather_investigation/data/vidarbha_cotton_six_districts_stage_enhanced_1997_2024.csv)
   - Canonical dataset (`data/vidarbha_cotton_model_ready_1997_2024.csv`) was untouched.
   - Raw grid manifest saved to [`stage_features_source_manifest.json`](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/ml/experiments/crop_stage_weather_investigation/data/stage_features_source_manifest.json).

---

## 4. Empirical Evaluation: Baseline vs. Crop-Stage Candidates

All models were evaluated on the **exact same 13 chronological expanding folds** (2011–2023, $N=78$ test evaluations) with **zero observations excluded**:

### 4.1 Comparative Performance Summary (13 Folds: 2011–2023, $N=78$)

| Model Configuration | Feats | CV MAE (kg/ha) | CV RMSE (kg/ha) | CV WAPE (%) | CV $R^2$ | Mean Bias (kg/ha) | Fold Std (kg/ha) | $\le \pm 5\%$ | $\le \pm 10\%$ | $\le \pm 15\%$ | $\le \pm 20\%$ | High-Yield MAE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PhenoRain Only Ridge ($\alpha=100$)** | 47 | **104.03** | **137.77** | **32.06%** | **0.2343** | -24.97 | 55.55 | 10.3% | 19.2% | 28.2% | 37.2% | 155.75 |
| **StageEnhanced ElasticNet ($\alpha=2, \rho=0.5$)** | 49 | 104.22 | 138.08 | 32.12% | 0.2308 | -22.66 | 55.39 | 10.3% | 19.2% | 28.2% | 37.2% | 154.36 |
| **StageEnhanced Ridge ($\alpha=100$)** | 49 | **104.29** | 138.09 | 32.14% | 0.2307 | -24.59 | 55.77 | 10.3% | **20.5%** | 28.2% | **38.5%** | 155.46 |
| **StageEnhanced Ridge ($\alpha=50$)** | 49 | 104.36 | 137.76 | 32.16% | 0.2344 | -27.58 | 55.50 | 6.4% | 16.7% | 24.4% | 42.3% | 155.53 |
| **StageEnhanced Ensemble 50/50** | 49 | 104.58 | 137.94 | 32.22% | 0.2324 | **-18.90** | 55.70 | 9.0% | 12.8% | 32.1% | 41.0% | **153.68** |
| **StageEnhanced Ridge ($\alpha=150$)** | 49 | 104.73 | 138.71 | 32.27% | 0.2238 | -22.86 | 55.90 | 11.5% | 19.2% | 28.2% | 34.6% | 155.42 |
| **Baseline Thermal Ridge ($\alpha=100$)** | 43 | **104.75** | 138.10 | 32.28% | 0.2305 | -24.66 | **54.68** | 10.3% | **20.5%** | 25.6% | 35.9% | 156.58 |
| **NightHeatStress Only Ridge ($\alpha=100$)**| 45 | 105.04 | 138.51 | 32.37% | 0.2260 | -24.63 | 55.06 | 10.3% | 20.5% | 26.9% | 34.6% | 156.68 |
| **StageEnhanced HistGB ($d=2, \lambda=20$)** | 49 | 107.01 | 139.63 | 32.97% | 0.2134 | -13.20 | 55.13 | 6.4% | 16.7% | 25.6% | 41.0% | 151.90 |

### 4.2 District-Level MAE Breakdown (kg/ha)

| District | Actual Mean Yield | Baseline Thermal Ridge MAE | StageEnhanced Ridge MAE | Difference ($\Delta = \text{Base} - \text{Enh}$) | Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Akola** | 291.6 kg/ha | **69.39** | 70.77 | -1.37 kg/ha | Baseline superior |
| **Amravati** | 358.4 kg/ha | **161.47** | 162.41 | -0.94 kg/ha | Baseline superior |
| **Buldhana** | 347.1 kg/ha | **128.38** | 128.42 | -0.04 kg/ha | Parity |
| **Nagpur** | 338.2 kg/ha | 70.46 | **69.58** | **+0.89 kg/ha** | Enhanced superior |
| **Wardha** | 344.8 kg/ha | 104.75 | **102.17** | **+2.58 kg/ha** | Enhanced superior |
| **Washim** | 366.5 kg/ha | 94.04 | **92.41** | **+1.63 kg/ha** | Enhanced superior |

### 4.3 2024 Operational Checkpoint ($N=6$)

| Model Configuration | 2024 MAE (kg/ha) | 2024 RMSE (kg/ha) | 2024 WAPE (%) | 2024 Signed Bias (kg/ha) |
| :--- | :---: | :---: | :---: | :---: |
| **StageEnhanced Ridge ($\alpha=100$)** | **116.22** | **134.81** | **27.70%** | **+75.31** |
| **PhenoRain Only Ridge ($\alpha=100$)** | 117.57 | 136.03 | 28.02% | +76.48 |
| **NightHeatStress Only Ridge ($\alpha=100$)** | 118.75 | 137.62 | 28.30% | +78.87 |
| **Baseline Thermal Ridge ($\alpha=100$)** | 119.84 | 138.57 | 28.56% | +79.68 |
| **StageEnhanced Ensemble 50/50** | 129.39 | 154.74 | 30.84% | +70.48 |

---

## 5. Statistical Hypothesis Testing & Interpretation

### Paired Significance Test:
Comparing the paired absolute prediction errors on the exact same 78 test cases:
- Baseline Mean Absolute Error: $104.75\text{ kg/ha}$
- StageEnhanced Mean Absolute Error: $104.29\text{ kg/ha}$
- Mean Error Difference: $+0.46\text{ kg/ha}$ ($\sigma = 6.58\text{ kg/ha}$)
- **Paired Student's t-test**: $t = 0.614$, **$p = 0.5413$** (two-tailed)
- **Wilcoxon Signed-Rank Test**: $W = 1490.0$, **$p = 0.8014$**

### Why do crop-stage rainfall and night heat stress fail to provide a statistically significant breakthrough?
1. **Collinearity with Seasonal Aggregates**:
   The sum of stage rainfalls equals the Kharif total ($r > 0.85$ between seasonal rainfall and vegetative rainfall). Ridge regression regularizes collinear features by distributing weights across correlated inputs, resulting in almost identical effective linear projections.
2. **Fixed Calendar Slicing vs. True Agronomic Phenology**:
   Using rigid calendar slices (June 1–30 for sowing, Sept 1–30 for flowering) ignores sowing date variability. When the monsoon onset is delayed to late June or early July, farmers sow late; consequently, flowering occurs in October rather than September. Rigid calendar slices introduce temporal phase errors across drought years.
3. **Unmodeled Biological Variance Dominates Weather Margins**:
   The residual variance in Vidarbha cotton yield is predominantly driven by factors external to daily weather grids:
   - Pink bollworm (*P. gossypiella*) infestation intensity.
   - Sowing date shifts relative to monsoon onset.
   - Soil depth and clay content variations within districts.

---

## 6. Final Decision & Verification Summary

### Implementation Decision:
1. **Preserve Six-District Thermal Ridge on the Frontend**:
   - The StageEnhanced model's $0.46\text{ kg/ha}$ improvement is not statistically significant ($p = 0.541$).
   - Thermal Ridge maintains exact closed-form SHAP waterfall additivity ($\sum \phi_i + \text{anchor} + \beta_0 = \hat{y}$ within $< 0.05$ kg/ha), simple 38-feature parsimony, and zero additional data dependencies at inference time.
2. **Preserve Production Default on the Backend**:
   - Production Gradient Boosting default remains intact on all API endpoints.
3. **Persist Staged Research Assets**:
   - The 28-year enhanced dataset, source manifest, and raw grids remain archived in `backend/ml/experiments/crop_stage_weather_investigation/` as a verified reference.

### Verification Audit:
- **Canonical Dataset Digest**: `1430370E066B41431CC164FB6F12759F7D1E97BB1CB4F590F77CAD2B4EE53091` (**Pristine**)
- **Production Model Digest**: `3B0C2FDA194CD923E4957B4637F3A97E5DF3FD885623C9EB182588DCA816BD8E` (**Pristine**)
- **Backend Automated Tests**: **109 passed**, 0 failed in 15.59s (`python -m pytest backend/tests/ -q`).
- **Frontend Production Build**: Vite compiled cleanly in 1.12s (`npm run build`).
- **Git State**: Clean; zero commits or pushes executed.
