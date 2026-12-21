# SQL results - Customer Churn project

Every query below was run against `churn.db` built by `build_database.py`.
Your own run should print the same numbers.

## Q01 - Overall snapshot

**What it asks:** How many customers, how many left, what is the churn rate and how much monthly revenue walks out with them?

```sql
SELECT COUNT(*)                                                AS customers,
       SUM(f.churned)                                          AS churned_customers,
       COUNT(*) - SUM(f.churned)                               AS retained_customers,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)             AS churn_rate_pct,
       ROUND(AVG(f.tenure_months), 1)                          AS avg_tenure_months,
       ROUND(SUM(f.monthly_charges), 2)                        AS monthly_revenue,
       ROUND(SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost
FROM fact_customer f
```

| customers | churned_customers | retained_customers | churn_rate_pct | avg_tenure_months | monthly_revenue | monthly_revenue_lost |
|-----------|-------------------|--------------------|----------------|-------------------|-----------------|----------------------|
| 7043      | 1869              | 5174               | 26.54          | 32.4              | 456,116.6       | 139,130.85           |

## Q02 - Churn by contract type

**What it asks:** Does being locked into a 1- or 2-year contract change the churn rate?

```sql
SELECT c.contract_type,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(f.tenure_months), 1)              AS avg_tenure_months
FROM fact_customer f
JOIN dim_contract c USING (contract_key)
GROUP BY c.contract_type
ORDER BY churn_rate_pct DESC
```

| contract_type  | customers | churned | churn_rate_pct | avg_tenure_months |
|----------------|-----------|---------|----------------|-------------------|
| Month-to-month | 3875      | 1655    | 42.71          | 18                |
| One year       | 1473      | 166     | 11.27          | 42                |
| Two year       | 1695      | 48      | 2.83           | 56.7              |

## Q03 - Churn by tenure band

**What it asks:** When in the customer lifecycle does churn happen?

```sql
SELECT b.tenure_band,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_tenure_band b USING (tenure_band_key)
GROUP BY b.tenure_band, b.band_order
ORDER BY b.band_order
```

| tenure_band  | customers | churned | churn_rate_pct |
|--------------|-----------|---------|----------------|
| 0-6 months   | 1481      | 784     | 52.94          |
| 7-12 months  | 705       | 253     | 35.89          |
| 13-24 months | 1024      | 294     | 28.71          |
| 25-36 months | 832       | 180     | 21.63          |
| 37-48 months | 762       | 145     | 19.03          |
| 49-60 months | 832       | 120     | 14.42          |
| 61-72 months | 1407      | 93      | 6.61           |

## Q04 - Churn by payment method

**What it asks:** Do customers who pay automatically stay longer than customers who pay by check?

```sql
SELECT p.payment_method,
       p.is_automatic,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_payment p USING (payment_key)
GROUP BY p.payment_method, p.is_automatic
ORDER BY churn_rate_pct DESC
```

| payment_method            | is_automatic | customers | churned | churn_rate_pct |
|---------------------------|--------------|-----------|---------|----------------|
| Electronic check          | No           | 2365      | 1071    | 45.29          |
| Mailed check              | No           | 1612      | 308     | 19.11          |
| Bank transfer (automatic) | Yes          | 1544      | 258     | 16.71          |
| Credit card (automatic)   | Yes          | 1522      | 232     | 15.24          |

## Q05 - Churn by internet service

**What it asks:** Is fibre different from DSL, and what about customers with no internet at all?

```sql
SELECT i.internet_service,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(f.monthly_charges), 2)            AS avg_monthly_charge
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
GROUP BY i.internet_service
ORDER BY churn_rate_pct DESC
```

| internet_service | customers | churned | churn_rate_pct | avg_monthly_charge |
|------------------|-----------|---------|----------------|--------------------|
| Fiber optic      | 3096      | 1297    | 41.89          | 91.5               |
| DSL              | 2421      | 459     | 18.96          | 58.1               |
| No               | 1526      | 113     | 7.4            | 21.08              |

## Q06 - Churn by number of add-ons

**What it asks:** Do add-on services (security, backup, tech support, streaming) keep customers?

```sql
SELECT i.addon_count,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
GROUP BY i.addon_count
ORDER BY i.addon_count
```

