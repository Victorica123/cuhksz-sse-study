# MCE6002 A4 双面 Cheat Sheet

范围：第 1-11 章，结合修订版 HW1 与 HW2。A4 纵向、每面两栏、黑色；默认离散随机变量、相关熵有限、log 底数为 2。下列四栏依次为正面左、正面右、背面左、背面右。

<!-- COL A1 -->
## 01 熵 Entropy / 自信息 Surprisal
$$\imath(x)=-\log p(x),\qquad H(X)=-\sum_xp(x)\log p(x)$$
**约定** $0log0=0$；$X^n=(X_1,…,X_n)$。自信息针对结果，熵是其期望，单位 bits。
$$0\leq H(X)\leq\log m\quad (|\mathcal{X}|=m)$$
左等号：常数 a.s.；右等号：在 m 个值上均匀。
$$h(p)=-p\log p-(1-p)\log(1-p)$$
$$h'(p)=\log\frac{1-p}{p},\quad h(p)=h(1-p)\leq1$$
**凹性 concavity**：概率均匀化使熵不减；最大熵证明可用 $D(p∥u)=logm-H(p)≥0$。
**单位** $H_{nats}=(ln2)H_{bits}$；$H_D=H_2/log_2D$。几何分布 $p(k)=r(1-r)^{k-1}$：$H=h(r)/r$。

## 02 联合 / 条件 Joint / Conditional
$$p_X(x)=\sum_yp(x,y),\qquad p(x|y)=\frac{p(x,y)}{p_Y(y)}$$
$$H(X|Y)=\sum_yp(y)H(X|Y=y)$$
$$H(X,Y)=H(X)+H(Y|X)=H(Y)+H(X|Y)$$
$$H(X^n)=\sum_{i=1}^nH(X_i|X^{i-1})$$
$$0\leq H(X|Y,Z)\leq H(X|Y)\leq H(X)$$
**联合表顺序**：检查总和 → 行列边缘 → 条件分布归一化 → 算熵 → 链式核对。条件熵按 $p(y)$ 加权。
**易错**：条件熵下降是平均结论，不保证每个 y 都有 $H(X|Y=y)≤H(X)$；同边缘也不代表独立。

## 03 互信息 Mutual information / CMI
$$I(X;Y)=H(X)-H(X|Y)=H(Y)-H(Y|X)$$
$$I(X;Y)=H(X)+H(Y)-H(X,Y)$$
$$I(X;Y)=\sum_{x,y}p(x,y)\log\frac{p(x,y)}{p_X(x)p_Y(y)}$$
$$0\leq I(X;Y)\leq\min\{H(X),H(Y)\}$$
$$I(X;Y|Z)=H(X|Z)-H(X|Y,Z)\geq0$$
$$I(X;Y,Z)=I(X;Y)+I(X;Z|Y)$$
$$I(X;Y,Z)=I(X;Z)+I(X;Y|Z)$$
**读法**：熵 = 原有不确定性；条件熵 = 提示后剩余；互信息 = 减少多少。条件 MI 是在给定 Z 后比较。
**HW1 Q6**：$(0,0),(0,1),(1,1)$ 各 1/3；$H(X)=H(Y)=h(1/3)$；$H(X,Y)=log3$；$H(X|Y)=H(Y|X)=2/3$；$I(X;Y)=log3-4/3≈0.251629$。

## 04 KL / 交叉熵 Cross entropy / LLR
$$D(p\Vert q)=\sum_xp(x)\log\frac{p(x)}{q(x)}\geq0$$
$$CE(p,q)=E_p[-\log q(X)]=H(p)+D(p\Vert q)$$
**方向**：前面 p 是真实分布；KL 一般不对称。等号 iff $p=q$；若 $p(x)>0,q(x)=0$ 则为 ∞。
**非负证明**：Jensen：$E_p[-log(q/p)]≥-logΣ_{p>0}q≥0$。
$$\Lambda_n=\frac{1}{n}\log\frac{p(X^n)}{q(X^n)}=\frac{1}{n}\sum_i\log\frac{p(X_i)}{q(X_i)}$$
**iid、对数比可积**：p 下趋于 $D(p∥q)$；q 下趋于 $-D(q∥p)$。等先验、等代价时正选 p、负选 q；有限样本会误判。

