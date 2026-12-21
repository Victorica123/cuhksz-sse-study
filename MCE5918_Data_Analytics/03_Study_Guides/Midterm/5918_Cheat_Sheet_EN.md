# MCE5918 | Exam Cheat Sheet

30 October 2026. Full scope: L2-L7, in lecture order. Emphasis: SQL, similarity, TP/FP/TN/FN and SVD; all other chapter essentials remain. The format report is student-supplied and unconfirmed. Both PDFs use black ink and this shared source.

<!-- COL A1 -->
## L2 | SQL - EMPHASIS
**Order:** FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → DISTINCT → ORDER BY. WHERE filters rows; HAVING filters groups. Nonaggregate output columns belong in GROUP BY. Group by ID to separate namesakes.
**Keys / joins:** PK=unique, NOT NULL; FK references a key, may repeat. Tables keep duplicates; ORDER BY is needed for ordering. Matching a left copies and b right copies gives ab join rows. EXISTS checks existence without multiplying outer rows.
**At least n passes:** filter → group → count. Student s(id,name), Grade g(sid,course,score):
`SELECT s.id,s.name FROM Student s`
`JOIN Grade g ON s.id=g.sid WHERE g.score>=60`
`GROUP BY s.id,s.name HAVING COUNT(*)>=2;`
**Keep students with zero passes:** LEFT JOIN; count the right key. A right filter in ON preserves unmatched left rows; WHERE may remove them.
`SELECT s.id,COUNT(g.sid) AS passed`
`FROM Student s LEFT JOIN Grade g`
` ON s.id=g.sid AND g.score>=60`
`GROUP BY s.id;`
**All pass = no counterexample.** Add EXISTS if at least one grade is required; here NULL is unacceptable.
`SELECT s.id FROM Student s WHERE EXISTS`
` (SELECT 1 FROM Grade g WHERE g.sid=s.id)`
`AND NOT EXISTS (SELECT 1 FROM Grade g`
` WHERE g.sid=s.id`
` AND (g.score<60 OR g.score IS NULL));`
**Aggregates:** COUNT(*) rows; COUNT(x) non-NULL; COUNT(DISTINCT x) distinct non-NULL. SUM/AVG/MIN/MAX ignore NULL. Empty input: COUNT=0, others=NULL. {2,NULL,4}: counts 3/2, AVG=3.
**NULL:** ordinary comparisons → UNKNOWN(U); use IS NULL. Filters keep TRUE only. NOT U=U; F AND U=F; T OR U=T. 3 NOT IN (1,NULL) → U. EXISTS only checks rows.
**ANY/ALL:** empty ANY=F, ALL=T. Nonempty/no NULL: x>ALL(Q) ⇔ x>MAX(Q); x>ANY(Q) ⇔ x>MIN(Q).
**Sets / LIKE:** UNION/INTERSECT/EXCEPT remove duplicates. With ALL, multiplicities are a+b / min(a,b) / max(a-b,0). LIKE % = any length, _ = one character.
## L3 | SHINGLES, MINHASH & BANDING - EMPHASIS
**Jaccard:** s=|A∩B|/|A∪B|; d=1-s. Binary s=#11/(#11+#10+#01); ignore00.
**Text search:** k-shingle set → MinHash → LSH candidates → exact check. abcab,k2 → {ab,bc,ca}. Brute force uses N(N-1)/2 pairs.
**MinHash:** use the same random order for all sets; record first member (min hash over 1-rows). P[h(A)=h(B)]=Jaccard s. Estimate s by agreeing signature positions/K; longer signatures improve precision of the estimate.
**Example:** A={1,3},B={2,3},s=1/3. Orders (3,1,2)/(2,3,1)/(1,2,3) give (3,3)/(3,2)/(1,2): one agreement out of three.

