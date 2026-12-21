# MCE5918 Assignment

按老师 starter code 的三个类完成了 user-user 和 item-item cosine CF；没有额外加入模型、邻居截断或归一化评分。

## 提交文件

最终打包文件：[226010036_assignment.zip](submission/226010036_assignment.zip)。内层文件夹中只有三份要求的文件：

- `inline_submission.pdf`：3 页，包含 notebook 的全部代码单元、运行输出和图。
- `code_submission.zip`：三个实现文件、已运行的 notebook、`requirements.txt`。
- `226010036_report.pdf`：3 页，按老师模板的 Part 1–4 完成。

姓名和学号沿用本地已完成的 6002 作业：Luo Xi，226010036。原始 `assignment.pdf`、`report.pdf` 和 `Data.zip` 保留。

## 运行结果

- 数据矩阵：9985 × 563；Alex 是下标 499；仅在 0–99 中推荐。
- User-user 最高分：908.480053；Item-item 最高分：31.364702。
- 两种 Top-5 重合 4 个；题目要求的 >900、>31 均通过。
- Notebook 7 个代码单元全部执行并保存输出；小矩阵的完整余弦矩阵、Alex 行计算方式与零向量处理已核对。
- 数据文件中 Alex 前 100 项原本已经全为 0，无法拿它们当真实标签计算 precision/recall。报告未虚构准确率。

## 复现

`student/` 是可以直接打开的作业目录，`student/data/` 是从老师 Data.zip 提取的数据。

```powershell
cd 'E:\CUHKSZ Term1\5918\Assignment\student'
python -m pip install -r requirements.txt
```

然后在 Jupyter 或 VS Code 打开 `TVShowsRecommendation.ipynb`，选择该 Python 环境并运行全部单元。HTML 导出版 `TVShowsRecommendation.html` 可直接查看完整输出。

本机额外准备了 `.venv`，`make_notebook.py` 可重新执行并保存 notebook；`build_submission.py` 可从已执行的 notebook 重新导出 PDF、生成报告和打包。两份脚本在作业目录，未塞进提交代码。
