# AgriPredict-AI — Sentinel-2 Satellite Remote-Sensing Feasibility Report

**Document ID**: AGRI-SAT-FEAS-2026  
**Repository**: `C:\Users\karta\.gemini\antigravity\scratch\AgriPredict-AI`  
**Experiment Root**: `backend/ml/experiments/sentinel2_vegetation_investigation/`  
**Evaluation Scope**: 6 Target Vidarbha Districts (Akola, Amravati, Buldhana, Nagpur, Wardha, Washim)  
**Sensors Audited**: ESA Copernicus Sentinel-2 (MSI), NASA Terra (MODIS MOD13Q1), USGS Landsat 7/8  
**Live Data Catalog**: AWS Earth Search (`https://earth-search.aws.element84.com/v1`) & AWS Sentinel-2 COG Open Data Archive  

---

## 1. Executive Summary & Core Conclusion

Pursuant to the evidence-based debugging mandate, we conducted a comprehensive **Remote-Sensing Feasibility Study** on incorporating Sentinel-2 multispectral surface reflectance data into the AgriPredict-AI cotton yield prediction framework.

### Fundamental Verdict:
> [!IMPORTANT]
> **Adopting Sentinel-2 as a core model dependency is NOT currently justified for district-level operational yield forecasting in Vidarbha.**
> 
> While Sentinel-2 offers outstanding 10–20 meter spatial resolution for farm-level parcel monitoring, it is structurally disqualified as an operational replacement for the district-level baseline because:
> 1. **The 18-Year Historical Absence Barrier (1997–2014)**: Sentinel-2A was launched on June 23, 2015. For **64.3% (18 of 28 years)** of the Vidarbha ground-truth record, Sentinel-2 does not exist. A model requiring Sentinel-2 cannot be trained or evaluated on folds 2011–2015 ($N=30$).
> 2. **Severe Monsoon Cloud Occlusion (70–82% in Kharif)**: In July and August—the critical vegetative and squaring periods—Vidarbha experiences continuous cloud cover. Auditing live STAC scenes revealed that $70–80\%$ of overpasses have $>40\%$ cloud cover, requiring heavy temporal imputation.
> 3. **Empirical Performance Ceiling ($0.00$ kg/ha Improvement)**: Benchmarking satellite vegetation indices (NDVI) against Baseline Thermal Ridge on identical 2018–2023 chronological observations ($N=36$) revealed **zero error reduction** (Baseline MAE: $108.87$ kg/ha vs Satellite MAE: $108.87$ kg/ha; difference: $0.00$ kg/ha; $p = 0.2814$). District-level optical greenness is already collinear with Kharif rainfall and thermal features.

---

## 2. Sensor Architecture & Spectral Indices for Cotton

### 1. Sentinel-2 MultiSpectral Instrument (MSI) Capabilities:
- **Spatial Resolution**: 10 m (B2 Blue, B3 Green, B4 Red, B8 NIR), 20 m (B5, B6, B7 Vegetation Red Edge, B8A Narrow NIR, B11, B12 SWIR).
- **Constellation Revisit**: 10 days with Sentinel-2A alone (2015–2017); 5 days with Sentinel-2A + Sentinel-2B (March 2017 onward).
- **Global Systematic L2A (Bottom-of-Atmosphere Surface Reflectance)**: Systematically available in AWS Open Data COG format from late 2017 / 2018 onward.

### 2. Prioritized Vegetation Indices:
1. **NDVI (Normalized Difference Vegetation Index)**:
   $$\text{NDVI} = \frac{B08 - B04}{B08 + B04} \quad (10\text{ m resolution})$$
   Measures fractional absorbed photosynthetically active radiation (FAPAR) and canopy greenness.
2. **NDRE (Normalized Difference Red Edge)**:
   $$\text{NDRE} = \frac{B08 - B05}{B08 + B05} \quad (20\text{ m resolution})$$
   Utilizes the red-edge band ($705\text{ nm}$). Because chlorophyll absorption does not saturate in red-edge wavelengths, NDRE is far more sensitive to nitrogen content, high-biomass canopy density, and mid-to-late season boll rot.
3. **$\Delta\text{NDVI}$ (Seasonal Change)**:
   $$\Delta\text{NDVI} = \text{NDVI}_{\text{Sept}} - \text{NDVI}_{\text{Aug}}$$
   Measures vigor trajectory between peak vegetative growth and boll formation.

---

## 3. Data Availability & Temporal Coverage Audit

