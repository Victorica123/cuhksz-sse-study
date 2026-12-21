# MCE5922 Oral Exam 终极速通与答辩解析手册（Project 1 & Project 2）

> **学生**：罗曦 / Luo Xi（学号 `226010036`）  
> **课程**：MCE5922 Digital Communications（Fall 2026）  
> **配套答辩 PPT**：15 页。根据考官提问，按下文索引跳到对应图表、公式或代码。

---

## 0. 两个项目的 30 秒开场

**English**

> In Project 1, I built and verified four Rust modulators and their maximum-likelihood detectors. I derived the exact symbol error rates and showed how moving one decision boundary raises the predicted error rate. The course-radio tables are still pending. In Project 2, I implemented Viterbi, BCJR, and Turbo decoding. Hand calculations checked all three, and local simulations showed the gains from soft decisions and Turbo iterations.

**中文**

> 项目一用 Rust 实现了四种调制和最大似然检测。我推导了精确的符号错误率，并算出移动一条判决边界会让错误率升高。课程电台的实测表仍待补齐。项目二实现了 Viterbi、BCJR 和 Turbo 译码，三组手算与程序吻合。本地仿真展示了软判决和 Turbo 迭代带来的收益。

---

## 1. 答辩 15 页 PPT 速查索引表（考官问什么 → 立刻翻哪页）

答辩时把 PPT 打开，听清考官问题里的关键词，直接跳到对应页码：

| 考官提问方向 / 关键词 | 立刻翻到 | 页面上的核心图表/证据 |
|---|---|---|
| 项目总览、你们两个 project 做了什么？ | **Slide 01–02** | 封面 + Q&A 速查目录（方便你快速定位） |
| Project 1：星座点怎么定义、能量归一化、Gray 码、SER 公式 | **Slide 03** | 四种调制参数与精确 SER 公式表 + 16-QAM Gray 网格图 |
| Project 1：怎么验证代码没错？为什么回环测试不够？边界偏移探针？ | **Slide 04** | 四层独立验证体系 + 86 点零误码审计表 + $I=0.2a$ 偏移探针表 |
| Project 1：为什么样本量 N 是 41,872 / 180,336？配对实验怎么做？为何没测有噪？ | **Slide 05** | 固定 $N$ 规划表 + ML vs $0.6a$ 偏移理论 SER 分离对比图 + Partial Scope 说明 |
| Project 2 Part A：$(5,7)_8$ 编码器状态转移、Viterbi 怎么纠错、手算例题 | **Slide 06** | `u=10` 四步归零网格状态图 + 转移表 + 硬距离 1 vs 软距离平方 4.0 |
| Project 2 E1 & E2：BSC 曲线、硬/软 Viterbi 对比、编码增益 3.56 dB vs 3.98 dB | **Slide 07** | Viterbi 实测 BER、不编码 BPSK 理论曲线与编码增益 |
| Project 2 Part B：RSC 递归结构、尾比特怎么算、BCJR 怎么算 $L_{\text{APP}}$ 和 $L_e$ | **Slide 08** | RSC 方程 + LLR 符号约定 + 单比特手算例题（$L_{\text{APP}}=-10, L_e=-8$）拆解条 |
| Project 2 E3：单 RSC BCJR vs $(5,7)_8$ 软 Viterbi；E3c 非零先验接口检查 | **Slide 09** | E3 对数 BER 对比图 + E3c `La=[1.4,-1.1,0.8,1.7]` 数值验证表 |
| Project 2 Part C：Turbo 收发架构、交织器 $\pi$、**Encoder 2 归零设计决策** | **Slide 10** | 并行编码框图 + 迭代交换 $L_e$ 框图 + 2-bit 手算归零表（Enc1 尾 `01` vs Enc2 尾 `11`） |
| Project 2 E4a & E4b：迭代 1→8 次增益、0.5–1.5 dB 瀑布区、error floor 讨论 | **Slide 11** | E4a 柱状/曲线图（7307→174）+ E4b 瀑布曲线图（1.62e-2→1.44e-4） |
| Project 2 E5（选项 3）：Log-MAP vs Max-Log 差异、雅可比修正项 | **Slide 12** | E5 对比图 + 1.5 dB / 3.0 dB 配对实测表 + $\ln(1+e^{-\lvert a-b\rvert})$ 解释 |
| 代码结构、哪个函数实现什么、怎么复现、信道 LLR 公式 | **Slide 13** | Rust 模块映射表 + 复现命令 `.\reproduce.ps1` + 信道归一化与 AI/Scope 说明 |
| 综合追问：设计取舍、局限性、下一步改进 | **Slide 14** | 2×2 高频深度追问防御速查卡 |
| 结束页 | **Slide 15** | Thank You + 两项目核心数字速览 |

---

## 2. Project 1 深度解析：符号级调制与检测（Symbol-Level Modulation & Detection）

### 2.1 背景与信道模型
脉冲成形和匹配滤波已吸收进离散等效基带模型。一个复数采样点对应一个符号、一次信道使用。`SAMPLE_RATE = 1e6` 是传给电台适配器的统一参数，单位为复样本/秒；$N_0$ 决定噪声强度，每个实轴的方差为 $N_0/2$。
$$r = s_m + n, \qquad n_I, n_Q \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}\!\left(0, \frac{N_0}{2}\right)$$
- **核心约束**：四种星座均有 $E_s = \mathbb{E}[|s_m|^2] = 1$。等先验使 MAP 与 ML 一致；各向同性高斯噪声使 ML 等价于最小欧氏距离。
- **每比特信噪比换算**：令 $\gamma = E_b/N_0 = 10^{\text{dB}/10}$，因为每个符号携带 $k = \log_2 M$ 比特，所以 $E_s = k E_b$，由此得到噪声功率谱密度：
  $$N_0 = \frac{E_s}{k \cdot (E_b/N_0)} = \frac{1}{k\gamma}, \qquad \sigma = \sqrt{\frac{N_0}{2}}$$
  - **考官常问陷阱**：QPSK 和 16-QAM 在相同 $E_b/N_0$ 下，$N_0$ 一样吗？**不一样！** 因为 $E_s$ 固定为 1，每符号比特数 $k$ 越大，$E_b = E_s/k$ 越小，所以相同 $E_b/N_0$ 下 $N_0 = 1/(k\gamma)$ 也越小的。

### 2.2 四种星座图定义与精确 SER 公式（对应 Slide 03）

令相邻星座点在单轴上的**半间距**为 $a$（即相邻两点间距为 $2a$），$Q(x) = \Pr\{G > x\} = \frac{1}{2}\operatorname{erfc}(x/\sqrt{2})$。

| 调制方式 | $M$ | $k$ | 轴电平与半间距 $a$ | $N_0$ | 精确符号错误率（SER）公式 $P_s$ |
|---|---:|---:|---|---|---|
| **BPSK** | 2 | 1 | $I \in \{-1,+1\}, Q=0$；$a=1$（`0→+1, 1→-1`） | $1/\gamma$ | $P_s = Q(\sqrt{2\gamma})$ |
| **QPSK** | 4 | 2 | $(\pm a, \pm a)$；$a=1/\sqrt{2}$（前 1 比特定 I，后 1 比特定 Q，0 为正、1 为负） | $1/(2\gamma)$ | $q=Q(\sqrt{2\gamma})$，$P_s = 2q - q^2$ |
| **16-QAM** | 16 | 4 | $(au,av), u,v \in \{\pm 1, \pm 3\}$；$a=1/\sqrt{10}$（前 2 比特定 I，后 2 比特定 Q） | $1/(4\gamma)$ | $q=Q(\sqrt{4\gamma/5})$，$p_{\text{axis}}=\frac{3}{2}q$，$P_s = 3q - \frac{9}{4}q^2$ |
| **64-QAM** | 64 | 6 | $(au,av), u,v \in \{\pm 1,\pm 3,\pm 5,\pm 7\}$；$a=1/\sqrt{42}$（前 3 比特定 I，后 3 比特定 Q） | $1/(6\gamma)$ | $q=Q(\sqrt{2\gamma/7})$，$p_{\text{axis}}=\frac{7}{4}q$，$P_s = \frac{7}{2}q - \frac{49}{16}q^2$ |