<!-- COL A2 -->
## L3 | SHINGLES, MINHASH & BANDING - EMPHASIS (cont.)
**Banding:** K=br: b bands, r rows each. All r values agree in a band (AND); any band agrees (OR). With independent base collisions p:
$$P(\mathrm{candidate})=1-(1-p^r)^b$$
**Use p=s for MinHash.** Similar pair's miss=(1-s^r)^b; dissimilar pair's false-candidate rate=1-(1-s^r)^b. These depend on that pair's s. Exact checks remove false candidates, cannot recover misses.
**Example:** p=.8,r2,b2: .8²=.64 → all bands fail .36²=.1296 → candidate .8704. Fixed r,b↑: more candidates/fewer misses; fixed b,r↑: fewer candidates/more misses.
## L4 | DISTANCES & LSH AMPLIFICATION - EMPHASIS
**Distances:** L1=Σ|x_i-y_i|; L2=√Σ(x_i-y_i)². Metric: nonnegative; zero iff equal; symmetric; triangle inequality.
**Cosine:** cosθ=(x·y)/(||x|| ||y||). Lecture distance is angle θ=arccos(cosθ). Nonnegative vectors give cosθ∈[0,1]. (1,0) vs (1,1): cosθ=1/√2, θ=45°.
**Amplify in order:** AND_r=p^r; OR_b=1-(1-p)^b. OR then AND=[1-(1-p)^b]^r. Base-hash counts multiply. Sensitive family: d<d1 ⇒ p≥p1; d>d2 ⇒ p≤p2; d1<d2,p1>p2. Transform p1,p2 separately.
**Other LSH:** hyperplane h_v(x)=sign(v·x), collision=1-θ/π (radians); 60°→2/3. Euclidean: random projection + bins; lecture's 2D family (a/2,2a,1/2,1/3). Repeated amplification boundary: f(t)=t.
## L5 | MODELS - CORE CONCEPTS
**Learning:** supervised=labeled; unsupervised=no labels; RL=interaction/rewards. Regression→number; classification→category. Logistic p=1/(1+e^-z) often classifies. KNN votes/averages; SVM maximizes margin; DT follows rules; RF combines randomized trees.
## L5 | TP / FP / TN / FN - EMPHASIS
**Name the positive class; label axes.** TP=pred+/actual+; FP=pred+/actual- (false alarm); FN=pred-/actual+ (miss); TN=pred-/actual-. N=sum of all four; actual+=TP+FN; predicted+=TP+FP.
$$Acc=\frac{TP+TN}{N},\quad Prec=\frac{TP}{TP+FP}$$
$$Rec=TPR=\frac{TP}{TP+FN},\quad Spec=\frac{TN}{TN+FP}$$
$$FPR=1-Spec,\quad FNR=1-Rec$$
$$F_1=\frac{2TP}{2TP+FP+FN},\quad IoU=\frac{TP}{TP+FP+FN}$$
**Example:** TP9,FP2,FN1,TN8: Acc.85; Prec9/11≈.818; Rec.9; Spec.8; FPR.2; F1=18/21≈.857; IoU.75. mIoU=mean class IoU. Zero denominator: follow the question's convention.
**Threshold:** score≥τ predicts+. τ↑: TP/FP cannot rise; FN/TN cannot fall; recall cannot rise; specificity cannot fall. Precision/accuracy need not be monotone. Sweep scores high→low; move ties together.
**ROC:** x=FPR,y=TPR; ideal(0,1). Check axes in lecture's rotated plot. AUROC=P(positive outranks negative)+.5P(tie); random=.5. Trapezoid area=ΣΔx(y_old+y_new)/2.

<!-- COL B1 -->
## L5 | TP / FP / TN / FN - EMPHASIS (cont.)
**PR:** x=Recall,y=Precision. Prevalence π=(TP+FN)/N; all predict+: Recall1,Precisionπ. Random reference=π, not a lower bound. Majority accuracy=max(π,1-π). Imbalance can hide poor recall behind high accuracy.
## L5 | CNN - CORE CONCEPTS
**CNN:** local connections + shared weights; one filter → one output channel. For dilation1, calculate each spatial dimension:
$$O=\lfloor(I+2P-K)/S\rfloor+1$$
**Conv parameters:** (K_h K_w C_in+1)C_out, with bias; fully connected: (n_in+1)n_out. Example 32×32×3,K3,P1,S2,16 filters → 16×16×16; parameters448.
**Pooling:** max/average per channel; no learned weights, channel count unchanged. 2×2,stride2 halves H,W. Max-pool backward sends gradient to selected max; average-pool shares it. Shared-weight gradients add across uses.
**Activation:** ReLU=max(0,z), derivative0(z<0)/1(z>0); sigmoid'=p(1-p); tanh'=1-tanh². No nonlinearity → stacked affine layers collapse. Sigmoid/tanh saturation can give tiny gradients.
**Vision tasks:** classification=image label; localization=one box; detection=multiple boxes/classes; semantic segmentation=pixel classes.
## L5 | TRAINING & NORMALIZATION
**Update:** backprop computes g; optimizer updates W←W-ηg. Mini-batch averages gradients. η too large may diverge; too small is slow. Momentum adds α(W-W_prev).
**Adaptive:** Adagrad accumulates s←s+g²; RMSprop uses s←βs+(1-β)g²; update W←W-ηg/(√s+ε). Adam also averages g into m, uses m in numerator (standard adds bias correction).
**Initialization:** random hidden weights break symmetry. Lecture Xavier Var≈1/n_in; He for ReLU≈2/n_in. Standard deviation=√variance. Train fits weights; validation chooses hyperparameters; test evaluates.
**Normalize:** x̂=(x-μ)/√(v+ε), y=γx̂+β. N,C,H,W axes: BN=N,H,W per channel; LN=C,H,W per sample; IN=H,W per sample/channel; GN=group-C,H,W per sample. BN inference usually uses running statistics.
## L6 | CLUSTERING - CORE CONCEPTS
**Hierarchical:** start with singletons, merge closest clusters, recompute distances. Single-link=closest cross pair (may chain); complete-link=farthest; average-link=mean cross distance.
**Representatives:** centroid=coordinate mean, may not be a data point; clustroid=an actual point. Merge centers using (n1μ1+n2μ2)/(n1+n2). High dimensions make nearby points harder to find.
**k-means:** assign nearest → update means → repeat. Minimize SSE=Σ||x-μ_cluster||²; SSE never increases, but local optimum possible. Sensitive to starting centers, scale and outliers. k-means++ samples new centers ∝ nearest-center distance²; elbow chooses k at diminishing improvement.

