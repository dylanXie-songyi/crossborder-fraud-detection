USE fraud_analysis;
DROP TABLE IF EXISTS fraud_feature_table;

CREATE TABLE fraud_feature_table AS
WITH base AS (
    SELECT
        transaction_id,
        user_id,
        merchant_id,
        device_id,
        ip_id,
        created_at_dt,
        country,
        card_country,
        channel,
        psp_name,
        payment_method,
        amount,
        auth_status,
        decline_code,
        retry_count,
        user_age_days,
        email_risk,
        ip_risk_level,
        bin_risk,
        is_3ds,
        is_psp_outage_window,
        fraud_y
    FROM label_base
    WHERE created_at_dt IS NOT NULL
),

-- 用户最近窗口聚合
user_24h AS (
    SELECT
        b1.transaction_id,
        COUNT(*) AS user_txn_cnt_24h,
        SUM(b2.auth_status = 'Declined') AS user_decline_cnt_24h,
        SUM(b2.retry_count >= 2) AS user_high_retry_cnt_24h,
        SUM(b2.amount >= 300) AS user_high_amount_cnt_24h
    FROM base b1
    JOIN base b2
      ON b1.user_id = b2.user_id
     AND b2.created_at_dt BETWEEN b1.created_at_dt - INTERVAL 24 HOUR AND b1.created_at_dt
    GROUP BY b1.transaction_id
),

-- 设备过去7天 关联多少不同用户
device_7d AS (
    SELECT
        b1.transaction_id,
        COUNT(DISTINCT b2.user_id) AS device_unique_users_7d,
        COUNT(*) AS device_txn_cnt_7d,
        SUM(b2.auth_status = 'Declined') AS device_decline_cnt_7d
    FROM base b1
    JOIN base b2
      ON b1.device_id = b2.device_id
     AND b2.created_at_dt BETWEEN b1.created_at_dt - INTERVAL 7 DAY AND b1.created_at_dt
    GROUP BY b1.transaction_id
),

-- IP过去7天 覆盖多少国家
ip_7d AS (
    SELECT
        b1.transaction_id,
        COUNT(DISTINCT b2.country) AS ip_unique_countries_7d,
        COUNT(*) AS ip_txn_cnt_7d,
        SUM(b2.auth_status = 'Declined') AS ip_decline_cnt_7d
    FROM base b1
    JOIN base b2
      ON b1.ip_id = b2.ip_id
     AND b2.created_at_dt BETWEEN b1.created_at_dt - INTERVAL 7 DAY AND b1.created_at_dt
    GROUP BY b1.transaction_id
),

-- 商户过去7天
merchant_7d AS (
    SELECT
        b1.transaction_id,
        COUNT(*) AS merchant_txn_cnt_7d,
        SUM(b2.auth_status = 'Declined') AS merchant_decline_cnt_7d,
        AVG(b2.amount) AS merchant_avg_amount_7d
    FROM base b1
    JOIN base b2
      ON b1.merchant_id = b2.merchant_id
     AND b2.created_at_dt BETWEEN b1.created_at_dt - INTERVAL 7 DAY AND b1.created_at_dt
    GROUP BY b1.transaction_id
)

SELECT
    b.transaction_id,
    b.created_at_dt,
    b.user_id,
    b.merchant_id,
    b.device_id,
    b.ip_id,

    b.country,
    b.card_country,
    (b.country <> b.card_country) AS is_geo_mismatch,

    b.channel,
    b.psp_name,
    b.payment_method,

    b.amount,
    b.retry_count,
    b.user_age_days,
    b.email_risk,
    b.ip_risk_level,
    b.bin_risk,
    b.is_3ds,
    b.is_psp_outage_window,

    COALESCE(u.user_txn_cnt_24h, 1) AS user_txn_cnt_24h,
    COALESCE(u.user_decline_cnt_24h, 0) AS user_decline_cnt_24h,
    COALESCE(u.user_high_retry_cnt_24h, 0) AS user_high_retry_cnt_24h,
    COALESCE(u.user_high_amount_cnt_24h, 0) AS user_high_amount_cnt_24h,

    COALESCE(d.device_unique_users_7d, 1) AS device_unique_users_7d,
    COALESCE(d.device_txn_cnt_7d, 1) AS device_txn_cnt_7d,
    COALESCE(d.device_decline_cnt_7d, 0) AS device_decline_cnt_7d,

    COALESCE(i.ip_unique_countries_7d, 1) AS ip_unique_countries_7d,
    COALESCE(i.ip_txn_cnt_7d, 1) AS ip_txn_cnt_7d,
    COALESCE(i.ip_decline_cnt_7d, 0) AS ip_decline_cnt_7d,

    COALESCE(m.merchant_txn_cnt_7d, 1) AS merchant_txn_cnt_7d,
    COALESCE(m.merchant_decline_cnt_7d, 0) AS merchant_decline_cnt_7d,
    COALESCE(m.merchant_avg_amount_7d, b.amount) AS merchant_avg_amount_7d,

    b.fraud_y
FROM base b
LEFT JOIN user_24h u ON b.transaction_id = u.transaction_id
LEFT JOIN device_7d d ON b.transaction_id = d.transaction_id
LEFT JOIN ip_7d i ON b.transaction_id = i.transaction_id
LEFT JOIN merchant_7d m ON b.transaction_id = m.transaction_id;
