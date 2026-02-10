from pathlib import Path

# 项目根目录：
PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_DIR = PROJECT_ROOT / "dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"

FEATURE_TABLE_PATH = PROCESSED_DATA_DIR / "fraud_feature_table.csv"

DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

DOCS_DIR = PROJECT_ROOT / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)

# 标签列名
LABEL_COL = "fraud_y"

# 一些通用输出文件名
PR_CURVE_PNG = DASHBOARD_DIR / "pr_curve.png"
FEAT_IMPORTANCE_PNG = DASHBOARD_DIR / "feature_importance.png"
ANOMALY_CASES_CSV = DASHBOARD_DIR / "anomaly_cases.csv"
SCORED_TXN_CSV = DASHBOARD_DIR / "scored_transactions.csv"
DECISIONS_CSV = DASHBOARD_DIR / "decisions.csv"

# 模型与阈值（由 notebook 04 训练并保存，src 只加载不训练）
MODEL_DIR = PROJECT_ROOT / "models"
MODEL_PIPE_PATH = MODEL_DIR / "fraud_model.pkl"
THRESHOLDS_PATH = MODEL_DIR / "thresholds.json"