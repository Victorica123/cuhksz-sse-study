# PPT 逐页讲解说明与中英翻译手册

MCE 5901 第 8 组 · 配套演示文稿：MCE5901_Presentation.pptx（共 12 页 · 10:00 接力）

适用对象：全组 4 位成员排练与熟悉上下文（重点标注罗熙（D）开场 Slides 1–2 与收尾 Slides 10–12）

## 一、全套 12 页节奏与讲者总览

| 页码 | 时间 | 讲者 | 英文标题 | 中文主题与核心任务 |

| --- | --- | --- | --- | --- |

| 1 | 0:00–0:30 | 罗熙(D) | Title & Four Headline Numbers | 封面开场：点出课题、4 项核心数据与 −40% 亮点 |

| 2 | 0:30–1:20 | 罗熙(D) | Research Question, Literature & Workflow | 研究问题、DetNet/OAMP-Net/MMNet 脉络、4 人接力分工 |

| 3 | 1:20–2:25 | 谢宇翔(A) | System Model & Test-Only Mismatches | 4×4 Gray 4-QAM 信号模型、功率归一化与 E2/E3 失配定义 |

| 4 | 2:25–3:20 | 谢宇翔(A) | Channel-Disjoint Dataset & Verification | 97,500 样本按 channel_id 隔离划分与三道审计闸门 |

| 5 | 3:20–4:20 | 赵星润(B) | Conventional Detectors: Interface & Formulas | 共享输入接口与 ZF / MMSE / 穷举 ML 公式及复杂度 |

| 6 | 4:20–5:20 | 赵星润(B) | Baseline Verification & E1–E3 Results | 680,000 比特零差异交叉核验与传统基线敏感度展示 |

| 7 | 5:20–6:15 | 郑与时(C) | M1: Eight Physics-Unfolded Layers, 24 Params | M1 实数展开、Gram 矩阵预处理与 8 层 3 标量结构 |

| 8 | 6:15–7:00 | 郑与时(C) | M2: Plain MLP Control & Structural Comparison | M2 普通 MLP 结构与 M1 参数/FLOPs/物理先验对照 |

| 9 | 7:00–7:50 | 郑与时(C) | Three-Seed Training & 6-Checkpoint Replay | 3 种子训练曲线对比（M1 收敛 vs M2 过拟合）与重放核验 |

| 10 | 7:50–8:45 | 罗熙(D) | M1 Leads Under CSI Error, Trails at High ρ | 三联总览图统一总结 E1 / E2 / E3 全部精度结果 |

| 11 | 8:45–9:25 | 罗熙(D) | Accuracy, Latency & Computational Cost | 一页收拢耗时、复杂度、精度总表与 4×4→8×8 搜索规模 |

| 12 | 9:25–10:00 | 罗熙(D) | Practical Detector Selection & Next Steps | 按信道条件的工程选型表、后续计划与 Q&A 转场 |

## 二、高频专业术语中英速查

| 英文术语 / 符号 | 中文含义与口语提示 |

| --- | --- |

| MIMO (4×4 4-QAM) | 多输入多输出系统：4 根发射天线、4 根接收天线，每路发送 1 个 4-QAM 符号（2 比特），单次共传 8 比特 |

| Gray Mapping | 格雷映射：星座图上相邻两点仅相差 1 个比特，可降低单步判错引起的比特错误 |

| CSI / Imperfect CSI (Ĥ = H + E) | 信道状态信息 / 非理想信道估计：接收端拿到的估计信道 Ĥ 在真实信道 H 上叠加了误差 E |

| Kronecker Spatial Correlation (ρ) | 克罗内克空间相关性：天线间距近导致信道矩阵列相关，ρ 读作 “row”，ρ = 0.9 表示强相关 |

| ZF / MMSE / Exhaustive ML | 迫零检测（零强迫）/ 最小均方误差检测 / 穷举最大似然检测（4×4 下搜遍全部 256 个候选向量） |

| Physics-Unfolded Network (M1) | 物理展开网络：把迭代梯度下降展开为 8 层网络，每层只学 λt、αt、βt 3 个标量（共 24 参数） |

| Plain MLP Control (M2) | 普通多层感知机对照模型：无物理结构先验，110,472 参数，用于验证“物理结构先验”的价值 |

| BER / Relative Drop vs pp | 误码率；例如 9.80% 降到 5.85% 既是“相对降幅约 40%”，也是“绝对下降 3.95 个百分点（pp）” |

| FLOPs / CPU Batch-256 Latency | 单样本名义浮点运算量 / 同一 CPU 下批大小 256 测得的平均单样本推理耗时（微秒 µs） |

<!-- pagebreak -->

## 三、逐页页面翻译、讲解说明与双语讲稿（Slide 1 – Slide 12）

### Slide 1 · 罗熙 · Member D（你） · 0:00–0:30（约 30 秒）

**英文标题**：Lightweight Unfolded MIMO Signal Detection Under Imperfect Channel Information  ｜  **中文标题**：非理想信道信息下的轻量级物理展开 MIMO 信号检测

**【页面内容中文翻译】**

- **顶部标识**：MCE 5901 期末项目 · 第 8 组（MCE 5901 FINAL PROJECT · GROUP 8）

- **主副标题**：非理想信道信息下的轻量级物理展开 MIMO 信号检测；基于共享 4×4 4-QAM 基准的五种检测器对比。

- **作者与单位**：Yuxiang Xie（谢宇翔）· Xingrun Zhao（赵星润）· Yushi Zheng（郑与时）· Xi Luo（罗熙）；香港中文大学（深圳）理工学院（SSE, CUHK-Shenzhen）。

