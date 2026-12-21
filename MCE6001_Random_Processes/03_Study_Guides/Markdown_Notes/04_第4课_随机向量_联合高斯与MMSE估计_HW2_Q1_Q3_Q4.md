# 第 4 课：随机向量、联合高斯与最小均方估计（MMSE / LMMSE）

> **本课学习范围**：Part 3 (p.1–53) 随机向量与协方差矩阵、正交性原理、条件期望 MMSE、线性最小均方估计 LMMSE、联合高斯分布  
> **直接对应作业**：**HW2 Problem 1 (30 pts)**、**HW2 Problem 3 (10 pts)**、**HW2 Problem 4 (10 pts)**（合计 50 分）  
> **建议耗时**：75 分钟  
> **好消息**：学完前 3 课偏理论的收敛证明，从第 4 课开始画风大变——**全是直觉超清楚、公式超固定的高性价比拿分大题！**

---

## 第一部分：随机向量与协方差矩阵（怎么读懂一个协方差矩阵？）

### 1.1 从单个随机变量到随机向量
现实里我们常常同时观察多个随机量（比如今天的气温 $X$ 和明天的气温 $Y$），把它们竖着排成一列，就叫**随机向量（Random Vector）**：
$$\mathbf{X} = \begin{pmatrix} X_1 \\ X_2 \\ \vdots \\ X_n \end{pmatrix}$$
- **均值向量**：逐个求期望 $\boldsymbol{\mu}_{\mathbf{X}} = E[\mathbf{X}] = (E[X_1], \dots, E[X_n])^T$。
- **协方差矩阵 $\operatorname{Cov}(\mathbf{X})$**：把所有两两之间的协方差排成一个 $n\times n$ 方阵！第 $i$ 行第 $j$ 列的元素就是 $\operatorname{Cov}(X_i, X_j) = E[(X_i-\mu_i)(X_j-\mu_j)]$：
  $$\operatorname{Cov}\begin{pmatrix} X \\ Y \end{pmatrix} = \begin{pmatrix} \operatorname{Var}(X) & \operatorname{Cov}(X, Y) \\ \operatorname{Cov}(Y, X) & \operatorname{Var}(Y) \end{pmatrix}$$

#### 看一眼就能读出所有信息（拿 HW2 Q1 矩阵练手！）
假如题目告诉你 $(X, Y)^T$ 均值为 $0$，且：
$$\operatorname{Cov}\begin{pmatrix} X \\ Y \end{pmatrix} = \begin{pmatrix} 4 & 6 \\ 6 & 18 \end{pmatrix}$$
立刻直接读出 4 条核心数据，连算都不用算：
1. **主对角线是各自的方差**：$\operatorname{Var}(X) = 4$（标准差 $\sigma_X = \sqrt{4} = 2$），$\operatorname{Var}(Y) = 18$（标准差 $\sigma_Y = \sqrt{18} = 3\sqrt{2}$）；
2. **副对角线是两者的协方差**：$\operatorname{Cov}(X, Y) = \operatorname{Cov}(Y, X) = 6$（因为均值为 0，所以 $E[XY] = 6$）；
3. **相关系数**：$\rho = \frac{\operatorname{Cov}(X,Y)}{\sigma_X\sigma_Y} = \frac{6}{2\cdot 3\sqrt{2}} = \frac{1}{\sqrt{2}} \approx 0.707$（正相关，说明 $Y$ 大时 $X$ 往往也大！）。

### 1.2 线性变换怎么改均值和协方差？（PPT Part 3 p.11，后面新息和马氏链都要用！）
如果 $\mathbf{Y} = A\mathbf{X} + \mathbf{b}$（$A$ 是常数矩阵，$\mathbf{b}$ 是常数向量）：
$$\boxed{E[A\mathbf{X}+\mathbf{b}] = A E[\mathbf{X}] + \mathbf{b}, \qquad \operatorname{Cov}(A\mathbf{X}+\mathbf{b}) = A\operatorname{Cov}(\mathbf{X})A^T}$$
*(特别地，一维情形 $\operatorname{Var}(aX+b) = a^2\operatorname{Var}(X)$，加常数 $b$ 不改变波动大小，乘常数 $a$ 方差变成 $a^2$ 倍！)*
- **为什么协方差矩阵一定是对称且半正定的？** 对任意实向量 $\mathbf{a}$，标量 $\mathbf{a}^T\mathbf{X}$ 的方差非负：
  $$\mathbf{a}^T \operatorname{Cov}(\mathbf{X})\mathbf{a} = \operatorname{Var}(\mathbf{a}^T\mathbf{X}) \ge 0$$

