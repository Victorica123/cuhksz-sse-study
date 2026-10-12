# 5918 英文考试：术语与读题练习

按考试读题来记：先认英语，再说中文意思，最后判断该用什么公式或步骤。术语对应你提供的L2–L7；下面的英文句子是自拟读题练习，不是历年真题。

## 建议练法

第一遍：读英文，遮住中文，能否自己解释？第二遍：看例句，圈出动作、量词和条件。第三遍：做末尾12道自测，再返回不熟悉的术语。重点不是逐字翻译，而是快速识别要算什么。


## A. 先看懂题目要求

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| compute / calculate | 计算 | 要写出数值；写公式、代入、结果。 | Compute the probability that the pair becomes a candidate. |
| derive | 推导 | 从已知式一步步得到目标式，通常不能只写结论。 | Derive the candidate probability in terms of b and r. |
| determine | 确定／求出 | 可能求数、类别、矩阵、真伪；看后面的宾语。 | Determine the smallest k that retains at least 90% energy. |
| evaluate | 求值／评估 | evaluate a query 常是求查询输出；evaluate a model 常是算评价指标。 | Evaluate the following SQL query on the given tables. |
| justify / explain why | 说明理由 | 给因果或公式依据，不能仅答 yes/no。 | Justify why the two queries are not equivalent. |
| show / prove | 证明 | 写完整的逻辑或计算链；show that 后面是要证明的结论。 | Show that the collision probability equals Jaccard similarity. |
| counterexample | 反例 | 给一个使普遍结论失败的实例；SQL可给几行小表。 | Give a counterexample to the claimed equivalence. |
| at least / at most / exactly | 至少／至多／恰好 | at least 包含等号；at most 也包含等号；exactly 是相等。 | At least 10 → >=10; at most 10 → <=10; exactly 10 → =10. |
| greater than / fewer than | 大于／少于 | 不包含等号；fewer than 比较个数，less than 常比较数量或值。 | Greater than 100 → >100; fewer than 10 → <10. |
| any / all / none | 至少一个／全部／没有 | some/there exists 是存在量词；all/for every 是全称；none 是零个。 | All products are cheap = no product is a counterexample. |
| iff / if and only if | 当且仅当 | 要有两个方向。if只是单向充分条件，不能自动倒过来。 | d(x,y)=0 iff x=y. |
| given / assume / independently | 给定／假设／独立地 | 圈出已知值与假设。概率乘法通常需要独立性；不要把题目参数当待求。 | Assume the r hash functions are independent. |

## B. SQL 术语

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| relation / tuple / attribute | 关系表／行记录／列属性 | relation 是整张表，tuple 一行，attribute 一列。 | Return the tuples satisfying the predicate. |
| schema | 表结构／模式 | 表名、列、类型等结构信息，不是表内实际数据。 | The relation has schema Product(id, price, maker). |
| cardinality / arity | 行数／列数 | Cardinality数记录；arity数属性，不要对调。 | Determine the cardinality of the query result. |
| bag / multiset / multiplicity | 多重集／重复次数 | bag不去重；multiplicity是同一个输出元组出现几次。 | SQL uses bag semantics unless duplicates are eliminated. |
| selection / projection | 筛行／选列 | selection对应WHERE筛记录；projection对应SELECT挑属性。 | Project the result onto the city attribute. |
| predicate | 条件／真假判定式 | 如 price<100。含NULL时可能是UNKNOWN，不只true/false。 | Rows are retained only if the predicate evaluates to TRUE. |
| primary key / foreign key | 主键／外键 | 主键标识本表实体；外键指向另一表已有实体，自身可以重复。 | The foreign key references Company(id). |
| Cartesian product | 笛卡尔积 | 两表每一行都两两配对；有m和n行时共m×n组合。 | The FROM clause forms a Cartesian product. |
| join / unmatched tuple | 连接／未匹配的行 | join连接配对记录；outer join会保留指定侧未匹配行。 | A left outer join pads unmatched right attributes with NULL. |
| aggregate / grouping | 聚合／分组 | 先每组收集行，再SUM、COUNT、AVG；HAVING筛组。 | Compute the aggregate for each group. |
| correlated subquery | 相关子查询 | 内层引用外层变量，例如p.cid=c.id；相当于为当前外层行检查。 | Use a correlated NOT EXISTS to express the universal condition. |
| existential / universal quantifier | 存在／全称量词 | 存在找一条就够；全称通常写“找不到反例”。空集上全称成立。 | Express the universal quantifier using NOT EXISTS. |
| NULL / UNKNOWN | 缺失值／未知逻辑值 | NULL是数据缺失；UNKNOWN是比较后的逻辑结果，WHERE不会保留它。 | Comparing a value with NULL yields UNKNOWN. |

