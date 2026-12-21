#!/usr/bin/env python3
"""
01_clean_data.py  -  Step 1 of the Customer Churn project.

WHAT IT DOES
  Reads the untouched original file  Telco-Customer-Churn-RAW.csv
  and writes a cleaned, Power BI-ready flat table  telco_churn_clean.csv
  plus a machine-readable log  cleaning_log.json.

RULES
  * The RAW file is never modified.
  * Nothing is invented: no rows added, no rows deleted, no values guessed.
  * Every change below is printed so the numbers can be checked by hand.

RUN
  python3 01_clean_data.py
"""
import json
import os
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "Telco-Customer-Churn-RAW.csv")
OUT = os.path.join(BASE, "telco_churn_clean.csv")
LOG = os.path.join(BASE, "cleaning_log.json")

log = {}

# ----------------------------------------------------------------------------
# 1. Read the raw file as text, so blanks stay visible (TotalCharges has 11 of
#    them, written as a single space). keep_default_na=False keeps "" as "".
# ----------------------------------------------------------------------------
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
log["raw_rows"] = int(len(raw))
log["raw_columns"] = int(raw.shape[1])
log["raw_column_names"] = list(raw.columns)

# ----------------------------------------------------------------------------
# 2. Basic quality checks on the raw file
# ----------------------------------------------------------------------------
log["duplicate_customer_ids"] = int(raw["customerID"].duplicated().sum())
log["fully_duplicate_rows"] = int(raw.duplicated().sum())
blank_total_charges = raw["TotalCharges"].str.strip() == ""
log["blank_total_charges"] = int(blank_total_charges.sum())
log["blank_total_charges_all_tenure_zero"] = bool(
    (raw.loc[blank_total_charges, "tenure"].astype(int) == 0).all()
)
log["other_blank_cells"] = int(
    (raw.drop(columns=["TotalCharges"]).apply(lambda s: s.str.strip() == "")).sum().sum()
)

# ----------------------------------------------------------------------------
# 3. Build the clean table
# ----------------------------------------------------------------------------
df = raw.copy()

# 3a. snake_case column names (Power BI / SQL friendly, same meaning)
df = df.rename(columns={
    "customerID": "customer_id",
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "Partner": "partner",
    "Dependents": "dependents",
    "tenure": "tenure_months",
    "PhoneService": "phone_service",
    "MultipleLines": "multiple_lines",
    "InternetService": "internet_service",
    "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup",
    "DeviceProtection": "device_protection",
    "TechSupport": "tech_support",
    "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "Contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "TotalCharges": "total_charges",
    "Churn": "churn",
})

# 3b. SeniorCitizen is 0/1 in the raw file -> Yes/No text, easier to slice in BI
df["senior_citizen"] = df["senior_citizen"].map({"0": "No", "1": "Yes"})
assert df["senior_citizen"].isna().sum() == 0

# 3c. TotalCharges is text because of the 11 blanks -> number.
#     All 11 have tenure_months = 0, i.e. brand-new customers who have not been
#     billed yet, so their total charge is genuinely 0. We set 0 and keep a flag
#     column so the assumption is visible, never silent.
df["total_charges_imputed"] = blank_total_charges.astype(int)
df["total_charges"] = pd.to_numeric(df["total_charges"].str.strip(), errors="coerce")
df.loc[df["total_charges"].isna(), "total_charges"] = 0.0

# 3d. Numeric types
df["tenure_months"] = df["tenure_months"].astype(int)
df["monthly_charges"] = df["monthly_charges"].astype(float)
df["total_charges"] = df["total_charges"].astype(float)

# 3e. Churn -> 0/1 flag (keeps the original Yes/No text too)
df["churn_flag"] = (df["churn"] == "Yes").astype(int)

# 3f. Derived columns used by the dashboard and the model
bins = [-1, 6, 12, 24, 36, 48, 60, 72]
labels = ["0-6 months", "7-12 months", "13-24 months", "25-36 months",
          "37-48 months", "49-60 months", "61-72 months"]
df["tenure_band"] = pd.cut(df["tenure_months"], bins=bins, labels=labels).astype(str)
df["tenure_band_order"] = df["tenure_band"].map({l: i + 1 for i, l in enumerate(labels)}).astype(int)

addon_cols = ["online_security", "online_backup", "device_protection",
              "tech_support", "streaming_tv", "streaming_movies"]
df["addon_count"] = (df[addon_cols] == "Yes").sum(axis=1).astype(int)

df["has_internet"] = np.where(df["internet_service"] == "No", "No", "Yes")
df["has_phone"] = df["phone_service"]
df["is_autopay"] = np.where(df["payment_method"].str.contains(r"\(automatic\)"), "Yes", "No")

# average charge per month of tenure: total / tenure. Undefined for tenure = 0.
df["avg_charge_per_tenure_month"] = np.where(
    df["tenure_months"] > 0,
    (df["total_charges"] / df["tenure_months"].replace(0, np.nan)).round(2),
    np.nan,
)

# 3g. Column order: keys, demographics, services, account, money, target, derived
ordered = ["customer_id", "gender", "senior_citizen", "partner", "dependents",
           "phone_service", "multiple_lines", "internet_service", "online_security",
           "online_backup", "device_protection", "tech_support", "streaming_tv",
           "streaming_movies", "contract", "paperless_billing", "payment_method",
           "tenure_months", "monthly_charges", "total_charges", "churn", "churn_flag",
           "tenure_band", "tenure_band_order", "addon_count", "has_internet",
           "has_phone", "is_autopay", "avg_charge_per_tenure_month",
           "total_charges_imputed"]
df = df[ordered]

# ----------------------------------------------------------------------------
# 4. Write out
# ----------------------------------------------------------------------------
df.to_csv(OUT, index=False)

log["clean_rows"] = int(len(df))
log["clean_columns"] = int(df.shape[1])
log["rows_removed"] = int(log["raw_rows"] - len(df))
log["churn_yes"] = int(df["churn_flag"].sum())
log["churn_no"] = int((1 - df["churn_flag"]).sum())
log["churn_rate_pct"] = round(100 * df["churn_flag"].mean(), 2)
log["monthly_revenue_total"] = round(float(df["monthly_charges"].sum()), 2)
log["monthly_revenue_churned"] = round(float(df.loc[df["churn_flag"] == 1, "monthly_charges"].sum()), 2)
log["total_revenue_all_time"] = round(float(df["total_charges"].sum()), 2)
log["tenure_min"] = int(df["tenure_months"].min())
log["tenure_max"] = int(df["tenure_months"].max())
log["monthly_charges_min"] = round(float(df["monthly_charges"].min()), 2)
log["monthly_charges_max"] = round(float(df["monthly_charges"].max()), 2)
log["distinct_tenure_bands"] = int(df["tenure_band"].nunique())
log["addon_count_range"] = [int(df["addon_count"].min()), int(df["addon_count"].max())]
log["avg_charge_null_rows"] = int(df["avg_charge_per_tenure_month"].isna().sum())

with open(LOG, "w") as f:
    json.dump(log, f, indent=2)

print(json.dumps(log, indent=2))
print("\nWritten:", OUT)
