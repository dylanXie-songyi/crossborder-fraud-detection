import numpy as np
import pandas as pd


def fit_quantile_thresholds(scores: np.ndarray, q_challenge: float = 0.80, q_reject: float = 0.95):
    """
    用分位数从历史分数中拟合两条阈值
    - challenge 阈值：中高风险边界
    - reject 阈值：高风险边界
    """
    scores = np.asarray(scores, dtype=float)
    t_ch = float(np.quantile(scores, q_challenge))
    t_rj = float(np.quantile(scores, q_reject))
    if t_rj < t_ch:  # 防御性处理
        t_rj = t_ch
    return {"challenge": t_ch, "reject": t_rj, "q_challenge": q_challenge, "q_reject": q_reject}


def apply_decision(scores: np.ndarray, thresholds: dict):
    """
    pass / challenge / reject 三段分层
    """
    scores = np.asarray(scores, dtype=float)
    t_ch = float(thresholds["challenge"])
    t_rj = float(thresholds["reject"])

    action = np.where(scores >= t_rj, "reject", np.where(scores >= t_ch, "challenge", "pass"))
    return action


def make_decision_table(df_scored: pd.DataFrame, score_col: str = "risk_score", thresholds: dict | None = None):
    """
    输入：包含 risk_score 的 DataFrame
    输出：增加 rule_action 字段（pass/challenge/reject）
    """
    if thresholds is None:
        thresholds = fit_quantile_thresholds(df_scored[score_col].values, 0.80, 0.95)

    out = df_scored.copy()
    out["rule_action"] = apply_decision(out[score_col].values, thresholds)
    return out, thresholds