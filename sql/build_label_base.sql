USE fraud_analysis;

DROP TABLE IF EXISTS label_base;

CREATE TABLE label_base AS
SELECT
    t.transaction_id,
    t.user_id,
    t.merchant_id,
    t.device_id,
    t.ip_id,

    t.created_at,
    STR_TO_DATE(t.created_at, '%Y-%m-%d %H:%i:%s') AS created_at_dt,

    t.country,
    t.card_country,
    t.channel,
    t.psp_name,
    t.payment_method,
    t.amount,
    t.auth_status,
    t.decline_code,
    t.retry_count,

    t.user_age_days,
    t.email_risk,
    t.ip_risk_level,
    t.bin_risk,
    t.is_3ds,
    t.is_psp_outage_window,

    t.fraud_label AS fraud_label_raw,

    CASE
        WHEN cb.transaction_id IS NOT NULL THEN 1
        WHEN t.fraud_label = 1 THEN 1
        ELSE 0
    END AS fraud_y,

    CASE WHEN cb.transaction_id IS NOT NULL THEN 1 ELSE 0 END AS has_chargeback,
    cb.chargeback_reason,
    cb.chargeback_at
FROM transactions_raw t
LEFT JOIN chargebacks cb
    ON t.transaction_id = cb.transaction_id;

