# 第 3 课：大数定律、中心极限定理与 Chernoff 界

> **本课学习范围**：Part 2 (p.21–34) i.i.d.、LLN、CLT、Markov/Chebyshev 不等式、MGF、Chernoff Bound 与大偏差理论  
> **直接对应作业**：**HW1 Problem 3 (20 pts)**（学完这一课，HW1 全部 100 分彻底打通！）  
> **建议耗时**：60 分钟

---

## 第一部分：大数定律 (LLN) 与中心极限定理 (CLT)

### 1.1 什么是独立同分布（i.i.d.）？
**Independent and Identically Distributed (i.i.d.)** 包含两个意思：
1. **Independent**：每次实验互不影响；
2. **Identically Distributed**：每次实验服从完全相同的概率分布（均值相同 $\mu$，方差相同 $\sigma^2$）。  
*(注意：同分布不代表每次结果一样，而是抽奖规则一模一样！)*

### 1.2 大数定律（Law of Large Numbers）：样本均值去哪了？
抛公平硬币（正面记 1，反面记 0，$E[X_i]=0.5$），样本均值 $\bar{X}_n = \frac{S_n}{n} = \frac{X_1+\cdots+X_n}{n}$ 的典型变化：

| 抛币次数 $n$ | 10 | 100 | 1,000 | 10,000 | 100,000 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 正面比例 $S_n / n$ | 70% | 56% | 51.2% | 50.17% | 50.039% |

**三种大数定律（PPT Part 2 p.22）**：
- **均方大数定律**：两两不相关 + 方差有统一上界 $\operatorname{Var}(X_i) \le c \implies \frac{S_n}{n} \xrightarrow{\text{m.s.}} \mu$。
- **弱大数定律（WLLN）**：i.i.d. + $E[|X_i|]<\infty \implies \frac{S_n}{n} \xrightarrow{\text{p.}} \mu$。
- **强大数定律（SLLN）**：i.i.d. + $E[|X_i|]<\infty \implies \frac{S_n}{n} \xrightarrow{\text{a.s.}} \mu$。

#### 均方大数定律 4 步核心证明（PPT Part 2 p.23，常考小证明！）
要证 $E\left[\left(\frac{S_n}{n}-\mu\right)^2\right] \to 0$：
1. $E\left[\frac{S_n}{n}\right] = \frac{1}{n}\sum_{i=1}^n E[X_i] = \mu$，所以均方误差刚好等于方差：$E\left[\left(\frac{S_n}{n}-\mu\right)^2\right] = \operatorname{Var}\left(\frac{S_n}{n}\right)$。
2. 利用方差缩放 $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$ 和两两不相关：
   $$\operatorname{Var}\left(\frac{S_n}{n}\right) = \frac{1}{n^2}\sum_{i=1}^n \operatorname{Var}(X_i) \le \frac{nc}{n^2} = \frac{c}{n} \xrightarrow{n\to\infty} 0$$
得证！（这也说明平均 $n$ 次独立测量，噪声方差直接缩小为原来的 $\frac{1}{n}$！）

---

### 1.3 中心极限定理（Central Limit Theorem）：平均值周围怎么抖动？
LLN 只说 $S_n/n \to \mu$，没说有限次实验时误差有多大、服从什么分布。CLT 给出答案：
设 $X_1, X_2, \dots$ i.i.d.，$E[X_i]=\mu$，$\operatorname{Var}(X_i)=\sigma^2 \in (0, \infty)$，则：
$$\boxed{\frac{S_n - n\mu}{\sigma\sqrt{n}} \xrightarrow{\text{d.}} N(0, 1)}$$

