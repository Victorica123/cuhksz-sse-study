# MCE6002 HW4 - Solutions

Input: ../../hw4.pdf. Answers use the stated channel models and distortion matrices. The PDF uses black ink and a handwriting-style text font. Logarithms are base 2; ln and exp use the natural base.

<!-- PAGE -->
## 1. Time-Varying Channel
Assume $0≤P<∞$ and $N>0$. Let W be uniform on the message set, and put $P_i=E[X_i^2]$. Averaging the per-codeword constraint gives
$$\sum_{i=1}^n P_i\leq nP.$$
There is no feedback in this problem. Since the noise samples are independent, data processing, subadditivity of differential entropy, and the Gaussian entropy bound give
$$I(W;Y^n)\leq I(X^n;Y^n)=h(Y^n)-h(Z^n)$$
$$\leq\frac12\sum_{i=1}^n\log_2\left(1+\frac{P_i}{Ni^2}\right).$$
The inputs need not be independent for this upper bound. To show that it is sublinear in n, take $k=⌈\sqrt n⌉$ and split the sum at k. Each $P_i≤nP$, so the first k terms satisfy
$$\frac12\sum_{i=1}^k\log_2\left(1+\frac{P_i}{Ni^2}\right)\leq\frac{k}{2}\log_2\left(1+\frac{nP}{N}\right).$$
For the remaining terms, use $log_2(1+u)≤u/ln2$ and $i≥k+1$:
$$\frac12\sum_{i=k+1}^n\log_2\left(1+\frac{P_i}{Ni^2}\right)\leq\frac{nP}{2N(k+1)^2\ln2}.$$
Consequently,
$$\frac1n I(W;Y^n)\leq\frac{k}{2n}\log_2\left(1+\frac{nP}{N}\right)+\frac{P}{2N(k+1)^2\ln2}\longrightarrow0.$$
Now let $P_e^{(n)}$ be the decoding error probability. Fano's inequality gives
$$nR=H(W)\leq I(W;Y^n)+1+P_e^{(n)}nR,$$
$$\left(1-P_e^{(n)}\right)R\leq\frac{I(W;Y^n)}{n}+\frac1n.$$
If the error probability tends to zero, the right side tends to zero, so R=0. Rate zero is achievable. Therefore
$$\boxed{C=0\quad\text{bits/use}.}$$

