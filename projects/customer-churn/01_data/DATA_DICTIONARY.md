# Data dictionary — Telco Customer Churn

Source: IBM Telco Customer Churn sample dataset.
Raw file: `Telco-Customer-Churn-RAW.csv` — 7,043 rows × 21 columns, 970,457 bytes.
Each row is one customer of a fictional telecom company.
`Churn = Yes` means the customer left within the last month.

## The 21 original columns

| Column | Type | Values | What it means |
|---|---|---|---|
| `customerID` | text | e.g. `7590-VHVEG` | unique customer id, no meaning on its own |
| `gender` | text | Female / Male | |
| `SeniorCitizen` | 0 / 1 | 0 = no, 1 = yes | 1,142 customers are 65+ |
| `Partner` | text | Yes / No | lives with a partner |
| `Dependents` | text | Yes / No | has dependants on the account |
| `tenure` | integer | 0–72 | months the customer has been with the company |
| `PhoneService` | text | Yes / No | |
| `MultipleLines` | text | Yes / No / No phone service | |
| `InternetService` | text | DSL / Fiber optic / No | |
| `OnlineSecurity` | text | Yes / No / No internet service | add-on |
| `OnlineBackup` | text | Yes / No / No internet service | add-on |
| `DeviceProtection` | text | Yes / No / No internet service | add-on |
| `TechSupport` | text | Yes / No / No internet service | add-on |
| `StreamingTV` | text | Yes / No / No internet service | add-on |
| `StreamingMovies` | text | Yes / No / No internet service | add-on |
| `Contract` | text | Month-to-month / One year / Two year | |
| `PaperlessBilling` | text | Yes / No | |
| `PaymentMethod` | text | Electronic check / Mailed check / Bank transfer (automatic) / Credit card (automatic) | |
| `MonthlyCharges` | decimal | 18.25 – 118.75 | what the customer pays per month |
| `TotalCharges` | text in the raw file | e.g. `29.85`, 11 cells are a space | what the customer has paid in total |
| `Churn` | text | Yes / No | **the target**: left in the last month |

## What the cleaning script adds (9 columns)

| Column | Values | Why it exists |
|---|---|---|
| `churn_flag` | 0 / 1 | the target as a number, for SQL and for the model |
| `tenure_band` | 0-6 / 7-12 / 13-24 / 25-36 / 37-48 / 49-60 / 61-72 months | the shape of churn by customer age is the strongest pattern in the data |
| `tenure_band_order` | 1–7 | so Power BI sorts the bands correctly instead of alphabetically |
| `addon_count` | 0–6 | how many of the six add-ons are switched on |
| `has_internet` | Yes / No | `InternetService = No` is a different kind of customer, not a missing value |
| `has_phone` | Yes / No | same reason |
| `is_autopay` | Yes / No | card or bank transfer = automatic payment |
| `avg_charge_per_tenure_month` | decimal, NULL for 11 rows | `TotalCharges / tenure`; undefined when tenure is 0 |
| `total_charges_imputed` | 0 / 1 | 1 for the 11 customers whose `TotalCharges` was blank |

## Data quality, as found (all checked by the script)

- 7,043 rows, 7,043 distinct `customerID`, 0 duplicate rows.
- 11 blank `TotalCharges`; all 11 have `tenure = 0`. Set to 0 and flagged.
- 0 missing values anywhere else.
- 0 rows removed. The clean file has the same 7,043 customers.

## The numbers you should get

- Churned: 1,869 (26.54%). Retained: 5,174 (73.46%).
- Monthly revenue across all customers: $456,116.60.
- Monthly revenue that leaves with the churners: $139,130.85 (30.50%).
- All-time revenue in the file: $16,056,168.70.
- Tenure: 0 to 72 months, average 32.4.
- Monthly charge: $18.25 to $118.75.