#### 把分子分母拆开，彻底看懂为什么要这样写！
1. **为什么要减 $n\mu$？** 因为 $E[S_n] = n\mu$，减掉它把均值拉回 $0$（**中心化 Centering**）。
2. **为什么要除以 $\sigma\sqrt{n}$？** 因为 $\operatorname{Var}(S_n) = n\sigma^2$，标准差是 $\sigma\sqrt{n}$，除以它把方差拉回 $1$（**标准化 Standardization**）。
3. **第 2 课的特征函数怎么一键证出 CLT？**（不妨设 $\mu = 0$，记 $Z_n = \frac{S_n}{\sigma\sqrt{n}}$）：
   - $\Phi_{Z_n}(u) = \left[\Phi_{X_1}\left(\frac{u}{\sigma\sqrt{n}}\right)\right]^n$；
   - 对 $e^{jvX_1} = 1 + jvX_1 + \frac{(jv)^2}{2}X_1^2 + o(v^2)$ 取期望：$\Phi_{X_1}(v) = 1 - \frac{\sigma^2 v^2}{2} + o(v^2)$；
   - 代入 $v = \frac{u}{\sigma\sqrt{n}}$ 得 $\Phi_{Z_n}(u) = \left[1 - \frac{u^2}{2n} + o(1/n)\right]^n \to e^{-u^2/2}$ = 标准正态特征函数！

#### 对比记住三种经典缩放（抛硬币 $P(X_i=\pm 1)=1/2$）

| 序列 | 对应定理 | 收敛结果 |
| :---: | :---: | :--- |
| $S_n = \sum_{i=1}^n X_i$ | 无缩放 | **四种收敛全不成立**（HW1 Q2） |
| $S_n / n$ | 大数定律 LLN | **四种收敛全成立**，极限为常数 $0$ |
| $S_n / \sqrt{n}$ | 中心极限定理 CLT | **仅依分布收敛**到 $N(0,1)$，其余三种不成立 |

---

## 第二部分：Markov 不等式、Chebyshev 不等式与 MGF

### 2.1 Markov 不等式：只知道平均值，怎么估尾概率上界？
**生活直觉**：10 个人总共只有 100 元（人均 $E[X] = 10$ 元），且没人欠钱（**必须非负 $X \ge 0$！**）。问拥有至少 50 元的人最多占多少比例？总钱才 100 元，最多只能有 2 个人有 50 元，所以比例最多 $2/10 = 0.2 = \frac{10}{50}$！

**定理**：若 $X \ge 0$，对任意 $a > 0$，
$$\boxed{P(X \ge a) \le \frac{E[X]}{a}}$$
**3 行证明**：用指示函数 $\mathbf{1}_{\{X\ge a\}}$。因为 $X\ge 0$，无论 $X\ge a$ 还是 $X < a$，恒有 $X \ge a\mathbf{1}_{\{X\ge a\}}$；两边取期望得 $E[X] \ge a P(X\ge a)$，同除以 $a$ 即得！

### 2.2 Chebyshev 不等式：从 Markov 推一步就出来
对任意均值 $\mu$、方差 $\sigma^2$ 的变量 $X$，虽然 $X-\mu$ 可能是负数，但平方 $(X-\mu)^2 \ge 0$ 一定非负！对它套 Markov：
$$P(|X - \mu| \ge \varepsilon) = P\big((X-\mu)^2 \ge \varepsilon^2\big) \le \frac{E[(X-\mu)^2]}{\varepsilon^2} = \boxed{\frac{\sigma^2}{\varepsilon^2}}$$

### 2.3 矩生成函数（Moment Generating Function, MGF）
把第 2 课的特征函数 $\Phi_X(u) = E[e^{juX}]$ 里的虚数 $j$ 拿掉，就是 **MGF**：
$$\boxed{M_X(t) = E[e^{tX}]}$$