- **底部四项关键指标**：97,500 个样本（Samples）｜ 17 种测试条件（Regimes）｜ 5 种检测器（Detectors）｜ 10% CSI 误差下误码率相对降低 40%（−40% BER at 10% CSI error）。

**【讲解说明与注意事项】**

- **核心任务**：30 秒内用“问题一句话 + 四个硬数字”立刻抓住听众注意力，不需要展开细节。

- **讲法节奏**：先打招呼报组号，再用一句话说清研究对象（从 4 路叠加信号中恢复 8 个比特），最后目光扫过底部 4 个大数字，读完“−40%”后停顿半秒翻页。

- **准确性提醒**：这里的“−40%”是指 **M1 相对 MMSE 的相对降幅**（5.85% vs 9.80%，绝对差 3.95 个百分点），口头务必带上“relative to MMSE”。

**【配套英文讲稿（Spoken English）】**

Good morning. We’re Group 8. We studied how a MIMO receiver recovers eight bits from four overlapping signal streams. Our benchmark covers 97,500 samples, 17 test conditions and five detectors. One result stands out: when the channel estimate has ten percent error variance, our unfolded detector cuts BER by about 40% relative to MMSE.

**【配套中文对照】**

大家好，我们是第 8 组。我们研究 MIMO 接收机怎样从四路叠加的信号中恢复 8 个比特。这个基准包含 97,500 个样本和 17 种测试条件，共比较五种检测器。其中最突出的结果是：当信道估计误差方差为 10% 时，我们的展开式检测器将误码率比 MMSE 相对降低了约 40%。

<!-- pagebreak -->

### Slide 2 · 罗熙 · Member D（你） · 0:30–1:20（约 50 秒）

**英文标题**：Research Question, Literature and Team Workflow  ｜  **中文标题**：研究问题、文献脉络与团队分工接力

**【页面内容中文翻译】**

- **左上·为什么检测很难（Why detection is difficult）**：4 路叠加信号每次承载 8 比特；信道估计误差会通过线性求解被放大；穷举 ML 搜索量随天线数指数增长。

- **左中·核心研究问题（深蓝强调块）**：只用 24 个参数，能否在非理想 CSI 下击败 MMSE，同时达到穷举 ML 约 20 倍的 CPU 速度？

- **右上·文献脉络（Research context）**：DetNet（2019）— 展开投影梯度迭代；OAMP-Net（2020）— 在 CSI 失配下学习少量更新标量；MMNet（2020）— 适配空间相关信道。

- **下方·四人分工流水线（Team workflow）**：A 谢宇翔（数据与审计：97,500 样本、按信道隔离划分）→ B 赵星润（传统基线：ZF/MMSE/ML、逐比特零差异核验）→ C 郑与时（学习模型：M1 与 M2、3 种子训练、6 检查点重放）→ D 罗熙（集成对比：17 种测试条件对齐、Batch-256 CPU 计时）。

**【讲解说明与注意事项】**

- **核心任务**：承上启下，回答“为什么要做这个项目”“借鉴了哪些经典论文”以及“我们四个人各自负责什么”。

- **讲法节奏**：左列用两句交代线性法怕 CSI 误差、ML 怕复杂度；右列一句话串起三篇文献；核心问题重读 **24 parameters** 和 **20 times**；最后顺着底部 A→B→C→D 箭头依次点名分工，并自然交棒给谢宇翔（A）。

- **交棒词（D → 谢宇翔，1:20）**：Yuxiang, please show us how you built and verified the shared benchmark.（接下来请谢宇翔介绍共用基准是怎样构建和校验的。）

**【配套英文讲稿（Spoken English）】**

Linear detectors are fast, and channel-estimation errors can carry through the solve. Exhaustive maximum likelihood is accurate, with a search that grows exponentially. DetNet inspired our unfolded gradient steps. OAMP-Net showed how to learn a few update scalars, and MMNet motivated our correlation test. We asked whether 24 parameters could beat MMSE under imperfect CSI at about 20 times the CPU speed of exhaustive ML. Yuxiang built and audited the dataset. Xingrun verified the conventional baselines. Yushi trained both learned models. I aligned the test conditions and measured runtime. Yuxiang, please show us how you built and verified the shared benchmark.

**【配套中文对照】**

线性检测器速度快，但求解时可能把信道估计误差放大；穷举最大似然法准确率高，但搜索规模随天线数呈指数增长。DetNet 启发我们展开梯度迭代，OAMP-Net 展示了如何只学习少量更新标量，MMNet 启发我们检验空间相关性。因此我们提出核心问题：只用 24 个参数，能否在 CSI 不准时取得比 MMSE 更低的误码率，同时达到穷举 ML 约 20 倍的 CPU 速度？分工上，谢宇翔构建并审计数据集，赵星润验证传统基线，郑与时训练两种学习模型，我负责对齐测试条件并统一测量耗时。接下来请谢宇翔介绍共用基准是如何构建和校验的。

<!-- pagebreak -->

### Slide 3 · 谢宇翔 · Member A · 1:20–2:25（约 65 秒）

**英文标题**：System Model and Test-Only Channel Mismatches  ｜  **中文标题**：系统模型与仅限测试集的信道失配设置

**【页面内容中文翻译】**

- **顶部四步流程**：① 生成比特与 4-QAM 映射 → ② 生成信道矩阵 → ③ 叠加噪声与失配 → ④ 校验后导出。