<!-- COL A2 -->
## 05 证明工具与等号 Equality conditions
**套路**：把“右边 − 左边”化成条件熵 / CMI；非负给不等式，零值给等号。
**零值判据**（均按正概率支持 / a.s.）：
• $H(X|Y)=0$ iff $X=g(Y)$。
• $I(X;Y)=0$ iff $X⊥Y$。
• $I(X;Y|Z)=0$ iff $X⊥Y|Z$。
• $I(X;Y)=H(X)$ iff $H(X|Y)=0$。
$$H(X)=H(g(X))+H(X|g(X))\geq H(g(X))$$
函数取等 iff 支持集上可恢复 X。可逆变换保联合熵，如 $(X+Y,X-Y)$；若再有独立性才可拆成熵和。
**HW1 Q12 差值**：
• $H(X,Y|Z)-H(X|Z)=H(Y|X,Z)$。
• $I(X,Y;Z)-I(X;Z)=I(Y;Z|X)$。
• $H(X,Z)-H(X)-H(X,Y,Z)+H(X,Y)$ 也等于 $I(Y;Z|X)$；(d) 实为恒等式。

## 06 Markov / 数据处理 DPI
$$X\to Y\to Z\ \Longleftrightarrow\ X\perp Z\mid Y$$
$$p(x,y,z)=p(x)p(y|x)p(z|y)$$
$$I(X;Z)\leq\min\{I(X;Y),I(Y;Z)\}$$
**两次展开证明**：$I(X;Y,Z)=I(X;Y)=I(X;Z)+I(X;Y|Z)$。第一项 DPI 取等 iff $I(X;Y|Z)=0$。
**长链** $X_1→⋯→X_n$：$I(X_1;X_2,…,X_n)=I(X_1;X_2)$。瓶颈 $|Y|=k$：$I(X;Z)≤H(Y)≤logk$。
**HW2 Q5**：四节点链满足
$$I(X_1;X_3)+I(X_2;X_4)\leq I(X_1;X_4)+I(X_2;X_3)$$
右减左 = $I(X_2;X_3|X_1,X_4)≥0$。用链式展开及 $I(X_2;X_4|X_1,X_3)=0$。

## 07 反例 / 三方互信息
**CMI 无一般单调性**：
• 同一公平比特 $X=Y=Z$：$I(X;Y)=1$，$I(X;Y|Z)=0$。
• 独立公平 X,Y，$Z=X⊕Y$：$I(X;Y)=0$，$I(X;Y|Z)=1$。
$$I(X;Y;Z)=I(X;Y)-I(X;Y|Z)$$
$$=H(X)+H(Y)+H(Z)-H(X,Y)-H(X,Z)$$
$$\qquad-H(Y,Z)+H(X,Y,Z)$$
此约定下可正可负；上两例为 +1、−1。普通非负面积不能证明三方量非负。若 $X⊥Z$，则 $I(X;Y|Z)≥I(X;Y)$。

## 08 完全保密 Perfect secrecy
明文 X，密钥 K，密文 Y：保密 $I(X;Y)=0$；无误解密 $H(X|Y,K)=0$。
$$H(X)=I(X;K|Y)\leq H(K|Y)\leq H(K)$$
**一次一密 OTP**：$Y=X⊕K$；K 均匀且独立于 X，X 不必均匀。同一 K 加密两次会泄露 $Y_1⊕Y_2=X_1⊕X_2$。

## 09 HW1 / HW2 小工具
**随机置换** T 与 X 独立：$H(TX)≥H(TX|T)=H(X|T)=H(X)$；固定置换保熵。
**不放回有序颜色**：同边缘，联合熵 $≤ΣH(C_i)=kH(C)$；放回独立取等。
**自信息尾界**（Markov）：$P{p(X)≤d}log(1/d)≤H(X)$，$0<d<1$。
**无限熵**：$p_n∝1/[n(logn)^2]$ 可归一化；尾部 $-logp_n≥logn$，熵下界含发散级数 $Σ1/(nlogn)$。
**偏置源提公平位**：独立两次，AB/BA 等反序配对映射 0/1；同值丢弃。每对平均产出 $1-Σp_i^2≤2/3$ bit。

