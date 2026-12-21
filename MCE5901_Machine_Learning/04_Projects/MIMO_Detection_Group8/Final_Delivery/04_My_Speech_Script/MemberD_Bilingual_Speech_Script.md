# Xi Luo (Member D) · Bilingual Speech Script

MCE 5901 · Group 8 · English speaking copy and Chinese rehearsal translation

Opening 0:00–1:20 · Closing 7:50–10:00 · Questions at 10:00

## Opening · Slides 1–2 · 1:20

### Slide 1 · 0:00–0:30 (~30s) · Project opening

**Spoken English**

Good morning. We’re Group 8. We studied how a MIMO receiver recovers eight bits from four overlapping signal streams. Our benchmark covers **97,500 samples**, **17 test conditions** and **five detectors**. One result stands out: when the channel estimate has ten percent error variance, our unfolded detector cuts BER by about **40%** relative to MMSE.

**中文逐段对照**

大家好，我们是第 8 组。我们研究 MIMO 接收机怎样从四路叠加的信号中恢复 8 个比特。这个基准包含 **97,500 个样本**和 **17 种测试条件**，共比较 **五种检测器**。当信道估计误差方差为 10% 时，展开式检测器的误码率比 MMSE 约低 **40%**。

**提示**  读完四个数字后稍停，翻到研究问题。

### Slide 2 · 0:30–1:20 (~50s) · Research question and handoff

**Spoken English**

Linear detectors are fast, and channel-estimation errors can carry through the solve. Exhaustive maximum likelihood is accurate, with a search that grows exponentially. DetNet inspired our unfolded gradient steps. OAMP-Net showed how to learn a few update scalars, and MMNet motivated our correlation test. We asked whether **24 parameters** could beat MMSE under imperfect CSI at about **20 times** the CPU speed of exhaustive ML. Yuxiang built and audited the dataset. Xingrun verified the conventional baselines. Yushi trained both learned models. I aligned the test conditions and measured runtime. Yuxiang, please show us how you built and verified the shared benchmark.

**中文逐段对照**

线性检测器速度快，求解时也可能放大信道估计误差。穷举最大似然法准确，搜索量会随天线数成指数增长。DetNet 启发我们展开梯度迭代，OAMP-Net 提供了学习少量更新标量的思路，MMNet 启发我们测试空间相关性。我们想知道，只用 **24 个参数**，能否在 CSI 不准时取得比 MMSE 更低的误码率，同时达到穷举 ML 约 **20 倍**的 CPU 速度。谢宇翔构建并校验数据，赵星润验证传统基线，郑与时训练两种学习模型，我对齐测试条件并测量耗时。接下来请谢宇翔介绍共用基准是怎样构建和校验的。

**提示**  指向四个成员的交付，再把话交给谢宇翔（A）。

<!-- pagebreak -->

## Closing Summary · Slides 10–12 · 2:10

### Slide 10 · 7:50–8:45 (~55s) · Accuracy across E1, E2 and E3

**Spoken English**

Thanks, Yushi. Start with E1 on the left. At zero dB, M1 edges out MMSE, **6.55% versus 6.86%**. As SNR rises, MMSE reaches **0.02%**, while M1 levels off near **2.3%–2.8%**. In E2, we fix SNR at ten dB and add CSI error. M1 leads at five percent, **3.90% versus 5.04%**. At ten percent, it is **5.85% versus 9.80%**, about **40% lower BER**. Finally, E3 keeps CSI accurate and correlates the antennas. At **ρ = 0.9**, M1 reaches **19.98%** against MMSE’s **12.42%**. M1 still beats ZF and M2 there, and this is where we would choose MMSE.

**中文逐段对照**

谢谢郑与时。先看左边的 E1。在 0 dB 时，M1 的误码率为 **6.55%**，略低于 MMSE 的 **6.86%**。信噪比提高后，MMSE 降到 **0.02%**，M1 则停在 **2.3%–2.8%** 左右。中间的 E2 将信噪比固定在 10 dB，再加入 CSI 误差。误差方差为 5% 时，M1 和 MMSE 分别是 **3.90%** 和 **5.04%**；到 10% 时，两者分别是 **5.85%** 和 **9.80%**，M1 相对低约 **40%**。右边的 E3 保持 CSI 准确，改为增加天线相关性。**ρ = 0.9** 时，M1 为 **19.98%**，MMSE 为 **12.42%**。M1 仍优于 ZF 和 M2，这时我们会选 MMSE。

