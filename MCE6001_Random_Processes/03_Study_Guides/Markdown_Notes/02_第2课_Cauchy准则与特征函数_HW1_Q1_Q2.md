# 第 2 课：Cauchy 收敛准则与特征函数

> **本课学习范围**：Part 2 (p.14–20, 25) Cauchy 准则、随机级数、特征函数与 Lévy 连续性定理  
> **直接对应作业**：**HW1 Problem 1 (10 pts)**、**HW1 Problem 2 (30 pts)**（合计 40 分）  
> **建议耗时**：75 分钟

---

## 第一部分：Cauchy 收敛准则（不知道极限是谁，怎么判收敛？）

### 1.1 为什么我们需要 Cauchy 准则？
回忆第 1 课的均方收敛定义：$\lim_{n\to\infty} E[(X_n - X)^2] = 0$。  
这里有一个致命问题：**你必须先猜出极限 $X$ 长什么样！**  
假如老师给你一串随机变量累加和：
$$S_n = X_1 + \frac{X_2}{2} + \frac{X_3}{3} + \cdots + \frac{X_n}{n}$$
问你 $S_n$ 存不存在均方极限。你根本写不出 $X$ 的表达式，怎么算 $E[(S_n - X)^2]$？  
**Cauchy 准则的威力就在于：完全不需要知道极限是谁，只需看“越往后，任意两项之间是不是越贴越近”！**

### 1.2 从普通数列看懂 Cauchy 准则 + 经典陷阱
先看普通数列 $x_n = \frac{1}{n}$（假装不知道它收敛到 0），观察排在后面的两项 $x_n, x_m$：

| $n$ | $m$ | $x_n$ | $x_m$ | 两者差距 $|x_m - x_n|$ |
| :---: | :---: | :---: | :---: | :---: |
| 1 | 2 | 1 | 0.5 | 0.5 |
| 10 | 20 | 0.1 | 0.05 | 0.05 |
| 100 | 200 | 0.01 | 0.005 | 0.005 |
| 1000 | 2000 | 0.001 | 0.0005 | 0.0005 |

越往后任意两项差距都趋于 0：$\lim_{m,n\to\infty} |x_m - x_n| = 0$。

> **千万别踩的陷阱：只看相邻两项 $|x_{n+1} - x_n| \to 0$ 是绝对不够的！**  
> 反例：$x_n = \ln n$。相邻差 $\ln(n+1) - \ln n = \ln(1 + 1/n) \to 0$，但 $\ln n \to +\infty$ 根本不收敛！因为取 $m = 2n$ 时，$|x_{2n} - x_n| = \ln(2n) - \ln n = \ln 2 \not\to 0$！  
> 反过来说：如果**连相邻两项的差都不趋于 0**，那一定立刻否定 Cauchy 条件！

### 1.3 随机变量的三种 Cauchy 准则（PPT Part 2 p.15–18）

| 收敛方式 | 需要知道极限 $X$ 的定义 | 不需要知道极限的 Cauchy 判据 |
| :--- | :--- | :--- |
| **a.s.** | $P(\lim_{n\to\infty} X_n = X) = 1$ | $P(\lim_{m,n\to\infty} |X_m - X_n| = 0) = 1$ |
| **m.s.** | $E[(X_n - X)^2] \to 0$ | $E[X_n^2]<\infty$ 且 $\lim_{m,n\to\infty} E[(X_m - X_n)^2] = 0$ |
| **p.** | $\forall\varepsilon>0,\ P(|X_n - X|>\varepsilon)\to 0$ | $\forall\varepsilon>0,\ \lim_{m,n\to\infty} P(|X_m - X_n|>\varepsilon) = 0$ |

#### 均方 Cauchy 准则的两个做题神器
1. **平方展开公式**（展开后把交叉项拎出来看）：
   $$\boxed{E[(X_m - X_n)^2] = E[X_m^2] + E[X_n^2] - 2E[X_m X_n]}$$
2. **相关函数等价版**（PPT Part 2 p.16）：若 $E[X_n^2]<\infty$，则 $X_n$ 均方收敛 $\iff \lim_{m,n\to\infty} E[X_m X_n] = L$ 存在且有限！（因为此时 $E[(X_m-X_n)^2] \to L + L - 2L = 0$，且 $L = E[X^2]$。）

---

## 第二部分：独立零均值求和 + PPT 原例 + HW1 Problem 1（10 分）

