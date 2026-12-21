# MCE5922 | Concepts and worked exercises

English, two-sided A4, based on the user's preferred MCE6002 Concepts + Worked Exercises layout. Sources: original HW02, HW03, HW05, HW06 and Project 1 in the 5922 folder. Chapter 1-3 material is pending identification and is not yet claimed as covered. This file is editable; each COL marker begins one printed column. Equal priors unless stated. One real noise coordinate has variance N0/2. LLRs use natural logarithms.

<!-- COL A1 -->
## 01 | Complex envelope: keep the factor 1/2
**Concept / HW02 Q1-2.** The envelope carries slow I/Q amplitudes. With $s_ℓ=I+jQ$ and real pulse g:
$$s(t)=\Re\{s_\ell(t)e^{j2\pi f_ct}\}=I\cos(2\pi f_ct)-Q\sin(2\pi f_ct)$$
$$E_s=\tfrac12\int|s_\ell(t)|^2dt=\tfrac12|A|^2E_g$$
**Work.** $s_ℓ=Ag$ gives physical orthonormal coordinates $√(E_g/2)(A_I,A_Q)$. Real A needs one real dimension; arbitrary complex A needs two.
**Reconstruction proof.** For real s, negative-frequency content is the conjugate mirror of the positive part. The sheet defines $s_+=F^{-1}[S(f)1_{f>0}]$, without doubling it: $s=2Re(s_+)$. Shifting gives $s_ℓ=2s_+e^{-j2πf_ct}$, so multiplying back and taking Re recovers s.
**Use.** Do not confuse raw envelope amplitudes A with energy-normalized I/Q coordinates. The factor 1/2 belongs to the passband/envelope convention above.