---

## 第二部分：什么是最优估计？从“蒙一个常数”到“正交性原理”

### 2.1 热身：没有任何观测，只让你猜一个常数 $c$ 去猜 $X$
假设明天股市涨跌是随机变量 $X$，你啥情报也没有，必须报一个固定数字 $c$ 当作预测。我们用**均方误差（MSE, Mean Squared Error）**来评判你猜得准不准：
$$\operatorname{MSE}(c) = E[(X - c)^2]$$
猜什么数 $c$ 能让均方误差最小？展开二次函数再求导（10 秒证完！）：
$$f(c) = E[X^2 - 2cX + c^2] = E[X^2] - 2cE[X] + c^2$$
令 $f'(c) = -2E[X] + 2c = 0 \implies \boxed{c^* = E[X]}$！
而且此时的最小均方误差就是 $E[(X - E[X])^2] = \operatorname{Var}(X)$！
> **直觉顿悟**：什么都不知道时，**平均值 $E[X]$ 就是最好的猜测**，猜错的平均代价就是方差 $\operatorname{Var}(X)$。

### 2.2 现在手里有了情报 $Y$，怎么猜 $X$？（分清没帽子 vs 有帽子！）
现在你观测到了相关量 $Y$，你可以构造一个函数 $\hat{X} = g(Y)$ 来猜 $X$。根据允许使用的函数范围不同，本课有**两种完全不同的估计器**：

| 估计器名称 | 符号 | 允许用的函数 $g(Y)$ | 谁能算出来？ | 误差对比 |
| :--- | :---: | :--- | :--- | :--- |
| **通用 MMSE（条件期望）** | **$E[X \mid Y]$**（没帽子！） | **任意函数**（曲线、分数、平方都行！） | 必须知道 $(X,Y)$ 联合分布，或者 $X$ 直接是 $Y$ 的函数 | 全局最小 MSE |
| **线性/仿射 MMSE（LMMSE）** | **$\hat{E}[X \mid Y]$**（有帽子！） | **只能用一次直线** $aY + b$ | **只需要均值、方差、协方差 5 个数！不管什么分布都能算！** | 直线里的最小 MSE（$\ge$ 通用 MMSE） |

### 2.3 为什么条件期望 $E[X \mid Y]$ 是全局最优？
当你已经看到具体数值 $Y = y$ 时，问题就退化成 2.1 节的“在已知 $Y=y$ 的世界里，挑一个常数 $c(y)$ 最小化 $E[(X - c(y))^2 \mid Y=y]$”！
根据 2.1 节，最好的常数就是该条件世界里的平均值——**条件均值 $E[X \mid Y=y]$**！
- **如果 $X$ 本身就是 $Y$ 的确定函数（例如 $X = \frac{1}{1+U}$）呢？**  
  既然看见 $U$ 就立刻能用公式算出精确的 $X$，没有任何不确定性，所以 **$E[X \mid U] = \frac{1}{1+U} = X$**，误差 $X - E[X|U] = 0$，**MSE $= 0$**！（这就是 **HW2 Problem 3** 的全部原理！）

---

### 2.4 几何直觉大揭秘：正交性原理（Orthogonality Principle）怎么推出 LMMSE 公式？

这一节是整个 Part 3 的灵魂！看懂它，后面 LMMSE、联合高斯、新息、卡尔曼滤波全都一脉相通！

#### 把随机变量当成几何空间里的向量
- 两个随机变量 $U, V$ 的“内积”定义为 $\langle U, V \rangle = E[UV]$；
- 向量长度的平方就是 $|U|^2 = E[U^2]$；
- 两个随机变量**正交（垂直）** $U \perp V$ 就是 **$E[UV] = 0$**！

