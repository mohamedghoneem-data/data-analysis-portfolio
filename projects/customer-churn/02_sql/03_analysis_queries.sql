-- ============================================================================
-- 03_analysis_queries.sql
-- 15 business questions on the churn star schema.
-- Each block starts with a line:   -- @Qnn | Title | what the query is asking
-- Run them in DB Browser for SQLite (open churn.db, tab "Execute SQL")
-- or run build_database.py, which executes all of them and saves the results.
-- ============================================================================

-- @Q01 | Overall snapshot | How many customers, how many left, what is the churn rate and how much monthly revenue walks out with them?
SELECT COUNT(*)                                                AS customers,
       SUM(f.churned)                                          AS churned_customers,
       COUNT(*) - SUM(f.churned)                               AS retained_customers,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)             AS churn_rate_pct,
       ROUND(AVG(f.tenure_months), 1)                          AS avg_tenure_months,
       ROUND(SUM(f.monthly_charges), 2)                        AS monthly_revenue,
       ROUND(SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost
FROM fact_customer f;

-- @Q02 | Churn by contract type | Does being locked into a 1- or 2-year contract change the churn rate?
SELECT c.contract_type,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(f.tenure_months), 1)              AS avg_tenure_months
FROM fact_customer f
JOIN dim_contract c USING (contract_key)
GROUP BY c.contract_type
ORDER BY churn_rate_pct DESC;

-- @Q03 | Churn by tenure band | When in the customer lifecycle does churn happen?
SELECT b.tenure_band,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_tenure_band b USING (tenure_band_key)
GROUP BY b.tenure_band, b.band_order
ORDER BY b.band_order;

-- @Q04 | Churn by payment method | Do customers who pay automatically stay longer than customers who pay by check?
SELECT p.payment_method,
       p.is_automatic,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_payment p USING (payment_key)
GROUP BY p.payment_method, p.is_automatic
ORDER BY churn_rate_pct DESC;

-- @Q05 | Churn by internet service | Is fibre different from DSL, and what about customers with no internet at all?
SELECT i.internet_service,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(f.monthly_charges), 2)            AS avg_monthly_charge
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
GROUP BY i.internet_service
ORDER BY churn_rate_pct DESC;

-- @Q06 | Churn by number of add-ons | Do add-on services (security, backup, tech support, streaming) keep customers?
SELECT i.addon_count,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
GROUP BY i.addon_count
ORDER BY i.addon_count;

-- @Q07 | The worst segment | How bad is the combination month-to-month + fibre optic + electronic check compared with everyone else?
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
ORDER BY churn_rate_pct DESC;

-- @Q08 | Support and security add-ons | Among customers who have internet, does tech support / online security change the churn rate?
SELECT i.tech_support,
       i.online_security,
       COUNT(*)                                    AS customers,
       SUM(f.churned)                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2) AS churn_rate_pct
FROM fact_customer f
JOIN dim_internet i USING (internet_key)
WHERE i.has_internet = 'Yes'
GROUP BY i.tech_support, i.online_security
ORDER BY churn_rate_pct DESC;

-- @Q09 | Revenue at risk by contract | Where is the money actually leaking, not just the headcount?
SELECT c.contract_type,
       ROUND(SUM(f.monthly_charges), 2)                                   AS monthly_revenue,
       ROUND(SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END), 2) AS monthly_revenue_lost,
       ROUND(100.0 * SUM(CASE WHEN f.churned = 1 THEN f.monthly_charges ELSE 0 END)
                   / SUM(f.monthly_charges), 2)                           AS pct_of_segment_revenue_lost
FROM fact_customer f
JOIN dim_contract c USING (contract_key)
GROUP BY c.contract_type
ORDER BY monthly_revenue_lost DESC;

-- @Q10 | Demographics | Senior citizens, partners and dependents: which groups churn more?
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
ORDER BY attribute, churn_rate_pct DESC;

-- @Q11 | First months are the danger zone | What share of all churners leave in their first 6 months?
SELECT CASE WHEN f.tenure_months <= 6  THEN 'First 6 months'
            WHEN f.tenure_months <= 12 THEN '7-12 months'
            ELSE 'Over 12 months' END                              AS customer_age,
       COUNT(*)                                                    AS customers,
       SUM(f.churned)                                              AS churned,
       ROUND(100.0 * SUM(f.churned) / COUNT(*), 2)                 AS churn_rate_pct,
       ROUND(100.0 * SUM(f.churned) / (SELECT SUM(churned) FROM fact_customer), 2) AS pct_of_all_churners
FROM fact_customer f
GROUP BY customer_age
ORDER BY MIN(f.tenure_months);

-- @Q12 | Highest-value losses | Which individual customers paid us the most before leaving?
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
LIMIT 10;

-- @Q13 | Tenure band x contract matrix | Churn rate for each contract type inside each tenure band (the pivot a retention team reads).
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
ORDER BY b.band_order;

-- @Q14 | Churn by price band | Are expensive customers more likely to leave?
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
ORDER BY MIN(f.monthly_charges);

-- @Q15 | Retention what-if | If month-to-month customers churned at the two-year rate, how many customers and how much monthly revenue would be saved?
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
  AND t.contract_type = 'Two year';