### 2.1 为什么题目总爱同时给“独立”和“零均值”？
拿两个变量 $S = X_1 + X_2$ 算平方期望：
$$E[(X_1 + X_2)^2] = E[X_1^2] + E[X_2^2] + 2E[X_1 X_2]$$
最讨厌的就是交叉项 $2E[X_1 X_2]$！但只要题目给了两个条件：
- **条件 1（独立）**：$E[X_1 X_2] = E[X_1]E[X_2]$；
- **条件 2（零均值）**：$E[X_1] = E[X_2] = 0 \implies E[X_1 X_2] = 0$，而且 $\operatorname{Var}(X_i) = E[X_i^2] - 0^2 = E[X_i^2]$！

立刻得到整个随机过程课反复出现的黄金公式：
$$\boxed{E\left[\left(\sum_{i=1}^n X_i\right)^2\right] = \sum_{i=1}^n E[X_i^2] = \sum_{i=1}^n \operatorname{Var}(X_i)}$$

### 2.2 热身：PPT 原例 $\sum_{k=1}^\infty \frac{X_k}{k}$（Part 2 p.19）
已知 $E[X_i]=0$，$E[X_i^2]=1$，$E[X_i X_j]=0$（$i\neq j$），问 $\sum_{k=1}^\infty \frac{X_k}{k}$ 是否均方收敛？
1. **先写成部分和**：$Y_n = \sum_{k=1}^n \frac{X_k}{k}$。
2. **作差消掉前 $n$ 项**（设 $m > n$）：$Y_m - Y_n = \sum_{k=n+1}^m \frac{X_k}{k}$。
3. **算均方距离**（交叉项全为 0）：
   $$E[(Y_m - Y_n)^2] = \sum_{k=n+1}^m \frac{E[X_k^2]}{k^2} = \sum_{k=n+1}^m \frac{1}{k^2}$$
4. **变成高数 $p$-级数**：因为 $\sum_{k=1}^\infty \frac{1}{k^p}$ 在 **$p > 1$ 时收敛，$p \le 1$ 时发散**，这里 $p = 2 > 1$，所以级数收敛，尾巴和 $\sum_{k=n+1}^m \frac{1}{k^2} \to 0$，因此 **均方收敛**！

### 2.3 HW1 Problem 1 完整解析（10 分）
> **Original:** Let $X_1, X_2, \dots$ be independent random variables with $E[X_i]=0, E[X_i^2]<\infty$, and define $S_n = \sum_{i=1}^n X_i$. Prove that $(S_n)_{n\ge 1}$ converges in mean square if and only if $\sum_{i=1}^\infty \operatorname{Var}(X_i) < \infty$. *Hint: Apply the Cauchy criterion of mean square convergence.*

#### 逐步证明
1. **核心桥梁等式**：对任意 $n\ge 1$，$E[S_n^2] = \sum_{i=1}^n \operatorname{Var}(X_i) < \infty$（满足二阶矩有限）。对任意 $m > n \ge 1$，相减消去前 $n$ 项：
   $$S_m - S_n = \sum_{i=n+1}^m X_i$$
   展开平方取期望，利用独立与零均值（$i\neq j$ 时 $E[X_i X_j] = E[X_i]E[X_j] = 0$，且 $E[X_i^2] = \operatorname{Var}(X_i)$）：
   $$\boxed{E[(S_m - S_n)^2] = \sum_{i=n+1}^m E[X_i^2] + 2\sum_{n+1\le i<j\le m} E[X_i X_j] = \sum_{i=n+1}^m \operatorname{Var}(X_i)}$$
2. **充分性（$\Leftarrow$）：方差级数有限 $\implies S_n$ 均方收敛**  
   若 $\sum_{i=1}^\infty \operatorname{Var}(X_i) < \infty$，则正项收敛级数的尾部和趋于 $0$：当 $m,n\to\infty$（不妨 $m>n$）时，
   $$0 \le E[(S_m - S_n)^2] = \sum_{i=n+1}^m \operatorname{Var}(X_i) \le \sum_{i=n+1}^\infty \operatorname{Var}(X_i) \to 0$$
   由均方 Cauchy 准则，$(S_n)$ 均方收敛。