## C. Similarity Search 术语

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| metric / distance measure | 度量／距离函数 | 严格metric需非负、零当且仅当相同、对称、三角不等式。 | Check whether the function satisfies the triangle inequality. |
| similarity / distance | 相似度／距离 | 通常相似度越大越近、距离越小越近。题目横轴是哪个决定曲线方向。 | Find pairs whose Jaccard similarity is at least 0.8. |
| shingle / k-gram / token | 连续片段／k元组／基本单元 | 字符或词都能作token；k-shingle取连续k个token，再组成集合。 | Construct the set of 2-shingles for abcab. |
| permutation | 排列／置换 | 改变行扫描顺序；同次排列要用于所有文档列。 | Apply the same row permutation to both columns. |
| signature / sketch | 签名／压缩摘要 | 原集合大，签名短；签名相似度估计原相似度，不等于精确集合。 | Compute the MinHash signature of each document. |
| collision / bucket | 哈希碰撞／桶 | collision指两个对象哈希值相同或同桶，LSH刻意让近点更易碰撞。 | What is the probability that they share a bucket? |
| candidate pair | 候选对 | 候选意味着需要进一步查相似度，不意味着已确定相似。 | A pair is a candidate if at least one band matches. |
| band / rows per band | 分带／每带行数 | b带、r行每带，签名总长b·r；带内AND，带间OR。 | Split a 100-entry signature into 20 bands of 5 rows. |
| amplification / sensitive family | 概率放大／敏感哈希族 | 用AND/OR拉开近点和远点的碰撞率；不是放大原数据数值。 | Amplify the family using an r-way AND followed by a b-way OR. |
| false positive / false negative | 误报／漏报 | LSH FP：不够相似却成候选；FN：足够相似却没成候选。分类中也用这两词。 | Determine the false-negative probability for a pair with similarity s. |
| hyperplane / normal vector | 超平面／法向量 | 超平面把空间分两侧；v是垂直该平面的方向，用v·x的符号分桶。 | Hash x by the sign of the dot product v·x. |

## D. ML 与评价指标

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| supervised / unsupervised | 监督／无监督 | 有真实y标签来训练映射／只有x来找结构；聚类是无监督。 | Does this task require labeled training data? |
| regression / classification | 回归／分类 | 连续数值／离散类别。Logistic regression通常解决分类。 | Predicting a price is regression; predicting a class is classification. |
| decision boundary / margin | 决策边界／间隔 | 边界把类别分开；margin看最近样本距边界，SVM希望大。 | Which classifier has the largest margin? |
| kernel / slack variable | 核函数／松弛变量 | 核隐式算映射后内积；slack允许部分样本违反间隔约束。kernel在CNN里指卷积核，含义不同。 | Slack variables allow margin violations. |
| confusion matrix / ground truth | 混淆矩阵／真实标签 | 先确认实际与预测轴。T/F说判对判错，P/N说模型预测正负。 | Given the ground-truth labels and predicted labels, fill the confusion matrix. |
| accuracy / precision | 正确率／查准率 | accuracy问所有判断有多少对；precision问判为正的里面有多少真为正。 | Precision = TP / all predicted positives. |
| recall / sensitivity | 召回率／敏感度 | 真实正类里找回多少；二分类中这里二者同义。 | Recall = TP / all actual positives. |
| specificity / false-positive rate | 特异度／假阳性率 | 真实负类中判负比例／判正比例；Specificity+FPR=1。 | Compute specificity using TN and FP. |
| threshold / monotonic | 阈值／单调 | 阈值抬高让判正更严格；recall不增，但precision不一定单调。 | Is precision necessarily monotonic as the threshold increases? |
| prevalence / class imbalance | 正类占比／类别不平衡 | prevalence=真实正类/N；正类少时多数类恒猜也会有很高accuracy。 | How does changing prevalence affect the PR baseline? |
| ROC / PR / area under the curve | ROC曲线／PR曲线／曲线下面积 | standard ROC横FPR纵TPR；PR横recall纵precision；先检查坐标轴。 | Compute the area using the trapezoidal rule. |

