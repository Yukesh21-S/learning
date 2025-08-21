#!/usr/bin/env python3

import os
import sys
import gzip
import io
from datetime import timedelta
from typing import List

import pandas as pd

RAW_DIR = "/workspace/data/mimiciii_demo/raw"
PROCESSED_DIR = "/workspace/data/mimiciii_demo/processed"


def read_csv_auto(path: str, datetime_cols: List[str] | None = None) -> pd.DataFrame:
	if path.endswith('.gz'):
		with gzip.open(path, 'rb') as f:
			content = f.read()
			df = pd.read_csv(io.BytesIO(content))
	else:
		df = pd.read_csv(path)
	# Normalize columns to uppercase to simplify downstream code
	df.columns = [str(c).upper() for c in df.columns]
	if datetime_cols:
		for col in datetime_cols:
			if col in df.columns:
				df[col] = pd.to_datetime(df[col], errors='coerce')
	return df


def ensure_dirs() -> None:
	os.makedirs(RAW_DIR, exist_ok=True)
	os.makedirs(PROCESSED_DIR, exist_ok=True)


def compute_length_of_stay(admissions: pd.DataFrame) -> pd.Series:
	los_days = (admissions["DISCHTIME"] - admissions["ADMITTIME"]).dt.total_seconds() / (24 * 3600)
	return los_days


def compute_age(patients: pd.DataFrame, admissions: pd.DataFrame) -> pd.Series:
	# Merge DOB into admissions to compute age at admission using month resolution to avoid overflow
	adm = admissions.merge(patients[["SUBJECT_ID", "DOB", "GENDER"]], on="SUBJECT_ID", how="left")
	admit_m = adm["ADMITTIME"].values.astype('datetime64[M]').astype('int64')
	dob_m = adm["DOB"].values.astype('datetime64[M]').astype('int64')
	age_years = (admit_m - dob_m) / 12.0
	# Clip to a reasonable human range
	age_years = pd.Series(age_years, index=adm.index).clip(lower=0, upper=120)
	return age_years


def build_comorbidity_features(diagnoses: pd.DataFrame) -> pd.DataFrame:
	# Simple presence flags for common comorbidities based on ICD9 prefix
	def has_prefix(icd_list: List[str], prefixes: List[str]) -> bool:
		return any(isinstance(code, str) and code.startswith(tuple(prefixes)) for code in icd_list)

	# Aggregate ICD9 codes per HADM_ID
	codes_per_hadm = (
		diagnoses.dropna(subset=["HADM_ID"]).groupby("HADM_ID")["ICD9_CODE"].apply(list).rename("ICD9_LIST")
	)

	comorb_df = codes_per_hadm.to_frame()
	comorb_df["num_icd_codes"] = comorb_df["ICD9_LIST"].apply(lambda lst: sum(1 for c in lst if isinstance(c, str)))

	# Define simple comorbidity mappings by ICD9 ranges/prefixes
	# Note: This is a simplified mapping for demo purposes, not a validated Elixhauser/CCI.
	comorb_df["cmb_diabetes"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["250"]))
	comorb_df["cmb_hypertension"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["401", "402", "403", "404", "405"]))
	comorb_df["cmb_chf"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["428"]))
	comorb_df["cmb_ckd"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["585"]))
	comorb_df["cmb_copd_asthma"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["491", "492", "493", "496"]))
	comorb_df["cmb_cad"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["410", "411", "412", "413", "414"]))
	comorb_df["cmb_stroke"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["430", "431", "432", "433", "434"]))
	comorb_df["cmb_cancer"] = comorb_df["ICD9_LIST"].apply(lambda lst: has_prefix(lst, ["140", "141", "142", "143", "144", "145", "146", "147", "148", "149", "150", "151", "152", "153", "154", "155", "156", "157", "158", "159", "160", "161", "162", "163", "164", "165", "166", "167", "168", "169", "170", "171", "172", "173", "174", "175", "176", "177", "178", "179", "180", "181", "182", "183", "184", "185", "186", "187", "188", "189", "190", "191", "192", "193", "194", "195", "196", "197", "198", "199"]))

	# Sum of binary flags as a crude comorbidity index
	flag_cols = [c for c in comorb_df.columns if c.startswith("cmb_")]
	comorb_df["comorbidity_index_simple"] = comorb_df[flag_cols].sum(axis=1)

	return comorb_df.drop(columns=["ICD9_LIST"])