3. **必要性（$\Rightarrow$）：$S_n$ 均方收敛 $\implies$ 方差级数有限**  
   若 $(S_n)$ 均方收敛，由均方 Cauchy 准则，$\lim_{m,n\to\infty} E[(S_m - S_n)^2] = 0$，即
   $$\lim_{m,n\to\infty} \sum_{i=n+1}^m \operatorname{Var}(X_i) = 0$$
   这正是实数部分和数列 $V_n = \sum_{i=1}^n \operatorname{Var}(X_i)$ 满足 Cauchy 收敛准则！（也可以更初等地取 $\varepsilon = 1$：存在 $N$ 使对一切 $m>N$ 有 $\sum_{i=N+1}^m \operatorname{Var}(X_i) < 1$，从而 $\sum_{i=1}^m \operatorname{Var}(X_i) < \sum_{i=1}^N \operatorname{Var}(X_i) + 1$，单调不减有上界必收敛。）因此 $\sum_{i=1}^\infty \operatorname{Var}(X_i) < \infty$。

#### 英文考试答题模板
> For every $n\ge 1$, $E[S_n^2] = \sum_{i=1}^n \operatorname{Var}(X_i) < \infty$. For any $m > n \ge 1$, $S_m - S_n = \sum_{i=n+1}^m X_i$. Since $X_i$ are independent with $E[X_i]=0$, $E[X_i X_j]=0$ for $i\neq j$ and $E[X_i^2]=\operatorname{Var}(X_i)$, so
> $$E[(S_m - S_n)^2] = \sum_{i=n+1}^m E[X_i^2] + 2\sum_{n+1\le i<j\le m} E[X_i]E[X_j] = \sum_{i=n+1}^m \operatorname{Var}(X_i).$$
> By the m.s. Cauchy criterion, $(S_n)$ converges in mean square if and only if $\lim_{m,n\to\infty} \sum_{i=n+1}^m \operatorname{Var}(X_i) = 0$. By the Cauchy criterion for numerical series (since $\operatorname{Var}(X_i)\ge 0$), this holds if and only if $\sum_{i=1}^\infty \operatorname{Var}(X_i) < \infty$.

---

## 第三部分：特征函数（Characteristic Function）从零讲透

### 3.1 为什么非要引入虚数 $j$ 搞个特征函数？
想算 $n$ 个独立随机变量相加 $S_n = X_1 + \cdots + X_n$ 的分布，直接算 CDF / PDF 要做 $n$ 重卷积积分，算到天荒地老！  
在信号处理里，**傅里叶变换能把“卷积”变成“乘法”**。概率论借用了完全相同的绝招——定义特征函数（注意本课用 $j = \sqrt{-1}$）：
$$\boxed{\Phi_X(u) = E[e^{juX}], \qquad u \in \mathbb{R}}$$
- 这里 $u$ 只是普通实数自变量，不是随机变量！
- 用欧拉公式 $e^{j\theta} = \cos\theta + j\sin\theta$ 展开：$\Phi_X(u) = E[\cos(uX)] + jE[\sin(uX)]$。
- 因为 $|e^{juX}| = 1$，所以**特征函数对任何随机变量、任何 $u\in\mathbb{R}$ 永远存在且有限**，而且永远满足 $\Phi_X(0) = E[1] = 1$、$|\Phi_X(u)| \le 1$！

### 3.2 热身计算：离散 & 连续各算一道
1. **离散热身**：$P(X=1) = P(X=-1) = \frac{1}{2}$：
   $$\Phi_X(u) = \frac{1}{2}e^{ju(1)} + \frac{1}{2}e^{ju(-1)} = \frac{e^{ju}+e^{-ju}}{2} = \cos u$$
2. **连续热身**：$X \sim U[0, 1]$（$f_X(x)=1$ on $[0,1]$）：
   $$\Phi_X(u) = \int_0^1 e^{jux}\,dx = \left[\frac{e^{jux}}{ju}\right]_0^1 = \frac{e^{ju}-1}{ju}\quad (u\neq 0), \qquad \Phi_X(0) = 1$$

### 3.3 特征函数的三大黄金性质（每一条都 2 行证完！）
1. **独立相加 $\implies$ 特征函数相乘**：若 $X \perp Y$，则 $e^{juX}$ 与 $e^{juY}$ 也独立，所以
   $$\Phi_{X+Y}(u) = E[e^{ju(X+Y)}] = E[e^{juX}e^{juY}] = E[e^{juX}]E[e^{juY}] = \Phi_X(u)\Phi_Y(u)$$
   若是 $n$ 个 i.i.d. 变量之和 $S_n = \sum_{i=1}^n X_i$，直接变成 $n$ 次方：$\boxed{\Phi_{S_n}(u) = [\Phi_{X_1}(u)]^n}$！