| addon_count | customers | churned | churn_rate_pct |
|-------------|-----------|---------|----------------|
| 0           | 2219      | 475     | 21.41          |
| 1           | 966       | 442     | 45.76          |
| 2           | 1033      | 370     | 35.82          |
| 3           | 1118      | 306     | 27.37          |
| 4           | 852       | 190     | 22.3           |
| 5           | 571       | 71      | 12.43          |
| 6           | 284       | 15      | 5.28           |

## Q07 - The worst segment

**What it asks:** How bad is the combination month-to-month + fibre optic + electronic check compared with everyone else?

```sql
SELECT CASE WHEN c.is_month_to_month = 'Yes'
             AND i.internet_service = 'Fiber optic'
             AND p.is_electronic_check = 'Yes'
            THEN 'Month-to-month + Fiber optic + Electronic check'
            ELSE 'Everyone else' END                 AS segment,
       COUNT(*)                                       AS customers,
       SUM(f.churned)                                 AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)    AS churn_rate_pct,
       ROUND(SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost
FROM fact_customer f
JOIN dim_contract c USING (contract_key)
JOIN dim_internet i USING (internet_key)
JOIN dim_payment  p USING (payment_key)
GROUP BY segment
ORDER BY churn_rate_pct DESC
```

| segment                                         | customers | churned | churn_rate_pct | monthly_revenue_lost |
|-------------------------------------------------|-----------|---------|----------------|----------------------|
| Month-to-month + Fiber optic + Electronic check | 1307      | 789     | 60.37          | 68,281.5             |
| Everyone else                                   | 5736      | 1080    | 18.83          | 70,849.35            |

## Q08 - Support and security add-ons

**What it asks:** Among customers who have internet, does tech support / online security change the churn rate?

```sql
SELECT i.tech_support,
       i.online_security,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
WHERE i.has_internet = 'Yes'
GROUP BY i.tech_support, i.online_security
ORDER BY churn_rate_pct DESC
```

| tech_support | online_security | customers | churned | churn_rate_pct |
|--------------|-----------------|-----------|---------|----------------|
| No           | No              | 2553      | 1250    | 48.96          |
| Yes          | No              | 945       | 211     | 22.33          |
| No           | Yes             | 920       | 196     | 21.3           |
| Yes          | Yes             | 1099      | 99      | 9.01           |

## Q09 - Revenue at risk by contract

**What it asks:** Where is the money actually leaking, not just the headcount?

```sql
SELECT c.contract_type,
       ROUND(SUM(f.monthly_charges), 2)                                   AS monthly_revenue,
       ROUND(SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost,
       ROUND(100.0 * SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END)
                   / SUM(f.monthly_charges), 2)                           AS pct_of_segment_revenue_lost
FROM fact_customer f
JOIN dim_contract c USING (contract_key)
GROUP BY c.contract_type
ORDER BY monthly_revenue_lost DESC
```

| contract_type  | monthly_revenue | monthly_revenue_lost | pct_of_segment_revenue_lost |
|----------------|-----------------|----------------------|-----------------------------|
| Month-to-month | 257,294.15      | 120,847.1            | 46.97                       |
| One year       | 95,816.6        | 14,118.45            | 14.73                       |
| Two year       | 103,005.85      | 4,165.3              | 4.04                        |

## Q10 - Demographics

**What it asks:** Senior citizens, partners and dependents: which groups churn more?

```sql
SELECT 'Senior citizen'  AS attribute, d.senior_citizen  AS value,
       COUNT(*) AS customers, SUM(f.churned) AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f JOIN dim_customer d USING (customer_key) GROUP BY d.senior_citizen
UNION ALL
SELECT 'Has partner', d.has_partner, COUNT(*), SUM(f.churned),
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)
FROM fact_customer f JOIN dim_customer d USING (customer_key) GROUP BY d.has_partner
UNION ALL
SELECT 'Has dependents', d.has_dependents, COUNT(*), SUM(f.churned),
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)
FROM fact_customer f JOIN dim_customer d USING (customer_key) GROUP BY d.has_dependents
ORDER BY attribute, churn_rate_pct DESC
```

