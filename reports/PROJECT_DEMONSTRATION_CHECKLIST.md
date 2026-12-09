# AgriPredict-AI — Final Project Demonstration & Viva Checklist

**Target Scope**: 6 Vidarbha Districts (`Akola`, `Amravati`, `Buldhana`, `Nagpur`, `Wardha`, `Washim`)  
**Audience**: Project Evaluators, College Viva Examiners, and Agronomic Demonstration Observers  
**Application URLs**:
- Frontend UI: `http://127.0.0.1:5173`
- Backend API & Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`

---

## Pre-Demonstration Setup Checklist

Before starting the live demonstration, confirm both daemon servers are active:

1. **Backend Server**:
   ```powershell
   cd C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI
   python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
   ```
   *Verification*: Open `http://127.0.0.1:8000/api/health` -> Returns `{"status":"ok"}`.

2. **Frontend Server**:
   ```powershell
   cd C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI\frontend
   npm run dev -- --host 127.0.0.1 --port 5173
   ```
   *Verification*: Open `http://127.0.0.1:5173` in a browser.

---

## Demonstration Script & Step-by-Step Walkthrough

### Step 1: Dashboard & Six-District Geographic Scope Audit
- [ ] **Action**: Open the homepage / Dashboard (`http://127.0.0.1:5173/`).
- [ ] **What to Point Out**:
  - The map and district selectors display exactly **six** Vidarbha districts: **Akola, Amravati, Buldhana, Nagpur, Wardha, Washim**.
  - **Zero Presence of Yavatmal**: Show examiners that Yavatmal is not listed in dropdowns, cards, or legends.
  - Explain the agronomic justification: Yavatmal was isolated into a separate research regime due to historical reporting volatility, focusing the current candidate models strictly on the homogeneous northern Vidarbha cotton tract.

---

### Step 2: Cotton Yield Prediction with User-Facing Six-District Thermal Ridge Model
- [ ] **Action**: Navigate to **Cotton Yield** (`/cotton`).
- [ ] **Review Step 4 (Model Card)**:
  - Verify that the ordinary prediction interface presents **one clean, compact, non-interactive model card**:
    - **Title**: *Prediction Model: Six-District Thermal Ridge*
    - **Subtitle**: *Experimental six-district model; chronological CV MAE 104.75 kg/ha.*
    - **Badges**: `13-Fold CV MAE: 104.75 kg/ha`, `CV RMSE & WAPE: 138.10 kg/ha · 32.3%`, `Feature Regime: Thermal + 3yr Rolling`.
  - Point out that complex multi-model dropdowns and confusing candidate grids have been simplified for end-users, while the backend maintains the production model default for API backwards compatibility.
- [ ] **Select Inputs**:
  - District: `Akola`
  - Target Year: `2024`
- [ ] **Click**: **Calculate Yield Forecast**.
- [ ] **Expected Outcome**:
  - Predicted yield appears instantly (~444.4 kg/ha for Akola 2024 baseline).
  - Selected Model badge confirms `candidate_six_district_thermal`.
  - Baseline rolling anchor is retrieved (3-year historical yield mean of ~444.4 kg/ha).
- [ ] **Viva Talking Point**:
  - The Thermal Ridge model regularizes 38 biophysically scaled features, focusing on `extreme_heat_ratio` and `diurnal_range_kharif`.
  - It reduces 13-fold chronological cross-validation error from 116.42 kg/ha (retrained GB) to **104.75 kg/ha**.

---

### Step 3: Backend Production Default & Dual-Engine Verification
- [ ] **Action**: Open Swagger UI (`http://127.0.0.1:8000/docs`) or use curl/Postman to inspect `/api/cotton/predict`.
- [ ] **Demonstrate Backend Default Integrity**:
  - Execute a POST to `/api/cotton/predict` with only `{"district": "Akola", "target_year": 2024}` (omitting `model_version`).
  - Response confirms `model_version: "production"` and uses the protected Gradient Boosting artifact (`final_model.pkl`).
  - Pass `{"model_version": "candidate_six_district_thermal"}` to invoke the Thermal Ridge candidate.
