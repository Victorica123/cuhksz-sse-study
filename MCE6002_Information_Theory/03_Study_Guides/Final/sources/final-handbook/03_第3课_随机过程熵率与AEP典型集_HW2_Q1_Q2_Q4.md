# 第 3 课：随机过程熵率与 AEP 典型集（Ch 7–8）

> **本课学习范围**：Ch 7–8（平稳过程熵率、一阶 Markov 链熵率、禁 11 链与 Fibonacci 计数、AEP、典型集三大性质与无损压缩极限）。对应 **HW2 Q1, Q2, Q4**。

## 一、核心概念：当符号连成长序列

### 1.1 熵率与平稳 Markov 链（Ch 7）

> **直觉顿悟**：单个符号的熵 $H(X_1)$ 没考虑前后关联；**熵率**是长序列里平均每个新符号带来的“净新信息”。

- **熵率定义**：$H(\mathcal X)=\lim_{n\to\infty}\frac1n H(X_1,\dots,X_n)$。对平稳过程，极限一定存在且等于条件熵极限 $H(\mathcal X)=\lim_{n\to\infty}H(X_n\mid X^{n-1})$（因 $H(X_n\mid X^{n-1})$ 单调递减有下界 0，再用 Cesàro 均值定理）。
- **平稳一阶 Markov 链公式**：转移矩阵 $P=[P_{ij}]$，先解平稳分布 $\pi P=\pi$（$\sum\pi_i=1$），则
$$
H(\mathcal X)=H(X_2\mid X_1)=\sum_i \pi_i H(\text{第 }i\text{ 行})=-\sum_{i,j}\pi_i P_{ij}\log_2 P_{ij}.
$$
- **数值小例**：两状态 $p_{01}=1/2, p_{10}=1/2$，平稳分布 $(1/2,1/2)$，每行熵 1，故熵率 $=1$ bit/step。

### 1.2 AEP 与典型集（Ch 8）

> **直觉顿悟**：抛 1000 次偏置硬币（正面 0.7），最可能序列是全正面，但全正面几乎不可能出现；真正必然落入的是“约 700 正 300 反”的**典型集**——里面的每条串概率都约 $2^{-nH}$，总数约 $2^{nH}$！

- **AEP（渐近均分性）**：若 $X_1,X_2,\dots$ i.i.d. $\sim p(x)$，令 $Y_i=-\log_2 p(X_i)$（均值 $H(X)$），由大数定律：
$$
-\frac1n\log_2 p(X^n)=\frac1n\sum_{i=1}^n(-\log_2 p(X_i))\xrightarrow{\text{p / a.s.}} H(X).
$$
- **典型集 $A_\epsilon^{(n)}=\{x^n: 2^{-n(H+\epsilon)}\le p(x^n)\le 2^{-n(H-\epsilon)}\}$ 三大必背性质**：
  1. **几乎必落入**：$\Pr(X^n\in A_\epsilon^{(n)})\to 1$（$n$ 足够大时 $\ge 1-\epsilon$）。
  2. **基数上界（对所有 $n$）**：$|A_\epsilon^{(n)}|\le 2^{n(H+\epsilon)}$（由 $1\ge \sum_{A_\epsilon^{(n)}}p(x^n)\ge |A_\epsilon^{(n)}|2^{-n(H+\epsilon)}$）。
  3. **基数下界（$n$ 充分大）**：$|A_\epsilon^{(n)}|\ge (1-\epsilon)2^{n(H-\epsilon)}$（由 $1-\epsilon\le \sum_{A_\epsilon^{(n)}}p(x^n)\le |A_\epsilon^{(n)}|2^{-n(H-\epsilon)}$）。
- **无损压缩意义**：只给典型集里约 $2^{nH}$ 条串编号，只需约 $nH$ 比特（每符号 $H$ 比特）；若码率 $R<H$，则最多覆盖 $2^{nR}$ 条典型串，总概率 $\le 2^{nR}2^{-n(H-\epsilon)}\to 0$，必然失败。

---

## 二、HW2 精讲（Q1, Q2, Q4，完全对齐官方解答）

### HW2 Q1 · AEP｜自信息典型集与均值典型集的交集