| 对比项 | 特征函数 CF：$\Phi_X(u)=E[e^{juX}]$ | 矩生成函数 MGF：$M_X(t)=E[e^{tX}]$ |
| :--- | :--- | :--- |
| 指数类型 | 复数（模长恒为 1，永远有限） | 实数（可能发散为 $+\infty$，需注意定义域） |
| 独立相加性质 | $\Phi_{X+Y}(u) = \Phi_X(u)\Phi_Y(u)$ | $M_{X+Y}(t) = M_X(t)M_Y(t)$ |
| 为什么叫“矩生成” | 对 $e^{tX} = 1 + tX + \frac{t^2 X^2}{2!} + \cdots$ 求导并令 $t=0$ | $M_X'(0)=E[X]$，$M_X''(0)=E[X^2]$；$(\ln M_X)''(0)=\operatorname{Var}(X)$ |

#### 必背常见分布 MGF 表

| 分布 | $M_X(t)$ | 有限范围 |
| :--- | :--- | :--- |
| 常数 $c$ | $e^{tc}$ | $t\in\mathbb{R}$ |
| 伯努利 $\operatorname{Bern}(p)$ | $1 - p + pe^t$ | $t\in\mathbb{R}$ |
| **正态 $N(\mu, \sigma^2)$** | **$\exp\left(\mu t + \frac{1}{2}\sigma^2 t^2\right)$（必背！）** | $t\in\mathbb{R}$ |
| 指数 $\operatorname{Exp}(\lambda)$ | $\dfrac{\lambda}{\lambda - t}$ | $t < \lambda$ |
| 泊松 $\operatorname{Poi}(\lambda)$ | $\exp\big(\lambda(e^t - 1)\big)$ | $t\in\mathbb{R}$ |

#### 完整手推一遍高斯 MGF（彻底告别死记硬背！）
设 $Z \sim N(\mu, \sigma^2)$：
$$M_Z(t) = \int_{-\infty}^\infty e^{tz}\frac{1}{\sqrt{2\pi}\sigma}e^{-\frac{(z-\mu)^2}{2\sigma^2}}\,dz$$
把指数合并配方：
$$tz - \frac{(z-\mu)^2}{2\sigma^2} = -\frac{(z - \mu - \sigma^2 t)^2}{2\sigma^2} + \mu t + \frac{1}{2}\sigma^2 t^2$$
*(不信可以自己把右边第一项平方展开，交叉项刚好凑出 $+tz$！)*
把不含 $z$ 的常数因子 $\exp(\mu t + \frac{1}{2}\sigma^2 t^2)$ 提到积分外面，里面剩下的正好是 $N(\mu+\sigma^2 t, \sigma^2)$ 的完整概率密度积分，等于 $1$！因此：
$$\boxed{M_Z(t) = \exp\left(\mu t + \frac{1}{2}\sigma^2 t^2\right)}$$

---

## 第三部分：为什么需要 Chernoff Bound + HW1 Problem 3 完整解析（20 分）

### 3.1 数值震撼对比：Chebyshev vs Chernoff
对标准正态 $Z\sim N(0,1)$，估计右尾概率 $P(Z \ge c)$：
- Chebyshev 给出 $1/c^2$（按多项式慢慢衰减）；
- Chernoff 给出 $e^{-c^2/2}$（按**指数级暴跌**！）：

| 偏离倍数 $c$ | 1 | 2 | 3 | 4 | 5 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Chebyshev 上界 $1/c^2$ | 100% | 25% | 11.11% | 6.25% | 4.00% |
| **Chernoff 上界 $e^{-c^2/2}$** | **60.65%** | **13.53%** | **1.111%** | **0.0336%** | **0.00037%** |

相差一万倍！这就是为什么要先套一个指数函数 $e^{tZ}$ 再用 Markov 不等式！

### 3.2 HW1 Problem 3 原题
> **Original:**
> (a) Let $Z$ be a random variable with finite mean, whose MGF $M_Z(t) = E[e^{tZ}]$ is finite for every $t\ge 0$. Using Markov's inequality, prove:
> $$P\{Z \ge E[Z]+c\} \le e^{-t(E[Z]+c)} M_Z(t), \qquad c\ge 0,\ t\ge 0.$$
> (b) Let $Z \sim N(\mu, \sigma^2)$ where $\sigma > 0$. For each $c\ge 0$, find the optimized Chernoff bound in Part (a) and give an optimizing $t$.

