"""
不在此处训练模型。模型与阈值由 Notebook 04 训练并保存到 models/。
本脚本仅：若已存在保存的模型，则加载并在当前数据上重新输出评估与图表（便于复现）。
若未找到模型，提示先运行 Notebook 04。
"""
import json
import joblib
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    precision_recall_curve,
    confusion_matrix,
    precision_score,
    recall_score,
)

from src.config import (
    FEATURE_TABLE_PATH,
    DASHBOARD_DIR,
    MODEL_DIR,
    MODEL_PIPE_PATH,
    THRESHOLDS_PATH,
)
from src.io import load_feature_table, save_csv


def _get_feature_cols_from_pipe(pipe):
    """从 notebook 保存的 pipeline 中取出特征列顺序（与 ColumnTransformer 一致）。"""
    pre = pipe.named_steps["preprocess"]
    num_cols = list(pre.transformers_[0][2])
    cat_cols = list(pre.transformers_[1][2])
    return num_cols + cat_cols


def plot_pr_curve(y_true, y_prob, out_path: Path):
    precision, recall, _ = precision_recall_curve(y_true, y_prob)
    plt.figure()
    plt.plot(recall, precision)
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Precision-Recall Curve")
    plt.tight_layout()
    plt.savefig(out_path, dpi=200)
    plt.close()


def main():
    if not MODEL_PIPE_PATH.exists() or not THRESHOLDS_PATH.exists():
        print("未找到已保存的模型或阈值。请先运行 Notebook 04 完成训练并执行保存 cell。")
        print("  - 模型路径:", MODEL_PIPE_PATH)
        print("  - 阈值路径:", THRESHOLDS_PATH)
        return

    pipe = joblib.load(MODEL_PIPE_PATH)
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    feature_cols = _get_feature_cols_from_pipe(pipe)

    df = load_feature_table(FEATURE_TABLE_PATH)
    if "fraud_y" not in df.columns:
        print("特征表中无 fraud_y，无法做评估。")
        return
    df = df.dropna(subset=["fraud_y"]).copy()
    y = df["fraud_y"].astype(int)

    # 补齐 pipeline 需要的列（如 anomaly_flag 等），缺失填 NaN，由 pipe 内 imputer 处理
    for c in feature_cols:
        if c not in df.columns:
            df[c] = np.nan
    X = df[feature_cols]

    y_prob = pipe.predict_proba(X)[:, 1]
    y_pred = (y_prob >= 0.5).astype(int)

    auc = roc_auc_score(y, y_prob)
    ap = average_precision_score(y, y_prob)
    cm = confusion_matrix(y, y_pred)
    precision = precision_score(y, y_pred, zero_division=0)
    recall = recall_score(y, y_pred, zero_division=0)

    print("Loaded model from:", MODEL_PIPE_PATH)
    print("Loaded thresholds from:", THRESHOLDS_PATH)
    print("AUC:", round(auc, 4))
    print("AP:", round(ap, 4))
    print("Confusion Matrix:\n", cm)
    print("Precision (0.5):", round(precision, 4))
    print("Recall (0.5):", round(recall, 4))

    plot_pr_curve(y, y_prob, DASHBOARD_DIR / "pr_curve.png")
    print("Saved:", DASHBOARD_DIR / "pr_curve.png")

    # 特征重要性（notebook 里 pipe 的 classifier 步名为 "model"）
    if "model" in pipe.named_steps:
        clf = pipe.named_steps["model"]
        pre = pipe.named_steps["preprocess"]
        num_names = list(pre.transformers_[0][2])
        cat_ohe = pre.named_transformers_["cat"].named_steps["onehot"]
        cat_names = list(cat_ohe.get_feature_names_out(pre.transformers_[1][2]))
        feat_names = num_names + cat_names
        coefs = clf.coef_.ravel()
        imp = pd.DataFrame({
            "feature": feat_names,
            "coef": coefs,
            "abs_coef": np.abs(coefs),
        }).sort_values("abs_coef", ascending=False).head(20)
        save_csv(imp, DASHBOARD_DIR / "feature_importance_top20.csv")
        print("Saved:", DASHBOARD_DIR / "feature_importance_top20.csv")

    print("评估与图表已基于 Notebook 04 保存的模型更新。")


if __name__ == "__main__":
    main()