想象三维空间里有一根线/一个平面 $V$（代表所有能用 $aY + b$ 拼出来的线性猜测），外面悬着一个点 $X$（真实值）。我们要在平面 $V$ 上找一个点 $\hat{X}$，让它到 $X$ 的距离平方 $E[(X - \hat{X})^2]$ 最短！
小学几何就学过：**点到平面的最短距离是垂线段！**
也就是说，**估计误差 $e = X - \hat{X}$ 必须垂直于平面里的每一个向量（即垂直于常数 $1$ 和 $Y$）**：
$$\boxed{E[(X - \hat{X}) \cdot 1] = 0, \qquad E[(X - \hat{X}) \cdot Y] = 0}$$

#### 4 行手推出整个 Part 3 最核心的 LMMSE 公式！
设 $\hat{X} = aY + b$，代入上面两条垂直（正交）方程：
1. 由第一条 $E[X - (aY+b)] = 0$：
   $$b = E[X] - aE[Y] \implies \hat{X} = E[X] + a(Y - E[Y])$$
   *(直觉：估计均值必须和真实均值对得上，无偏！)*
2. 把 $\hat{X}$ 代入第二条（等价于误差与去均值后的 $Y-E[Y]$ 正交）：
   $$E\Big[\big((X - E[X]) - a(Y - E[Y])\big)(Y - E[Y])\Big] = 0$$
   展开两项就是协方差和方差！
   $$\operatorname{Cov}(X, Y) - a\operatorname{Var}(Y) = 0 \implies \boxed{a = \frac{\operatorname{Cov}(X, Y)}{\operatorname{Var}(Y)}}$$
3. **得到 LMMSE 终极公式**：
   $$\boxed{\hat{E}[X \mid Y] = E[X] + \frac{\operatorname{Cov}(X, Y)}{\operatorname{Var}(Y)}\big(Y - E[Y]\big)}$$
4. **顺便用勾股定理直接算出 MSE！**  
   因为误差 $(X - \hat{X})$ 垂直于 $(\hat{X} - E[X])$，由直角三角形勾股定理：
   $$\underbrace{\operatorname{Var}(X)}_{\text{斜边平方}} = \underbrace{\operatorname{Var}(\hat{X})}_{\text{底边平方}} + \underbrace{\operatorname{MSE}}_{\text{高（误差）平方}}$$
   而 $\operatorname{Var}(\hat{X}) = a^2\operatorname{Var}(Y) = \frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)}$，移项立刻得：
   $$\boxed{\operatorname{MSE} = \operatorname{Var}(X) - \frac{\operatorname{Cov}(X, Y)^2}{\operatorname{Var}(Y)} = \operatorname{Var}(X)(1 - \rho^2)}$$

> **直觉检验**：
> - 如果 $X, Y$ 毫不相干（$\rho = 0$）：斜率 $a=0$，退化成 $\hat{E}[X|Y]=E[X]$，MSE $= \operatorname{Var}(X)$（情报完全没用！）；
> - 如果 $X, Y$ 完全线性相关（$|\rho| = 1$）：MSE $= \operatorname{Var}(X)(1 - 1) = 0$（完美猜中！）。

---

## 第三部分：联合高斯分布（Jointly Gaussian）—— 为什么它被称为“王冠上的宝石”？

### 3.1 什么是联合高斯？两个重要坑别踩！
随机向量 $\mathbf{X} = (X_1, \dots, X_n)^T$ 被称为**联合高斯（Jointly Gaussian）**，当且仅当它的**任意非零线性组合** $a_1 X_1 + \cdots + a_n X_n$ 都是一维高斯随机变量！

> **高频概念坑**：
> 1. $X$ 单独是高斯、$Y$ 单独是高斯，$\not\implies (X, Y)$ 是联合高斯！
> 2. 一般分布下，**不相关 ($\operatorname{Cov}=0$) $\not\implies$ 独立**！（经典反例：设 $X \sim N(0,1)$，令 $Y = X^2$，则 $\operatorname{Cov}(X, Y) = E[X^3] - 0 = 0$，但 $Y$ 完全由 $X$ 决定，强烈依赖！）
> 3. **但是，一旦 $(X, Y)$ 是联合高斯**：**不相关 $\iff$ 独立**！

