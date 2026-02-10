LABEL_DEFINITION = """
fraud_y 口径（本项目）：
1）chargeback 发生的交易 -> fraud_y = 1
2）系统风控字段 fraud_label 命中的交易 -> fraud_y = 1
3）其余交易 -> fraud_y = 0

说明：
- auth declined / decline_code 不等价于欺诈，只是特征信号
- 标签构建在 SQL 中完成：sql/build_label_base.sql + sql/build_feature_table.sql
"""

# 标签列名（与 train/score 等模块一致）
FRAUD_LABEL_COL = "fraud_y"