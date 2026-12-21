-- ============================================================================
-- 01_schema.sql   Customer Churn project - star schema (SQLite)
-- ----------------------------------------------------------------------------
-- Model (a small, classic star):
--
--   dim_customer    ---\
--   dim_contract    ----\
--   dim_payment     ----->  fact_customer   (one row per customer)
--   dim_internet    ----/
--   dim_phone       ---/
--   dim_tenure_band -/
--
-- fact_customer holds the numbers you aggregate (tenure, charges, churned).
-- The five dimensions hold the attributes you slice by.
-- stg_customer is a staging copy of the cleaned CSV. It is only used to build
-- the star; it is not part of the model you report on.
-- ============================================================================

DROP TABLE IF EXISTS fact_customer;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_contract;
DROP TABLE IF EXISTS dim_payment;
DROP TABLE IF EXISTS dim_internet;
DROP TABLE IF EXISTS dim_phone;
DROP TABLE IF EXISTS dim_tenure_band;
DROP TABLE IF EXISTS stg_customer;

-- ---------------------------------------------------------------------------
-- Staging table: exact copy of telco_churn_clean.csv
-- ---------------------------------------------------------------------------
CREATE TABLE stg_customer (
    customer_id                  TEXT PRIMARY KEY,
    gender                       TEXT,
    senior_citizen               TEXT,
    partner                      TEXT,
    dependents                   TEXT,
    phone_service                TEXT,
    multiple_lines               TEXT,
    internet_service             TEXT,
    online_security              TEXT,
    online_backup                TEXT,
    device_protection            TEXT,
    tech_support                 TEXT,
    streaming_tv                 TEXT,
    streaming_movies             TEXT,
    contract                     TEXT,
    paperless_billing            TEXT,
    payment_method               TEXT,
    tenure_months                INTEGER,
    monthly_charges              REAL,
    total_charges                REAL,
    churn                        TEXT,
    churn_flag                   INTEGER,
    tenure_band                  TEXT,
    tenure_band_order            INTEGER,
    addon_count                  INTEGER,
    has_internet                 TEXT,
    has_phone                    TEXT,
    is_autopay                   TEXT,
    avg_charge_per_tenure_month  REAL,
    total_charges_imputed        INTEGER
);

-- ---------------------------------------------------------------------------
-- Dimensions
-- ---------------------------------------------------------------------------
CREATE TABLE dim_customer (
    customer_key    INTEGER PRIMARY KEY,
    customer_id     TEXT NOT NULL UNIQUE,   -- natural key from the source file
    gender          TEXT NOT NULL,
    senior_citizen  TEXT NOT NULL,
    has_partner     TEXT NOT NULL,
    has_dependents  TEXT NOT NULL
);

CREATE TABLE dim_contract (
    contract_key        INTEGER PRIMARY KEY,
    contract_type       TEXT NOT NULL,      -- Month-to-month / One year / Two year
    paperless_billing   TEXT NOT NULL,
    is_month_to_month   TEXT NOT NULL
);

CREATE TABLE dim_payment (
    payment_key          INTEGER PRIMARY KEY,
    payment_method       TEXT NOT NULL,
    is_automatic         TEXT NOT NULL,     -- credit card or bank transfer = Yes
    is_electronic_check  TEXT NOT NULL
);

CREATE TABLE dim_internet (
    internet_key       INTEGER PRIMARY KEY,
    internet_service   TEXT NOT NULL,       -- DSL / Fiber optic / No
    has_internet       TEXT NOT NULL,
    online_security    TEXT NOT NULL,
    online_backup      TEXT NOT NULL,
    device_protection  TEXT NOT NULL,
    tech_support       TEXT NOT NULL,
    streaming_tv       TEXT NOT NULL,
    streaming_movies   TEXT NOT NULL,
    addon_count        INTEGER NOT NULL     -- 0-6 add-on services switched on
);

CREATE TABLE dim_phone (
    phone_key       INTEGER PRIMARY KEY,
    phone_service   TEXT NOT NULL,
    multiple_lines  TEXT NOT NULL
);

CREATE TABLE dim_tenure_band (
    tenure_band_key  INTEGER PRIMARY KEY,
    tenure_band      TEXT NOT NULL,
    band_order       INTEGER NOT NULL,
    min_tenure       INTEGER NOT NULL,
    max_tenure       INTEGER NOT NULL
);

-- ---------------------------------------------------------------------------
-- Fact table: one row per customer
-- ---------------------------------------------------------------------------
CREATE TABLE fact_customer (
    customer_key                 INTEGER PRIMARY KEY REFERENCES dim_customer(customer_key),
    contract_key                 INTEGER NOT NULL REFERENCES dim_contract(contract_key),
    payment_key                  INTEGER NOT NULL REFERENCES dim_payment(payment_key),
    internet_key                 INTEGER NOT NULL REFERENCES dim_internet(internet_key),
    phone_key                    INTEGER NOT NULL REFERENCES dim_phone(phone_key),
    tenure_band_key              INTEGER NOT NULL REFERENCES dim_tenure_band(tenure_band_key),
    tenure_months                INTEGER NOT NULL,
    monthly_charges              REAL    NOT NULL,
    total_charges                REAL    NOT NULL,
    avg_charge_per_tenure_month  REAL,                 -- NULL when tenure_months = 0
    churned                      INTEGER NOT NULL CHECK (churned IN (0, 1)),
    churn_label                  TEXT    NOT NULL,
    total_charges_imputed        INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX idx_fact_contract ON fact_customer(contract_key);
CREATE INDEX idx_fact_payment  ON fact_customer(payment_key);
CREATE INDEX idx_fact_internet ON fact_customer(internet_key);
CREATE INDEX idx_fact_band     ON fact_customer(tenure_band_key);
CREATE INDEX idx_fact_churned  ON fact_customer(churned);
