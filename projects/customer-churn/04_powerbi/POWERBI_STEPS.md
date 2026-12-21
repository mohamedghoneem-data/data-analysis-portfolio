# Power BI — build the dashboard, step by step

You already built the Pizza dashboard yourself, so this is the same muscle: get
the data, model it, measure it, lay it out. The difference here is the star
schema and a third page that carries the model's risk scores.

Everything below is done in **Power BI Desktop**, free, on your laptop.

The target layout is in `dashboard_layout_3pages.png`. Open it next to this file.

---

## 1. Import the data (5 minutes)

1. Power BI Desktop → **Get Data** → **Text/CSV**.
2. Choose `01_data/telco_churn_clean.csv` → **Transform Data** (do not load yet).
3. In Power Query, rename the query to `CustomerRaw`.
4. Right-click `CustomerRaw` → **Duplicate** five times and name the copies:
   `dim_customer`, `dim_contract`, `dim_payment`, `dim_internet`, `dim_phone`,
   `dim_tenure_band`. Then duplicate once more for `fact_customer`.

Then, for each query, keep the columns listed below: select the other columns →
right-click → **Remove Columns**. In every dimension, finish with
**Remove Rows → Remove Duplicates**.

### `dim_customer`
Keep: `customer_id`, `gender`, `senior_citizen`, `partner`, `dependents`.
Rename `partner` → `has_partner`, `dependents` → `has_dependents`.
Result: **7,043 rows**.

### `dim_contract`
Keep: `contract`, `paperless_billing`. Remove duplicates → **6 rows**.
Add Column → Custom Column:

```
contract_key = [contract] & "|" & [paperless_billing]
```

Add another: `is_month_to_month = if [contract] = "Month-to-month" then "Yes" else "No"`

### `dim_payment`
Keep: `payment_method`. Remove duplicates → **4 rows**.
Custom column: `payment_key = [payment_method]`

### `dim_internet`
Keep: `internet_service`, `online_security`, `online_backup`,
`device_protection`, `tech_support`, `streaming_tv`, `streaming_movies`,
`addon_count`, `has_internet`. Remove duplicates → **129 rows**.
Custom column:

```
internet_key = Text.Combine({[internet_service], [online_security], [online_backup],
    [device_protection], [tech_support], [streaming_tv], [streaming_movies]}, "|")
```

### `dim_phone`
Keep: `phone_service`, `multiple_lines`. Remove duplicates → **3 rows**.
Custom column: `phone_key = [phone_service] & "|" & [multiple_lines]`

### `dim_tenure_band`
Keep: `tenure_band`, `tenure_band_order`. Remove duplicates → **7 rows**.
Custom column: `tenure_band_key = [tenure_band]`
Then **Sort Ascending** on `tenure_band_order`.

### `fact_customer`
Keep: `customer_id`, `contract`, `paperless_billing`, `payment_method`,
`internet_service`, the six add-on columns, `phone_service`, `multiple_lines`,
`tenure_band`, `tenure_months`, `monthly_charges`, `total_charges`,
`avg_charge_per_tenure_month`, `churn`, `churn_flag`, `total_charges_imputed`.
Rename `churn` → `churn_label`, `churn_flag` → `churned`.
Add the four key columns with exactly the same formulas as in the dimensions:

```
contract_key = [contract] & "|" & [paperless_billing]
payment_key  = [payment_method]
internet_key = Text.Combine({[internet_service], [online_security], [online_backup],
    [device_protection], [tech_support], [streaming_tv], [streaming_movies]}, "|")
phone_key    = [phone_service] & "|" & [multiple_lines]
```

Result: **7,043 rows**.

### `churn_scores` (for page 3)
New query → Text/CSV → `03_python/outputs/churn_scores.csv`. It has
`customer_id`, `churn_probability`, `actual_churn`, `risk_band`. Rename the query
to `churn_scores`.

Click **Close & Apply**.

---

## 2. Model it (10 minutes)

Go to **Model view** and create these relationships. In each case the fact side
is the **many** side, the dimension is the **one** side, cross-filter direction
**Single**.

