<!-- PAGE 1: 纸 1 正面 · Part 1–2 概率基础、四种收敛、极限定理与 Chernoff + HW1 Q1–Q5 -->

<!-- COL 1 -->
# Part 1 · 考场必备概率地基（只留真正要用的）
[t 期望与方差] 期望 $E[X]$ 是“长期平均值”，方差 $\operatorname{Var}(X)$ 衡量“围绕均值的波动大小”，标准差 $\sigma=\sqrt{\operatorname{Var}(X)}$。做题最常用的两个展开式：
> $\operatorname{Var}(X)=E[X^2]-(E[X])^2,\qquad \operatorname{Var}(aX+bY)=a^2\operatorname{Var}(X)+b^2\operatorname{Var}(Y)+2ab\operatorname{Cov}(X,Y)$
[trap 易错] **$\operatorname{Var}(X-Y)$ 绝不是两个方差相减！** 当 $X,Y$ 独立（或不相关）时，$\operatorname{Cov}(X,Y)=0$，所以 $\operatorname{Var}(X-Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)$（方差越减越相加！）。另外 $\operatorname{Cov}(X,X)=\operatorname{Var}(X)$，$\operatorname{Cov}(aX+b,cY+d)=ac\operatorname{Cov}(X,Y)$（加常数不影响协方差）。
[t 条件概率与全概率] $P(A\mid B)=\frac{P(A\cap B)}{P(B)}$。互斥划分 $B_1,\dots,B_m$ 下，全概率 $P(A)=\sum_i P(A\mid B_i)P(B_i)$；已知结果 $A$ 倒推原因 $B_k$ 用贝叶斯 $P(B_k\mid A)=\frac{P(A\mid B_k)P(B_k)}{\sum_i P(A\mid B_i)P(B_i)}$。
[t 概率连续性与 Borel-Cantelli] 单调递增事件列 $A_1\subseteq A_2\subseteq\cdots$ 有 $P(\bigcup A_n)=\lim P(A_n)$；单调递减事件列 $A_1\supseteq A_2\supseteq\cdots$ 有 $P(\bigcap A_n)=\lim P(A_n)$。判断事件 $A_n$ 会不会“无穷多次发生（i.o.）”用两条 **Borel-Cantelli 引理**：
① **第一引理（不需要独立）**：若 $\sum_{n=1}^\infty P(A_n)<\infty$，则 $P(A_n\text{ 无穷多次发生})=0$（几乎必然只发生有限次）。
② **第二引理（必须相互独立！）**：若 $A_n$ 相互独立且 $\sum_{n=1}^\infty P(A_n)=\infty$，则 $P(A_n\text{ 无穷多次发生})=1$。
[t Jensen 不等式与失效率] 若函数 $g(x)$ 向下凸（二阶导 $g''\ge 0$，如 $x^2, e^x, -\ln x$），则先算期望再套函数更小：$g(E[X])\le E[g(X)]$（凹函数如 $\ln x,\sqrt x$ 反向）。对于寿命 $T\ge 0$，**失效率（Hazard Rate）** $h(t)=\frac{f_T(t)}{1-F_T(t)}$ 表示“活到 $t$ 之后瞬间坏掉的速率”，反推生存函数 $P(T>t)=\exp(-\int_0^t h(u)\,du)$；指数分布 $h(t)\equiv\lambda$ 恒定，对应无记忆性。
[t 变量变换与逆 CDF 抽样（容易忘的公式！）] 若 $Y=g(X)$ 严格单调可微，密度变换为 $f_Y(y)=f_X(g^{-1}(y))\left|\frac{d}{dy}g^{-1}(y)\right|$（多解时把所有根 $x_k$ 的 $\frac{f_X(x_k)}{|g'(x_k)|}$ 相加）；向量变换乘 Jacobian：$f_{\mathbf Y}(\mathbf y)=f_{\mathbf X}(g^{-1}(\mathbf y))\left|\det\frac{\partial\mathbf x}{\partial\mathbf y}\right|$（极坐标 $dx\,dy=r\,dr\,d\theta$）。**逆 CDF 抽样**：$U\sim U[0,1]\Rightarrow X=F^{-1}(U)$（如生成 $\mathrm{Exp}(\lambda)$ 取 $X=-\frac{1}{\lambda}\ln(1-U)$）。
|常见分布¦均值 $E[X]$¦方差 $\operatorname{Var}(X)$¦MGF $M_X(t)=E[e^{tX}]$¦特征函数 $\Phi_X(u)=E[e^{juX}]$
|$\mathrm{Be}(p)$¦$p$¦$p(1-p)$¦$1-p+pe^t$¦$1-p+pe^{ju}$
|$\mathrm{Bin}(n,p)$¦$np$¦$np(1-p)$¦$(1-p+pe^t)^n$¦$(1-p+pe^{ju})^n$
|$\mathrm{Geom}(p)$ ($k\ge 1$)¦$1/p$¦$(1-p)/p^2$¦$\frac{pe^t}{1-(1-p)e^t}$¦$\frac{pe^{ju}}{1-(1-p)e^{ju}}$
|$\mathrm{Poi}(\lambda)$¦$\lambda$¦$\lambda$¦$\exp(\lambda(e^t-1))$¦$\exp(\lambda(e^{ju}-1))$
|$U[a,b]$¦$(a+b)/2$¦$(b-a)^2/12$¦$\frac{e^{tb}-e^{ta}}{t(b-a)}$¦$\frac{e^{jub}-e^{jua}}{ju(b-a)}$
|$\mathrm{Exp}(\lambda)$¦$1/\lambda$¦$1/\lambda^2$¦$\frac{\lambda}{\lambda-t}\ (t<\lambda)$¦$\frac{\lambda}{\lambda-ju}$
|$N(\mu,\sigma^2)$¦$\mu$¦$\sigma^2$¦$\exp(\mu t+\frac{1}{2}\sigma^2t^2)$¦$\exp(ju\mu-\frac{1}{2}\sigma^2u^2)$

# Part 2 §1 · 四种收敛到底在讲什么？（大白话讲透）
[t 为什么有四种收敛] 普通数列每个 $n$ 只是一个数；而随机变量 $X_n(\omega)$ 是样本空间上的函数（想象全班每位同学 $\omega$ 在第 $1,2,\dots,n$ 次测验的成绩曲线）。衡量“$X_n$ 越来越像 $X$”有 4 种完全不同的角度：
① **几乎必然收敛（a.s.）**：$P(\{\omega:\lim_{n\to\infty}X_n(\omega)=X(\omega)\})=1$。大白话：**盯死全班每个人的完整成绩录像，几乎每个人最终都稳稳收敛到目标值**（允许概率为 0 的极个别坏样本发散，如 $U\sim U[0,1]$ 时 $U^n$ 仅在 $U=1$ 处不趋于 0，但 $P(U=1)=0$，故 $U^n\xrightarrow{a.s.}0$）。
② **均方收敛（m.s.）**：$E[X_n^2]<\infty$ 且 $\lim_{n\to\infty}E[(X_n-X)^2]=0$。大白话：**全班的平均平方误差趋于 0**。
③ **依概率收敛（p.）**：对任意 $\varepsilon>0$，$\lim_{n\to\infty}P(|X_n-X|>\varepsilon)=0$。大白话：**每次抓拍一张照片，偏离超过 $\varepsilon$ 的人数比例越来越小**。
④ **依分布收敛（d.）**：在极限分布 $F_X(x)$ 的**每一个连续点 $x$** 上，$\lim_{n\to\infty}F_{X_n}(x)=F_X(x)$。大白话：**不管谁考多少分，全班分数的直方图形状越来越像目标分布**（刻意跳过间断点，否则连确定常数 $1/n\to 0$ 在 $x=0$ 处都算不收敛）。
@convergence_map
[t 图怎么用] **顺着箭头省力证**：证出 a.s. 或 m.s.，立刻白送 p. 和 d.！其中 **m.s. $\Rightarrow$ p. 两行必会证明**：因 $(X_n-X)^2\ge 0$，直接套 Markov 不等式得 $P(|X_n-X|\ge\varepsilon)=P((X_n-X)^2\ge\varepsilon^2)\le \frac{E[(X_n-X)^2]}{\varepsilon^2}\to 0$。**逆着箭头一刀团灭**：只要否决了 d.，四种全部不成立；只要否决了 p.，a.s. 和 m.s. 全部不成立！
[t 两条逆向特例（考场神器）] ① **极限是确定常数 $c$ 时**：$X_n\xrightarrow{d.}c \implies X_n\xrightarrow{p.}c$（分布全挤在一点 $c$ 上，跑不掉了）。② **有一致有界（如 $|X_n|\le M$）或平方可积变量兜底时**：$X_n\xrightarrow{p.}X \implies X_n\xrightarrow{m.s.}X$（把极小概率下的爆炸尖峰封死了）。
[t 三个必须懂的经典反例] ① **p. 与 m.s. $\not\Rightarrow$ a.s.（移动缩小矩形 / 独立脉冲）**：宽度 $1/2^k\to 0$ 的矩形轮流扫过 $[0,1]$，单次抓拍误差与均方都趋于 0，但每点 $\omega$ 无穷多次被扫到在 $0,1$ 间跳（不 a.s.）；独立 $X_n\sim\mathrm{Be}(1/n)$ 同理（均方 $1/n\to 0$，但由 BC2 无穷多次取 1）。② **a.s. 与 p. $\not\Rightarrow$ m.s.（锚定尖峰）**：$X_n=n$ 在 $(0,1/n)$ 上、其余为 0，固定任何 $u>0$ 终恒为 0（a.s./p. 趋于 0），但 $E[X_n^2]=n^2\cdot\frac{1}{n}=n\to\infty$。③ **d. $\not\Rightarrow$ p.**：公平硬币 $X=\pm 1$，取 $X_n=-X$，同分布但 $|X_n-X|=2$ 永不接近。

+ HW1 Q4 (20分) · 连续映射与跳变反例
[hw 题干] 已知 $X_n\xrightarrow{a.s.}X$，$g:\mathbb R\to\mathbb R$ 是连续函数，定义分段函数 $h(x)=-1\ (x\le 0)$，$h(x)=1\ (x>0)$。分别判断 (a) $(g(X_n))_{n\ge 1}$ 与 (b) $(h(X_n))_{n\ge 1}$ 是否一定几乎必然收敛？若是，指出极限并证明；若否，举出不几乎必然收敛的反例。
[hw 解] **(a) 一定成立，用连续函数定义逐条轨道证**：① 记好样本集合 $A=\{\omega:\lim_{n\to\infty}X_n(\omega)=X(\omega)\}$，由已知 $X_n\xrightarrow{a.s.}X$ 得 $P(A)=1$。② 固定任意一个好样本 $\omega\in A$，对任意 $\varepsilon>0$，因为 $g$ 在点 $X(\omega)$ 处连续，所以存在 $\delta>0$，只要 $|x-X(\omega)|<\delta$ 就有 $|g(x)-g(X(\omega))|<\varepsilon$。③ 因为实数列 $X_n(\omega)\to X(\omega)$，存在 $N$ 使当 $n\ge N$ 时 $|X_n(\omega)-X(\omega)|<\delta$，代回即得 $|g(X_n(\omega))-g(X(\omega))|<\varepsilon$。④ 所以 $A$ 中每个样本都满足 $g(X_n(\omega))\to g(X(\omega))$，收敛事件概率为 1。
**(b) 不一定成立，在跳变点 $x=0$ 构造左右横跳的常数反例**：取确定性常数随机变量 $X_n=\frac{(-1)^n}{n}$，$X=0$。① 对所有样本 $\omega$，显然 $X_n=\frac{(-1)^n}{n}\to 0=X$，满足 $X_n\xrightarrow{a.s.}X$。② 但偶数项 $X_{2k}>0\Rightarrow h(X_{2k})=1$，奇数项 $X_{2k-1}<0\Rightarrow h(X_{2k-1})=-1$，即 $h(X_n)=(-1)^n$ 永不收敛，收敛概率为 0。
[ans 答案] **(a) 是，$g(X_n)\xrightarrow{a.s.}g(X)$。(b) 否，反例 $X_n=(-1)^n/n,\ X=0$，此时 $h(X_n)=(-1)^n$ 不收敛。**
[swap 换数] 如果 $h(x)$ 改在别的点 $x_0$ 跳变，立刻把反例改成 $X_n=x_0+(-1)^n/n,\ X=x_0$！如果题目额外给了“$X$ 在所有间断点处概率为 0”（如 $P(X=0)=0$），那坏样本概率为 0，结论变成成立。另外记住：连续映射定理对 a.s.、p.、d. 都成立，但对 m.s. 不一定成立！

<!-- COL 2 -->
# Part 2 §2 · Cauchy 准则（不知道极限是谁怎么判收敛？）
[t 为什么要学 Cauchy 准则] 不知道极限 $X$ 长什么样（如无穷级数 $S_n=\sum_{i=1}^n X_i$）时，**Cauchy 准则不用猜极限，只需查“越往后，任意两项 $X_m,X_n$ 是否越贴越近”！**
> 均方 Cauchy 准则：$X_n$ 均方收敛 $\iff E[X_n^2]<\infty$ 且 $\displaystyle\lim_{m,n\to\infty} E\big[(X_m-X_n)^2\big]=0$
[t 另两条与等价神器] ① 依概率 Cauchy：$X_n$ 依概率收敛 $\iff \forall\varepsilon>0,\ \lim_{m,n\to\infty}P(|X_m-X_n|>\varepsilon)=0$；② 几乎必然 Cauchy：$P(\lim_{m,n\to\infty}|X_m-X_n|=0)=1$；③ **相关函数捷径**：$X_n$ 均方收敛 $\iff \lim_{m,n\to\infty}E[X_mX_n]=L$ 存在且有限（此时 $E[(X_m-X_n)^2]\to L+L-2L=0$）。
[t 独立零均值求和黄金等式] 为什么题干总爱同时给“独立”和“零均值”？因为 $i\neq j$ 时交叉项 $E[X_iX_j]=E[X_i]E[X_j]=0$ 全部消掉，而且 $E[X_i^2]=\operatorname{Var}(X_i)$！所以对 $m>n$，作差消去前 $n$ 项后直接得到：
> $E\big[(S_m-S_n)^2\big]=E\left[\left(\sum_{i=n+1}^m X_i\right)^2\right]=\sum_{i=n+1}^m \operatorname{Var}(X_i)$
[trap 易错] **千万不能只看相邻两项 $|X_{n+1}-X_n|\to 0$ 就说满足 Cauchy！**（反例：$\ln(n+1)-\ln n\to 0$，但 $\ln n\to\infty$ 不收敛。）反过来，如果连相邻两项的差都不趋于 0，倒是可以立刻否决 Cauchy！
[t PPT 例题：$\sum X_k/k$ 的均方收敛] 已知 $E[X_i]=0,\ E[X_i^2]=1$ 且两两不相关，对 $Y_n=\sum_{k=1}^n\frac{X_k}{k}$ 有 $E[(Y_m-Y_n)^2]=\sum_{k=n+1}^m\frac{1}{k^2}$；因 $p$-级数 $\sum\frac{1}{k^p}$ 在 **$p>1$ 收敛、$p\le 1$ 发散**，尾部趋于 0，故均方收敛！

+ HW1 Q1 (10分) · 独立零均值级数的均方收敛充要条件
[hw 题干] 设 $X_1,X_2,\dots$ 相互独立，且 $E[X_i]=0,\ E[X_i^2]<\infty$，定义部分和 $S_n=\sum_{i=1}^n X_i$。利用均方 Cauchy 准则证明：$(S_n)_{n\ge 1}$ 均方收敛 $\iff \sum_{i=1}^\infty \operatorname{Var}(X_i)<\infty$。
[hw 解] ① **二阶矩有限**：由独立零均值，$E[S_n^2]=\sum_{i=1}^n \operatorname{Var}(X_i)<\infty$。
② **算均方距离**：不妨设 $m>n\ge 1$，作差得 $S_m-S_n=\sum_{i=n+1}^m X_i$。展开平方取期望，交叉项 $E[X_iX_j]=E[X_i]E[X_j]=0\ (i\neq j)$ 全消且 $E[X_i^2]=\operatorname{Var}(X_i)$，故 $E[|S_m-S_n|^2]=E\!\left[\left(\sum_{i=n+1}^m X_i\right)^2\right]=\sum_{i=n+1}^m \operatorname{Var}(X_i)$。
③ **双向等价**：由均方 Cauchy 准则，$(S_n)$ 均方收敛 $\iff \lim_{m,n\to\infty}\sum_{i=n+1}^m \operatorname{Var}(X_i)=0$。因 $\operatorname{Var}(X_i)\ge 0$，正项实数级数尾巴趋于 0 恰好等价于级数收敛，即 $\sum_{i=1}^\infty\operatorname{Var}(X_i)<\infty$。
[ans 答案] **核心桥梁等式 $E[|S_m-S_n|^2]=\sum_{i=n+1}^m\operatorname{Var}(X_i)$，由均方 Cauchy 准则与正项实数级数 Cauchy 准则即得证。**
[swap 换数] 如果题目换成加权级数 $S_n=\sum_{i=1}^n a_i X_i$（例如 PPT 原例 $\sum X_k/k$），每项方差变成 $a_i^2\operatorname{Var}(X_i)$，判据立刻变成 $\sum a_i^2\operatorname{Var}(X_i)<\infty$（套 $p$-级数 $\sum 1/k^p$ 在 $p>1$ 时收敛、$p\le 1$ 时发散）！如果均值不为 0，必须先减去均值，或者同时检查均值级数 $\sum E[X_i]$ 是否收敛。

# Part 2 §3 · 特征函数（CF）、大数定律（LLN）与中心极限定理（CLT）
[t 为什么引入特征函数？] 算独立和 $S_n=X_1+\cdots+X_n$ 的 PDF 要做 $n$ 重卷积；用特征函数（$j=\sqrt{-1}$）直接把卷积变乘法：
> $\Phi_X(u)=E[e^{juX}]\ (u\in\mathbb R),\qquad \text{三大性质：}\Phi_{X+Y}(u)=\Phi_X(u)\Phi_Y(u)\ (X\perp Y),\quad \Phi_{aX}(u)=\Phi_X(au),\quad \Phi_{X+b}(u)=e^{jub}\Phi_X(u)$
[t 特征函数的两大考场大招] ① 因为 $|e^{juX}|=1$，特征函数对任何变量都存在且满足 $\Phi_X(0)=1,\ |\Phi_X(u)|\le 1$，而且与分布一一对应。② **Lévy 连续性定理**：若对每个 $u\in\mathbb R$ 都有 $\Phi_{X_n}(u)\to\Phi(u)$，且极限函数 $\Phi(u)$ 在 $u=0$ 处连续，则 $X_n\xrightarrow{d.}X$；**反过来，只要某个点 $u$ 上 $\Phi_{X_n}(u)$ 极限不存在，或在 $u=0$ 处不连续 $\implies$ 立刻否决依分布收敛 $\implies$ 四种收敛全挂！**
[trap 易错] 缩放性质 $\Phi_{aX}(u)=\Phi_X(au)$ 是把 $a$ 乘进括号里面，**绝不是 $a\Phi_X(u)$！**（例：$\Phi_{X}(u)=\cos u \Rightarrow \Phi_{3X}(u)=\cos(3u)$，不是 $3\cos u$。）
[t 大数定律 LLN vs 中心极限定理 CLT（分母看清一眼秒分！）] 设 $X_i$ i.i.d.，均值 $\mu$，有限方差 $\sigma^2>0$，$S_n=\sum_{i=1}^n X_i$。**大数定律问平均值最终去哪里（分母除 $n$）；中心极限定理问平均值附近的随机波动长什么样（分母除 $\sigma\sqrt n$）！**
> LLN：$\dfrac{S_n}{n}\xrightarrow{a.s./p./m.s.}\mu\qquad\Big|\qquad$ CLT：$\dfrac{S_n-n\mu}{\sigma\sqrt n}\xrightarrow{d.}N(0,1)\quad\Longleftrightarrow\quad \bar X_n\approx N\!\left(\mu,\frac{\sigma^2}{n}\right)$
|对比项¦LLN 大数定律¦CLT 中心极限定理¦对称随机游走 $X_i=\pm 1$
|研究对象¦样本平均值 $S_n/n$¦标准化后的和 $\frac{S_n-n\mu}{\sigma\sqrt n}$¦$S_n$：四种全不收敛
|极限结果¦常数 $\mu$¦标准正态分布 $N(0,1)$¦$S_n/n$：四种全收敛到 0
|主要用途¦证明平均收敛到真均值¦近似算概率（减均值除标准差查 $\Phi$）¦$S_n/\sqrt n$：仅依分布收敛到 $N(0,1)$
[t 必会推导 1：均方 LLN（PPT p.23）] 设 $E[X_i]=\mu,\ \operatorname{Var}(X_i)\le c$ 且两两不相关：① $E[\frac{S_n}{n}]=\mu$；② 均方误差化方差：$E[(\frac{S_n}{n}-\mu)^2]=\operatorname{Var}(\frac{S_n}{n})$；③ 缩放并相加：$\operatorname{Var}(\frac{S_n}{n})=\frac{1}{n^2}\sum_{i=1}^n\operatorname{Var}(X_i)\le\frac{nc}{n^2}=\frac{c}{n}\to 0$，证毕！
[t 必会推导 2：CLT 特征函数展开（PPT p.25）] 设 $E[X_i]=0,\ E[X_i^2]=\sigma^2$，$Z_n=\frac{S_n}{\sigma\sqrt n}$：① $\Phi_{Z_n}(u)=[\Phi_{X_1}(\frac{u}{\sigma\sqrt n})]^n$；② 二阶泰勒展开（$j^2=-1$）：$\Phi_{X_1}(v)=1+jvE[X_1]+\frac{(jv)^2}{2}E[X_1^2]+o(v^2)=1-\frac{\sigma^2v^2}{2}+o(v^2)$；③ 代 $v=\frac{u}{\sigma\sqrt n}$ 得 $\Phi_{Z_n}(u)=[1-\frac{u^2}{2n}+o(\frac{1}{n})]^n\to e^{-u^2/2}$，由 Lévy 定理得 $Z_n\xrightarrow{d.}N(0,1)$！
[t CLT 考场近似公式（千万别放反 $\sqrt n$！）] 求总和区间概率用 $P(a\le S_n\le b)\approx\Phi\!\left(\frac{b-n\mu}{\sigma\sqrt n}\right)-\Phi\!\left(\frac{a-n\mu}{\sigma\sqrt n}\right)$；求样本均值误差用 $P(|\bar X_n-\mu|\le\varepsilon)\approx 2\Phi\!\left(\frac{\varepsilon\sqrt n}{\sigma}\right)-1$（样本均值标准差是 $\sigma/\sqrt n$，除以它等于乘上 $\sqrt n$！）。

+ HW1 Q2 (30分) · 对称随机游走的特征函数与收敛性
[hw 题干] 设 $X_1,X_2,\dots$ 相互独立，$P(X_i=1)=P(X_i=-1)=\frac{1}{2}$。定义 $S_n=\sum_{i=1}^n X_i$，$V_n=\frac{S_n}{\sqrt n}$，特征函数记为 $\Phi_Z(u)=E[e^{juZ}]$。(a) 求 $\Phi_{X_1},\Phi_{S_n},\Phi_{V_n}$（提示：$\cos u=\frac{e^{ju}+e^{-ju}}{2}$）；(b) 对每个固定实数 $u$，判断 $\Phi_{S_n}(u)$ 和 $\Phi_{V_n}(u)$ 是否收敛并求极限；(c) 判断 $(S_n)_{n\ge 1}$ 在 a.s.、m.s.、p.、d. 四种意义下是否收敛并说明理由。
[hw 解] **(a) 先算单步，再套独立相乘和缩放**：① $\Phi_{X_1}(u)=E[e^{juX_1}]=\frac{1}{2}e^{ju}+\frac{1}{2}e^{-ju}=\cos u$；② 因为 $X_i$ 独立同分布，$\Phi_{S_n}(u)=[\Phi_{X_1}(u)]^n=(\cos u)^n$；③ 缩放自变量（$a=1/\sqrt n$ 放进括号里），$\Phi_{V_n}(u)=\Phi_{S_n}\!\left(\frac{u}{\sqrt n}\right)=\left[\cos\!\left(\frac{u}{\sqrt n}\right)\right]^n$。
**(b) 逐点求极限**：① 看 $\Phi_{S_n}(u)=(\cos u)^n$，分三种 $u$ 讨论（$k\in\mathbb Z$）：当 $u=2k\pi$ 时 $\cos u=1\Rightarrow \Phi_{S_n}(u)\equiv 1\to 1$；当 $u=(2k+1)\pi$ 时 $\cos u=-1\Rightarrow \Phi_{S_n}(u)=(-1)^n$ 在 $\pm 1$ 间振荡，**极限不存在**；当 $u\neq k\pi$ 时 $|\cos u|<1\Rightarrow (\cos u)^n\to 0$。② 看 $\Phi_{V_n}(u)$：因 $E[X_i]=0,\ \operatorname{Var}(X_i)=1$，直接由 CLT（或用泰勒展开 $\cos x=1-\frac{x^2}{2}+o(x^2)$ 得 $\left[1-\frac{u^2}{2n}+o(1/n)\right]^n\to e^{-u^2/2}$），对每个实数 $u$ 都有 $\Phi_{V_n}(u)\to e^{-u^2/2}$。
**(c) 一刀团灭 $S_n$ 的四种收敛**：如果 $S_n$ 依分布收敛，特征函数必须在**每一个 $u\in\mathbb R$** 上都收敛。但由 (b) 取 $u=\pi$，$\Phi_{S_n}(\pi)=(-1)^n$ 发散，故 $S_n$ **不依分布收敛**。又因为 a.s.、m.s.、p. 都会推出 d.，所以 **$S_n$ 在四种意义下全都不收敛**！
[ans 答案] **(a) $\cos u$，$(\cos u)^n$，$[\cos(u/\sqrt n)]^n$。(b) $\Phi_{S_n}$ 在 $2k\pi$ 趋于 $1$，在 $(2k+1)\pi$ 发散，其余趋于 $0$；$\Phi_{V_n}(u)\to e^{-u^2/2}$。(c) $S_n$ 四种收敛全不成立。**
[swap 换数] 如果换成非对称 $P(X_i=1)=p,\ P(X_i=-1)=q$ 或其他离散值：照样 ① 写 $\Phi_{X_1}(u)=\sum p_k e^{jux_k}$；② 独立和直接 $n$ 次方，缩放 $S_n/c_n$ 把 $u$ 换成 $u/c_n$；③ 算 $V_n=(S_n-n\mu)/(\sigma\sqrt n)$ 的极限直接二阶展开 $\Phi_{X_1}(v)=1+jv\mu-\frac{1}{2}E[X_1^2]v^2+o(v^2)$ 得 $e^{-u^2/2}$！

<!-- COL 3 -->
# Part 2 §4 · Markov、Chebyshev、MGF、Chernoff 与大偏差
[t 为什么需要概率不等式？] 只知道均值或方差、不知道完整分布时，算不出精确概率，只能算**概率上界（最多是多少）**。
① **Markov 不等式（前提：$X\ge 0$ 必须非负！）**：$P(X\ge a)\le \frac{E[X]}{a}\ (a>0)$。直觉：10 个人共 100 元（均值 10），拿至少 50 元的人最多 2 个（$\le 10/50=20\%$）。**3 行证明**：因 $X\ge 0$，恒有 $X\ge a\mathbf 1_{\{X\ge a\}}$，两边取期望得 $E[X]\ge aE[\mathbf 1_{\{X\ge a\}}]=aP(X\ge a)$，两边除以 $a$ 即得！
② **Chebyshev 不等式**：把非负变量 $Y=(X-\mu)^2$ 代入 Markov，立刻得 $P(|X-\mu|\ge\varepsilon)=P((X-\mu)^2\ge\varepsilon^2)\le \frac{\sigma^2}{\varepsilon^2}$。
[t 矩生成函数 MGF 与高斯配方] $M_X(t)=E[e^{tX}]$（与特征函数区别：去掉了虚数 $j$，不一定处处有限）。求导得矩：$M_X'(0)=E[X],\ M_X''(0)=E[X^2]$；对数 MGF 二阶导直接得方差：$(\ln M_X)''(0)=\operatorname{Var}(X)$。独立变量相加同样变相乘：$M_{X+Y}(t)=M_X(t)M_Y(t)$，$M_{S_n}(t)=[M_X(t)]^n$。**高斯 MGF 配方推导**：把 $tz-\frac{(z-\mu)^2}{2\sigma^2}$ 配方成 $-\frac{(z-\mu-\sigma^2t)^2}{2\sigma^2}+\mu t+\frac{1}{2}\sigma^2t^2$，提出不含 $z$ 的 $e^{\mu t+\frac{1}{2}\sigma^2t^2}$，剩下的新正态密度积分恒等于 1！
[t Chernoff Bound 的核心思路] Chebyshev 上界按 $1/c^2$ 衰减太松了；想拿更紧的指数衰减上界，又因为 $Z$ 可能取负数不能直接用 Markov，所以**先给 $Z$ 套上永远为正的指数函数 $e^{tZ}>0$，再用 Markov，最后对参数 $t$ 求导找最小上界！**
> 单变量：$P(Z\ge a)\le \inf_{t\ge 0}e^{-ta}M_Z(t)$
> i.i.d. 均值：$P\!\left(\frac{S_n}{n}\ge a\right)\le e^{-nI(a)},\qquad I(a)=\sup_{\theta\in\mathbb R}\{\theta a-\ln M_X(\theta)\}$
[t 大偏差理论（Cramér 定理）vs CLT] 当偏差随 $n$ 缩小时（如偏离 $O(1/\sqrt n)$，正常波动），用 **CLT 正态近似**；当偏差是固定常数 $a>\mu$（如均值 10 却问超过 15，极端罕见事件）时，用 **大偏差指数衰减** $\frac{1}{n}\ln P(S_n/n\ge a)\to -I(a)$。
- PPT 原例 1：$X_i\sim\mathrm{Exp}(1)\Rightarrow M(\theta)=\frac{1}{1-\theta}\ (\theta<1)$，对 $\theta a+\ln(1-\theta)$ 求导得 $\theta^*=1-\frac{1}{a}$，速率函数 $I(a)=a-1-\ln a$。
- PPT 原例 2：$X_i\sim\mathrm{Be}(p)\Rightarrow M(\theta)=1-p+pe^\theta$，求导得 $I(a)=a\ln\frac{a}{p}+(1-a)\ln\frac{1-a}{1-p}$（即 KL 散度）。

+ HW1 Q3 (20分) · Chernoff 界证明与高斯最优上界
[hw 题干] (a) 设 $Z$ 均值有限，且 MGF $M_Z(t)=E[e^{tZ}]$ 对一切 $t\ge 0$ 有限。用 Markov 不等式证明：对任意 $c\ge 0,\ t\ge 0$，有 $P(Z\ge E[Z]+c)\le e^{-t(E[Z]+c)}M_Z(t)$。(b) 若 $Z\sim N(\mu,\sigma^2)\ (\sigma>0)$，对每个 $c\ge 0$ 求 (a) 中的最优 Chernoff 上界，并给出取到最优的 $t^*$。
[hw 解] **(a) 4 步标准证明**：① 当 $t=0$ 时，右边 $=e^0 M_Z(0)=1\cdot E[1]=1$，因为任何概率都 $\le 1$，不等式自动成立。② 当 $t>0$ 时，函数 $z\mapsto e^{tz}$ 严格单调递增，所以事件 $\{Z\ge E[Z]+c\}$ 与 $\{e^{tZ}\ge e^{t(E[Z]+c)}\}$ 完全等价，概率相等。③ 因为 $e^{tZ}>0$ 恒非负且 $e^{t(E[Z]+c)}>0$，套 Markov 不等式得：
$P(Z\ge E[Z]+c)=P(e^{tZ}\ge e^{t(E[Z]+c)})\le \frac{E[e^{tZ}]}{e^{t(E[Z]+c)}}=e^{-t(E[Z]+c)}M_Z(t)$。
**(b) 代入高斯 MGF 再求导找最小值**：① 已知 $Z\sim N(\mu,\sigma^2)$ 时 $E[Z]=\mu$，$M_Z(t)=\exp(\mu t+\frac{1}{2}\sigma^2 t^2)$。② 代入 (a) 的右边，发现 $-\mu t$ 和 $+\mu t$ 刚好抵消：
$e^{-t(\mu+c)}e^{\mu t+\frac{1}{2}\sigma^2 t^2}=\exp\!\left(\frac{1}{2}\sigma^2 t^2 - ct\right)$。
③ 指数函数递增，所以只需最小化指数部分 $g(t)=\frac{1}{2}\sigma^2 t^2 - ct$（限制 $t\ge 0$）。求导置 0：$g'(t)=\sigma^2 t - c=0\Rightarrow t^*=\frac{c}{\sigma^2}$。因为 $c\ge 0,\ \sigma^2>0$，所以 $t^*\ge 0$ 合法，且 $g''(t)=\sigma^2>0$ 确认是唯一全局最小值点（$c=0$ 时 $t^*=0$ 落在边界）。④ 把 $t^*=c/\sigma^2$ 代回 $g(t)$：$g(t^*)=\frac{1}{2}\sigma^2\frac{c^2}{\sigma^4}-\frac{c^2}{\sigma^2}=-\frac{c^2}{2\sigma^2}$，得最优上界。
[ans 答案] **(a) 证毕。(b) 最优参数 $t^*=\dfrac{c}{\sigma^2}$，最优上界 $P(Z\ge \mu+c)\le \exp\!\left(-\dfrac{c^2}{2\sigma^2}\right)$。**
[swap 换数] ① 换成**下尾** $P(Z\le \mu-c)$：只要把变量取负号变成 $P(-Z\ge -\mu+c)$ 再照套上尾（或者取 $t<0$ 让 $e^{tZ}$ 反向单调）！② 换成**别的分布**（如指数/泊松/伯努利）：直接从左表抄对应的 $M_Z(t)$，写出 $\psi(t)=\ln M_Z(t)-ta$，求导 $\psi'(t)=0$ 解 $t^*$，核对 $t^*\ge 0$ 且在 MGF 收敛域内即可！

+ HW1 Q5 (20分) · 均匀相位下的两列随机变量
[hw 题干] 设 $\Theta\sim U[0,2\pi)$。判断下列两列随机变量在 a.s.、m.s.、p.、d. 四种意义下是否收敛；若收敛指出极限，并给出所有收敛与不收敛的证明：(a) $X_n=\cos(n\Theta)\ (n\ge 1)$；(b) $Y_n=|1-\Theta/\pi|^n\ (n\ge 1)$。
[hw 解] **(a) $X_n=\cos(n\Theta)$：仅依分布收敛，其余三种全挂！**
① **证依分布收敛**：记 $U_n=n\Theta\bmod 2\pi\in[0,2\pi)$。$n\Theta$ 均匀分布在 $[0,2\pi n)$ 上，对任意 $0\le a<b<2\pi$，落回 $[a,b)$ 对应 $n$ 段等长小区间，总概率 $=n\cdot\frac{b-a}{2\pi n}=\frac{b-a}{2\pi}$，所以 $U_n\sim U[0,2\pi)$。由余弦周期性，$X_n=\cos(U_n)$ 与 $\cos\Theta$ 分布完全相同，故 **$X_n\xrightarrow{d.}\cos\Theta$**。
② **用均方 Cauchy 否决 m.s.**：记住两条三角公式：**$\cos^2\alpha=\frac{1+\cos 2\alpha}{2}$**、**$\cos\alpha\cos\beta=\frac{\cos(\alpha-\beta)+\cos(\alpha+\beta)}{2}$**，以及对任意非零整数 $k$ 有 $\int_0^{2\pi}\cos(k\theta)\,d\theta=0$。由此得 $E[X_n^2]=\frac{1}{2\pi}\int_0^{2\pi}\frac{1+\cos(2n\theta)}{2}\,d\theta=\frac{1}{2}$，而 $m\neq n$ 时 $E[X_nX_m]=\frac{1}{4\pi}\int_0^{2\pi}[\cos((n-m)\theta)+\cos((n+m)\theta)]\,d\theta=0$。所以对任意 $m\neq n$：$E[(X_n-X_m)^2]=E[X_n^2]+E[X_m^2]-2E[X_nX_m]=\frac{1}{2}+\frac{1}{2}-0=1\not\to 0$，**不均方收敛**！
③ **用有界分裂法否决 p. 与 a.s.**：记 $A=\{|X_n-X_m|>1/2\}$。在 $A^c$ 上 $(X_n-X_m)^2\le \frac{1}{4}$；在 $A$ 上因 $|X_n|,|X_m|\le 1$ 有 $|X_n-X_m|\le 2\Rightarrow (X_n-X_m)^2\le 4$。所以 $1=E[(X_n-X_m)^2]\le \frac{1}{4}P(A^c)+4P(A)\le \frac{1}{4}+4P(A)\implies P(|X_n-X_m|>1/2)\ge\frac{3}{16}\not\to 0$。依概率 Cauchy 失败，故**不依概率收敛，从而也不几乎必然收敛**！
**(b) $Y_n=|1-\Theta/\pi|^n$：四种意义全部收敛到 0！**
① 先看底数 $U=|1-\Theta/\pi|\in[0,1]$。对任意 $0\le u\le 1$，$P(U\le u)=P(\pi(1-u)\le\Theta\le\pi(1+u))=\frac{2\pi u}{2\pi}=u$，故 $U\sim U[0,1]$。
② **证 a.s.**：事件 $\{U=1\}=\{\Theta=0\}$ 概率为 0；在概率为 1 的事件 $\{0\le U<1\}$ 上，每个样本 $U(\omega)$ 都是小于 1 的固定数，所以 $Y_n(\omega)=U(\omega)^n\to 0$，即 **$Y_n\xrightarrow{a.s.}0$**。
③ **证 m.s.**：$E[(Y_n-0)^2]=E[U^{2n}]=\int_0^1 u^{2n}\,du=\frac{1}{2n+1}\to 0$，即 **$Y_n\xrightarrow{m.s.}0$**。
④ 由强弱关系 **a.s. → p. → d.**，立刻推出 **p. 和 d. 也全部收敛到 0**！
[ans 答案] **(a) 仅依分布收敛到 $\cos\Theta$（m.s.、p.、a.s. 均不成立）。(b) 四种收敛全部成立，极限均为 $0$。**
[swap 换数] 遇到“同分布但频率越来越快振荡”的变量（如 $\sin(n\Theta)$），套路和 (a) 一模一样：同分布保 d.，算正交积分否 m.s.，用有界变量分裂 $1\le \varepsilon^2+M^2P(A)$ 否 p. 再否 a.s.！遇到底数在 $[0,1]$ 的 $n$ 次方，先算底数分布，只要底数 $=1$ 的概率为 0 就立刻 a.s. $\to 0$，再积一下 $E[U^{2n}]$ 即可！

! 纸 1 正面 · 英文考题关键词 → 第一反应（Part 1–2 / HW1）
|考卷英文关键词¦第一反应（直接拿哪招）
|Almost sure / in m.s. / in prob. / in dist.¦先画 **a.s./m.s. → p. → d.** 图：顺箭头白送，逆箭头团灭
|Cauchy criterion / $\sum\operatorname{Var}(X_i)<\infty$¦不知道极限时算 $E[(S_m-S_n)^2]$，独立零均值交叉项全为 0
|Characteristic function $\Phi_Z(u)=E[e^{juZ}]$¦独立相乘、缩放 $\Phi_{aX}(u)=\Phi_X(au)$；某点发散则四种全挂
|Chernoff bound / MGF $M_Z(t)=E[e^{tZ}]$¦先 $t=0$ 单独写，再 $t>0$ 套 $e^{tZ}$ 用 Markov，最后对 $t$ 求导置 0
|Continuous function $g(X_n)$ / jump $h(X_n)$¦连续函数固定好样本 $\omega\in A$ 证；跳点处用 $X_n=x_0+(-1)^n/n$ 反例

<!-- PAGE 2: 纸 1 背面 · Part 3 随机向量、正交性、MMSE/LMMSE、联合高斯、新息与卡尔曼 + HW2 Q1–Q5 -->

<!-- COL 4 -->
# Part 3 §1–§2 · 随机向量、协方差矩阵与正交性原理
[t 协方差矩阵怎么读？] 对随机向量 $\mathbf X=(X_1,\dots,X_n)^T$，协方差矩阵 $C_X=\operatorname{Cov}(\mathbf X)=E[(\mathbf X-\boldsymbol\mu)(\mathbf X-\boldsymbol\mu)^T]$ 中，**主对角线第 $i$ 项是方差 $\operatorname{Var}(X_i)$（不是标准差！）**，第 $(i,j)$ 项是协方差 $\operatorname{Cov}(X_i,X_j)$。协方差矩阵永远对称半正定（对任意向量 $\mathbf a$，$\mathbf a^T C_X \mathbf a=\operatorname{Var}(\mathbf a^T\mathbf X)\ge 0$）。
[t 线性变换公式] 若 $\mathbf Y=A\mathbf X+\mathbf b$，则均值和协方差矩阵直接线性变换：
> $E[\mathbf Y]=A E[\mathbf X]+\mathbf b,\qquad \operatorname{Cov}(\mathbf Y)=A\operatorname{Cov}(\mathbf X)A^T,\qquad \operatorname{Cov}(A\mathbf X,B\mathbf Z)=A\operatorname{Cov}(\mathbf X,\mathbf Z)B^T$
[t 正交性原理到底在讲什么？] 我们想用观测 $Y$ 去猜看不见的真值 $X$，目标是让均方误差 $\mathrm{MSE}=E[(X-\hat X)^2]$ 最小。把随机变量想象成空间里的向量，内积就是 $E[XY]$，“距离平方”就是均方误差。点到平面最短距离是**垂直投影**——所以最优估计器 $Z^*$ 的充要条件就是：**误差 $e=X-Z^*$ 必须和估计空间 $V$ 里的所有元素都垂直（正交）！**
> 正交性原理：$Z^*\in V$ 最小化 $E[(X-Z)^2]\ \Longleftrightarrow\ E\big[(X-Z^*)Z\big]=0\ (\forall Z\in V)$，此时 $E[X^2]=E[(Z^*)^2]+E[e^2]$
|易混概念¦判断条件¦大白话区别
|正交¦$E[XY]=0$¦Orthogonal：内积为 0（不用减均值）
|不相关¦$\operatorname{Cov}(X,Y)=E[XY]-E[X]E[Y]=0$¦Uncorrelated：线性相关为 0；至少一零均值时才等价于正交
|独立¦联合分布 = 边缘分布相乘¦Independent：完全互不影响；独立必不相关，反之一般不成立（联合高斯除外！）

# Part 3 §3 · MMSE vs LMMSE（看期望上有没有帽子！）
[t 三种估计器一眼分清] 没观测时，猜常数 $b$ 的最优解是均值 $E[X]$（最小误差 $\operatorname{Var}(X)$）。有了观测 $Y$ 后，允许用什么函数猜 $X$，决定了你是 MMSE 还是 LMMSE：
|对比项¦MMSE（条件期望）¦LMMSE（线性最小均方估计）
|PPT 与作业记号¦**$E[X\mid Y]$（没帽子！）**¦**$\hat E[X\mid Y]$（有帽子！）**
|允许的估计器形式¦任意合适函数 $g(Y)$（可非线性）¦只能是仿射直线 $aY+b$（向量版 $A\mathbf Y+\mathbf b$）
|需要的统计信息¦通常需要完整联合/条件分布¦**不需要联合分布！只要均值、方差、协方差**
|误差排序¦$\mathrm{MSE}_{\mathrm{MMSE}}\le \mathrm{MSE}_{\mathrm{LMMSE}}\le \operatorname{Var}(X)$（信息越多、函数族越宽，误差越小）¦特殊情况：**联合高斯时 MMSE = LMMSE！**
[t 标量与向量 LMMSE 必背公式（含 MSE 完整推导步骤！）] 设 $\hat X=aY+b$，误差 $e=X-aY-b$。① 由正交条件 $E[e]=0$ 得 $b=E[X]-aE[Y]$，代回得 $e=(X-\mu_X)-a(Y-\mu_Y)$；② 由 $E[e(Y-\mu_Y)]=0$ 得 $\operatorname{Cov}(X,Y)-a\operatorname{Var}(Y)=0\implies a=\frac{\operatorname{Cov}(X,Y)}{\operatorname{Var}(Y)}$；③ **算 MSE 的关键展开（必会！）**：因 $E[e]=0$，所以 $\mathrm{MSE}=E[e^2]=\operatorname{Var}(X)+a^2\operatorname{Var}(Y)-2a\operatorname{Cov}(X,Y)$，把 $a=\frac{\operatorname{Cov}(X,Y)}{\operatorname{Var}(Y)}$ 代进去合并两项 $\frac{\operatorname{Cov}^2}{\operatorname{Var}(Y)}-2\frac{\operatorname{Cov}^2}{\operatorname{Var}(Y)}$，立刻得整个 Part 3 最核心的公式：
> $\hat E[X\mid Y]=\underbrace{E[X]}_{\text{初始猜测}}+\underbrace{\frac{\operatorname{Cov}(X,Y)}{\operatorname{Var}(Y)}}_{\text{修正系数}}\underbrace{(Y-E[Y])}_{\text{新观测偏差}},\qquad \mathrm{MSE}=\operatorname{Var}(X)-\frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)}$
> 向量版：$\hat E[\mathbf X\mid \mathbf Y]=\boldsymbol\mu_X+C_{XY}C_Y^{-1}(\mathbf Y-\boldsymbol\mu_Y),\qquad C_e=C_X-C_{XY}C_Y^{-1}C_{YX}$
[t 无观测时的最优常数估计] 展开 $J(b)=E[(X-b)^2]=E[X^2]-2bE[X]+b^2$，求导 $J'(b)=-2E[X]+2b=0\implies b^*=E[X]$，代回得 $\mathrm{MSE}_{\min}=E[(X-E[X])^2]=\operatorname{Var}(X)$。
[t 怎么直觉记住 LMMSE？] 没观测时猜平均值 $E[X]$；看到观测 $Y$ 后，按它偏离正常均值 $E[Y]$ 的程度乘以修正系数加上去！噪声越小越信新观测，噪声越大越信初始均值。塔式性质：$E[E[X\mid Y_1,Y_2]\mid Y_1]=E[X\mid Y_1]$，特别地 $E[E[X\mid Y]]=E[X]$。

