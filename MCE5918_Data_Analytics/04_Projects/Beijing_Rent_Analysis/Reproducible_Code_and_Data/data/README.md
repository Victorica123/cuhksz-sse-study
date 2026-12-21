# 数据目录

| 目录 | 内容 | 使用方式 |
| --- | --- | --- |
| raw | 原始房源ZIP/CSV、工作ZIP、站点研究源及许可、区界副本与SHA256清单 | 从归档重建；正常运行不需要网络 |
| geo | 用户提供的DataV区界和430条OSM节点原文件 | 原文件保留；当前OSM节点不作为2022/2023历史站点 |
| processed | 清洗建模表、字段字典、排除记录及2020站点成品 | 直接用于复核或读取分析数据 |

`raw/beijing-rent-dataset.zip`与`raw/rent.zip`逐字节一致，前者保留用户原文件名，后者为构建脚本入口。`raw/2022.csv`、`raw/2023.csv`和`raw/rent/`中的解压内容保留原始归档快照，不计为独立数据源。

建模入口是`processed/model_table.parquet`，另有等价CSV；字段含义见`processed/data_dictionary.csv`。数据质量、样本选择、地铁时点和许可边界见[数据集报告](../reports/dataset/数据集报告.md)。
