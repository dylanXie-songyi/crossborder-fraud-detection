"""
使用 Notebook 04 训练并保存的模型与策略阈值进行打分与决策。
不再在此处训练；若未找到模型，提示先运行 Notebook 04。
"""
import json
import joblib
import numpy as np
import pandas as pd

from src.config import FEATURE_TABLE_PATH, DASHBOARD_DIR, MODEL_PIPE_PATH, THRESHOLDS_PATH
from src.io import load_feature_table, save_csv
from src.decision import apply_decision


def _get_feature_cols_from_pipe(pipe):
    """从 notebook 保存的 pipeline 中取出特征列顺序。"""
    pre = pipe.named_steps["preprocess"]
    num_cols = list(pre.transformers_[0][2])
    cat_cols = list(pre.transformers_[1][2])
    return num_cols + cat_cols


def main():
    if not MODEL_PIPE_PATH.exists():
        print("未找到已保存的模型。请先运行 Notebook 04 完成训练并执行保存 cell。")
        print("  模型路径:", MODEL_PIPE_PATH)
        return

    if not THRESHOLDS_PATH.exists():
        print("未找到阈值文件。请先运行 Notebook 04 保存 thresholds.json。")
        print("  阈值路径:", THRESHOLDS_PATH)
        return

    pipe = joblib.load(MODEL_PIPE_PATH)
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    feature_cols = _get_feature_cols_from_pipe(pipe)

    df = load_feature_table(FEATURE_TABLE_PATH).copy()
    for c in feature_cols:
        if c not in df.columns:
            df[c] = np.nan
    X = df[feature_cols]

    proba = pipe.predict_proba(X)[:, 1]
    df_scored = df[["transaction_id"]].copy() if "transaction_id" in df.columns else pd.DataFrame(index=df.index)
    df_scored["risk_score"] = proba

    # 使用与 Notebook 04 相同的策略阈值：challenge / reject
    actions = apply_decision(proba, thresholds)
    df_scored["rule_action"] = actions

    save_csv(df_scored.sort_values("risk_score", ascending=False), DASHBOARD_DIR / "scored_decisions.csv")
    hits = df_scored[df_scored["rule_action"].isin(["challenge", "reject"])].copy()
    save_csv(hits.sort_values("risk_score", ascending=False), DASHBOARD_DIR / "dangerous_cases.csv")

    print("Saved:", str(DASHBOARD_DIR / "scored_decisions.csv"))
    print("Saved:", str(DASHBOARD_DIR / "dangerous_cases.csv"))
    print("Thresholds (from Notebook 04):", thresholds)


if __name__ == "__main__":
    main()
