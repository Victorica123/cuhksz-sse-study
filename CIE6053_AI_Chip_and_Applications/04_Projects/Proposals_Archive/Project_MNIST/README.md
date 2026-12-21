# CIE6053：MNIST模型轻量化与STM32部署对比

这是基于本课程课件、Lab2、Lab3和Final Project Guideline重新策划的项目，适合3至4人小组。日期：2026-11-10。

## 先读什么

- [4页项目方案PDF](./output/pdf/CIE6053_MNIST_Project_Proposal.pdf)：题目、实验、分工、结果格式。
- [可编辑方案](./CIE6053_Project_Proposal.md)：修改此文件后可重新生成PDF与HTML。
- [连续阅读HTML](./output/html/CIE6053_MNIST_Project_Proposal.html)。
- [单页结果摘要模板](./output/pdf/CIE6053_MNIST_Result_Template.pdf)：实验完成后填写。

## 工作范围

以Lab3的全连接网络为基础，比较隐藏层128/32与FP32/静态INT8的四种组合。训练两种模型，沿用Lab2的STM32F407部署流程，完成准确率、大小、内存与推理时间对照。覆盖Neural Networks、Quantization、Edge Computing。

当前交付是完整项目策划与结果模板。网络参数量和MAC次数已通过公式核算；模型训练、量化转换和板端性能尚未执行。正文中“待测”字段用于后续实际填写。

## 修改与生成

在本目录运行 `python scripts/build_documents.py`，生成4页方案、HTML以及单页结果模板。依赖ReportLab，字体使用当前Windows的微软雅黑。生成器逐页排版，检查正文是否超出一页，并校验理论参数和MAC数字。

方案第2节已固定数据划分、训练设置、校准样本、计时口径和模型选择标准；第3节明确A/B/C交接内容，并给出四人组安排。最终结果保留原始日志；主摘要只放四行结果表及三条解释。

## 文档样式与语言修订

2026-11-10按文档技能调整为课程项目报告样式：黑色标题、深蓝表头、浅灰表格边框，正文11磅，统一段落间距与数值对齐。主文按项目目标、实验设置、成员交接、评价与交付组织；流程图与分工表同步简化。结果摘要保留单页填写格式。PDF主文4页、摘要1页，均已渲染并逐页检查；Markdown与HTML同步更新。