## E. CNN 与优化

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| receptive field / feature map | 感受野／特征图 | 一个节点能看到的输入范围／filter在各位置输出组成的图。 | How many output feature maps does this layer produce? |
| stride / padding | 步长／填充 | stride是核每次移动多远；padding是边缘补多少。P是每侧值。 | Use stride 2 and padding 1 on each side. |
| weight sharing / parameter count | 共享权重／参数个数 | 同一个filter复用于多位置；参数按核和通道算，不按输出格数乘。 | Determine the number of trainable parameters, including biases. |
| equivariance / invariance | 等变性／不变性 | 等变：输入变换→输出相应变；不变：输入变换→输出不变。卷积和平移主要说等变。 | Explain the distinction between translation equivariance and invariance. |
| activation / saturation | 激活函数／饱和 | 非线性增强表达能力；sigmoid/tanh到两端时导数小。 | Why can saturated activations cause small gradients? |
| gradient / backpropagation | 梯度／反向传播 | gradient指损失对参数的导数；backprop用链式法则高效求它，不是更新规则本身。 | Compute the gradient with respect to the shared weight. |
| learning rate / convergence | 学习率／收敛 | 步子大小／迭代趋稳。太大可发散，太小速度慢。 | Discuss the effect of an excessively large learning rate. |
| initialization / symmetry breaking | 初始化／破除对称性 | 相同初值可让隐藏神经元学一样的特征；随机初值使它们分开。 | Why should all hidden-layer weights not be initialized to zero? |
| normalization / mini-batch | 归一化／小批次 | 注意统计量对哪些轴计算；mini-batch是一小组样本，不是特征组。 | Which dimensions are used to compute the normalization statistics? |
| nonconvex / local optimum | 非凸／局部最优 | 找到附近最低不代表全局最低；NN、Lloyd结果不保证全局最优。 | Does convergence imply a global optimum? |

## F. Clustering 术语

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| agglomerative / divisive | 凝聚式／分裂式 | 从小到大合并／从大到小拆分，方向相反。 | Perform one step of agglomerative hierarchical clustering. |
| centroid / clustroid | 均值中心／已有代表点 | centroid可不在数据里；clustroid一定从原数据点选。 | Select the clustroid that minimizes the sum of squared distances. |
| linkage / cohesion / diameter | 簇间连接标准／紧密度／直径 | linkage决定哪两簇最近；cohesion评估簇内部；diameter取簇内最大两点距离。 | Merge the pair with the smallest single-link distance. |
| outlier / chaining | 离群点／链式串联 | 异常远点／single-link可能被少数桥接点把两团串起来。 | Explain why single-link clustering can exhibit chaining. |
| SSE / elbow / k-means++ | 平方误差和／肘部／加权选种子 | SSE是到所属中心的平方距离和；elbow选误差明显转折；++按D²抽样。 | Compute SSE after the assignment and centroid-update steps. |
| axis-aligned / Gaussian | 轴对齐／高斯 | BFR簇允许各轴不同方差，但课件假设不旋转；Gaussian是分布假设。 | Assume the clusters are axis-aligned Gaussian distributions. |
| discard / compression / retained set | DS／CS／RS | DS已归最终簇；CS紧凑但暂未归最终簇；RS单点待定。DS/CS存摘要，RS留原坐标。 | Classify these points into DS, CS, and RS. |
| summary statistics / Mahalanobis distance | 摘要统计量／马氏距离 | N,SUM,SUMSQ恢复均值和方差；MD按每维σ标准化距离。 | Update the summary statistics after merging the clusters. |
| representative / shrink | 代表点／收缩 | CURE代表点向中心走一部分距离。Shrink by 20%即剩余距中心的80%。 | Shrink each representative 20% toward the centroid. |