### 3.3 逐步解析

#### 第 (a) 问：4 步推导（记住单独交待 $t = 0$！）
1. **当 $t = 0$ 时**：右边 $= e^0 M_Z(0) = 1 \cdot E[1] = 1$，而任何概率都 $\le 1$，直接成立！
2. **当 $t > 0$ 时**：因为函数 $x \mapsto e^{tx}$ 严格单调递增，所以不等式两边取指数事件完全等价：
   $$\{Z \ge E[Z] + c\} = \left\{e^{tZ} \ge e^{t(E[Z]+c)}\right\}$$
3. **检查 Markov 条件**：$Y := e^{tZ} > 0$ 永远非负，且阈值 $\alpha := e^{t(E[Z]+c)} > 0$！
4. **套用 Markov 不等式**：
   $$P\{Z \ge E[Z]+c\} = P\left\{e^{tZ} \ge e^{t(E[Z]+c)}\right\} \le \frac{E[e^{tZ}]}{e^{t(E[Z]+c)}} = e^{-t(E[Z]+c)} M_Z(t)$$
得证！

#### 第 (b) 问：代入高斯 MGF + 数值表理解“为什么选最优 $t$” + 求导求解
1. **代入已知量**：$E[Z] = \mu$，$M_Z(t) = \exp(\mu t + \frac{1}{2}\sigma^2 t^2)$：
   $$P\{Z \ge \mu + c\} \le e^{-t(\mu+c)} \cdot e^{\mu t + \frac{1}{2}\sigma^2 t^2} = \exp\left(\frac{1}{2}\sigma^2 t^2 - ct\right)$$
   *(看！$-\mu t$ 和 $+\mu t$ 完美抵消！)*
2. **为什么必须优化 $t$？** 拿 $c=2, \sigma^2=1$ 试几个不同的 $t \ge 0$，看上界 $e^{-2t + t^2/2}$ 的变化：

   | 参数 $t$ | 0 | 0.5 | 1.0 | 1.5 | **2.0** | 2.5 | 3.0 | 4.0 |
   | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
   | 上界 $e^{-2t+t^2/2}$ | 1.000 | 0.417 | 0.223 | 0.153 | **0.135** | 0.153 | 0.223 | 1.000 |

   选得太小或太大，上界都变松；只有挑准谷底 $t^* = 2$，上界才最紧！
3. **一般情形求最小值**：指数函数单调递增，最小化上界 $\iff$ 最小化指数里的二次函数
   $$g(t) = \frac{1}{2}\sigma^2 t^2 - ct \qquad (t \ge 0)$$
   求一阶导令为 $0$：
   $$g'(t) = \sigma^2 t - c = 0 \implies \boxed{t^* = \frac{c}{\sigma^2}}$$
   验证两点：
   - 二阶导 $g''(t) = \sigma^2 > 0$，确实是全局最小值点；
   - 因为 $c \ge 0, \sigma > 0$，所以 $t^* = \frac{c}{\sigma^2} \ge 0$，落在允许区间 $[0, \infty)$ 内！
4. **代回 $t^*$**：
   $$g(t^*) = \frac{1}{2}\sigma^2\left(\frac{c}{\sigma^2}\right)^2 - c\left(\frac{c}{\sigma^2}\right) = \frac{c^2}{2\sigma^2} - \frac{c^2}{\sigma^2} = -\frac{c^2}{2\sigma^2}$$
   所以最优 Chernoff 界为：
   $$\boxed{P\{Z \ge \mu + c\} \le \exp\left(-\frac{c^2}{2\sigma^2}\right)}, \qquad \text{最优参数 } t^* = \frac{c}{\sigma^2}$$