### 3.2 联合高斯的王炸性质：条件分布仍是高斯，且 $E[X|Y] = \hat{E}[X|Y]$！
为什么联合高斯下条件期望刚好就是线性的？只需 3 行就看懂！
令误差 $R = X - \hat{E}[X \mid Y]$：
1. 由正交性原理，$\operatorname{Cov}(R, Y) = 0$（误差和 $Y$ 不相关）；
2. 因为 $(X, Y)$ 联合高斯，它们的线性组合 $(R, Y)$ 也是联合高斯；
3. 在联合高斯里**不相关 = 独立**，所以 **$R$ 和 $Y$ 相互独立**！

既然 $X = \hat{E}[X \mid Y] + R$，且 $R$ 与 $Y$ 完全独立、$R \sim N(0, \operatorname{MSE})$，那么给定 $Y = y$ 时，$\hat{E}[X \mid Y=y]$ 变成了常数，所以 $X$ 的条件分布**直接就是一个平移后的高斯分布**：
$$\boxed{X \mid (Y = y) \sim N\left(\mu_X + \frac{\operatorname{Cov}(X,Y)}{\operatorname{Var}(Y)}(y - \mu_Y),\quad \operatorname{Var}(X) - \frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)}\right)}$$
并且 **$E[X \mid Y] = \hat{E}[X \mid Y]$**，误差 $R = X - E[X \mid Y]$ 本身也服从 $N\left(0,\ \operatorname{Var}(X) - \frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)}\right)$！

### 3.3 必会基础操作：标准正态 $\Phi(u)$ 标准化
设 $W \sim N(\mu, \sigma^2)$（**睁大眼睛看清楚：第二个参数是方差 $\sigma^2$，标准化除以的是标准差 $\sigma$！**），令 $Z = \frac{W - \mu}{\sigma} \sim N(0, 1)$，记 $\Phi(u) = P(Z \le u)$：
- $P(W \le a) = \Phi\left(\frac{a-\mu}{\sigma}\right)$
- $P(W \ge b) = 1 - \Phi\left(\frac{b-\mu}{\sigma}\right)$
- 对称性：$\Phi(-u) = 1 - \Phi(u)$；当 $\mu = 0$ 且 $c > 0$ 时，$P(|W| \ge c) = P(|Z| \ge c/\sigma) = 2\left[1 - \Phi\left(\frac{c}{\sigma}\right)\right]$。

---

## 第四部分：HW2 Problem 1、Problem 3、Problem 4 完整解析（合计 50 分）

### 4.1 HW2 Problem 1 完整解析（30 分）
> **Original:** Let $X$ and $Y$ be jointly Gaussian random variables with mean zero and covariance matrix $\operatorname{Cov}\binom{X}{Y} = \begin{pmatrix} 4 & 6 \\ 6 & 18 \end{pmatrix}$. Express answers using $\Phi(u)$.
> (a) Find $P\{|X - 1| \ge 2\}$.
> (b) Find the conditional density of $X$ given that $Y = 3$.
> (c) Find $P\{|X - E[X \mid Y]| \ge 1\}$.

#### 逐步解析
先从矩阵把 5 个参数抄出来：$\mu_X = 0, \mu_Y = 0, \operatorname{Var}(X)=4, \operatorname{Var}(Y)=18, \operatorname{Cov}(X,Y)=6$。

- **第 (a) 问**：边缘分布 $X \sim N(0, 4)$，所以标准差 $\sigma_X = \sqrt{4} = 2$，$Z = X/2 \sim N(0, 1)$。
  拆开绝对值：$|X - 1| \ge 2 \iff X \le -1 \text{ 或 } X \ge 3$（互斥事件，概率相加）：
  $$P\{|X-1| \ge 2\} = P(X \le -1) + P(X \ge 3) = P\left(\frac{X}{2} \le -\frac{1}{2}\right) + P\left(\frac{X}{2} \ge \frac{3}{2}\right) = \Phi\left(-\frac{1}{2}\right) + 1 - \Phi\left(\frac{3}{2}\right)$$
  *(也可写成 $2 - \Phi(1/2) - \Phi(3/2)$，完全等价。)*

- **第 (b) 问**：套联合高斯条件分布公式：
  - 条件均值：$E[X \mid Y=y] = 0 + \frac{6}{18}(y - 0) = \frac{y}{3}$。代入 $y = 3$ 得 **$1$**。
  - 条件方差：$\operatorname{Var}(X \mid Y=y) = 4 - \frac{6^2}{18} = 4 - \frac{36}{18} = \mathbf{2}$。
  - 因此 $X \mid (Y=3) \sim N(1, 2)$，密度函数为：
    $$f_{X|Y}(x \mid 3) = \frac{1}{\sqrt{2\pi \cdot 2}}\exp\left(-\frac{(x-1)^2}{2\cdot 2}\right) = \frac{1}{2\sqrt{\pi}}\exp\left(-\frac{(x-1)^2}{4}\right)$$