| From (many) | To (one) |
|---|---|
| `fact_customer[customer_id]` | `dim_customer[customer_id]` |
| `fact_customer[contract_key]` | `dim_contract[contract_key]` |
| `fact_customer[payment_key]` | `dim_payment[payment_key]` |
| `fact_customer[internet_key]` | `dim_internet[internet_key]` |
| `fact_customer[phone_key]` | `dim_phone[phone_key]` |
| `fact_customer[tenure_band]` | `dim_tenure_band[tenure_band_key]` |

And one more, this time **both directions**:

| From | To | Cross-filter |
|---|---|---|
| `churn_scores[customer_id]` | `dim_customer[customer_id]` | **Both** |

That last one is what lets a filter on the model's risk score reach the fact
table. Without it, the risk measures on page 3 return the whole customer base.

Then:

- Right-click every key column → **Hide in report view**: all the `*_key`
  columns and `fact_customer[customer_id]`.
- Select `dim_tenure_band[tenure_band]` → **Column tools** → **Sort by column** →
  `band_order`. Otherwise the bands sort alphabetically (0-6, 13-24, 25-36…).
- Select `dim_contract[contract_type]`… you do not have that column name; you
  have `contract`. Rename `dim_contract[contract]` → `contract_type` so the
  visuals read well.

**Check the model:** a card with `Total Customers` should show **7,043**, and a
card with `Monthly Revenue` should show **$456,116.60**. If they do, the
relationships are right. If a number is doubled, a relationship is missing or
pointing the wrong way.

---

## 3. The measures (10 minutes)

**Modeling → New measure**, then paste one measure at a time from
`dax_measures.txt`. They are grouped in the order you need them: the base counts
first, then rates, then money, then the model-risk measures.

Create the what-if parameter for page 3: **Modeling → New parameter → Numeric
range**:

- Name: `Risk Threshold`
- Data type: Decimal number
- Minimum 0, maximum 1, increment 0.05, default 0.5
- Tick **Add slicer to this page**

Power BI creates the table `Risk Threshold` and the measure
`Risk Threshold Value`. Keep both.

---

## 4. Page 1 — "Overview" (15 minutes)

Canvas 16:9. Background white, one dark header band across the top.

**Header:** a Text box, 24pt bold, left-aligned: `Customer Churn — Telco`.
Under it, 11pt grey: `7,043 customers · 1,869 left last month · IBM Telco
Customer Churn sample data`.

**KPI row (top, four cards, equal width):**

| Card | Field |
|---|---|
| Total customers | `[Total Customers]` |
| Churn rate | `[Churn Rate]` formatted as percentage, 1 decimal → 26.5% |
| Churned customers | `[Churned Customers]` |
| Revenue lost / month | `[Revenue Lost (Monthly)]` → $139,130.85 |

**Middle row, three visuals:**

1. Clustered bar chart, left third: Y = `dim_contract[contract_type]`,
   X = `[Churn Rate]`. Data labels on, one decimal. Title:
   `Month-to-month customers churn 15x more than two-year customers`.
2. Column chart, middle third: X = `dim_tenure_band[tenure_band]`,
   Y = `[Churn Rate]`. Title: `The first six months are the danger zone`.
3. Donut, right third: Legend = `fact_customer[churn_label]`,
   Values = `[Total Customers]`. Title: `1,869 of 7,043 left`.

**Bottom row, two visuals:**

4. Clustered bar chart: Y = `dim_internet[internet_service]`, X = `[Churn Rate]`.
   Title: `Fibre customers leave more than DSL`.
5. Clustered bar chart: Y = `dim_payment[payment_method]`, X = `[Churn Rate]`.
   Title: `Electronic check is the worst payment method`.

**Slicers (top right, small):** `dim_contract[contract_type]`,
`dim_internet[internet_service]`, `dim_customer[gender]`.

**Footer:** `Source: IBM Telco Customer Churn sample dataset · 7,043 rows ·
built in SQL + Python + Power BI`.

---

## 5. Page 2 — "Who is churning" (15 minutes)

**Header:** Text box: `Who is churning`.

1. **Matrix**, left half: Rows = `dim_tenure_band[tenure_band]`,
   Columns = `dim_contract[contract_type]`, Values = `[Churn Rate]`.
   Conditional formatting → Background colour → colour scale (white to dark red).
   Title: `Churn rate by tenure band and contract`.