def build_prescription_features(prescriptions: pd.DataFrame) -> pd.DataFrame:
	# Count unique DRUG per admission and flag high-risk drug classes by name matching (simplified)
	per_hadm = prescriptions.groupby("HADM_ID").agg(
		num_rx_entries=("ROW_ID", "count"),
		num_unique_drugs=("DRUG", pd.Series.nunique),
	).reset_index()

	# Create high-risk flags using simple substring search on DRUG names
	prescriptions["drug_lc"] = prescriptions["DRUG"].fillna("").str.lower()
	terms_opioids = ["morphine", "oxycodone", "hydrocodone", "fentanyl", "methadone", "hydromorphone"]
	terms_anticoag = ["warfarin", "heparin", "enoxaparin", "apixaban", "rivaroxaban", "dabigatran"]
	terms_insulin = ["insulin"]

	flags = prescriptions.groupby("HADM_ID").agg(
		any_opioid=("drug_lc", lambda s: any(any(t in x for t in terms_opioids) for x in s)),
		any_anticoag=("drug_lc", lambda s: any(any(t in x for t in terms_anticoag) for x in s)),
		any_insulin=("drug_lc", lambda s: any(any(t in x for t in terms_insulin) for x in s)),
	).reset_index()

	return per_hadm.merge(flags, on="HADM_ID", how="left")


def label_30d_readmission(admissions: pd.DataFrame) -> pd.DataFrame:
	# For each admission, look ahead to the next admission for the same SUBJECT_ID and check if within 30 days of discharge
	admissions_sorted = admissions.sort_values(["SUBJECT_ID", "ADMITTIME"]) \
		.assign(next_admit=lambda df: df.groupby("SUBJECT_ID")["ADMITTIME"].shift(-1)) \
		.assign(readmit_30d=lambda df: (df["next_admit"] - df["DISCHTIME"]) <= pd.Timedelta(days=30))
	admissions_sorted["readmit_30d"] = admissions_sorted["readmit_30d"].fillna(False)
	return admissions_sorted[["HADM_ID", "SUBJECT_ID", "readmit_30d", "next_admit"]]


def main() -> None:
	ensure_dirs()

	admissions = read_csv_auto(os.path.join(RAW_DIR, "ADMISSIONS.csv"), datetime_cols=["ADMITTIME", "DISCHTIME", "DEATHTIME"])
	patients = read_csv_auto(os.path.join(RAW_DIR, "PATIENTS.csv"), datetime_cols=["DOB", "DOD", "DOD_HOSP", "DOD_SSN"])
	diagnoses = read_csv_auto(os.path.join(RAW_DIR, "DIAGNOSES_ICD.csv"))
	prescriptions = read_csv_auto(os.path.join(RAW_DIR, "PRESCRIPTIONS.csv"))

	# Base features from admissions
	admissions_features = admissions.copy()
	admissions_features["los_days"] = compute_length_of_stay(admissions_features)

	# Demographics and age
	age_series = compute_age(patients, admissions_features)
	admissions_features["age_years"] = age_series

	# Join patient gender
	admissions_features = admissions_features.merge(patients[["SUBJECT_ID", "GENDER"]], on="SUBJECT_ID", how="left")

	# Comorbidity features
	comorb = build_comorbidity_features(diagnoses)
	admissions_features = admissions_features.merge(comorb, on="HADM_ID", how="left")

	# Prescription features
	rx = build_prescription_features(prescriptions)
	admissions_features = admissions_features.merge(rx, on="HADM_ID", how="left")

	# Label
	labels = label_30d_readmission(admissions)
	admissions_features = admissions_features.merge(labels, on=["HADM_ID", "SUBJECT_ID"], how="left")

	# Select and order columns of interest
	cols = [
		"SUBJECT_ID", "HADM_ID", "ADMITTIME", "DISCHTIME", "ADMISSION_TYPE", "ADMISSION_LOCATION",
		"DISCHARGE_LOCATION", "INSURANCE", "ETHNICITY", "DIAGNOSIS", "GENDER", "age_years", "los_days",
		"num_icd_codes", "comorbidity_index_simple", "cmb_diabetes", "cmb_hypertension", "cmb_chf", "cmb_ckd",
		"cmb_copd_asthma", "cmb_cad", "cmb_stroke", "cmb_cancer",
		"num_rx_entries", "num_unique_drugs", "any_opioid", "any_anticoag", "any_insulin",
		"readmit_30d"
	]
	available_cols = [c for c in cols if c in admissions_features.columns]
	dataset = admissions_features[available_cols].copy()

	# Types and cleaning
	dataset["readmit_30d"] = dataset["readmit_30d"].fillna(False).astype(bool)

	# Save outputs
	out_csv = os.path.join(PROCESSED_DIR, "readmission_dataset.csv")
	out_parquet = os.path.join(PROCESSED_DIR, "readmission_dataset.parquet")
	dataset.to_csv(out_csv, index=False)
	try:
		# Prefer pyarrow if available
		dataset.to_parquet(out_parquet, index=False)
	except Exception:
		pass

	print(f"Wrote: {out_csv}")
	if os.path.exists(out_parquet):
		print(f"Wrote: {out_parquet}")


if __name__ == "__main__":
	pd.set_option("display.width", 180)
	main()