+ HW2 Q3 (10分) · 已知 $U$ 的条件期望与 MSE（千万别乱积分！）
[hw 题干] 设 $U\sim U[0,1]$，定义 $X=\frac{1}{1+U}$。求条件期望 $E[X\mid U]$ 以及它的均方误差 $E\big[(X-E[X\mid U])^2\big]$。
[hw 解] ① **先看清符号**：题目问的是**没帽子**的条件期望 $E[X\mid U]$，不是普通期望 $E[X]$！
② **求 $E[X\mid U]$**：只要知道了 $U=u$（比如 $U=0.5$），$X=\frac{1}{1+0.5}=\frac{2}{3}$ 就被完全确定、没有任何随机性了。利用条件期望基本性质 $E[g(U)\mid U]=g(U)$，直接得出：
$E[X\mid U]=E\!\left[\frac{1}{1+U}\middle| U\right]=\frac{1}{1+U}=X$（完全不需要做积分！）。
③ **算均方误差 MSE（把误差代进去一步步算）**：先把估计结果代入误差，得 $X-E[X\mid U]=X-X=0$（误差恒为 0）。再平方取期望：
$\mathrm{MSE}=E\big[(X-E[X\mid U])^2\big]=E[0^2]=0$。
[ans 答案] **$E[X\mid U]=\dfrac{1}{1+U}$，$\mathrm{MSE}=0$。**
[swap 换数] 只要看到 $X=g(U)$（如 $U^2+3U+1$、$e^U$）且问没帽子的 $E[X\mid U]$，一律直接写 $g(U)$、$\mathrm{MSE}=0$！如果多了独立零均值噪声 $X=g(U)+N$，则 $E[X\mid U]=g(U)+E[N]=g(U)$，误差就是 $N$，所以 $\mathrm{MSE}=E[N^2]=\operatorname{Var}(N)$。
[trap 易错对比] 一定要看清三个完全不同的问法：$E[X]=\int_0^1\frac{1}{1+u}\,du=\ln 2$（普通均值才要积分）；$E[X\mid U]=\frac{1}{1+U}$（随机变量）；$E[X\mid U=0.5]=\frac{2}{3}$（具体数值）。另外，如果题干问带帽子的线性估计 $\hat E[X\mid U]$，只能用直线 $aU+b$ 逼近，不能直接写 $\frac{1}{1+U}$！