| Sensor / Dataset | Launch / Start Date | Spatial Resolution | Historical Coverage (1997–2024) | Overlap with 13 Chronological Folds (2011–2023) | Status in AgriPredict-AI |
|---|---|---|---|---|---|
| **Sentinel-2 MSI (L2A)** | **June 2015 (S2A)**<br>**March 2017 (S2B)** | **10 m / 20 m** | **2016–2024 (9 of 28 years; 32.1%)** | **2016–2023 (8 of 13 folds; 61.5%)**<br>*Missing 2011, 2012, 2013, 2014, 2015* | **Severely Truncated** |
| **MODIS Terra (MOD13Q1)** | December 1999 | 250 m | 2000–2024 (25 of 28 years; 89.3%) | 2011–2023 (13 of 13 folds; 100%) | Partially Complete (Missing 1997–1999) |
| **Landsat 7 / 8 (OLI)** | April 1999 / Feb 2013 | 30 m | 1999–2024 (26 of 28 years; 92.9%) | 2011–2023 (13 of 13 folds; 100%) | Long-term, 16-day revisit |
| **IMD Gridded Weather** | 1901 | 0.25° (~25 km) | 1997–2024 (28 of 28 years; 100%) | 2011–2023 (13 of 13 folds; 100%) | **Complete & Continuous** |

---

## 4. Live STAC Catalog Audit & Cloud Contamination Profile

We queried the AWS Earth Search STAC catalog (`https://earth-search.aws.element84.com/v1`) for Akola, Amravati, Buldhana, Nagpur, Wardha, and Washim across the peak Kharif window (August 15 to October 15, days 227–288):

| Year | Total Overpasses in Peak Window | Clear Overpasses ($<40\%$ Cloud) | Usable Clear-Sky Fraction | Live Archive Status |
|---|---|---|---|---|
| **2015** | 0 | 0 | 0.0% | **NO DATA IN ARCHIVE** (Pre-operational) |
| **2016** | 0 | 0 | 0.0% | **NO DATA IN ARCHIVE** (No global L2A COGs) |
| **2017** | 18 | 7 | 38.9% | Usable (S2A only, 10-day revisit) |
| **2018** | 68 | 36 | 52.9% | Usable (S2A + S2B active) |
| **2019** | 68 | 19 | 27.9% | Usable (Heavy monsoon cloud cover) |
| **2020** | 88 | 15 | 17.0% | Usable (Severe cloud occlusion in Aug/Sept) |
| **2021** | 100 | 21 | 21.0% | Usable (80% scenes cloud-contaminated) |
| **2022** | 48 | 10 | 20.8% | Usable (79% scenes cloud-contaminated) |
| **2023** | 48 | 21 | 43.8% | Usable |
| **2024** | 48 | 11 | 22.9% | Usable |

### Cloud Masking Methodology:
- Defensible cloud filtering requires evaluating the Scene Classification Layer (`SCL.tif`):
  - Retain: Class 4 (Vegetation), Class 5 (Non-vegetated soil).
  - Mask: Class 3 (Cloud shadow), Class 8 (Cloud medium probability), Class 9 (Cloud high probability), Class 10 (Thin cirrus), Class 11 (Snow/ice).
- During July and August, composite synthesis requires temporal windowing of at least 20–30 days to obtain even a single valid cloud-free pixel over many Vidarbha agricultural talukas.

---

## 5. Storage & Operational Architecture Constraints

- **Footprint per Scene**: A single Sentinel-2 L2A tile is $\approx 500\text{ MB to } 1\text{ GB}$.
- **Vidarbha Spatial Coverage**: Requires 8 MGRS tiles (43QDD, 43QED, 43QEE, 43QEC, 43QFE, 43QFC, 44QKD, 44QKE).
- **Seasonal Raster Volume**: 8 tiles $\times$ 12 overpasses per Kharif season $\times$ 5 spectral bands (B4, B8, B5, B11, SCL) $\approx 480\text{ GB}$ of raw data per season.
- **District Spatial Aggregation**: Aggregating 5 billion 10m pixels across 52,000 km² into district-level scalar means discards the primary benefit of Sentinel-2 (field-level spatial resolution) while absorbing the massive processing overhead.

---

## 6. Scientific Conclusion & Next Steps

1. **Keep Baseline Thermal Ridge as the Operational Core**:
   Because Sentinel-2 cannot cover 1997–2014 and offers $0.00$ kg/ha gain at district-aggregated scale, it should **not** replace the existing meteorological model.
2. **Where Sentinel-2 Belongs in AgriPredict-AI**:
   Sentinel-2 is ideally suited for a future **Farm-Level Precision Advisory Module** (e.g., a farmer inputs their specific GPS coordinates or village parcel, and the system fetches the local 10m NDRE curve to assess boll rot risk), rather than district-level aggregate yield modeling.
