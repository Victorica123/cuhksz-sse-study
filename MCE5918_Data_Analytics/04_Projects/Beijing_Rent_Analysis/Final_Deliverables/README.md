# 北京租房项目文档

项目正文与展示为以下两份文件：

- 北京租房_详细易读整合报告.docx：12页中文报告，简化重复叙述和脚注，保留分析、图表、模型参数与参考资料。
- 北京租房_课堂展示_含讲稿.pptx：17页，15页主讲和2页技术备份；加入城市建筑背景，删除可见的来源下标与文件索引页，讲稿保留在演讲备注中。

另附`北京租房_主讲组员使用说明.docx`：4页，面向上台主讲的组员，用日常语言解释项目思路、术语和关键数字，对照17页PPT说明讲述重点，并附十分钟分工建议与常见问答。内容源稿与生成脚本为`source/presenter_guide.md`、`source/build_presenter_guide.cjs`。

图表与图标采用蓝、绿、橙配色，XGBoost用橙色突出，区位图用蓝绿色阶。两份文档均已渲染检查，PPT文件结构校验通过。原始数据及核心结果不变。先前的PDF、独立讲稿和ZIP等附加文件存入历史版本/上一版附加文件，不再作为当前交付。

编辑源稿和脚本保留在source，图表与背景保留在assets。source/color_figures.py与source/refine_maps.py生成彩色图表，source/theme_backgrounds.cjs生成背景，再运行source/build_refined.cjs，仅生成上述Word和PPT。内部渲染预览位于工作区tmp/beijing-project/report-color和ppt-color。

2026年11月3日报告使用Humanizer-zh中文润色技能修订，保留标题、表格数据、公式、引用和彩色图表，修改重复和生硬表达。技能仓库：https://github.com/op7418/Humanizer-zh ，核对时约21.8k stars；本机已安装。`source/build_refined.cjs --report-only`可仅生成报告。最新内部预览位于`tmp/beijing-project/report-humanizer-zh-20261103`。

2026年11月10日按组员反馈修订报告：第5.2节补充面积、中心距离和地铁距离的合并回归系数、区间及统一换算方法；图7展示全部11项输入并标注数值；第4.3节加入六组Ridge alpha的2022年空间验证过程、结果与保留主实验alpha=10的理由。数据清洗与原始样本价格说明保持原样。本次仅更新报告，PPT与主讲说明文件保持原版本。报告共12页，已逐页检查，预览位于`tmp/beijing-project/report-member-revision-20261110`。

补充验证脚本为`source/ridge_alpha_sensitivity.py`，逐折与汇总结果存于`source/alpha_sensitivity/`；2026年11月10日重新执行，通过alpha=10对照原验证结果检查，最大差约1.1e-14。三项系数的例子由`source/three_factor_examples.json`记录。重新生成报告使用`source/build_refined.cjs --report-only`，图7由`source/color_figures.py`读取更新后的绘图段生成。

另附`北京租房_详细易读整合报告_修改标注版.docx`供组内核对：以11月10日修订前版本为对照，26处新增或改写内容标黄，12条原生Word批注说明修改原因与数字含义。标注版正文、图片与正式版一致，正式版及原三文件压缩包未改动。生成脚本为`source/annotate_report.py`，结构校验通过；12页渲染预览位于`tmp/beijing-project/report-annotated-final-20261110`。

标注版再次检查可读性后，将整段亮黄改为段首及关键结果的淡黄提示；alpha表重点标出1和10两行。12条批注保留，缩短较长说明，并补充ln、exp、β、Δ与log-MAE的含义。正式报告、模型数据及三文件压缩包不变。仍为12页；结构校验通过，正文逐字及8幅图片与正式版一致，重新渲染核对全部发生变化的页面，预览位于`tmp/beijing-project/report-readable-review-20261110`。

按用户最终偏好，修改标注版恢复整段标记，保留FFF2CC淡黄色。新增表格全文标出，已有表格只标改动内容；12条批注保留。正文与正式版一致，仍为12页，结构校验通过。此偏好取代上一条段首重点标注方案。最新预览：`tmp/beijing-project/report-full-paragraph-20261110`。

