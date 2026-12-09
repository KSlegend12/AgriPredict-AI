# AgriPredict-AI — Leakage-Safe Out-of-Fold Residual Error Correction Investigation Report

**Document ID**: AGRI-ERR-CORR-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/residual_error_correction_investigation/`  
**Scope**: 6 Supported Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Evaluation Standard**: 13 Expanding Chronological Validation Folds (2011–2023, $N = 78$ test evaluations, 0 excluded observations)  
**Primary Baseline**: Six-District Thermal Ridge (`candidate_six_district_thermal`, $\alpha = 100.0$)  
**Secondary Baseline**: Decoupled Lag Ridge ($\alpha = 100.0$)  

---

## 1. Executive Summary & Core Conclusion

Pursuant to the model improvement mandate, we conducted an empirical investigation to determine whether **leakage-safe, out-of-fold (OOF) error correction** can alleviate the known high-yield underprediction and low-yield overprediction observed in the six-district Thermal Ridge model.

### Key Finding & Recommendation:
> [!IMPORTANT]
> **Adopting post-hoc residual error corrections or bias adjustments is REJECTED.**
> 
> The empirical evidence demonstrates that learning post-hoc residual corrections or historical bias shifts from past training folds **fails to improve out-of-fold generalization**:
> 1. **Static Bias Corrections Increase Error**: Shrunk global historical bias correction increased MAE from **$104.75$ kg/ha to $105.14$ kg/ha** ($p = 0.5084$). Empirical Bayes district-specific bias correction increased MAE to **$105.62$ kg/ha** ($p = 0.2406$).
> 2. **Linear Slope Calibration Severely Degrades Performance**: Fitting a slope/intercept calibration on past OOF predictions significantly degraded accuracy, inflating MAE to **$109.56$ kg/ha** ($p = 0.0236$, a statistically significant $+4.81$ kg/ha degradation).
> 3. **Non-Stationarity of Residuals**: The underlying reason is that prediction errors in Vidarbha are **non-stationary regime shifts** (severe underprediction during bumper surges, severe overprediction during pest/drought crashes). Applying a static historical bias offset derived from past training data increases error when the test year transitions to the opposite regime.
> 4. **Decision**: Maintain the existing uncorrected **Six-District Thermal Ridge** as the sole user-facing candidate on `/cotton`.

---

## 2. Experimental Methodology & Leakage Prevention

To ensure scientific validity and eliminate all target leakage:
1. **Outer Chronological Folds**: Expanding window for test years $T \in \{2011, \dots, 2023\}$ ($N = 78$ total test evaluations).
2. **Strictly Nested Internal OOF Generation**:
   - Within each outer training fold $\mathcal{D}_{\text{train}}^{(T)}$ (data strictly from $\text{year} < T$), an **internal expanding chronological loop** was executed across historical years (2004 to $T-1$).
   - Each internal training fold predicted the next historical year using only data prior to that historical year.
   - This produced genuine, out-of-fold internal residuals $r_i = y_i - \hat{y}_i$ strictly within $\mathcal{D}_{\text{train}}^{(T)}$.
3. **Correction Parameter Fitting**:
   - All bias terms, shrinkage weights, calibration slopes, and secondary residual models were fitted **exclusively on internal OOF residuals from $< T$**.
   - Zero test-year observations ($T$) and zero future observations were ever accessed during correction parameter estimation.

---

## 3. Investigated Methods

| Method Name | Mathematical Formulation | Motivation |
|---|---|---|
| **Baseline Thermal Ridge ($\alpha=100$)** | $\hat{y} = \text{anchor}_{3\text{yr}} + \text{Ridge}_{37}(X)$ | Uncorrected reference baseline. |
| **Baseline Decoupled Ridge ($\alpha=100$)** | Same, but excludes `rolling_3yr_mean` from $X$ | Prevents regressor from fighting the anchor. |
| **Corr: Global Bias Shrinkage** | $\hat{y} = \hat{y}_{\text{base}} - 0.50 \cdot \hat{B}_{\text{global}}^{(T)}$ | Adjusts for persistent negative mean signed bias. |
| **Corr: District Empirical Bayes Bias** | $\hat{y} = \hat{y}_{\text{base}} - 0.50 \cdot \tilde{B}_d^{(T)}$ | Shrunk district-specific historical bias. |
| **Corr: Linear Slope Calibration** | $\hat{y} = \hat{\gamma}_0 + \hat{\gamma}_1 \cdot \hat{y}_{\text{base}}$ | Expands attenuated predictions to combat high-yield underprediction. |
| **Corr: Secondary Residual Ridge** | $\hat{y} = \hat{y}_{\text{base}} + \hat{r}_{\text{weather}}(X)$ | Predicts residuals from Kharif weather anomalies. |

---

## 4. Comprehensive 13-Fold Chronological Benchmark ($N=78$)

All models evaluated on identical expanding chronological folds (2011–2023):

| Method | CV MAE (kg/ha) | CV RMSE (kg/ha) | CV WAPE (%) | $R^2$ | Signed Bias | Within $\pm 10\%$ | Within $\pm 20\%$ | Within $\pm 30\%$ | Paired $\Delta$ vs Base | $p$-val ($t$-test) | $p$-val (Wilcoxon) | High-Yield MAE | Low-Yield MAE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Baseline Decoupled Ridge** | **104.03** | **137.32** | **32.05%** | **0.2393** | -23.55 | 19.2% | **38.5%** | 53.8% | **+0.72** | **0.0009** | **0.0028** | 154.54 | 84.83 |
| **Corr: Secondary Residual Ridge** | 104.47 | 136.69 | 32.19% | 0.2462 | -15.59 | **21.8%** | 37.2% | 52.6% | +0.28 | 0.8775 | 0.8246 | 145.46 | 88.31 |
| **Baseline Thermal Ridge (Sole Frontend)** | **104.75** | **138.10** | **32.28%** | **0.2305** | **-24.66** | **20.5%** | **35.9%** | **53.8%** | **0.00** | **1.0000** | **1.0000** | **156.58** | **84.47** |
| **Corr: Global Bias Shrinkage** | 105.14 | 138.54 | 32.40% | 0.2257 | -20.48 | 19.2% | 38.5% | 53.8% | -0.39 | 0.5084 | 0.4839 | 152.70 | 87.09 |
| **Corr: District Empirical Bayes** | 105.62 | 139.28 | 32.55% | 0.2173 | -20.48 | 19.2% | 38.5% | 53.8% | -0.87 | 0.2406 | 0.3180 | 152.27 | 87.57 |
| **Corr: Linear Slope Calibration** | 109.56 | 142.99 | 33.76% | 0.1751 | -31.17 | 16.7% | 33.3% | 52.6% | -4.81 | 0.0236 | 0.0424 | 173.28 | 84.66 |

---

## 5. Granular Error Breakdown

### 1. District-Wise MAE (kg/ha)
| District | Baseline Thermal Ridge | Baseline Decoupled | Global Bias Corr | District EB Corr | Slope Calib Corr | Residual Ridge |
|---|---|---|---|---|---|---|
| **Akola** | 69.39 | **68.42** | 70.52 | 70.71 | 73.68 | 70.86 |
| **Amravati** | 161.47 | **159.82** | 163.81 | 164.81 | 171.00 | 166.71 |
| **Buldhana** | 128.38 | 128.21 | 128.68 | 130.05 | 131.04 | **122.03** |
| **Nagpur** | 70.46 | 69.86 | 67.53 | 67.22 | 76.48 | **65.53** |
| **Wardha** | 104.75 | **104.00** | 104.83 | 105.85 | 108.23 | 105.31 |
| **Washim** | 94.04 | **93.84** | 95.45 | 95.07 | 96.91 | 96.39 |

### 2. Year-Wise MAE (kg/ha) Across Macro-Shock Years
| Year | Regime / Nature | Baseline Thermal | Global Bias Corr | District EB Corr | Slope Calib | Residual Ridge | Why Bias Correction Fails |
|---|---|---|---|---|---|---|---|
| **2014** | Severe Crash (Drought/PBW) | **124.7** | 128.1 (worse) | 130.4 (worse) | 130.9 | 129.6 | Historical underprediction bias added positive offset to already overpredicted crash. |
| **2016** | Bumper Surge Post-Drought | 228.0 | 228.6 | 228.6 | 237.6 | **224.9** | Residual Ridge captured modest rebound signal. |
| **2017** | Moderate Transition | **84.9** | 87.7 (worse) | 89.2 (worse) | 87.3 | 90.5 | Static offset inflated error. |
| **2019** | Crash Year | **127.5** | 130.7 (worse) | 130.9 (worse) | 119.6 | 128.9 | Overprediction exacerbated by positive bias adjustment. |
| **2020** | Bumper Surge | 196.3 | 195.8 | 195.8 | 205.1 | **180.7** | Weather anomaly residual captured partial positive surge. |
| **2021** | Bumper Year | 85.9 | 83.8 | 83.6 | 103.1 (worse) | **75.6** | Residual Ridge trimmed error. |

---

## 6. Previously Inspected 2024 Checkpoint (Diagnostic Only, $N=6$)

> [!NOTE]
> The 2024 checkpoint was already inspected during earlier project phases and is reported here strictly as a previously inspected diagnostic, NOT as an untouched blind holdout.

| Method | 2024 Diagnostic MAE (kg/ha) | 2024 Diagnostic RMSE (kg/ha) | 2024 Diagnostic WAPE (%) |
|---|---|---|---|
| **Corr: Linear Slope Calibration** | 117.43 | 134.66 | 27.99% |
| **Baseline Thermal Ridge (Sole Frontend)** | **119.84** | **138.57** | **28.56%** |
| **Corr: Secondary Residual Ridge** | 119.84 | 138.57 | 28.56% |
| **Baseline Decoupled Ridge** | 120.15 | 139.14 | 28.64% |
| **Corr: Global Bias Shrinkage** | 123.02 | 144.27 | 29.32% |
| **Corr: District Empirical Bayes** | 123.10 | 144.27 | 29.34% |

---

## 7. Adoption Decision & System Stability Guardrails

1. **Reject All Post-Hoc Error Corrections**:
   Neither global bias, district-specific empirical Bayes bias, linear slope calibration, nor secondary residual regression achieved a defensible, consistent out-of-fold improvement over Baseline Thermal Ridge.
2. **Preserve Current User-Facing Candidate**:
   Keep **Six-District Thermal Ridge (`candidate_six_district_thermal`)** as the sole user-facing model on `/cotton`. It remains stable, fully validated across 13 expanding chronological folds (MAE $104.75$ kg/ha, WAPE $32.28\%$), and provides clean LinearSHAP explainability without unstable residual adjustments.
3. **Preserve Production Default**:
   Keep backend Production Gradient Boosting (`final_model.pkl`) unchanged as default.
4. **Data Integrity Maintained**:
   Canonical dataset `data/vidarbha_cotton_model_ready_1997_2024.csv` and production model `final_model.pkl` remain verified byte-for-byte intact.