- **左列·信号与功率模型**：无编码 4×4 链路，每向量 4 个符号、8 比特；观测方程 y = Hx + n；符号能量 Es = 1，比特能量 Eb = 0.5；噪声功率 N0 = 1/(2γ)（γ 为线性单比特信噪比）；符号映射公式 xk = [(1 − 2b2k−1) + j(1 − 2b2k)] / √2，格雷相邻点仅差 1 比特。

- **左下方·格雷 4-QAM 星座图**：实轴（Re）与虚轴（Im）坐标均为 ±1/√2；四象限依次对应比特对 00（第一象限）、10（第二象限）、11（第三象限）、01（第四象限）。

- **右列·两种仅限测试集的失配**：E2 非理想 CSI：Ĥ = H + E，Eij ~ CN(0, σe²)，σe² ∈ {0, 0.01, 0.05, 0.10}；E3 克罗内克空间相关：H = R¹/² Hw R¹/²（Hw 为独立同分布瑞利信道），[R]a,b = ρ^|a−b|，ρ ∈ {0, 0.3, 0.6, 0.9}。

- **右下高亮说明**：两种失配均仅出现在测试集，均固定在 10 dB 下单因素扫描；训练集和验证集只使用干净独立信道。

**【讲解说明与注意事项】**

- **核心任务**：让评委一眼看懂物理模型没有漏洞，特别是“训练只用干净信道，E2/E3 属于未见过的分布外测试”。

- **讲法节奏**：顺着顶部 1→2→3→4 流程图起头；指着左下星座图强调“相邻点只差 1 比特（Gray 映射）”；然后明确区分 E2 与 E3：物理观测 y 永远经过真实信道 H，E2 是把带噪估计 Ĥ 给检测器，E3 是信道本身相关但 CSI 准确。

- **常见易错点**：不要把 E3 说成“也有 CSI 误差”——E3 的 CSI 是准确的（σe² = 0），只变相关性 ρ。

**【配套英文讲稿（Spoken English）】**

Start with the four-stage flow. We generate eight bits per vector and map each pair to a Gray 4-QAM symbol. Point out that adjacent constellation points differ by one bit. Normalizing symbol energy to one gives bit energy one half, so the noise power per complex receive antenna is one over twice the linear per-bit SNR. The observation always uses the true channel. For E2 we hand the detector a perturbed estimate. For E3 we apply the same Kronecker covariance on the transmit and receive sides and keep CSI accurate. Both sweeps use ten dB. The training and validation sets use only clean independent channels.

**【配套中文对照】**

我们先看顶部的四步流程。每个样本生成 8 个比特，每 2 比特映射为一个格雷 4-QAM 符号，可以看到左下角星座图中相邻点仅差 1 个比特。将符号能量归一化为 1 后，单比特能量为 0.5，因此每根复接收天线上的噪声功率为 1/(2γ)。接收观测 y 始终经过真实信道 H。在 E2 中，我们把叠加误差后的估计信道 Ĥ 交给检测器；在 E3 中，我们在收发两端施加相同的克罗内克相关矩阵，同时保持 CSI 准确。两组失配扫描均固定在 10 dB，而训练集和验证集只使用干净的独立信道。

<!-- pagebreak -->

### Slide 4 · 谢宇翔 · Member A · 2:25–3:20（约 55 秒）

**英文标题**：Channel-Disjoint Dataset and Verification  ｜  **中文标题**：按信道隔离的数据集划分与三道核验闸门

**【页面内容中文翻译】**

- **左表·97,500 样本划分（主种子 20261130）**：训练集（Clean i.i.d. 0–20 dB，1,000 信道，10,000 样本）；验证集（Clean i.i.d. 0–20 dB，250 信道，2,500 样本）；测试 E1（Clean CSI 11 种条件，1,100 信道，55,000 样本）；测试 E2（CSI 误差 3 种条件，300 信道，15,000 样本）；测试 E3（空间相关 3 种条件，300 信道，15,000 样本）；总计 2,950 个互不重叠信道、97,500 个样本。

- **右列·三道核验闸门（Three verification gates）**：① 零信道泄漏：各划分间 channel_id 严格互斥；② 信号与方差审计：归一化信号重构残差 ‖y − Hx − n‖ / scale ≤ 1.39 × 10⁻⁷，噪声与 CSI 误差实测方差偏差均在 ±1.2% 以内；③ 统一交接：向下游赵星润（B）、郑与时（C）和罗熙（D）提供相同测试分片与独立参考校验器。

- **底部说明**：共 85,000 个测试向量，每种测试条件严格包含 5,000 个向量、40,000 个比特。

**【讲解说明与注意事项】**

- **核心任务**：证明我们的实验基座“无数据泄漏、数值准确、全员共用同一套数据”。

- **讲法节奏**：左表只需点出总量（2,950 信道、97,500 样本，其中 85,000 测试样本、每条件 40,000 比特），不必逐行念；重点落在右侧 1→2→3 三道核验闸门，最后顺畅交棒给赵星润（B）。

- **交棒词（谢宇翔 → 赵星润，3:20）**：With those inputs verified, Xingrun will walk us through the three conventional detectors.（输入数据已经校验完毕，接下来请赵星润介绍三种传统检测器。）

**【配套英文讲稿（Spoken English）】**

We generated 2,950 channel realizations and 97,500 samples using master seed 20261130. Eleven clean cases and three cases for each mismatch account for 85,000 test vectors. There are 40,000 bits per condition. The first gate matches channel IDs across splits to catch leakage from repeated channel draws. The second checks reconstruction of the received signal and whether the empirical noise and CSI error variances agree with their target values. At the third gate, we share the same shards and a separately implemented checker with the downstream team. With those inputs verified, Xingrun will walk us through the three conventional detectors.