+ HW2 Q4 (10分) · 指数信号加高斯噪声的 LMMSE
[hw 题干] 设 $Y=X+N$，其中 $X$ 与 $N$ 相互独立，$N\sim N(0,\sigma^2)$，$X\sim\mathrm{Exp}(\lambda)$，已知 $\lambda>0,\ \sigma^2>0$。求线性最小均方估计 $\hat E[X\mid Y]$ 及其均方误差（提示：$E[X]=1/\lambda,\ \operatorname{Var}(X)=1/\lambda^2$）。
[hw 解] 看到带帽子的 $\hat E[X\mid Y]$ 就知道求 LMMSE（虽然 $X$ 不是高斯、不满足联合高斯，但 LMMSE 只需要均值、方差、协方差！），固定走 5 步：
① **算均值**：$E[X]=\frac{1}{\lambda}$，$E[N]=0\implies E[Y]=E[X]+E[N]=\frac{1}{\lambda}$。
② **算方差**：由独立性 $\operatorname{Cov}(X,N)=0$，得 $\operatorname{Var}(Y)=\operatorname{Var}(X)+\operatorname{Var}(N)=\frac{1}{\lambda^2}+\sigma^2$。
③ **算协方差（最易卡住的地方！）**：把 $Y=X+N$ 代进去拆开，记住**自己和自己的协方差就是方差**：
$\operatorname{Cov}(X,Y)=\operatorname{Cov}(X,X+N)=\operatorname{Cov}(X,X)+\operatorname{Cov}(X,N)=\operatorname{Var}(X)+0=\frac{1}{\lambda^2}$。
④ **代入标量 LMMSE 公式并化简**：
$\hat E[X\mid Y]=\frac{1}{\lambda}+\frac{1/\lambda^2}{1/\lambda^2+\sigma^2}\!\left(Y-\frac{1}{\lambda}\right)$。把分式上下同乘 $\lambda^2$ 得系数 $\frac{1}{1+\lambda^2\sigma^2}$，通分整理得 $\frac{Y+\lambda\sigma^2}{1+\lambda^2\sigma^2}$。
⑤ **代入 MSE 公式并通分约分**：先代公式 $\mathrm{MSE}=\operatorname{Var}(X)-\frac{\operatorname{Cov}(X,Y)^2}{\operatorname{Var}(Y)}=\frac{1}{\lambda^2}-\frac{1/\lambda^4}{1/\lambda^2+\sigma^2}$，第二项上下同乘 $\lambda^2$ 化为 $\frac{1}{\lambda^2}-\frac{1/\lambda^2}{1+\lambda^2\sigma^2}$，提公因子通分得 $\frac{1}{\lambda^2}\!\left(1-\frac{1}{1+\lambda^2\sigma^2}\right)=\frac{1}{\lambda^2}\cdot\frac{\lambda^2\sigma^2}{1+\lambda^2\sigma^2}=\frac{\sigma^2}{1+\lambda^2\sigma^2}$。
[ans 答案] **$\hat E[X\mid Y]=\dfrac{Y+\lambda\sigma^2}{1+\lambda^2\sigma^2}=\dfrac{1}{\lambda}+\dfrac{Y-1/\lambda}{1+\lambda^2\sigma^2}$，$\mathrm{MSE}=\dfrac{\sigma^2}{1+\lambda^2\sigma^2}$。**
[swap 换数] 换成任意独立加性噪声模型 $Y=aX+N+c$（不管 $X$ 是均匀、泊松还是伽马分布），只要算出五个量 $E[X],E[Y],\operatorname{Var}(X),\operatorname{Var}(Y)=a^2\operatorname{Var}(X)+\operatorname{Var}(N),\ \operatorname{Cov}(X,Y)=a\operatorname{Var}(X)$，往标量 LMMSE 和 MSE 公式直接代进去就行！

<!-- COL 5 -->
@ortho_kalman
# Part 3 §4 · 联合高斯分布（考试核心 30 分！）
[t 什么叫联合高斯？] 如果 $X_1,\dots,X_n$ 的**任意线性组合** $a_1X_1+\cdots+a_nX_n$ 都服从高斯分布（允许方差为 0 退化成常数），就称它们**联合高斯**，记为 $\mathbf X\sim N(\boldsymbol\mu,C)$。由均值向量 $\boldsymbol\mu$ 和协方差矩阵 $C$ 唯一确定！**多维 PDF（$C$ 可逆时）与特征函数（极不好记，直接抄！）**：
> 多维 PDF：$f_{\mathbf X}(\mathbf x)=\frac{1}{(2\pi)^{n/2}|C|^{1/2}}\exp\!\left(-\frac{1}{2}(\mathbf x-\boldsymbol\mu)^T C^{-1}(\mathbf x-\boldsymbol\mu)\right)$
> 联合特征函数：$\Phi_{\mathbf X}(\mathbf u)=\exp\!\left(j\mathbf u^T\boldsymbol\mu-\frac{1}{2}\mathbf u^T C\mathbf u\right)$
[trap 必考陷阱：各自高斯 $\not\Rightarrow$ 联合高斯！] 反例：取 $X\sim N(0,1)$，再独立抛公平硬币决定 $Y=X$ 或 $Y=-X$。$X$ 和 $Y$ 各自都是标准正态，但 $X+Y$ 有 $1/2$ 概率精确等于 0，绝不是高斯分布，所以它们**不是联合高斯**！
[t 联合高斯的三条神级性质（含完整证明思路！）]
① **魔术性质（不相关 $\Leftrightarrow$ 独立）**：当 $C$ 为对角阵（不相关）时，上面联合特征函数直接拆成 $\prod_i\Phi_{X_i}(u_i)$，立刻推出相互独立！
② **线性封闭性**：联合高斯做任意仿射变换 $\mathbf Y=A\mathbf X+\mathbf b$ 依然是联合高斯 $N(A\boldsymbol\mu+\mathbf b,\ ACA^T)$！
③ **皇冠定理（条件分布仍是高斯，且 MMSE = LMMSE！）**：**4 步必会证明**：把 $X$ 写成 $\hat E[X\mid Y]+e$ → 由 LMMSE 正交性知 $E[e]=0,\ \operatorname{Cov}(e,Y)=0$ → 因 $(e,Y)$ 是联合高斯仿射变换，不相关推出 **$e$ 与 $Y$ 独立** → 取条件期望 $E[X\mid Y]=E[\hat E[X\mid Y]\mid Y]+E[e\mid Y]=\hat E[X\mid Y]+E[e]=\hat E[X\mid Y]$！且给定 $Y=y$ 后，条件分布就是确定均值加上高斯残差：
> $(X\mid Y=y)\sim N\!\left(\mu_X+\frac{C_{XY}}{\sigma_Y^2}(y-\mu_Y),\ \ \sigma_X^2-\frac{C_{XY}^2}{\sigma_Y^2}\right)$
> 向量版：$(\mathbf X\mid \mathbf Y=\mathbf y)\sim N\!\left(\boldsymbol\mu_X+C_{XY}C_Y^{-1}(\mathbf y-\boldsymbol\mu_Y),\ \ C_X-C_{XY}C_Y^{-1}C_{YX}\right)$
[t 相关系数 $\rho$ 写法（直观看懂误差缩了多少！）] 记 $\rho=\frac{C_{XY}}{\sigma_X\sigma_Y}\in[-1,1]$，标量条件分布等价于 $(X\mid Y=y)\sim N\!\left(\mu_X+\rho\frac{\sigma_X}{\sigma_Y}(y-\mu_Y),\ (1-\rho^2)\sigma_X^2\right)$——可见条件方差与 MSE 永远按比例 **$(1-\rho^2)$** 缩小（$|\rho|=1$ 时误差为 0，$\rho=0$ 时完全不缩）！
[t PPT p.52 原例：条件二阶矩与条件概率] 记住 **$E[X^2\mid Y]=\operatorname{Var}(X\mid Y)+\big(E[X\mid Y]\big)^2\neq (E[X\mid Y])^2$**！例：零均值联合高斯 $\operatorname{Cov}=\left(\begin{smallmatrix}4&3\\3&9\end{smallmatrix}\right)$，先得 $(X\mid Y=y)\sim N(\frac{y}{3},\ 4-\frac{9}{9})=N(\frac{y}{3},3)$，于是 $E[X^2\mid Y]=3+\frac{Y^2}{9}$，且 $P(X\ge c\mid Y)=1-\Phi\!\left(\frac{c-Y/3}{\sqrt 3}\right)$！
[t 高斯标准化与 $\Phi(u)$ 速查（考场极易扣分！）] 若 $X\sim N(\mu,\sigma^2)$，则 $Z=\frac{X-\mu}{\sigma}\sim N(0,1)$。**切记：分母是标准差 $\sigma$，不是方差 $\sigma^2$！** 记标准正态 CDF 为 $\Phi(u)=P(Z\le u)$（**别和第 2 课的特征函数搞混！**）。对称性：$\Phi(-a)=1-\Phi(a)$。常用数值：$\Phi(0)=0.5$、$\Phi(0.5)\approx 0.6915$、$\Phi(1/\sqrt 2)\approx 0.7602$、$\Phi(1)\approx 0.8413$、$\Phi(1.5)\approx 0.9332$、$\Phi(1.96)\approx 0.9750$。
|所求概率¦标准化写成 $\Phi$¦快速记忆
|$P(X\le a)$¦$\Phi\!\left(\frac{a-\mu}{\sigma}\right)$¦左尾直接抄 $\Phi$
|$P(X\ge a)$¦$1-\Phi\!\left(\frac{a-\mu}{\sigma}\right)$¦右尾用 $1-\Phi$
|$P(a\le X\le b)$¦$\Phi\!\left(\frac{b-\mu}{\sigma}\right)-\Phi\!\left(\frac{a-\mu}{\sigma}\right)$¦右端点减左端点
|$P(|Z|\ge a)$（$Z\sim N(0,1),\ a>0$）¦$2[1-\Phi(a)]$¦零均值对称，两倍右尾