2. **乘以常数（缩放）—— 千万别写成 $a\Phi_X(u)$！**：
   $$\Phi_{aX}(u) = E[e^{ju(aX)}] = E[e^{j(au)X}] = \boxed{\Phi_X(au)}$$
   *(防错提醒：如果 $\Phi_X(u) = \cos u$，那么 $\Phi_{3X}(u) = \cos(3u)$，绝不是 $3\cos u$！)*
3. **加上常数（平移）**：
   $$\Phi_{X+b}(u) = E[e^{ju(X+b)}] = e^{jub}E[e^{juX}] = \boxed{e^{jub}\Phi_X(u)}$$

### 3.4 常用分布特征函数速查 & Lévy 连续性定理

| 分布 | 特征函数 $\Phi_X(u)$ |
| :--- | :--- |
| 常数 $X = c$ | $e^{juc}$ |
| 对称 $\pm 1$（各 $1/2$） | $\cos u$ |
| **标准正态 $N(0, 1)$** | **$e^{-u^2/2}$（必背！）** |
| 一般正态 $N(\mu, \sigma^2)$ | $\exp\left(j\mu u - \frac{1}{2}\sigma^2 u^2\right)$ |
| 指数分布 $\operatorname{Exp}(\lambda)$ | $\dfrac{\lambda}{\lambda - ju}$ |

**特征函数收敛定理（Lévy 连续性定理）**：
$$\boxed{X_n \xrightarrow{\text{d.}} X \iff \forall u\in\mathbb{R},\ \Phi_{X_n}(u) \to \Phi_X(u)}$$
- **用来证明依分布收敛**：算出 $\lim_{n\to\infty}\Phi_{X_n}(u) = e^{-u^2/2}$ $\implies$ 立刻得出 $X_n \xrightarrow{\text{d.}} N(0,1)$！
- **用来一刀否决依分布收敛**：只要找到**某一个实数 $u$** 让 $\Phi_{X_n}(u)$ 极限不存在，或者极限函数在 $u=0$ 处**不连续**，立刻证明 $X_n$ **不依分布收敛**（进而由强弱链团灭 p.、m.s.、a.s. 四种收敛）！

---

## 第四部分：HW1 Problem 2 完整解析（30 分，全卷最高分！）

### 4.1 作业原题与直觉热身
> **Original:** Let $X_1, X_2, \dots$ be independent with $P\{X_i=1\}=P\{X_i=-1\}=\frac{1}{2}$ for $i\ge 1$. Define $S_n = \sum_{i=1}^n X_i$, $V_n = \frac{S_n}{\sqrt{n}}$, and $\Phi_Z(u) = E[e^{juZ}]$.
> (a) Find $\Phi_{X_1}$, $\Phi_{S_n}$, and $\Phi_{V_n}$. *Hint: $\cos u = \frac{e^{ju}+e^{-ju}}{2}$.*
> (b) For each fixed $u\in\mathbb{R}$, determine whether $\Phi_{S_n}(u)$ and $\Phi_{V_n}(u)$ converge as $n\to\infty$, and find their limits when they exist.
> (c) Determine whether $(S_n)_{n\ge 1}$ converge a.s., m.s., p., and d. Identify limits when they exist and justify all claims.

**先看物理直觉**：$S_n$ 是每秒抛硬币走 $\pm 1$ 步的位置（随机游走）：$E[S_n] = 0$，但方差 $\operatorname{Var}(S_n) = n$ 越散越开！所以除以 $\sqrt{n}$ 变成 $V_n = S_n/\sqrt{n}$，把方差拉回 $\operatorname{Var}(V_n) = \frac{1}{n}\cdot n = 1$！

### 4.2 第 (a) 问：算三个特征函数
1. $\Phi_{X_1}(u) = \frac{1}{2}e^{ju} + \frac{1}{2}e^{-ju} = \cos u$。
2. 由独立同分布乘法性质：$\Phi_{S_n}(u) = [\Phi_{X_1}(u)]^n = (\cos u)^n$。
3. 由缩放性质（$a = \frac{1}{\sqrt{n}}$）：$\Phi_{V_n}(u) = \Phi_{S_n}\left(\frac{u}{\sqrt{n}}\right) = \left[\cos\left(\frac{u}{\sqrt{n}}\right)\right]^n$。

### 4.3 第 (b) 问：求两个极限（最易失分的细节！）

