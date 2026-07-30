/* =========================================================================
   UPI PAYMENTS ANALYTICS -- SQL SCHEMA & ANALYSIS QUERIES
   Compatible with MySQL 8+ / PostgreSQL 13+ (minor syntax notes marked below)
   ========================================================================= */

-- -------------------------------------------------------------------------
-- 1. SCHEMA
-- -------------------------------------------------------------------------
DROP TABLE IF EXISTS upi_transactions;

CREATE TABLE upi_transactions (
    transaction_id     VARCHAR(20)     PRIMARY KEY,
    transaction_ts      DATETIME        NOT NULL,
    sender_bank         VARCHAR(60)     NOT NULL,
    receiver_bank        VARCHAR(60)     NOT NULL,
    psp_app             VARCHAR(30)     NOT NULL,
    transaction_type     VARCHAR(10)     NOT NULL,   -- P2P / P2M
    merchant_category    VARCHAR(40),
    state               VARCHAR(40)     NOT NULL,
    amount_inr           DECIMAL(12,2)   NOT NULL,
    status              VARCHAR(10)     NOT NULL,   -- SUCCESS / FAILED / PENDING
    failure_reason        VARCHAR(60),
    response_time_ms      INT
);

-- Load data (MySQL example -- adjust path/permissions as needed)
-- LOAD DATA LOCAL INFILE 'upi_transactions.csv'
-- INTO TABLE upi_transactions
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 ROWS
-- (transaction_id, @ts, sender_bank, receiver_bank, psp_app, transaction_type,
--  merchant_category, state, amount_inr, status, failure_reason, response_time_ms)
-- SET transaction_ts = STR_TO_DATE(@ts, '%Y-%m-%d %H:%i:%s');

-- Helpful indexes for the queries below
CREATE INDEX idx_txn_status       ON upi_transactions (status);
CREATE INDEX idx_txn_bank         ON upi_transactions (sender_bank);
CREATE INDEX idx_txn_state        ON upi_transactions (state);
CREATE INDEX idx_txn_ts           ON upi_transactions (transaction_ts);


-- -------------------------------------------------------------------------
-- 2. OVERALL TRANSACTION SUCCESS RATE
-- -------------------------------------------------------------------------
SELECT
    status,
    COUNT(*)                                              AS txn_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)     AS pct_of_total
FROM upi_transactions
GROUP BY status
ORDER BY txn_count DESC;

-- Single headline KPI: overall success rate %
SELECT
    ROUND(SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS success_rate_pct
FROM upi_transactions;


-- -------------------------------------------------------------------------
-- 3. PEAK TRANSACTION HOURS (volume + success rate by hour of day)
-- -------------------------------------------------------------------------
SELECT
    HOUR(transaction_ts)                                          AS txn_hour,
    COUNT(*)                                                      AS txn_count,
    ROUND(SUM(CASE WHEN status='SUCCESS' THEN 1 ELSE 0 END)*100.0/COUNT(*), 2) AS success_rate_pct,
    ROUND(AVG(amount_inr), 2)                                     AS avg_amount_inr
FROM upi_transactions
GROUP BY HOUR(transaction_ts)
ORDER BY txn_count DESC;


-- -------------------------------------------------------------------------
-- 4. FAILED TRANSACTIONS -- breakdown by reason
-- -------------------------------------------------------------------------
SELECT
    failure_reason,
    COUNT(*)                                                       AS failed_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS pct_of_failures
FROM upi_transactions
WHERE status = 'FAILED'
GROUP BY failure_reason
ORDER BY failed_count DESC;

-- Failed transactions trend by date
SELECT
    DATE(transaction_ts)                                           AS txn_date,
    COUNT(*)                                                       AS total_txns,
    SUM(CASE WHEN status='FAILED' THEN 1 ELSE 0 END)               AS failed_txns,
    ROUND(SUM(CASE WHEN status='FAILED' THEN 1 ELSE 0 END)*100.0/COUNT(*), 2) AS failure_rate_pct
FROM upi_transactions
GROUP BY DATE(transaction_ts)
ORDER BY txn_date;


-- -------------------------------------------------------------------------
-- 5. BANK-WISE PERFORMANCE (as sending bank)
-- -------------------------------------------------------------------------
SELECT
    sender_bank,
    COUNT(*)                                                       AS total_txns,
    SUM(CASE WHEN status='SUCCESS' THEN 1 ELSE 0 END)              AS successful_txns,
    ROUND(SUM(CASE WHEN status='SUCCESS' THEN 1 ELSE 0 END)*100.0/COUNT(*), 2) AS success_rate_pct,
    ROUND(AVG(response_time_ms), 0)                                 AS avg_response_time_ms,
    ROUND(SUM(amount_inr), 2)                                       AS total_value_inr
FROM upi_transactions
GROUP BY sender_bank
ORDER BY success_rate_pct DESC;


-- -------------------------------------------------------------------------
-- 6. STATE-WISE ADOPTION
-- -------------------------------------------------------------------------
SELECT
    state,
    COUNT(*)                                                       AS txn_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS pct_of_national_volume,
    ROUND(SUM(amount_inr), 2)                                       AS total_value_inr,
    ROUND(SUM(CASE WHEN status='SUCCESS' THEN 1 ELSE 0 END)*100.0/COUNT(*), 2) AS success_rate_pct
FROM upi_transactions
GROUP BY state
ORDER BY txn_count DESC;


-- -------------------------------------------------------------------------
-- 7. PAYMENT TRENDS
-- -------------------------------------------------------------------------
-- 7a. Monthly volume & value trend
SELECT
    DATE_FORMAT(transaction_ts, '%Y-%m')                           AS txn_month,   -- Postgres: TO_CHAR(transaction_ts,'YYYY-MM')
    COUNT(*)                                                       AS txn_count,
    ROUND(SUM(amount_inr), 2)                                      AS total_value_inr,
    ROUND(AVG(amount_inr), 2)                                      AS avg_ticket_size
FROM upi_transactions
GROUP BY txn_month
ORDER BY txn_month;

-- 7b. P2P vs P2M split
SELECT
    transaction_type,
    COUNT(*)                                                       AS txn_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS pct_of_total,
    ROUND(SUM(amount_inr), 2)                                      AS total_value_inr
FROM upi_transactions
GROUP BY transaction_type;

-- 7c. Merchant category trend (P2M only)
SELECT
    merchant_category,
    COUNT(*)                                                       AS txn_count,
    ROUND(SUM(amount_inr), 2)                                      AS total_value_inr
FROM upi_transactions
WHERE transaction_type = 'P2M'
GROUP BY merchant_category
ORDER BY txn_count DESC;

-- 7d. PSP app market share
SELECT
    psp_app,
    COUNT(*)                                                       AS txn_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2)             AS market_share_pct
FROM upi_transactions
GROUP BY psp_app
ORDER BY txn_count DESC;

-- 7e. Day-of-week pattern
SELECT
    DAYNAME(transaction_ts)                                        AS day_of_week,   -- Postgres: TO_CHAR(transaction_ts,'Day')
    COUNT(*)                                                       AS txn_count,
    ROUND(AVG(amount_inr), 2)                                      AS avg_amount_inr
FROM upi_transactions
GROUP BY day_of_week
ORDER BY txn_count DESC;
