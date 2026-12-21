# Sionna PHY 4×4 QPSK 数据集卡（数据说明、口径澄清与处理规范）

> **数据集编号**：`MCE5901-SionnaPHY-MIMO4x4-QPSK-v1`  
> **规模与格式**：**3,640,000** 条独立传输向量 · **39** 个未压缩 `.npz` 分片（`ZIP_STORED`） · 总计约 **1.38 GB**（最大单文件约 38 MB）  
> **核心定位**：直接服务于 MCE 5901 题目 3（信道估计不准时的 4×4 QPSK MIMO 检测）。每个分片同时封装检测器输入、真值标签与审计字段，按训练 / 验证 / 35 个受控测试条件独立切分，只依赖 NumPy 即可直接读取。

---

## 1. 文件总览与快速入口

| 文件 / 目录 | 样本量 | 覆盖条件 | 用途 |
| --- | ---: | --- | --- |
| [train_clean.npz](train_clean.npz) | 60,000 | $\rho=0, \varepsilon=0$，$E_b/N_0 \sim \mathcal{U}(0, 20)\text{ dB}$ | 训练主模型（`M1-5`、`M1-10`） |
| [validation_clean.npz](validation_clean.npz) | 10,000 | 同上（独立种子 `62002`） | 选早停轮次、选 `Fixed-5/10` 固定参数 |
| [train_mixed.npz](train_mixed.npz) | 60,000 | $\rho=0$，$\varepsilon \in \{0, 1\%, 5\%, 10\%\}$ 等概率（各约 25%） | 训练混合误差对照模型（`M1-mixed`） |
| [validation_mixed.npz](validation_mixed.npz) | 10,000 | 同上（独立种子 `62004`） | 为 `M1-mixed` 选早停轮次 |
| [test/rho00_nmse05_ebn0_10dB.npz](test/rho00_nmse05_ebn0_10dB.npz) | 100,000 | 独立信道、5% 估计误差、10 dB | 报告与汇报的核心对比点 |
| [test/](test) 全部 35 个分片 | 3,500,000 | 5 档 $E_b/N_0 \times$（4 档 NMSE + 3 档相关系数） | 全部正式评测结果（每条件 80 万比特） |

文件命名直接编码实验条件：例如 `rho00_nmse05_ebn0_10dB.npz` 表示 $\rho=0.00$、$\text{NMSE}=5\%$、单流 $E_b/N_0=10\text{ dB}$；`rho90_nmse00_ebn0_20dB.npz` 表示 $\rho=0.90$、完美 CSI、$20\text{ dB}$。

---

## 2. 关键物理口径与定义澄清（小组对接必读）

无线通信实验中，很多看似矛盾的数字往往源于**功率归一化口径**或**比特映射规则**不一致。本数据集采用以下统一、无歧义的口径：

### 2.1 单流 $E_b/N_0$ 与接收天线总 SNR 的 9.03 dB 关系
- 每根发射天线发送单位能量的 QPSK 符号：$E_s = \mathbb{E}[|x_k|^2] = 1$。
- 每个 QPSK 符号携带 2 个比特，故每比特能量 $E_b = E_s / 2 = 0.5$。
- 给定横轴标注的单流 $E_b/N_0 = \eta\text{ (dB)}$，每根接收天线的复噪声功率为：
  $$N_0 = 0.5 \times 10^{-\eta/10}$$
  其中噪声实部与虚部独立服从 $\mathcal{N}(0, N_0/2)$。
- **容易混淆的点**：由于 4 根发射天线同时发送，且每条信道路径平均功率 $\mathbb{E}[|H_{ij}|^2]=1$，每根接收天线收到的有用信号平均总功率为 $\mathbb{E}[|(\mathbf{H}\mathbf{x})_i|^2] = 4$。因此每根接收天线的平均总信噪比为：
  $$\text{SNR}_{\text{rx}} = \frac{4}{N_0} = \frac{4}{0.5 \times 10^{-\eta/10}} = 8 \times 10^{\eta/10} \implies \text{SNR}_{\text{rx}}\text{ (dB)} = \eta + 10\log_{10}(8) \approx \eta + 9.03\text{ dB}$$
  独立统计脚本 `profile.json` 实测全集该差值为 **9.033 dB**，与理论严格吻合。所有图表横轴统一标注为**单流 $E_b/N_0$（dB）**。