> **原题翻译（人话版）**：$X_i$ i.i.d. $\sim p(x)$（有限字母表），均值 $\mu$，熵 $H$。$A_n=\{|-\frac1n\log p(x^n)-H|\le\epsilon\}$，$B_n=\{|\frac1n\sum x_i-\mu|\le\epsilon\}$。问 (a) $\Pr(A_n)\to 1$? (b) $\Pr(A_n\cap B_n)\to 1$? (c) 证 $|A_n\cap B_n|\le 2^{n(H+\epsilon)}$（所有 $n$）；(d) 证 $|A_n\cap B_n|\ge \frac12 2^{n(H-\epsilon)}$（充分大 $n$）。

> **对应知识点与破题思路**：(a)(b) 用 LLN + Union Bound；(c)(d) 因为 $A_n\cap B_n\subseteq A_n$，交集里每条串仍满足 $A_n$ 的单串概率上下界，直接套典型集基数证明模板！

**保姆级逐步解答**：

**第 1 步（(a) 与 (b)）**：令 $Y_i=-\log_2 p(X_i)$，有限字母表下 $\mathbb E[Y_i]=H$ 有限。由弱/强大数定律，(a) $\Pr(X^n\in A_n)\to 1$（**是**）；同理 $\frac1n\sum X_i\to\mu$ 得 $\Pr(X^n\in B_n)\to 1$。由并集界（Union Bound）：
$$
\Pr(X^n\notin A_n\cap B_n)\le \Pr(X^n\notin A_n)+\Pr(X^n\notin B_n)\to 0,
$$
故 (b) $\Pr(X^n\in A_n\cap B_n)\to 1$（**是**）。

**第 2 步（(c) 上界，对所有 $n$）**：每个 $x^n\in A_n\cap B_n\subseteq A_n$ 都满足 $p(x^n)\ge 2^{-n(H+\epsilon)}$，求和得
$$
1\ge \sum_{x^n\in A_n\cap B_n}p(x^n)\ge |A_n\cap B_n|\cdot 2^{-n(H+\epsilon)}\implies |A_n\cap B_n|\le 2^{n(H+\epsilon)}.
$$

**第 3 步（(d) 下界，充分大 $n$）**：由 (b)，存在 $n_0$ 使所有 $n\ge n_0$ 都有 $\Pr(X^n\in A_n\cap B_n)\ge \frac12$。又每条串满足 $p(x^n)\le 2^{-n(H-\epsilon)}$，故
$$
\frac12\le \sum_{x^n\in A_n\cap B_n}p(x^n)\le |A_n\cap B_n|\cdot 2^{-n(H-\epsilon)}\implies |A_n\cap B_n|\ge \frac12\cdot 2^{n(H-\epsilon)}.
$$

> **高频踩坑与考场提醒**：(c) 对**所有 $n$** 成立（因为总概率 $\le 1$ 永远成立）；(d) 需要 **$n$ 充分大**（保证交集概率 $\ge 1/2$）。

### HW2 Q2 · An AEP-like limit｜联合概率开 n 次方根的极限

> **原题翻译（人话版）**：$X_1,X_2,\dots$ i.i.d. $\sim p(x)$，求 $\lim_{n\to\infty}[p(X_1,\dots,X_n)]^{1/n}$。

> **对应知识点与破题思路**：看到 $1/n$ 次幂立刻先取 $\log_2$，变成样本均值套强大数定律，再用 $2^x$ 连续性还原！

**保姆级逐步解答**：

**第 1 步**：取以 2 为底对数（假设 $H(X)<\infty$）：
$$
\log_2\!\bigl[p(X_1,\dots,X_n)^{1/n}\bigr]=\frac1n\sum_{i=1}^n \log_2 p(X_i)\xrightarrow{\text{a.s.}}\mathbb E[\log_2 p(X)]=-H(X).
$$

**第 2 步**：因函数 $t\mapsto 2^t$ 连续，还原即得：
$$
\lim_{n\to\infty}\bigl[p(X_1,\dots,X_n)\bigr]^{1/n}=2^{-H(X)}\quad\text{a.s.}
$$
（若 $H(X)=\infty$，极限为 $0$。）

> **高频踩坑与考场提醒**：答案是 $2^{-H(X)}$，**不是 0**！$p(X^n)\to 0$，但开 $n$ 次方根把指数上的 $n$ 消掉了。

### HW2 Q4 · Entropy rates of Markov chains｜两状态链、禁 11 与 Fibonacci

> **原题翻译（人话版）**：(a) 求一般两状态链 $P=\begin{pmatrix}1-p_{01}&p_{01}\\p_{10}&1-p_{10}\end{pmatrix}$ 熵率；(b) 求使其最大的 $p_{01},p_{10}$；(c) 求 $P=\begin{pmatrix}1-p&p\\1&0\end{pmatrix}$ 熵率；(d) 求 (c) 的最大熵率与最优 $p^*$；(e) 计数 (c) 的合法长 $t$ 序列数 $N(t)$，求 $H_0=\lim_{t\to\infty}\frac1t\log N(t)$ 并与 (d) 比较。