<!-- COL B2 -->
## L6 | BFR & CURE - CORE CONCEPTS
**BFR:** large-data clustering; axis-aligned Gaussian assumption. Store N,SUM,SUMSQ: 2d+1 numbers. Merge by adding these summaries.
$$\mu_i=\frac{SUM_i}{N},\quad \sigma_i^2=\frac{SUMSQ_i}{N}-\mu_i^2$$
$$MD(x)=\sqrt{\sum_i((x_i-\mu_i)/\sigma_i)^2}$$
**DS:** assigned, summarized; **CS:** compact group, final cluster undecided; **RS:** isolated raw points. Compare MD with the given threshold (lecture: 2√d). N2,SUM4,SUMSQ10 → μ2,variance1.
**CURE:** multiple spread-out representatives; shrink toward centroid: r'=(1-α)r+αμ. Merge/assign by nearest representatives; handles irregular shapes. r(0,0),μ(10,5),α.2 → (2,1).
## L7 | SVD - EMPHASIS
**Reduced shapes:** A:m×n,rankρ; A=UΣV^T. U:m×ρ,Σ:ρ×ρ,V:n×ρ; U^TU=V^TV=I. σ1≥σ2≥...>0; rank=#nonzeroσ. Paired u,v signs may flip; repeated σ permit different bases.
**Recipe:** M=A^TA → eigenvalues λ descending → unit eigenvectors v → σ=√λ → u=Av/σ (σ>0) → put vectors in columns. For M=[[a,b],[b,c]]:
$$\lambda_{\pm}=\frac{a+c\pm\sqrt{(a-c)^2+4b^2}}{2}$$
**Example:** A=[[1,2],[2,1]] → M=[[5,4],[4,5]]; λ9,1 → σ3,1. v1=(1,1)/√2,v2=(1,-1)/√2; u1=(1,1)/√2,u2=(-1,1)/√2. U=[[1,-1],[1,1]]/√2; V=[[1,1],[1,-1]]/√2. Use V^T.
**Truncate:** A_k=Σ_(i≤k)σ_i u_i v_i^T, keeping largest σ. Best rank≤k Frobenius approximation. Squared error and retained energy:
$$\|A-A_k\|_F^2=\sum_{i>k}\sigma_i^2,\quad E_k=\frac{\sum_{i\leq k}\sigma_i^2}{\sum_i\sigma_i^2}$$
**Example:** A1 has four1.5 entries; squared error1,error1,energy90%. “At least90%” → k1; 95% → k2.
**Projection:** Z=AV_k=U_kΣ_k; ROW q→qV_k; reconstruct qV_kV_k^T. COLUMN q→V_k^Tq. q(4,2),v1 → 3√2 → reconstructed(3,3). Power: x←Mx/||Mx||; λ≈x^TMx; deflate M←M-λxx^T.
## L7 | CUR - CORE CONCEPTS
**A≈C W^+ R:** C sampled columns, R sampled rows, W their intersection; dimensions m×c,c×r,r×n. Real rows/columns are interpretable; may repeat, need not be orthogonal. SVD factors are usually dense.
**Pseudoinverse:** W=XZY^T ⇒ W^+=Y Z^+ X^T; invert nonzero singular values, keep zero. diag(2,0)^+=diag(.5,0). Invertible square W: W^+=W^-1.
**Sampling:** column p_j=Σ_i A_ij²/||A||_F²; rows similarly. With c column draws, divide sampled column j by √(c p_j); rows by √(r q_i). Scale W consistently. Sampling uses squared norms, with replacement.