### 2.2 QPSK 比特映射规则
由 `sionna.phy.mapping.Mapper('qam', 2)` 生成，符号幅值 $a = 1/\sqrt{2} \approx 0.7071$，两个比特分别控制实部和虚部符号（0 为正，1 为负）：

| 发送比特 `(b0, b1)` | 实部 `Re(x)` | 虚部 `Im(x)` | 对应 QPSK 复符号 $x$ | 判决规则 |
| :---: | :---: | :---: | :---: | --- |
| `00` | $+a$ | $+a$ | $+0.7071 + 0.7071j$ | $\text{Re}(z) \ge 0,\; \text{Im}(z) \ge 0$ |
| `01` | $+a$ | $-a$ | $+0.7071 - 0.7071j$ | $\text{Re}(z) \ge 0,\; \text{Im}(z) < 0$ |
| `10` | $-a$ | $+a$ | $-0.7071 + 0.7071j$ | $\text{Re}(z) < 0,\; \text{Im}(z) \ge 0$ |
| `11` | $-a$ | $-a$ | $-0.7071 - 0.7071j$ | $\text{Re}(z) < 0,\; \text{Im}(z) < 0$ |

### 2.3 信道模型、估计误差 NMSE 与空间相关
- **信号链路**：$\mathbf{y} = \mathbf{H}_{\text{true}}\mathbf{x} + \mathbf{n}$，$\mathbf{n} \sim \mathcal{CN}(\mathbf{0}, N_0 \mathbf{I}_4)$。
- **独立瑞利信道（$\rho=0$）**：$\mathbf{H}_{\text{true}}$ 的 16 个元素独立同分布于 $\mathcal{CN}(0, 1)$（实部与虚部方差各为 0.5）。
- **空间相关信道（$\rho \in \{0.3, 0.6, 0.9\}$）**：采用双端 Kronecker 模型 $\mathbf{H}_{\text{true}} = \mathbf{R}^{1/2}\mathbf{G}\mathbf{R}^{1/2}$，其中 $[\mathbf{R}]_{ij} = \rho^{|i-j|}$，$\mathbf{G}$ 元素 i.i.d. $\mathcal{CN}(0, 1)$。
- **信道估计误差（NMSE）**：接收机拿到的估计信道为 $\hat{\mathbf{H}} = \mathbf{H}_{\text{true}} + \mathbf{E}$，其中 $E_{ij} \sim \mathcal{CN}(0, \varepsilon)$ 与 $\mathbf{H}_{\text{true}}, \mathbf{x}, \mathbf{n}$ 独立。因为 $\mathbb{E}[\|\mathbf{H}_{\text{true}}\|_F^2] = 16$、$\mathbb{E}[\|\mathbf{E}\|_F^2] = 16\varepsilon$，故 $\text{NMSE} = \mathbb{E}[\|\mathbf{E}\|_F^2]/\mathbb{E}[\|\mathbf{H}_{\text{true}}\|_F^2] = \varepsilon$。当 $\varepsilon=0$ 时直接令 $\hat{\mathbf{H}}=\mathbf{H}_{\text{true}}$。

---

## 3. 字段定义与信息防火墙（谁能看到什么）

在项目目录执行 `python src/mimo_dataset.py` 可查看 32 条样本批次示例，或直接用 NumPy 读取：

```python
import numpy as np

with np.load("data/test/rho00_nmse05_ebn0_10dB.npz", allow_pickle=False) as shard:
    H_hat = shard["H_hat"][:32]  # (32, 4, 4) complex64
    y = shard["y"][:32]          # (32, 4)    complex64
    N0 = shard["N0"][:32]        # (32,)      float32
    bits = shard["bits"][:32]    # (32, 4, 2) uint8
```

