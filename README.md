# CUHKSZ 26Fall CE — Term 1 Course Archive

香港中文大学（深圳）**2026 Fall CE（Computer Engineering / 计算机工程）项目第一学期（Term 1）**个人选课学习资料整理仓库。

其中，**`MCE6001`（Random Processes / 随机过程）** 与 **`MCE6002`（Information Theory / 信息论）** 为本学期的**必修课（Compulsory / Core Courses）**，其余四门为本学期个人选修课（Elective Courses）。

---

## 课程总览（26Fall Term 1）

| 课程代码 | 课程名称 | 性质 | 目录入口 | 主要内容 |
| :--- | :--- | :---: | :--- | :--- |
| **MCE6001** | Random Processes（随机过程） | **必修课** | [MCE6001_Random_Processes](MCE6001_Random_Processes/) | Part 1–6 讲义、HW 1–4 题目与解答、通关手册、A4 双面 Cheat Sheet、Markdown 分课笔记 |
| **MCE6002** | Information Theory（信息论） | **必修课** | [MCE6002_Information_Theory](MCE6002_Information_Theory/) | Ch 1–21 讲义、HW 1–4 与习题解答、期中/期末复习讲义、7 题速通版、A4 分章速通表 |
| **MCE5901** | Machine Learning and Intelligent Communications（机器学习与智能通信） | 选修课 | [MCE5901_Machine_Learning](MCE5901_Machine_Learning/) | Lecture 1–13 课件、HW 1–5 代码与解答、期末复习讲义与 A4 Cheat Sheet、Group 8 MIMO 检测项目 |
| **MCE5918** | Data Analytics（数据分析，交叉编号 `CIE6006/MCE5918`） | 选修课 | [MCE5918_Data_Analytics](MCE5918_Data_Analytics/) | L2–L8 课件、TV Shows 协同过滤推荐作业、期中中英文速查表、北京租房数据分析项目与复现代码 |
| **MCE5922** | Digital Communications（数字通信，交叉编号 `ECE4002/MCE5922`） | 选修课 | [MCE5922_Digital_Communications](MCE5922_Digital_Communications/) | Lec 01–16 讲义与 Slides、HW 01–08 题目与个人解答、扩展版复习讲义、A4 速查表、口试材料、Project 1–3（Rust / Python） |
| **CIE6053** | AI Chip and Applications（AI 芯片与应用） | 选修课 | [CIE6053_AI_Chip_and_Applications](CIE6053_AI_Chip_and_Applications/) | Session 2–10 课件与量化资料、Lab 1–7 实验指导、课件重点整理、ESP32-S3 INT8 视觉检测项目与 USB 人脸识别演示 |

---

## 统一目录结构

为方便查阅与检索，所有课程均按**资料类型**统一归类为以下标准子目录（视课程实际情况包含对应项）：

```text
<Course_Folder>/
├── 01_Lectures/       # 课程课件、讲义与课堂翻译笔记
├── 02_Assignments/    # 课后作业 / 实验指导、参考解答与个人提交代码/报告
├── 03_Study_Guides/   # 期中/期末复习讲义、通关手册、A4 Cheat Sheet 与答辩指南
└── 04_Projects/       # 课程项目源码、实验结果、最终报告、展示 PPT 与演示素材
```

---

## 说明与排除范围

- **大数据集与本地环境**：为控制仓库体积并满足 GitHub 单文件大小限制，本地保留但未上传至 GitHub 的文件包括：`MCE5901` 超过 100 MB 的 `synthetic_modulation_data.csv`、MNIST 原始数据集、MIMO 项目的 `*.npz` 仿真数据集（约 1.32 GB），以及 `CIE6053` 的原始摄像头采集帧 `captures/`；同时已清理并忽略所有 `.venv`、`target/`、`__pycache__` 等临时编译与运行环境。
- **版本整理**：仓库内各课程均已去除重复下载副本及历史草稿版本，仅保留各阶段的最新定稿。
- **免责声明**：本仓库为个人学期学习记录与整理归档，不代表学院或授课教师官方意见；复习材料与个人解答仅供参考，具体课程要求与考核标准请以各学期官方通知为准。
