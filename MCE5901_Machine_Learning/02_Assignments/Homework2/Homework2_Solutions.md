# MCE5901 Homework 2

## Problem 1. Decision boundaries

### (a) Logistic regression

Put $\eta=\beta_0+\beta_1x_1+\beta_2x_2$. The boundary for the 0.5 threshold satisfies

$$\frac{e^\eta}{1+e^\eta}=\frac12
\iff 2e^\eta=1+e^\eta
\iff e^\eta=1
\iff\eta=0.$$

Therefore the boundary is the line $\beta_1x_1+\beta_2x_2+\beta_0=0$, and one choice is

$$c_0=\beta_0,\qquad c_1=\beta_1,\qquad c_2=\beta_2.$$

The predicted class is 1 when $\eta>0$ and 0 when $\eta<0$. Any common nonzero multiple of the three coefficients describes the same boundary. A nondegenerate line requires $(\beta_1,\beta_2)\ne(0,0)$.

### (b) Linear discriminant analysis

Assume both class priors are positive and the two Gaussian classes share a positive-definite covariance matrix $\Sigma$. By Bayes' rule,

$$\log\frac{P(Y=1\mid x)}{P(Y=0\mid x)}
=\log\frac{\pi_1}{\pi_0}
-\frac12\left[(x-\mu_1)^T\Sigma^{-1}(x-\mu_1)
-(x-\mu_0)^T\Sigma^{-1}(x-\mu_0)\right].$$

The two $x^T\Sigma^{-1}x$ terms cancel, leaving

$$\log\frac{P(Y=1\mid x)}{P(Y=0\mid x)}
=(\mu_1-\mu_0)^T\Sigma^{-1}x
-\frac12\left(\mu_1^T\Sigma^{-1}\mu_1-\mu_0^T\Sigma^{-1}\mu_0\right)
+\log\frac{\pi_1}{\pi_0}.$$

At posterior probability 0.5, the log odds are zero. Let $w=\Sigma^{-1}(\mu_1-\mu_0)$. Then

$$c_1=w_1,\quad c_2=w_2,\quad
c_0=\log\frac{\pi_1}{\pi_0}-\frac12\left(\mu_1^T\Sigma^{-1}\mu_1-\mu_0^T\Sigma^{-1}\mu_0\right).$$

Hence $c_1x_1+c_2x_2+c_0=0$ is linear. The common covariance is what makes the quadratic terms cancel. If the two means coincide, the posterior is constant in $x$, so there is no ordinary separating line.

## Problem 2. Polynomial and ridge regression

### Data and linear model

I use horsepower to predict mpg. There are **392 observations**, and none are removed by the missing-value check. The fitted line is

$$\widehat{\mathrm{mpg}}=39.935861-0.157845\,\mathrm{horsepower}.$$

The training MSE is **23.9437** and training $R^2$ is **0.6059**. Within this model, an increase of one horsepower is associated with about 0.158 lower predicted mpg. The scatter plot shows some curvature, which a straight line cannot capture.

![Linear fit](figures/p2_linear.png)

### Polynomial degree

I compare degrees 1 to 8 using the template's unshuffled 10-fold CV. For each fold, I first standardize horsepower using that fold's training observations, then expand it into polynomial terms. This improves numerical conditioning; for unregularized least squares with an intercept, an affine change of the predictor does not change the polynomial function class. MSE is reported in squared mpg units.

| Degree | Mean 10-fold CV MSE |
| --- | --- |
| 1 | 27.4399 |
| 2 | 21.2358 |
| 3 | 21.3366 |
| 4 | 21.3539 |
| 5 | 20.9056 |
| 6 | 20.7805 |
| 7 | 20.6414 |
| 8 | 20.9378 |

Degree **7** has the smallest mean CV MSE, **20.6414**. I refit that degree on all 392 observations; its training MSE is **18.0782**. Degree 2 already reduces CV MSE to 21.2358, so most of the gain over the line comes from introducing curvature. The higher-degree differences are small compared with the variation between folds.

![Selected polynomial fit](figures/p2_polynomial.png)

### Ridge regression

The text asks for degree 20 although the starter code sets `d = 15`. I use **20**. I put `PolynomialFeatures(include_bias=False)`, `StandardScaler`, and `Ridge(solver="svd")` inside a pipeline. This avoids fitting the scaler on validation observations and avoids a redundant constant column. The intercept is fitted separately.

Here $\lambda$ is sklearn's `alpha`, corresponding to the objective

$$\sum_i(y_i-b_0-\phi(x_i)^Tb)^2+\lambda\lVert b\rVert_2^2,$$

where $\phi$ contains the standardized polynomial columns. I use the supplied candidate grid and unshuffled 5-fold CV.

| Lambda | Mean 5-fold CV MSE |
| --- | --- |
| 0 | 40.5912 |
| 1e-06 | 23.6629 |
| 0.001 | 24.0008 |
| 0.01 | 24.1434 |
| 0.1 | 24.2274 |
| 1 | 24.4925 |
| 10 | 26.2190 |

The selected value is **$\lambda=10^{-6}$**, with mean CV MSE **23.6629**. The refitted training MSE is **18.0399**. The unpenalized degree-20 model has CV MSE 40.5912, so even a small penalty helps here. The effect of a penalty depends on the feature scaling. Since degree selection uses 10 folds and ridge tuning uses 5, these scores do not give a direct comparison between the two model families.

![Ridge fit](figures/p2_ridge.png)

## Problem 3. Automatic modulation classification

### Setup and overall performance

I reconstruct all **2,000 blocks** from the 2,048,000 sample rows. Each block has sample indices 0 through 1,023, one label and one SNR. There are 500 blocks per class. I keep the starter's 14 features: amplitude statistics, phase-difference statistics, and moments/cumulants after DC removal and power normalization.