- **第 (c) 问**：设估计误差 $R = X - E[X \mid Y] = X - \frac{Y}{3}$。
  因为 $(X, Y)$ 联合高斯，线性组合 $R$ 也是高斯分布！
  - $E[R] = 0$；
  - $\operatorname{Var}(R) = \operatorname{Var}(X) + \frac{1}{9}\operatorname{Var}(Y) - \frac{2}{3}\operatorname{Cov}(X,Y) = 4 + 2 - 4 = 2$（恰好等于第 (b) 问的条件方差 $2$！）。
  - 故 $R \sim N(0, 2)$，标准差为 $\sqrt{2}$！标准化 $R/\sqrt{2} \sim N(0,1)$：
    $$P(|R| \ge 1) = P\left(\left|\frac{R}{\sqrt{2}}\right| \ge \frac{1}{\sqrt{2}}\right) = 2\left[1 - \Phi\left(\frac{1}{\sqrt{2}}\right)\right]$$

#### HW2 Q1 英文考试答题模板
> **(a)** Since $X \sim N(0,4)$, $X/2 \sim N(0,1)$. Thus $P(|X-1|\ge 2) = P(X\le -1)+P(X\ge 3) = \Phi(-1/2) + 1 - \Phi(3/2)$.
> **(b)** For jointly Gaussian $(X,Y)$, $E[X\mid Y=y] = \frac{6}{18}y = \frac{y}{3}$ and $\operatorname{Var}(X\mid Y=y) = 4 - \frac{36}{18} = 2$. At $Y=3$, $X\mid(Y=3)\sim N(1,2)$, with density $f_{X|Y}(x\mid 3) = \frac{1}{2\sqrt{\pi}}e^{-(x-1)^2/4}$.
> **(c)** Let $R = X - E[X\mid Y] = X - Y/3$. Being a linear combination of jointly Gaussian variables, $R \sim N(0, 2)$. Hence $R/\sqrt{2}\sim N(0,1)$ and $P(|R|\ge 1) = 2\left[1 - \Phi\left(\frac{1}{\sqrt{2}}\right)\right]$.

---

### 4.2 HW2 Problem 3 完整解析（10 分，睁大眼睛看清没帽子！）
> **Original:** Let $X = \frac{1}{1+U}$, where $U \sim U[0,1]$. Find $E[X \mid U]$ and its MSE $E[(X - E[X \mid U])^2]$.

#### 逐步解析
- 注意问的是**没有帽子**的条件期望 $E[X \mid U]$！
- 因为 $X = \frac{1}{1+U}$ 完全是 $U$ 的确定性函数，一旦观测到 $U$，$X$ 就不再有任何随机性！
- 因此：
  $$E[X \mid U] = \frac{1}{1+U} = X, \qquad \operatorname{MSE} = E\big[(X - E[X\mid U])^2\big] = E[0^2] = 0$$
- **防踩坑**：千万别算成无条件期望 $E[X] = \int_0^1 \frac{1}{1+u}du = \ln 2$！也不要误按线性估计 $\hat{E}[X|U]$ 去算！

---

### 4.3 HW2 Problem 4 完整解析（10 分，非高斯也能算的 LMMSE！）
> **Original:** Let $Y = X + N$, where $X \perp N$, $N \sim N(0, \sigma^2)$, and $X \sim \operatorname{Exp}(\lambda)$ ($\lambda>0, \sigma^2>0$). Find $\hat{E}[X \mid Y]$ and its MSE. *Hint: $E[X]=1/\lambda$, $\operatorname{Var}(X)=1/\lambda^2$.*