> **对应知识点与破题思路**：(a)–(c) 流量平衡算平稳分布 + 行熵加权；(d) 求导解黄金比例方程 $(1-p)^2=p$；(e) 按官方解答用**开头 `0` 或 `10` 分组**列 Fibonacci 递推！

**保姆级逐步解答**：

**第 1 步（(a)(b) 一般两状态链）**：当 $p_{01}+p_{10}>0$，流量平衡 $\pi_0 p_{01}=\pi_1 p_{10}$ 给 $\pi_0=\frac{p_{10}}{p_{01}+p_{10}},\ \pi_1=\frac{p_{01}}{p_{01}+p_{10}}$。代入平稳熵率公式：
$$
\bar H=\pi_0 h_2(p_{01})+\pi_1 h_2(p_{10})=\frac{p_{10}h_2(p_{01})+p_{01}h_2(p_{10})}{p_{01}+p_{10}}\quad (p_{01}=p_{10}=0\text{ 时为 }0).
$$
因两行熵均 $\le 1$，故 $\bar H\le 1$，在 **$p_{01}=p_{10}=1/2$** 时达最大 $\bar H_{\max}=1$ bit/step。

**第 2 步（(c)(d) 禁相邻 11 链）**：令 $p_{01}=p,\ p_{10}=1$，得 $\pi_0=\frac1{1+p},\ \pi_1=\frac p{1+p}$，第二行确定（熵 0），故
$$
\bar H(p)=\frac{h_2(p)}{1+p}.
$$
对 $p\in(0,1)$ 求导（利用 $h_2'(p)=\log_2\frac{1-p}{p}$）：
$$
\frac{d\bar H}{dp}=\frac{(1+p)\log_2\frac{1-p}{p}-[-p\log_2 p-(1-p)\log_2(1-p)]}{(1+p)^2}=\frac{\log_2\frac{(1-p)^2}{p}}{(1+p)^2}.
$$
令分子 $=0 \implies (1-p)^2=p \implies p^2-3p+1=0$，取 $(0,1)$ 内唯一根（记黄金比 $\phi=\frac{1+\sqrt 5}2$）：
$$
p^*=\frac{3-\sqrt 5}{2}=\phi^{-2}\approx 0.381966<\frac12,\qquad 1-p^*=\phi^{-1}.
$$
直觉上 $p^*<1/2$ 是因为停在状态 0 能继续产生信息，而跳到状态 1 下一步被迫回 0（0 信息），所以要多留一点时间在状态 0！代回得
$$
\bar H_{\max}=\frac{h_2(\phi^{-2})}{1+\phi^{-2}}=\frac{\phi^{-2}(2\log_2\phi)+\phi^{-1}\log_2\phi}{1+\phi^{-2}}=\log_2\phi\approx 0.694242\text{ bits/step}.
$$

**第 3 步（(e) 合法串计数与上界）**：当 $0<p<1$，合法串是所有**不含相邻 `11`** 的 01 串。按**开头**分类：
- 以 `0` 开头：后面跟任意长 $t-1$ 合法串，共 $N(t-1)$ 种；
- 以 `1` 开头：第二位必为 `0`（即 `10` 开头），后面跟任意长 $t-2$ 合法串，共 $N(t-2)$ 种。
故 $N(t)=N(t-1)+N(t-2)$，初值 $N(1)=2$（`0,1`），$N(2)=3$（`00,01,10`），即 $N(t)=F_{t+2}$。由 Binet 公式 $F_k\sim \phi^k/\sqrt 5$，得
$$
H_0=\lim_{t\to\infty}\frac1t\log_2 N(t)=\log_2\phi\approx 0.694242.
$$
**为何是上界？** 任何支承在这 $N(t)$ 条合法串上的分布都满足 $H(X^t)\le\log_2 N(t)$，同除以 $t$ 取极限即得 $\bar H\le H_0$。而 (d) 的最优 Markov 链恰好达到这个组合极限！

> **高频踩坑与考场提醒**：记住黄金比恒等式 $\phi^2=\phi+1 \implies 1+\phi^{-2}=2\phi^{-2}+\phi^{-1}$，代回 $h_2(p^*)/(1+p^*)$ 瞬间化出 $\log_2\phi$。