The stratified split uses `test_size=0.25` and `random_state=42`, giving **1,500 training blocks** and **500 test blocks**. Each class has 125 test blocks. No block occurs in both sets. Only the 14 extracted features are inputs; block ID, sample time, label, and SNR are excluded.

I fit `StandardScaler()` followed by `LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")` on the training data only. The test accuracy is

$$\mathrm{accuracy}=\frac{363}{500}=0.726=72.6\%.$$

| Class | Precision | Recall | F1 | Test blocks |
| --- | --- | --- | --- | --- |
| BPSK | 0.8269 | 0.6880 | 0.7511 | 125 |
| QPSK | 0.9697 | 0.7680 | 0.8571 | 125 |
| 16-QAM | 0.5839 | 0.6960 | 0.6350 | 125 |
| 64-QAM | 0.6351 | 0.7520 | 0.6886 | 125 |

The macro F1 score is **0.7330**. In the confusion matrix, rows are true labels and columns are predicted labels. The biggest confused pair is 16-QAM/64-QAM: 32 blocks go from 16-QAM to 64-QAM, and 25 go the other way. Their multiple amplitude levels can give similar noisy summary statistics. QPSK has the highest recall, 0.768. BPSK is also sometimes confused with QAM, so the two QAM classes do not account for all errors.

![Confusion matrix](figures/p3_confusion_matrix.png)

### SNR intervals

I reuse the predictions from the same trained classifier. All intervals are left-closed and right-open except the last interval, which includes 25 dB. No intervals are empty in this split.

| SNR (dB) | Test blocks | Correct | Accuracy |
| --- | --- | --- | --- |
| [-5, 0) | 76 | 25 | 32.89% |
| [0, 5) | 75 | 29 | 38.67% |
| [5, 10) | 86 | 68 | 79.07% |
| [10, 15) | 75 | 63 | 84.00% |
| [15, 20) | 108 | 102 | 94.44% |
| [20, 25] | 80 | 76 | 95.00% |

![Accuracy by SNR](figures/p3_snr_accuracy.png)

In this split, accuracy increases from **32.89%** below 0 dB to **95.00%** at 20-25 dB. Noise makes the low-SNR amplitude and phase summaries less reliable. Above 15 dB the measured accuracy is around 94-95%. The bin sizes differ, so a small difference between two high-SNR bins should not be overinterpreted. As a check, the interval counts sum to 500 and the correct counts sum to 363, matching the overall result.

## Problem 4. Optional: LDA

### (a) Maximum likelihood estimates

Write $n_k=\sum_i I(y_i=k)$ and $S=\sum_i(x_i-\mu_{y_i})^2$. Assuming $n_0,n_1>0$ and a positive fitted residual sum of squares, the log likelihood is

$$\ell=n_1\log\pi+n_0\log(1-\pi)-\frac n2\log(2\pi)-n\log\sigma-\frac{1}{2\sigma^2}\sum_i(x_i-\mu_{y_i})^2.$$

Differentiating with respect to the class prior gives

$$\frac{\partial\ell}{\partial\pi}=\frac{n_1}{\pi}-\frac{n_0}{1-\pi}=0
\quad\Longrightarrow\quad \widehat\pi=\frac{n_1}{n}.$$

For each class mean,

$$\frac{\partial\ell}{\partial\mu_k}=\frac{1}{\sigma^2}\sum_i I(y_i=k)(x_i-\mu_k)=0
\quad\Longrightarrow\quad\widehat\mu_k=\frac{\sum_i I(y_i=k)x_i}{\sum_i I(y_i=k)},\quad k=0,1.$$

Put $v=\sigma^2$. After substituting the fitted means,

$$\frac{\partial\ell}{\partial v}=-\frac{n}{2v}+\frac{\widehat S}{2v^2}=0
\quad\Longrightarrow\quad\widehat\sigma^2=\frac1n\sum_i(x_i-\widehat\mu_{y_i})^2,\qquad
\widehat\sigma=\sqrt{\widehat\sigma^2}.$$

The prior term is concave in $\pi$ and the mean terms are negative quadratics. For fixed fitted means, the derivative in $v$ changes from positive to negative at $\widehat S/n$, so these estimates maximize the likelihood. The denominator is $n$, not $n-2$, because this is an MLE rather than an unbiased variance estimator. If a class is absent its mean is not identifiable; if $\widehat S=0$, no positive-variance finite maximum exists.

### (b) Logistic form

Let $f_k(x)$ be the class-$k$ Gaussian density. Bayes' rule gives

$$P(Y=1\mid x)=\frac{\pi f_1(x)}{\pi f_1(x)+(1-\pi)f_0(x)}
=\frac{1}{1+\frac{1-\pi}{\pi}\frac{f_0(x)}{f_1(x)}}.$$

The log of the ratio in the denominator is

$$\log\left(\frac{1-\pi}{\pi}\frac{f_0(x)}{f_1(x)}\right)
=\log\frac{1-\pi}{\pi}+\frac{(x-\mu_1)^2-(x-\mu_0)^2}{2\sigma^2}
=\beta_0+\beta_1x.$$

Thus the requested coefficients are

$$\boxed{\beta_0=\log\frac{1-\pi}{\pi}+\frac{\mu_1^2-\mu_0^2}{2\sigma^2}},\qquad
\boxed{\beta_1=\frac{\mu_0-\mu_1}{\sigma^2}}.$$

These signs follow the question's convention $1/[1+\exp(\beta_0+\beta_1x)]$. The usual logistic form with a minus sign in the exponent uses the negatives of these two coefficients.
