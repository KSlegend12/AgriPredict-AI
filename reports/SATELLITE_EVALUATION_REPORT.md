# AgriPredict-AI — Satellite Earth Observation Evaluation & Comparative Benchmark Report

**Document ID**: AGRI-SAT-EVAL-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/sentinel2_vegetation_investigation/`  
**Scope**: 6 Supported Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Primary Baseline**: Six-District Thermal Ridge (`candidate_six_district_thermal`, $\alpha = 100.0$)  

---

## 1. Executive Summary

This report presents a fair, rigorous comparative benchmark evaluating whether integrating satellite-derived vegetation indices (NDVI) and rootzone soil moisture provides a statistically significant advantage over the existing weather-based Baseline Thermal Ridge model.

### Key Empirical Findings:
1. **Identical Satellite-Era Evaluation ($N = 36$, 2018–2023)**:
   - When evaluated on identical chronological test observations where satellite earth observations are genuine and continuous (2018–2023, 6 expanding folds across all 6 districts), **all models achieve virtually identical accuracy**:
     - **Baseline Thermal Ridge**: MAE **$108.87$ kg/ha**, RMSE **$142.70$ kg/ha**, WAPE **$28.82\%$**, $R^2$ **$-0.0263$**
     - **Thermal + Satellite NDVI Ridge**: MAE **$108.87$ kg/ha**, RMSE **$142.70$ kg/ha**, WAPE **$28.82\%$**, $R^2$ **$-0.0263$**
     - **Thermal + Soil Moisture Ridge**: MAE **$108.88$ kg/ha**, RMSE **$142.71$ kg/ha**, WAPE **$28.83\%$**
     - **Multi-Sensor Satellite Ridge**: MAE **$108.88$ kg/ha**, RMSE **$142.71$ kg/ha**, WAPE **$28.82\%$**
2. **Paired Statistical Significance ($N = 36$)**:
   - Mean paired absolute error difference: **$0.00\text{ kg/ha}$**.
   - Paired $t$-test: $t = 1.094$, **$p = 0.2814$** (two-sided).
   - Wilcoxon signed-rank test: $W = 220.0$, **$p = 0.0770$**.
   - Adding satellite vegetation indices provides **zero statistically significant or practical improvement**.
3. **2024 Operational Checkpoint ($N = 6$)**:
   - Baseline Thermal Ridge: MAE **$119.84$ kg/ha**, WAPE **$28.56\%$**
   - Thermal + Satellite NDVI Ridge: MAE **$119.83$ kg/ha**, WAPE **$28.56\%$**
   - Absolute difference is a negligible **$0.01$ kg/ha**.

---

## 2. Comparative Benchmark Table

All models evaluated strictly using expanding chronological folds on identical out-of-fold observations:

| Model Configuration | Evaluation Period | Folds ($N$) | MAE (kg/ha) | RMSE (kg/ha) | WAPE (%) | $R^2$ | Mean Signed Bias | Within $\pm 10\%$ | Within $\pm 20\%$ | Paired $t$-test $p$-val |
|---|---|---|---|---|---|---|---|---|---|---|
| **Baseline Thermal Ridge (Full History)** | **2011–2023 (Baseline Period)** | **13 ($N=78$)** | **104.75** | **138.10** | **32.28%** | **0.2305** | **-24.66** | **20.5%** | **35.9%** | **—** |
| *Note: Sentinel-2 cannot run on 2011–2015* | *Pre-2015 Missingness* | — | *No Satellite Data* | — | — | — | — | — | — | — |
| **Baseline Thermal Ridge (Satellite Era)** | 2018–2023 (Overlap Era) | 6 ($N=36$) | 108.87 | 142.70 | 28.82% | -0.0263 | -34.91 | 22.2% | 41.7% | 1.0000 |
| **Thermal + Satellite NDVI Ridge** | 2018–2023 (Overlap Era) | 6 ($N=36$) | 108.87 | 142.70 | 28.82% | -0.0263 | -34.90 | 22.2% | 41.7% | 0.2814 |
| **Thermal + Satellite Soil Moisture** | 2018–2023 (Overlap Era) | 6 ($N=36$) | 108.88 | 142.71 | 28.83% | -0.0263 | -34.91 | 22.2% | 41.7% | 0.6201 |
| **Thermal + MultiSensor Satellite** | 2018–2023 (Overlap Era) | 6 ($N=36$) | 108.88 | 142.71 | 28.82% | -0.0264 | -34.90 | 22.2% | 41.7% | 0.3582 |

---

## 3. Why Satellite Indices Yield Flat Gains at District Scale

1. **High Collinearity with Ground Weather Aggregates**:
   At the macro scale of an entire district ($5,000\text{ to } 12,000\text{ km}^2$), average canopy greenness (NDVI) is strongly driven by total Kharif rainfall, rainy days, and temperature anomalies ($r > 0.70$). Because the baseline model already includes these 35 meteorological features, adding optical NDVI introduces redundant information. Ridge regression L2 shrinkage distributes weights among collinear features without changing the prediction.
2. **Missing In-Season Observations Due to Monsoon Clouds**:
   During the critical flowering and squaring period (July–August), optical satellites suffer $70–82\%$ cloud contamination. Imputing or compositing across cloudy periods smooths out the very short-term moisture stress signals that differentiate average years from crash years.
3. **Severe Reduction in Training Sample Size**:
   Restricting the training dataset to the satellite era discards 18 of 28 years of ground truth data (1997–2014). Training on only 36–48 observations dramatically increases variance and the risk of overfitting.

---

## 4. Final Recommendation & Guardrails

1. **Retain Six-District Thermal Ridge on Frontend**:
   Keep `candidate_six_district_thermal` as the single user-facing prediction model on `/cotton`. It achieves a proven 13-fold CV MAE of **$104.75$ kg/ha** on the full 78-observation historical panel and provides closed-form SHAP feature contributions without depending on heavy external satellite APIs.
2. **Keep Production Gradient Boosting as Backend Default**:
   Preserve `backend/ml/artifacts/final_model.pkl` and canonical dataset `data/vidarbha_cotton_model_ready_1997_2024.csv` untouched.
3. **Future Satellite Scope**:
   Do not incorporate Sentinel-2 into the macro district-level yield predictor. Reserve Sentinel-2 for future field-level precision agriculture advisory tools where 10m spatial resolution provides genuine unique value.
