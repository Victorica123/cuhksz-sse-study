# MCE6002 | Chapter concepts and worked exercises

One double-sided A4 sheet, English, black and white. Course Chapters 1-11 in order. Selected exercises from Assignment_1_revised.pdf (HW1) and MCE6002_HW2.pdf (HW2), integrated with their concepts. Discrete variables; finite entropies for subtraction identities; base-2 logs unless stated. The opening question is a short practice question, not an assigned problem.

<!-- COL A1 -->
## Ch 01 | Information and description
**Concept.** A binary question or code digit distinguishes two branches. More possible messages require more choices.
**Practice.** Four equally likely messages: how many yes/no questions? Two: $2^d≥4$ gives d≥2. Label the messages 00,01,10,11; the two answers identify one message.

## Ch 02 | Entropy: average surprise
**Concept.** An outcome of probability p has surprise $-log_2p$ bits. H averages that surprise over all outcomes:
$$H(X)=\sum_xp(x)[-\log_2p(x)]$$
For two outcomes of probabilities p and 1-p, use binary entropy:
$$h_2(p)=-p\log_2p-(1-p)\log_2(1-p)$$
Thus $h_2(.5)=1$, $h_2(.1)≈.469$. The input is a probability; the output is bits. Use $0log0=0$; $0≤H≤log_2m$ for m values, maximal when uniform.
**HW1 Q1.** Flip a fair coin until the first head; X is the number of flips. Find H(X) and an efficient question strategy.
**Work.** $P(X=k)=2^{-k}$, k=1,2,..., so the surprise of outcome k is k bits:
$$H(X)=\sum_{k=1}^{\infty}k2^{-k}=2$$
Ask "X=1?", then "X=2?", etc. Outcome k needs k questions, so the average is also 2; it reaches the entropy bound.

## Ch 03 | Joint and conditional entropy
**Concept.** $H(X,Y)$ describes both variables; $H(X|Y)$ is uncertainty about X left after Y is known.
$$H(X,Y)=H(Y)+H(X|Y)=H(X)+H(Y|X)$$
**HW1 Q6.** Find the entropies from this joint table:
|  | Y=0 | Y=1 |
| --- | --- | --- |
| X=0 | 1/3 | 1/3 |
| X=1 | 0 | 1/3 |
**Work.** Row totals (2/3,1/3), column totals (1/3,2/3); hence H(X)=H(Y)=$h_2(1/3)≈.918$. Three joint outcomes are equally likely: H(X,Y)=log2(3)≈1.585.
Given Y=0, X is certain (entropy 0). Given Y=1, X is fair (entropy 1). Weight by the column totals:
$$H(X|Y)=\tfrac13(0)+\tfrac23(1)=\tfrac23$$
Likewise H(Y|X)=2/3. In a new table, divide each cell by its column total before calculating its conditional entropy.
**HW1 Q2-3: function proof.** g(X) is known from X, so H(g(X)|X)=0. Expanding the joint entropy in both orders gives
$$H(X)=H(g(X))+H(X|g(X))\geq H(g(X))$$
Equality means g(X) determines X. Conversely H(Y|X)=0 means each possible X allows only one Y: Y=f(X).
**HW1 Q13.** Independent X uniform on 1,...,8 and $P(Y=k)=2^{-k}$ give H(X)=3, H(Y)=2. The map (X,Y)→(X+Y,X-Y) is reversible, so its joint entropy is 3+2=5.

<!-- COL A2 -->
## Ch 04 | Mutual information, KL and testing
**Concept.** $I(X;Y)$ is the uncertainty Y removes about X:
$$I(X;Y)=H(X)-H(X|Y)=H(X)+H(Y)-H(X,Y)$$
**HW1 Q6, continued.** From Ch 03, $I(X;Y)=h_2(1/3)-2/3≈.252$ bit. Independence gives I=0; if Y reveals X completely, I=H(X).
**Wrong-model cost.** p is the true distribution; q is the model used for coding. The weights are p, not q:
$$D(p\Vert q)=\sum_ip_i\log_2\frac{p_i}{q_i}\geq0$$
**HW2 Q9.** p=(1/2,1/4,1/8,1/16,1/16); q=(1/2,1/8,1/8,1/8,1/8). q's code lengths are (1,3,3,3,3).
**Work.** H(p)=1.875. Using q's code on p gives L=(1/2)(1)+(1/2)(3)=2. Extra cost=2-1.875=.125=D(p||q). Reversing: H(q)=2, L=2.125, D(q||p)=.125 for this pair.
**Use.** Always start with $L=Σ_i p_iℓ_i$. If $ℓ_i=-log_2q_i$ exactly, $L=H(p)+D(p∥q)$ (cross entropy). KL is generally asymmetric; D=0 iff p=q.
**Testing practice.** Hypothesis testing chooses a source model. Compare p(heads)=3/4 with q(heads)=1/4. For independent data, the log-likelihood ratio (LLR) is
$$\mathrm{LLR}=\log_2\frac{p(x^n)}{q(x^n)}=\sum_i\log_2\frac{p(x_i)}{q(x_i)}$$
Three heads then a tail: likelihoods 27/256 and 3/256, ratio 9, so LLR>0 favors p. With equal priors and error costs, positive selects p, negative q; zero is a tie.

