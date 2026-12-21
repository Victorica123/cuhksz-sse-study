# MCE 5901 期末项目：信道估计不准时的 MIMO 检测

四根天线同时发信号，接收机要把它们分开，还原出发送的 8 个比特。接收机对信道的了解总有误差，这个项目研究的是：**误差越来越大时，哪种检测方法错得最少，要多花多少时间。**

我们用 Sionna 仿真了 **364 万**次传输，比较了 8 种检测设置。在信号强度 10 dB、信道估计误差 5% 时：

| 方法 | 误码率 | 处理一个向量的时间 |
| --- | ---: | ---: |
| MMSE（常用的线性方法） | 5.32% | 11.1 微秒 |
| 学习 5 层（只学 10 个数） | 2.88% | 53.6 微秒 |
| 学习 10 层（只学 20 个数） | 1.91% | 98.5 微秒 |
| 完整搜索（256 种答案全试一遍） | 0.50% | 11.1 微秒 |

但这个优势是有条件的：信道估计完全准确、信号又强时，MMSE 更好；天线之间高度相关时，学习型检测器会失效（误码率 26% 和 41%，MMSE 是 12%）。

## 先打开哪个文件

| 你想做什么 | 打开 |
| --- | --- |
| **小组成员快速对接（推荐先看）** | [小组对接全流程详解 HTML](docs/zh/小组对接全流程详解.html)（单文件自包含，含数据口径、处理链路、六阶段梳理、四份正式声明与四人分工，可直接发给组员或在浏览器打印 PDF） |
| 从零完整看懂项目 | [中文详解 PDF](docs/zh/MIMO项目详解.pdf)（24 页，零通信基础可读，含数据口径澄清、全过程梳理、正式声明与 12 个问答） |
| 准备上台汇报 | [中文 PPT](docs/zh/MIMO项目汇报.pptx) 和 [中文演讲稿](docs/zh/中文演讲稿.md)；英文版是 [PPT](docs/en/MCE5901_MIMO_Presentation.pptx) 和 [讲稿](docs/en/Presentation_Script.md) |
| 提交课程报告 | [英文五页报告 PDF](docs/en/MCE5901_MIMO_Final_Report.pdf) · [Word](docs/en/MCE5901_MIMO_Final_Report.docx) |
| 了解数据口径与处理规范 | [数据卡](data/DATA_CARD.md)（含 9.03 dB 换算、信息防火墙、零清洗说明、三道核验与 7 条局限） |
| 填写个人贡献与保密互评 | [新版 MIMO 个人贡献模板](docs/en/Individual_Contribution_Template_Group8.md)（按实际分工修改后独立提交） |

两份 PPT 都是 12 页，按 10 分钟设计，每页的讲稿和计时写在演讲者备注里。讲稿末尾有符号读法和 12 个可能被问到的问题。

建议的阅读顺序：小组对接先看[小组对接全流程详解 HTML](docs/zh/小组对接全流程详解.html)或[中文详解 PDF](docs/zh/MIMO项目详解.pdf)的第 3 节和第 9 节；准备上台时对照 PPT 与演讲稿通排。

## 提交前需要你们自己补的内容

- 报告和 PPT 的封面只写了“第 8 组 / Group 8”，**成员姓名和学号需要自己加上**。
- 课程说明里提到报告要用“之后提供的模板”，这个模板不在项目文件夹里。拿到模板后，把 Word 版报告的内容搬进去。
- 上一级目录 `05_individual/` 里的个人贡献表写的还是旧题目，请改用新版 [Individual_Contribution_Template_Group8.md](docs/en/Individual_Contribution_Template_Group8.md) 按本组实际分工填写后独立提交。

## 文件夹里有什么

| 目录 | 内容 |
| --- | --- |
| `docs/zh/`、`docs/en/` | 中文和英文的报告、PPT、演讲稿 |
| `data/` | 39 个数据文件、数据卡、三份检查记录 |
| `src/` | 生成数据、检查数据、训练与测试、追踪单条数据的程序 |
| `results/` | 每种方法在每个条件下的误码数、学到的参数、耗时 |
| `figures/zh/`、`figures/en/` | 报告和 PPT 里用的图，中英文各 12 张 |
| `authoring/` | 从结果生成图、报告、讲稿和 PPT 的程序 |
| `sources/` | 原始的小组提案 |

## 数据和结果检查过什么

- **数据逐条核对**：全部 3,640,000 条，没有无效数值、重复编号、重复信道或比特对应错误，`y = Hx + n` 逐条成立。
- **能原样重新生成**：三个文件按记录的随机种子重新生成，与保存的文件完全一致。
- **和理论一致**：在数据上运行 ZF 检测器，五档信号强度下的误码率都落在教科书公式上（相差不超过 1.3 个标准误）。信道强弱分布、估计误差大小、天线相关系数也都和设定值一致。
- **结果可复算**：用保存的参数重新跑全部 35 个测试条件，490 行结果与记录一致。

这套数据的局限（估计误差是直接加上去的随机数、相关测试只在估计准确时做、全部是仿真等）写在[数据卡](data/DATA_CARD.md)和中文详解第 3.7 节。

## 自己重新算一遍

在 `Project` 目录下运行。读数据和检查数据只需要 NumPy；训练需要 `requirements.txt` 里的依赖。

```powershell
python src/verify_dataset.py            # 逐条核对全部数据
python src/profile_dataset.py           # 统计特征与理论公式对比
python src/trace_sample.py              # 重算中文详解第 6 节的那条数据
python src/run_experiment.py --quick    # 用少量数据快速跑通，结果写到 results_quick
python src/run_experiment.py            # 完整实验：训练 9 个模型，测试 35 个条件
python src/review_experiment.py         # 用保存的参数复核全部测试结果
```

想核对 README 开头的数字：打开 `results/metrics.csv`，筛选 `rho=0`、`nmse=0.05`、`ebn0_db=10`。MMSE 错了 42,535 个比特，学习 5 层（种子 2）错了 23,108 个，分母都是 800,000。表里学习型检测器的误码率是三个随机种子的平均值，见 `results/summary.json`。

## 重新生成文档

```powershell
python authoring/make_figures.py          # 24 张图和 results/summary.json
python authoring/build_talk.py            # 两种语言的讲稿和 PPT 内容
node authoring/build_slides.cjs en        # 英文 PPT
node authoring/build_slides.cjs zh        # 中文 PPT
python authoring/build_report.py          # 英文报告 Word
python authoring/build_chinese_report.py  # 中文详解 Word
python authoring/build_handoff_html.py    # 小组对接单文件 HTML 手册
python authoring/verify_project.py        # 检查页数、数字和讲稿是否一致
```

PPT 需要 Node.js 和 `pptxgenjs`。PDF 是用 Word 或 WPS 打开对应的 `.docx` 后另存得到的。文档里的每个数字都由程序从 `results/` 读取，所以重跑实验后按上面的顺序再生成一次即可。

[ARTIFACTS.md](ARTIFACTS.md) 记录各文件的校验值和最近一次修改说明。