| 字段 | 单条形状与类型 | 物理含义 | 信息权限边界（防火墙） |
| --- | --- | --- | --- |
| `H_hat` | `(4, 4)` `complex64` | 接收机估计信道 $\hat{\mathbf{H}}$（行=接收天线，列=发射天线） | **所有检测器的输入** |
| `y` | `(4,)` `complex64` | 4 根接收天线的复基带接收向量 | **所有检测器的输入** |
| `N0` | 标量 `float32` | 每根接收天线的复噪声功率 | **仅 MMSE 检测器使用**（学习型/ZF/穷举不使用） |
| `x` | `(4,)` `complex64` | 4 个单位能量 QPSK 发送符号 | **仅用于训练阶段 MSE 损失监督** |
| `bits` | `(4, 2)` `uint8` | 发送的 8 个比特（最后一轴为实部、虚部） | **仅用于验证/测试阶段计算 BER 与独立复核** |
| `H_true` | `(4, 4)` `complex64` | 仿真器生成的真实信道 $\mathbf{H}$ | **严格隔离**：仅用于生成与三道审计，任何检测器不可见 |
| `noise` | `(4,)` `complex64` | 实际叠加的复高斯噪声 $\mathbf{n}$ | **严格隔离**：仅用于验证链路等式与统计核对 |
| `ebn0_db`、`nmse`、`rho` | 各为标量 `float32` | 样本所属条件参数 | 仅用于分组统计（注：`review_experiment.py` 补充实验里将 `nmse` 传给校准 MMSE 作为上界参照，单独标注） |
| `sample_id` | 标量 `uint32` | 全局唯一编号（`0` 到 `3,639,999`） | 仅用于分片追踪、去重与单样本溯源 |

---

## 4. 数据处理全链路澄清（为什么“零清洗”，实际做了哪些处理）

面向常规机器学习任务，读者通常会追问“有没有做缺失值填补、离群值剔除、特征缩放或防泄露切分”。针对本通信检测任务，我们把所有数据处理决策明确梳理如下：

1. **为什么执行“零清洗 / 零剔除 / 零插补”（`discarded_or_imputed_samples = 0`）？**  
   强噪声、深衰落、高条件数信道（例如 $\rho=0.9$ 时中位条件数达 62.6）以及较大的信道估计偏差并不是“脏数据”，而是无线链路客观存在的尾部工况。若按传统异常值思路剔除或截断，反而会人为美化误码率、破坏通信评测的真实性。因此全集 364 万条样本全部原样保留。
2. **离线存储与数值精度处理**  
   - 所有分片按 `ZIP_STORED`（非压缩）封装为 `.npz`，单文件不超过 38 MB，既便于按条件按需加载，也避免加载大文件时的解压开销与内存峰值。
   - 存储与检测推理统一采用 `complex64` / `float32`（单精度），使所有传统检测器与学习型检测器在完全相同的数值精度下对比；`float64` 仅用于生成时的 $N_0$ 计算、链路残差核验，以及单元测试中对穷举搜索的独立交叉验证。
3. **防数据泄露的硬隔离处理**  
   - 39 个分片分别绑定唯一随机种子（训练/验证 `62001–62004`，35 个测试条件 `63001–63035`），且 `np.random.SeedSequence([seed, 5901])` 与 Sionna `config.seed` 同步设定。
   - 全局 `sample_id` 连续且无重叠；独立审计确认跨所有训练、验证、测试分片的重复信道数为 **0**、重复接收向量数为 **0**。
4. **模型端的在线特征归一化处理**  
   - 不对输入 $\mathbf{y}$ 或 $\hat{\mathbf{H}}$ 做会破坏信号/噪声比例的全局标准化（Z-score 会扭曲 MMSE 中的 $N_0$ 与 QPSK 星座尺度）。
   - 在迭代/展开检测器内部，每条样本动态计算信道总能量 $c = \max(\|\hat{\mathbf{H}}\|_F^2, 10^{-8})$，并以 $\alpha_t / c$ 缩放梯度步长，使迭代步长对信道衰落幅度保持尺度不变，防止强信道下过冲、弱信道下停滞。
5. **相较早期小组提案（Proposal）的数据规模升级说明**  
   - 11 月 11 日提交的 Proposal 初步基线为每测试条件 2,000 条样本（共 70,000 条测试向量）。为消除高信噪比区间的统计抖动，正式版将每个测试条件扩增 50 倍至 **100,000 条（800,000 比特）**，使 1% BER 附近的抽样波动收窄至约 ±0.03 个百分点；同时新增了 `train_mixed` / `validation_mixed` 分片以及 `verify_dataset.py`、`profile_dataset.py` 两套独立审计程序。