#### 第一部分：$\Phi_{S_n}(u) = (\cos u)^n$ 必须分 3 种情况！
对固定的 $u\in\mathbb{R}$，$\cos u \in [-1, 1]$ 是一个固定实数：
- **情况 1：$\cos u = 1$**，即 $u = 2k\pi$（$k\in\mathbb{Z}$）$\implies (\cos u)^n = 1^n = 1 \to \mathbf{1}$。
- **情况 2：$\cos u = -1$**，即 $u = (2k+1)\pi$（$k\in\mathbb{Z}$）$\implies (\cos u)^n = (-1)^n$ 在 $-1, +1$ 间震荡，**不收敛（does not converge）**！
- **情况 3：$|\cos u| < 1$**，即 $u \notin \pi\mathbb{Z}$ $\implies (\cos u)^n \to \mathbf{0}$。

#### 第二部分：$\Phi_{V_n}(u) = \left[\cos\left(\frac{u}{\sqrt{n}}\right)\right]^n$（$1^\infty$ 未定式！）
固定任意实数 $u\in\mathbb{R}$。当 $n\to\infty$ 时，$\frac{u}{\sqrt{n}} \to 0$，底数趋于 $1$ 而指数趋于 $\infty$，绝不能猜它等于 $1$！
- **方法 1（泰勒展开 + 重要极限，最干净！）**：
  回忆 $\cos x = 1 - \frac{x^2}{2} + o(x^2)$（$x\to 0$）。代入 $x = \frac{u}{\sqrt{n}}$：
  $$\cos\left(\frac{u}{\sqrt{n}}\right) = 1 - \frac{u^2}{2n} + o\left(\frac{1}{n}\right)$$
  套用极限引理 $\left(1 + \frac{z_n}{n}\right)^n \to e^z$（其中 $z_n = -\frac{u^2}{2} + o(1) \to -\frac{u^2}{2}$）：
  $$\lim_{n\to\infty} \Phi_{V_n}(u) = \lim_{n\to\infty}\left(1 - \frac{u^2}{2n} + o\left(\frac{1}{n}\right)\right)^n = \mathbf{e^{-u^2/2}}$$
- **方法 2（取对数法，同样完美）**：
  当 $n$ 足够大时 $\cos(u/\sqrt{n}) > 0$，利用 $\ln(1+x) = x + o(x)$：
  $$\ln\Phi_{V_n}(u) = n\ln\left(1 - \frac{u^2}{2n} + o\left(\frac{1}{n}\right)\right) = n\left(-\frac{u^2}{2n} + o\left(\frac{1}{n}\right)\right) = -\frac{u^2}{2} + o(1) \to -\frac{u^2}{2}$$
  两边取指数即得 $\lim_{n\to\infty}\Phi_{V_n}(u) = e^{-u^2/2}$（对所有 $u\in\mathbb{R}$ 都收敛！）。

### 4.4 第 (c) 问：判断 $(S_n)$ 的四种收敛（看清问的是 $S_n$ 不是 $V_n$！）
**结论：$(S_n)$ 在 a.s.、m.s.、p.、d. 四种意义下全都不收敛！**
- **考场最省时神解法（先杀最弱的 d.，一刀团灭其余三种！）**：
  若 $S_n \xrightarrow{\text{d.}} S$，则特征函数 $\Phi_{S_n}(u)$ 必须对**每一个** $u\in\mathbb{R}$ 收敛到一个在 $u=0$ 连续的函数 $\Phi_S(u)$。
  但由 (b)：在 $u = \pi$ 处 $\Phi_{S_n}(\pi) = (-1)^n$ 根本不收敛（且在 $u=0$ 附近的逐点极限在 $0$ 处跳变不连续）！
  故 $(S_n)$ **不依分布收敛**。由 `a.s. => p. => d.` 和 `m.s. => p. => d.`，$(S_n)$ 必然也**不依概率收敛、不均方收敛、不几乎必然收敛**！
- **独立备选直觉（如果考试要求分别证明）**：
  因为 $|S_{n+1} - S_n| = |X_{n+1}| = 1$ 永远等于 $1$：
  - a.s.：相邻差恒为 1 $\not\to 0$，任意轨道都不收敛；
  - m.s.：$E[(S_{n+1}-S_n)^2] = E[X_{n+1}^2] = 1 \not\to 0$（或由 HW1 Q1，$\sum \operatorname{Var}(X_i) = \sum 1 = \infty$）；
  - p.：取 $\varepsilon = 1/2$，$P(|S_{n+1}-S_n| > 1/2) = 1 \not\to 0$，违背依概率 Cauchy 准则！