**【配套中文对照】**

我们用主随机种子 20261130 生成了 2,950 个信道实例、共 97,500 个样本。测试集包含 11 种干净条件以及两组失配各 3 种条件，共 85,000 个测试向量，每种条件都有 40,000 比特。第一道闸门核对各划分间的 channel_id，杜绝同一信道反复出现导致的泄漏；第二道闸门核验接收信号重构残差以及噪声、CSI 误差的实测方差是否与目标值一致；第三道闸门将统一分片和独立实现的校验程序交付给下游成员。输入数据已经校验完毕，接下来请赵星润介绍三种传统检测器。

<!-- pagebreak -->

### Slide 5 · 赵星润 · Member B · 3:20–4:20（约 60 秒）

**英文标题**：Conventional Detectors: Shared Interface and Formulas  ｜  **中文标题**：传统检测器：共享接口与核心公式

**【页面内容中文翻译】**

- **顶部四步流程**：① 读取共享输入 (y, Ĥ, N0) → ② 均衡或搜索估计符号 → ③ 硬判决符号位解映射（Hard sign demap）→ ④ 与谢宇翔（A）的参考实现核对。

- **中间三行对比表（同一接收机接口，三种符号估计方式）**：

  - **ZF（迫零）**：x̂ = (ĤᴴĤ)⁻¹Ĥᴴy ｜ 918 FLOPs ｜ 直接求伪逆消除流间干扰。

  - **MMSE（最小均方误差）**：x̂ = (ĤᴴĤ + N0 I4)⁻¹Ĥᴴy ｜ 922 FLOPs ｜ 加入噪声功率正则项，抑制病态信道下的噪声放大。

  - **ML（穷举最大似然）**：x̂ = arg min (c ∈ Ω⁴) ‖y − Ĥc‖₂² ｜ 36,608 FLOPs ｜ 遍历全部 4-QAM 候选向量（字母表 Ω）。

- **底部重点框**：穷举 ML 具有最低实测 BER，但扩展代价极高；候选数为 4^(Nt)，4×4 时为 256，扩展到 8×8 时飙升至 65,536。

**【讲解说明与注意事项】**

- **核心任务**：清楚呈现赵星润（B）实现了什么、三种经典方法数学上差在哪、以及为什么计算量差距巨大。

- **讲法节奏**：先顺着顶部流程图强调“所有方法读同样的 (y, Ĥ, N0)，最后统一取实部和虚部符号恢复 8 比特”；再逐行讲 ZF → MMSE（多了 N0 I4 正则项）→ ML（搜遍 256 个点）；最后点出 918/922 vs 36,608 FLOPs 与 256 → 65,536 的指数爆炸。

- **表达提醒**：强调“65,536”是理论候选数对比，不要说成“我们在 8×8 上跑了实验”。

**【配套英文讲稿（Spoken English）】**

We load the same received vector, channel estimate and noise power for all three baselines. ZF cancels inter-stream interference with a pseudoinverse. MMSE adds noise-power regularization, which limits amplification when the channel is poorly conditioned. ML checks every feasible 4-QAM vector and selects the one with the smallest squared residual. After this step, all three methods take the signs of the real and imaginary coordinates to recover the original eight bits. The linear methods cost about nine hundred nominal FLOPs per sample. Exhaustive ML costs over thirty-six thousand at four by four, and doubling the transmit count raises the candidate set from 256 to 65,536. Next, let’s check these implementations against Yuxiang’s reference.

**【配套中文对照】**

三种传统基线都读取相同的接收向量 y、估计信道 Ĥ 和噪声功率 N0。ZF 用伪逆消除流间干扰；MMSE 在求逆前加入噪声功率正则项，从而在信道病态时抑制噪声放大；ML 则遍历每一个合法的 4-QAM 向量，选出残差平方最小的一个。估计出符号后，三种方法都统一取实部和虚部的符号来恢复 8 个比特。两种线性方法的单样本名义计算量都在 900 多 FLOPs 左右，而穷举 ML 在 4×4 下就要超过 3.6 万 FLOPs；若发射天线数翻倍到 8 根，候选数就会从 256 暴涨到 65,536。下面我们看这三种实现与谢宇翔参考结果的核验及表现。

<!-- pagebreak -->

### Slide 6 · 赵星润 · Member B · 4:20–5:20（约 60 秒）

**英文标题**：Baseline Verification and Performance Across E1–E3  ｜  **中文标题**：传统基线交叉核验与 E1–E3 表现

**【页面内容中文翻译】**

- **左侧图表（E1 干净信道 SNR 扫描）**：横轴 Eb/N0（0–20 dB），纵轴对数刻度 BER。随信噪比升高，ZF、MMSE、ML 误码率均单调下降；ML 在 10 dB 及以上未观测到错误（对数轴上省略零值点）。

- **右侧图表（10 dB 下三种典型条件柱状对比）**：分别对比 Clean 10 dB、E2 10% CSI 误差、E3 强相关 ρ = 0.9 下的 ZF / MMSE / ML 误码率。

- **底部核验与结论高亮框**：与谢宇翔（Yuxiang Xie）独立交叉核验 **0 比特差异**（覆盖全部 17 种条件、85,000 个向量、每种检测器 680,000 比特）；10% CSI 误差下 MMSE 的 BER 暴涨 12.5 倍，ZF 达到 13.99%，在 ρ = 0.9 时 ZF 更达到 27.97%。

