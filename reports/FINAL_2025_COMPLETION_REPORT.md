# AgriPredict-AI — Final 2025 Work Completion & Verification Report

**Completion Date:** 2026-12-02  
**Scope:** Strictly Six Approved Vidarbha Cotton Districts (`Akola`, `Amravati`, `Buldhana`, `Nagpur`, `Wardha`, `Washim`). **Cotton only; `Yavatmal` and all other crops excluded.**  
**Integrity Guarantee:** Zero edits to production model artifacts, canonical datasets, Phase 3–7 experiments, or the 2026–2031 forecasting system (`153/153` protected SHA-256 hashes verified unchanged).

---

## 1. Initial Inspection Status Table (Before Finalization Actions)

| Workstream / Artifact | Initial Status | Inspection Finding | Resolution Taken |
| :--- | :---: | :--- | :--- |
| Locked 6-district 2025 pipeline (`experimental_2025_six_district_synthetic/`) | **Completed** | Model (`locked_experimental_2025_model.joblib`), config, provenance/leakage audit, `2025_six_district_predictions.csv`, and `2025_six_district_metrics.json` present and valid (`0.0` rounding mismatch). | Verified immutably; preserved unchanged. |
| Independent 2025 candidate evaluation (`experimental_2025_final_evaluation/`, `experimental_2025_improvement_research/`) | **Completed** | Exp5/Exp6 evaluated and rejected at Phase C decision gate; existing locked 2025 baseline retained. | Verified unchanged via `pytest`. |
| Backend 2025 API route (`backend/routes/future_forecast.py`) | **Completed** | `/api/cotton/future-forecast/2025/{district}` serves 6-district CSV/JSON, rejects `Yavatmal` (`400`), labels `experimental_end_of_season_hindcast` and provisional status. | Verified via FastAPI `TestClient`. |
| Frontend 2025 displays (`CottonYieldPage.jsx`, `Dashboard.jsx`, `api.js`) | **Completed** | Both pages fetch `/api/cotton/future-forecast/2025/{district}`, filter to 6 approved districts, match JSON/CSV fallback metrics, and display provisional disclaimer. | Verified `npm run build` (`0` errors) and `npm run lint` (`0` errors). |
| Automated test suite (`backend/tests/test_backend_api.py`) | **Failed (1/319)** | `test_experimental_2025_hindcast_valid` line 198 still asserted legacy `"experimental_out_of_sample_hindcast"` instead of `"experimental_end_of_season_hindcast"` returned by `future_forecast.py`. | **Fixed** test assertion in `backend/tests/test_backend_api.py` and re-verified **319/319 passing** (`0` failures). |
| Legacy 7-district 2025 CSVs (`data/cotton_2025_experimental_predictions.csv`, `data/cotton_2025_experimental_model_input.csv`) | **Preserved Legacy / Protected** | Protected by existing regression SHA-256 test hashes (`Yavatmal` row exists in legacy CSVs; 6-district filters isolate it). | Kept unmodified to honor SHA-256 locks; documented provenance distinction explicitly. |
| Formal 2025 Completion Documentation & Hash Proof | **Pending** | Missing unified `FINAL_2025_COMPLETION_REPORT.md` and `153`-file before/after SHA-256 verification ledger. | **Completed** (`reports/FINAL_2025_COMPLETION_REPORT.md`, `protected_hashes_2025_before.json`, `protected_hashes_2025_after.json`). |

---

## 2. Final 2025 Predictions & Permitted Evaluation Metrics (Six Approved Districts)

> **Critical Epistemic Distinction:**  
> - All 2025 yield figures labeled `predicted_yield_kg_ha` are **model estimates** produced by `locked_experimental_2025_model.joblib` (`HistGradientBoosting`, `Existing_Synth_Strict`, synthetic weight `0.10`, trained `1997–2024`: `166` real + `858` provenance-filtered synthetic rows) using **observed 2025 end-of-season weather**.  
> - All 2025 benchmark figures (`actual_third_advance_kg_ha`) are **provisional 2025–26 Third Advance Estimates**, **NOT final audited DES district actuals**. Because final audited 2025 actuals are not yet published, final real-world accuracy cannot yet be definitively established.

### Overall Six-District Metrics
Source: [2025_six_district_metrics.json](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/ml/experiments/experimental_2025_six_district_synthetic/2025_six_district_metrics.json) & [2025_six_district_predictions.csv](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/ml/experiments/experimental_2025_six_district_synthetic/2025_six_district_predictions.csv)

| Metric | Value (from JSON, unrounded predictions) | CSV 2-Dec Re-computation | Notes |
| :--- | :---: | :---: | :--- |
| **MAE** | **36.994484 kg/ha** | `36.993333 kg/ha` | Mean predicted `476.57 kg/ha` vs mean provisional benchmark `464.04 kg/ha` |
| **RMSE** | **44.028440 kg/ha** | `44.027484 kg/ha` | Bounded errors (`5.94` to `73.38 kg/ha`) |
| **R²** | **-0.085655** | `-0.085608` | Negative R² indicates predictions are not uniformly better than the 6-district provisional mean baseline |
| **MAPE** | **8.008631%** | `8.008375%` | Across `N = 6` approved cotton districts (`Yavatmal` excluded) |

### District-Wise Summary (`kg/ha`)