## 02 | Distance and Gray labeling
**HW02 Q3.** For 4-PAM envelope amplitudes {-3,-1,1,3}, mean $|A|^2=5$. Hence $E_{avg}=5E_g/2$ and $d_{min}=2√(E_g/2)$.
$$d_{min}^{M\mathrm{-PSK}}=2\sqrt{E_s}\sin(\pi/M)$$
For unit-modulus QPSK, $E_s=E_g/2$ and $d_{min}=√E_g$. Equal average energy needs PAM scale $α=1/√5$; then $d_{PAM}/d_{QPSK}=√(2/5)$.
**HW02 Q4.** Gray-label each 16-QAM axis in increasing order: -3,-1,+1,+3 ↔ 00,01,11,10. Concatenate I bits then Q bits. Corners (-3,-3),(-3,+3),(+3,-3),(+3,+3) get 0000,0010,1000,1010. Each point carries 4 bits; horizontal/vertical neighbors differ in one bit.
**Check.** Scaling all coordinates by α multiplies energy by $α^2$ and every distance by α.
**Pairwise AWGN error (HW05 Q2).** For Δ=x'-x of length d, minimum-distance preference for x' requires noise projection $z·(Δ/d)>d/2$. That projection has variance $σ^2=N_0/2$:
$$P(x\!\to\!x')=Q\!\left(\frac d{2\sigma}\right)=Q\!\left(\sqrt{\frac{d^2}{2N_0}}\right)$$

## 03 | Sampling and the MCE5922 basis extension
**HW02 Q2(c).** Envelope support [-W/2,W/2] has width W. Ideal uniform complex sampling needs $f_s≥W$: I and Q each supply W real samples/s, totaling 2W. Downconversion removes the carrier; the digital baseband need not sample at $2f_c$.
**HW02 Q5.** N complex basis functions can require 2N real passband dimensions. For $ψ_n=φ'_ne^{j2πf_ct}$, use both partners:
$$\phi_n=\sqrt{2}\Re\psi_n,\qquad\widetilde\phi_n=-\sqrt{2}\Im\psi_n$$
Write $φ'_n=i_n+jq_n$. Neglecting the $2f_c$ products, their cross-inner-product is $∫(q_ni_k-i_nq_k)dt=0$ by complex orthonormality. Cosine partners alone can miss quadrature components. Under the stated narrowband convention, $tilde(φ_n)=-H{φ_n}$.

<!-- COL A2 -->
## 04 | AWGN: likelihood, MAP and ML
**HW03 Q1-3.** Projection onto a real orthonormal basis gives $E[n_i]=0$ and $E[n_in_j]=(N_0/2)δ_{ij}$; jointly Gaussian coordinates are therefore independent. Put $σ^2=N_0/2$.
$$p(\mathbf{r}|\mathbf{s}_m)=(\pi N_0)^{-N/2}e^{-\|\mathbf{r}-\mathbf{s}_m\|^2/N_0}$$
$$\hat m=\arg\max_m\left[\ln P_m-\frac{\|\mathbf{r}-\mathbf{s}_m\|^2}{N_0}\right]$$
Expand the square and drop terms common to m:
$$\hat m=\arg\max_m\left[\mathbf{r}\!\cdot\!\mathbf{s}_m-\tfrac12\|\mathbf{s}_m\|^2+\tfrac{N_0}{2}\ln P_m\right]$$
**Work.** Equal priors give nearest Euclidean distance. Only equal priors **and equal point energies** allow maximum correlation alone. With r=1.2 and symbols {-3,-1,1,3}, correlation alone picks 3; squared distances to 1 and 3 are .04 and 3.24, so ML picks 1.

## 05 | PAM: thresholds, tails and uneven gaps
**HW03 Q4.** Points {-a-2b,-a,a,a+2b} have midpoint thresholds -(a+b),0,a+b. The four decision regions are the intervals these three thresholds cut out.
$$E_{avg}=a^2+2ab+2b^2$$
$$P_{outer}=Q(b/\sigma),\quad P_{inner}=Q(a/\sigma)+Q(b/\sigma)$$
$$P_s=\tfrac12Q(a/\sigma)+Q(b/\sigma)$$
**Work.** An outer point has one wrong tail; an inner point has two. Average over four equally likely symbols. For a=b, $P_s=(3/2)Q(a/σ)$; do not average the inner/outer probabilities as if both had one tail.
**HW03 Q5.** Set u=a/σ,v=b/σ at fixed $E_{avg}=E_0$:
$$u^2+2uv+2v^2=2E_0/N_0$$
$$\frac{\varphi(u)}{u+v}=\frac{2\varphi(v)}{u+2v},\qquad\varphi(x)=\frac{e^{-x^2/2}}{\sqrt{2\pi}}$$
At u=v=w, sides are $φ(w)/(2w)$ and $2φ(w)/(3w)$, so equal spacing is not stationary. Near equal spacing, enlarge b and shrink a at fixed energy; the Q(b/σ) term has greater weight. This is a direction, not an exact optimum ratio.

## 06 | Project 1: energy, SNR and symbol errors
**Concept.** k=log2(M), $γ=E_b/N_0$ in linear units; convert dB using $γ=10^{dB/10}$. For uncoded symbols, $E_b=E_s/k$ and $N_0=E_s/(kγ)$.
| Scheme | k | Scale a for Es=1 |
| --- | --- | --- |
| BPSK / QPSK | 1 / 2 | 1 / 1/√2 |
| 16-QAM / 64-QAM | 4 / 6 | 1/√10 / 1/√42 |
QPSK uses (±a,±a); QAM uses levels ±a,±3a (and ±5a,±7a for 64-QAM). For square M-QAM:
$$q=Q\!\left(\sqrt{\frac{3k\gamma}{M-1}}\right),\quad p_a=2(1-M^{-1/2})q$$
$$P_s=1-(1-p_a)^2$$
**Work.** 16-QAM at 10 dB: γ=10, $N_0=1/40=.025$, q=Q(√8), $P_s≈.007004$. For Gray QPSK, $P_b=Q(√(2γ))$, $P_s=2P_b-P_b^2$. SER divides symbol errors by symbols; BER divides bit errors by bits. $P_b=P_s/k$ is not generally exact.

<!-- COL B1 -->
## 07 | Parity code: distance and pairwise errors
**HW05 Q1-2.** Encode $(b_1,b_2)$ as $(b_1,b_2,b_1⊕b_2)$, then map 0→+√E, 1→-√E. Binary words: 000,011,101,110; every pair differs in two positions.
$$R=2/3,\quad E_b=3E/2,\quad d_{min}^2=8E$$
**Work.** For this code, pairwise error is $Q(√(4E/N_0))$. It is not the full block error probability: competing-codeword events overlap; the union bound is $P_{block}≤3Q(√(4E/N_0))$.
**Energy check.** For binary coded modulation at rate R, one transmitted symbol has energy E but one information bit has energy $E_b=E/R$.

## 08 | Hard decisions can lose the ML answer
**HW05 Q3.** y=(.4,.4,-.1), E=1. Coordinate thresholds give (+1,+1,-1), or bits 001: odd parity, invalid. Squared distances to words 000,011,101,110 are 1.93,3.13,3.13,5.13, so joint ML chooses **000**.
**Why.** Hard 001 is one Hamming step from each of 000,011,101: a three-way tie. The original amplitudes show the third coordinate is least reliable. Thresholding discards that information; joint ML still has it.

## 09 | Hard BPSK creates a BSC
**HW05 Q4.** Threshold at zero; each direction has the same crossover probability. Here E is energy per transmitted bit, not automatically energy per information bit.
$$p=Q\!\left(\sqrt{2E/N_0}\right),\qquad C=1-h_2(p)$$
$$h_2(p)=-p\log_2p-(1-p)\log_2(1-p)$$
**Work.** At E/N0=0 dB: p=.0786496, C=.602597. At 6 dB: p=.00238829, C=.975757 bits per hard channel use.
**Meaning.** Rates below C can achieve arbitrarily small error with sufficiently long codes; above C, vanishing error is impossible. An optimal binary code cannot restore amplitudes discarded by the hard interface.

## 10 | Soft bit LLRs: sign and confidence
**HW05 Q5(a).** Equal priors, 0→+√E, 1→-√E. Cancel the Gaussian factor and subtract the two squared distances:
$$L(y)=\ln\frac{P(B=0|y)}{P(B=1|y)}=\frac{4\sqrt{E}}{N_0}y$$
Positive favors 0, negative favors 1; large |L| means stronger posterior odds. $P(B=0|y)=1/(1+e^{-L})$.
**4-PAM work.** Labels -3,-1,+1,+3 ↔ 00,01,11,10. For y=.4, $σ^2=1$, likelihoods $ℓ(a)=e^{-(.4-a)^2/2}$ are .003089,.375311,.835270,.034047.
$$L_i=\ln\frac{\sum_{a:B_i=0}\ell(a)}{\sum_{a:B_i=1}\ell(a)}$$
Thus L1=ln[(ℓ(-3)+ℓ(-1))/(ℓ(1)+ℓ(3))]=-.832; L2=ln[(ℓ(-3)+ℓ(3))/(ℓ(-1)+ℓ(1))]=-3.484. Hard nearest point +1 gives 11; the first bit is much less reliable than the second. Keep unrounded likelihoods until the final LLR.

<!-- COL B2 -->
## 11 | Convolutional Encoder A: update last
**HW06.** State s=(s1,s2) stores previous inputs. Compute outputs from the old state, then shift:
$$v^{(1)}=u\oplus s_2,\quad v^{(2)}=u\oplus s_1\oplus s_2$$
$$s'=(u,s_1),\qquad G(D)=(1+D^2,1+D+D^2)$$
**Full transition table.** Entries are output→next state; a=00,c=10,b=01,d=11.
| From | u=0 | u=1 |
| --- | --- | --- |
| a=00 | 00→a | 11→c |
| c=10 | 01→b | 10→d |
| b=01 | 11→a | 00→c |
| d=11 | 10→b | 01→d |
**HW06 Q1 work.** Input 110 + two zero tails gives 11000. States a→c→d→b→a→a; pairs 11,10,10,11,00. Interleave pair-by-pair: **1110101100**. Ten coded bits carry three information bits, so $R_{eff}=3/10$; nominal encoder rate is 1/2.
For K information bits with two zero tails, send 2(K+2) coded bits: $R_{eff}=K/[2(K+2)]$.

## 12 | Polynomial coefficients and trellis histories
**HW06 Q2 work.** The first bit is the D0 coefficient; input 110 gives u(D)=1+D. Multiply over GF(2), so duplicate terms cancel:
$$v^{(1)}(D)=(1+D)(1+D^2)=1+D+D^2+D^3$$
$$v^{(2)}(D)=(1+D)(1+D+D^2)=1+D^3$$
Degrees 0,1,2,3 give pairs 11,10,10,11. At degree 4 both coefficients are zero, giving the second tail pair 00.
**HW06 Q3-4 work.** Input 110 (before tails) follows a→c→d→b. Adding one 0 reaches a. Four input bits 1100 need four branches and **five state columns** t=0,...,4; solid means u=0, dashed u=1. Label each branch with the pair (or u/pair).
Alternative 010 follows a→a→c→b, with pairs 00,11,01. It also ends at b because the state remembers only the last two bits (0,1). A trellis merges equal memory states; a tree keeps separate input histories.

## 13 | Encoder B and catastrophic behavior
**HW06 Q5.** Same next-state rule, different taps:
$$v^{(1)}=u\oplus s_1,\quad v^{(2)}=u\oplus s_2$$
$$G(D)=(1+D,1+D^2)$$
| From | u=0 | u=1 |
| --- | --- | --- |
| a=00 | 00→a | 11→c |
| c=10 | 10→b | 01→d |
| b=01 | 01→a | 10→c |
| d=11 | 11→b | 00→d |
**Work.** Input 10100 gives pairs 11,10,10,10,01, hence **1110101001**. For input 1111: states a→c→d→d→d; outputs 11,01,00,00.
**Why catastrophic?** d has a **1/00 self-loop**: continuing ones produces zero output forever. An infinite-weight input therefore has finite-weight output. Equivalently the generators share factor 1+D, since $1+D^2=(1+D)^2$ over GF(2).