+ HW2 Q1 (30分) · 联合高斯尾概率、条件密度与误差概率
[hw 题干] 设 $X,Y$ 是均值为 0 的联合高斯随机变量，协方差矩阵为 $\operatorname{Cov}\binom{X}{Y}=\left(\begin{smallmatrix}4&6\\6&18\end{smallmatrix}\right)$。答案可用标准正态 CDF $\Phi(u)$ 表示。(a) 求 $P(|X-1|\ge 2)$；(b) 求给定 $Y=3$ 时 $X$ 的条件密度（可写出完整密度，也可说明带参数的常见分布）；(c) 求 $P(|X-E[X\mid Y]|\ge 1)$。
[hw 解] **起手先读矩阵**：$\mu_X=\mu_Y=0$，对角线得 $\operatorname{Var}(X)=4$（标准差 $\sigma_X=2$）、$\operatorname{Var}(Y)=18$，非对角线得 $\operatorname{Cov}(X,Y)=6$。
**(a) 求 $P(|X-1|\ge 2)$**：① 只涉及 $X$ 的边缘分布 $X\sim N(0,4)$，标准化变量 $Z=\frac{X}{2}\sim N(0,1)$。② 拆开绝对值：$|X-1|\ge 2 \iff X-1\le -2$ 或 $X-1\ge 2 \iff X\le -1$ 或 $X\ge 3$（两个事件互斥，概率直接相加）。③ 两边除以标准差 $2$：
$P(X\le -1)+P(X\ge 3)=P(Z\le -\frac{1}{2})+P(Z\ge \frac{3}{2})=\Phi(-\frac{1}{2})+1-\Phi(\frac{3}{2})$（也等于 $2-\Phi(0.5)-\Phi(1.5)\approx 0.3753$）。
**(b) 求 $X\mid (Y=3)$ 的条件分布**：套联合高斯条件分布公式：① 条件均值 $\mu_{X|3}=0+\frac{6}{18}(3-0)=\frac{1}{3}\times 3=1$；② 条件方差 $\sigma_{X|3}^2=4-\frac{6^2}{18}=4-2=2$；③ 因此 $(X\mid Y=3)\sim N(1,2)$，密度函数为 $f_{X|Y}(x\mid 3)=\frac{1}{\sqrt{2\pi\cdot 2}}\exp\!\left(-\frac{(x-1)^2}{2\cdot 2}\right)=\frac{1}{\sqrt{4\pi}}\exp\!\left(-\frac{(x-1)^2}{4}\right)$。
**(c) 求 $P(|X-E[X\mid Y]|\ge 1)$（最易错的一问！）**：① 注意这一问**没有给 $Y=3$**，所以条件期望是随机变量 $E[X\mid Y]=0+\frac{6}{18}(Y-0)=\frac{Y}{3}$，**千万别抄成 (b) 的数字 1！** ② 令估计误差 $Z=X-\frac{Y}{3}$。因为它是联合高斯的线性组合，所以 $Z$ 服从高斯分布。③ 算均值和方差：$E[Z]=0$；$\operatorname{Var}(Z)=\operatorname{Var}(X-\frac{Y}{3})=4+\frac{1}{9}\times 18-2\cdot\frac{1}{3}\times 6=4+2-4=2$（也可以直接套 LMMSE 误差公式 $4-\frac{6^2}{18}=2$！），故 $Z\sim N(0,2)$，标准差为 $\sqrt 2$。④ 标准化算双尾：$P(|Z|\ge 1)=2P(Z\ge 1)=2P\!\left(\frac{Z}{\sqrt 2}\ge\frac{1}{\sqrt 2}\right)=2\big[1-\Phi(1/\sqrt 2)\big]$（$\approx 0.4795$）。
[ans 答案] **(a) $\Phi(-1/2)+1-\Phi(3/2)$；(b) $N(1,2)$（密度 $\frac{1}{\sqrt{4\pi}}e^{-(x-1)^2/4}$）；(c) $2[1-\Phi(1/\sqrt 2)]$。**
[swap 换数] 只要看到联合高斯协方差阵 $\left(\begin{smallmatrix}v_X&c\\c&v_Y\end{smallmatrix}\right)$ 与非零均值 $(\mu_X,\mu_Y)$：① 算普通概率先拆绝对值，再减均值除以**开根号后的标准差 $\sqrt{v_X}$**；② 算条件分布套 $\mu_X+\frac{c}{v_Y}(y-\mu_Y)$ 和 $v_X-\frac{c^2}{v_Y}$；③ 算残差 $e=X-E[X\mid Y]$ 的概率，直接记住 **$e\sim N\big(0,\ v_X-\frac{c^2}{v_Y}\big)$**，除以它的标准差立刻得双尾概率！

! 纸 1 背面 · 英文考题关键词 → 第一反应（Part 3 / HW2）
|考卷英文关键词¦第一反应（直接拿哪招）
|Covariance matrix¦主对角线读方差（**不是标准差！**），非对角线读协方差
|Jointly Gaussian / Conditional density¦MMSE=LMMSE，套条件高斯均值与方差公式
|Conditional expectation $E[X\mid U]$¦先看 $X$ 是不是 $U$ 的确定函数（没帽子不用积分！）
|Linear MMSE $\hat E[X\mid Y]$¦有帽子！算 $E[X],E[Y],\operatorname{Var}(X),\operatorname{Var}(Y),\operatorname{Cov}(X,Y)$ 直接套公式
|Linear innovations sequence $\tilde Y_k$¦逐个减去旧新息上的投影（Gram-Schmidt），让协方差阵变对角阵
|Kalman filter / $\hat x_{k+1|k},\ \sigma_{k+1}^2$¦先算测量增益 $L_k$ 更新当前，再乘 $f$ 推进预测（$K_k=fL_k$）

<!-- COL 6 -->
# Part 3 §5 · 线性新息序列（把相关观测变成“互不重复的新情报”）
[t 新息是什么？] 依次收到观测 $Y_1,Y_2,Y_3$，它们彼此相关、信息有重叠。**线性新息 $\tilde Y_k$** 的大白话就是：**“收到新读数 $Y_k$ 后，减掉用前面旧读数线性猜出来的部分，剩下的那块纯新情报（预测残差）！”** 本质就是线性代数的 Gram-Schmidt 正交化。
> 递推构造：$\tilde Y_1=Y_1-E[Y_1],\qquad \tilde Y_k=Y_k-E[Y_k]-\sum_{i=1}^{k-1}\frac{\operatorname{Cov}(Y_k,\tilde Y_i)}{\operatorname{Var}(\tilde Y_i)}\tilde Y_i$
[t 三个超好用性质与 MSE 解耦推导] ① 零均值且**两两不相关**，协方差矩阵 $\operatorname{Cov}(\tilde{\mathbf Y})$ 是干净的**对角阵**；② $\tilde{\mathbf Y}=A(\mathbf Y-E[\mathbf Y])$，$A$ 是对角线全为 1 的下三角可逆矩阵；③ 用新息做估计 $\hat X=\mu_X+\sum c_i\tilde Y_i$ 时，平方展开 $E[(X-\mu_X-\sum c_i\tilde Y_i)^2]=\operatorname{Var}(X)+\sum[c_i^2\operatorname{Var}(\tilde Y_i)-2c_i\operatorname{Cov}(X,\tilde Y_i)]$ 中**所有交叉项全部归零**！逐项求导置 0 得最优系数 $c_i$，代回即得每多一条新息就扣掉一项的 **MSE 公式**：
> 方差递推：$\operatorname{Var}(\tilde Y_k)=\operatorname{Var}(Y_k)-\sum_{i=1}^{k-1}\frac{\operatorname{Cov}(Y_k,\tilde Y_i)^2}{\operatorname{Var}(\tilde Y_i)}$
> 系数与 MSE：$c_i=\frac{\operatorname{Cov}(X,\tilde Y_i)}{\operatorname{Var}(\tilde Y_i)},\qquad \mathrm{MSE}=\operatorname{Var}(X)-\sum_{i=1}^n\frac{\operatorname{Cov}(X,\tilde Y_i)^2}{\operatorname{Var}(\tilde Y_i)}$

+ HW2 Q2 (30分) · 构造新息矩阵 $A$ 与解耦最优系数
[hw 题干] 设零均值随机向量 $(Y_1,Y_2,Y_3,X)^T$ 的协方差矩阵为 $\left(\begin{smallmatrix}1&1/2&1/2&0\\1/2&1&1/2&1/4\\1/2&1/2&1&1/4\\0&1/4&1/4&1\end{smallmatrix}\right)$。令 $\tilde Y_1,\tilde Y_2,\tilde Y_3$ 为 $Y_1,Y_2,Y_3$ 的线性新息序列，记 $\mathbf Y=(Y_1,Y_2,Y_3)^T,\ \tilde{\mathbf Y}=(\tilde Y_1,\tilde Y_2,\tilde Y_3)^T$。(a) 求矩阵 $A$ 使 $\tilde{\mathbf Y}=A\mathbf Y$；(b) 求 $\operatorname{Cov}(\tilde{\mathbf Y})$ 与交叉协方差 $\operatorname{Cov}(X,\tilde{\mathbf Y})=E[X\tilde{\mathbf Y}^T]$；(c) 求最小化 $E[(X-a\tilde Y_1-b\tilde Y_2-c\tilde Y_3)^2]$ 的实数 $a,b,c$。
[hw 解] **(a) 逐个减投影，再化回原变量 $Y_1,Y_2,Y_3$**：
① **求 $\tilde Y_1$**：均值为 0，直接 $\tilde Y_1=Y_1$，方差 $\operatorname{Var}(\tilde Y_1)=\operatorname{Var}(Y_1)=1$。
② **求 $\tilde Y_2$**：$\operatorname{Cov}(Y_2,\tilde Y_1)=\operatorname{Cov}(Y_2,Y_1)=\frac{1}{2}$，故 $\tilde Y_2=Y_2-\frac{1/2}{1}\tilde Y_1=-\frac{1}{2}Y_1+Y_2$。顺手算方差：$\operatorname{Var}(\tilde Y_2)=1-\frac{(1/2)^2}{1}=\frac{3}{4}$。（10 秒验算：$\operatorname{Cov}(\tilde Y_2,Y_1)=-\frac{1}{2}(1)+\frac{1}{2}=0$ ✓）
③ **求 $\tilde Y_3$**：先算两个分子：$\operatorname{Cov}(Y_3,\tilde Y_1)=\operatorname{Cov}(Y_3,Y_1)=\frac{1}{2}$；$\operatorname{Cov}(Y_3,\tilde Y_2)=\operatorname{Cov}(Y_3,Y_2-\frac{1}{2}Y_1)=\frac{1}{2}-\frac{1}{2}\cdot\frac{1}{2}=\frac{1}{4}$。减去两段投影并换回原变量：
$\tilde Y_3=Y_3-\frac{1/2}{1}\tilde Y_1-\frac{1/4}{3/4}\tilde Y_2=Y_3-\frac{1}{2}Y_1-\frac{1}{3}\!\left(Y_2-\frac{1}{2}Y_1\right)=-\frac{1}{3}Y_1-\frac{1}{3}Y_2+Y_3$。按行抄出系数即得矩阵 $A$。
**(b) 算对角协方差阵与交叉协方差行向量**：
① 新息两两不相关，只需补算 $\operatorname{Var}(\tilde Y_3)=1-\frac{(1/2)^2}{1}-\frac{(1/4)^2}{3/4}=1-\frac{1}{4}-\frac{1}{12}=\frac{2}{3}$，故 $\operatorname{Cov}(\tilde{\mathbf Y})=\operatorname{diag}(1,\frac{3}{4},\frac{2}{3})$。
② 把 $\tilde Y_1,\tilde Y_2,\tilde Y_3$ 用原变量展开，从矩阵最后一列读出 $\operatorname{Cov}(X,Y_1)=0,\ \operatorname{Cov}(X,Y_2)=\frac{1}{4},\ \operatorname{Cov}(X,Y_3)=\frac{1}{4}$：
$\operatorname{Cov}(X,\tilde Y_1)=0$；$\operatorname{Cov}(X,\tilde Y_2)=\frac{1}{4}-\frac{1}{2}(0)=\frac{1}{4}$；$\operatorname{Cov}(X,\tilde Y_3)=\frac{1}{4}-\frac{1}{3}(0)-\frac{1}{3}\!\left(\frac{1}{4}\right)=\frac{1}{6}$（也可用矩阵乘法 $\operatorname{Cov}(X,\mathbf Y)A^T$ 验算！）。
**(c) 正交解耦求最优 $a,b,c$**：由正交性原理 $E[e\tilde Y_i]=0$，因为新息两两不相关，三个系数直接各自“分子除以分母”：$a=\frac{0}{1}=0,\ b=\frac{1/4}{3/4}=\frac{1}{3},\ c=\frac{1/6}{2/3}=\frac{1}{4}$。**代回原变量与 MSE 验算**：$\hat X=\frac{1}{3}(Y_2-\frac{1}{2}Y_1)+\frac{1}{4}(Y_3-\frac{1}{3}Y_1-\frac{1}{3}Y_2)=\frac{-Y_1+Y_2+Y_3}{4}$；套上方 MSE 公式：$\mathrm{MSE}=1-\frac{0^2}{1}-\frac{(1/4)^2}{3/4}-\frac{(1/6)^2}{2/3}=1-\frac{1}{12}-\frac{1}{24}=\frac{7}{8}$！
[ans 答案] **(a) $A=\left(\begin{smallmatrix}1&0&0\\-1/2&1&0\\-1/3&-1/3&1\end{smallmatrix}\right)$；(b) $\operatorname{Cov}(\tilde{\mathbf Y})=\operatorname{diag}(1,\frac{3}{4},\frac{2}{3})$，$\operatorname{Cov}(X,\tilde{\mathbf Y})=(0,\frac{1}{4},\frac{1}{6})$；(c) $(a,b,c)=(0,\frac{1}{3},\frac{1}{4})$。**
[swap 换数] 换了任意协方差矩阵照着 5 步走：① 先抄 $\tilde Y_1=Y_1-\mu_1$；② 递推 $\tilde Y_k$ 算出后**立刻化回原变量 $Y_1,\dots,Y_k$**，每一行就是 $A$ 的一行；③ 用 $A\Sigma_Y A^T$ 验证一定是对角阵；④ 算 $\operatorname{Cov}(X,\tilde{\mathbf Y})=\operatorname{Cov}(X,\mathbf Y)A^T$；⑤ 逐项除以对角线方差即得最优系数！

# Part 3 §6 · 离散时间卡尔曼滤波（把 LMMSE 变成实时递推）
[t 到底在干嘛？] 系统状态随时间演化 $x_{k+1}=F_k x_k+w_k$，我们只能看到带噪观测 $y_k=H_k x_k+v_k$（其中 $x_0,w_k,v_k$ 相互独立，$w_k\sim(0,Q_k),\ v_k\sim(0,R_k)$）。卡尔曼滤波每一拍只做**两件事**：
① **信息/测量更新（拿到 $y_k$ 后修正当前估计）**：算出新息 $\nu_k=y_k-H_k\hat x_{k|k-1}$（“实际观测 − 刚才猜的观测”），乘以**测量增益 $L_k$** 把当前估计 $\hat x_{k|k-1}$ 修正为 $\hat x_{k|k}$，误差方差变小。
② **时间/预测更新（用状态方程往后推一步）**：把修正后的估计乘以 $F_k$ 得到下一步预测 $\hat x_{k+1|k}=F_k\hat x_{k|k}$，误差协方差乘 $F_k(\cdot)F_k^T$ 再加上新来的过程噪声 $Q_k$！
> 通用标量模型（$x_{k+1}=fx_k+w_k,\ y_k=hx_k+v_k,\ w_k\sim(0,q),\ v_k\sim(0,r)$，记 $\sigma_k^2=\operatorname{Var}(x_k-\hat x_{k|k-1})$）：
> $L_k=\frac{h\sigma_k^2}{h^2\sigma_k^2+r},\quad \sigma_{k|k}^2=\frac{r\sigma_k^2}{h^2\sigma_k^2+r},\quad K_k=fL_k,\quad \hat x_{k+1|k}=f\hat x_{k|k-1}+K_k(y_k-h\hat x_{k|k-1}),\quad \sigma_{k+1}^2=f^2\sigma_{k|k}^2+q$
[t 向量版对照] 把上面的除法换成求逆即可：$S_k=H_k\Sigma_{k|k-1}H_k^T+R_k$，$L_k=\Sigma_{k|k-1}H_k^T S_k^{-1}$，$\Sigma_{k|k}=(I-L_kH_k)\Sigma_{k|k-1}$，一步预测增益 $K_k=F_kL_k$，$\Sigma_{k+1|k}=F_k\Sigma_{k|k}F_k^T+Q_k$。

+ HW2 Q5 (20分) · 标量卡尔曼滤波递推方程推导
[hw 题干] 对 $k\ge 0$，标量状态与观测方程为 $x_{k+1}=fx_k+w_k,\ y_k=x_k+v_k$，其中 $f\in\mathbb R$，$x_0\sim N(0,\sigma^2)\ (\sigma^2>0)$，$x_0,w_0,v_0,w_1,v_1,\dots$ 相互独立且 $w_k,v_k\sim N(0,1)$。写出递推计算一步预测 $\hat x_{k+1|k}$、标量增益 $K_k$ 以及误差方差 $\sigma_{k+1}^2:=\operatorname{Cov}(x_{k+1}-\hat x_{k+1|k})$ 的卡尔曼滤波方程。
[hw 解] **① 初始化**：还没看到 $y_0$ 前，由 $x_0\sim N(0,\sigma^2)$ 得初始预测 $\hat x_{0|-1}=0$，初始误差方差 $\sigma_0^2=\sigma^2$。
**② 信息/测量更新（修正当前时刻 $k$）**：记先验误差 $e_k=x_k-\hat x_{k|k-1}$（方差 $\sigma_k^2$），测量新息 $\nu_k=y_k-\hat x_{k|k-1}=e_k+v_k$。因 $v_k\sim N(0,1)$ 独立于 $e_k$，有 $\operatorname{Var}(\nu_k)=\sigma_k^2+1$，$\operatorname{Cov}(e_k,\nu_k)=\sigma_k^2$。所以测量更新增益 $L_k=\frac{\sigma_k^2}{\sigma_k^2+1}$，修正后的当前估计为 $\hat x_{k|k}=\hat x_{k|k-1}+L_k(y_k-\hat x_{k|k-1})$。更新后的误差为 $x_k-\hat x_{k|k}=(1-L_k)e_k-L_kv_k$，展开平方通分算其方差：$\operatorname{Var}(x_k-\hat x_{k|k})=(1-L_k)^2\sigma_k^2+L_k^2\cdot 1=\frac{\sigma_k^2}{(\sigma_k^2+1)^2}+\frac{\sigma_k^4}{(\sigma_k^2+1)^2}=\frac{\sigma_k^2(1+\sigma_k^2)}{(\sigma_k^2+1)^2}=\frac{\sigma_k^2}{1+\sigma_k^2}$。
**③ 时间/预测更新（推进到 $k+1$）**：用 $x_{k+1}=fx_k+w_k$，因 $w_k\sim N(0,1)$ 独立且零均值，得 $\hat x_{k+1|k}=f\hat x_{k|k}=f\hat x_{k|k-1}+K_k(y_k-\hat x_{k|k-1})$，其中**一步预测增益 $K_k=fL_k=\frac{f\sigma_k^2}{\sigma_k^2+1}$**。推进后误差方差乘 $f^2$ 再加上 $w_k$ 的方差 1：$\sigma_{k+1}^2=f^2\cdot\frac{\sigma_k^2}{1+\sigma_k^2}+1=1+\frac{f^2\sigma_k^2}{1+\sigma_k^2}$。
[ans 答案] **初值 $\hat x_{0|-1}=0,\ \sigma_0^2=\sigma^2$；增益 $K_k=\dfrac{f\sigma_k^2}{\sigma_k^2+1}$；预测 $\hat x_{k+1|k}=f\hat x_{k|k-1}+K_k(y_k-\hat x_{k|k-1})$；误差方差 $\sigma_{k+1}^2=1+\dfrac{f^2\sigma_k^2}{1+\sigma_k^2}$。**
[swap 换数] 如果考题把 $h,q,r$ 或初始均值 $\bar x_0$ 改掉（比如 $y_k=2x_k+v_k,\ v_k\sim N(0,4)$），**直接把新数字 $(f,h,q,r,\bar x_0,\sigma_0^2)$ 代进上面蓝色通用标量公式框即可！** 千万别把测量增益 $L_k$ 和一步预测增益 $K_k=fL_k$ 弄混！
[t 稳态卡尔曼极限（常考追问！）] 若问 $k\to\infty$ 时的稳态误差方差 $\sigma_\infty^2$，令 $\sigma_{k+1}^2=\sigma_k^2=\sigma_\infty^2$ 解二次方程。对 HW2 Q5 有 $\sigma_\infty^2=1+\frac{f^2\sigma_\infty^2}{1+\sigma_\infty^2}$，两边同乘 $1+\sigma_\infty^2$ 消去 $\sigma_\infty^2$ 得 $\sigma_\infty^4-f^2\sigma_\infty^2-1=0$，取正根得 **$\sigma_\infty^2=\frac{f^2+\sqrt{f^4+4}}{2}$**（如 $f=0$ 时为 $1$，$f=1$ 时为黄金比例 $\frac{1+\sqrt 5}{2}$）！