**【讲解说明与注意事项】**

- **核心任务**：用“零差异核验”确立基线可信度，同时用右侧柱状图直观引出“为什么传统线性方法在 CSI 误差下不够用”，为郑与时（C）的学习模型铺路。

- **讲法节奏**：先亮出“680,000 比特零差异”的硬核背书；再看左图（干净信道都很正常）→ 转到右图（一旦加入 10% CSI 误差，MMSE 恶化 12.5 倍），自然过渡到“这正是我们需要轻量学习检测器的动机”，然后交棒给郑与时（C）。

- **交棒词（赵星润 → 郑与时，5:20）**：Those baselines give us a reference point. Yushi will now explain the two learned detectors.（有了这三种基线作参照，接下来请郑与时介绍两种学习型检测器。）

**【配套英文讲稿（Spoken English）】**

We independently cross-checked the decisions against Yuxiang Xie over all 17 conditions, or 680,000 bits for each detector, with zero discrepancies. On the left, increasing clean SNR helps all three methods. ML has zero observed errors from ten dB onward, so those values are omitted on the log scale. On the right, all three sets of bars use ten dB. At ten percent CSI error, MMSE’s BER rises twelve and a half times relative to clean CSI. ZF reaches thirteen point nine nine percent there and twenty-seven point nine seven percent under strong correlation. That sensitivity motivates our small learned detector. Those baselines give us a reference point. Yushi will now explain the two learned detectors.

**【配套中文对照】**

我们将三种基线的判决结果与谢宇翔做了独立交叉核验，覆盖全部 17 种条件、每种检测器 680,000 比特，结果均为零比特差异。看左图，干净信道下提高信噪比能明显降低三者误码率，ML 从 10 dB 起没有观测到错误，因此在对数纵轴上省略了零值点。看右图，三组柱子都在 10 dB 下对比：当 CSI 误差达到 10% 时，MMSE 的误码率比干净信道暴涨了 12.5 倍；ZF 在此达到 13.99%，在强相关 ρ = 0.9 下更升至 27.97%。这种对失配的敏感性正是我们设计轻量级学习检测器的动因。有了这三种基线作参照，接下来请郑与时介绍两种学习型检测器。

<!-- pagebreak -->

### Slide 7 · 郑与时 · Member C · 5:20–6:15（约 55 秒）

**英文标题**：M1: Eight Physics-Unfolded Layers, 24 Parameters  ｜  **中文标题**：M1：八层物理展开网络（仅 24 个可学习参数）

**【页面内容中文翻译】**

- **顶部实数等价表示**：将复接收向量展成 8 维实向量 r = [Re(y); Im(y)] ∈ R⁸，估计信道写成 8×8 实矩阵 A，预先一次性计算 Gram 矩阵 G = AᵀA 与匹配滤波 b = Aᵀr。

- **中间结构框图（重复第 1 到第 8 层）**：从零向量 x0 = 0 出发，每层结合 (G, b, N0) 依次完成三步：① 阻尼（Damp，参数 λt）→ ② 梯度更新（Gradient update，参数 αt）→ ③ 有界 tanh 投影（Bounded tanh projection，参数 βt）；第 8 层输出取符号 sign(x8) 恢复比特。

- **底部单层公式（t = 1, …, 8，缩放基准 s = max(‖G‖F, 10⁻⁶)）**：

  - qt = softplus(λt) · N0（样本自适应噪声阻尼）

  - gt = b − G xt−1 − qt xt−1（带阻尼梯度方向）

  - zt = xt−1 + [2σ(αt) / (s + qt)] · gt（按 Gram 范数归一化的梯度步长更新）

  - xt = tanh(softplus(βt) · zt) / √2（平滑压向 ±1/√2 星座电平的有界投影）

- **最底一句话总结**：每层 3 个标量 × 8 层 = 24 个参数；只用矩阵-向量乘法与标量除法，全程避免矩阵求逆。

**【讲解说明与注意事项】**

- **核心任务**：把我们最核心的算法 M1 讲透——让听众听懂“为什么只有 24 个参数却能工作，而且为什么天然抗 CSI 误差”。

- **讲法节奏**：不必逐字符念公式！按“实数化预处理（算一次 G 和 b）→ 讲清 λt / αt / βt 三个旋钮的物理意义（阻尼、步长、有界投影）→ 点出 3×8=24 参数且不用求逆”的顺序，一气呵成。

- **亮点伏笔**：特意提一句 tanh 把估计值约束在有限幅度内、阻尼限制更新步幅——后面 Q&A 和 Slide 10 会呼应这一点。

**【配套英文讲稿（Spoken English）】**

We lift the complex observation into eight real coordinates and represent the estimated channel as an eight-by-eight real matrix. From it, we compute the Gram matrix and matched filter once. Starting at zero, every layer performs the same three operations. Lambda controls damping using the sample’s noise power. Alpha sets the gradient step, with a scale from the Gram matrix. Beta controls the slope of the bounded tanh projection toward the constellation. Each layer learns just those three scalars, for 24 total. The update uses matrix–vector products and a scalar division. After eight iterations we take the signs to recover bits.

**【配套中文对照】**