### 4.5 HW1 Problem 2 英文考试答题模板
> **(a)** $\Phi_{X_1}(u) = \frac{1}{2}e^{ju}+\frac{1}{2}e^{-ju} = \cos u$. By independence, $\Phi_{S_n}(u) = [\Phi_{X_1}(u)]^n = (\cos u)^n$, and $\Phi_{V_n}(u) = \Phi_{S_n}(u/\sqrt{n}) = [\cos(u/\sqrt{n})]^n$.
> **(b)** For $\Phi_{S_n}(u) = (\cos u)^n$:
> - $u = 2k\pi$ ($k\in\mathbb{Z}$): converges to $1$;
> - $u = (2k+1)\pi$ ($k\in\mathbb{Z}$): $(-1)^n$, diverges;
> - $u \notin \pi\mathbb{Z}$: $|\cos u|<1$, converges to $0$.
>
> For $\Phi_{V_n}(u)$: for every $u\in\mathbb{R}$, $\cos(u/\sqrt{n}) = 1 - \frac{u^2}{2n} + o(1/n)$, so $\lim_{n\to\infty}\Phi_{V_n}(u) = e^{-u^2/2}$ (converges for all $u\in\mathbb{R}$).
> **(c)** $(S_n)$ converges in **none** of the four modes. If $S_n \xrightarrow{\text{d.}} S$, then $\Phi_{S_n}(u)$ would converge for every $u\in\mathbb{R}$ to a continuous function $\Phi_S(u)$. Since $\Phi_{S_n}(\pi)=(-1)^n$ diverges (and the pointwise limit is discontinuous at $0$), $(S_n)$ does not converge in distribution. Since $\text{a.s.}\Rightarrow\text{p.}\Rightarrow\text{d.}$ and $\text{m.s.}\Rightarrow\text{p.}\Rightarrow\text{d.}$, $(S_n)$ also fails to converge in probability, in mean square, and almost surely.

---

## 第五部分：第 2 课速记与随堂自测

### 5.1 关键词第一反应表

| 题目关键词 | 第一反应 |
| :--- | :--- |
| Cauchy Criterion / 不知极限判 m.s. | 换算 $E[(X_m - X_n)^2] = E[X_m^2]+E[X_n^2]-2E[X_mX_n]$ |
| Independent + Zero Mean 求和平方 | 交叉项全消，$E[(\sum X_i)^2] = \sum \operatorname{Var}(X_i)$ |
| Characteristic Function $\Phi_Z(u)$ | 独立相加变相乘；缩放 $\Phi_{aX}(u)=\Phi_X(au)$（绝不提到外面！） |
| $[\cos(u/\sqrt{n})]^n$ | 泰勒展开 $\cos x = 1 - x^2/2 + o(x^2)$ + $(1+a/n)^n\to e^a$ |

### 5.2 随堂自测（含详解）
1. **练习 1**：独立随机变量 $Z_i$ 满足 $E[Z_i]=0,\ \operatorname{Var}(Z_i)=1$。判断 $A_n = \sum_{i=1}^n \frac{Z_i}{\sqrt{i}}$ 与 $B_n = \sum_{i=1}^n \frac{Z_i}{i^2}$ 哪个均方收敛？
2. **练习 2**：$X_1, X_2$ 独立且特征函数都是 $\cos u$，求 $Y = 2X_1 + 3X_2$ 的特征函数。
3. **练习 3**：求 $\lim_{n\to\infty}\left[\cos\left(\frac{2u}{\sqrt{n}}\right)\right]^n$，它对应什么分布？

**参考解析**：
1. $A_n$ 方差级数 $\sum \frac{1}{i}$ 是调和级数（$p=1$）发散 $\implies$ **不均方收敛**；$B_n$ 方差级数 $\sum \frac{1}{i^4}$（$p=4>1$）收敛 $\implies$ **均方收敛**。
2. $\Phi_Y(u) = \Phi_{2X_1}(u)\Phi_{3X_2}(u) = \cos(2u)\cos(3u)$。
3. $\cos(2u/\sqrt{n}) = 1 - \frac{2u^2}{n} + o(1/n) \implies$ 极限为 $e^{-2u^2} = e^{-\frac{1}{2}(4)u^2}$，对应正态分布 $N(0, 4)$！