**提示**  从左往右讲，每幅图停一拍。40% 对应约 3.95 个百分点。ρ 读作 “row”。

### Slide 11 · 8:45–9:25 (~40s) · Unified benchmark

**Spoken English**

On the same CPU at batch 256, M1 takes **0.97 µs per sample**, about **1.6 times** MMSE’s latency and **20.5 times faster** than ML at **19.90 µs**. M2 uses **4,600 times** as many parameters and **79 times** as many FLOPs. Moving from four to eight transmit antennas raises ML’s search from **256** to **65,536** candidates. That is a search-size comparison. On our RTX 5060, M2’s dense layers run faster than M1’s sequential updates, and M2 still has the highest BER.

**中文逐段对照**

同一 CPU 上，每批 256 个样本，M1 每个样本用 **0.97 µs**，约为 MMSE 耗时的 **1.6 倍**，速度约为穷举 ML（**19.90 µs**）的 **20.5 倍**。M2 的参数量和浮点运算量分别约为 M1 的 **4,600 倍**和 **79 倍**。发射天线从 4 根增至 8 根时，ML 的候选数从 **256** 增至 **65,536**。这是搜索规模的对比。RTX 5060 上，M2 的密集层比 M1 的逐层更新更快，M2 的误码率仍然最高。

**提示**  CPU 实测来自 4×4。GPU 备用数字为 M2 **0.91 µs**、M1 **5.50 µs**，均为 batch 256 的每样本耗时。

### Slide 12 · 9:25–10:00 (~35s) · Selection and Q&A

**Spoken English**

Our selection guide starts with the channel. For moderate or high CSI error, choose M1. With clean CSI or strong correlation, choose MMSE. For small arrays with enough compute, exhaustive ML gives the lowest observed BER. At this data budget, we would skip the plain MLP. Next we would train on correlated channels, test deeper unfolding at eight by eight, and use pilot-based channel estimates. Thank you. We’re happy to take questions.

**中文逐段对照**

选型先看信道条件。CSI 误差中等或偏大时选 M1，CSI 准确或天线强相关时选 MMSE。小阵列且算力充足时，穷举 ML 的实测误码率最低。按本实验的数据规模，不推荐普通 MLP。下一步，我们会加入相关信道训练，测试 8×8 下更深的展开结构，并采用基于导频的信道估计。谢谢大家，欢迎提问。

**提示**  沿表格读四种选择，再讲后续实验。10:00 转入答疑。

<!-- pagebreak -->

## Bilingual Q&A · Six answers, 15–25s each

### 1. Why can M1 beat MMSE under CSI mismatch after training on clean channels only?

M1 只用准确 CSI 训练，为什么在 CSI 有误差时仍能超过 MMSE？

**Spoken English**

M1 reuses the physical signal model and learns only three scalars per step. The learned damping limits the update, and tanh keeps the symbol estimate bounded. That helps under CSI error. At ten percent error variance, M1 reached **5.85% BER** versus **9.80% for MMSE**.

**中文答题思路**

M1 沿用物理信号模型，每步只学习三个标量。学习到的阻尼限制更新幅度，tanh 将符号估计约束在有限范围内。CSI 误差方差为 10% 时，M1 的 BER 为 5.85%，MMSE 为 9.80%。

**提示**  先讲结构，再讲数据。阻尼和有界投影与观察结果一致，但没有单独做消融来量化两者各自的贡献。5.85% 对 9.80% 是 BER，相对降幅约 40%。

### 2. Why does M1 leave an error floor when the channel estimate is accurate?

信道估计准确时，为什么 M1 仍有误码率平台？

**Spoken English**