#### 逐步解析
看到**有帽子**的 $\hat{E}[X \mid Y]$，不用管 $X$ 是指数分布、$N$ 是高斯分布——直接算 5 个数字往 LMMSE 公式里代！
1. **算 5 个数**：
   - $E[X] = \frac{1}{\lambda}$，$\operatorname{Var}(X) = \frac{1}{\lambda^2}$；
   - $E[Y] = E[X] + E[N] = \frac{1}{\lambda} + 0 = \frac{1}{\lambda}$；
   - 由 $X \perp N$：$\operatorname{Var}(Y) = \operatorname{Var}(X) + \operatorname{Var}(N) = \frac{1}{\lambda^2} + \sigma^2$；
   - 由协方差线性性与独立性：$\operatorname{Cov}(X, Y) = \operatorname{Cov}(X, X+N) = \operatorname{Var}(X) + \operatorname{Cov}(X,N) = \frac{1}{\lambda^2}$。
2. **代 LMMSE 公式并通分化简**（分子分母同乘 $\lambda^2$）：
   $$\hat{E}[X \mid Y] = \frac{1}{\lambda} + \frac{1/\lambda^2}{1/\lambda^2 + \sigma^2}\left(Y - \frac{1}{\lambda}\right) = \frac{1}{\lambda} + \frac{1}{1+\lambda^2\sigma^2}\left(Y - \frac{1}{\lambda}\right) = \frac{Y + \lambda\sigma^2}{1 + \lambda^2\sigma^2}$$
3. **代 MSE 公式并化简**：
   $$\operatorname{MSE} = \operatorname{Var}(X) - \frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)} = \frac{1}{\lambda^2} - \frac{1/\lambda^4}{1/\lambda^2 + \sigma^2} = \frac{1}{\lambda^2}\left(1 - \frac{1}{1+\lambda^2\sigma^2}\right) = \frac{\sigma^2}{1 + \lambda^2\sigma^2}$$
4. **物理极限验算（考场 5 秒检查有没有算错！）**：
   - 无噪声 $\sigma^2 \to 0$：$\hat{E}[X|Y] \to Y$，$\operatorname{MSE} \to 0$（完美恢复！）✓
   - 噪声无穷大 $\sigma^2 \to \infty$：$\hat{E}[X|Y] \to \frac{1}{\lambda} = E[X]$，$\operatorname{MSE} \to \frac{1}{\lambda^2} = \operatorname{Var}(X)$（放弃观测、退回均值猜测！）✓

---

## 第五部分：第 4 课关键词表与随堂自测

| 题目关键词 | 第一反应 |
| :--- | :--- |
| Jointly Gaussian + 协方差矩阵 | 对角线读方差，副对角线读协方差；条件分布直接套 LMMSE 均值与方差 |
| $P(|W-a|\ge b)$ 表达成 $\Phi(u)$ | **除以标准差 $\sigma$（不是方差 $\sigma^2$！）** |
| $E[X \mid U]$（无帽子）且 $X=g(U)$ | 送分题：$E[X \mid U] = X$，$\operatorname{MSE} = 0$ |
| $\hat{E}[X \mid Y]$（有帽子） | 不看具体分布！只算 $E[X],E[Y],\operatorname{Var}(X),\operatorname{Var}(Y),\operatorname{Cov}(X,Y)$ 代公式 |

### 随堂自测（含详解）
1. **练习 1**：若 $Y = 2X + N$，$X \sim N(0, 1)$，$N \sim N(0, 4)$ 且 $X \perp N$，求 $X \mid (Y=4)$ 的条件分布与估计误差方差。
2. **练习 2**：若 $(X, Y)$ 联合均匀分布在三角形 $\{(x,y): 0 \le y \le x \le 1\}$ 上，直觉上 $E[X \mid Y=y]$ 是多少？

**参考解析**：
1. $(X, Y)$ 零均值联合高斯，$\operatorname{Var}(X)=1$，$\operatorname{Var}(Y) = 4(1) + 4 = 8$，$\operatorname{Cov}(X,Y) = 2\operatorname{Var}(X) = 2$。条件均值 $\frac{2}{8}(4) = 1$，条件方差 $1 - \frac{4}{8} = \frac{1}{2}$，故 $X\mid(Y=4) \sim N(1,\ 1/2)$，误差方差为 $1/2$。
2. 给定 $Y = y$ 时，$X$ 在区间 $[y, 1]$ 上均匀分布，所以中点就是条件期望：$E[X \mid Y=y] = \frac{y+1}{2}$（恰好还是线性的！这正是 PPT Part 3 Example 3.1 的经典结论！）。