<!-- PAGE 3: 纸 2 正面 · Part 4 随机过程/马尔可夫链 + Part 6 §1–2 条件期望与鞅 + HW3 Q1–Q5 -->

<!-- COL 7 -->
# Part 4 §1, §4 · 随机过程基础与宽平稳 / 严平稳
[t 随机过程怎么看？] 随机过程 $X=(X_t:t\in T)$ 就是随时间演变的随机曲线：固定时间 $t$ 看是一个随机变量；固定样本 $\omega$ 看是一条时间波形。描述它最核心的两个二阶数字特征是均值函数 $m_X(t)=E[X_t]$、自相关函数 $R_X(s,t)=E[X_sX_t]$ 和自协方差函数 $C_X(s,t)=\operatorname{Cov}(X_s,X_t)=R_X(s,t)-m_X(s)m_X(t)$。若对任意有限时刻 $t_1,\dots,t_n$，向量 $(X_{t_1},\dots,X_{t_n})$ 都联合高斯，就叫**高斯过程**（由 $m_X(t)$ 和 $C_X(s,t)$ 唯一决定！）。
[t 宽平稳（WSS）vs 严平稳（SSS）一眼分清]
> 宽平稳（WSS）必须同时查 3 条：① 二阶矩有限 $E[X_t^2]<\infty$；② 均值恒定 $E[X_t]\equiv\mu$；③ 自相关 $R_X(s,t)$ 只依赖时间差 $t-s$（等价于 $C_X(s,t)$ 只依赖 $t-s$）。
> 严平稳（SSS）：对任意有限时刻 $t_1,\dots,t_n$ 和任意平移量 $h$，$(X_{t_1+h},\dots,X_{t_n+h})\stackrel{d}{=}(X_{t_1},\dots,X_{t_n})$（所有有限维联合分布平移不变）。
[t 两者的关系与考场 3 招] ① **SSS + 有限二阶矩 $\implies$ WSS**（没有有限二阶矩推不出，如柯西常量）；② **一般 WSS $\not\Rightarrow$ SSS**，但对**高斯过程：WSS $\iff$ SSS**（因为高斯联合分布只由均值和协方差决定！）；③ WSS 的自相关满足偶对称 $R(\tau)=R(-\tau)$、最大值在原点 $|R(\tau)|\le R(0)=E[X_t^2]$。
[t 两个 PPT 高频例题] ① **随机抛物线** $X_t=A+Bt+t^2$（$A,B$ 零均值独立方差 1）：$m_X(t)=t^2$，$C_X(s,t)=1+st$，均值随 $t$ 变且协方差不只看 $t-s$，故非平稳；② **随机相位余弦** $X_t=A\cos(\omega t+\Theta)$（$\Theta\sim U[0,2\pi)$）：$E[X_t]=0$，$R_X(s,t)=\frac{A^2}{2}\cos(\omega(t-s))$，必 WSS（且平移不变，实为 SSS）！

+ HW3 Q1 (30分) · 正余弦过程的宽平稳与严平稳构造
[hw 题干] 固定 $\sigma>0$。设 $X_1,X_2$ 是同概率空间上二阶矩有限的随机变量，满足 $E[X_1]=E[X_2]=0$，$E[X_1X_2]=0$，$\operatorname{Var}(X_1)=\operatorname{Var}(X_2)=\sigma^2$。定义连续时间过程 $Y_t=X_1\cos(2\pi t)-X_2\sin(2\pi t)\ (t\in\mathbb R)$。(a) $Y$ 一定宽平稳吗？证明之；(b) 指定 $(X_1,X_2)$ 的一个联合分布满足上述矩条件且使 $Y$ 严平稳，验证矩条件并证明严平稳；(c) 指定 $(X_1,X_2)$ 的一个联合分布满足上述矩条件且使 $Y$ 不严平稳，验证矩条件并证明严平稳失败。
[hw 解] **(a) 一定 WSS（按 3 条逐一验证）**：① 均值：$E[Y_t]=E[X_1]\cos(2\pi t)-E[X_2]\sin(2\pi t)=0$，与 $t$ 无关。② 自协方差/自相关：由零均值知 $E[X_1^2]=E[X_2^2]=\sigma^2$，展开 $E[Y_sY_t]$，因 $E[X_1X_2]=0$ 交叉项全消：
$C_Y(s,t)=E[Y_sY_t]=\sigma^2\cos(2\pi s)\cos(2\pi t)+\sigma^2\sin(2\pi s)\sin(2\pi t)=\sigma^2\cos(2\pi(t-s))$。
③ 取 $s=t$ 得 $E[Y_t^2]=\sigma^2<\infty$。均值恒定、自相关只依赖时间差 $t-s$，故 **一定 WSS**。
**(b) 构造 SSS（永远选独立高斯！）**：取 $X_1,X_2$ 相互独立且都服从 $N(0,\sigma^2)$。① 验矩条件：均值为 0、方差为 $\sigma^2$，独立性给出 $E[X_1X_2]=E[X_1]E[X_2]=0$，全部满足。② 证 SSS：对任意 $t_1,\dots,t_n$，向量 $(Y_{t_1},\dots,Y_{t_n})$ 是联合高斯 $(X_1,X_2)$ 的线性变换，因此也是多元高斯分布，由 (a) 知均值向量为 $\mathbf 0$，协方差矩阵元素 $\Sigma_{ij}=\sigma^2\cos(2\pi(t_i-t_j))$。把所有 $t_i$ 同时平移成 $t_i+h$ 后，均值向量和协方差矩阵完全不变，而多元高斯分布由均值和协方差唯一决定，所以有限维联合分布不变，故 **$Y$ 是 SSS**。
**(c) 构造非 SSS（永远选独立等概率 $\pm\sigma$！）**：令 $\varepsilon_1,\varepsilon_2$ 独立且 $P(\varepsilon_i=1)=P(\varepsilon_i=-1)=\frac{1}{2}$，取 $X_i=\sigma\varepsilon_i$。① 验矩条件：$E[X_i]=0,\ \operatorname{Var}(X_i)=\sigma^2$，独立性给 $E[X_1X_2]=0$，全部满足。② 拆穿一维分布随时间变化：在 $t=0$ 时，$Y_0=X_1=\sigma\varepsilon_1$，只取 $\pm\sigma$，所以 $P(Y_0=0)=0$；而在 $t=\frac{1}{8}$ 时，$\cos(\frac{\pi}{4})=\sin(\frac{\pi}{4})=\frac{1}{\sqrt 2}$，故 $Y_{1/8}=\frac{\sigma}{\sqrt 2}(\varepsilon_1-\varepsilon_2)$，此时 $P(Y_{1/8}=0)=P(\varepsilon_1=\varepsilon_2)=\frac{1}{2}\neq 0$！连单点一维分布都不一样，故 **$Y$ 不是 SSS**！
[ans 答案] **(a) 是，必 WSS；(b) 独立 $X_1,X_2\sim N(0,\sigma^2)$；(c) 独立 $X_i=\pm\sigma$ 等概率（$P(Y_0=0)=0\neq \frac{1}{2}=P(Y_{1/8}=0)$）。**
[swap 换数] 如果题目把频率 $2\pi$ 换成任意 $\omega$（或加号 $X_1\cos(\omega t)+X_2\sin(\omega t)$）：(a) 仍由和差角公式得 $\sigma^2\cos(\omega(t-s))$；(b) 照抄独立 $N(0,\sigma^2)$；(c) 照抄独立 $\pm\sigma$，把对比时刻改成 $t=0$ 与 $t=\frac{\pi}{4\omega}$（让 $\cos=\sin=\frac{1}{\sqrt 2}$）即可一招拆穿！

# Part 4 §2 · 随机游走、赌徒破产与三大过程性质
[t 随机游走与赌徒破产（含难记的期望步数公式！）] 每步独立向上 $+1$（概率 $p$）或向下 $-1$（概率 $q=1-p$），从 $k$ 出发，$n$ 步后均值 $k+n(2p-1)$、方差 $4npq$。**赌徒破产**：边界 $0$ 和 $N$，记先到 $N$ 的概率为 $s_k$（$s_0=0,\ s_N=1$）。第一步方程 $s_k=ps_{k+1}+qs_{k-1}$ 移项得 $p(s_{k+1}-s_k)=q(s_k-s_{k-1})$，相邻差成等比数列（公比 $\theta=q/p$），求和由 $s_N=1$ 解得：
> 公平局 ($p=\frac{1}{2}$)：$s_k=\frac{k}{N}$，$E[\tau]=k(N-k)$；有偏局 ($p\neq\frac{1}{2},\ \theta=\frac{q}{p}$)：$s_k=\frac{1-\theta^k}{1-\theta^N}$，$E[\tau]=\frac{k}{q-p}-\frac{N}{q-p}\cdot\frac{1-\theta^k}{1-\theta^N}$
|过程三大性质¦大白话含义¦考场秒杀判定技巧
|**马尔可夫性**¦**无记忆**：只看今天，不翻旧账¦若 $X_{k+1}=g(X_k,U_k)$ 且新噪声 $U_k$ 独立于过去 $\implies$ 一定是马氏过程！
|**鞅**¦**公平赌局**：明天期望等于今天¦算 $E[X_{k+1}\mid X_0,\dots,X_k]$ 是否对**所有 $k\ge 0$** 等于 $X_k$（别被 $E[X_k]$ 恒定骗！）
|**独立增量**¦**每步盈亏互不影响**¦想**否决**它：算 $E[D_2\mid D_1]$ 不是常数（或 $\operatorname{Cov}(D_1,D_2)\neq 0$）一招击破！

+ HW3 Q3 (10分) · 递归过程判定 Markov、鞅、独立增量
[hw 题干] 设 $U_0,U_1,\dots$ 独立同分布于 $U[0,1]$。递推定义 $X_0=1$，$X_{k+1}=(1+X_k)U_k\ (k\ge 0)$。判断过程 $X$ 是否具有：(i) 马尔可夫性；(ii) 鞅性；(iii) 独立增量，逐项证明。
[hw 解] **先建直觉**：$X_1=2U_0\in[0,2]$；如果昨天赚大了 $X_1=1.8$，明天均值 $2.8\times\frac{1}{2}=1.4<1.8$ 往回跌；亏了 $X_1=0.2$，明天均值 $0.6>0.2$ 往回涨——所以它有“均值回归”，不是公平赌局（非鞅），前后步负相关（非独立增量），但只靠今天和独立新噪声生成（是马氏）！
**(i) 马尔可夫性：是。** 历史 $X_0,\dots,X_k$ 完全由 $U_0,\dots,U_{k-1}$ 决定，故新噪声 $U_k$ 独立于 $(X_0,\dots,X_k)$。因此在给定 $X_0,\dots,X_k$ 时，$X_{k+1}=(1+X_k)U_k$ 服从 $U[0,1+X_k]$，条件分布只依赖当前状态 $X_k$，故是马氏过程。
**(ii) 鞅性：否。** 归纳知 $0\le X_k\le k+1$，故可积。因 $U_k$ 独立于历史且 $E[U_k]=\frac{1}{2}$，得 $E[X_{k+1}\mid X_0,\dots,X_k]=(1+X_k)E[U_k]=\frac{1+X_k}{2}$。这仅在 $X_k=1$ 时才等于 $X_k$！虽然 $k=0$ 时巧合相等（且 $E[X_k]\equiv 1$），但看 **$k=1$**：$X_1=2U_0\sim U[0,2]$，所以 $P(X_1=1)=0$，几乎必然有 $E[X_2\mid X_0,X_1]=\frac{1+X_1}{2}\neq X_1$，故**不是鞅**。
**(iii) 独立增量：否（官方极简法！）。** 记前两步增量 $D_1=X_1-X_0=X_1-1$，$D_2=X_2-X_1$。知道 $D_1$ 就确定了 $X_1=1+D_1$，因此：
$E[D_2\mid D_1]=E[X_2-X_1\mid D_1]=\frac{1+X_1}{2}-X_1=\frac{1-X_1}{2}=-\frac{D_1}{2}$。
因为 $D_1\sim U[-1,1]$，这个条件期望随 $D_1$ 变化、**不是常数**！如果 $D_1,D_2$ 独立，必然要求 $E[D_2\mid D_1]=E[D_2]$ 是常数。矛盾！故没有独立增量。（也可用 $\operatorname{Cov}(D_1,D_2)=-\frac{1}{2}\operatorname{Var}(D_1)=-\frac{1}{6}\neq 0$ 佐证。）
[ans 答案] **(i) Markov：是；(ii) 鞅：否；(iii) 独立增量：否。**
[swap 换数] 遇到任意递推 $X_{k+1}=g(X_k,U_k)$（$U_k$ 独立）：① 马氏直接看 $U_k$ 独立性（必成立）；② 鞅直接把 $X_k$ 当常数、只对 $U_k$ 取期望，检查是否对所有 $k$ 恒等于 $X_k$；③ 独立增量算 $E[D_2\mid D_1]$ 看是不是常数，不是常数立刻否决！

<!-- COL 8 -->
# Part 4 §3 · 布朗运动与泊松过程（共同引擎：独立平稳增量！）
[t 为什么先拆成“互不重叠的增量”？] 记区间变化量为 $X_t-X_s$。布朗运动和泊松过程都满足：**① 独立增量**（不重叠时间段上的变化量相互独立）；**② 平稳增量**（变化量分布只看区间长度 $t-s$，不管起点在哪）。因此只要 $X_0=0$，对任意 $0\le s\le t$ 把 $X_t$ 拆成 $X_s+(X_t-X_s)$，两块独立，立刻得出通用协方差公式：
> $\operatorname{Cov}(X_s,X_t)=\operatorname{Var}\big(X_{\min(s,t)}\big)\implies \text{布朗：}\sigma^2\min(s,t),\quad \text{泊松：}\lambda\min(s,t)$
[t 布朗运动（Brownian Motion）核心公式] 满足 $W_0=0$、独立平稳正态增量 $W_t-W_s\sim N(0,\sigma^2(t-s))$、样本轨道几乎必然连续（但处处不可微）。标准布朗运动取 $\sigma^2=1$。给定起点或终点都直接是高斯分布（布朗桥公式不好记，考场直接抄！）：
> $W_t\sim N(0,\sigma^2 t),\qquad \operatorname{Cov}(W_s,W_t)=\sigma^2\min(s,t)$
> 布朗桥 $(0<s<t)$：$W_s\mid(W_t=y)\sim N\!\left(\frac{s}{t}y,\ \sigma^2\frac{s(t-s)}{t}\right)$
[t 泊松过程（Poisson Process）核心公式] 想象奶茶店每单位时间平均来 $\lambda$ 人，$N_t$ 记录 $[0,t]$ 来的总人数。满足 $N_0=0$、独立平稳增量且新增人数服从泊松分布：
> $N_t-N_s\sim\mathrm{Poi}(\lambda(t-s)),\qquad P(N_t-N_s=k)=e^{-\lambda(t-s)}\frac{[\lambda(t-s)]^k}{k!},\qquad E[N_t]=\operatorname{Var}(N_t)=\lambda t$
[t 泊松过程三大必会变形]
① **等待时间 / 到达间隔与 Erlang 密度**：相邻间隔 $U_1,U_2,\dots$ i.i.d. $\sim\mathrm{Exp}(\lambda)$；第 $k$ 次到达时刻 $T_k=\sum_{i=1}^k U_i\sim\mathrm{Erlang}(k,\lambda)$，PDF 为 **$f_{T_k}(t)=\frac{\lambda^k t^{k-1}e^{-\lambda t}}{(k-1)!}\ (t\ge 0)$**（均值 $k/\lambda$，方差 $k/\lambda^2$）。算概率最快转成计数：**$\{T_k>t\}\iff\{N_t\le k-1\}$**！
② **给定全段总数 $\implies$ 条件二项分布（与 $\lambda$ 无关！）**：已知 $[0,T]$ 总共来了 $n$ 人，排序后的到达时刻 $(T_1,\dots,T_n)$ 联合密度为 **$f(t_1,\dots,t_n\mid N_T=n)=\frac{n!}{T^n}\ (0<t_1<\cdots<t_n<T)$**（相当于 $n$ 个独立 $U(0,T)$ 排序！），所以落进前段 $[0,t]$ 的人数服从二项分布：
> $N_t\mid (N_T=n)\sim\mathrm{Bin}\!\left(n,\ \frac{t}{T}\right)\qquad (0<t<T)$
③ **叠加、稀疏化与补偿泊松鞅**：两个独立泊松过程相加，速率相加 $\lambda_1+\lambda_2$；每个到达独立以概率 $p$ 保留，新速率 $p\lambda$；$N_t$ 均值 $\lambda t$ 一直在涨不是鞅，减掉均值后的**补偿泊松过程 $\tilde N_t=N_t-\lambda t$** 才是鞅（与 $\sigma^2=\lambda$ 的布朗运动同均值同协方差，但一个是阶梯跳跃、一个是连续高斯！）。
|泊松条件题“三种给定”一眼分型（设 $0<s<t$，拆 $A=N_s,\ B=N_t-N_s$ 独立）¦直接用哪招？
|① **给前段问后段**，如 $P(N_t=4\mid N_s=1)$¦独立增量！等价于 $P(B=3)$，直接算 $\mathrm{Poi}(\lambda(t-s))$
|② **给全段总数问前段**，如 $P(N_s=0\mid N_t=2)$¦条件二项！直接用 $N_s\mid(N_t=n)\sim\mathrm{Bin}(n, s/t)$（不含 $\lambda$）
|③ **给前段范围问全段**，如 $P(N_t=2\mid N_s\ge 1)$¦**官方贝叶斯捷径！** $P(N_t=2\mid N_s\ge 1)=\frac{P(N_s\ge 1\mid N_t=2)P(N_t=2)}{P(N_s\ge 1)}$