| attribute      | value | customers | churned | churn_rate_pct |
|----------------|-------|-----------|---------|----------------|
| Has dependents | No    | 4933      | 1543    | 31.28          |
| Has dependents | Yes   | 2110      | 326     | 15.45          |
| Has partner    | No    | 3641      | 1200    | 32.96          |
| Has partner    | Yes   | 3402      | 669     | 19.66          |
| Senior citizen | Yes   | 1142      | 476     | 41.68          |
| Senior citizen | No    | 5901      | 1393    | 23.61          |

## Q11 - First months are the danger zone

**What it asks:** What share of all churners leave in their first 6 months?

```sql
SELECT CASE WHEN f.tenure_months <= 6  THEN 'First 6 months'
            WHEN f.tenure_months <= 12 THEN '7-12 months'
            ELSE 'Over 12 months' END                              AS customer_age,
       COUNT(*)                                                    AS customers,
       SUM(f.churned)                                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)                 AS churn_rate_pct,
       ROUND(100.0 * SUM(f.churned) / (SELECT SUM(churned) FROM fact_customer), 2) AS pct_of_all_churners
FROM fact_customer f
GROUP BY customer_age
ORDER BY MIN(f.tenure_months)
```

| customer_age   | customers | churned | churn_rate_pct | pct_of_all_churners |
|----------------|-----------|---------|----------------|---------------------|
| First 6 months | 1481      | 784     | 52.94          | 41.95               |
| 7-12 months    | 705       | 253     | 35.89          | 13.54               |
| Over 12 months | 4857      | 832     | 17.13          | 44.52               |

## Q12 - Highest-value losses

**What it asks:** Which individual customers paid us the most before leaving?

```sql
SELECT d.customer_id,
       c.contract_type,
       i.internet_service,
       f.tenure_months,
       f.monthly_charges,
       f.total_charges
FROM fact_customer f
JOIN dim_customer d USING (customer_key)
JOIN dim_contract c USING (contract_key)
JOIN dim_internet i USING (internet_key)
WHERE f.churned = 1
ORDER BY f.total_charges DESC
LIMIT 10
```

| customer_id | contract_type | internet_service | tenure_months | monthly_charges | total_charges |
|-------------|---------------|------------------|---------------|-----------------|---------------|
| 2889-FPWRM  | One year      | Fiber optic      | 72            | 117.8           | 8,684.8       |
| 0201-OAMXR  | One year      | Fiber optic      | 70            | 115.55          | 8,127.6       |
| 3886-CERTZ  | One year      | Fiber optic      | 72            | 109.25          | 8,109.8       |
| 1444-VVSGW  | One year      | Fiber optic      | 70            | 115.65          | 7,968.85      |
| 5271-YNWVR  | Two year      | Fiber optic      | 68            | 113.15          | 7,856         |
| 8199-ZLLSA  | One year      | Fiber optic      | 67            | 118.35          | 7,804.15      |
| 9053-JZFKV  | Two year      | Fiber optic      | 67            | 116.2           | 7,752.3       |
| 1555-DJEQW  | Two year      | Fiber optic      | 70            | 114.2           | 7,723.9       |
| 3259-FDWOY  | Two year      | Fiber optic      | 71            | 106             | 7,723.7       |
| 7317-GGVPB  | Two year      | Fiber optic      | 71            | 108.6           | 7,690.9       |

## Q13 - Tenure band x contract matrix

**What it asks:** Churn rate for each contract type inside each tenure band (the pivot a retention team reads).

```sql
SELECT b.tenure_band,
       SUM(CASE WHEN c.contract_type = 'Month-to-month' THEN 1 ELSE 0 END) AS m2m_customers,
       ROUND(100.0 * SUM(CASE WHEN c.contract_type = 'Month-to-month' THEN f.churned ELSE 0 END)
                   / NULLIF(SUM(CASE WHEN c.contract_type = 'Month-to-month' THEN 1 ELSE 0 END), 0), 1) AS m2m_churn_pct,
       SUM(CASE WHEN c.contract_type = 'One year' THEN 1 ELSE 0 END) AS one_year_customers,
       ROUND(100.0 * SUM(CASE WHEN c.contract_type = 'One year' THEN f.churned ELSE 0 END)
                   / NULLIF(SUM(CASE WHEN c.contract_type = 'One year' THEN 1 ELSE 0 END), 0), 1) AS one_year_churn_pct,
       SUM(CASE WHEN c.contract_type = 'Two year' THEN 1 ELSE 0 END) AS two_year_customers,
       ROUND(100.0 * SUM(CASE WHEN c.contract_type = 'Two year' THEN f.churned ELSE 0 END)
                   / NULLIF(SUM(CASE WHEN c.contract_type = 'Two year' THEN 1 ELSE 0 END), 0), 1) AS two_year_churn_pct
FROM fact_customer f
JOIN dim_tenure_band b USING (tenure_band_key)
JOIN dim_contract c USING (contract_key)
GROUP BY b.tenure_band, b.band_order
ORDER BY b.band_order
```

