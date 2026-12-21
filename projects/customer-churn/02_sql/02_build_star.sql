-- ============================================================================
-- 02_build_star.sql   Build the star from stg_customer (pure SQL, no manual work)
-- Run after 01_schema.sql, once the CSV is loaded into stg_customer.
-- ============================================================================

-- 1. Customer dimension -----------------------------------------------------
INSERT INTO dim_customer (customer_key, customer_id, gender, senior_citizen, has_partner, has_dependents)
SELECT ROW_NUMBER() OVER (ORDER BY customer_id),
       customer_id, gender, senior_citizen, partner, dependents
FROM stg_customer;

-- 2. Contract dimension -----------------------------------------------------
INSERT INTO dim_contract (contract_key, contract_type, paperless_billing, is_month_to_month)
SELECT ROW_NUMBER() OVER (ORDER BY contract, paperless_billing),
       contract,
       paperless_billing,
       CASE WHEN contract = 'Month-to-month' THEN 'Yes' ELSE 'No' END
FROM (SELECT DISTINCT contract, paperless_billing FROM stg_customer);

-- 3. Payment dimension ------------------------------------------------------
INSERT INTO dim_payment (payment_key, payment_method, is_automatic, is_electronic_check)
SELECT ROW_NUMBER() OVER (ORDER BY payment_method),
       payment_method,
       CASE WHEN payment_method LIKE '%(automatic)' THEN 'Yes' ELSE 'No' END,
       CASE WHEN payment_method = 'Electronic check'  THEN 'Yes' ELSE 'No' END
FROM (SELECT DISTINCT payment_method FROM stg_customer);

-- 4. Internet / add-on dimension --------------------------------------------
INSERT INTO dim_internet (internet_key, internet_service, has_internet,
                          online_security, online_backup, device_protection,
                          tech_support, streaming_tv, streaming_movies, addon_count)
SELECT ROW_NUMBER() OVER (ORDER BY internet_service, online_security, online_backup,
                                   device_protection, tech_support, streaming_tv, streaming_movies),
       internet_service, has_internet,
       online_security, online_backup, device_protection,
       tech_support, streaming_tv, streaming_movies, addon_count
FROM (SELECT DISTINCT internet_service, has_internet, online_security, online_backup,
             device_protection, tech_support, streaming_tv, streaming_movies, addon_count
      FROM stg_customer);

-- 5. Phone dimension --------------------------------------------------------
INSERT INTO dim_phone (phone_key, phone_service, multiple_lines)
SELECT ROW_NUMBER() OVER (ORDER BY phone_service, multiple_lines),
       phone_service, multiple_lines
FROM (SELECT DISTINCT phone_service, multiple_lines FROM stg_customer);

-- 6. Tenure band dimension (bounds read from the data, not typed in) --------
INSERT INTO dim_tenure_band (tenure_band_key, tenure_band, band_order, min_tenure, max_tenure)
SELECT ROW_NUMBER() OVER (ORDER BY tenure_band_order),
       tenure_band, tenure_band_order,
       MIN(tenure_months), MAX(tenure_months)
FROM stg_customer
GROUP BY tenure_band, tenure_band_order;

-- 7. Fact table -------------------------------------------------------------
INSERT INTO fact_customer (customer_key, contract_key, payment_key, internet_key,
                           phone_key, tenure_band_key, tenure_months, monthly_charges,
                           total_charges, avg_charge_per_tenure_month, churned,
                           churn_label, total_charges_imputed)
SELECT c.customer_key, ct.contract_key, p.payment_key, i.internet_key,
       ph.phone_key, tb.tenure_band_key,
       s.tenure_months, s.monthly_charges, s.total_charges,
       s.avg_charge_per_tenure_month, s.churn_flag, s.churn,
       s.total_charges_imputed
FROM stg_customer s
JOIN dim_customer    c  ON c.customer_id = s.customer_id
JOIN dim_contract    ct ON ct.contract_type = s.contract AND ct.paperless_billing = s.paperless_billing
JOIN dim_payment     p  ON p.payment_method = s.payment_method
JOIN dim_phone       ph ON ph.phone_service = s.phone_service AND ph.multiple_lines = s.multiple_lines
JOIN dim_tenure_band tb ON tb.tenure_band = s.tenure_band
JOIN dim_internet    i  ON i.internet_service  = s.internet_service
                       AND i.online_security   = s.online_security
                       AND i.online_backup     = s.online_backup
                       AND i.device_protection = s.device_protection
                       AND i.tech_support      = s.tech_support
                       AND i.streaming_tv      = s.streaming_tv
                       AND i.streaming_movies  = s.streaming_movies;