我们先把复数接收信号展开为 8 维实向量 r，把估计信道表示为 8×8 实矩阵 A，并一次性算出 Gram 矩阵 G 和匹配滤波向量 b。迭代从零向量出发，每一层都执行相同的三步操作：λt 根据当前样本的噪声功率控制阻尼大小；αt 结合 Gram 矩阵范数设定梯度步长；βt 控制有界 tanh 投影的斜率，把估计值拉向星座点。每一层只学习这 3 个标量，8 层总共仅 24 个参数。更新过程只涉及矩阵-向量乘和标量除法，不需要矩阵求逆。8 步结束后取符号即可恢复比特。

<!-- pagebreak -->

### Slide 8 · 郑与时 · Member C · 6:15–7:00（约 45 秒）

**英文标题**：M2: Plain MLP Control and Structural Comparison  ｜  **中文标题**：M2：普通 MLP 对照模型与结构对比

**【页面内容中文翻译】**

- **左卡·M1（物理引导展开）**：8 层 · 每层 3 标量 · 共 24 参数；每一层都显式复用信道与噪声物理模型。

- **右卡·M2（普通 MLP 对照）**：网络结构 41 → 256 → 256 → 128 → 8；输入为拼接后的 r（8）、Re(Ĥ)（16）、Im(Ĥ)（16）、N0（1）共 41 维，隐藏层用 ReLU，输出层用缩放 tanh。

- **底部对照表**：

  - **参数量**：M1 为 24 vs M2 为 110,472（约 M1 的 4,600 倍）。

  - **单样本 FLOPs**：M1 为 2,767 vs M2 为 219,656（约 M1 的 79 倍）。

  - **结构先验**：M1 嵌入物理信号模型 vs M2 全连接层无任何物理先验。

  - **实验定位**：M1 为本组提出的检测器 vs M2 作为对照实验，检验“物理先验结构”的价值。

**【讲解说明与注意事项】**

- **核心任务**：向评委解释“为什么要故意做一个效果不好的 M2”——它不是失败作品，而是严谨的**消融对照（Control）**。

- **讲法节奏**：先交代 M2 的角色（验证“引入物理结构到底值不值”）；再点出两者拿到的原始信息完全一样（都是 r、Ĥ、N0），只是 M2 硬拼成 41 维靠大网络纯数据拟合，导致参数大 4,600 倍、FLOPs 大 79 倍。

- **话术注意**：语气客观科学，不说“M2 很差”，而说“M2 为我们提供了衡量结构先验价值的对照基准”。

**【配套英文讲稿（Spoken English）】**

M2 gives us a control for the value of structure. It sees the same observations, channel estimate and noise power, flattened into 41 inputs. Three ReLU hidden layers feed an eight-dimensional scaled tanh output. It learns that mapping from data, while M1 uses the supplied signal model inside each update. M2 therefore has roughly forty-six hundred times the parameters and seventy-nine times the nominal FLOPs. Both models see the same clean data and face the same test conditions, which lets us compare how those design choices hold up in this experiment.

**【配套中文对照】**

M2 是我们专门设置的对照模型，用来检验物理结构先验的价值。它接收完全相同的观测信号、估计信道和噪声功率，展平拼接成 41 维输入，经过三层 ReLU 全连接隐藏层和 8 维缩放 tanh 输出。M2 完全靠数据从头学习映射，而 M1 在每次迭代中直接复用物理信号模型。因此，M2 的参数量约为 M1 的 4,600 倍，名义浮点运算量约为 79 倍。两个模型使用完全相同的干净训练集和相同的测试条件，方便我们公平比较两种结构选择的效果。

<!-- pagebreak -->

### Slide 9 · 郑与时 · Member C · 7:00–7:50（约 50 秒）

**英文标题**：Three-Seed Training and Six-Checkpoint Replay  ｜  **中文标题**：三随机种子训练收敛与六检查点重放审计

**【页面内容中文翻译】**

- **左侧图表（验证集 BER / 训练曲线）**：对比 M1 与 M2 在 3 个随机种子下的训练与验证轨迹。M1 约 12 轮即快速收敛到约 3.08% 验证 BER 且三种子几乎重合；M2 训练 MSE 持续下降，但验证 BER 始终停滞在约 17.7%。

- **右上·训练协议（Training protocol）**：仅用干净数据（10,000 训练 + 2,500 验证）；随机种子 42、123、2026；AdamW 优化器、MSE 损失、批大小 256；学习率 M1 为 0.02、M2 为 0.001；按验证集 BER 早停选最优模型。

- **右中两条结论**：M1 约 12 轮收敛（验证 BER 3.08%，种子波动极小）；M2 明显过拟合（训练 MSE 下降但验证 BER 卡在 17.7%）。

- **右下·六检查点重放审计**：6 个最优权重（2 模型 × 3 种子）在全部 17 种测试条件上重放，与保存的测试比特 **0 比特差异**。

**【讲解说明与注意事项】**

- **核心任务**：展示训练过程可复现（3 种子）、结论可信（6 个检查点全部重放验证过），同时直观坐实 M2 在 1 万样本下过拟合的事实。

- **讲法节奏**：左图一指对比两条曲线走势（M1 快速稳降 vs M2 死卡 17.7%）；右列点明“3 种子、早停、6 个检查点重放零差异”；最后干脆利落地把话交回给罗熙（D）做全组总结。

- **交棒词（郑与时 → 罗熙，7:50）**：With both learned models verified, Xi will compare all five detectors under the same conditions.（两种学习模型都已完成验证，接下来请罗熙在相同条件下比较五种检测器。）

**【配套英文讲稿（Spoken English）】**