<!-- COL B1 -->
## 10 熵率 Entropy rate / 平稳 Stationary
$$R=\lim_{n\to\infty}\frac{H(X^n)}{n}$$
平稳且 $H(X_1)<∞$：$a_n=H(X_n|X^{n-1})$ 非增、非负；链式法则及 Cesàro 平均给 $R=lim a_n$。iid：$R=H(X_1)$；所有 $X_i=B$：$R=0$。
**平稳一阶 Markov**：先解 $πP=π,Σπ_i=1$，再按 π 加权每行熵。
$$R=-\sum_i\pi_i\sum_jP_{ij}\log P_{ij}$$
转移行 0→(1−a,a)，1→(b,1−b)，
$$\pi=\left(\frac{b}{a+b},\frac{a}{a+b}\right)$$
$$R=\frac{b\,h(a)+a\,h(b)}{a+b}\quad(a+b>0)$$
最大 1 在 $a=b=1/2$；$a=b=0$ 时 R=0。非平稳起点勿直接用有限时刻 $H(X_2|X_1)$ 替代长期熵率。

## 11 禁止 11：HW2 Q4 综合
转移行 0→(1−p,p)，1→(1,0)，
$$\pi=\left(\frac{1}{1+p},\frac{p}{1+p}\right)$$
$$R(p)=\frac{h(p)}{1+p},\quad R'(p)=\frac{\log[(1-p)^2/p]}{(1+p)^2}$$
$$p^*=\frac{3-\sqrt{5}}{2},\quad R_{\max}=\log\phi\approx0.694242$$
其中 $φ=(1+√5)/2$；$p^*≈0.381966$。可行串计数（不固定首位，$0<p<1$）：
$$N_t=N_{t-1}+N_{t-2},\quad N_0=1,\ N_1=2$$
$$N_t=F_{t+2},\quad H(X^t)\leq\log N_t\Rightarrow R\leq\log\phi$$
末位 0 对应 $N_{t-1}$；末尾 01 对应 $N_{t-2}$。增长率达到上式最优值。

## 12 AEP / 弱典型集 Typical set
AEP = asymptotic equipartition property。
**条件**：iid，$H=H(X)<∞$。令 $Z_i=-logp(X_i)$，由 LLN：
$$-\frac{1}{n}\log p(X^n)=\frac{1}{n}\sum_iZ_i\longrightarrow H$$
LLN（大数定律）给几乎处处收敛，因而也依概率收敛。
$$A_n=\left\{x^n:\left|-\frac{1}{n}\log p(x^n)-H\right|\leq\epsilon\right\}$$
对典型串，**每串概率**：
$$2^{-n(H+\epsilon)}\leq p(x^n)\leq2^{-n(H-\epsilon)}$$
**总质量** $P(A_n)→1$。若 $P(A_n)≥1-δ$：
$$ (1-\delta)2^{n(H-\epsilon)}\leq|A_n|\leq2^{n(H+\epsilon)}$$
上界对所有 n 成立；下界需总质量条件。记方向：**概率下界 → 数量上界**；概率上界 + 总质量下界 → 数量下界。

## 13 AEP 题型：交集 / 极限 / 压缩
**HW2 Q1**：若另一 LLN 事件 $P(B_n)→1$，不需 A、B 独立：$P(A_n∩B_n)≥1-P(A_n^c)-P(B_n^c)→1$。
交集是典型集子集：$|A_n∩B_n|≤2^{n(H+ε)}$；大 n 时质量 ≥1/2，故基数 $≥(1/2)2^{n(H-ε)}$。
**HW2 Q2**：先取 log，$[p(X^n)]^{1/n}→2^{-H}$；可数 iid 无限熵时极限 0（截断证明）。
**压缩**：典型串编号约需 nH bits。小错误定长压缩与零错误变长压缩须区分；有限字母表可用 1 bit 分支标记，非典型串发完整编号，平均每符号趋近 H。
**反向界**：若 $P(B_n)≥1-η$，则 $|B_n|≥(1-δ-η)2^{n(H-ε)}$（$δ+η<1$）。