## G. Dimensionality Reduction 术语

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| rank / linearly independent | 秩／线性无关 | 独立方向个数；也是非零奇异值个数，不是矩阵行数。 | Determine the rank of the matrix. |
| eigenvalue / eigenvector | 特征值／特征向量 | Mv=λv，方向不变，只缩放λ倍。 | Find the eigenpairs of A^T A. |
| singular value / singular vector | 奇异值／奇异向量 | SVD的σ和u,v；σ=√λ(A^TA)，不是直接把λ放进Σ。 | Compute the singular values from the eigenvalues. |
| orthogonal / orthonormal | 正交／标准正交 | 正交看点积0；标准正交还要求每个向量长度1。 | Verify that the columns are orthonormal. |
| latent factor / concept space | 潜在因子／概念空间 | 用少量隐藏方向解释大矩阵；行查询用qV_k投影。 | Map the query vector into the latent concept space. |
| truncated / low-rank approximation | 截断的／低秩近似 | 留下最大k个奇异值，其余丢掉，再重构近似矩阵。 | Construct the best rank-2 approximation. |
| Frobenius norm / reconstruction error | F范数／重构误差 | F范数是所有元素平方和开根；平方误差是丢弃σ的平方和。 | Compute the Frobenius reconstruction error. |
| retained energy / discarded | 保留能量／被丢弃的 | 能量用σ²；retained保留大值，discarded小值决定误差。 | Retain at least 90% of the total energy. |
| power iteration / deflation | 幂迭代／消去主成分 | 反复Mx再归一化；减λxx^T后求下一方向。 | Apply one step of power iteration. |
| pseudoinverse / reciprocal | 伪逆／倒数 | 非零奇异值倒数、零保留，左右向量交换；不是逐元素求倒数。 | Compute the pseudoinverse of W. |
| sampling with replacement / sparsity | 有放回抽样／稀疏性 | 同一行列能重复抽到／大量元素为0。CUR可保留原行列稀疏结构。 | Sample columns with probabilities proportional to their squared norms. |

## H. 常见缩写：能认全称即可

| English | 中文 | 直观理解／易混点 | 题目中可能怎么说 |
|---|---|---|---|
| KNN / SVM | k-nearest neighbors / support vector machine | k近邻／支持向量机；看到全称也要能映射到模型。 | Compare KNN with a support vector machine. |
| DT / RF | decision tree / random forest | 决策树／随机森林；RF组合许多树。 | A random forest combines multiple decision trees. |
| CNN / ReLU | convolutional neural network / rectified linear unit | 卷积神经网络／整流线性单元；ReLU=max(0,z)。 | Apply a rectified linear unit after convolution. |
| SGD | stochastic gradient descent | 随机梯度下降；stochastic=随机，descent=下降。 | Perform one stochastic gradient descent update. |
| BN / LN / IN / GN | batch / layer / instance / group normalization | 批／层／实例／组归一化；重点记统计量在哪些轴计算。 | Which normalization method depends on batch statistics? |
| LSH | locality-sensitive hashing | 局部敏感哈希；相近数据更容易碰撞。 | Use locality-sensitive hashing to generate candidate pairs. |
| ROC / PR | receiver operating characteristic / precision-recall | ROC名字较生僻，认缩写与坐标轴即可；PR就是查准率—召回率。 | Plot the receiver operating characteristic curve. |
| AUC / AUROC / AUPRC | area under the curve / ROC / PR curve | 曲线下面积；后两个指定是哪种曲线。 | Compute the area under the precision-recall curve. |
| IoU / mIoU | intersection over union / mean IoU | 交并比／各类别交并比的均值。 | Calculate the mean intersection over union. |
| SSE | sum of squared errors | 平方误差和；不要误看成距离和。 | Minimize the sum of squared errors. |
| BFR | Bradley–Fayyad–Reina | 三位作者姓氏命名，重点记大数据、摘要、高斯轴对齐。 | BFR maintains N, SUM, and SUMSQ. |
| CURE | clustering using representatives | 用代表点聚类；多代表点再向中心收缩。 | Clustering Using REpresentatives handles complex shapes. |
| SVD | singular value decomposition | 奇异值分解；decomposition=分解。 | Compute the singular value decomposition of A. |
| CUR | C: columns; R: rows; U: linking matrix | 名字来自三个矩阵；C取列、R取行，中间U连接，不是SVD的U。 | Approximate A using a CUR decomposition. |
| DS / CS / RS | discard / compression / retained set | BFR三类集合；不要按discard字面理解成点不参与结果。 | Update the discard set summary. |
| SUM / SUMSQ | coordinate sums / sums of squared coordinates | 每维坐标和／坐标平方和；SUMSQ不等于SUM的平方。 | Merge the SUM and SUMSQ vectors by addition. |

## 整句读题练习


1. **Return companies that have at least one product manufactured in both the US and China.**

中文：返回至少有一款产品同时在美中生产的公司。

