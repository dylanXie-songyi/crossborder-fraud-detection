import pandas as pd
from pathlib import Path

def read_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df

def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)

def write_text(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_feature_table(path: Path) -> pd.DataFrame:
    """读取建模特征表（与 read_csv 等价，供 train/score 等调用）。"""
    return read_csv(path)


def save_csv(df: pd.DataFrame, path: Path) -> None:
    """保存 DataFrame 为 CSV（与 write_csv 等价）。"""
    write_csv(df, path)