<!-- COL B2 -->
## 14 变长码 / Kraft / McMillan
**prefix-free 前缀码 ⇒ UD 唯一可译 ⇒ nonsingular 非奇异**；反向不成立。{0,01} UD 但非前缀；{0,00} 不 UD。
$$K_D=\sum_iD^{-\ell_i}\leq1\qquad (D\geq2)$$
**Kraft**：给定整数码长存在前缀码 iff 上式；给定具体码字仍须查前缀。必要性：在最大深度 M，每叶占 $D^{M-ℓ_i}$ 个位置。
**McMillan**：UD 必满足同式。拼接 n 个符号，按总长 k 分组：$K_D^n=Σ_kN_kD^{-k}≤nℓ_{max}$（正码长）；取 n 次根。
**长度下界**：$L=Σp_iℓ_i$；令 $q_i=D^{-ℓ_i}/K_D$，
$$L-H_D(p)=D_D(p\Vert q)-\log_DK_D\geq0$$
取等 iff $K_D=1,p_i=D^{-ℓ_i}$。D 元 L 的单位是码符；三元用 trits，勿直接与 bits 比。

## 15 Shannon 码：构造 / 长度 / 错配
$$\ell_i=\lceil-\log_Dp_i\rceil,\qquad H_D\leq L<H_D+1$$
可行：$D^{-ℓ_i}≤p_i$；界：$-log_Dp_i≤ℓ_i<-log_Dp_i+1$。
**二元构造**：p 降序；$F_i=Σ_{k<i}p_k$；取 $F_i$ 二进制小数前 $ℓ_i$ 位（截断，终止后补 0）。前缀证明：i 的前缀区间右端 $≤F_i+2^{-ℓ_i}≤F_j$，且 $ℓ_i≤ℓ_j$。
HW2 Q8：$(.5,.25,.125,.125)$ → $F=(0,.5,.75,.875)$ → {0,10,110,111}，L=H=1.75。
**iid 二元分组**：$H(X)≤L_n/n<H(X)+1/n$。
**真实 p、按 q 建 Shannon 码**（二元）：
$$H(p)+D(p\Vert q)\leq L_{p,q}<H(p)+D(p\Vert q)+1$$
只有长度恰为 $-logq_i$ 时才恰等于交叉熵。HW2 Q9：$H(p)=1.875,H(q)=2$；两方向 KL 恰为 1/8，错码长为 2、2.125。
**双方已知 Y**：按 $p(x|y)$ 建码，$H(X|Y)≤L<H(X|Y)+1$。

## 16 Huffman：步骤 / 最优性 / 作业
**每步重新取当前最小 D 项合并**，放回排序；根到叶路径为码字。先加零概率 dummy，使叶数 $m'≡1 (mod D−1)$；三元须奇数项。
$$L=\sum_i p_i\ell_i=\sum_{\text{merge nodes}}\text{weight}$$
**证明骨架**：交换使大概率配短码 → 可取两个最小概率为最深兄弟 → 合并归纳，$L^*(p)=L^*(p_{merged})+p_a+p_b$。
**HW2 Q6** p=(.49,.26,.12,.04,.04,.03,.02)：
• 二元合并：.05,.08,.13,.25,.51,1；一组码 {0,10,110,11110,11111,11101,11100}，L=2.02 bits。
• 三元合并：.09,.25,1；一组码 {0,1,20,220,21,221,222}，L=1.34 trits。
**判坏码**：正概率二元 Huffman 树为满树。{00,01,10,110} 的 K=7/8，不能是此类 Huffman；{01,10} 也不行。K=1 不足以证明对给定 p 最优。

## 17 决策树 / 英文读题
**yes/no question** 是树的一层；目标为叶，期望次数是平均深度。允许任意子集测试 → Huffman。
**HW2 坏酒**：权重 (8,6,4,2,2,1)。逐瓶降序，末瓶免测，深度 (1,2,3,4,5,5)，E=55/23；混合最优 E=54/23，首次测瓶 {1,2}（根划分，非最先合并叶子）。
**prove / show** 证明；**derive** 推导；**evaluate** 求值；**iff / equality** 充要 / 等号；**joint / marginal** 联合 / 边缘；**given** 在…条件下；**iid** 独立同分布；**stationary** 平稳；**a.s.** 几乎必然；**expected length** 平均码长；**rate** 每符号速率；**support** 正概率取值集合。