读题线索：注意 both 修饰的是 product 还是 company；这句话要求同一产品两地出现，不能只证明公司两地有不同产品。先按题目schema明确产品key。


2. **Return companies that manufacture at least one product in the US and at least one product in China.**

中文：返回在美国和中国各至少生产一款产品的公司。

读题线索：这句话按同一company key分别检查两个EXISTS，不要求两地是同一产品。


3. **Compute the probability that two documents with similarity 0.8 are missed by LSH.**

中文：相似度0.8的文档被LSH漏掉的概率。

读题线索：missed=FN，不是candidate。若b20,r5：先算(1-.8^5)^20≈.000356。


4. **A pair becomes a candidate if all rows agree in at least one band.**

中文：至少一带里所有行都相同即可成候选。

读题线索：all rows=AND，at least one band=OR，写1-(1-p^r)^b。


5. **Increase the classification threshold while keeping the scores fixed. What happens to recall?**

中文：固定分数，调高分类阈值，recall如何变化？

读题线索：阈值高更难判正，TP不增而真实正类总数不变→recall不增。


6. **Compute the number of trainable parameters, including biases.**

中文：算可训练参数，包含偏置。

读题线索：including biases要求加每输出通道的bias；Conv2D:(K_h K_w C_in+1)C_out。


7. **Perform one iteration of Lloyd’s algorithm using the given initial centroids.**

中文：用给定初中心执行Lloyd一轮。

读题线索：one iteration通常是统一分配一次，再统一更新一次；不是一直算到收敛。


8. **Shrink the representatives by 20% toward the centroid.**

中文：代表点向中心收缩20%。

读题线索：r_new=.8r+.2μ；不是把点坐标乘.2，也不是留下距中心20%。


9. **Find the smallest k for which the retained energy is at least 90%.**

中文：找保留能量至少90%的最小k。

读题线索：先将σ降序，再累加σ²比例；满足>=.9就停。


10. **Compute the reconstruction error of the best rank-k approximation in the Frobenius norm.**

中文：算最优rank-k近似的F范数重构误差。

读题线索：error用√Σ_(i>k)σ_i²；若问squared error就不根号。


## 先答再看：12道术语自测


**1. Which English word means “只挑列，不筛行”?**

<details><summary>查看答案</summary>

Projection. Selection filters rows.

</details>


**2. “At most 5” should use which comparison?**

<details><summary>查看答案</summary>

<=5, including equality.

</details>


**3. “All products satisfy P” is equivalent to what counterexample condition?**

<details><summary>查看答案</summary>

There does not exist a product that violates P. The empty product set satisfies it.

</details>


**4. Are candidate pairs guaranteed to be truly similar?**

<details><summary>查看答案</summary>

No. They require an exact similarity check; some are false positives.

</details>


**5. Actual positives are fixed. Which denominator belongs to recall?**

<details><summary>查看答案</summary>

TP+FN, all actual positives. Precision instead uses TP+FP.

</details>


**6. What is the distinction between centroid and clustroid?**

<details><summary>查看答案</summary>

Centroid is a mean and may be artificial; clustroid is an existing data point.

</details>


**7. A^T A has eigenvalues 9 and 4. What are the singular values of A?**

<details><summary>查看答案</summary>

3 and 2, not 9 and 4.

</details>


**8. Singular values are 4,3,1. What fraction of energy does rank2 retain?**

<details><summary>查看答案</summary>

(16+9)/(16+9+1)=25/26≈96.15%.

</details>


**9. What does “sampling with replacement” allow?**

<details><summary>查看答案</summary>

The same row or column can be sampled repeatedly.

</details>


**10. What does “translation equivariance” mean?**

<details><summary>查看答案</summary>

Translating the input produces a corresponding translation of the output, rather than an unchanged output.

</details>


**11. If CURE representatives shrink 20% toward μ, write the update.**

<details><summary>查看答案</summary>

r_new=0.8r+0.2μ.

</details>


**12. Why is “missed by LSH” different from “not truly similar”?**

<details><summary>查看答案</summary>

Missed means a truly qualifying pair failed to become a candidate: a false negative. Dissimilar candidates are false positives.

</details>


## 复习来源

SQL:L2；Similarity Search:L3/L4；ML/CNN/metrics:L5；Clustering:L6；SVD/CUR:L7。对应双面英文稿第01–23区。数学与课件勘误沿用已有校对说明。