**你必须能口头讲清的 3 个数学直觉**：
1. **为什么 $a = 1/\sqrt{10}$（16-QAM）和 $1/\sqrt{42}$（64-QAM）？**
   - 16-QAM 单轴 4 个电平 $\{-3,-1,+1,+3\}a$ 的平均能量为 $\frac{9+1+1+9}{4}a^2 = 5a^2$；I 和 Q 两轴独立相加，$E_s = 2 \times 5a^2 = 10a^2 = 1 \Rightarrow a = 1/\sqrt{10}$。
   - 64-QAM 单轴 8 个电平 $\{-7,-5,-3,-1,+1,+3,+5,+7\}a$ 的平均能量为 $\frac{2(49+25+9+1)}{8}a^2 = 21a^2$；两轴相加 $E_s = 42a^2 = 1 \Rightarrow a = 1/\sqrt{42}$。
2. **为什么独立 I/Q 中点切片（axis slicing）等价于二维欧氏距离最小（ML 检测）？**
   - 方形 QAM 星座点是笛卡尔积 $S = A_I \times A_Q$。最小化二维欧氏距离平方：
     $$\|r - s\|^2 = (r_I - s_I)^2 + (r_Q - s_Q)^2$$
     由于 $s_I$ 和 $s_Q$ 互相独立选择，最小化总和等价于**分别在 I 轴和 Q 轴找最近的一维电平**，即按相邻电平的中点切片（16-QAM 阈值为 $-2a, 0, +2a$；64-QAM 为 $\{-6,-4,-2,0,2,4,6\}a$）。BPSK 只看 I 轴，$Q$ 维噪声在比较 $(r_I - s_I)^2 + r_Q^2$ 时完全消去。
3. **为什么方形 QAM 的 SER 公式是精确值，而不是 BER 近似？**
   - 对单轴 $L = \sqrt{M}$ 个等概率电平：最外侧 2 个电平只有 **1 个**相邻错误方向（概率 $q = Q(a/\sigma)$），中间 $L-2$ 个电平有 **2 个**相邻错误方向（概率 $2q$）。取平均得单轴出错率：
     $$p_{\text{axis}} = \frac{2 \cdot q + (L-2) \cdot 2q}{L} = 2\left(1 - \frac{1}{L}\right)Q\!\left(\frac{a}{\sigma}\right)$$
   - 因为 $n_I, n_Q$ 统计独立，二维符号正确的充要条件是 I、Q 两轴同时正确，所以**精确 SER** 为：
     $$P_s = 1 - (1 - p_{\text{axis}})^2 = 2p_{\text{axis}} - p_{\text{axis}}^2$$
   - 注意：一个符号只要有 $\ge 1$ 个比特错就计 1 次符号错（分子是错符号数，分母是发送符号数）。Gray 码保证了相邻星座点仅差 1 比特，这会优化 **BER**，但不改变 **SER**。

#### 64-QAM Gray 编码与精确判决边界

- **映射**：按 MSB 优先读取每轴 3 位。`gray_to_rank` 把 Gray 整数与它连续右移的值逐次 XOR。升序轴电平 `−7, −5, −3, −1, +1, +3, +5, +7`（单位 $a$）的标签依次为 `000, 001, 011, 010, 110, 111, 101, 100`。
- **手算**：`110011` 拆为 I=`110`、Q=`011`。I：`110 XOR 011 XOR 001 = 100`，rank 4。Q：`011 XOR 001 = 010`，rank 2。经 $(2r-7)a$ 得 $(+a,-3a)$。
- **反变换**：计数样点满足 `sample >= threshold` 的阈值，得到 rank，再用 `rank ^ (rank >> 1)` 恢复 Gray 字。正好落在阈值上时取较高坐标。例如相同 $Q=-3a$，$I=0$ 时 ML 输出 `110011`，偏移规则输出 `010011`；$I=0.6a$ 时两者都输出 `110011`。BPSK/QPSK 另用符号规则 `0→+a, 1→−a`。

### 2.3 验证逻辑（Slide 04）

课程作业专门强调：**“仅仅用自己写的 mapper 接自己写的 detector 测回环零误码是不够的，因为两者可能犯了同一个错误（例如标签表一起写反了）！”**  
因此我们在 `tests/standalone_core.rs` 和 `tests/theory_and_protocol.rs` 中设计了 **4 层互相独立的验证**（共 22 项测试全部通过）：

1. **标签与坐标对照（86 点）**：`gold()` 用显式轴查表验证标签顺序和轴分配。相邻标签的汉明距离另测为 1。它与 mapper 共用 `axis_scale()`，缩放系数由下一项独立核验。
2. **单位能量检查**：构造包含所有 $M$ 个标签各一次的完整块 `exhaustive_bits`，检查 `mean_energy == 1.0`（误差 $< 2\times 10^{-14}$）。这能抓出缩放系数 $a$ 写错的问题，配合第 1 条还能抓出星座点置换错误。
3. **独立二维最近邻搜索**：每种星座生成 6,561 个确定性网格候选，跳过距离并列点，检查二维搜索与一维切片一致。阈值两侧另用 $\pm10^{-7}a$ 探针核验。
4. **高斯判决单元直接积分 + 边界偏移精确检查**：
   - `integrated_ser()` 不使用紧凑公式，而是对每个星座点对应的矩形判决区域直接用正态 CDF 积分求成功概率，与 `predicted_ser()` 和 `shifted_ser()` 差值均 $< 3\times 10^{-15}$！
   - 对扰动检测器 `ShiftCentralI(0.6)`，在全平面扫点验证：**当且仅当样本落在带状区域 $0 \le I < 0.6a$ 内时，判决结果与 ML 不同**，且 Q 轴比特永远不受影响；在无噪点上仍保持 0 误码（因为偏移 $0.6a < a$ 未跨过星座点 $+a$）。

**输入和边界检查**

- 调制器拒绝非二进制输入和不完整的码字；检测器拒绝非有限坐标。两者接受空块，`mean_energy` 要求非空。检测器要求 `ShiftCentralI(d)` 的 $d$ 有限且 $0<|d|<1$；`shifted_ser(..., 0)` 返回 ML 预测。
- 噪声参数计算拒绝无效 SNR，配对采集检查返回采样长度。计划中的课程电台无噪检查按升序发送每个标签一次，每种星座一块，检查返回长度、比特、TX 能量及 $10^{-12}$ 坐标误差。现有本地直连审计覆盖 86 个符号、458 比特，零误码。

### 2.4 配对实验设计与 Table 1 / Table 2 机制（对应 Slide 05）

- **如何确定符号数 $N$（防止 Optional Stopping）**：
  - 在抽样生成任何噪声**之前**，按该星座最高 SNR（最小理论 SER $P_{s,\min}$）预先计算：
    $$N = \left\lceil \frac{\lceil 100 / P_{s,\min} \rceil}{M} \right\rceil \times M$$
  - 结果：BPSK `41,872`、QPSK `20,964`、16-QAM `180,336`、64-QAM `76,800`。每个星座的所有 4 个 SNR 行共用同一个固定 $N$，最高 SNR 行期望错符号数严格落在 `100.00–100.05` 之间。这样做避免了“看到误码数刚好凑够 100 就停”带来的统计偏差（optional stopping bias）。
- **Table 1 vs Table 2 配对设计**：
  - 每行用固定种子 `bit_seed = 20261019 + 100c + r` 和 `noise_seed = 59220001 + 100c + r`。
  - 两种规则共用同一接收块，减少规则差值的采样方差。差值仍是随机变量，偏移规则可能纠正个别样本。`RecordingWire` 返回 `tx.to_vec()`，即使收到正 `N0` 也执行直通。20 次调用（4 个无噪、16 个正 `N0` 参数）与 32 条记录验证的是控制流。
  - Table 2 保留 Table 1 的 ML 预测列。16-QAM 在 12 dB 的 ML 与偏移预测分别是 `5.5456e-4` 和 `1.9751e-2`，**理论比值 35.6×**。

**推导 `shifted_ser` 的超额 SER**

令 $t=a/\sigma,\;q=Q(t)$，中心 I 阈值从 $0$ 移到 $da$。对左邻电平 $-a$，向右越界距离从 $a$ 增为 $(1+d)a$；对右邻电平 $+a$，向左越界距离从 $a$ 减为 $(1-d)a$。其余尾概率不变，两个邻点的越界概率增量之和为

$$D = Q((1-d)t)+Q((1+d)t)-2q.$$

BPSK 在两个等概率点上平均，增量为 $D/2$。QPSK 还要求 Q 轴判对，增量为 $D(1-q)/2$。方形 QAM 的 I 轴有 $L=\sqrt{M}$ 个等概率电平，Q 轴正确率为 $1-p_{\text{axis}}$，因此增量为 $D(1-p_{\text{axis}})/L$。

**ML 计数的二项诊断**

若 ML 模型成立，错符号数 $X$ 服从参数 $N,p_{\mathrm{ML}}$ 的二项分布。`z_from_ml` 计算