+ HW3 Q2 (30分) · 泊松条件概率与时间加速马尔可夫性
[hw 题干] 设 $N=(N_t:t\ge 0)$ 是速率 $\lambda>0$、$N_0=0$ 的泊松过程。(a) 计算并化简 $P(N_1<1\mid N_2=2)$；(b) 求 $P(N_2=2\mid N_1\ge 1)$ 关于 $\lambda$ 的化简表达式；(c) 令 $X_t=N_{2t}\ (t\ge 0)$，判断 $X$ 是否是时齐马尔可夫过程？若是，给出所有 $i,j\in\mathbb Z_{\ge 0}$ 及经过时间 $\tau\ge 0$ 的转移概率 $p_{ij}(\tau)$；若否，说明理由。
[hw 解] **(a) 求 $P(N_1<1\mid N_2=2)$**：因为 $N_1$ 取非负整数，$\{N_1<1\}$ 就是 $\{N_1=0\}$。拆成独立增量 $N_1\sim\mathrm{Poi}(\lambda)$ 和 $N_2-N_1\sim\mathrm{Poi}(\lambda)$，而 $N_2\sim\mathrm{Poi}(2\lambda)$：
$P(N_1=0\mid N_2=2)=\frac{P(N_1=0)P(N_2-N_1=2)}{P(N_2=2)}=\frac{e^{-\lambda}\cdot (e^{-\lambda}\lambda^2/2!)}{e^{-2\lambda}(2\lambda)^2/2!}=\frac{1}{4}$。（也可用条件二项 $N_1\mid(N_2=2)\sim\mathrm{Bin}(2,1/2)$，一步得 $(1/2)^2=\frac{1}{4}$！）
**(b) 求 $P(N_2=2\mid N_1\ge 1)$（官方贝叶斯捷径 + 枚举复核！）**：① 由 (a) 知 $P(N_1\ge 1\mid N_2=2)=1-P(N_1=0\mid N_2=2)=1-\frac{1}{4}=\frac{3}{4}$；② $P(N_2=2)=e^{-2\lambda}\frac{(2\lambda)^2}{2!}=2\lambda^2e^{-2\lambda}$；③ 分母 $P(N_1\ge 1)=1-P(N_1=0)=1-e^{-\lambda}$。套贝叶斯公式得：
$P(N_2=2\mid N_1\ge 1)=\frac{P(N_1\ge 1\mid N_2=2)P(N_2=2)}{P(N_1\ge 1)}=\frac{\frac{3}{4}\cdot 2\lambda^2e^{-2\lambda}}{1-e^{-\lambda}}=\frac{3\lambda^2e^{-2\lambda}}{2(1-e^{-\lambda})}$。（备选枚举法：令 $A=N_1,\ B=N_2-N_1$ 独立 $\mathrm{Poi}(\lambda)$，分子即 $(A,B)=(1,1)$ 或 $(2,0)$，和为 $\lambda^2e^{-2\lambda}+\frac{\lambda^2}{2}e^{-2\lambda}=\frac{3}{2}\lambda^2e^{-2\lambda}$，同除 $1-e^{-\lambda}$ 完全一致！）
**(c) 证 $X_t=N_{2t}$ 是时齐马氏过程并求 $p_{ij}(\tau)$**：① 任取过去时刻 $0\le u_1<\cdots<u_m=s$ 与经过时间 $\tau>0$，看新增量 $D=X_{s+\tau}-X_s=N_{2s+2\tau}-N_{2s}$。② 由泊松平稳增量，$D\sim\mathrm{Poi}(2\lambda\tau)$；由独立增量，$D$ 独立于所有过去增量，从而独立于过去状态 $(X_{u_1},\dots,X_{u_m})$。③ 因此 $P(X_{s+\tau}=j\mid X_{u_1}=i_1,\dots,X_s=i_m)=P(D=j-i_m)=P(X_{s+\tau}=j\mid X_s=i_m)$，满足马尔可夫性；且结果只依赖起点 $i_m$、终点 $j$ 和经过时长 $\tau$，与起始时刻 $s$ 无关，故是**时齐马尔可夫过程**（本质是速率 $2\lambda$ 的泊松过程）！
[ans 答案] **(a) $\dfrac{1}{4}$；(b) $\dfrac{3\lambda^2e^{-2\lambda}}{2(1-e^{-\lambda})}$；(c) 是时齐马氏过程：$\tau>0$ 时，$j\ge i$ 有 $p_{ij}(\tau)=e^{-2\lambda\tau}\dfrac{(2\lambda\tau)^{j-i}}{(j-i)!}$，$j<i$ 为 $0$；$\tau=0$ 时 $p_{ij}(0)=\mathbf 1_{\{i=j\}}$。**
[swap 换数] 换成任意时刻 $s<t$、计数 $m,n$ 或时间倍速 $X_t=N_{ct}$：① 给大段问小段套 $\mathrm{Bin}(n, s/t)$；② 给小段问大段用贝叶斯反过来调 (a)！③ 变速 $N_{ct}$ 只要把所有公式里的 $\lambda$ 换成 $c\lambda$，记得把 $\tau=0$ 和 $j<i$ 两种边界写全！

+ HW3 Q4 (10分) · 标准布朗运动的有序概率与条件期望
[hw 题干] 设 $W=(W_t:t\ge 0)$ 是标准布朗运动，固定时刻 $0\le r<s<t$。(a) 计算 $P(W_r\le W_s\le W_t)$；(b) 证明 $E[W_s-W_r\mid W_t-W_r]=\frac{s-r}{t-r}(W_t-W_r)$。
[hw 解] **万能第一步：拆成两段互不重叠的独立增量！** 记 $A=W_s-W_r$，$B=W_t-W_s$，$a=s-r>0$，$b=t-s>0$。由标准布朗运动性质，$A\sim N(0,a)$，$B\sim N(0,b)$，且 $A$ 与 $B$ 相互独立。
**(a) 求 $P(W_r\le W_s\le W_t)$**：事件 $\{W_r\le W_s\le W_t\}$ 等价于两段增量同时非负 $\{A\ge 0,\ B\ge 0\}$。因为 $A,B$ 独立且均是关于 0 对称的连续正态变量，所以 $P(W_r\le W_s\le W_t)=P(A\ge 0)P(B\ge 0)=\frac{1}{2}\times\frac{1}{2}=\frac{1}{4}$。
**(b) 证条件期望（官方残差独立法 / 联合高斯公式两法皆超快！）**：令 $C=A+B=W_t-W_r$，目标即证 $E[A\mid C]=\frac{a}{a+b}C$。构造残差 $R=A-\frac{a}{a+b}C$：① $R$ 和 $C$ 是独立高斯变量 $A,B$ 的线性组合，故 $(R,C)$ **联合高斯**且 $E[R]=0$；② 算协方差：$\operatorname{Cov}(R,C)=\operatorname{Cov}(A,A+B)-\frac{a}{a+b}\operatorname{Var}(A+B)=a+0-\frac{a}{a+b}(a+b)=0$；③ 联合高斯下不相关 $\implies$ **$R$ 与 $C$ 独立**！于是 $E[A\mid C]=E\!\left[\frac{a}{a+b}C+R\middle| C\right]=\frac{a}{a+b}C+E[R]=\frac{a}{a+b}C=\frac{s-r}{t-r}(W_t-W_r)$。
[ans 答案] **(a) $\dfrac{1}{4}$；(b) 证毕（系数即两段时间长度之比 $\dfrac{s-r}{t-r}$）。**
[swap 换数] 如果题目换成任意方差参数 $\sigma^2$（或问 $E[W_s\mid W_t]$，即 $r=0$）：比例 $\frac{s-r}{t-r}$ 完全不变（$\sigma^2$ 上下约掉了！）；如果追问**条件方差**（布朗桥方差），直接套联合高斯方差公式 $\operatorname{Var}(A\mid C)=\sigma^2\frac{(s-r)(t-s)}{t-r}$！

<!-- COL 9 -->
# Part 4 §5–§6 · 离散时间马尔可夫链（DTMC）与第一步分析
[t 转移矩阵怎么写？] 状态空间 $\mathcal S=\{1,2,\dots\}$，转移概率 $p_{ij}=P(X_{k+1}=j\mid X_k=i)$。**记住口诀：行代表出发状态，列代表到达状态，每一行之和必须等于 1！**
[t 多步转移与平稳分布] $n$ 步转移矩阵就是 $P^n$（Chapman-Kolmogorov 方程：$P^{(m+n)}=P^{(m)}P^{(n)}$），第 $n$ 步状态分布行向量 $\boldsymbol\mu^{(n)}=\boldsymbol\mu^{(0)}P^n$。**平稳分布 $\boldsymbol\pi$** 表示“走一步之后分布不变”：
> 平稳分布方程：$\boldsymbol\pi P=\boldsymbol\pi,\quad \sum_i\pi_i=1,\quad \pi_i\ge 0$（注意是**行向量右乘 $P$**，写出来是按 $P$ 的**列**列方程！）
[t 唯一性与极限律 + 2 状态速算] 有限状态链若**不可约**（任意两状态能互相到达）$\implies$ 存在唯一平稳分布 $\boldsymbol\pi$ 且平均首达时间有限，且**正返回时间**（至少走 1 步再回到自身）满足 **$E[T_i^+\mid X_0=i]=1/\pi_i$**（如 HW3 Q5 状态 3 平均返回时间为 $1/(1/7)=7$ 步！）；如果还**非周期**（如存在自环 $p_{ii}>0$）$\implies$ 不管从哪出发，长期分布都收敛到 $\boldsymbol\pi$！**两状态链秒算公式**：若 $P=\left(\begin{smallmatrix}1-a&a\\b&1-b\end{smallmatrix}\right)\ (a+b>0)$，直接得 **$\boldsymbol\pi=(\frac{b}{a+b},\frac{a}{a+b})$**。另外，若满足细致平衡 $\pi_i p_{ij}=\pi_j p_{ji}$，直接就能验证它是平稳分布。
[t 第一步分析法（First-Step Analysis）两套万能方程——千万别漏 **1+**！]
> ① **求期望首达时间 $a_i=E[\tau_T\mid X_0=i]$**：目标边界 **$a_T=0$**；对其他状态 $i\neq T$，第一步必消耗 1 步，故 **$a_i=\mathbf{1}+\sum_j p_{ij}a_j$**
> ② **求先到目标 $A$ 而不是 $B$ 的概率 $h_i$**：目标边界 **$h_A=1,\ h_B=0$**；对其他状态，不消耗步数，故 **$h_i=\sum_j p_{ij}h_j$**（**没有 1+！**）

+ HW3 Q5 (20分) · 三状态马尔可夫链的转移阵、平稳分布与首达时间
[hw 题干] 设时齐马尔可夫链 $X=(X_k:k=0,1,\dots)$ 状态空间 $\mathcal S=\{1,2,3\}$，一步转移概率如下图所示。(a) 按 $1,2,3$ 顺序写出一步转移矩阵 $P=(p_{ij})$；(b) 求平稳概率分布行向量 $\boldsymbol\pi=(\pi_1,\pi_2,\pi_3)$ 并说明理由；(c) 定义状态 3 的首达时间 $\tau_3=\inf\{k\in\mathbb Z_{\ge 0}:X_k=3\}$，期望首达时间 $a_i=E[\tau_3\mid X_0=i]$（故 $a_3=0$）。通过对第一步状态 $X_1$ 取条件列出 $a_1,a_2$ 方程组并求解。
@hw3_q5_markov
[hw 解] **(a) 读图写 $P$（行=出发，列=到达）**：从 1 出发到 1,2,3 为 $(0.6,0.4,0)$；从 2 出发为 $(0.8,0,0.2)$；从 3 出发为 $(0,0.4,0.6)$。检查每行之和均为 1 ✓。
**(b) 解 $\boldsymbol\pi P=\boldsymbol\pi$ 与 $\pi_1+\pi_2+\pi_3=1$**：按 $P$ 的三列写出三个方程：① 第一列 $\pi_1=0.6\pi_1+0.8\pi_2\implies 0.4\pi_1=0.8\pi_2\implies \pi_1=2\pi_2$；② 第三列 $\pi_3=0.2\pi_2+0.6\pi_3\implies 0.4\pi_3=0.2\pi_2\implies \pi_2=2\pi_3$（第二列 $\pi_2=0.4\pi_1+0.4\pi_3$ 自动满足，可做验算）；③ 故比例 $\pi_1:\pi_2:\pi_3=4:2:1$，归一化除以总份数 $4+2+1=7$ 得 $\boldsymbol\pi=(\frac{4}{7},\frac{2}{7},\frac{1}{7})$。（因链有限、不可约，故唯一；有自环故非周期，也是极限分布。）
**(c) 第一步分析求 $a_1,a_2$**：已知 $a_3=0$。套方程 $a_i=1+\sum_{j=1}^3 p_{ij}a_j$：
① 从状态 1 出发：$a_1=1+0.6a_1+0.4a_2\implies 0.4a_1-0.4a_2=1\implies a_1=a_2+\frac{5}{2}$；
② 从状态 2 出发：$a_2=1+0.8a_1+0.2a_3=1+0.8a_1$；
③ 把 $a_1=a_2+\frac{5}{2}$ 代入 ②：$a_2=1+0.8(a_2+\frac{5}{2})=1+0.8a_2+2=3+0.8a_2\implies 0.2a_2=3\implies a_2=15$；
④ 代回 ① 得 $a_1=15+\frac{5}{2}=\frac{35}{2}=17.5$。
[ans 答案] **(a) $P=\left(\begin{smallmatrix}0.6&0.4&0\\0.8&0&0.2\\0&0.4&0.6\end{smallmatrix}\right)$；(b) $\boldsymbol\pi=(\frac{4}{7},\frac{2}{7},\frac{1}{7})$；(c) $a_1=\frac{35}{2}=17.5$，$a_2=15$，$a_3=0$。**
[swap 换数] 换了任意 3–4 状态转移图照着 3 步做：① 行出发列到达写 $P$，先查每行和=1；② 算 $\boldsymbol\pi$ 挑最简单的 $n-1$ 列消元，再除以总和归一，用剩下那一列验算；③ 算首达时间把目标设 0，其余套 $a_i=1+\sum p_{ij}a_j$ 解一次方程组！

# Part 6 §1–§2 · 条件期望 $E[X\mid\mathcal G]$、鞅与 Doob 分解
[t $\sigma$-代数 $\mathcal G$ 到底是什么？] **把 $\mathcal G$ 想象成“目前已知的一组是非题信息”**！如果知道 $\mathcal G$ 里所有事件的答案就能确定 $Z$ 的值，就说 $Z$ 是 **$\mathcal G$-可测**的。一般条件期望 $Z=E[X\mid\mathcal G]$ 满足两条：① $Z$ 只用已知信息（$\mathcal G$-可测）；② 在每个可观测事件 $A\in\mathcal G$ 上与 $X$ 均值一致：$E[Z\mathbf 1_A]=E[X\mathbf 1_A]$。
> 有限划分计算神器（$\Omega=A_1\cup\cdots\cup A_m$ 互斥，$P(A_r)>0$）：$E[X\mid\mathcal G]=\sum_{r=1}^m E[X\mid A_r]\mathbf 1_{A_r}$，其中 $E[X\mid A_r]=\frac{E[X\mathbf 1_{A_r}]}{P(A_r)}$
[t PPT Checkpoint 1 数字例题（10 秒看懂有限划分与 Pull-Out 坑！）] 设 $\Omega=\{1,2,3,4\}$ 等概，划分 $A=\{1,2\},\ B=\{3,4\}$，$\mathcal G=\sigma(A,B)$，$X=(0,2,1,5)$。① 块内求平均：$E[X\mid A]=\frac{0+2}{2}=1$，$E[X\mid B]=\frac{1+5}{2}=3$，故 $E[X\mid\mathcal G]=1\cdot\mathbf 1_A+3\cdot\mathbf 1_B$；② 验 Tower：$E[E[X\mid\mathcal G]]=1\cdot\frac{1}{2}+3\cdot\frac{1}{2}=2=E[X]$ ✓；③ **Pull-Out 陷阱**：事件 $\{1,3\}\notin\mathcal G$，绝不能把 $\mathbf 1_{\{1,3\}}$ 提到外面，必须先乘再块内平均：$X\mathbf 1_{\{1,3\}}=(0,0,1,0)\implies E[X\mathbf 1_{\{1,3\}}\mid\mathcal G]=0\cdot\mathbf 1_A+\frac{1}{2}\mathbf 1_B$！
[t 条件期望 5 大性质（考试必会变形）] ① 线性：$E[aX+bY\mid\mathcal G]=aE[X\mid\mathcal G]+bE[Y\mid\mathcal G]$；② 保序：$X\le Y\Rightarrow E[X\mid\mathcal G]\le E[Y\mid\mathcal G]$；③ **塔式性质（Tower）**：若信息 $\mathcal H\subseteq\mathcal G$（$\mathcal H$ 更粗），则 $E[E[X\mid\mathcal G]\mid\mathcal H]=E[X\mid\mathcal H]$（**小信息吃掉大信息！**）；④ **提出已知量（Pull-Out）**：若 $H$ **$\mathcal G$-可测**，则 $E[HX\mid\mathcal G]=HE[X\mid\mathcal G]$（**Checkpoint 1 陷阱**：若事件 $E\notin\mathcal G$，绝不能把 $\mathbf 1_E$ 提到外面！）；⑤ **条件 Jensen**：$\phi$ 凸 $\Rightarrow \phi(E[X\mid\mathcal G])\le E[\phi(X)\mid\mathcal G]$。
[t 信息流、适应、可预测与鞅族] 信息流 $\mathcal F_0\subseteq\mathcal F_1\subseteq\cdots$ 随时间增多。**适应（Adapted）**：$X_n$ 在第 $n$ 轮结束后已知（$\mathcal F_n$-可测）；**可预测（Predictable）**：下注额 $H_n$ 必须在第 $n$ 轮**开奖前**就定好（$\mathcal F_{n-1}$-可测，不能偷看本轮结果！）。适应且可积过程 $X_n$ 满足：
- **鞅（Martingale）**：$E[X_n\mid\mathcal F_{n-1}]=X_{n-1}$（公平局）；**下鞅（Submartingale）**：$\ge X_{n-1}$（越玩越赚）；**上鞅（Supermartingale）**：$\le X_{n-1}$（越玩越亏）。
- **5 大必背鞅构造**：① 零均值独立游走 $S_n$；② 平方游走 $S_n^2-n\sigma^2$（$S_n^2$ 本身是下鞅）；③ 鞅套凸函数 $\phi(M_n)$ 必是下鞅；④ **指数鞅** $M_n(\theta)=e^{\theta S_n}/m(\theta)^n$；⑤ **Doob 鞅** $M_n=E[\Phi\mid\mathcal F_n]$（随信息更新对同一目标 $\Phi$ 的最优猜测，由 Tower 自动成鞅！）。
> Doob 分解（任何适应可积过程都能唯一拆成“可预测漂移 $A_n$ + 公平鞅 $M_n$”）：$Y_n=A_n+M_n,\quad A_0=0,\quad A_n=\sum_{k=1}^n E[Y_k-Y_{k-1}\mid\mathcal F_{k-1}]$
[t Doob 分解手算例（平方游走 $Y_n=S_n^2$）] 设 $U_k$ 独立零均值方差 $\sigma^2$，每步条件增量 $E[S_k^2-S_{k-1}^2\mid\mathcal F_{k-1}]=E[2S_{k-1}U_k+U_k^2\mid\mathcal F_{k-1}]=0+\sigma^2=\sigma^2$，累加得补偿项 $A_n=n\sigma^2$，故 $M_n=S_n^2-n\sigma^2$ 为鞅！
[t 可预测鞅变换与鞅差正交] 只要下注策略 $H_n$ 是**可预测的**，累计盈利 $N_n=N_0+\sum_{k=1}^n H_k(M_k-M_{k-1})$ 依然是鞅（“再聪明的合法下注策略也赢不了公平赌局”！）。鞅差 $D_k=M_k-M_{k-1}$ 满足 $E[D_jD_k]=0\ (j<k)$（**两两不相关，但不一定独立！**）。