| District | Crop | Provisional 2025–26 Benchmark (`actual_third_advance_kg_ha`) | Predicted 2025 Yield (`predicted_yield_kg_ha`) | Exact `joblib` Inference (`round 4`) | Signed Error (`kg/ha`) | Abs Error (`kg/ha`) | Percentage Error (`%`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Akola** | Cotton | 406.52 | **470.48** | 470.4814 | +63.96 | 63.96 | 15.73% |
| **Amravati** | Cotton | 508.56 | **540.76** | 540.7625 | +32.20 | 32.20 | 6.33% |
| **Buldhana** | Cotton | 420.00 | **425.94** | 425.9433 | +5.94 | 5.94 | 1.42% |
| **Nagpur** | Cotton | 495.46 | **422.08** | 422.0787 | -73.38 | 73.38 | 14.81% |
| **Wardha** | Cotton | 443.92 | **466.00** | 465.9988 | +22.08 | 22.08 | 4.97% |
| **Washim** | Cotton | 509.77 | **534.17** | 534.1696 | +24.40 | 24.40 | 4.79% |

- Direct round-trip inference from `locked_experimental_2025_model.joblib` on the 6 approved districts of [cotton_2025_experimental_model_input.csv](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/data/cotton_2025_experimental_model_input.csv) matched `2025_six_district_predictions.csv` (`2`-decimal) with **`max_abs_diff = 0.0 kg/ha`**.

---

## 3. Data Provenance & Integrity Audit

- **2025 Gridded Weather Sources (`data/weather/2025/`):**
  - `Rainfall_ind2025_rfp25.grd` (`25,425,900` bytes, SHA-256 prefix `b4fa5ffb389496c0`): IMD `0.25° × 0.25°` daily gridded rainfall (`756.17–1078.15 mm` monsoon across the 6 districts; distinct district resolution).
  - `Maxtemp_MaxT_2025 (2).GRD` (`1,403,060` bytes, SHA-256 prefix `673775eafe685d18`) and `Mintemp_MinT_2025 (1).GRD` (`1,403,060` bytes, SHA-256 prefix `371bc1866e4c3d94`): IMD `1.0° × 1.0°` daily gridded Tmax/Tmin. Note: `Akola`, `Amravati`, and `Washim` map to the same coarse `1.0°` grid cell (`tmax_kharif_mean_c = 31.410 °C`, `tmin_kharif_mean_c = 22.580 °C`), while `Buldhana`, `Nagpur`, and `Wardha` map to distinct `1.0°` cells.
- **Historical Yield Lags (`previous_year_yield_kg_ha`, `previous_2year_yield_kg_ha`, `rolling_3yr_yield_mean_kg_ha`):**
  - Cross-checked all 6 rows of `data/cotton_2025_experimental_model_input.csv` against canonical `2022–2024` yields in `backend/data/vidarbha_cotton_model_ready_1997_2024.csv`: **`0` missing values**, **`0.0 kg/ha` mismatch** across all 6 districts.
- **Training Provenance & Non-Leakage:**
  - Strict separation from `2024/2025` during CV model selection (`2011–2023`, `excluded_from_selection = [2024, 2025]`, `benchmark_2025_accessed_before_lock = false`). All provenance-filtered synthetic rows enforce `max(anchor_years) < fold_year` and exclude `Yavatmal`.
- **Legacy 7-District Files Clarification:**
  - `data/cotton_2025_experimental_predictions.csv` and `backend/ml/evaluation/experimental_2025_train_to_2024/` reflect earlier 7-district baseline runs (`MAE 39.29` / `Yavatmal` present) and remain untouched because regression SHA-256 locks protect them. All live backend/frontend 2025 views serve strictly the 6-district locked output in `experimental_2025_six_district_synthetic/`.

---

## 4. Backend, Frontend, Validation & Test Results

- **Backend API (`backend/routes/future_forecast.py`):**
  - `GET /api/cotton/future-forecast/2025/{district}` returns valid `200 OK` responses for all 6 approved districts and rejects `Yavatmal` / unknown districts with HTTP `400`.
- **Frontend UI (`frontend/src/pages/CottonYieldPage.jsx`, `frontend/src/pages/Dashboard.jsx`, `frontend/src/services/api.js`):**
  - Both pages fetch live `/api/cotton/future-forecast/2025/{district}` data, render identical `36.99 / 44.03 / -0.0857 / 8.01%` metrics, show all 6 approved districts without `Yavatmal`, and display explicit provisional `2025–26 Third Advance Estimate` + `end-of-season hindcast` warnings.
  - `npm run build` (Vite v8.2.2): **0 errors** (`built in 2.05s`).
  - `npm run lint` (oxlint): **0 errors** (`27` pre-existing warnings in non-modified files).
  - Note: Playwright browser E2E (`frontend/e2e/agripredict.spec.js`) requires live Vite + Uvicorn servers and was not executed in this headless verification pass; `agripredict.spec.js` test 14 matches all inspected DOM strings and API payloads.
- **Automated Backend Pytest Verification:**
  - Updated `backend/tests/test_backend_api.py` (`test_experimental_2025_hindcast_valid`, lines 192–207) to assert `"experimental_end_of_season_hindcast"`, `actual.is_provisional is True`, `len(supported_districts) == 6`, and `"Yavatmal" not in data["supported_districts"]`.
  - Full backend pytest run (`pytest backend/tests/ -q`) after final code edit: **319 passed, 0 failed, 2 warnings in 43.60s**.

---

## 5. Files Modified / Created & Protected Hash Ledger

- **Modified (`1` file):** [test_backend_api.py](file:///C:/Users/karta/.gemini/antigravity/scratch/AgriPredict-AI/backend/tests/test_backend_api.py#L192-L207) (aligned test assertion with `backend/routes/future_forecast.py` and verified 6-district / provisional payload fields).
- **Created (`3` report/audit files):**
  - `reports/protected_hashes_2025_before.json`
  - `reports/protected_hashes_2025_after.json`
  - `reports/FINAL_2025_COMPLETION_REPORT.md`
- **Protected Hashes:** `153/153` protected production, canonical, legacy 2025, 2026–2031 future-forecasting, backend route, and Phase 3–7 files verified byte-for-byte identical via SHA-256.