We train both models on ten thousand clean examples and pick checkpoints on a separate validation split. We use seeds 42, 123 and 2026, mean squared error and AdamW with distinct learning rates. In the chart, the unfolded model settles around twelve epochs at 3.08 percent validation BER, with little variation across seeds. M2’s training loss keeps falling while validation BER stalls at 17.7 percent. Finally, we replay all six checkpoints on all 17 held-out conditions and compare against the saved test bits. Every replay matches. With both learned models verified, Xi will compare all five detectors under the same conditions.

**【配套中文对照】**

两个模型都在 10,000 条干净样本上训练，并基于独立的 2,500 条验证集挑选检查点。我们固定使用 42、123、2026 三个随机种子，统一采用均方误差和 AdamW，并分别为两者设置合适学习率。从图中可以看到，物理展开模型 M1 大约在 12 轮就稳定收敛到 3.08% 的验证误码率，不同种子间几乎没有波动；而 M2 的训练损失一路下降，验证误码率却停滞在 17.7% 附近。最后，我们把 6 个最优检查点在全部 17 种测试条件上逐一重放并与保存结果核对，实现了零比特差异。两种学习模型都已完成验证，接下来请罗熙在相同条件下比较五种检测器。

<!-- pagebreak -->

### Slide 10 · 罗熙 · Member D（你） · 7:50–8:45（约 55 秒）

**英文标题**：M1 Leads MMSE Under CSI Error and Trails at High Correlation  ｜  **中文标题**：精度总览：M1 在 CSI 误差下领先 MMSE，但在强相关下落后

**【页面内容中文翻译】**

- **三联总览图（从左到右依次为 E1、E2、E3）**：E1 为对数纵轴（省略 ML 的零观测错误点）；E2 与 E3 共用同一线性 BER 纵轴，便于直接横向比高低。

- **左栏·E1 干净信道**：0 dB 时 M1（6.55%）略胜 MMSE（6.86%）；高信噪比到 20 dB 时 MMSE 降至 0.02%，而 M1 在高 SNR 下停在 2.3%–2.8% 的误差平台。

- **中栏·E2 CSI 误差（浅暖色突出重点）**：5% 误差时 M1 3.90% vs MMSE 5.04%（相对降 23%）；10% 误差时 M1 5.85% vs MMSE 9.80%（相对降 40%，低 3.95 个百分点）；从干净到 10% 误差，M1 仅上升 2.2 倍，而 MMSE 暴涨 12.5 倍。

- **右栏·E3 强相关上限**：ρ = 0.9 时 M1 为 19.98% 落后于 MMSE 的 12.42%（但仍优于 ZF 的 27.97% 与 M2 的 29.18%）；8 步一阶更新在病态相关信道下留有残余流间干扰。

**【讲解说明与注意事项】**

- **核心任务**：这是你总结段最重要的“精度全景页”——一页讲清优势与局限，体现科研客观性（既讲赢在哪，也诚实讲输在哪）。

- **讲法节奏**：接过郑与时（C）的话后，**从左到右逐图停一拍**：左图（0 dB 略赢、高 SNR 有平台）→ 中图放慢加重语气（5% 降 23%，10% 5.85% vs 9.80% 降约 40%，这是整场报告最大卖点）→ 右图客观收口（ρ = 0.9 选 MMSE）。

- **发音与数字提醒**：希腊字母 ρ 读作 **“row”**；记住 40% 是相对降幅，对应 3.95 个百分点（如果评委追问可直接脱口而出）。

**【配套英文讲稿（Spoken English）】**

Thanks, Yushi. Start with E1 on the left. At zero dB, M1 edges out MMSE, 6.55% versus 6.86%. As SNR rises, MMSE reaches 0.02%, while M1 levels off near 2.3%–2.8%. In E2, we fix SNR at ten dB and add CSI error. M1 leads at five percent, 3.90% versus 5.04%. At ten percent, it is 5.85% versus 9.80%, about 40% lower BER. Finally, E3 keeps CSI accurate and correlates the antennas. At ρ = 0.9, M1 reaches 19.98% against MMSE’s 12.42%. M1 still beats ZF and M2 there, and this is where we would choose MMSE.

**【配套中文对照】**

谢谢郑与时。我们从左边的 E1 开始看：在 0 dB 时，M1 的误码率为 6.55%，略低于 MMSE 的 6.86%；随着信噪比提高，MMSE 降到 0.02%，而 M1 停留在 2.3%–2.8% 左右的误差平台。看中间的 E2，我们固定信噪比为 10 dB 并引入 CSI 误差：误差方差为 5% 时，M1 为 3.90%，优于 MMSE 的 5.04%；到 10% 时，M1 为 5.85%，MMSE 为 9.80%，M1 的误码率相对低了约 40%。最后看右边的 E3，保持 CSI 准确而提高天线相关性：当 ρ = 0.9 时，M1 升至 19.98%，落后于 MMSE 的 12.42%，虽然仍优于 ZF 和 M2，但在这种场景下我们会选择 MMSE。

<!-- pagebreak -->

### Slide 11 · 罗熙 · Member D（你） · 8:45–9:25（约 40 秒）

**英文标题**：Accuracy, Latency and Computational Cost  ｜  **中文标题**：统一基准总表：精度、推理耗时与计算代价

**【页面内容中文翻译】**

- **顶部核心摘要条**：M1 单样本 0.97 µs · 比 ML 快 20.5 倍 · 仅 MMSE 耗时的 1.6 倍 · 参数量比 M2 小 4,600 倍。

- **左图（精度-耗时散点图）**：横轴 CPU 单样本耗时（µs），纵轴 E2（10% CSI 误差）BER。M1 处于理想的左下“高性价比甜点区”——耗时紧挨 MMSE/ZF，误码率显著低于两者，且远快于最右侧的 ML。