M1 starts from zero and stops after eight first-order updates. When thermal noise becomes small, residual inter-stream interference dominates. MMSE can remove more of that interference on clean channels, and exhaustive ML observes zero errors from ten dB onward in our finite test.

**中文答题思路**

M1 从零开始，只做八步一阶更新。热噪声减小时，残余串扰成为主要误差。干净信道下 MMSE 能消除更多串扰，穷举 ML 在 10 dB 及以上的有限测试中未观察到错误。

**提示**  干净高信噪比下，主要问题从噪声转成残余串扰。每个条件测 40,000 比特；零次观测错误不是对真实 BER 为零的证明。

### 3. Why does M1 struggle at ρ = 0.9, and what would you change first?

为什么 M1 在 ρ = 0.9 时表现较差？优先做什么改进？

**Spoken English**

Highly correlated antennas produce nearly collinear channel columns. That worsens conditioning, so the eight updates tuned on independent channels converge too slowly. M1 reaches **19.98%**, versus **12.42%** for MMSE. I would first add correlated channels to training and hold out separate correlated channel IDs.

**中文答题思路**

高度相关的天线使信道矩阵各列接近共线，条件数变差。按独立信道训练的八步迭代收敛较慢。M1 的 BER 为 19.98%，MMSE 为 12.42%。优先加入相关信道训练，并按信道 ID 划分独立测试集。

**提示**  区分 CSI 估计误差和空间相关性。E3 的 CSI 是准确的，问题在于病态信道。提出训练改动时继续按 channel_id 隔离。

<!-- pagebreak -->

## Bilingual Q&A · Continued

### 4. Why deploy M1 at all if exhaustive ML wins on BER?

穷举 ML 的误码率最低，为什么还要部署 M1？

**Spoken English**

Exhaustive ML wins on BER in our 17 regimes. The case for M1 is cost: **0.97 µs** versus **19.90 µs** per sample on the same CPU. Moving from four to eight transmit antennas raises the 4-QAM search from **256** to **65,536** candidates.

**中文答题思路**

穷举 ML 在 17 种测试条件中 BER 最低。M1 的优势在计算成本，同一 CPU 上分别为 0.97 µs 和 19.90 µs 每样本。发射天线从 4 根增至 8 根时，4-QAM 穷举候选数从 256 增至 65,536。

**提示**  先承认穷举 ML 的准确率，再说明批处理耗时和候选数。8×8 是候选计数推导，本项目的速度实测来自 4×4。

### 5. What does M2 teach you, and why was it faster on your GPU?

M2 提供了什么对照信息？它在 GPU 上为什么更快？

**Spoken English**

The plain MLP has **110,472 parameters** and sees only **10,000 training vectors**. Its training loss fell while validation BER stayed near **17.7%**. On the RTX 5060, dense operations ran efficiently; M1’s sequential updates incurred more launch overhead. Faster GPU execution didn’t solve M2’s accuracy problem.

**中文答题思路**

普通 MLP 有 110,472 个参数，只见过 10,000 个训练向量。训练损失下降，验证 BER 仍约为 17.7%。RTX 5060 上密集矩阵运算效率较高，M1 的串行更新带来更多算子启动开销。

**提示**  分别解释泛化和硬件利用率。RTX 5060、batch 256：M2 为 0.91 µs，M1 为 5.50 µs。这个结论限定在本次实现与硬件。

### 6. How did you make the accuracy and latency comparisons fair?

如何保证误码率和耗时的对比公平？

**Spoken English**

All five detectors received identical held-out inputs, with no channel IDs shared across the train, validation and test splits. Each regime had **40,000 bits**. We cross-checked the conventional bits, replayed six learned checkpoints and used the same CPU and **batch size 256** for the timing comparison.

**中文答题思路**

五种检测器使用相同的测试输入。训练、验证和测试按信道 ID 隔离，每种测试条件包含 40,000 比特。我们逐比特核对传统检测器、重放六个学习模型检查点，并使用同一 CPU 和批大小 256 测量耗时。

**提示**  先说数据一致，再说验证和基准设置。每个传统检测器独立对照，六个模型检查点重放，均为零比特差异。主对比用同一 CPU 的批处理每样本耗时。
