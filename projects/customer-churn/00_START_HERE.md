# Customer Churn — build it yourself, step by step

ابدأ من هنا. المشروع مقسوم ٦ خطوات، وكل خطوة مكتوب جنبها النتيجة اللي المفروض تطلعلك.
لو رقم عندك مش زي الرقم اللي هنا، وقف عند الخطوة دي.

You end up with a complete portfolio project: real data, a SQL star schema,
a Python model with honest metrics, a 3-page Power BI dashboard, and an
interview sheet. Everything runs on free tools, and every number is
reproducible: same data + same seeds = same numbers.

Total time: about 2 to 3 hours, spread over the six steps.

---

## What you need installed

| Tool | Why | Free |
|---|---|---|
| Python 3.10+ with `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn` | steps 1 and 4 | yes |
| DB Browser for SQLite (or any SQLite client) | to open `churn.db` and run the queries by hand | yes |
| Power BI Desktop | the dashboard | yes |

Install the Python packages once:

```
pip install pandas numpy scikit-learn matplotlib seaborn
```

---

## Step 0 — the data (2 minutes)

Download the raw file from IBM's own repository:

```
https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
```

- 7,043 rows, 21 columns, 970,457 bytes.
- SHA-256 of the file: `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`
- The readable version of the same dataset, with column descriptions, is on Kaggle:
  https://www.kaggle.com/datasets/blastchar/telco-customer-churn

**Where it comes from:** it is IBM's public "Telco Customer Churn" sample dataset
(the Kaggle page labels it "IBM Sample Data Sets"; the IBM repository that hosts
the CSV is Apache-2.0 licensed, and Kaggle lists the data files as
"© Original Authors"). It is a fictional telecom company, one row per customer,
and `Churn = Yes` means the customer left within the last month. Credit it as
*"IBM Telco Customer Churn sample dataset"*.

Save it as `01_data/Telco-Customer-Churn-RAW.csv`. **Never edit this file.**
Everything else is produced from it.

**Check:** the file opens in Excel with 7,043 data rows and 21 columns, and the
last column is `Churn`.

What every column means: see `01_data/DATA_DICTIONARY.md`.

---

## Step 1 — clean it (10 minutes)

Run:

```
cd 01_data
python3 01_clean_data.py
```

It writes `telco_churn_clean.csv` (7,043 rows, 30 columns) and prints a JSON log.

**What it changes, and why** (nothing is invented, no rows are dropped):

1. `TotalCharges` arrives as text because 11 cells are a single space. Those 11
   customers all have `tenure = 0`, i.e. brand-new customers who have not been
   billed yet, so their total charge is genuinely 0. The script sets 0 and adds
   `total_charges_imputed = 1` so the assumption is visible, not silent.
2. `SeniorCitizen` is 0/1 in the raw file → `Yes`/`No`.
3. Column names → snake_case, and `Churn` → `churn_flag` (1/0) next to the
   original `churn` text.
4. Derived columns for the dashboard: `tenure_band`, `tenure_band_order`,
   `addon_count` (how many of the six add-on services are on), `has_internet`,
   `has_phone`, `is_autopay`, `avg_charge_per_tenure_month`.

**Check:** the log prints `"raw_rows": 7043`, `"rows_removed": 0`,
`"churn_yes": 1869`, `"churn_rate_pct": 26.54`.

---

## Step 2 — the database (10 minutes)

Run:

```
cd 02_sql
python3 build_database.py
```

It creates `churn.db` from `01_schema.sql`, loads the clean CSV into a staging
table, builds the dimensions and the fact table with `02_build_star.sql`, then
runs all 15 analysis queries and writes `SQL_RESULTS.md`.

The model is a star: `fact_customer` (one row per customer, with the numbers you
aggregate) surrounded by `dim_customer`, `dim_contract`, `dim_payment`,
`dim_internet`, `dim_phone`, `dim_tenure_band` (the attributes you slice by).

**Check:** the script prints `CHECKS PASSED` and this table:

```
OK   staging rows             expected=7043  actual=7043
OK   fact rows                expected=7043  actual=7043
OK   churned customers        expected=1869  actual=1869
OK   monthly charges total    expected=456116.6  actual=456116.6
OK   total charges total      expected=16056168.7  actual=16056168.7
OK   orphan fact rows         expected=0  actual=0
```