<!-- PAGE -->
## 2. Feedback Capacity
Write $r=|ρ|$ and $q=1-ρ^2>0$. The objective in the question is information per two-use block. Divide the answers below by 2 for information per channel use.
### Without feedback
The eigenvalues of the noise covariance are $1-r$ and $1+r$. Rotate to their eigenvectors and allocate powers $p_-,p_+$ with $p_-+p_+=2P$. Water filling gives
$$p_-=(\nu-1+r)^+,\qquad p_+=(\nu-1-r)^+.$$
If $P≤r$, only the lower-noise direction is used: $p_-=2P$, $p_+=0$. If $P≥r$, both are used: $p_-=P+r$, $p_+=P-r$. Hence
$$\boxed{J_{\rm NF}=\begin{cases}\frac12\log_2\left(1+\frac{2P}{1-r}\right),&0\leq P\leq r,\\[4pt]\frac12\log_2\frac{(1+P)^2}{1-r^2},&P\geq r.\end{cases}}$$
The formulas agree at $P=r$. For example, when $P≥r$, an attaining covariance is
$$K_X=\left(\begin{array}{cc}P&-\rho\\-\rho&P\end{array}\right).$$
### With causal feedback: the parameters
The feedback encoder knows $Z_1=Y_1-X_1$ before choosing $X_2$. Parameterize a Gaussian strategy by
$$X_1=V_1,\qquad X_2=V_2+\beta Z_1,$$
where $V=(V_1,V_2)$ is zero-mean Gaussian, independent of the noise, with covariance $K_V\succeq0$. Put
$$B=\left(\begin{array}{cc}0&0\\\beta&0\end{array}\right),\qquad \operatorname{tr}K_V+\beta^2\leq2P.$$
The input covariance is $K_X=K_V+BK_ZB^T$. The output covariance and exact feedback objective are
$$K_Y=K_V+(I+B)K_Z(I+B)^T,$$
$$J_{\rm FB}=\max_{K_V\succeq0,\,\operatorname{tr}K_V+\beta^2\leq2P}\frac12\log_2\frac{\det K_Y}{q}.$$
To see why this covers the optimum, for any zero-mean causal encoder take $β=Cov(X_2,Z_1)$ and set $V_2=X_2-βZ_1$. Then V is uncorrelated with both noise components and has the covariance above. Gaussian output entropy upper-bounds any other output with that covariance; choosing independent Gaussian V attains it. Also, conditioning on the message and past output fixes each channel input, giving $h(Y_1,Y_2|W)=h(Z_1,Z_2)$. Thus the feedback information is obtained from $h(Y)-h(Z)$ with the correct output covariance.
@ref This covariance parameterization is the two-use Cover-Pombra form: [Cover and Pombra, Gaussian Feedback Capacity (1989)](https://isl.stanford.edu/~cover/papers/cover_pombra_89.pdf). The next page reduces it explicitly to one scalar.

<!-- PAGE -->
## 2. Feedback Capacity (continued)
For $s>0$, write $V_1=U$, $V_2=cU+T$, where $U∼N(0,s)$ and $T∼N(0,t)$ are independent of each other and of the noise. The power constraint becomes
$$s+c^2s+\beta^2+t\leq2P.$$
Using $Z_2=ρZ_1+\sqrt q E$ with an independent standard Gaussian E, direct expansion gives
$$\det K_Y=(1+s)(q+t)+s(c-\beta-\rho)^2.$$
For fixed s,t, Cauchy-Schwarz under $c^2s+β^2≤2P-s-t$ gives the largest possible determinant:
$$ (1+s)(q+t)+\left(r\sqrt s+\sqrt{(1+s)(2P-s-t)}\right)^2.$$
After expansion, the terms linear in t cancel. For $r>0$, the remaining square-root term is largest at t=0. Thus define, for $0≤s≤2P$,
$$F(s)=(1+s)(1+2P-s)-r^2+2r\sqrt{s(1+s)(2P-s)}.$$
The endpoints include the limiting $s=0$ strategy with all message power in the second use. An exact, one-variable answer is
$$\boxed{J_{\rm FB}=\frac12\log_2\frac{F(s^*)}{1-r^2},\qquad s^*=\underset{0\leq s\leq2P}{\operatorname{argmax}}F(s).}$$
This maximizer is uniquely specified by a scalar equation. Put $G(s)=s(1+s)(2P-s)$. For $P>0,r>0$, solve
$$2(P-s)+r\frac{2P+(4P-2)s-3s^2}{\sqrt{G(s)}}=0,$$
$$P<s^*<u,\qquad u=\frac{2P-1+\sqrt{4P^2+2P+1}}3.$$
Indeed, $\sqrt{G(s)}=\sqrt{s(1+s)}\sqrt{2P-s}$ is strictly concave: the first factor is increasing and concave, the second is decreasing and concave, so all three terms in its second derivative are negative. Hence F is strictly concave. Its derivative is positive at P and negative at u, proving uniqueness and making bisection sufficient.
An attaining encoder, for $P>0,r>0$, is
$$c=-\operatorname{sgn}(\rho)\sqrt{\frac{2P-s^*}{s^*(1+s^*)}},\qquad \beta=\operatorname{sgn}(\rho)\sqrt{\frac{s^*(2P-s^*)}{1+s^*}},$$
$$X_1=U,\qquad X_2=cU+\beta(Y_1-U),\qquad U\sim N(0,s^*).$$
It uses total power 2P and has determinant $F(s^*)$. If ρ=0, independent inputs of variance P are optimal and $J_{FB}=J_{NF}=log_2(1+P)$. If P=0, both answers are zero.

<!-- PAGE -->
## 3. Additive Noise Channel
Assume P>0 and N>0. The answer is
$$\boxed{C=\infty.}$$
Here is a signaling scheme that also proves the claim. For any integer M≥2, choose M distinct, equally spaced input points in $[-\sqrt P,\sqrt P]$ and use them uniformly. Every point satisfies the power constraint, even individually.
The receiver outputs the exact input label if Y lies in this finite constellation, and otherwise outputs an erasure. On the zero-noise event, of probability 1/10, Y equals X exactly. On the Gaussian-noise event, Y has a continuous conditional distribution, so it hits any point of the finite constellation with probability zero.
Thus post-processing the output produces an M-ary erasure channel, with successful transmission probability 1/10. By data processing,
$$I(X;Y)\geq I(X;\text{label or erasure})=\frac1{10}\log_2M.$$
Letting M grow makes the mutual information arbitrarily large while the power stays at most P. Codes for the induced erasure channel achieve any finite rate by taking M large enough. If P=0, the input is identically zero and the capacity is zero.

## 4. Uniform Source with Hamming Distortion
Assume m≥2. Let $D_0=1-1/m$ and $h_2(d)=-dlog_2d-(1-d)log_2(1-d)$. Then
$$\boxed{R(D)=\begin{cases}\infty,&D<0,\\\log_2m-h_2(D)-D\log_2(m-1),&0\leq D\leq D_0,\\0,&D\geq D_0.\end{cases}}$$
For the lower bound, put $P_e=Pr(X≠\hat X)≤D$. Introducing the error indicator gives
$$H(X|\hat X)\leq h_2(P_e)+P_e\log_2(m-1).$$
The right side is increasing on $[0,D_0]$, so for $D≤D_0$,
$$I(X;\hat X)\geq\log_2m-h_2(D)-D\log_2(m-1).$$
To attain it, use the symmetric test channel
$$Pr(\hat X=j|X=i)=\begin{cases}1-D,&j=i,\\D/(m-1),&j\ne i.\end{cases}$$
Its output is uniform, its distortion is D, and $H(\hat X|X)=h_2(D)+Dlog_2(m-1)$, giving equality. For $D≥D_0$, reproduce one fixed symbol: no rate is needed and the distortion is $D_0$. If m=1, R(D)=0 for D≥0.

<!-- PAGE -->
## 5. Erasure Distortion
In this particular matrix, reproduction 1 means erasure. Reproduction 0 identifies source bit 0, while reproduction 2 identifies source bit 1. The crossed decisions have infinite distortion and must never occur at finite D.
Let $e=Pr(\hat X=1)$. All non-erased symbols are correct, so the mean distortion is exactly e. Moreover,
$$H(X|\hat X)=eH(X|\hat X=1)\leq e\leq D.$$
Therefore $I(X;\hat X)≥1-D$, and mutual information is also nonnegative. To attain the bound for 0≤D≤1, erase independently of X with probability D; otherwise reproduce 2X. The test-channel rows are
$$p(\hat x|0)=(1-D,D,0),\qquad p(\hat x|1)=(0,D,1-D).$$
The posterior source bit is fair on an erasure, giving $H(X|\hat X)=D$ and $I(X;\hat X)=1-D$. Thus
$$\boxed{R(D)=\begin{cases}\infty,&D<0,\\1-D,&0\leq D\leq1,\\0,&D\geq1.\end{cases}}$$
A direct block scheme also works: agree on $⌊nD⌋$ positions to erase, and transmit the other source bits exactly. This uses $n-⌊nD⌋$ bits, never makes a forbidden error, and has distortion at most D. Its rate tends to 1-D. For D≥1, always erase.

## 6. Transformations of Rate-Distortion Functions
**(a)** Since $E[\tilde d]=E[d]+a$, the new constraint $E[\tilde d]≤D$ is the old one with budget D-a. Hence
$$\boxed{\widetilde R(D)=R(D-a).}$$
Infeasible budgets are assigned value infinity. In particular, if d≥0, no D<a is feasible.
**(b)** If b>0, the constraints $E[bd]≤D$ and $E[d]≤D/b$ are equivalent, so
$$\boxed{R^*(D)=R(D/b),\qquad b>0.}$$
For b=0 the scaled distortion is identically zero: R*(D)=0 for D≥0 and infinity for D<0. This treats zero scaling as the zero distortion measure, including any originally forbidden pairs.
**(c)** Assume σ²>0. The squared-error budget is $(D-3)/5$. Substituting it into the Gaussian squared-error rate-distortion function gives
$$\boxed{R(D)=\begin{cases}\infty,&D\leq3,\\\frac12\log_2\frac{5\sigma^2}{D-3},&3<D<3+5\sigma^2,\\0,&D\geq3+5\sigma^2.\end{cases}}$$
At D=3 exact reproduction of a nondegenerate continuous Gaussian requires infinite rate. At $D≥3+5σ^2$, the constant reproduction zero suffices.

<!-- PAGE -->
## 7. Maximum Entropy with Moment Constraints
Take the support to be the real line and maximize differential entropy. I use natural exponentials; the entropy is converted to bits by dividing by ln2.
**(a)** Add multipliers for normalization and the two moment constraints. The stationary equation is
$$-\ln f(x)-1-\lambda_0-\lambda_8x^8-\lambda_{16}x^{16}=0.$$
Thus, whenever a maximizing density exists, its form is
$$\boxed{f_{\lambda_8,\lambda_{16}}(x)=\frac{\exp(-\lambda_8x^8-\lambda_{16}x^{16})}{Z(\lambda_8,\lambda_{16})},}$$
$$Z(\lambda_8,\lambda_{16})=\int_{\mathbb R}\exp(-\lambda_8x^8-\lambda_{16}x^{16})\,dx.$$
Normalization requires either $λ_{16}>0$ with any real $λ_8$, or $λ_{16}=0$ with $λ_8>0$. Choose the parameters to satisfy
$$-\partial_{\lambda_8}\ln Z=a,\qquad-\partial_{\lambda_{16}}\ln Z=b.$$
This is a global maximum, not just a stationary point: for every feasible density g,
$$D(g\Vert f)=-h(g)+\frac{\ln Z+\lambda_8a+\lambda_{16}b}{\ln2}\geq0.$$
The second term is h(f), so h(g)≤h(f), with equality only when g=f almost everywhere.
**(b)** A single multiplier is used for the single combined constraint. The answer is
$$\boxed{f_\lambda(x)=\frac{\exp[-\lambda(x^8+x^{16})]}{Z_1(\lambda)},\qquad\lambda>0,}$$
$$Z_1(\lambda)=\int_{\mathbb R}\exp[-\lambda(x^8+x^{16})]dx,\qquad-\frac{d}{d\lambda}\ln Z_1=a+b.$$
For finite a+b>0, there is a unique positive parameter matching that moment. The same relative-entropy argument proves optimality.
**(c)** Every density satisfying both moments separately also satisfies their sum. The feasible set in (a) is therefore contained in the feasible set in (b), and
$$\boxed{h_{\max}^{(b)}\geq h_{\max}^{(a)}.}$$
Equality occurs exactly when the maximizing density from (b) also has its separate moments equal to a and b. When (a) is attained, this means its two multipliers can be taken equal and positive. If (a) is not attained, interpret its optimal value as a supremum. Existence needs the additional check on the next page.

<!-- PAGE -->
## 7. Moment Constraints: Existence Check
The parameters a,b were not restricted in the question. A density on the real line requires $a>0$ and $b>a^2$. If $b=a^2$, then $X^8$ is constant almost surely, giving a distribution on at most two points rather than a density. If $b<a^2$, the constraints are impossible.
For the normalizable exponential family in (a), the remaining distinction is
$$\begin{array}{ll}a^2<b<9a^2:&\lambda_{16}>0,\\b=9a^2:&\lambda_{16}=0,\quad\lambda_8=1/(8a),\\b>9a^2:&\text{no maximizing density on }\mathbb R.\end{array}$$
One way to check the threshold is to put $T=X^8$ and $k=1/8$. Its density is proportional to $t^{k-1}exp(-λ_8t-λ_{16}t^2)$ on t>0. Integration by parts gives
$$k=\lambda_8a+2\lambda_{16}b,$$
$$ (k+1)a=\lambda_8b+2\lambda_{16}E[T^3].$$
Eliminating $λ_8$ and using Cauchy-Schwarz yields
$$ (k+1)a^2-kb=2\lambda_{16}\left(aE[T^3]-b^2\right)\geq0.$$
Thus b≤9a² in this family, with strict inequality when λ16>0. At the boundary, the density is
$$g_a(x)=Z_a^{-1}\exp[-x^8/(8a)],\qquad E_{g_a}[X^{16}]=9a^2.$$
For completeness, when b>9a² the entropy supremum still equals $h(g_a)$, but is not attained. Let $Δ=b/9-a^2>0$ and take sufficiently small ε>0. Define
$$u_\epsilon=a-\sqrt{\frac{\epsilon\Delta}{1-\epsilon}},\qquad v_\epsilon=a+\sqrt{\frac{(1-\epsilon)\Delta}{\epsilon}}.$$
The mixture $f_ε=(1-ε)g_{u_ε}+εg_{v_ε}$ has exactly the required moments: its eighth moment is a and its sixteenth moment is b. Scaling gives $h(g_s)=h(g_1)+(1/8)log_2s$. As ε tends to zero, $u_ε→a$ and $εlog v_ε→0$.
Entropy concavity gives $h(f_ε)≥(1-ε)h(g_{u_ε})+εh(g_{v_ε})→h(g_a)$; the fixed eighth moment gives the reverse upper bound $h(f_ε)≤h(g_a)$. Equality would require $f=g_a$, whose sixteenth moment is wrong. This proves nonattainment.
The single-constraint density in (b) exists whenever a+b>0; keeping only the sum can therefore remove this existence obstruction.

<!-- PAGE -->
## 8. Maximum Entropy with a Laplace Constraint
First take the unspecified support to be the whole real line, and assume $0<α<∞$. Variation with normalization and $E[e^{-X}]=α$ gives the formal candidate
$$\boxed{f_\lambda(x)=Z(\lambda)^{-1}\exp(-\lambda e^{-x}),\qquad Z(\lambda)=\int_{\mathbb R}\exp(-\lambda e^{-x})dx.}$$
However, as x tends to positive infinity, the integrand tends to 1 for every real λ. Therefore Z(λ)=infinity for every λ: no parameter normalizes this candidate on the real line. The same obstruction applies to the half-line [0,infinity).
In fact, on the real line the entropy is unbounded above. For any L>0, let $X_L$ be uniform on $[c_L,c_L+L]$, where
$$c_L=\ln\frac{1-e^{-L}}{\alpha L}.$$
Then the moment is exactly right:
$$E[e^{-X_L}]=e^{-c_L}\frac{1-e^{-L}}{L}=\alpha,$$
while $h(X_L)=log_2L→∞$. Thus there is no finite maximum and no maximizing density on the full real line.
### How the support changes the parameter condition
On a fixed finite interval [A,B], Z(λ) is finite for every real λ. For $e^{-B}<α<e^{-A}$, choose the unique λ satisfying $-d(ln Z)/dλ=α$. Equality at either endpoint would require a point mass, not a density.
Unbounded support alone is not enough to rule out a maximum. For example, on $(-∞,B]$, substitution $t=e^{-x}$ gives
$$Z(\lambda)=E_1(\lambda e^{-B}),\qquad\lambda>0,$$
$$E_1(z)=\int_z^\infty\frac{e^{-u}}{u}\,du,\qquad\alpha=\frac{e^{-\lambda e^{-B}}}{\lambda E_1(\lambda e^{-B})}.$$
For any $α>e^{-B}$, a unique λ>0 gives a normalized maximum-entropy density there; relative entropy proves optimality as in Problem 7. For λ≤0 the left tail is not integrable. Hence the full-real-line answer is nonexistence, while a different prescribed support needs its own normalization check.
If the intended support is [0,infinity), any feasible 0<α<1 also has unbounded entropy: mix a fixed short interval near zero, whose e^-X mean exceeds α, with a long interval far to the right, whose mean tends to zero. Choose the mixing weight to keep the mean exactly α. The right-interval weight tends to a positive constant, and its log-length contribution makes the entropy diverge.
