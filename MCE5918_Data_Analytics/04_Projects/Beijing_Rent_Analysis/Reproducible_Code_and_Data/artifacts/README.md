# 实验结果索引

本目录保存实际运行结果。目录整理保留数据、模型、预测、回归结果和成品文件的原始字节；未重新训练。

| 用途 | 文件 |
| --- | --- |
| 实验协议与环境 | protocol.json、run_environment.json |
| 数据质量与来源审计 | data_audit.json、supplied_source_audit.json、supplied_osm_nodes_audit.csv |
| 主评估与空间验证 | metrics.csv / metrics.json、cv_metrics.csv、block_bootstrap.json |
| 逐行预测 | oof_predictions.csv、transfer_predictions.csv |
| 保存的模型 | median_2022.joblib、ridge_2022.joblib、xgb_2022.joblib |
| 回归与诊断 | coefficients.csv、ols_diagnostics.csv、ols_summary.txt、vif.csv、residual_moran.json |
| 模型解释 | permutation_importance.csv、shap_importance.csv、shap_sample.npz |
| 描述统计与报告数字 | year_summary.csv、district_summary.csv、metro_bins.csv、report_facts.json |
| 检查结果 | validation.json、package_validation.json |

`protocol.json`中的训练脚本与建模表哈希记录实验运行时状态。结果表与模型使用锁定依赖配套读取。`validation.json`和`package_validation.json`随核查更新，不属于冻结的实验结果。