按组员要求单独导出面积、中心距离、地铁距离三张图，位于`三因素独立图/`，各含3000×1800、300dpi的PNG和同名SVG。使用原五种OLS回归规格及95%空间聚类系数区间换算，不重新拟合。面积比较60→66㎡，中心比较10→11公里，地铁沿用0.5公里相对1.5公里；三图的具体变化设定不同，不能把百分比直接当作统一的重要性排名。生成脚本`source/export_factor_figures.py`，逐项数据`source/three_factor_figure_values.csv`，元数据`source/three_factor_figure_manifest.json`；`北京租房_三因素独立图.zip`仅含三张PNG。本次不改动既有文档。

三因素改为直观曲线展示，输出位于`三因素直观曲线图/`，单独打包`北京租房_三因素直观曲线图.zip`（仅三张高清PNG）。横轴用面积/实际距离，纵轴为示例每平方米月租，参考单价明确设为100元，不当作实际房源报价。沿用合并OLS系数与原ln/ln(1+d)变换；其他因素保持不变；浅色带为固定参考价格时的95%空间聚类系数区间换算，不是单套房源预测区间。面积40–120㎡、中心5–30公里、地铁0.2–3公里均在观测范围内。图中标出常用位置的数值，图表尺寸统一为3000×1920、300dpi。脚本`source/export_intuitive_factor_curves.py`，曲线数据`source/intuitive_curve_values.csv`、元数据`source/intuitive_curve_manifest.json`；旧关系图保留用于历史对照，报告与模型均未改动。

三张直观曲线图进一步优化名称：纵轴统一为“每平方米月租（元/㎡/月）”，点位分两行写明面积或距离及“每㎡每月多少钱”；距离横轴用“房源离市中心/最近地铁站多远”表述。副标题用对比示例交代100元参考值，图注简化为说明性文字。原回归系数、曲线数据、区间和显示范围均不变；PNG、SVG与三图压缩包已同步更新并目视检查。

英文版三张曲线图已输出至`三因素直观曲线图_英文版/`，压缩包`Beijing_Rent_Three_Factor_Curves_EN.zip`仅含三张PNG；另有同名SVG。标题、坐标、点位标签与图注全部使用英文，纵轴为Monthly rent per m² (CNY)。执行`source/export_intuitive_factor_curves.py --english`可重建，曲线CSV与中文版逐字节一致，中文图及原文档保持不变。英文图已检查文字边界与排版。

按要求新增英文总月租版本，位于`三因素总租金图_英文版/`，压缩包`Beijing_Rent_Total_Monthly_Rent_EN.zip`仅含三张PNG。纵轴为Total monthly rent (CNY/month)，以60㎡、6000元/月为明确的参考情景。面积图按6000×(面积/60)^(1+面积系数)换算，因此面积增加时总月租增加；两张距离图固定面积60㎡，沿用原距离系数。只计算5–6个选定情景点，用直线辅助连接，并保留逐点95%空间聚类系数区间换算的误差线；无平滑拟合、随机噪声或模型重训。三图纵轴同为4000–10000元/月。脚本`source/export_total_rent_scenarios.py`，数据`source/total_rent_scenario_values_en.csv`、元数据`source/total_rent_scenario_manifest_en.json`。已核对总租金=面积×单价、参考点6000元及66㎡约6377.54元等算式，完成图片与压缩包检查。此前的单价图和文档不变。

2026年11月30日重点优化演讲稿与主讲说明文件，原版本已备份至`历史版本/讲稿与说明优化前_20261130/`。重写17页逐页口语化讲稿（`source/speaker_notes_base.md`，正文15页约2,475字、匹配9.5–10分钟节奏，并删除原失效的第18页备份稿），移除`source/build_refined.cjs`中过期的局部讲稿覆盖并重编`北京租房_课堂展示_含讲稿.pptx`（17页画面与数据保持不变，演讲者备注已全部同步）；新增独立可打印排练稿`北京租房_PPT逐页演讲稿.docx`（生成脚本`source/build_speaker_script.cjs`），附分段分工表、每页动作/节奏提示与数字加粗锚点；全面升级`source/presenter_guide.md`及排版脚本`source/build_presenter_guide.cjs`，重新生成`北京租房_主讲组员使用说明.docx`，补齐11月10日报告增补的三因素系数换算、Ridge alpha敏感性验证、11项特征重要性、7条避坑对照表、17页导航表、12题高频/进阶答辩Q&A及文件夹资料地图。正式研究报告与原始数据结果未改动。