---

## 5. 来源调研与仿真器配置

对照过两个常用公开来源：
- [DeepMIMO](https://github.com/DeepMIMO/DeepMIMO/blob/main/docs/quickstart.md) 提供射线追踪场景与信道矩阵，适合扩展真实几何场景相关信道，但不自带发送比特、接收向量和受控 NMSE 估计误差。
- [MMNet](https://github.com/mehrdadkhani/MMNet) 提供与大规模 MIMO 检测论文配套的信道资源与检测代码，但不覆盖本项目 35 个单因子受控测试网格。

因此我们使用公开发表的开源物理层库 [NVIDIA Sionna PHY 2.2.0](https://nvlabs.github.io/sionna/v2.2.0/phy/api/channel/wireless/flat_fading.html)（参考 [Hoydis 等, 2022](https://arxiv.org/abs/2203.11854)）在 CPU 上构建端到端链路，依次调用 `Mapper('qam', 2)`、`GenerateFlatFadingChannel(4, 4)`、`KroneckerModel`、`ApplyFlatFadingChannel` 和 `AWGN`，每条样本独立抽取信道与比特。

> **关于为何选用 NVIDIA Sionna（且在 CPU 上运行）的澄清**：在平坦瑞利信道下，Sionna 与写对的纯 NumPy 在数学分布上等价，并不因为“NVIDIA”或 GPU 算力而凭空更准。选用它的原因是：① 用行业公认的标准物理层组件避免手写复高斯归一化、格雷码映射与 Kronecker 相关矩阵时的隐蔽系数错误；② 便于后续扩展至导频估计、LDPC 编码与 3GPP 信道；③ 固定在 CPU 上配合随机种子运行可确保不同机器上逐字节确定性复现。数据准确性最终由下方三道脱离仿真器的独立核对证明。

---

## 6. 三道独立质量与理论核对

### 第一道：全量逐条完整性审计（`src/verify_dataset.py` → [quality.json](quality.json)）
- 覆盖全部 **39** 个文件、**3,640,000** 条样本，校验每个文件的字节数、SHA-256（记录在 [manifest.json](manifest.json)）与未压缩结构。
- 结果：**0** 非有限值、**0** 重复 `sample_id`、**0** 精确重复信道、**0** 比特映射错误、**0** 剔除或插补样本。
- 独立以双精度复算 $\mathbf{y} = \mathbf{H}_{\text{true}}\mathbf{x} + \mathbf{n}$，全集最大绝对残差仅 **$1.27 \times 10^{-6}$**（单精度舍入误差量级）；各分片实测复噪声功率与设定 $N_0$ 之比均落在 **[0.996, 1.010]** 之间；比特 1 的比例落在 **[0.4985, 0.5015]** 之间。

### 第二道：确定性重生成核对（`src/verify_dataset.py --replay`）
按清单记录的固定种子重新生成 3 个代表分片（`train_mixed.npz`、`test/rho00_nmse05_ebn0_10dB.npz`、`test/rho90_nmse00_ebn0_20dB.npz`），全部 11 个字段与已保存文件**逐元素完全一致**。

### 第三道：不依赖仿真器的独立统计与理论公式核对（`src/profile_dataset.py` → [profile.json](profile.json)）

| 检查项 | 理论 / 设定目标 | 实测结果 |
| --- | --- | --- |
| 信道平均功率 $\mathbb{E}[\|H_{ij}\|^2]$ | 1.000 | 各文件在 0.995–1.004 之间 |
| 信道幅度平方与指数分布 / 相位与均匀分布最大 KS 偏差 | 接近 0 | 0.0031 / 0.0029 |
| 接收天线总 SNR 与单流 $E_b/N_0$ 之差 | 9.031 dB | 全集均值 9.033 dB |
| 归一化噪声峰度（复高斯理论值为 3） | 3.000 | 各文件在 2.987–3.016 之间 |
| 实测估计误差 NMSE（1% / 5% / 10%） | 1% / 5% / 10% | 0.999%–1.001% / 4.99%–5.01% / 9.99%–10.02% |
| 实测相邻天线相关系数（0.3 / 0.6 / 0.9） | 0.300 / 0.600 / 0.900 | 与设定值偏差均 < 0.001 |
| 信道矩阵条件数中位数（$\rho=0 / 0.3 / 0.6 / 0.9$） | 随 $\rho$ 递增 | 7.4 / 8.8 / 15.2 / 62.6 |
| 噪声与信号、误差与信道的线性相关上限 | 0（相互独立） | 0.0069 / 0.0015 |
| 跨全集重复出现的接收向量数 | 0 | **0**（训练/验证/测试严格无重叠） |
| 混合训练集四档 NMSE 占比 | 各 25% | 24.78%–25.18% |

**教科书闭式公式交叉验证**：对 4×4 独立瑞利信道，ZF 检测器每路等效单分集瑞利衰落，其理论误码率闭式公式为 $\text{BER}_{\text{ZF}}(\gamma) = \tfrac{1}{2}\big(1 - \sqrt{\gamma/(1+\gamma)}\big)$，其中 $\gamma = 10^{(E_b/N_0)/10}$。在测试分片上实测 ZF：

| 单流 $E_b/N_0$ | 理论闭式公式 | 数据实测 | 偏差（单位：标准误） |
| ---: | ---: | ---: | ---: |
| 0 dB | 14.645% | 14.611% | −0.63 |
| 5 dB | 6.418% | 6.471% | +1.33 |
| 10 dB | 2.327% | 2.319% | −0.30 |
| 15 dB | 0.772% | 0.759% | −0.95 |
| 20 dB | 0.248% | 0.241% | −0.83 |

五档全部落在 1.4 个标准误以内。只要信道分布、噪声功率 $N_0$ 或 QPSK 比特映射任意一处出错，实测值都无法落在这条解析曲线上。

---

## 7. 数据与实验假设局限声明

本数据集已通过全部一致性与理论核对，但以下 7 条建模边界在报告、PPT 和答辩中应主动、透明声明：

1. **加性独立高斯 CSI 误差假设**：$\mathbf{E}$ 直接按固定方差 $\varepsilon$ 独立叠加，不随 $E_b/N_0$ 改善；而真实导频信道估计在信噪比越高时误差越小。采用固定 $\varepsilon$ 是为了在单因子实验中把“估计误差”与“加性噪声”解耦，但与导频链路存在模型差距。
2. **相关性与 CSI 误差未交叉测试**：35 个测试条件包含“独立信道 × 4 档 NMSE（20 个）”和“完美 CSI × 3 档相关系数（15 个）”，未包含“既强相关又估不准”的组合条件。
3. **训练集与验证集仅含独立信道（$\rho=0$）**：因此 $\rho \in \{0.3, 0.6, 0.9\}$ 测的是学习型检测器在**分布外（out-of-distribution）**条件下的泛化/失效表现。
4. **混合训练集误差档位与测试集同域**：`train_mixed` 使用的 $\{0, 1\%, 5\%, 10\%\}$ 与测试集四档相同，未测试未见过的中间或更高误差档位。
5. **验证集规模为 10,000 条（80,000 比特）**：在约 1% 误码率处存在约 ±0.07 个百分点的抽样波动（正式打分全部使用 100,000 条/条件的测试集，波动约 ±0.03 个百分点）。
6. **无信道编码且为静态平坦衰落**：不含 LDPC/Polar 等纠错编码，也不含多普勒时变或频率选择性多径。
7. **纯仿真数据与审计存储开销**：未用实测硬件信道验证；因保留了仅用于核验的 `H_true` 与 `noise` 字段，磁盘总占用约 1.38 GB。

---

## 8. 复现与重新生成命令

仅校验和读取现成数据只需 NumPy；如需从零重生成全套 39 个分片，安装额外 PHY 依赖后运行：

```powershell
python -m pip install -r requirements-sionna.txt
python -m pip install --no-deps sionna==2.2.0
python src/generate_sionna_dataset.py --out data_reproduced
python src/verify_dataset.py --data data_reproduced --replay
python src/profile_dataset.py --data data_reproduced
```

> 注：`--no-deps` 仅用于安装 Sionna wheel，其本链路所需依赖已在 `requirements-sionna.txt` 中提供。完整实验复算与已知 NMSE 的校准对照入口为 `python src/review_experiment.py`（结果写入 [review.json](../results/review.json)）。
