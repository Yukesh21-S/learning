# Readmission dataset (MIMIC-III demo)

Files:
- readmission_dataset.csv: Engineered features and 30-day readmission label
- readmission_dataset.parquet: Same content in Parquet

Key columns:
- SUBJECT_ID, HADM_ID: Patient and admission identifiers
- ADMITTIME, DISCHTIME: Admission and discharge timestamps
- ADMISSION_TYPE, ADMISSION_LOCATION, DISCHARGE_LOCATION, INSURANCE, ETHNICITY, DIAGNOSIS
- GENDER, age_years: Demographics; age computed at admission, clipped [0,120]
- los_days: Length of stay in days
- num_icd_codes: Count of ICD9 codes on the admission
- comorbidity_index_simple: Sum of the comorbidity flags below
- cmb_diabetes, cmb_hypertension, cmb_chf, cmb_ckd, cmb_copd_asthma, cmb_cad, cmb_stroke, cmb_cancer: Comorbidity flags by ICD9 prefix (simplified)
- num_rx_entries, num_unique_drugs: Prescription counts during admission
- any_opioid, any_anticoag, any_insulin: High-risk drug flags (substring match)
- readmit_30d: Target label, True if next admission for same SUBJECT_ID occurs within 30 days of discharge

Notes:
- This dataset is derived from ADMISSIONS, PATIENTS, DIAGNOSES_ICD, PRESCRIPTIONS tables in the MIMIC-III demo.
- Comorbidity mappings are simplified and not equivalent to Charlson/Elixhauser indices.