| tenure_band  | m2m_customers | m2m_churn_pct | one_year_customers | one_year_churn_pct | two_year_customers | two_year_churn_pct |
|--------------|---------------|---------------|--------------------|--------------------|--------------------|--------------------|
| 0-6 months   | 1413          | 55.2          | 39                 | 10.3               | 29                 | 0                  |
| 7-12 months  | 581           | 42            | 85                 | 10.6               | 39                 | 0                  |
| 13-24 months | 737           | 37.7          | 197                | 8.1                | 90                 | 0                  |
| 25-36 months | 486           | 32.5          | 250                | 8                  | 96                 | 2.1                |
| 37-48 months | 316           | 33.5          | 268                | 13.1               | 178                | 2.2                |
| 49-60 months | 234           | 27.8          | 321                | 13.7               | 277                | 4                  |
| 61-72 months | 108           | 22.2          | 313                | 12.1               | 986                | 3.1                |

## Q14 - Churn by price band

**What it asks:** Are expensive customers more likely to leave?

```sql
SELECT CASE WHEN f.monthly_charges < 40  THEN 'Under 40'
            WHEN f.monthly_charges < 60  THEN '40-60'
            WHEN f.monthly_charges < 80  THEN '60-80'
            WHEN f.monthly_charges < 100 THEN '80-100'
            ELSE '100+' END                            AS charge_band,
       COUNT(*)                                        AS customers,
       SUM(f.churned)                                  AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)     AS churn_rate_pct,
       ROUND(AVG(f.monthly_charges), 2)                AS avg_monthly_charge
FROM fact_customer f
GROUP BY charge_band
ORDER BY MIN(f.monthly_charges)
```

| charge_band | customers | churned | churn_rate_pct | avg_monthly_charge |
|-------------|-----------|---------|----------------|--------------------|
| Under 40    | 1837      | 213     | 11.59          | 22.87              |
| 40-60       | 1070      | 276     | 25.79          | 50.91              |
| 60-80       | 1459      | 470     | 32.21          | 71.53              |
| 80-100      | 1769      | 653     | 36.91          | 89.58              |
| 100+        | 908       | 257     | 28.3           | 106.62             |

## Q15 - Retention what-if

**What it asks:** If month-to-month customers churned at the two-year rate, how many customers and how much monthly revenue would be saved?

```sql
WITH seg AS (
    SELECT c.contract_type,
           COUNT(*)                                                        AS customers,
           SUM(f.churned)                                                  AS churned,
           100.0 * SUM(f.churned) / COUNT(*)                               AS churn_rate_pct,
           SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END)   AS lost_monthly_revenue
    FROM fact_customer f
    JOIN dim_contract c USING (contract_key)
    GROUP BY c.contract_type
)
SELECT m.customers                                                       AS m2m_customers,
       m.churned                                                         AS m2m_churned,
       ROUND(m.churn_rate_pct, 2)                                        AS m2m_churn_rate_pct,
       ROUND(t.churn_rate_pct, 2)                                        AS two_year_churn_rate_pct,
       ROUND(m.customers * (m.churn_rate_pct - t.churn_rate_pct) / 100.0, 0) AS customers_saved,
       ROUND(m.customers * (m.churn_rate_pct - t.churn_rate_pct) / 100.0
             * (m.lost_monthly_revenue / m.churned), 2)                  AS monthly_revenue_saved
FROM seg m, seg t
WHERE m.contract_type = 'Month-to-month'
  AND t.contract_type = 'Two year'
```

| m2m_customers | m2m_churned | m2m_churn_rate_pct | two_year_churn_rate_pct | customers_saved | monthly_revenue_saved |
|---------------|-------------|--------------------|-------------------------|-----------------|-----------------------|
| 3875          | 1655        | 42.71              | 2.83                    | 1,545           | 112,834.35            |