## Ch 05 | Conditional MI and data processing
**Concept.** $I(X;Y|Z)$ is what Y adds after Z is known:
$$I(X;Y|Z)=H(X|Z)-H(X|Y,Z)\geq0$$
**HW1 Q4: two counterexamples.** X=Y=Z=fair bit: I(X;Y)=1 but I(X;Y|Z)=0. Independent fair X,Y with Z=X XOR Y: I(X;Y)=0, but given Z, Y reveals X; CMI=1-0=1. Conditioning can lower or raise MI.
**HW1 Q7-8.** X→Y→Z means X and Z are independent once Y is known: I(X;Z|Y)=0. Expand I(X;Y,Z) in two orders:
$$I(X;Y,Z)=I(X;Y)=I(X;Z)+I(X;Y|Z)$$
Thus $I(X;Z)≤I(X;Y)$: processing cannot add information. Equality iff I(X;Y|Z)=0. If Y has k values, $I(X;Z)≤H(Y)≤log_2k$; k=1 leaves no dependence.
Long Markov chain: $I(X_1;X_2,...,X_n)=I(X_1;X_2)$; later conditional MI terms vanish.

## Ch 06 | Three-party MI and secrecy
**Concept / HW1 Q4 link.** Define $I(X;Y;Z)=I(X;Y)-I(X;Y|Z)$. The two Ch 05 examples give +1 and -1, respectively; this quantity can be negative.
**Lecture practice.** X is plaintext, Y ciphertext, K key. Perfect secrecy means I(X;Y)=0; exact recovery means H(X|Y,K)=0. Show the key must have H(K)≥H(X):
$$H(X)=H(X|Y)-H(X|Y,K)=I(X;K|Y)$$
$$I(X;K|Y)\leq H(K|Y)\leq H(K)$$
For Y=X XOR an independent fair K, either plaintext gives a fair ciphertext, so observing Y gives no information about X.

<!-- COL B1 -->
## Ch 07 | Entropy rate and constrained sequences
**Concept.** Entropy rate is new uncertainty per symbol in a long sequence: $R=lim_{n→∞}H(X_1,...,X_n)/n$. Repeating one fair bit forever gives R=0, although every marginal entropy is 1.
**HW2 Q4(a)-(b).** For transition rows (1-a,a),(b,1-b), find the stationary probabilities from $πP=π$ and $π_0+π_1=1$; then average the two row entropies:
$$\pi=\left(\frac b{a+b},\frac a{a+b}\right),\quad R=\frac{b h_2(a)+a h_2(b)}{a+b}$$
Here a+b>0. Example: a=.2,b=.4 gives π=(2/3,1/3) and $R=(2/3)h_2(.2)+(1/3)h_2(.4)≈.805$. The maximum is 1 at a=b=1/2; a=b=0 gives R=0.
**HW2 Q4(c)-(d): forbid 11.** Rows (1-p,p),(1,0): after a 1, the next symbol must be 0. Only row 0 produces new randomness.
$$\pi=\left(\frac1{1+p},\frac p{1+p}\right),\qquad R(p)=\frac{h_2(p)}{1+p}$$
**Work.** Differentiate; the maximum is where the numerator of the derivative is zero:
$$R'(p)=\frac{\log_2[(1-p)^2/p]}{(1+p)^2}$$
Thus (1-p)^2=p, giving p*=(3-sqrt(5))/2≈.382; endpoints give zero. The maximum rate is log2(φ)≈.694, φ=(1+sqrt(5))/2.
**HW2 Q4(e): count strings.** Length 3 allows only 000,001,010,100,101: N(3)=5. For t≥2, a legal string ends in 0, or in 01. Remove that ending to obtain
$$N_t=N_{t-1}+N_{t-2},\quad N_0=1,\quad N_1=2$$
Counts 1,2,3,5,8,13,21,... grow as a constant times $φ^t$. Since any distribution on N strings has entropy ≤log2(N),
$$R\leq\lim_{t\to\infty}\frac{\log_2N_t}{t}=\log_2\phi\approx.694$$