<!-- PAGE 4: 纸 2 背面 · Part 6 §3–4 集中不等式 + Part 5 参数估计/EM/HMM + HW4 Q1–Q4 + 防坑判断 -->

<!-- COL 10 -->
# Part 6 §3 · Azuma-Hoeffding 不等式（不独立但差分有界的鞅！）
[t 什么时候用？] 独立变量之和用 Hoeffding；如果每步不独立、但是构成**鞅 $M_n$** 且每步跳动幅度有界，就用 **Azuma-Hoeffding** 控制总偏离 $|M_n-M_0|$！
[t 两种形式千万别代混！（Checkpoint 3 必考坑！）] 记鞅差 $D_k=M_k-M_{k-1}$（$E[D_k\mid\mathcal F_{k-1}]=0$）：
> ① **半宽版**（已知存在可预测中心 $B_k$ 使 $|M_k-B_k|\le d_k$，最常见 $|M_k-M_{k-1}|\le d_k$）：$\displaystyle P(|M_n-M_0|\ge t)\le 2\exp\!\left(-\frac{t^2}{2\sum_{k=1}^n d_k^2}\right)$
> ② **全宽版**（已知区间 $a_k\le D_k\le b_k$，总宽度 $b_k-a_k\le w_k$）：$\displaystyle P(|M_n-M_0|\ge t)\le 2\exp\!\left(-\frac{2t^2}{\sum_{k=1}^n w_k^2}\right)$
[trap 易错检验] 拿 $D_k\in[-1,1]$ 自检一遍就永远不会混：**半宽** $d_k=1$ 代进 ① 得 $2\exp(-\frac{t^2}{2n})$；**全宽** $w_k=1-(-1)=2$ 代进 ② 得 $2\exp(-\frac{2t^2}{4n})=2\exp(-\frac{t^2}{2n})$——**两式结果完全一致！**（如果单边上尾 $P(M_n-M_0\ge t)$，把前面的系数 $2$ 去掉即可。）
[t 推导桥梁：条件 Hoeffding 引理（PPT p.80–88）] 满足 $E[D\mid\mathcal G]=0$ 时：① 若 $|D-C|\le d$（$C$ $\mathcal G$-可测），则 **$E[e^{\lambda D}\mid\mathcal G]\le e^{\lambda^2 d^2/2}$**；② 若 $a\le D\le b$（全宽 $w=b-a$），则 **$E[e^{\lambda D}\mid\mathcal G]\le e^{\lambda^2 w^2/8}$**。沿路径塔式迭代得 $E[e^{\lambda(M_n-M_0)}]\le e^{\frac{1}{2}\lambda^2\sum d_k^2}$（或 $e^{\frac{1}{8}\lambda^2\sum w_k^2}$），再做 Chernoff 优化（$\lambda^*=t/\sum d_k^2$ 或 $4t/\sum w_k^2$）即推出 Azuma 两式！
[swap 换数] 做 Azuma 题固定 3 步：① 先确认是鞅（$E[D_k\mid\mathcal F_{k-1}]=0$）；② 读清每步给的是**半径 $d_k$** 还是**区间全宽 $w_k=b_k-a_k$**；③ 算平方和 $\sum d_k^2$ 或 $\sum w_k^2$ 代进对应公式（千万别把全宽当半宽代进分母 2！）。

# Part 6 §4 · McDiarmid 有界差分不等式（复杂非线性函数的集中界！）
[t 大白话讲透] 设输入 $X_1,\dots,X_n$ **相互独立**，$f(X_1,\dots,X_n)$ 可以是极其复杂的非线性函数。只要检查一条：**单独把第 $i$ 个输入 $x_i$ 改成任意别的值 $x_i'$（其他输入不动），输出 $f$ 最多只变化 $c_i$**（即 $|f(\dots,x_i,\dots)-f(\dots,x_i',\dots)|\le c_i$），把 Doob 鞅 $Z_k=E[f\mid X_1,\dots,X_k]$ 套进全宽版 Azuma-Hoeffding，立刻得：
> $\displaystyle P\big(|f(X_1,\dots,X_n)-E[f(X_1,\dots,X_n)]|\ge t\big)\le 2\exp\!\left(-\frac{2t^2}{\sum_{k=1}^n c_k^2}\right)$
[t 两大必背 PPT 经典例题]
① **样本均值**：$X_i\in[a,b]$ 独立，$f=\frac{1}{n}\sum X_i$。单改一个 $X_i$ 最多让均值变 $c_i=\frac{b-a}{n}$，故 $\sum c_i^2=\frac{(b-a)^2}{n}$，得 $P(|\bar X_n-E[\bar X_n]|\ge t)\le 2\exp\!\left(-\frac{2nt^2}{(b-a)^2}\right)$（$X_i\in[0,1]$ 时就是 $2e^{-2nt^2}$！）。
② **随机图 $G(N,p)$ 的最大独立集大小 $I(G)$**：如果把每条边当一个输入，共有 $\binom{N}{2}$ 个变量、每个 $c_e=1$，分母高达 $N(N-1)/2$（太松！）。**聪明做法：按顶点分块！** 把连接顶点 $i$ 与更小编号 $j<i$ 的所有边打包成一块 $X_i\ (i=2,\dots,N)$。各块边互不重叠所以**仍然相互独立**，共 $N-1$ 块；改一个顶点 $i$ 的所有连边最多让独立集大小变 $1$（$c_i=1$），立刻得紧得多的界 $P(|I(G)-E[I(G)]|\ge t)\le 2\exp\!\left(-\frac{2t^2}{N-1}\right)$！
[trap Checkpoint 4 必考陷阱] **McDiarmid 只需要“选出来的输入变量 $X_1,\dots,X_n$ 相互独立”！** 函数 $f$ 可以任意非线性，构造出来的 Doob 鞅增量 $D_k=Z_k-Z_{k-1}$ 通常**也不独立**，完全不影响使用！**反算样本量技巧**：若要 $P(|\bar X_n-\mu|\ge\varepsilon)\le\delta$（$X_i\in[0,1]$），令 $2e^{-2n\varepsilon^2}\le\delta\implies n\ge \frac{\ln(2/\delta)}{2\varepsilon^2}$！

# Part 5 §1 · 统计估计理论（ML / MAP / MMSE 一眼分清）
[t 似然函数不是概率密度！] 观测到具体数据 $y$ 后，把 $p(y\mid\theta)$ 看成参数 $\theta$ 的函数，就叫似然函数 $L(\theta;y)$（对 $\theta$ 积分**不一定等于 1**！）。贝叶斯更新给参数加上先验 $p(\theta)$，得后验 $p(\theta\mid y)\propto p(\theta)p(y\mid\theta)$。
|估计方法¦优化目标（大白话）¦对应损失函数¦何时相等？
|**ML（极大似然）**¦$\arg\max_\theta \ln p(y\mid\theta)$（纯看数据，不用先验）¦无先验¦有界参数空间上用**均匀常数先验**时，MAP 与 ML 最大值集合相同
|**MAP（最大后验）**¦$\arg\max_\theta [\ln p(\theta)+\ln p(y\mid\theta)]$（后验峰值）¦0-1 损失¦单峰对称后验（如高斯-高斯）下 MAP = MMSE
|**MMSE（后验均值）**¦$E[\Theta\mid Y=y]$（后验重心）¦平方误差损失¦非对称后验（如 Gamma、Dirichlet）下一般 MAP $\neq$ MMSE！
[t 三大必背共轭 / 极大化公式]
① **单纯形极大化引理（分类 MLE）**：计数 $c_1,\dots,c_m\ge 0$、总和 $C=\sum c_\ell>0$，在概率向量 $\sum b_\ell=1$ 上最大化 $\sum c_\ell\ln b_\ell$，唯一最优解就是经验频率 **$\hat b_\ell=c_\ell/C$**！
② **高斯先验 + 高斯观测（精度加权收缩）**：$\Theta\sim N(\mu_0,b^2),\ Y\mid\Theta\sim N(\theta,\sigma^2)\implies$ 后验均值（=MAP=MMSE）为 $\frac{\sigma^2}{\sigma^2+b^2}\mu_0+\frac{b^2}{\sigma^2+b^2}y$（观测噪声 $\sigma^2$ 越大越向先验 $\mu_0$ 收缩）。
③ **Dirichlet 先验 + 分类观测**：先验参数 $d_1,\dots,d_m>0$（$D=\sum d_\ell$），观测计数 $n_1,\dots,n_m$（总样本 $T$），后验直接计数相加 $\mathrm{Dir}(d_1+n_1,\dots,d_m+n_m)$：
> $\hat b_{\ell,\mathrm{ML}}=\frac{n_\ell}{T},\qquad \hat b_{\ell,\mathrm{MMSE}}=\frac{d_\ell+n_\ell}{D+T},\qquad \hat b_{\ell,\mathrm{MAP}}=\frac{d_\ell+n_\ell-1}{D+T-m}\quad (\text{需所有 }d_\ell+n_\ell>1)$

+ HW4 Q1 (30分) · 指数先验 + 泊松观测的 MAP、ML 与误差界
[hw 题干] 设参数 $\Theta\sim\mathrm{Exp}(\lambda)\ (\lambda>0)$，密度 $f_\Theta(\theta)=\lambda e^{-\lambda\theta}\ (\theta\ge 0)$。给定 $\Theta=\theta$，观测 $(Y\mid\Theta=\theta)\sim\mathrm{Poi}(\theta)$。现得到单个观测 $Y=k\ (k\in\{0,1,\dots\})$。(a) 求 MAP 估计 $\widehat\Theta_{\mathrm{MAP}}(k)$；(b) 求 ML 估计 $\widehat\theta_{\mathrm{ML}}(k)$；对 $k\ge 1$ 与固定容差 $\varepsilon\in(0,1)$，求使相对误差 $\frac{|\widehat\Theta_{\mathrm{MAP}}(k)-\widehat\theta_{\mathrm{ML}}(k)|}{\widehat\theta_{\mathrm{ML}}(k)}\le\varepsilon$ 成立的所有 $\lambda>0$；当 $k=0$ 时两者如何比较？
[hw 解] **(a) 求 MAP 估计（分 $k\ge 1$ 和 $k=0$ 边界严格讨论！）**：
① 写后验（去掉不含 $\theta$ 的常数）：$f_{\Theta|Y}(\theta\mid k)\propto p(k\mid\theta)f_\Theta(\theta)=\frac{e^{-\theta}\theta^k}{k!}\cdot\lambda e^{-\lambda\theta}\propto \theta^k e^{-(1+\lambda)\theta}\ (\theta\ge 0)$（恰好是 $\mathrm{Gamma}(k+1,1+\lambda)$ 分布！）。
② 当 $k\ge 1$ 时：在 $\theta=0$ 处后验密度为 0，不可能取最大。对 $\theta>0$ 取对数 $g(\theta)=k\ln\theta-(1+\lambda)\theta$，求导得 $g'(\theta)=\frac{k}{\theta}-(1+\lambda)=0\implies \theta=\frac{k}{1+\lambda}$。二阶导 $g''(\theta)=-\frac{k}{\theta^2}<0$ 严格凹，故唯一最大值为 $\frac{k}{1+\lambda}$。
③ 当 $k=0$ 时：后验退化为 $f_{\Theta|Y}(\theta\mid 0)=(1+\lambda)e^{-(1+\lambda)\theta}\ (\theta\ge 0)$，严格单调递减，唯一最大值在边界 $\theta=0$。合并两种情况，统一写作 $\widehat\Theta_{\mathrm{MAP}}(k)=\frac{k}{1+\lambda}$。（注：若追问 MMSE 后验均值，为 $\frac{k+1}{1+\lambda}$。）
**(b) 求 ML 估计与相对误差条件**：
① 对 $k\ge 1$，对数似然 $\ell(\theta)=k\ln\theta-\theta\ (\theta>0)$，$\ell'(\theta)=\frac{k}{\theta}-1=0\implies\theta=k$，二阶导 $-\frac{k}{\theta^2}<0$ 严格凹（$\theta=0$ 似然为 0）；对 $k=0$，似然 $e^{-\theta}$ 严格递减在边界 $\theta=0$ 取最大。故统一得 $\widehat\theta_{\mathrm{ML}}(k)=k$。
② 对 $k\ge 1$ 算相对误差（注意 $k$ 自动约掉，结果与 $k$ 无关！）：$\frac{|k/(1+\lambda)-k|}{k}=\frac{k-k/(1+\lambda)}{k}=1-\frac{1}{1+\lambda}=\frac{\lambda}{1+\lambda}$。解不等式 $\frac{\lambda}{1+\lambda}\le\varepsilon\iff \lambda\le\varepsilon+\varepsilon\lambda\iff (1-\varepsilon)\lambda\le\varepsilon$，因 $\lambda>0,\ 0<\varepsilon<1$，得 $0<\lambda\le\frac{\varepsilon}{1-\varepsilon}$。
③ 当 $k=0$ 时：$\widehat\Theta_{\mathrm{MAP}}(0)=\widehat\theta_{\mathrm{ML}}(0)=0$，对**任意 $\lambda>0$ 两者完全相等（都等于 0）**（此时分母为 0 不能用相对误差）。
[ans 答案] **(a) $\widehat\Theta_{\mathrm{MAP}}(k)=\dfrac{k}{1+\lambda}$；(b) $\widehat\theta_{\mathrm{ML}}(k)=k$；$k\ge 1$ 时 $0<\lambda\le\dfrac{\varepsilon}{1-\varepsilon}$；$k=0$ 时对一切 $\lambda>0$ 两者均为 $0$。**
[swap 换数] 如果换成 $n$ 次独立泊松观测 $Y_1,\dots,Y_n$（总和 $S=\sum Y_i$）与 $\mathrm{Gamma}(\alpha,\beta)$ 先验：后验变成 $\mathrm{Gamma}(\alpha+S,\beta+n)$，立得 $\hat\theta_{\mathrm{ML}}=S/n$，$\hat\Theta_{\mathrm{MAP}}=\frac{\alpha+S-1}{\beta+n}$（分子 $\le 0$ 取 0），$\hat\Theta_{\mathrm{MMSE}}=\frac{\alpha+S}{\beta+n}$！

<!-- COL 11 -->
# Part 5 §2 · EM 算法（有隐藏变量时怎么求极大似然？）
[t 为什么需要 EM？] 直接最大化观测对数似然 $\ell(\theta;y)=\ln\sum_z p(y,z\mid\theta)$ 时，对数里面套着求和/积分，求导解不出来！**EM 的绝招就是“先猜隐变量，再当完整数据优化”，两步循环**：
> ① **E 步（用旧参数 $\theta^{(k)}$ 算完全数据对数似然的条件期望）**：$Q(\theta\mid\theta^{(k)})=E_{Z\mid Y=y,\theta^{(k)}}\big[\ln p(y,Z\mid\theta)\big]$
> ② **M 步（把 $Q$ 当普通目标函数对 $\theta$ 求最大）**：$\theta^{(k+1)}\in\arg\max_\theta Q(\theta\mid\theta^{(k)})$
[t 必背 PPT 原例：估计信号方差（完整 3 步公式推导！）] 观测 $Y=S+N$，其中信号 $S\sim N(0,\theta)$（未知 $\theta\ge 0$，隐藏变量）、噪声 $N\sim N(0,\sigma^2)$（已知 $\sigma^2>0$），$S\perp N$。直接 ML 易得 $\hat\theta_{\mathrm{ML}}=\max\{0,y^2-\sigma^2\}$。用 EM 算一遍：① 完全数据 $(S,Y)$ 对数似然（去常数）为 $-\frac{1}{2}\ln\theta-\frac{S^2}{2\theta}$；② **E 步**：$(S,Y)$ 在 $\theta^{(k)}$ 下联合高斯，$\operatorname{Cov}(S,Y)=\theta^{(k)},\ \operatorname{Var}(Y)=\theta^{(k)}+\sigma^2$，套联合高斯条件分布得 $(S\mid Y=y,\theta^{(k)})\sim N(m_k,v_k)$，其中 **$m_k=\frac{\theta^{(k)}}{\theta^{(k)}+\sigma^2}y$**、**$v_k=\theta^{(k)}-\frac{(\theta^{(k)})^2}{\theta^{(k)}+\sigma^2}=\frac{\theta^{(k)}\sigma^2}{\theta^{(k)}+\sigma^2}$**，套条件二阶矩公式得 **$E[S^2\mid y,\theta^{(k)}]=m_k^2+v_k$**（别漏加条件方差 $v_k$！）；③ **M 步**：对 $Q(\theta\mid\theta^{(k)})=C_k-\frac{1}{2}\ln\theta-\frac{m_k^2+v_k}{2\theta}$ 求导置 0，得递推 **$\theta^{(k+1)}=m_k^2+v_k$**！（数值核对：$y=2,\sigma^2=1,\theta^{(0)}=1\Rightarrow m_0=1,v_0=0.5\Rightarrow \theta^{(1)}=1.5\to 2.04\to\dots\to 3$！）
[t EM 为什么一定单调提升似然？（KL 散度证明）] 记 $q_k(z)=p(z\mid y,\theta^{(k)})$，利用 KL 散度 $D_{\mathrm{KL}}(q\|p)=E_q[\ln\frac{q}{p}]\ge 0$，可证恒等式 $Q(\theta\mid\theta^{(k)})=\ell(\theta;y)-D_{\mathrm{KL}}\big(q_k\|p(\cdot\mid y,\theta)\big)+C_k$。于是：
> $\ell(\theta^{(k+1)};y)-\ell(\theta^{(k)};y)=\underbrace{\big[Q(\theta^{(k+1)}\mid\theta^{(k)})-Q(\theta^{(k)}\mid\theta^{(k)})\big]}_{\ge 0\text{（M 步保证）}}+\underbrace{D_{\mathrm{KL}}\big(q_k\|p(\cdot\mid y,\theta^{(k+1)})\big)}_{\ge 0}\ge 0$
[trap 易错] EM **保证观测对数似然单调不减**，收敛到内点必为驻点；但 **EM 不保证找到全局最大值**（依赖初值，可能停在局部极大、鞍点或边界）。