$$z = \frac{X-Np_{\mathrm{ML}}}{\sqrt{Np_{\mathrm{ML}}(1-p_{\mathrm{ML}})}}.$$

报告渲染器汇总满足 $|z|\le 4$ 的 ML 行。高 SNR 行在 $Np_{\mathrm{ML}}\approx 100$ 时，标准差约为 10 个错符号。部分报告的课程电台测量和实测 $z$ 均为 N/A。

**报告与 CLI 状态**

`experiments::collect` 和 `write_tables` 已实现。现有 `ber` CLI 仍运行模板的 BPSK 示例。取得私有依赖权限后，还需接入 `CourseRadio` adapter、把 CLI 接到四星座流程、通过根目录 `cargo test --locked`、生成课程电台表格与最终报告，并完成课程仓库提交流程。
- **代码文件速查**：
  - `src/constellation.rs`：4 种星座参数、$a$、$N_0$、`gray_to_rank`、`mean_energy`
  - `src/modulate.rs`：比特→$(I,Q)$ 调制（拒绝非法比特或长度不整除 $k$）
  - `src/detect.rs`：ML 切片检测与 `ShiftCentralI(0.6)` 扰动检测
  - `src/theory.rs`：`q_function`、精确 `predicted_ser` 及诊断用 `shifted_ser`
  - `src/project1_plan.rs` & `src/experiments.rs`：SNR 列表、种子、`CourseRadio` trait、配对采集与 CSV 写出逻辑
  - `scripts/build_report.py`：默认模式会严格拒绝在没有完整 `sim_radio` 结果时生成最终报告；`--partial` 导出诚实标注 N/A 的部分报告。

---

## 3. Project 2 深度解析：卷积码、BCJR 与并行 Turbo 码

### 3.1 整条技术主线（为什么从 Part A 走到 Part C？）
- **Part A（Lecture 13）**：前馈卷积码 $(5,7)_8$ + Viterbi 译码。软判决 Viterbi 已经是短记忆卷积码上的**序列最大似然（MLSE）**，且比硬判决强很多（3.56 dB 编码增益），但距离香农容量限（$C > R$）仍有明显差距。
- **Part B（Lecture 14）**：要逼近香农限，需要把多个简单码级联起来做**迭代译码**。但 Viterbi 只输出一条硬比特序列，无法告诉下一个译码器“每个比特有多确定”。因此引入递归系统卷积码 **RSC $(1, 5/7)_8$** 和 **BCJR（SISO）译码器**，输出逐比特的后验对数似然比 $L_{\text{APP}}$ 以及剥离了先验和系统信道信息后的**外信息（Extrinsic LLR）** $L_e$。
- **Part C（Lecture 15）**：把两个 Part B 的 RSC 并行拼接，中间加一个伪随机交织器 $\pi$（把突发错误或低权重码字打散），接收端用两个 Part B 的 BCJR 交替互传 $L_e$（经 $\pi$ 和 $\pi^{-1}$ 对应重排），实现**瀑布区（waterfall）**陡降！

### 3.2 信道归一化与 LLR 公式（全项目统一约定，考官极爱问！）

`project2/src/main.rs` 比较名义码率与对应信道容量公式，各实验点均有 $C>R$。
- 设每信息比特能量 $E_b = 1$，$\gamma = E_b/N_0 = 10^{\text{dB}/10}$，则 $N_0 = 1/\gamma$。
- 对于码率为 $R$ 的实数 BPSK 编码比特，每个编码比特能量为 $E_c = R E_b = R$，发射幅度为 $\pm \sqrt{R}$（`0 → +√R`, `1 → -√R`），高斯白噪声方差 $\sigma^2 = N_0/2 = 1/(2\gamma)$。
- 无约束高斯输入的实数 AWGN 容量为 $C_{\mathrm{AWGN}} = \frac{1}{2}\log_2(1 + 2R\gamma)$，BSC 容量为 $C_{\mathrm{BSC}} = 1 - H_2(p)$。E2 在 5 dB 的高斯输入值为 1.029 bit/实信道使用；二元输入互信息上限为 1 bit/使用。$C>R$ 只说明通过容量筛查。
- **信道 LLR 推导（30 秒能写出来）**：
  $$L_{\text{ch}}(y) = \ln\left(\frac{p(y \mid x = +\sqrt{R})}{p(y \mid x = -\sqrt{R})}\right) = -\frac{(y-\sqrt{R})^2 - (y+\sqrt{R})^2}{2\sigma^2} = \frac{2\sqrt{R}\,y}{\sigma^2} = 4\sqrt{R}\,\gamma\,y$$
  - **符号约定**：$L > 0$ 偏向比特 `0`（对应 $+\sqrt{R}$），$L < 0$ 偏向比特 `1`（对应 $-\sqrt{R}$）。硬判决就是看 `L < 0` 判为 `1`，否则判为 `0`。

---

### 3.3 Part A：前馈卷积码 $(5,7)_8$ 与 Viterbi 译码（对应 Slide 06–07）

#### 编码器结构
- 约束长度 $K=3$，记忆长度 $m=2$，共 $2^m = 4$ 个状态 $s = (s_1, s_2) = (u_{t-1}, u_{t-2})$，整数索引 `2*s1 + s2`（`00=0, 01=1, 10=2, 11=3`）。
- 八进制生成多项式 $(5,7)_8 = (101_2, 111_2)$，自由距离 $d_{\text{free}} = 5$：
  $$v_1 = u \oplus s_2, \qquad v_2 = u \oplus s_1 \oplus s_2, \qquad s_{\text{next}} = (u, s_1)$$
- **归零方式**：信息块长 $k=400$ 比特末尾补 **2 个全零尾比特 `00`**，移位寄存器必然被清空回到状态 `00`。计算 BER 时分母只算 $k=400$ 个信息比特，**不计入尾比特**。

**两个编码器的完整分支表**

每格为「下一状态 / 输出位对」。前馈输出按 $(5,7)$ 排列，RSC 输出按 (systematic, parity) 排列。

| 当前状态 | $(5,7)_8$，$u=0$ | $(5,7)_8$，$u=1$ | RSC，$u=0$ | RSC，$u=1$ |
|---|---|---|---|---|
| `00` | `00 / 00` | `10 / 11` | `00 / 00` | `10 / 11` |
| `01` | `00 / 11` | `10 / 00` | `10 / 00` | `00 / 11` |
| `10` | `01 / 01` | `11 / 10` | `11 / 01` | `01 / 10` |
| `11` | `01 / 10` | `11 / 01` | `01 / 01` | `11 / 10` |

#### 译码器（ACS：Add-Compare-Select）
- **硬判决 Viterbi（`viterbi_hard`）**：分支度量 = 收到比特对与候选输出比特对的**汉明距离**（0、1 或 2）。
- **软判决 Viterbi（`viterbi_soft_scaled`）**：分支度量 = 实数采样 $(y_0, y_1)$ 到 BPSK 符号 $(\pm \sqrt{R}, \pm \sqrt{R})$ 的**欧氏距离平方** $(y_0 - x_0)^2 + (y_1 - x_1)^2$。
  - E2 把 `sqrt(0.5)` 作为候选幅度传入，原始接收采样 $y$ 与 $\pm\sqrt{0.5}$ 比较。在固定长度的反极性网格上，仅修改公共正候选幅度 $A$ 会改变度量值；展开得 $\sum y_i^2 + nA^2 - 2A\sum y_i x_i$（$x_i=\pm1$），所以精确算术下的路径排序不变。实际发射幅度决定每编码比特能量与信道条件。
- 每个时刻对每个下一状态保留累加度量最小的幸存路径（survivor）并记录前驱状态与输入比特，最终从已知终止状态 `00` 回溯（traceback）。

#### 手算验证例题（Slide 06，务必背熟！）
- 信息比特 `u = 10`，补 2 个 0 尾比特 → 输入 `1, 0, 0, 0`：
  - Step 1：状态 `00`，输入 `1` → 输出 `11`，下一状态 `10`
  - Step 2：状态 `10`，输入 `0` → 输出 `01`，下一状态 `01`
  - Step 3（尾）：状态 `01`，输入 `0` → 输出 `11`，下一状态 `00`
  - Step 4（尾）：状态 `00`，输入 `0` → 输出 `00`，下一状态 `00`
  - 完整码字：`11 01 11 00`。