2. **Clustered bar chart**, right top: Y = `dim_internet[addon_count]`,
   X = `[Churn Rate]`. Title: `More add-ons, less churn`.
3. **Clustered bar chart**, right middle: Y = three separate one-bar charts or a
   small multiples chart of `dim_customer[senior_citizen]`,
   `has_partner`, `has_dependents` against `[Churn Rate]`. Simplest: one bar
   chart with `dim_customer[senior_citizen]` on Y, and put the other two in the
   tooltip. Title: `Senior citizens churn at 41.7% vs 23.6%`.
4. **Scatter chart**, bottom: X = `fact_customer[tenure_months]`,
   Y = `fact_customer[monthly_charges]`, Details = `fact_customer[churn_label]`,
   Legend = `fact_customer[churn_label]`. Title:
   `Churners cluster in the first months, at higher prices`.
5. **Card** or text box: `Worst segment: month-to-month + fibre + electronic
   check = 60.4% churn, $68,281 a month`.

Add a **note under the add-on chart**, because the shape is not a straight line:
`0 add-ons looks safe only because it includes the 1,526 customers with no
internet at all (7.4% churn). Among the 693 internet customers with no add-ons
the churn rate is 52.2%, and it falls with every extra add-on: 45.8% at one,
35.8% at two, 27.4% at three, 22.3% at four, 12.4% at five, 5.3% at six.` That
single sentence is the kind of thing that makes an interviewer trust the rest of
your dashboard.

---

## 6. Page 3 — "Model & action" (15 minutes)

**Header:** Text box: `Can we predict it, and what do we do?`

1. **What-if slicer** `Risk Threshold` (created in step 3), top left.
2. **Cards**, top row: `[Customers at Risk (Model)]`,
   `[Revenue at Risk (Model)]`, and two text boxes with the model's honest
   scores: `ROC AUC 0.842 · recall 78% · precision 51% at threshold 0.50`.
3. **Bar chart**: Y = `churn_scores[risk_band]`, X = `[Total Customers]`,
   sorted so Very high is on top. Title: `Where the model puts the 7,043`.
4. **Table**, right: `churn_scores[customer_id]`,
   `fact_customer[tenure_months]`, `fact_customer[monthly_charges]`,
   `dim_contract[contract_type]`, `churn_scores[churn_probability]`.
   Filter: Top N 50 by `churn_probability`, descending. Title:
   `The 50 customers to call first`.
5. **Image**: Insert → Image → `03_python/outputs/05_churn_drivers.png`. Title:
   `What drives churn`.
6. **Text box**, bottom, three bullets:
   - `Move month-to-month customers to a 1-year contract at month 3, before the
     6-month danger zone.`
   - `Push electronic-check payers onto automatic payment: 45.3% churn vs 15-17%.`
   - `Bundle tech support + online security: 9.0% churn with both, 49.0% with
     neither.`

---

## 7. Check before you screenshot (2 minutes)

| Check | Expected |
|---|---|
| `[Total Customers]` with no filters | 7,043 |
| `[Churn Rate]` with no filters | 26.54% |
| `[Monthly Revenue]` | $456,116.60 |
| `[Revenue Lost (Monthly)]` | $139,130.85 |
| `dim_contract` rows | 6 |
| `dim_internet` rows | 129 |
| Matrix, 0-6 months × Month-to-month | 55.2% |

Then screenshot all three pages at full screen. Those three screenshots are what
goes on LinkedIn next to the Pizza post.

---

## Common mistakes

- **Doubled totals.** Two relationships between the same tables, or a
  bidirectional filter you did not need. Keep only the seven listed here.
- **Tenure bands in the wrong order.** `Sort by column` not set on
  `dim_tenure_band[tenure_band]`.
- **Page 3 measures return 7,043 for every threshold.** The
  `churn_scores` → `dim_customer` relationship is single-direction. Set it to
  Both.
- **Churn Rate over 100%.** You summed `churned` and divided by a count of
  something else. Churn rate is always `Churned / Total` from the fact table.