# Part 5 §3–§5 · 隐马尔可夫模型（HMM）与三大核心算法
[t HMM 长什么样？] 隐藏状态 $Z_1\to Z_2\to\cdots\to Z_T$ 构成马尔可夫链，每个时刻独立吐出一个观测 $Y_t$。参数 $\theta=(\pi,A,B)$：初始分布 $\pi_i=P(Z_1=i)$，转移矩阵 $A_{ij}=P(Z_{t+1}=j\mid Z_t=i)$，发射矩阵 $B_{ik}=P(Y_t=k\mid Z_t=i)$。整条路径联合概率：
> $P(Z=z,Y=y\mid\theta)=\pi_{z_1}B_{z_1,y_1}\prod_{t=1}^{T-1}A_{z_t,z_{t+1}}B_{z_{t+1},y_{t+1}}$
[t 三大核心算法一句话分清（全是动态规划或 EM！）]
① **Forward-Backward（前向-后向，算总似然与每个时刻的后验概率）**：
- 前向 $\alpha_t(i)=P(Y_{1:t}=y_{1:t},Z_t=i\mid\theta)$：初值 $\alpha_1(i)=\pi_i B_{i,y_1}$，递推 **$\alpha_t(j)=B_{j,y_t}\sum_i \alpha_{t-1}(i)A_{ij}$**。
- 后向 $\beta_t(i)=P(Y_{t+1:T}=y_{t+1:T}\mid Z_t=i,\theta)$：初值 $\beta_T(i)=1$，倒推 **$\beta_t(i)=\sum_j A_{ij}B_{j,y_{t+1}}\beta_{t+1}(j)$**。
- 总似然 $P(Y=y\mid\theta)=\sum_i\alpha_T(i)=\sum_i\alpha_t(i)\beta_t(i)$；单态后验 **$\gamma_t(i)=\alpha_t(i)\beta_t(i)/P(Y=y\mid\theta)$**；双态转移后验 **$\xi_t(i,j)=\alpha_t(i)A_{ij}B_{j,y_{t+1}}\beta_{t+1}(j)/P(Y=y\mid\theta)$**。（防连乘下溢缩放法：每步归一 $\tilde\alpha_t(i)=\alpha_t(i)/c_t,\ c_t=\sum_i\alpha_t(i)$，对数似然 $\ln P(Y=y\mid\theta)=\sum_{t=1}^T\ln c_t$！）
② **Viterbi 算法（找全局最可能的一条隐藏路径——序列 MAP！）**：
> $\delta_1(j)=\pi_j B_{j,y_1}$；递推 $\delta_t(j)=B_{j,y_t}\max_i[\delta_{t-1}(i)A_{ij}]$，存来源 $\psi_t(j)\in\arg\max_i[\delta_{t-1}(i)A_{ij}]$；终止 $z_T^\star=\arg\max_j\delta_T(j)$，倒推 $z_t^\star=\psi_{t+1}(z_{t+1}^\star)$
（对数域防下溢版：乘法全变加法，$\ell_1(j)=\ln\pi_j+\ln B_{j,y_1}$，$\ell_t(j)=\ln B_{j,y_t}+\max_i[\ell_{t-1}(i)+\ln A_{ij}]$！）
③ **Baum-Welch 算法（HMM 的 EM 参数学习）**：E 步用前向-后向算出 $\gamma_t(i),\ \xi_t(i,j)$；M 步按期望计数直接归一化更新：
$\hat\pi_i=\gamma_1(i)$，$\hat A_{ij}=\frac{\sum_{t=1}^{T-1}\xi_t(i,j)}{\sum_{t=1}^{T-1}\gamma_t(i)}$，$\hat B_{ik}=\frac{\sum_{t:y_t=k}\gamma_t(i)}{\sum_{t=1}^T\gamma_t(i)}$。

+ HW4 Q2 (10分) · Viterbi 算法求 MAP 隐藏状态序列
[hw 题干] 考虑 HMM，状态空间 $\mathcal S=\{0,1\}$，观测字母表 $\mathcal O=\{0,1,2\}$，参数 $\pi=(a,a^3)$，$A=\left(\begin{smallmatrix}a&a^3\\a^3&a\end{smallmatrix}\right)$，$B=\left(\begin{smallmatrix}ca&ca^2&ca^3\\ca^2&ca^3&ca\end{smallmatrix}\right)$（行列均按 $0,1$ 与 $0,1,2$ 排列），其中 $0<a<1,\ c>0$ 使 $\pi$ 与 $A,B$ 每行和为 1。给定观测序列 $y=(0,2,1,2,0,1)$，用 Viterbi 算法求一条 MAP 状态序列，写出初始化、递推、终止与回溯。
[hw 解] **核心窍门**：每步得分都形如 $c^t a^m$。因为 $0<a<1$，**$a$ 的指数 $m$ 越小，概率 $c^t a^m$ 越大！**（只需把每步指数相加，挑指数最小的来源！）
① **初始化（$t=1,\ y_1=0$）**：$\delta_1(0)=\pi_0 B_{0,0}=a\cdot ca=ca^2$；$\delta_1(1)=\pi_1 B_{1,0}=a^3\cdot ca^2=ca^5$。
② **递推（$t=2,\dots,6$）**：留存原地转移指数 $+1$（$A_{ii}=a$），切换状态转移指数 $+3$（$A_{ij}=a^3$）；对每个新状态 $j$，挑 $\delta_{t-1}(i)A_{ij}$ 指数最小的旧状态记为 $\psi_t(j)$，再乘发射 $B_{j,y_t}$。以 $t=2\ (y_2=2)$ 为例：到状态 0 比 $2+1=3$ 与 $5+3=8$，取 3（来自 0）加发射指数 3 得 $c^2a^6$；到状态 1 比 $2+3=5$ 与 $5+1=6$，取 5（来自 0）加发射指数 1 得 $c^2a^6$。同理填满 6 步：
@hmm_viterbi_hw4q2
|$t$¦$y_t$¦$\delta_t(0)$¦$\delta_t(1)$¦$\psi_t(0)$¦$\psi_t(1)$
|1¦0¦$ca^2$¦$ca^5$¦—¦—
|2¦2¦$c^2a^6$¦$c^2a^6$¦0¦0
|3¦1¦$c^3a^9$¦$c^3a^{10}$¦0¦1
|4¦2¦$c^4a^{13}$¦$c^4a^{12}$¦0¦1
|5¦0¦$c^5a^{15}$¦$c^5a^{15}$¦0¦1
|6¦1¦$c^6a^{18}$¦$c^6a^{19}$¦0¦1
③ **终止**：比较最后一列 $t=6$，因 $18<19$ 且 $0<a<1$，有 $\delta_6(0)=c^6a^{18}>\delta_6(1)=c^6a^{19}$，故最优终点 $z_6^\star=0$。
④ **回溯**：按 $z_t^\star=\psi_{t+1}(z_{t+1}^\star)$ 从后往前倒查：$z_5^\star=\psi_6(0)=0\to z_4^\star=\psi_5(0)=0\to z_3^\star=0\to z_2^\star=0\to z_1^\star=0$。
[ans 答案] **唯一 MAP 状态序列 $z^\star=(0,0,0,0,0,0)$，最大联合概率 $c^6a^{18}$**（验算指数：初值 $1$ + 5 次自转移 $5$ + 发射 $1+3+2+3+1+2=12$，合计 $18$；由归一化 $a+a^3=1$ 得 $a\approx 0.6823$ 且 $c=1/(1+a^2)=a$）。
[swap 换数] 如果考题换成普通小数矩阵（如 $0.7,0.3$）：每步直接算“上一列得分 × 转移概率”比大小（数字太小就取 $\ln$ 变加法找最大），**千万别每列单独挑最大的 $\delta_t(j)$ 拼成答案**（比如本题 $t=4$ 时状态 1 暂时领先 $a^{12}>a^{13}$，但切换代价太高最终还是全 0 赢！），一定要从最后一列按 $\psi_t$ 倒推回溯！
[trap 考场必分：Forward-Backward vs Viterbi] 两者公式唯一差别是把 **$\sum_i$ 换成 $\max_i$**：Forward-Backward 挑单时刻最可能状态 $\arg\max_i\gamma_t(i)$（拼起来可能出现零概率非法跳转）；Viterbi 求的是整条路径联合概率 $P(Z_{1:T},Y_{1:T})$ 最大（全局合法 MAP 路径）！

<!-- COL 12 -->
+ HW4 Q3 (30分) · 修改算法求 HMM 序列 ML 与逐点 ML
[hw 题干] 考虑有限状态 HMM，$Z=(Z_1,\dots,Z_T)$，$Y=(Y_1,\dots,Y_T)$，已知参数 $\theta=(\pi,A,B)$ 且所有 $\pi_i>0,\ A_{ij}>0$。说明如何使用或修改 Viterbi 或 Forward-Backward 算法求：(a) **序列 ML 估计** $\widehat Z_{\mathrm{ML}}(y)\in\arg\max_{z\in\mathcal S^T}P(Y=y\mid Z=z,\theta)$（提示：不依赖 $\pi,A$）；(b) 固定 $t\in\{1,\dots,T\}$ 的**逐点 ML 估计** $\widehat Z_{t,\mathrm{ML}}(y)\in\arg\max_{i\in\mathcal S}P(Y=y\mid Z_t=i,\theta)$。
[hw 解] **(a) 序列 ML（固定整条隐路径 $Z=z$，完全不看 $\pi$ 和 $A$！）**：
① 给定整条隐状态路径 $Z=z$ 后，各时刻观测相互条件独立，所以似然函数直接分解成发射概率的乘积：
$P(Y=y\mid Z=z,\theta)=\prod_{t=1}^T P(Y_t=y_t\mid Z_t=z_t,\theta)=\prod_{t=1}^T B_{z_t,y_t}$。
② 因为式子里完全没有 $\pi$ 和 $A$，每个时刻 $t$ 互不耦合、可以各自独立最大化：直接逐时刻选 **$\hat z_t\in\arg\max_{i\in\mathcal S}B_{i,y_t}$** 即可！
③ **如何修改 Viterbi 实现**：把 Viterbi 里的初始分布 $\pi_i$ 和所有转移权重 $A_{ij}$ 全部替换成常数 $1$（只保留发射矩阵 $B$），跑出来的路径正是序列 ML！（对比：普通 Viterbi 求序列 MAP，会乘上路径先验 $\pi_{z_1}\prod A_{z_{t-1},z_t}$。）
**(b) 逐点 ML（只固定单个时刻 $Z_t=i$，其余时刻要按 $\pi,A$ 求和边缘化！）**：
① 由条件概率定义（因 $\pi_i,A_{ij}>0$，分母 $P(Z_t=i\mid\theta)>0$ 恒正）：
$P(Y=y\mid Z_t=i,\theta)=\dfrac{P(Y=y,Z_t=i\mid\theta)}{P(Z_t=i\mid\theta)}$。
② **算分子**：直接跑标准 **Forward-Backward 算法**（$\alpha_1(i)=\pi_iB_{i,y_1},\ \alpha_s(j)=B_{j,y_s}\sum_i\alpha_{s-1}(i)A_{ij}$；$\beta_T(i)=1,\ \beta_s(i)=\sum_j A_{ij}B_{j,y_{s+1}}\beta_{s+1}(j)$），得分子 $P(Y=y,Z_t=i\mid\theta)=\alpha_t(i)\beta_t(i)$。
③ **算分母（无观测的先验状态分布）**：$p_t(i):=P(Z_t=i\mid\theta)=(\pi A^{t-1})_i$（用 $p_1=\pi,\ p_\tau=p_{\tau-1}A$ 递推即得，等价于把 $B$ 全置 1 跑前向）。
④ 两者相除再取最大即得逐点 ML！
[ans 答案] **(a) $\hat z_t\in\arg\max_{i\in\mathcal S}B_{i,y_t}$（Viterbi 中令 $\pi_i\equiv 1,\ A_{ij}\equiv 1$）；(b) $\widehat Z_{t,\mathrm{ML}}(y)\in\arg\max_{i\in\mathcal S}\dfrac{\alpha_t(i)\beta_t(i)}{(\pi A^{t-1})_i}$。**
[swap 换数] 千万分清 **逐点 MAP** 和 **逐点 ML** 的唯一区别：逐点 MAP 直接最大化分子 $\alpha_t(i)\beta_t(i)$；**逐点 ML 必须多除以先验边际 $(\pi A^{t-1})_i$**，而且与 (a) 不同，逐点 ML **确实依赖 $\pi$ 和 $A$**（因为其他时刻的隐状态按模型边缘化了）！

+ HW4 Q4 (30分) · 单位发射阵 $B=I$ 下 Baum-Welch 退化与显式计算
[hw 题干] 有限状态 HMM，状态空间与观测字母表相同，发射矩阵已知且固定为单位阵 $B=I$，从观测序列估计未知参数 $\pi$ 和 $A$。(a) 假定初始化赋予观测序列正概率（例如 $\pi,A$ 各项为正），说明 Baum-Welch 如何简化并给出 $\pi,A$ 的 ML 估计；(b) 对 $\mathcal S=\{0,1\}$ 与观测序列 $y=0001110001110001110001$，求 $\pi$ 和 $A$ 的 ML 估计。
[hw 解] **(a) $B=I$ 意味着“观测直接暴露隐藏状态，一步直接算完”**：
① 因为 $B=I$，即 $P(Y_t=k\mid Z_t=i)=\mathbf 1_{\{i=k\}}$，所以观测到 $Y=y$ 就唯一确定了隐藏状态 $Z=y$！只要初值满足 $P(Y=y\mid\theta^{(0)})>0$，后验概率直接塌缩成确定指示函数（**完全不需要跑前向-后向算法！**）：
$\gamma_t(i)=P(Z_t=i\mid Y=y,\theta)=\mathbf 1_{\{y_t=i\}}$，$\xi_t(i,j)=P(Z_t=i,Z_{t+1}=j\mid Y=y,\theta)=\mathbf 1_{\{y_t=i,\ y_{t+1}=j\}}$。
② 定义相邻转移计数 $N_{ij}=\sum_{t=1}^{T-1}\mathbf 1_{\{y_t=i,\ y_{t+1}=j\}}$ 与离开状态 $i$ 的总次数 $N_i=\sum_j N_{ij}$。代入 Baum-Welch 的 M 步公式，**仅需 1 次 M 步就直接得到与初值无关的全局 ML 估计**（再迭代结果不变）：
$\hat\pi_i=\mathbf 1_{\{y_1=i\}}$（初始状态处的独热向量）；对 $N_i>0$ 的行 $\hat A_{ij}=\frac{N_{ij}}{N_i}$；若某状态 $N_i=0$（从未出现在 $y_{1:T-1}$ 中），似然不含该行，任取合法概率分布即可（如保持原值）。
**(b) 对 $y=0001110001110001110001$ 逐段精确计数**：
① 先把串分组看清结构：**000 / 111 / 000 / 111 / 000 / 111 / 000 / 1**，总长度 $T=22$，相邻转移共有 $T-1=21$ 对！
② 看起点：$y_1=0\implies \hat\pi_{\mathrm{ML}}=(1,0)$。
③ 数 4 种相邻转移（**切记最后一个字符 1 没有出边，不贡献 $N_1$！**）：
- $0\to 0$：4 段 000 每段内部 2 次 $\implies N_{00}=4\times 2=8$；
- $0\to 1$：4 段 000 结尾各切换 1 次 $\implies N_{01}=4$（行和 $N_0=8+4=12$）；
- $1\to 0$：3 段 111 结尾各切回 0 一次 $\implies N_{10}=3$；
- $1\to 1$：3 段 111 每段内部 2 次，末尾单个 1 为 0 次 $\implies N_{11}=3\times 2=6$（行和 $N_1=3+6=9$）。
④ 自检总数：$N_0+N_1=12+9=21=T-1$ ✓！写成计数矩阵 $(N_{ij})=\left(\begin{smallmatrix}8&4\\3&6\end{smallmatrix}\right)$，每行除以行和即得 $\hat A_{\mathrm{ML}}$。
[ans 答案] **(a) 退化为完全可观测马氏链，一步 M 步得 $\hat\pi_i=\mathbf 1_{\{y_1=i\}},\ \hat A_{ij}=N_{ij}/N_i\ (N_i>0)$；(b) $\hat\pi_{\mathrm{ML}}=(1,0)$，$\hat A_{\mathrm{ML}}=\left(\begin{smallmatrix}8/12&4/12\\3/9&6/9\end{smallmatrix}\right)=\left(\begin{smallmatrix}2/3&1/3\\1/3&2/3\end{smallmatrix}\right)$。**
[swap 换数] 换成任意长度观测串或任意“一一对应”的置换发射阵 $B$：① $\hat\pi$ 永远只看第一个符号 $y_1$（独热向量，绝不是整串 0/1 比例！）；② 逐对扫描相邻 $(y_t,y_{t+1})$ 填计数矩阵 $(N_{ij})$，务必核对四格总和 $=T-1$，再按行归一化！

! HMM 六问速查 + 纸 2 英文关键词 → 第一反应（Part 4–6）
|任务 / 考卷英文关键词¦第一反应（直接拿哪招 / 记清区别）
|Sequence MAP / Viterbi¦原版 Viterbi 找全局最大联合概率路径（必须从终点回溯！）
|Sequence ML $P(Y=y\mid Z=z)$¦不用 $\pi,A$！每时刻独立选 $\arg\max_i B_{i,y_t}$
|Pointwise MAP $P(Z_t=i\mid Y=y)$¦Forward-Backward 算后验，直接挑 $\arg\max_i \alpha_t(i)\beta_t(i)$
|Pointwise ML $P(Y=y\mid Z_t=i)$¦Forward-Backward 算出分子后，**再除以先验 $(\pi A^{t-1})_i$**！
|Evaluation $P(Y=y\mid\theta)$ / Learning¦Forward 求和 $\sum_i\alpha_T(i)$ / Baum-Welch（$B=I$ 时直接计数）
|WSS / SSS / Stationary dist. $\pi P=\pi$¦WSS 查 3 条；高斯 WSS$\Leftrightarrow$SSS；$\pi P=\pi$ 按 $P$ 的**列**列方程
|First hitting time $a_i$ / Doob / Azuma / McDiarmid¦$a_i=\mathbf{1}+\sum p_{ij}a_j$；Doob 减条件增量；Azuma 分清半宽 2 与全宽 8；McDiarmid 只需输入独立

! 考场高频防坑 18 题速判（大白话一眼过，T=对 · F=错）
|01 BC 第一引理要求事件独立¦F¦只有第二引理要独立；第一引理用并集界
|02 均方收敛一定推几乎必然¦F¦反例：移动缩小矩形或独立脉冲 $\mathrm{Be}(1/n)$
|03 依分布收敛到常数推依概率¦T¦分布全挤在一点常数上，跑不掉了
|04 特征函数逐点收敛即依分布¦F¦极限函数还必须在 $u=0$ 处连续
|05 各自高斯就一定联合高斯¦F¦反例：$X\sim N(0,1)$，抛硬币取 $Y=\pm X$
|06 任何情况 MMSE=LMMSE¦F¦一般不等，联合高斯时才相等
|07 联合高斯残差独立于 $Y$¦T¦正交 $\Rightarrow$ 不相关 $\Rightarrow$ 联合高斯独立
|08 协方差阵对角线是标准差¦F¦对角线是方差 $\sigma^2$，标准化记得开根号
|09 卡尔曼预测增益=测量增益¦F¦还要乘状态转移系数：$K_k=F_k L_k$
|10 严平稳过程必有有限二阶矩¦F¦反例：恒定柯西常量是 SSS 但无二阶矩
|11 均值 $E[X_k]$ 恒定就是鞅¦F¦必查条件期望 $E[X_{k+1}\mid\mathcal F_k]=X_k$
|12 布朗运动是宽平稳过程¦F¦错！$\operatorname{Var}(W_t)=\sigma^2 t$ 随时间变大
|13 给泊松总数 $N_T=n$ 后分段独立¦F¦总数锁死了，前段多后段少，服从二项
|14 有限不可约链有唯一平稳律¦T¦有自环非周期时，还是长期极限分布
|15 $E[HX\mid\mathcal G]$ 总能提出 $H$¦F¦仅当 $H$ 为 $\mathcal G$-可测（已知）时才能提
|16 鞅差两两不相关且相互独立¦F¦必两两不相关（正交），但一般不独立
|17 McDiarmid 要线性且增量独立¦F¦只需输入 $X_1,\dots,X_n$ 独立，$f$ 可非线性
|18 似然是密度且 EM 必全局最优¦F¦似然不必积分为 1；EM 依赖初值易局部最优
