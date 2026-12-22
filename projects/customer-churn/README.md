# Customer Churn: end-to-end analysis on the IBM Telco public dataset

A personal portfolio project I worked through on a public dataset: **IBM Telco Customer Churn** (7,043 customers, 21 columns, fictional telecom company; `Churn = Yes` means the customer left in the last month).

**What is here and what is not:** the SQL star schema and queries run in this repo, and the Python model runs and produces the outputs in `03_python/outputs/`. The Power BI layer is a **build guide**: the DAX measures, a three-page structure and a layout mockup, not a finished report. There is no `.pbix` file and no published dashboard.

The raw file is unmodified in `01_data/Telco-Customer-Churn-RAW.csv`. Everything else is produced from it.

## What the project does

1. **Cleaning** (`01_data/01_clean_data.py`) — snake_case names, `SeniorCitizen` 0/1 to Yes/No, and the 11 blank `TotalCharges` set to 0 because all 11 belong to customers with zero months of tenure (the flag `total_charges_imputed` keeps that visible). Nothing is deleted or guessed.
2. **SQL star schema** (`02_sql/`) — `fact_customer` with customer, contract, payment, internet/add-on, phone and tenure-band dimensions. The build is pure SQL (`02_build_star.sql`), and `03_analysis_queries.sql` answers the business questions; results are recorded in `SQL_RESULTS.md`.
3. **Python model** (`03_python/churn_analysis.py`) — logistic regression and random forest against a dummy baseline, 5-fold cross-validation on the training set, the decision threshold chosen on training folds only, churn drivers as odds ratios, and out-of-fold risk scores for every customer.
4. **Power BI build guide** (`04_powerbi/`): DAX measures, the three-page structure and a layout mockup, for building the report yourself; the report itself is not included.
5. **Interview sheet** (`05_interview/`) — a one-page summary of the decisions and the numbers.

## Results (from the files in this folder)

- 26.54% churn rate — 1,869 of 7,043 customers.
- Month-to-month contracts churn at 42.71%, one-year at 11.27%, two-year at 2.83%.
- Electronic check payers churn at 45.29%; fibre-optic customers at 41.89% against 7.40% for customers with no internet service.
- Logistic regression reaches about 0.84 ROC AUC on a held-out 20% test set; the dummy baseline sits at 0.50.
- Strongest protective factor: a two-year contract (odds ratio about 0.25). Strongest risk factor: fibre-optic internet.

`03_python/PYTHON_EXPECTED_OUTPUT.md` records the exact output of the analysis run; small differences on a rerun come from library versions, not from the data.

## Design decisions worth defending

- `total_charges` and `addon_count` are kept **out** of the model: they are near-duplicates of other columns (tenure × monthly charges, and the sum of the six add-on flags), so keeping them makes coefficients fight and the "drivers" stop meaning anything. They stay in the dashboard, where they are just sums.
- "No internet service" / "No phone service" are folded into "No" for the add-on columns and `multiple_lines`.
- `OneHotEncoder(drop="first")` so every categorical coefficient is read against a stated baseline.
- No tuning on the test set.

## Run it

```bash
pip install -r requirements.txt
python 01_data/01_clean_data.py
python 02_sql/build_database.py
python 03_python/churn_analysis.py
```

## Data credit

IBM Telco Customer Churn sample dataset — public. The readable version with column descriptions is on Kaggle (`blastchar/telco-customer-churn`); the CSV in `01_data` is the unmodified original from IBM's public repository.
