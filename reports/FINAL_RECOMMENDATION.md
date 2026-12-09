# AgriPredict-AI — Final Recommendation & Model Decision Report

**Document ID**: AGRI-REC-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/final_improvement_campaign/`  
**Evaluation Scope**: 6 Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Evaluation Baseline**: 13 Expanding Chronological Folds (2011–2023, $N = 78$ test evaluations)  

---

## 1. Comprehensive Model Benchmark Summary

| Model Configuration | CV MAE (kg/ha) | CV RMSE (kg/ha) | CV WAPE (%) | $R^2$ | Mean Signed Bias | $\le \pm 10\%$ | $\le \pm 20\%$ | Paired $t$-test $p$-val | Wilcoxon $p$-val |
|---|---|---|---|---|---|---|---|---|---|
| **Candidate Decoupled Lag Ridge ($\alpha=100$)** | **104.03** | **137.32** | **32.05%** | **0.2393** | -23.55 | 19.2% | **38.5%** | 0.0009 | 0.0007 |
| **Candidate Stage-Enhanced Ridge ($\alpha=100$)** | 104.29 | 138.09 | 32.14% | 0.2307 | -24.59 | 20.5% | 38.5% | 0.5415 | 0.8014 |
| **Baseline Thermal Ridge ($\alpha=100$, Sole Frontend)** | **104.75** | **138.10** | **32.28%** | **0.2305** | **-24.66** | **20.5%** | **35.9%** | 1.0000 | 1.0000 |
| **Candidate Monsoon Onset Ridge ($\alpha=100$)** | 105.22 | 138.76 | 32.42% | 0.2232 | -25.20 | 19.2% | 33.3% | 0.1778 | 0.3686 |
| **Candidate Adaptive Weighted Anchor Ridge** | 110.62 | 145.87 | 34.09% | 0.1416 | -26.56 | 20.5% | 33.3% | 0.0760 | 0.1118 |
| **Production Gradient Boosting (Direct Target)** | 125.24 | 159.99 | 38.59% | -0.0327 | -34.10 | 11.5% | 28.2% | 0.0194 | 0.0135 |

---

## 2. Key Insights & Engineering Evaluation

1. **Decoupled Lag Ridge vs Baseline Thermal Ridge**:
   - Removing the circular presence of `rolling_3yr_yield_mean_kg_ha` from the feature matrix $X$ (while retaining it as the anchor $a$ in $y - a$) reduces MAE from **$104.75$ kg/ha** to **$104.03$ kg/ha** (a saving of $0.72$ kg/ha, paired $t$-test $p = 0.0009$).
   - However, in practical agronomic terms, a $0.72$ kg/ha reduction ($0.69\%$ relative change) does not represent a material real-world breakthrough for farmers.
   - Furthermore, the current frontend and explainability pipelines (`candidate_six_district_thermal`) are pre-calibrated and fully integrated with LinearSHAP additivity using the 37-feature schema.
2. **Phenological & Agronomic Data Ceiling**:
   - Both authentic crop-stage phenological rainfall (June, July–Aug, Sept, Oct) and authentic dynamic monsoon onset day yield statistically flat results ($p > 0.17$).
   - In Vidarbha rainfed vertisols, meteorological variables explain $\sim 23–25\%$ of annual yield variance ($R^2 \approx 0.23$).
   - The remaining $\sim 75\%$ of yield fluctuation is driven by non-weather agricultural drivers:
     - Biological pest devastation (pink bollworm infestation severity).
     - Micro-scale soil depth variations (*shallow murrum* vs *deep black cotton regur*).
     - Protective tubewell irrigation access.
     - Spurious seed purity variations.
3. **Overfitting of Direct Non-Linear Models**:
   - Production Gradient Boosting trained directly on raw features without anchor-delta formulation achieves an MAE of **$125.24$ kg/ha** and negative $R^2$ ($-0.0327$).
   - This validates the anchor-delta Ridge approach as the mathematically superior foundation.

---

## 3. Final Production & Frontend Recommendation

1. **Frontend**: Retain **Six-District Thermal Ridge (`candidate_six_district_thermal`)** as the sole user-facing prediction model on `/cotton`.
   - Reason: It is fully tested, achieves 104.75 kg/ha MAE, provides closed-form SHAP feature contributions, and has verified end-to-end integration across all six districts.
2. **Backend**: Keep **Production Gradient Boosting (`final_model.pkl`)** as the default backend model for backward compatibility with legacy endpoints and test harnesses.
3. **Data Integrity**: Keep canonical dataset `data/vidarbha_cotton_model_ready_1997_2024.csv` and production model `final_model.pkl` strictly protected and untouched.
4. **Honest Evaluation Standards**: Do not claim 90% accuracy; accurately communicate that chronological out-of-fold tolerance accuracy is **20.5% within $\pm 10\%$** and **35.9% within $\pm 20\%$**.