## Ch 08 | AEP and typical-set exercises
**Concept.** For independent copies of one distribution (iid), with finite H, average surprise tends to H by the law of large numbers:
$$S_n=-\frac1n\log_2p(X^n)=\frac1n\sum_i[-\log_2p(X_i)]\longrightarrow H$$
$X^n$ means n observations. A typical set $A_n$ contains strings with $|S_n-H|≤ε$; its probability tends to 1. Each such string satisfies
$$2^{-n(H+\epsilon)}\leq p(x^n)\leq2^{-n(H-\epsilon)}$$
**HW2 Q1(a)-(b).** $B_n$ requires the sample average to be within ε of the mean. LLN gives $P(B_n)→1$ too. Let $C=A_n∩B_n$; then
$$P(C)\geq1-P(A_n^c)-P(B_n^c)\longrightarrow1$$
**Q1(c)-(d): count C.** Add the individual string probabilities. For all n, $1≥P(C)≥|C|2^{-n(H+ε)}$; therefore
$$|C|\leq2^{n(H+\epsilon)}$$
For large n, P(C)≥1/2, while $P(C)≤|C|2^{-n(H-ε)}$; therefore
$$|C|\geq\tfrac12\,2^{n(H-\epsilon)}$$
**Number check.** A set with total mass ≥.9, each string of probability .01 to .02, needs ≥.9/.02=45 strings and has ≤1/.01=100. Same counting logic.
**HW2 Q2.** Exponentiate the AEP limit: $[p(X^n)]^{1/n}=2^{-S_n}→2^{-H}$.

<!-- COL B2 -->
## Ch 09 | Prefix codes and Kraft's inequality
**Concept.** Prefix: no word begins another; decode immediately. Lengths $ℓ_i$ admit a binary prefix code iff
$$K=\sum_i2^{-\ell_i}\leq1$$
Uniquely decodable means each message has only one split; such codes also require K≤1 (McMillan). Check prefixes of supplied words too.
**HW2 Q7. Which can be Huffman codes?** {0,10,11}: K=1, possible. {00,01,10,110}: K=7/8; {01,10}: K=1/2. Both latter codes are prefix codes but cannot be binary Huffman codes with positive weights: their trees have unused branches.

## Ch 10 | Shannon code: probability to bits
**Concept.** Round ideal lengths up. Sort p decreasing; cumulative probability $F_i=Σ_{k<i}p_k$ comes before symbol i:
$$\ell_i=\lceil-\log_2p_i\rceil,\qquad L=\sum_ip_i\ell_i$$
**HW2 Q8. Construct a code for** p=(1/2,1/4,1/8,1/8).
**Work.** Lengths are (1,2,3,3). F=(0,.5,.75,.875), or (.000,.100,.110,.111) in binary. Keep $ℓ_i$ digits after the point: codes 0,10,110,111.
$$L=\tfrac12(1)+\tfrac14(2)+\tfrac18(3)+\tfrac18(3)=1.75=H$$
L averages actual lengths; H averages surprises. They coincide here because each length equals its surprise.
**Bound.** $-log_2p_i≤ℓ_i<-log_2p_i+1$ gives $H≤L<H+1$; $2^{-ℓ_i}≤p_i$ gives Kraft. For iid n-symbol blocks, $H≤L_n/n<H+1/n$.

## Ch 11 | Huffman codes and decision trees
**Concept.** To minimize average length, merge the two smallest current weights; put their sum back. Read 0/1 labels from root to leaf for each codeword.
**HW2 Q6.** p=(.49,.26,.12,.04,.04,.03,.02).
**Binary work.** .02+.03=.05; .04+.04=.08; continue with merge weights .13,.25,.51,1. One valid labeling:
| Symbol / p | Binary | Ternary |
| --- | --- | --- |
| 1 / .49 | 0 | 0 |
| 2 / .26 | 10 | 1 |
| 3 / .12 | 110 | 20 |
| 4 / .04 | 11110 | 220 |
| 5 / .04 | 11111 | 21 |
| 6 / .03 | 11101 | 221 |
| 7 / .02 | 11100 | 222 |
**Check.** L=.49(1)+.26(2)+.12(3)+.13(5)=2.02 bits; also .05+.08+.13+.25+.51+1=2.02.
**Ternary.** Digits 0,1,2; merge three smallest: .09,.25,1. Sum=1.34 trits. If the symbol count is even, add a zero-weight dummy first.
**HW2 Q10. Minimize tastings.** One bad bottle; probabilities (8,6,4,2,2,1)/23. Individual tests: most likely first, last inferred. Depths (1,2,3,4,5,5) give E=55/23.
Mixed tests: code length is test count. Huffman merges 3,5,9,14,23 give E=(3+5+9+14+23)/23=54/23. First mix {1,2}: root weights 14 vs 9. Use the root partition, not the first merged pair.