- [ ] **Viva Talking Point**:
  - Explain the dual-engine design: The backend guarantees backward compatibility by defaulting to the production Gradient Boosting model, while the frontend intentionally routes to the superior Thermal Ridge candidate based on empirical validation.

---

### Step 4: Explainable AI (XAI) & SHAP Waterfall Inspection
- [ ] **Action**: Scroll to the **Model Explanation & SHAP Waterfall** section on the prediction results screen.
- [ ] **Verify Waterfall Visualization**:
  - Base Anchor value is shown (e.g. 3-year rolling district baseline).
  - Top positive contributors (e.g. favorable Kharif rainfall, optimal minimum temperature).
  - Top negative penalties (e.g. heat stress days exceeding 35°C: `extreme_heat_ratio`).
- [ ] **Demonstrate Exact Additivity**:
  - Point out that for the Ridge candidate, SHAP values are calculated in closed form:
    $$\text{Predicted Yield} = \text{Anchor} + \text{Intercept} + \sum \phi_i$$
  - The sum matches the predicted yield with mathematical precision ($|\text{diff}| < 0.05\text{ kg/ha}$).
- [ ] **Viva Talking Point**: Contrast this transparent additivity with "black-box" neural networks, explaining its critical value for agricultural credit officers and crop insurance assessors.

---

### Step 5: Test All Six Target Districts
- [ ] **Action**: Repeat predictions across each of the 6 districts using the Thermal Candidate:
  1. **Akola**: Top-performing district (CV MAE: 69.39 kg/ha).
  2. **Amravati**: Region with highest historical variance (CV MAE: 161.47 kg/ha).
  3. **Buldhana**: Western dry-zone district (CV MAE: 128.38 kg/ha).
  4. **Nagpur**: Eastern Vidarbha zone (CV MAE: 70.46 kg/ha).
  5. **Wardha**: Central cotton tract (CV MAE: 104.75 kg/ha).
  6. **Washim**: High clay content soil district (CV MAE: 94.04 kg/ha).
- [ ] **Expected Outcome**: All 6 districts produce finite, realistic predictions in kg/ha without runtime errors.

---

### Step 6: Live Weather Intelligence & Graceful Fallback
- [ ] **Action**: Navigate to **Weather Information** (`/weather`).
- [ ] **Select**: `Nagpur` (or any Maharashtra district).
- [ ] **Expected Outcome**:
  - Live temperature (°C), humidity (%), rainfall estimate (mm), and wind speed (km/h) are displayed.
  - Weather condition card (e.g., "Clear", "Partly Cloudy") renders dynamically.
- [ ] **Viva Talking Point**:
  - Explain the multi-tier weather architecture: Primary call routes to OpenWeatherMap if an API key is configured; otherwise, it automatically falls back to Open-Meteo's open-access API or vetted regional agro-meteorological averages, ensuring 100% demo uptime without API billing dependencies.

---

### Step 7: Crop Suitability & Recommendation Advisory
- [ ] **Action**: Navigate to **Crop Suitability / Recommendation** (`/recommendation`).
- [ ] **Input Agronomic Parameters**:
  - Nitrogen (N): `90` kg/ha
  - Phosphorus (P): `50` kg/ha
  - Potassium (K): `60` kg/ha
  - Soil pH: `6.5`
  - District: `Pune` or `Amravati`
- [ ] **Click**: **Recommend Crop**.
- [ ] **Expected Outcome**:
  - Ranked recommendations appear for the 3 vetted crops: **Tomato, Onion, Sugarcane**.
  - Tomato receives top recommendation due to optimal pH (6.0–7.0) and balanced N-P-K profile.
  - Confidence percentage and agronomic justification cards are rendered.
- [ ] **Viva Talking Point**:
  - Clearly distinguish this module: It is a statewide agronomic classifier (36 districts, 3 crops) using Random Forest, operating independently of the Vidarbha cotton regression model.

---

