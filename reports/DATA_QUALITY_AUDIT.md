# AgriPredict-AI — Data Quality, Pipeline & Leakage Audit

**Document ID**: AGRI-DATA-AUDIT-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/final_improvement_campaign/`  
**Canonical Dataset**: `data/vidarbha_cotton_model_ready_1997_2024.csv`  
**Expected Canonical SHA-256**: `1430370e066b41431cc164fb6f12759f7d1e97bb1cb4f590f77cad2b4ee53091`  
**Status**: Verified Immutable & Intact  

---

## 1. Dataset Scope & Integrity Summary

A rigorous audit of `data/vidarbha_cotton_model_ready_1997_2024.csv` was performed without modifying the canonical asset.

| Dimension | Measured Value | Audit Finding |
|---|---|---|
| **Total Rows** | 194 | 166 rows belong to the 6 target districts; 28 rows belong to excluded Yavatmal. |
| **Total Columns** | 43 | Numerical features, district categoricals, and target column. |
| **Target Districts** | 6 | Akola, Amravati, Buldhana, Nagpur, Wardha, Washim. |
| **Temporal Span** | 1997–2024 (28 years) | Akola, Amravati, Buldhana, Nagpur, Wardha: 28 years each. Washim: 26 years (1999–2024; district created in 1998). |
| **Duplicate (District, Year) Keys** | **0** | Every observation is unique and correctly keyed. |
| **Target Column Missingness** | **0.0%** | Zero missing values in `yield_target_kg_ha` across all 166 observations. |
| **Target Units** | Kilograms per hectare (kg/ha) | Official lint cotton conversion ($1 \text{ bale} = 170\text{ kg}$). Minimum: $48.5$ kg/ha (Nagpur 1997); Maximum: $722.5$ kg/ha (Amravati 2016). |

---

## 2. Target Leakage & Lag Formulation Verification

We tested whether historical yield anchors (`previous_year_yield_kg_ha`, `previous_2year_yield_kg_ha`, `rolling_3yr_yield_mean_kg_ha`) contain any forward-looking target leakage:

```python
# Verification equations executed across all 6 districts:
df["computed_lag1"] = df.groupby("district")["yield_target_kg_ha"].shift(1)
df["computed_lag2"] = df.groupby("district")["yield_target_kg_ha"].shift(2)
df["computed_roll3"] = df.groupby("district")["yield_target_kg_ha"].transform(
    lambda s: s.shift(1).rolling(3, min_periods=1).mean()
)
```

### Verification Findings:
1. **Lag 1 Discrepancy**: $\max | \text{previous\_year\_yield} - \text{shift}(1) | = \mathbf{0.000000}$
2. **Lag 2 Discrepancy**: $\max | \text{previous\_2year\_yield} - \text{shift}(2) | = \mathbf{0.000000}$
3. **Rolling 3-Year Mean Discrepancy**: $\max | \text{rolling\_3yr\_mean} - \text{shift}(1).\text{rolling}(3) | = \mathbf{1.705 \times 10^{-13}}$ (machine floating point epsilon).
4. **Boundary Rows**: Missing values in lag features occur solely at the historical boundaries (1997 has no $T-1$ lag; 1997–1998 has no $T-2$ lag). During chronological validation (2011–2023), zero missing values exist in any anchor feature.
5. **Verdict**: **Zero target leakage exists in the canonical lag or anchor formulation.**

---

## 3. Operational Timing & Feature Availability Audit

In production agricultural forecasting, predictions are required before or during harvest. We evaluated the operational availability of each feature group:

| Feature Group | Temporal Coverage | Operational Availability Date | Deployment Viability |
|---|---|---|---|
| **Kharif Rainfall Aggregates** (`rainfall_kharif_mm`, `rainy_days_kharif`, `rainfall_max_1day_kharif_mm`) | June 1 to October 31 | **November 1** | **Fully Operational**: Matches start of major picking flushes in Vidarbha. |
| **Monsoon Rainfall Aggregates** (`rainfall_monsoon_mm`, `rainy_days_monsoon`) | June 1 to September 30 | **October 1** | **Pre-Harvest Operational**: Available before initial harvest opening. |
| **Crop-Stage Rainfall** (June sowing, July–Aug vegetative, Sept flowering, Oct harvest) | Month-by-month | **Available sequentially at month close** | **In-Season Tracking Operational**: Allows mid-season trajectory updates. |
| **Temperature Aggregates** (`tmax_kharif_mean_c`, `tmin_kharif_mean_c`, `tmax_hot_days_ge35_kharif`) | June 1 to October 31 | **November 1** | **Fully Operational**. |
| **Cotton Area** (`cotton_area_000ha`) | Sowing acreage | **Late August** | **Operational**: Published by Dept of Agriculture by Aug 31. |
| **Annual Aggregates** (`rainfall_annual_mm`, `tmax_annual_mean_c`) | January 1 to December 31 | **December 31** | **Late/Historical**: Annual totals close after 1st and 2nd pickings. In practice, annual rainfall is $96.4\%$ collinear with Kharif rainfall ($r = 0.964$). |

---

## 4. API Schema & Inference Consistency Audit

We audited the API input pipeline (`backend/services/cotton_input_builder.py`, `backend/routes/cotton.py`, and `backend/schemas/request_schemas.py`) against the training schema:

1. **Request Schema**: `CottonYieldPredictionRequest` accepts:
   - `district`: Validated against 6 Vidarbha districts (`Akola`, `Amravati`, `Buldhana`, `Nagpur`, `Wardha`, `Washim`). Yavatmal is blocked.
   - `target_year`: Constrained between 1997 and 2024.
   - `model_version`: Defaults to `production` on backend; supports `candidate_six_district_thermal`.
2. **Inference Feature Construction**:
   - For historical years ($\le 2024$), `cotton_input_builder.py` loads canonical historical records.
   - For `candidate_six_district_thermal`, `cotton_predictor.py` constructs `extreme_heat_ratio` and `diurnal_range_kharif` dynamically and evaluates the delta from `rolling_3yr_yield_mean_kg_ha`.
3. **Schema Match**: All 37 feature column names and dtypes in inference match the training pipeline exactly. No feature mismatch or silent imputation discrepancies exist.