### 3.4 HW1 Problem 3 英文考试答题模板
> **(a)** For $t = 0$, the RHS is $e^0 M_Z(0) = 1 \ge P\{Z \ge E[Z]+c\}$. For $t > 0$, since $x \mapsto e^{tx}$ is strictly increasing and positive, applying Markov's inequality yields
> $$P\{Z \ge E[Z]+c\} = P\left\{e^{tZ} \ge e^{t(E[Z]+c)}\right\} \le \frac{E[e^{tZ}]}{e^{t(E[Z]+c)}} = e^{-t(E[Z]+c)} M_Z(t).$$
> **(b)** Since $Z \sim N(\mu, \sigma^2)$, we have $E[Z]=\mu$ and $M_Z(t) = \exp(\mu t + \frac{1}{2}\sigma^2 t^2)$. Substituting into (a) gives
> $$P\{Z \ge \mu + c\} \le \exp\left(\frac{1}{2}\sigma^2 t^2 - ct\right).$$
> Let $g(t) = \frac{1}{2}\sigma^2 t^2 - ct$ for $t \ge 0$. Setting $g'(t) = \sigma^2 t - c = 0$ gives $t^* = \frac{c}{\sigma^2} \ge 0$. Since $g''(t) = \sigma^2 > 0$, $t^*$ achieves the global minimum on $[0, \infty)$. Substituting $t^*$ yields the optimized Chernoff bound $\exp\left(-\frac{c^2}{2\sigma^2}\right)$.

---

## 第四部分：PPT 延伸速览 —— 样本均值的 Chernoff 界与大偏差理论

PPT Part 2 p.29–34 把单个变量推广到 $n$ 个 i.i.d. 变量的平均 $S_n/n$（$a > E[X_1]$）：
$$P\left(\frac{S_n}{n} \ge a\right) = P(e^{\theta S_n} \ge e^{n\theta a}) \le e^{-n\theta a}[M_{X_1}(\theta)]^n = \exp\Big(-n\big[\theta a - \ln M_{X_1}(\theta)\big]\Big)$$
定义 **速率函数（Rate Function）** $l(a) = \sup_{\theta\in\mathbb{R}}\{\theta a - \ln M_{X_1}(\theta)\}$，即得指数衰减上界 $P(S_n/n \ge a) \le e^{-n l(a)}$。
- **CLT vs 大偏差一句话区分**：CLT 看偏离均值 $O(1/\sqrt{n})$ 这种“小偏差”（用正态近似）；大偏差看偏离均值固定常数 $a - \mu > 0$ 这种“罕见大偏差”（概率以 $e^{-n l(a)}$ 指数级衰减）。

---

## 第五部分：第 3 课随堂自测（含详解）
1. **练习 1（CLT 计算）**：传感器独立测量 100 次，每次 $E[X_i]=10,\ \operatorname{Var}(X_i)=4$。用 CLT 近似求样本均值 $\bar{X}_{100} \ge 10.4$ 的概率（用 $\Phi$ 表示）。
2. **练习 2（指数分布 Chernoff 优化）**：设 $Z \sim \operatorname{Exp}(1)$（均值 $1$，$M_Z(t) = \frac{1}{1-t}$ 对 $t<1$）。用 Chernoff 界求 $P(Z \ge 1 + c)$（$c > 0$）的最优上界和最优 $t^*$。

**参考解析**：
1. $\bar{X}_{100} \approx N(10,\ 4/100) = N(10,\ 0.04)$，标准差 $\sqrt{0.04} = 0.2$。标准化：$P(\bar{X}_{100}\ge 10.4) \approx P\left(Z \ge \frac{10.4-10}{0.2}\right) = 1 - \Phi(2) \approx 2.28\%$。
2. 上界 $e^{-t(1+c)}\frac{1}{1-t} = \exp\big(-t(1+c) - \ln(1-t)\big)$（$0\le t < 1$）。对指数求导：$-(1+c) + \frac{1}{1-t} = 0 \implies 1-t = \frac{1}{1+c} \implies t^* = \frac{c}{1+c} \in (0,1)$！代回得最优上界 $(1+c)e^{-c}$！