### Step 8: Multi-Year Future Scenario Forecasting (2027–2031)
- [ ] **Action**: Navigate to **Future Forecast** (`/future-forecast`).
- [ ] **Select District**: `Wardha`.
- [ ] **Explore Scenarios**:
  - Toggle between **Normal**, **Dry**, and **Wet** scenarios.
- [ ] **Expected Outcome**:
  - Yield forecast trajectory displays projected yields for harvest years **2027, 2028, 2029, 2030, and 2031**.
  - Shaded uncertainty envelope visualizes empirical historical residual bounds ($\pm 1\sigma$).
  - Dry scenario shows depressive yield stress; Wet scenario illustrates recovery trajectory.
- [ ] **Viva Talking Point**:
  - Explain that these are direct multi-step horizon models ($h=3$ to $h=7$) stress-tested against climatological anomaly scenarios, rather than uncertain deterministic weather forecasts.

---

### Step 9: Historical Prediction Audit Logs & SQLite Persistence
- [ ] **Action**: Navigate to **Prediction History** (`/history`).
- [ ] **Expected Outcome**:
  - A chronological table displays all predictions generated during this session and previous runs.
  - Table columns show: **Timestamp, District, Crop / Domain, Model Version, Predicted Yield, and Parameters**.
  - Show the examiner that switching between `production` and `candidate_six_district_thermal` is logged transparently.
- [ ] **Viva Talking Point**:
  - Demonstrates enterprise compliance and traceability, enabling retrospective error audits when actual post-harvest yields are recorded by the state agriculture board.

---

### Step 10: Defensive Boundary Enforcement (Yavatmal HTTP 422 Interception)
- [ ] **Action**: Open Swagger UI at `http://127.0.0.1:8000/docs#/Cotton/predict_cotton_yield_api_cotton_predict_post`.
- [ ] **Execute Request**:
  ```json
  {
    "district": "Yavatmal",
    "target_year": 2024,
    "model_version": "candidate_six_district_thermal"
  }
  ```
- [ ] **Expected Outcome**:
  - Response Code: `HTTP 422 Unprocessable Entity`.
  - Detail message: `"District 'Yavatmal' is not supported by candidate_six_district_thermal. Supported districts: ['Akola', 'Amravati', 'Buldhana', 'Nagpur', 'Wardha', 'Washim']"`.
- [ ] **Viva Talking Point**:
  - Illustrates defensive engineering: The backend refuses out-of-scope inference requests even if an external caller bypasses the frontend UI filters.

---

### Step 11: Automated Test Suite & Production Build Verification
- [ ] **Action**: In the terminal, run the full test suite in front of examiners:
  ```powershell
  python -m pytest backend/tests/ -v
  ```
- [ ] **Expected Result**: **109 passed**, 0 failed in ~7 seconds.
- [ ] **Action**: Build the frontend bundle:
  ```powershell
  cd frontend; npm run build
  ```
- [ ] **Expected Result**: Production build compiles cleanly in under 1 second.

---

## Summary of Demonstration Highlights

| Feature Area | Demonstration Component | Primary Talking Point |
| :--- | :--- | :--- |
| **Geographic Scope** | 6-district UI & map | Strictly excludes Yavatmal; focused on northern Vidarbha cotton tract. |
| **Dual-Model Architecture** | UI Thermal Ridge & API Production Default | Clean single-model UI for farmers with robust backend default preservation. |
| **Explainability** | SHAP Waterfall chart | Closed-form exact additivity provides auditable agronomic justification. |
| **Weather** | Live Open-Meteo integration | Real-time weather intelligence with zero API key dependencies. |
| **Crop Matching** | N-P-K & pH suitability | Random Forest classification for Tomato, Onion, and Sugarcane. |
| **Long-Term Planning** | 2027–2031 scenario forecasting | Direct multi-step models with empirical error bands under weather stress. |
| **Governance & Safety** | SQLite audit log & HTTP 422 guardrails | Strict data validation, model version logging, and defensive error handling. |
| **Code Quality** | 109 automated tests | Comprehensive coverage of temporal leakage, schema validation, and routes. |
