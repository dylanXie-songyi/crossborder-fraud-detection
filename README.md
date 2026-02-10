# Case — Cross-Border Fraud Detection  
交易反欺诈识别（Fraud Detection Model + Anomaly）

## 数据源：Kaggle
https://www.kaggle.com/datasets/dylanxie1/cross-border-transaction-fraud-detection-dataset
## 结构
crossborder-fraud-detection-a2/
├── README.md  
├── dataset/  
│   ├── raw/  
│   │   ├── transactions_raw.csv  
│   │   ├── users.csv  
│   │   ├── devices.csv  
│   │   ├── ips.csv  
│   │   └── chargebacks.csv  
│   └── processed/  
│       └── fraud_feature_table.csv  
├── sql/  
│   ├── 01_build_label_base.sql  
│   └── 02_build_feature_table.sql  
├── notebooks/  
│   ├── 01_eda_label_definition.ipynb  
│   ├── 02_feature_engineering.ipynb  
│   ├── 03_anomaly_detection.ipynb  
│   └── 04_fraud_model.ipynb  
├── src/  
│   ├── config.py  
│   ├── io.py  
│   ├── features.py  
│   ├── label.py  
│   ├── train.py  
│   ├── score.py  
│   └── decision.py  
├── dashboard/  
│   ├── pr_curve.png  
│   ├── feature_importance.png  
│   └── anomaly_cases.csv  
└── docs/  
    ├── risk_strategy.md  
    └── data_dictionary.md  

## 项目背景
在跨境电商与支付业务中，欺诈风险直接导致拒付（Chargeback）成本上升，
同时也可能引发卡组织处罚和支付通道限制。

与单一市场不同，跨境交易面临：
- 国家与地区风险差异
- 支付方式与卡组织规则差异
- 设备、IP、账号的跨区域滥用

因此，企业需要在识别真实欺诈的同时，
避免将系统异常或正常用户行为误判为风险。

## 项目目标
- 构建交易粒度的反欺诈建模样本
- 明确定义可审计的欺诈标签（fraud_y）
- 通过异常检测识别可疑行为模式
- 通过监督模型预测交易欺诈风险
- 将模型输出转化为可执行的风控分层策略

## 数据说明
本 Case 使用多源业务数据模拟真实反欺诈数据结构：
- 交易日志（transactions）
- 用户信息（users）
- 设备信息（devices）
- IP 与网络风险（ips）
- 拒付记录（chargebacks）

所有数据在 SQL 层完成 join、标签定义与特征聚合，
最终输出交易粒度特征表 `fraud_feature_table.csv`，
供 Python 侧分析与建模使用。

## 分析流程
1. 使用 SQL 构建欺诈标签与基础特征  
2. 在 Notebook 中验证标签口径与数据合理性  
3. 基于规则与 Isolation Forest 进行异常检测  
4. 训练监督模型（Logistic Regression）预测欺诈概率  
5. 结合业务目标设置风险分层阈值  

## 模型与方法
- 异常检测：Velocity Rule、金额异常、Isolation Forest  
- 监督模型：Logistic Regression  
- 评估指标：Recall、Precision、PR Curve、AUC  
- 风险输出：Low / Medium / High Risk 分层  

## 风控策略输出
模型输出的风险评分被用于策略决策：
- 低风险：直接放行  
- 中风险：触发校验（3DS / OTP）  
- 高风险：拒绝交易并标记  

完整策略说明见 `docs/risk_strategy.md`。

## 项目说明
本项目侧重还原真实反欺诈分析与决策流程，
强调数据口径、分析顺序与策略落地，