- **人为引入 1 比特错**：把第 2 组 `01` 翻转成 `11`（收到 `11 11 11 00`）。
  - 真实路径的硬判决汉明度量 = **1**；对应 $\pm 1$ 软符号的欧氏距离平方 = $(1 - (-1))^2 = 4.0$。因为 $(5,7)_8$ 的 $d_{\text{free}}=5$（硬判决纠错能力 $\lfloor (5-1)/2 \rfloor = 2$ 比特），1 比特错误必然被硬/软 Viterbi 准确纠回 `10`！

**四条归零候选与一次 ACS 碰撞**

收到 `11 11 11 00`，软样本取对应的 $\pm1$。各候选都补两个零尾比特。

| 信息位 | 发送位对 | 硬距离 | 软距离平方 |
|---|---|---:|---:|
| `00` | `00 00 00 00` | 6 | 24 |
| `01` | `00 11 01 11` | 5 | 20 |
| `10` | `11 01 11 00` | 1 | 4 |
| `11` | `11 10 10 11` | 4 | 16 |

第 3 个收到的位对是 `11`。前两步后，状态 `00` 的幸存前缀 `00` 累计 4，状态 `01` 的前缀 `10` 累计 1。两者都走输入 `0` 到下一状态 `00`，分别发 `00` 和 `11`。候选代价为 $4+2=6$ 和 $1+0=1$，保留前驱 `01`、输入 `0`。软度量对应 $16+8=24$ 和 $4+0=4$。最后从已知终态 `00` 回溯得到 `10`。

#### 实验结果 E1 与 E2（Slide 07）
- **E1（BSC 硬判决 Viterbi，200,000 信息比特/点，500 块）**：
  - $p = 0.02 \to 0.10$，容量 $C_{\text{BSC}} = 0.8586 \to 0.5310 > 0.5$。
  - BER 从 **`4.30e-4`**（86 错）平滑上升到 **`6.41e-2`**（12,826 错）。
**E2：实数 AWGN，1,200,000 信息比特/点**

虚线是不编码 BPSK 理论 $Q(\sqrt{2\gamma})$。Uncoded MC 使用同一批信息帧和独立噪声流；硬、软 Viterbi 共用同一批有噪编码观测。

| $E_b/N_0$ | Uncoded Theory | Uncoded MC | MC 错数 | Hard VA | Soft VA |
|---:|---:|---:|---:|---:|---:|
| 1 dB | 0.0562819520 | 0.0561775000 | 67,413 | 0.1294108333 | 0.0418566667 |
| 2 dB | 0.0375061284 | 0.0375191667 | 45,023 | 0.0721541667 | 0.0137625000 |
| 3 dB | 0.0228784076 | 0.0227725000 | 27,327 | 0.0316850000 | 0.0036183333 |
| 4 dB | 0.0125008180 | 0.0124258333 | 14,911 | 0.0113150000 | 0.0005766667 |
| 5 dB | 0.0059538671 | 0.0059366667 | 7,124 | 0.0029775000 | 0.0000708333 |

在 1–3 dB，码率 $1/2$ 让每编码比特分到一半能量，硬切片还丢弃可靠度，硬 Viterbi 因而比不编码差。软 Viterbi 在全部测试点优于两者；E2 **5 dB** 时硬、软错数为 3,573 与 85，约 42×。

**编码增益 @ $10^{-4}$**

不编码交点由项目的 `qfunc` 近似反解理论曲线。软译码交点由 4、5 dB 的实测 BER（692、85 个错）在对数域插值。按程序舍入前的交点求差，$8.3984 - 4.8356 \approx 3.5629 \approx 3.563\text{ dB}$。直接用标准 `erfc` 复算得理论交点 8.3983 dB、增益 3.5627 dB，同样舍入为 3.563 dB。名义渐近增益 $G_a=10\log_{10}(R d_{\mathrm{free}})=10\log_{10}(2.5)=3.979\text{ dB}$；在有限 BER，还要考虑多条错误路径的贡献。

---

### 3.4 Part B：RSC $(1, 5/7)_8$ 与 BCJR（SISO）译码器（对应 Slide 08–09）

#### RSC 编码器与状态相关归零（极易考！）
- 传递函数 $G(D) = [1,\; (1+D^2)/(1+D+D^2)]$，即系统位直接输出 $u$，校验位走反馈支路：
  $$r_t = u_t \oplus s_1 \oplus s_2, \qquad p_t = r_t \oplus s_2, \qquad s_{\text{next}} = (r_t, s_1)$$
- **为什么不能像前馈码那样补两个 `0` 归零？**
  - 因为反馈支路 $r_t = u_t \oplus s_1 \oplus s_2$，如果强行输入 $u=0$，只要寄存器不全为 0，反馈就会一直把 1 送回 $s_1$，寄存器永远清不零！
  - **正确归零规则**：每一步尾比特动态取 $u_{\text{tail}} = s_1 \oplus s_2$，这样 $r_t = (s_1 \oplus s_2) \oplus s_1 \oplus s_2 = 0$，连续两步把 0 移入寄存器，严格保证 2 步后回到状态 `00`！注意每一步都要根据更新后的新状态重新计算 $s_1 \oplus s_2$。