- **右表（五检测器统一总表）**：列出 ZF / MMSE / ML / M1 / M2 的参数量、FLOPs、CPU batch-256 单样本耗时，以及 E1（10 dB）、E2（10%）、E3（ρ = 0.9）三列关键 BER（M1：24 参数、2,767 FLOPs、0.97 µs、2.66% / 5.85% / 19.98%；ML：0 参数、36,608 FLOPs、19.90 µs、0.00% / 2.68% / 1.54%）。

**【讲解说明与注意事项】**

- **核心任务**：把“准确度”和“算力成本”合到同一张账本上算总账，证明 M1 的核心价值是 **Pareto 性价比甜点**。

- **讲法节奏**：不要逐格念表格！只挑 4 个杀手锏数字：M1 **0.97 µs**（1.6× MMSE、比 ML **19.90 µs** 快 **20.5×**）；M2 **4,600× 参数 / 79× FLOPs**；4→8 天线 ML 搜索从 **256 涨到 65,536**；最后一句顺带提一下 RTX 5060 上 M2 密集层虽然比 M1 串行更新快，但精度始终垫底（顺手提前堵住评委关于 GPU 的追问）。

- **备用数字记心底**：RTX 5060 batch-256 单样本耗时：M2 = **0.91 µs**，M1 = **5.50 µs**（仅当被追问时补充）。

**【配套英文讲稿（Spoken English）】**

On the same CPU at batch 256, M1 takes 0.97 µs per sample, about 1.6 times MMSE’s latency and 20.5 times faster than ML at 19.90 µs. M2 uses 4,600 times as many parameters and 79 times as many FLOPs. Moving from four to eight transmit antennas raises ML’s search from 256 to 65,536 candidates. That is a search-size comparison. On our RTX 5060, M2’s dense layers run faster than M1’s sequential updates, and M2 still has the highest BER.

**【配套中文对照】**

在同一块 CPU、批大小 256 的统一测试下，M1 平均每个样本仅耗时 0.97 µs，约为 MMSE 的 1.6 倍，但比耗时 19.90 µs 的穷举 ML 快了 20.5 倍。对比另一种学习模型，M2 的参数量和浮点运算量分别约为 M1 的 4,600 倍和 79 倍。如果把发射天线从 4 根扩展到 8 根，穷举 ML 的候选搜索数会从 256 暴涨到 65,536（这是理论搜索规模对比）。此外，在我们的 RTX 5060 GPU 上，虽然 M2 的密集矩阵层比 M1 的逐层串行更新跑得更快，但 M2 的误码率在所有条件下仍然最高。

<!-- pagebreak -->

### Slide 12 · 罗熙 · Member D（你） · 9:25–10:00（约 35 秒）

**英文标题**：Practical Detector Selection by Operating Condition  ｜  **中文标题**：按信道条件的实用选型指南与后续计划

**【页面内容中文翻译】**

- **选型指南四行表（Operating condition → Choice → Key evidence）**：

  - **中等或较高 CSI 误差** → 选 **M1（展开式）**：单样本 0.97 µs，BER 比 MMSE 相对低 23%–40%。

  - **干净 CSI 或强空间相关** → 选 **MMSE（线性）**：单样本 0.59 µs，干净 10 dB 下 0.78%，ρ = 0.9 下 12.42%。

  - **小阵列且算力充足** → 选 **ML（穷举）**：17 种条件 BER 全场最低；但 8×8 下候选数达 65,536。

  - **本数据规模下的普通 MLP** → **避免 M2**：17 种条件 BER 全场最高，且 FLOPs 是 M1 的 79 倍。

- **下方下一步计划（Next steps）**：在训练中加入空间相关信道、在 8×8 阵列下测试更深层展开结构、并接入基于导频的真实信道估计。

- **底部结束语**：Thank You · Questions & Discussion（谢谢大家，欢迎提问与讨论）。

**【讲解说明与注意事项】**

- **核心任务**：给出像工程师一样的“场景化决策结论”，而非片面吹捧自己的模型，同时用清晰的 Next Steps 收尾并在 10:00 整点把话筒交给评委提问。

- **讲法节奏**：顺着表格 4 行各用一句话干脆收束（CSI 差选 M1、干净或强相关选 MMSE、小阵列算力足选 ML、此数据量跳过 M2）→ 一句话报出三项后续计划 → 微笑致谢转入 Q&A。

- **时间兜底**：如果前面队友稍微超时 15 秒，这一页可以压缩成 20 秒（只念 4 种选择 + 致谢），稳稳卡在 10:00 内结束。

**【配套英文讲稿（Spoken English）】**

Our selection guide starts with the channel. For moderate or high CSI error, choose M1. With clean CSI or strong correlation, choose MMSE. For small arrays with enough compute, exhaustive ML gives the lowest observed BER. At this data budget, we would skip the plain MLP. Next we would train on correlated channels, test deeper unfolding at eight by eight, and use pilot-based channel estimates. Thank you. We’re happy to take questions.

**【配套中文对照】**

我们的工程选型指南从信道条件出发：在中等或较高 CSI 误差下选择 M1；在 CSI 准确或天线强相关时选择 MMSE；在小规模阵列且算力充足时，穷举 ML 能给出最低实测误码率；而在本实验的数据规模下，不推荐使用普通 MLP。下一步，我们将把相关信道纳入训练、在 8×8 规模下测试更深的展开结构，并采用基于导频的信道估计。谢谢大家，欢迎提问。
