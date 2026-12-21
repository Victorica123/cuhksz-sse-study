# 北京整租挂牌租金课程项目

研究北京整租挂牌租金的空间差异、既有地铁邻近性关联与跨年样本迁移。8503条原始房源经同年完全记录去重后保留7621条，融合行政区边界与340个2020既有地铁站。XGBoost在2023标记样本上的RMSE为16.85元/㎡/月、MAE为12.24、R²为0.736。

**完整提交包包含源码。** 包内提供Python/JavaScript脚本、依赖清单、LaTeX源文件、原始与清洗数据、保存模型、逐行预测、报告、PPT和讲稿。虚拟环境、Node依赖、缓存、预览、日志与历史构建副本保留在本机，不装入提交包。

## 从这里开始

- [一页项目介绍 Word](reports/introduction/北京租房项目简要介绍.docx)
- [中文完整报告 PDF](reports/project/北京租房_完整项目报告.pdf) / [Markdown](reports/project/项目完整报告.md)
- [四页双栏课程正文](reports/course_paper/北京租房_四页双栏.pdf) / [LaTeX源码](reports/course_paper/main.tex)
- [10分钟展示 PPTX](reports/presentation/Group43_BeijingRent.pptx) / [讲稿与答辩](docs/guides/组员阅读与答辩指南.md)
- [选题改进与课程要求核查](docs/proposal/选题改进与要求核查.md)
- [数据集报告 PDF](reports/dataset/北京租房_数据集报告.pdf) / [Markdown](reports/dataset/数据集报告.md)
- [源码与运行顺序](code/README.md)、[数据说明](data/README.md)、[实验结果索引](artifacts/README.md)
- [目录整理与交付说明](docs/delivery/目录与交付说明.md)

本机完整ZIP位于`output/北京租房项目_完整提交包.zip`，SHA256位于`output/SHA256.txt`。解压后从包内同名项目目录的本README开始。

## 目录分工

```text
P10_bj_rent_hedonic/
  README.md                   项目入口
  THIRD_PARTY_NOTICES.md       来源与许可边界
  code/                       数据处理 建模 评估 报告 展示 核查 打包源码
  data/
    raw/                      原始归档与来源哈希
    geo/                      用户提供的原始地理文件
    processed/                建模表 字段字典 排除记录
  artifacts/                  冻结实验的模型 预测 指标 回归 解释与诊断
  reports/
    introduction/             一页Word介绍
    project/                  中文完整报告与Markdown
    dataset/                  数据集报告与Markdown
    course_paper/             四页双栏PDF LaTeX与论文矢量图
    presentation/             11页PPT 含讲稿备注
    figures/                  完整报告的PDF与PNG图表
  docs/
    proposal/                 改进方案 课程要求摘录
    guides/                   组员阅读与答辩指南
    archive/                  原始方案与数据清单 仅供历史对照
    delivery/                 目录整理记录 交付文件哈希清单
  output/                     当前完整提交ZIP与SHA256
  tmp/                        本机材料 不入包
    archives/                 历史副本与整理前提交包
    builds/                   TeX与PPT构建 独立解压检查
    previews/                 文档与幻灯片预览
    logs/                     运行与编译日志
    scripts/                  制作期间的一次性脚本
    cache/                    图表缓存
```

## 核查与复现

在项目根目录使用Python 3.12。安装依赖后，先检查已有结果；此步骤不训练模型：

```powershell
uv venv --python 3.12 .venv
uv pip install --python .venv/Scripts/python.exe -r code/requirements.lock.txt
.venv/Scripts/python.exe -X utf8 code/validate_project.py
.venv/Scripts/python.exe -X utf8 code/verify_package.py
```

完整重建使用`code/run_project.py`；报告与展示的生成顺序、Windows中文字体、TeX和Node运行条件见[代码说明](code/README.md)。正常分析从已归档原始文件开始，不需要访问失效的Kaggle链接，也不依赖旧深圳项目。目录整理没有重新训练或重画既有报告。

## 结果边界

2023样本观察月租上限8000元，2022为70000元，采集时序和筛选机制未知；58.6%的2023行位于2022出现过的位置代理。评价反映归档样本迁移，不能据此估计全市未来行情。地铁距离基于2020既有网络，统计关联不等于地铁建设的因果收益。数据来源、坐标假设与许可边界见[数据说明](reports/dataset/数据集报告.md)和[第三方说明](THIRD_PARTY_NOTICES.md)。

展示按原课件的10分钟正文加3分钟问答、报告4页双栏制作。提交前填写真实成员、学号与分工，并在课程正式模板发放后适配。