and then `ran Q01` … `ran Q15`. Dimension sizes should be:
`dim_customer 7043`, `dim_contract 6`, `dim_payment 4`, `dim_internet 129`,
`dim_phone 3`, `dim_tenure_band 7`.

---

## Step 3 — the 15 questions (30 minutes)

Open `02_sql/03_analysis_queries.sql` in DB Browser for SQLite together with
`churn.db` and run them one by one. Each block starts with a comment line saying
what the query is asking. Compare your result with `02_sql/SQL_RESULTS.md`,
which has the exact output of every query from my run.

The five answers worth memorising:

| # | Question | Answer |
|---|---|---|
| Q01 | How bad is churn? | 1,869 of 7,043 customers left = **26.54%**, taking **$139,130.85** of monthly revenue with them |
| Q02 | Does contract length matter? | Month-to-month **42.71%**, one year **11.27%**, two year **2.83%** |
| Q03 | When do they leave? | First 6 months **52.94%**, falling to **6.61%** after 5 years |
| Q07 | Worst segment? | Month-to-month + fibre + electronic check: 1,307 customers, **60.37%** churn, **$68,281.50**/month lost |
| Q15 | What if retention worked? | Getting month-to-month churn down to the two-year rate saves **1,545 customers** and **$112,834.35** a month |

---

## Step 4 — the Python model (40 minutes)

Run:

```
cd 03_python
python3 churn_analysis.py
```

It reads from `churn.db` (not the CSV), does the EDA, trains two models, prints a
report, and writes 5 charts plus `outputs/churn_scores.csv` (a risk score for
every customer, for Power BI page 3).

**Check:** compare your screen with `03_python/PYTHON_EXPECTED_OUTPUT.md`. The
numbers are fixed by `random_state = 42`, so they should match line for line.
The three that matter:

```
Dummy (always 'stays')      accuracy 0.735   recall 0.000   roc_auc 0.500
Logistic Regression         accuracy 0.740   recall 0.783   roc_auc 0.842
Random Forest               accuracy 0.779   recall 0.727   roc_auc 0.843
```

Read that first row again: a model that says "nobody churns" is 73.5% accurate.
That is why accuracy alone is a trap, and why the report shows precision,
recall, F1, ROC AUC and a confusion matrix.

---

## Step 5 — Power BI (45 minutes)

Follow `04_powerbi/POWERBI_STEPS.md`. It has the data model and relationships,
the DAX measures ready to paste (`04_powerbi/dax_measures.txt`), and the layout
of the 3 pages visual by visual. `04_powerbi/dashboard_layout_3pages.png` shows
the intended layout so you know what you are aiming at.

---

## Step 6 — the interview sheet (10 minutes)

`05_interview/PROJECT_ONEPAGER_AR.pdf` — one page in Egyptian Arabic: what the
project is, the four findings that matter, and how you answer
"tell me about this project".

---

## File map

```
00_START_HERE.md                      this file
01_data/
  Telco-Customer-Churn-RAW.csv        the untouched download
  01_clean_data.py                    cleaning script you run
  telco_churn_clean.csv               the cleaned, Power BI-ready table
  DATA_DICTIONARY.md                  every column, in plain words
  cleaning_log.json                   the numbers the cleaning script printed
02_sql/
  01_schema.sql                       star schema DDL
  02_build_star.sql                   builds dimensions + fact in pure SQL
  03_analysis_queries.sql             the 15 business questions
  build_database.py                   builds churn.db, runs the queries
  churn.db                            the finished database
  SQL_RESULTS.md                      output of every query
03_python/
  churn_analysis.py                   EDA + models + drivers + scores
  PYTHON_EXPECTED_OUTPUT.md           what your run should print
  outputs/                            5 charts + churn_scores.csv
04_powerbi/
  POWERBI_STEPS.md                    the build guide
  dax_measures.txt                    measures ready to paste
  dashboard_layout_3pages.png         the intended layout
05_interview/
  PROJECT_ONEPAGER_AR.pdf / .md       the one-page interview sheet
```
