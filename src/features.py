import pandas as pd
from typing import List, Tuple

# 一些明确不该进模型的列
DEFAULT_DROP_COLS = {
    "transaction_id",
    "created_at_dt",
}

# 与 fraud_feature_table 表结构一致：数值特征与类别特征（供 train/score 的 Pipeline 使用）
NUM_FEATURES = [
    "user_id", "merchant_id", "device_id", "ip_id", "is_geo_mismatch",
    "amount", "retry_count", "user_age_days", "email_risk", "ip_risk_level", "bin_risk",
    "is_3ds", "is_psp_outage_window",
    "user_txn_cnt_24h", "user_decline_cnt_24h", "user_high_retry_cnt_24h", "user_high_amount_cnt_24h",
    "device_unique_users_7d", "device_txn_cnt_7d", "device_decline_cnt_7d",
    "ip_unique_countries_7d", "ip_txn_cnt_7d", "ip_decline_cnt_7d",
    "merchant_txn_cnt_7d", "merchant_decline_cnt_7d", "merchant_avg_amount_7d",
]
CAT_FEATURES = ["country", "card_country", "channel", "psp_name", "payment_method"]

def split_X_y(df: pd.DataFrame, label_col: str = "fraud_y") -> Tuple[pd.DataFrame, pd.Series]:
    if label_col not in df.columns:
        raise ValueError(f"label_col={label_col} not in columns")
    y = df[label_col].astype(int)
    X = df.drop(columns=[label_col], errors="ignore").copy()
    return X, y

def infer_feature_types(X: pd.DataFrame) -> Tuple[List[str], List[str]]:
    # 数值列：int/float/bool
    num_cols = [c for c in X.columns if pd.api.types.is_numeric_dtype(X[c])]
    # 类别列：object/category
    cat_cols = [c for c in X.columns if c not in num_cols]
    return num_cols, cat_cols

def prepare_model_matrix(df: pd.DataFrame, label_col: str = "fraud_y") -> Tuple[pd.DataFrame, pd.Series, List[str], List[str]]:
    X, y = split_X_y(df, label_col=label_col)
    drop_cols = [c for c in X.columns if c in DEFAULT_DROP_COLS]
    if drop_cols:
        X = X.drop(columns=drop_cols, errors="ignore")
    num_cols, cat_cols = infer_feature_types(X)
    return X, y, num_cols, cat_cols