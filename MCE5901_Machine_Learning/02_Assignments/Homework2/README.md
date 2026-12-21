# MCE5901 Homework 2

两份主要文件：

- `Homework2_Solutions.pdf`：7 页英文解答，含第 1-3 题和可选第 4 题。
- `Homework2.ipynb`：第 2、3 题合并后的完整代码，已执行并保留输出和图表。

题目要求上传 PDF 和一个 Notebook；提交时使用上面两份文件。`Homework2_Submission.zip` 只是这两份文件的打包副本。

`Homework2_Solutions.md` 是可编辑的文字版本，`figures` 中是原始图表，CSV/JSON 文件记录实际运行结果。原始 PDF、两个 CSV 和两个模板仍保留在上一层 `5901` 文件夹。

## 运行

用 VS Code 或 Jupyter 打开 `Homework2.ipynb`，从头运行全部单元。两个数据 CSV 可以放在 Notebook 同一目录，也可以放在上一层目录。

本次使用 Python 3.12.14。所需的四个主要库记录在 `requirements.txt`；`requirements-lock.txt` 记录本地完整环境。已经准备好的解释器是 `.venv\Scripts\python.exe`。

## 本次结果

- Auto 数据：392 条有效记录；10 折 CV 选择 7 阶，MSE 为 20.6414。
- 20 阶 Ridge：5 折 CV 选择 alpha = 1e-6，MSE 为 23.6629。
- 调制分类：1,500 个训练块、500 个测试块；准确率 72.6%，宏平均 F1 为 0.7330。

Ridge 使用文字要求的 20 阶，修正了模板中 `d = 15` 的不一致。标准化在交叉验证的 Pipeline 内完成。第 3 题按完整信号块划分，SNR 不参与分类器输入。两种回归搜索使用原模板不同的折数，因此没有把两者的 CV MSE 当作直接的优劣比较。

`_work` 保存生成脚本和检查用的中间文件，不属于提交内容。没有向 Blackboard 上传或提交任何文件。