#### Log-MAP BCJR 核心递推（`rsc_bcjr`）
- **分支对数权重**（`branch_log_weight`）：
  $$\gamma_t(s \to s') = \frac{1}{2}\left[(1-2u)(L_{\text{sys},t} + L_{a,t}) + (1-2p)L_{\text{par},t}\right]$$
  - 由 $L=\ln(w_0/w_1)$ 得 $\ln w_b=c+(1-2b)L/2$，其中 $c=(\ln w_0+\ln w_1)/2$ 与该次比特假设无关。将系统位、先验与校验位的对数权重相加并略去共同常数，得到上式。正 LLR 给输入 0 加分。
- **前向 $\alpha$ 与后向 $\beta$**：
  - 边界初始化：$\alpha_0(00) = 0$（其余 $-\infty$）；由于编码器归零到 `00`，$\beta_T(00) = 0$（其余 $-\infty$）。
  - 递推更新用 `log_add(a, b) = max(a, b) + ln(1 + exp(-|a - b|))`（Log-MAP），若 `max_log=true` 则退化为 `max(a, b)`。
  - 令 $\operatorname{LSE}$ 为 log-sum-exp；Max-Log 用 $\max$ 代替。前向对进入 $s'$ 的分支归并，后向对从 $s$ 出发的分支归并。
  $$\alpha_{t+1}(s')=\operatorname{LSE}_{(s,u):\,s\to s'}[\alpha_t(s)+\gamma_t(s,u)]$$
  $$\beta_t(s)=\operatorname{LSE}_{u}[\gamma_t(s,u)+\beta_{t+1}(s')]$$
  - `normalize` 每步减去各状态中的最大有限度量，将最大值重新锚定为 0，并控制数值量级。所有分支的 APP 分子和分母共享同一偏移，取对数差时抵消。
- **后验与外信息分离**：
  $$L_{\text{APP}}(u_t) = \ln\left(\frac{\sum_{(s,s'): u=0} e^{\alpha_t(s) + \gamma_t + \beta_{t+1}(s')}}{\sum_{(s,s'): u=1} e^{\alpha_t(s) + \gamma_t + \beta_{t+1}(s')}}\right)$$
  $$L_e(u_t) = L_{\text{APP}}(u_t) - L_a(u_t) - L_{\text{sys}}(u_t)$$
  - **为什么要减去 $L_a$ 和 $L_{\text{sys}}$？（必考核心概念！）**  
    扣除当前比特的直接先验和共享系统观测，避免在消息中原样传回这两项。外信息仍可依赖其他位置的观测与先验，迭代消息也可能相关。

#### 手算验证例题（Slide 08）
- 单信息比特 `u = 1`：第 1 步 `00 → 10`（sys=1, par=1）；尾 1 需 $u=1\oplus 0=1$ → `10 → 01`（sys=1, par=0）；尾 2 需 $u=0\oplus 1=1$ → `01 → 00`（sys=1, par=1）。完整输出：`sys=111, par=101`。
- 给合成观测 $L_{\text{sys}}=(-2,-2,-2)$，$L_{\text{par}}=(-2,+2,-2)$，零先验 $L_a=0$：
  - **前向第 1 步（归一化前）**：从 $\alpha_0(00)=0$ 走 $t=0$，输出 `00` 的分支得 $(-2-2)/2=-2$，输出 `11` 的分支得 $(2+2)/2=+2$。所以 $\alpha_1(00)=-2,\;\alpha_1(10)=+2$；归一化后为 $-4,0$。
  - **后向两步（归一化前）**：从 $\beta_3(00)=0$ 出发，$t=2$ 仅 `00→00`、`01→00` 可接终点，得 $\beta_2(00)=-2,\;\beta_2(01)=+2$。再用 $t=1$，$\beta_1(00)=0-2=-2$，$\beta_1(10)=2+2=4$。结合 $t=0$ 分支权重得全路径分数 $-4,+6$。
  - 合法归零路径只有两条：`u=0`（尾 `00`，sys=000, par=000）路径总权重 $= -2 + 0 - 2 = \mathbf{-4}$；`u=1`（尾 `11`，sys=111, par=101）路径总权重 $= +2 + 2 + 2 = \mathbf{+6}$。
  - 因此 $L_{\text{APP}} = (-4) - (+6) = \mathbf{-10}$（负号强力判为 `1`），外信息 $L_e = -10 - 0 - (-2) = \mathbf{-8}$。代码输出精确为 `-10.00000000` 和 `-8.00000000`！

#### 实验结果 E3a/b/c（Slide 09）
- **E3a & E3b（600,000 信息比特/点，1–5 dB，同一批信息帧、独立信道流）**：
  - 1 dB：BCJR `4.35e-2` vs Soft VA `4.34e-2`
  - 3 dB：BCJR `5.00e-3` vs Soft VA `3.52e-3`
  - 5 dB：BCJR `2.05e-4` vs Soft VA `1.07e-4`
  - **E3b 的两项差别**：用 RSC 内部递归序列 $r$ 驱动前馈 $(5,7)_8$，两路输出恰为 RSC 的 (parity, systematic)。信息输入的表示不同，信息位的误差权重也会变。BCJR 优化逐比特后验判决；软 Viterbi 选最大似然序列。E3b 同时改变编码器表示和译码目标。
- **E3c（非零先验接口验证）**：输入 `1011`，合成信道 LLR 的绝对值为 2.6（synthetic channel LLR magnitude），注入先验 $L_a=[1.4,-1.1,0.8,1.7]$。例如 $t=0$ 的 $L_{\mathrm{APP}}$ 从 `-12.8468` 变到 `-9.4775`，且 $L_e=-9.4775-1.4-(-2.6)=-8.2775$。

---

### 3.5 Part C：并行 Turbo 码、Encoder 2 归零设计决策与 E4/E5 结果（对应 Slide 10–12）

#### 系统结构与交织器约定
- 信息块长 $k=400$。使用固定种子 `59224015` 的 Fisher-Yates 洗牌生成置换表 $\pi$（保存于 `results/interleaver_pi.csv`）。
- **索引约定**：`pi[j]` 表示编码器 2 在时刻 $j$ 输入的是原始信息比特的第 `pi[j]` 位，即 $u_2[j] = u[\pi[j]]$。
- `make_turbo_obs_ordered` 的发射与信道采样顺序为 `sys → p1 → p2 → s_tail1 → p_tail1 → s_tail2 → p_tail2`。前三流各 400 个信息位置上的符号，四个尾流各 2 个符号。只有一份公共系统信息流。
- 共 $3k+8=1208$ 个符号，有效码率 $400/1208=0.331126$。Enc-2 尾相对仅 Enc-1 归零的帧增加 $4/1204=0.332\%$；两套尾相对无尾帧增加 $8/1200=0.667\%$。实验的幅度、LLR 和容量计算使用名义码率 $R=1/3$。
- Decoder 1 从 $L_{a1}=0$ 开始。Decoder 2 分别接收 $\pi(L_{e1})$ 作为先验 $L_{a2}$、$\pi(L_{\mathrm{sys}})$ 作为系统观测。各译码器另接各自的校验流，在末尾附上自己的两对系统/校验尾观测和两个零先验。$\pi^{-1}(L_{e2})$ 回馈 Decoder 1。最终将 Decoder 2 的 APP 用 `out[pi[j]] = app2[j]` 散射回原序，再按符号判决。

#### 两比特手算：一次 Turbo 迭代

原始 `10`、$\pi=[1,0]$，Enc-2 输入 `01`。Enc-1 输出 `sys=1001, par=1111`；Enc-2 输出 `sys=0111, par=0101`（其信息系统位由接收端交织得到）。每个合成信道 LLR 为 $+8$（0）或 $-8$（1）。

| 候选信息位（各译码器自身顺序） | Decoder 1 分数 | Decoder 2 分数 |
|---|---:|---:|
| `00` | −16 | −8.346406 |
| `01` | −8 | +63.653259 |
| `10` | +32 | −39.653259 |
| `11` | −8 | −15.653594 |

Decoder 1 的 `10` 路径四步各得 $+8$，总分 $+32$。令 $\operatorname{LSE}$ 对组内分数作 log-sum-exp，两位 APP 按 $(00,01)$ 对 $(10,11)$、$(00,10)$ 对 $(01,11)$ 分组，分别作差，得 `(−39.999665, +39.306853)`。扣除系统 LLR `(−8, +8)` 后交织，得 $L_{a2}$ ≈ `(+31.306853, −31.999665)`。

Decoder 2 的 `01` 路径四步信道项仍各得 $+8$；前两步分别再加 $31.306853/2$、$31.999665/2$，尾先验为 0，总分约 `+63.653259`。按同样的两套分组作差，APP 为 `(+79.306853, −71.999665)`。解交织为 `(−71.999665, +79.306853)`，判得 `10`。

#### 必考设计题：Encoder 2 归零策略（Design Claim，Slide 10）
- **问题本质**：交织可能改变 Enc-2 的尾前状态。在两比特例题中，Enc-1 状态 `11` 需尾比特 `01`，Enc-2 状态 `10` 需尾比特 `11`。
- **三种业界常见方案**：
  1. **不归零（Open / Unterminated）**：省 4 个尾符号，所有终态允许，用相同的终端对数权重（可全设为 0）。
  2. **咬尾（Tail-biting / Circular）**：首尾状态相连，无开销，但需要寻找循环初态并多次环绕译码，复杂度更高。
  3. **我们选择的方案——双编码器独立归零（Independent Termination）**：两个编码器各自用 $u=s_1\oplus s_2$ 计算自己的 2 个尾比特，并把各自的 2 个系统尾位 + 2 个校验尾位（每编码器 4 个符号，共 8 个）全部通过信道发出。
- **为什么这样选（优点 vs 代价）**：
  - **收益**：得到精确已知终态和匹配的对数边界 $\beta_T(00)=0,\;\beta_T(s\neq00)=-\infty$，避免使用开放网格的未知终态近似，并复用 Part B BCJR。现有结果是整块 BER，块尾逐位置 BER 有待单独比较。
  - **代价**：Enc-2 尾增加 4 符号（0.332%）；两套尾共增加 8 符号（0.667%）。

#### 实验结果 E4a、E4b 与 E5（Slide 11–12）
- **E4a（1 dB 迭代增益，300 块 = 120,000 信息比特，完全相同的数据与噪声采样，$C=0.4396 > 1/3$）**：
  - Iter 1：`7,307` 错（BER = `6.089e-2`）
  - Iter 2：`2,143` 错（BER = `1.786e-2`）
  - Iter 4：`453` 错（BER = `3.775e-3`）
  - Iter 8：**`174` 错（BER = `1.450e-3`）** → **误码直降 42 倍**，直接证明外信息交换的有效性！
- **E4b（速率 1/3 Turbo 8 次迭代 BER 曲线，0.5–1.5 dB，1,600 块 = 640,000 信息比特/点，容量 $C = 0.4029 \to 0.4787 > 1/3$）**：
  - 0.5 dB：`1.617e-2`（10,348 错）→ 0.7 dB：`7.114e-3` → 0.9 dB：`3.508e-3` → 1.1 dB：`1.333e-3` → 1.3 dB：`4.547e-4` → 1.5 dB：**`1.438e-4`（92 错，接近作业要求的 ~100 错量级）**。
  - **瀑布区 vs 错误平层（Waterfall vs Error Floor）**：仅在 1 dB 的窄区间（0.5→1.5 dB）内 BER 陡降超过 **2 个数量级（112 倍）**，呈现典型 Turbo 瀑布区；在当前 $k=400$ 与最高 1.5 dB 扫描范围内**尚未观察到高信噪比错误平层**（要测出平层需要更小 BER、更高 SNR 和更多块数，因为随机交织器在短块 $k=400$ 下最终会受限于低权重码字）。
  - **与 E3 对比注意**：E4b 在 1.5 dB 就达到了 $1.44\times 10^{-4}$，而 E3 单 RSC 在 5 dB 才 $2.05\times 10^{-4}$；但必须口头点出 E4b 码率更低（$1/3$ vs $1/2$）且用了双编码器 + 交织 + 迭代，不能当成纯译码器消融。
- **E5 Option 3（200,000 信息比特/点，即 500 个配对块）**：
  - Log-MAP 计算雅可比对数 $\max^*(a,b) = \max(a,b) + \ln(1 + e^{-|a-b|})$。Max-Log 在两个比特假设中都省去修正项，所得 APP 偏移方向可正可负。
  - 实测结果：
    - **1.5 dB**：Log-MAP `0.02739`（5,478 错）vs Max-Log `0.02835`（5,670 错），Log-MAP 少 192 错；
    - **3.0 dB**：Log-MAP `0.004825`（965 错）vs Max-Log `0.004850`（970 错），几乎重合。
  - **如何解读 5 个错的差距**：主路径占优时修正项可能变小。3.0 dB 的 965 与 970 是这 500 个配对块上的总数，尚不足以判断五错差距的显著性或推广算法排序。此预算的最佳点仍约 1,000 错，高于作业一般目标的约 100 错。

---

## 4. English Oral Exam Keywords & Spoken Phrases（高频英文关键词与答辩口语速查）

### 4.1 Project 1 — Core English Keywords

| English Keyword / Term | Quick Meaning & How to Use It in Your Oral Exam |
|---|---|
| **Unit average symbol energy ($E_s = 1$)** | All four constellations are normalized so the mean squared magnitude $\mathbb{E}[\|s\|^2] = 1$. |
| **Half-spacing ($a$)** | Half the distance between adjacent axis levels ($1, 1/\sqrt{2}, 1/\sqrt{10}, 1/\sqrt{42}$). |
| **Gray labeling / Gray coding** | Adjacent constellation points differ by exactly **1 bit** (reduces BER, leaves SER unchanged). |
| **Cartesian constellation** | Square QAM is a Cartesian product of two independent 1D PAM axes ($I$ and $Q$). |
| **Midpoint / axis slicing** | Independent 1D thresholding on $I$ and $Q$; mathematically identical to 2D Euclidean ML. |
| **Euclidean nearest-neighbor ML** | Under equal priors and i.i.d. AWGN, ML minimizes $\|r - s\|^2 = (r_I-s_I)^2 + (r_Q-s_Q)^2$. |
| **Exact SER (not BER approximation)** | Exact probability that $\ge 1$ bit in a symbol is wrong: $P_s = 1 - (1 - p_{\text{axis}})^2$. |
| **Perpendicular bisector / boundary shift** | Moving only the central $I$ boundary from $0$ to $+0.6a$ off the perpendicular bisector. |
| **Decision-cell Gaussian integration** | Numerically integrating the Gaussian CDF over each decision region (`< 3e-15` match). |
| **Fixed block length / optional-stopping bias** | Fixing $N = \lceil 100/P_{s,\min} \rceil$ before sampling avoids stopping early on lucky noise. |
| **Paired receive block** | Running Table 1 (ML) and Table 2 (shifted) on the **exact same** received samples. |
| **Partial report / private dependency** | Transparently marking noisy `sim-radio` rows `N/A` when private repo access was missing. |

### 4.2 Project 2 — Core English Keywords

| English Keyword / Term | Quick Meaning & How to Use It in Your Oral Exam |
|---|---|
| **Feedforward convolutional code $(5,7)_8$** | Rate-$1/2$, $K=3$, $m=2$, 4-state non-recursive encoder with free distance $d_{\text{free}} = 5$. |
| **Zero-tail termination** | Appending two `0` bits flushes the feedforward shift register back to state `00`. |
| **Add-Compare-Select (ACS) & traceback** | Viterbi keeps the lowest-metric **survivor path** per state and traces back from `00`. |
| **Hamming vs. squared Euclidean metric** | Hard VA counts bit mismatches; Soft VA sums $(y_i - x_i)^2$ to preserve amplitude reliability. |
| **Asymptotic vs. finite-BER coding gain** | Nominal $G_a = 10\log_{10}(R d_{\text{free}}) = 3.979\text{ dB}$ vs. measured $3.563\text{ dB}$ at $\text{BER}=10^{-4}$. |
| **Recursive Systematic Convolutional (RSC)** | Code $(1, 5/7)_8$ sends systematic $u$ directly and feeds back $r = u \oplus s_1 \oplus s_2$. |
| **State-dependent tail bits** | Feeding $u_{\text{tail}} = s_1 \oplus s_2$ forces $r=0$ twice so the recursive register ends in `00`. |
| **SISO (Soft-Input Soft-Output) BCJR** | Computes per-bit posterior $L_{\text{APP}}$ and extrinsic $L_e$ via forward $\alpha$ and backward $\beta$. |
| **LLR sign convention** | $L = \ln[P(u=0\mid y)/P(u=1\mid y)]$: **positive favors `0`**, **negative favors `1`**. |
| **Extrinsic information ($L_e$)** | $L_e = L_{\text{APP}} - L_a - L_{\text{sys}}$ removes the current bit’s direct prior and shared observation. |
| **Double counting / positive feedback** | Failure mode avoided by subtracting $L_a$ and $L_{\text{sys}}$ before sending soft messages. |
| **Step-wise log normalization** | Subtract the step maximum to control metric range. The common offset cancels in the APP. |
| **Log-MAP vs. Max-Log (Jacobian term)** | $\max^*(a,b) = \max(a,b) + \ln(1 + e^{-\lvert a-b\rvert})$. Max-Log drops the correction term. |
| **Pseudo-random interleaver ($\pi$)** | Fixed Fisher-Yates permutation (seed `59224015`, $k=400$): `pi[j]` = original index at Enc-2 time `j`. |
| **Independent Encoder 2 termination** | Required design claim: both RSCs append their own 2-bit tails ($3k+8=1208$) for exact $\beta_T(00)=0$. |
| **Waterfall region vs. error floor** | Steep $>2$-order BER drop in $0.5\text{–}1.5\text{ dB}$; no floor established yet at $1.5\text{ dB}$. |
| **Shannon capacity check ($C > R$)** | Every Monte Carlo point operates strictly below channel capacity ($C_{\text{BSC}}>0.5$, $C_{\text{AWGN}}>R$). |

### 4.3 Useful Spoken English Transitions During the Oral Exam

- **Pointing to a slide**: *"If we jump to Slide 07, you can see the exact E2 log-BER curves and the 3.563 dB coding gain."*
- **Explaining a formula cleanly**: *"Let me break down why that holds mathematically—on Slide 03, since square QAM is a Cartesian product..."*
- **Being transparent about `sim-radio`**: *"To be completely transparent, our GitHub login did not have read access to the private `sim-radio` repository, so we never fabricated radio measurements..."*
- **Distinguishing code vs. decoder (E3b / E4b)**: *"It's important not to read this as a decoder-only ablation because the underlying codes / rates differ..."*
- **Buying 3 seconds to think**: *"That's a great question—let me check the exact row on Slide 11 so I give you the precise number."*

---

## 5. English Oral Exam Q&A Bank（30 道考官高频英文提问与全英文示范回答）

> **使用方式**：所有问题与示范回答均为**纯英文口语风格**，直接照着念或改写成自己的话即可；每题标注了需要翻到的 **PPT 页码**。

### Part A — Project 1: Modulation, Detection & Verification (Q1–Q10)

**Q1. Why is `N0 = 1 / (k * gamma)`, and why does 16-QAM have a smaller `N0` than BPSK at the same `Eb/N0`?** *(Slide 03)*
> **With unit symbol energy, packing more bits into a symbol lowers the noise density at a fixed bit SNR.**
> Since $E_b=E_s/k=1/k$, $N_0=1/(k\gamma)$. At the same $\gamma$, 16-QAM uses one quarter of the BPSK $N_0$, and each real noise coordinate has variance $N_0/2$.

**Q2. How did you derive the scaling factors `1/sqrt(10)` for 16-QAM and `1/sqrt(42)` for 64-QAM?** *(Slide 03)*
> **I choose the half-spacing so the two axes together have average energy one.**
> 16-QAM gives $5a^2$ per axis from levels $\pm a,\pm3a$. For 64-QAM the levels $\pm a,\pm3a,\pm5a,\pm7a$ give $21a^2$ per axis, so $E_s=42a^2$.

**Q3. Why is independent I/Q midpoint slicing mathematically equivalent to 2D Euclidean ML detection?** *(Slide 03)*
> **The Euclidean cost splits into an I term and a Q term, so each axis can pick its nearest level independently.**
> The Cartesian grid contains every pair of levels. Common isotropic AWGN gives the Euclidean ML metric; equal priors then make MAP agree with ML.

**Q4. Explain your square-QAM SER formula. Why is it exact SER rather than a BER approximation, and does Gray coding affect SER?** *(Slide 03)*
> **A QAM symbol is correct only when both independent axis decisions are correct.**
> Two outer levels have one error tail each. The $L-2$ inner levels have two, so $p_{\mathrm{axis}}=2(1-1/L)Q(a/\sigma)$ and $P_s=1-(1-p_{\mathrm{axis}})^2$. Gray labeling changes bit errors per wrong symbol.

**Q5. Why isn't testing `detect(modulate(bits)) == bits` sufficient to verify your implementation?** *(Slide 04)*
> **A mapper and detector can share the same wrong labeling and still pass a loopback.**
> Swap both uses of I and Q, for example, and the original bits can still come back. A point-by-point external label reference exposes it.

**Q6. What specific bugs would your 86-point lookup check and energy check each catch?** *(Slide 04)*
> **Explicit axis lookups check labeling, while the independent energy calculation checks the shared scale.**
> `gold()` and the mapper both use `axis_scale()`. A shared scale error could pass the point lookup, but `mean_energy` on the full constellation would expose it.

**Q7. How did you verify that your theoretical SER formulas match the actual decision regions?** *(Slide 04)*
> **I integrated the Gaussian mass over every decision cell and compared that result with the closed form.**
> `integrated_ser()` averages the rectangular cell success probabilities and subtracts from one. The agreement is within `3e-15` for both ML and shifted predictions in the audit.

**Q8. Explain Table 2: why move the central I boundary to `+0.6a`, why reuse the exact same received block, and why keep Table 1's ML prediction?** *(Slide 04–05)*
> **I move one boundary, pair the received blocks to reduce comparison variance, and keep ML as the reference.**
> The crossing tails change from $q,q$ to $Q(1.6t),Q(0.4t)$ with $t=a/\sigma$. Some samples improve, but expected SER rises. The 16-QAM ratio at 12 dB is 35.6× in theory; the paired difference remains random.

**Q9. How did you select the fixed block lengths `N` (e.g., 41,872 for BPSK and 180,336 for 16-QAM), and why not stop when you hit 100 errors?** *(Slide 05)*
> **I fix the sample count before sampling so the lowest predicted SER still gives about one hundred errors.**
> Take $\lceil100/P_{s,\min}\rceil$ and round up to a multiple of $M$. The ML count check divides the deviation from $Np$ by $\sqrt{Np(1-p)}$; the report flags compatibility at $|z|\le4$.

**Q10. Why are the noisy radio measurement cells in your Project 1 report marked `N/A`?** *(Slide 05 & 14)*
> **The partial report has N/A cells because the private course-radio dependency was inaccessible.**
> The core audit and paired protocol are available. The identity `RecordingWire` verifies calls and receive-block reuse. The radio adapter, experiment CLI wiring, root tests and table generation remain pending.

---

### Part B — Project 2 Part A: Convolutional Code & Viterbi (Q11–Q15)

**Q11. Walk me through your Part A hand-worked example for feedforward `(5,7)_8`.** *(Slide 06)*
> **The terminated path for input ten wins with one hard mismatch and squared soft distance four.**
> Add tails `00`, giving `11 01 11 00`. The received word is `11 11 11 00`. Across candidates `00, 01, 10, 11` the hard costs are `6, 5, 1, 4` and the amplitude-one soft costs are `24, 20, 4, 16`.

**Q12. In your code, how does Add-Compare-Select (ACS) work, and how do you handle termination during traceback?** *(Slide 06 & 13)*
> **I keep the cheapest incoming branch per state and trace back from the known zero end state.**
> At the third pair, predecessors `00` and `01` compete for destination `00` with totals $4+2$ and $1+0$. Store predecessor `01` and input `0`. Discard the two tail inputs after traceback.

**Q13. In E2, why is hard-decision Viterbi actually worse than uncoded BPSK at 1–3 dB, whereas soft Viterbi wins everywhere?** *(Slide 07)*
> **At low SNR, hard slicing discards reliability just as coding has halved each coded bit’s energy.**
> Soft Viterbi keeps the real samples and wins at all five E2 points. At 5 dB, hard and soft yield 3,573 and 85 errors, a ratio of about 42.

**Q14. How did you calculate the 3.563 dB coding gain in E2, and why is it ~0.42 dB below the asymptotic bound?** *(Slide 07)*
> **I subtract the interpolated soft-decoder crossing from the theoretical uncoded crossing at BER ten to the minus four.**
> With the project’s Q approximation, the crossings round to 8.3984 and 4.8356 dB. Their unrounded difference gives 3.5629 dB. The nominal asymptotic $G_a=10\log_{10}(0.5\times5)=3.979$ dB uses free distance; additional error paths matter at finite BER.

**Q15. Why did you exclude the two tail bits from the BER denominator, and did you check Shannon capacity on E1 and E2?** *(Slide 07 & 13)*
> **The BER counts information bits only, and every E1 and E2 point passed its capacity check.**
> E1 uses $1-H_2(p)$. E2 uses the unconstrained Gaussian-input benchmark $\frac{1}{2}\log_2(1+2R\gamma)$, which is 1.029 bits per real use at 5 dB. A binary-input channel carries at most one bit per use. The check alone gives no finite-code distance to capacity.

---

### Part C — Project 2 Part B: RSC & Log-MAP BCJR (Q16–Q20)

**Q16. Why can't we terminate an RSC `(1, 5/7)_8` encoder by appending two zero bits like a feedforward code?** *(Slide 08 & 10)*
> **RSC feedback requires a state-dependent tail to shift in zero twice.**
> Choose $u=s_1\oplus s_2$ so that $r=u\oplus s_1\oplus s_2=0$, then recompute from the updated state. From `10` the two tail bits are `11` and the states are `10→01→00`.

**Q17. State your LLR sign convention and explain the formula `Le = Lapp - La - Lsys`.** *(Slide 08)*
> **Positive LLR favors zero, and the extrinsic message removes the current bit’s direct prior and systematic evidence.**
> Use $L=\ln(w_0/w_1)$; one bit contributes $(1-2b)L/2$ plus a common constant. `rsc_bcjr` computes $L_e=L_{\mathrm{APP}}-L_a-L_{\mathrm{sys}}$. Other positions can still affect the message.

**Q18. Walk me through your Part B single-bit hand calculation.** *(Slide 08)*
> **The single-bit example gives a posterior LLR of minus ten and an extrinsic LLR of minus eight.**
> For $L_{\mathrm{sys}}=(-2,-2,-2)$ and $L_{\mathrm{par}}=(-2,+2,-2)$, the two terminated scores are $-4$ and $+6$. Their log difference is $-10$, then subtract the zero prior and systematic $-2$.

**Q19. Why do you normalize `alpha` and `beta` at every time step in `rsc_bcjr`? Does that alter the final LLR?** *(Slide 08 & 13)*
> **Max-subtraction keeps the state metrics centered and leaves the final LLR unchanged.**
> Each time slice has a common offset, which cancels between the two APP log sums. In the worked example, $\alpha_1(00),\alpha_1(10)$ shift from $(-2,+2)$ to $(-4,0)$.

**Q20. In E3, why did `(5,7)` soft Viterbi achieve slightly lower BER than single-RSC BCJR, and what did E3c demonstrate?** *(Slide 09)*
> **E3b changes both the encoder’s information-bit representation and the decoder’s decision objective.**
> Driving feedforward $(5,7)_8$ with the RSC recursive bits gives its parity and systematic outputs in that order. BCJR makes bitwise MAP decisions, while Viterbi chooses the ML sequence. E3c uses synthetic channel LLR magnitude 2.6 and checks nonzero priors; the first APP shifts from `−12.8468` to `−9.4775`.

---

### Part D — Project 2 Part C, E4 & E5: Turbo Decoding & Ablation (Q21–Q26)

**Q21. Explain your interleaver convention and why you don't transmit a second interleaved copy of the systematic data bits.** *(Slide 10)*
> **The second decoder gathers the shared systematic LLRs in interleaved order, so one transmitted copy suffices.**
> `pi[j]` is the original index for Decoder 2 position `j`. The same gather applies separately to $L_{e1}$ to form $L_{a2}$.

**Q22. Defend your Encoder 2 termination policy. What were the alternatives, and what does your choice buy and cost?** *(Slide 10 & 14)*
> **Independent tails give Decoder 2 a known zero end state for four additional channel symbols.**
> At $k=400$, that is $4/1204=0.332\%$ more than an Enc-1-only tail frame; the effective rate is $400/1208$. The matched log boundary is $\beta_T(00)=0$ and $-\infty$ elsewhere. Open decoding allows all end states with equal log weights; tail-biting couples the start and end states.

**Q23. Why must the final Turbo hard decision use `L_APP` rather than `L_e` alone?** *(Slide 10)*
> **I make the final hard decision from the deinterleaved APP because it combines the available bit evidence.**
> The extrinsic output has already had the direct systematic and prior terms removed for message passing. In the mini-block, the original-order APP is `(−71.9997, +79.3069)`, which gives `10`.

**Q24. Explain your E4a and E4b results. Did you observe an error floor, and how does E4b compare to E3?** *(Slide 11)*
> **At one dB, Turbo iterations cut errors about forty-two-fold, and the SNR sweep shows a waterfall.**
> E4a falls from 7,307 to 174 errors on the same 300 blocks. E4b falls from `1.62e-2` to `1.44e-4` over 0.5–1.5 dB. The sweep does not establish an error floor; the comparison with E3 also changes the rate and code.

**Q25. Explain your E5 (Option 3) findings comparing Log-MAP and Max-Log BCJR.** *(Slide 12)*
> **Log-MAP retains the Jacobian correction, and on this paired run it recorded fewer errors at both points.**
> Across 200,000 information bits per point, the gaps were 192 errors at 1.5 dB and five at 3 dB. Dominant paths can make the correction small. These aggregate counts alone do not establish a significant five-error gap, and the best endpoint still had about a thousand errors.

**Q26. Derive the channel LLR formula `4 * sqrt(R) * gamma * y` used in Project 2.** *(Slide 13)*
> **The channel LLR is four times root rate, bit SNR and the received sample.**
> Expand the two Gaussian squared distances around amplitudes $\pm\sqrt R$. Their log ratio is $2\sqrt R\,y/\sigma^2$; with $\sigma^2=1/(2\gamma)$ this becomes $4\sqrt R\,\gamma\,y$.

---

### Part E — Code, Verification, AI Usage & Extensions (Q27–Q30)

**Q27. Where in your Rust codebase are the main algorithms implemented, and how do we reproduce the results?** *(Slide 13)*
> **Project 1 has a standalone core audit, and Project 2 has a fixed-seed local replay script.**
> Run `cargo test --locked --manifest-path tools/core-checks/Cargo.toml` from Project 1 for `modulate`, `detect`, theory and protocol checks. Its root test and four-scheme radio run are pending. Project 2’s `.\reproduce.ps1` runs Rust tests and the experiment runner, then regenerates the report. Decoders live in `src/lib.rs` and the harness in `src/main.rs`.

**Q28. Since you used AI tools (Codex/ChatGPT), how can you be sure the code isn't subtly wrong?** *(Slide 04, 06, 08, 10, 13)*
> **I compare the implementations with evidence that would fail if the same coding mistake were repeated.**
> Project 1 uses explicit label lookups, independent energy, 2D search and Gaussian-cell integration. Project 2 has hand checks for the Viterbi survivor, BCJR LLRs, and deinterleaved Turbo APPs.

**Q29. Why didn't Project 2 use `SimulatedRadio::awgn_loopback` either, and does that invalidate your Project 2 conclusions?** *(Slide 13 & 14)*
> **Project 2’s results are local evidence from a disclosed, fixed-seed real AWGN model.**
> The private course radio was unavailable. SplitMix64 and Box-Muller generate local noise with variance $N_0/2$ and transmit energy $E_c=R E_b$. The saved results characterize that harness. Course-radio reproduction remains separate work.

**Q30. If you had one more week to extend these projects, what would you do next?** *(Slide 14)*
> **I would finish course-radio integration and extend the Turbo sweep.**
> Wire the Project 1 adapter and CLI, pass the root test and regenerate tables. For Turbo, use more high-SNR blocks and measure BER by bit position.

---

### Part F — 6 Live Code & Derivation Drills (English)

**Drill 1. Map `110011` and decode a sample exactly on the shifted threshold.**
> **I split the word into Gray axes, recover their ranks, and count thresholds at or below the sample.**
> `110 XOR 011 XOR 001 = 100` and `011 XOR 001 = 010` give ranks 4 and 2, or $(+a,-3a)$. At $(0.6a,-3a)$ the shifted detector takes rank 4 on I and returns `110011`. Show `gray_to_rank` and `detect`.

**Drill 2. Why can the shifted detector fix a sample and still raise SER?**
> **The shift helps the left neighbor and hurts the right neighbor by more.**
> For $-a$ sent and $I=0.2a$, the shift fixes the decision. The excess is $Q(1.6t)+Q(0.4t)-2Q(t)$. With 120 ML errors and 100 expected at small $p$, $z\approx2$. Show `shifted_ser` and `z_from_ml`.

**Drill 3. Show two branches that compete for one Viterbi survivor.**
> **I add each branch cost to its predecessor’s metric and store the predecessor of the cheaper total.**
> For the third received pair `11`, `00→00` has total $4+2=6$, while `01→00` has $1+0=1$. Store `01` with input `0` and trace back from terminal `00`. Show `conv57_step` and `viterbi_hard`.

**Drill 4. Derive the factor of one half and perform one BCJR update.**
> **The two log weights are a common midpoint plus or minus half their log ratio.**
> With both LLRs $-2$, the $u=0$ branch `00→00` scores $-2$ and the $u=1$ branch `00→10` scores $+2$. Add $\alpha_0(00)=0$ to obtain the first forward metrics. Show `branch_log_weight` and `rsc_bcjr`.

**Drill 5. What does Decoder 2 receive, and what changes if it is left open?**
> **Decoder 2 gathers the shared systematic LLR and the prior separately.**
> With $\pi=[1,0]$, `(-8,+8)` becomes `(+8,-8)`. Append its tail observations and two zero priors. Open decoding uses equal terminal log weights. Terminating adds $4/1204=0.332\%$ in symbols. Show `make_turbo_obs_ordered` and `turbo_decode`.

**Drill 6. Which check would catch an AI-generated error in this function?**
> **The independent label and energy checks catch bugs a loopback can miss.**
> `gold()` exposes an I/Q swap and `mean_energy` exposes a shared `axis_scale()` error. `RecordingWire` checks control flow. Course-radio AWGN measurements are N/A.

---

## 6. 12-Number Quick Memory Card（考前速查）

1. **Project 1 星座半间距 $a$**：BPSK `1`，QPSK `1/√2`，16-QAM `1/√10`，64-QAM `1/√42`（全部 $E_s = 1$）。
2. **Project 1 审计规模**：共 **86** 个星座点（$2+4+16+64$）、**458** 比特、**0** 误码、**22** 项核心测试。
3. **Project 1 偏移和样本数**：$+0.6a$；16-QAM/12 dB 理论比值 **35.6×**。$N=41{,}872 / 20{,}964 / 180{,}336 / 76{,}800$。
4. **Project 2 公共设置**：$k=400$ 信息位，BER 不计尾位。E2 高斯输入容量值在 5 dB 为 1.029，二元上限为 1。
5. **Part A 手算例题**：`u=10` → 码字 `11 01 11 00` → 第 2 组翻成 `11` → 硬距离 **1**、软距离平方 **4.0** → 纠回 `10`。
6. **E2 编码增益**：$10^{-4}$ 处理论 8.3984 dB、软译码 4.8356 dB，未舍入交点差 **3.5629 dB**。名义渐近 **3.979 dB**。
7. **E2 5 dB 对比**：Hard VA `2.98e-3` vs Soft VA `7.08e-5`（软判决优 **42 倍**）。
8. **Part B 手算例题**：`u=1` 尾 `11`，路径权重 `u=0` 为 `-4`、`u=1` 为 `+6` → $L_{\text{APP}}=\mathbf{-10}$，$L_e = -10 - 0 - (-2) = \mathbf{-8}$。
9. **Part C 归零**：例题尾 `01` / `11`；帧长 1208，有效码率 $400/1208$。Enc-2 尾 +0.332%，两尾 +0.667%。
10. **E4a 迭代增益（1 dB）**：120,000 比特误码从 **7,307**（6.09%）→ 2,143 → 453 → **174**（0.145%），降 **42 倍**。
11. **E4b 瀑布区（8 次迭代，640k 比特/点）**：0.5 dB `1.62e-2` → 1.5 dB `1.44e-4`（92 错），1 dB 宽降超 2 个数量级。
12. **E5 配对 200k 比特/点**：Log-MAP / Max-Log 错数在 1.5 dB 为 5,478 / 5,670，3 dB 为 965 / 970。
