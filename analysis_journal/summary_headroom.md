# Headroom, power and a target the ratings follow

Run after tools/analyze_journal.py: it reads the frozen settings (lambda, q) from --out and refits the frozen link on the same development
years. Nothing here is tuned on the test years.

A null result invites three questions, answered here for the turbine-level bands of the next-year full-output share:
H1/H2  Was there anything to find, and would the test have found it? A synthetic irrelevant share keeps the real exact-Shapley values of
       each window but re-orders them across that window's wordings by a score w * rank(error) + (1 - w) * rank(noise), where "error" is the
       wording's own absolute error against the truth. The gate (Definition 2, frozen q) then has the same threshold and the same values of U
       as the real explainer (the at-least-one rule can admit slightly more wordings; the kept shares are reported), the widening (frozen
       lambda) the same values of U, and only the information in U changes: w = 0 carries none, w = 1 orders U by the true error (an oracle,
       the headroom of the budget; one deterministic test). Each setting is compared with its control (matched random removal, width-matched
       widening) by the same Wilcoxon test on per-turbine means as in the main analysis. The detection rate is the share of noise draws in
       which the explanation-aware band is better (per-turbine direction, rank-biserial < 0) with p < 0.05 (two-sided, unadjusted) and with
       p < 0.01 (the first step of a Holm adjustment over five explainers). It is conditional on the observed test turbines and years: only the
       flag is random. Its Monte Carlo error is at most 3.5 points with 200 draws. With six turbines the smallest Wilcoxon p is 0.031, so
       Kelmarsh cannot reach p < 0.01.
       The real explainers are placed on the same scales: the Spearman correlation between U and the wording error over all wordings of a
       window (pooled; the scale of widening, whose control spreads width over the window) and within each turbine-year (the scale of the gate,
       whose control is matched per turbine), each averaged over the windows or turbine-years.
H3     A target the ratings do follow: the current year's full-output share (within-year Spearman 0.41 / 0.24 / 0.22). The link is refitted
       on the development years for this target, lambda and q are re-tuned there exactly as in the main analysis, and the same controls are
       used (analyze_journal.rq2b_bands, outputs in <out>/nowcast/).


## H1-H2: headroom and power of the explanation-aware bands (next-year full-output share, turbine level)
Synthetic U = the real exact-Shapley values of each window re-ordered by w x rank(wording error) + (1 - w) x rank(noise); same threshold and values of U as the real explainer. Gate at q = (0.9, 0.7) against matched random removal; widening at lambda = 4 against width-matched widening. 200 (gate) and 200 (widening) noise draws per w; w = 1 is the oracle (one test). Detection = share of draws in which the explanation-aware band is better (rank-biserial < 0) with Wilcoxon p < 0.05 or < 0.01 on per-turbine means; conditional on the observed test data.

| subset   | use      |   setting |    w |   draws |   Spearman of U with the wording error |   Spearman within turbine-years |     kept |   mean relative difference |   detected at p < 0.05 |   detected at p < 0.01 |
|:---------|:---------|----------:|-----:|--------:|---------------------------------------:|--------------------------------:|---------:|---------------------------:|-----------------------:|-----------------------:|
| HoT test | gate     |       0.9 | 0    |     200 |                                 0.0065 |                          0.0046 |   0.889  |                    -0.0002 |                  0.045 |                  0.015 |
| Kelmarsh | gate     |       0.9 | 0    |     200 |                                 0.0063 |                          0.0135 |   0.8889 |                    -0.0005 |                  0.025 |                  0     |
| HoT test | gate     |       0.9 | 0.25 |     200 |                                 0.2904 |                          0.1009 |   0.8896 |                    -0.0076 |                  0.27  |                  0.09  |
| Kelmarsh | gate     |       0.9 | 0.25 |     200 |                                 0.2769 |                          0.1024 |   0.8889 |                    -0.0043 |                  0.025 |                  0     |
| HoT test | gate     |       0.9 | 0.5  |     200 |                                 0.6964 |                          0.2917 |   0.8913 |                    -0.0132 |                  0.63  |                  0.305 |
| Kelmarsh | gate     |       0.9 | 0.5  |     200 |                                 0.6897 |                          0.3317 |   0.8889 |                    -0.0106 |                  0.07  |                  0     |
| HoT test | gate     |       0.9 | 0.75 |     200 |                                 0.9515 |                          0.5724 |   0.8959 |                    -0.0168 |                  0.72  |                  0.39  |
| Kelmarsh | gate     |       0.9 | 0.75 |     200 |                                 0.9509 |                          0.6733 |   0.8889 |                    -0.0194 |                  0.38  |                  0     |
| HoT test | gate     |       0.9 | 1    |       1 |                                 1      |                          1      |   0.9087 |                    -0.0271 |                  1     |                  1     |
| Kelmarsh | gate     |       0.9 | 1    |       1 |                                 1      |                          1      |   0.8889 |                    -0.0321 |                  1     |                  0     |
| HoT test | gate     |       0.7 | 0    |     200 |                                 0.0032 |                          0.004  |   0.7066 |                    -0.0001 |                  0.02  |                  0.005 |
| Kelmarsh | gate     |       0.7 | 0    |     200 |                                 0.0031 |                          0.0184 |   0.6747 |                    -0.0015 |                  0.01  |                  0     |
| HoT test | gate     |       0.7 | 0.25 |     200 |                                 0.2861 |                          0.0887 |   0.7076 |                    -0.0086 |                  0.11  |                  0.05  |
| Kelmarsh | gate     |       0.7 | 0.25 |     200 |                                 0.2644 |                          0.0941 |   0.6763 |                    -0.0087 |                  0.09  |                  0     |
| HoT test | gate     |       0.7 | 0.5  |     200 |                                 0.6964 |                          0.2879 |   0.722  |                    -0.0291 |                  0.705 |                  0.425 |
| Kelmarsh | gate     |       0.7 | 0.5  |     200 |                                 0.6896 |                          0.3243 |   0.689  |                    -0.0255 |                  0.205 |                  0     |
| HoT test | gate     |       0.7 | 0.75 |     200 |                                 0.951  |                          0.567  |   0.7498 |                    -0.0473 |                  0.995 |                  0.945 |
| Kelmarsh | gate     |       0.7 | 0.75 |     200 |                                 0.9507 |                          0.6701 |   0.7126 |                    -0.0529 |                  0.755 |                  0     |
| HoT test | gate     |       0.7 | 1    |       1 |                                 1      |                          1      |   0.7579 |                    -0.071  |                  1     |                  1     |
| Kelmarsh | gate     |       0.7 | 1    |       1 |                                 1      |                          1      |   0.7143 |                    -0.0719 |                  1     |                  0     |
| HoT test | widening |       4   | 0    |     200 |                                 0.0013 |                          0.0034 | nan      |                     0.0004 |                  0     |                  0     |
| Kelmarsh | widening |       4   | 0    |     200 |                                 0.0006 |                          0.0024 | nan      |                    -0.0011 |                  0.015 |                  0     |
| HoT test | widening |       4   | 0.25 |     200 |                                 0.2868 |                          0.0982 | nan      |                    -0.0022 |                  0.04  |                  0.005 |
| Kelmarsh | widening |       4   | 0.25 |     200 |                                 0.255  |                          0.0905 | nan      |                    -0.003  |                  0.04  |                  0     |
| HoT test | widening |       4   | 0.5  |     200 |                                 0.6938 |                          0.2844 | nan      |                    -0.0054 |                  0.235 |                  0.06  |
| Kelmarsh | widening |       4   | 0.5  |     200 |                                 0.6923 |                          0.3328 | nan      |                    -0.0054 |                  0.095 |                  0     |
| HoT test | widening |       4   | 0.75 |     200 |                                 0.9513 |                          0.5746 | nan      |                    -0.0065 |                  0.395 |                  0.04  |
| Kelmarsh | widening |       4   | 0.75 |     200 |                                 0.9517 |                          0.6822 | nan      |                    -0.0062 |                  0.02  |                  0     |
| HoT test | widening |       4   | 1    |       1 |                                 1      |                          1      | nan      |                    -0.0066 |                  1     |                  0     |
| Kelmarsh | widening |       4   | 1    |       1 |                                 1      |                          1      | nan      |                    -0.0059 |                  0     |                  0     |

### The oracle (w = 1): headroom of the budget
| subset   | use      |   setting |     kept |   difference |   relative |   relative CI low |   relative CI high |      p |   rank-biserial |   turbines tested |
|:---------|:---------|----------:|---------:|-------------:|-----------:|------------------:|-------------------:|-------:|----------------:|------------------:|
| HoT test | gate     |       0.9 |   0.9087 |      -0.0017 |    -0.0271 |           -0.0445 |            -0.0126 | 0.0005 |         -1      |                12 |
| Kelmarsh | gate     |       0.9 |   0.8889 |      -0.0023 |    -0.0321 |           -0.049  |            -0.017  | 0.0312 |         -1      |                 6 |
| HoT test | gate     |       0.7 |   0.7579 |      -0.0045 |    -0.071  |           -0.0984 |            -0.0445 | 0      |         -1      |                17 |
| Kelmarsh | gate     |       0.7 |   0.7143 |      -0.0053 |    -0.0719 |           -0.107  |            -0.0415 | 0.0312 |         -1      |                 6 |
| HoT test | widening |       4   | nan      |      -0.0004 |    -0.0066 |           -0.0122 |            -0.0011 | 0.0384 |         -0.5152 |                21 |
| Kelmarsh | widening |       4   | nan      |      -0.0004 |    -0.0059 |           -0.0107 |            -0.0009 | 0.1562 |         -0.7143 |                 6 |

### How informative were the real explainers? Within-window Spearman correlation of U with the wording error
| subset   | explainer              |   Spearman of U with the wording error |   Spearman within turbine-years |   kept by its gate |
|:---------|:-----------------------|---------------------------------------:|--------------------------------:|-------------------:|
| HoT test | Shapley, exact         |                                -0.1608 |                         -0.1726 |             0.8889 |
| Kelmarsh | Shapley, exact         |                                 0.1676 |                          0.2381 |             0.8889 |
| HoT test | KernelSHAP, 32 samples |                                -0.1317 |                         -0.256  |             0.8889 |
| Kelmarsh | KernelSHAP, 32 samples |                                 0.1204 |                          0.25   |             0.8889 |
| HoT test | Saliency               |                                 0.0327 |                         -0.0357 |             0.8889 |
| Kelmarsh | Saliency               |                                 0.0022 |                         -0.1071 |             0.8889 |
| HoT test | Input x gradient       |                                 0.0303 |                         -0.0476 |             0.8889 |
| Kelmarsh | Input x gradient       |                                 0.0388 |                         -0.0476 |             0.8889 |
| HoT test | Attention              |                                 0.0205 |                         -0.1012 |             0.8889 |
| Kelmarsh | Attention              |                                -0.1266 |                         -0.1548 |             0.8889 |
| HoT test | Self-rationale         |                               nan      |                        nan      |             1      |
| Kelmarsh | Self-rationale         |                               nan      |                        nan      |             1      |

## H3: a target the ratings follow (the current year's full-output share, turbine level)
Link refitted on the development years for this target: b = 6.473. lambda and q re-tuned on the development years (nowcast/rq2b_frozen_settings.csv).

| subset   | est             | explainer              |   score |   width |   hit_rate |   abs_err |     kept |   n |
|:---------|:----------------|:-----------------------|--------:|--------:|-----------:|----------:|---------:|----:|
| HoT test | crisp           | nan                    |  0.0788 |  0      |     0      |    0.0197 | nan      |  84 |
| HoT test | it2_const       | Attention              |  0.0823 |  0.0578 |     0.869  |    0.0198 | nan      |  84 |
| HoT test | it2_const       | Input x gradient       |  0.0878 |  0.0654 |     0.8929 |    0.0198 | nan      |  84 |
| HoT test | it2_const       | KernelSHAP, 32 samples |  0.0819 |  0.0572 |     0.8571 |    0.0198 | nan      |  84 |
| HoT test | it2_const       | Shapley, exact         |  0.0823 |  0.058  |     0.8571 |    0.0198 | nan      |  84 |
| HoT test | it2_const       | Saliency               |  0.0817 |  0.0569 |     0.8571 |    0.0198 | nan      |  84 |
| HoT test | it2_const       | Self-rationale         |  0.0762 |  0.0484 |     0.7976 |    0.0198 | nan      |  84 |
| HoT test | it2_plain       | nan                    |  0.0762 |  0.0484 |     0.7976 |    0.0198 | nan      |  84 |
| HoT test | it2_screen      | Attention              |  0.0744 |  0.0459 |     0.7381 |    0.0193 |   0.7937 |  84 |
| HoT test | it2_screen      | Input x gradient       |  0.0749 |  0.0468 |     0.7976 |    0.0197 |   0.8889 |  84 |
| HoT test | it2_screen      | KernelSHAP, 32 samples |  0.0792 |  0.044  |     0.6786 |    0.0209 |   0.7063 |  84 |
| HoT test | it2_screen      | Shapley, exact         |  0.0759 |  0.0456 |     0.6667 |    0.0209 |   0.7976 |  84 |
| HoT test | it2_screen      | Saliency               |  0.0752 |  0.0468 |     0.7857 |    0.0201 |   0.8889 |  84 |
| HoT test | it2_screen      | Self-rationale         |  0.0762 |  0.0484 |     0.7976 |    0.0198 |   1      |  84 |
| HoT test | it2_screen_rand | Attention              |  0.0758 |  0.0447 |     0.7341 |    0.02   |   0.7937 |  84 |
| HoT test | it2_screen_rand | Input x gradient       |  0.0756 |  0.0466 |     0.7738 |    0.0199 |   0.8889 |  84 |
| HoT test | it2_screen_rand | KernelSHAP, 32 samples |  0.0758 |  0.0426 |     0.7024 |    0.0202 |   0.7063 |  84 |
| HoT test | it2_screen_rand | Shapley, exact         |  0.0751 |  0.0449 |     0.7222 |    0.02   |   0.7976 |  84 |
| HoT test | it2_screen_rand | Saliency               |  0.0761 |  0.0468 |     0.7817 |    0.02   |   0.8889 |  84 |
| HoT test | it2_screen_rand | Self-rationale         |  0.0762 |  0.0484 |     0.7976 |    0.0198 |   1      |  84 |
| HoT test | it2_xai         | Attention              |  0.0831 |  0.0578 |     0.8571 |    0.0199 | nan      |  84 |
| HoT test | it2_xai         | Input x gradient       |  0.0891 |  0.0654 |     0.881  |    0.0199 | nan      |  84 |
| HoT test | it2_xai         | KernelSHAP, 32 samples |  0.0812 |  0.0572 |     0.8452 |    0.0199 | nan      |  84 |
| HoT test | it2_xai         | Shapley, exact         |  0.0826 |  0.058  |     0.8571 |    0.0197 | nan      |  84 |
| HoT test | it2_xai         | Saliency               |  0.0823 |  0.0569 |     0.8571 |    0.0199 | nan      |  84 |
| HoT test | it2_xai         | Self-rationale         |  0.0762 |  0.0484 |     0.7976 |    0.0198 | nan      |  84 |
| HoT test | prob_mc         | nan                    |  0.0687 |  0.0185 |     0.4167 |    0.0202 | nan      |  84 |
| HoT test | t1              | nan                    |  0.0696 |  0.0328 |     0.631  |    0.0198 | nan      |  84 |
| Kelmarsh | crisp           | nan                    |  0.072  |  0      |     0      |    0.018  | nan      |  42 |
| Kelmarsh | it2_const       | Attention              |  0.0665 |  0.052  |     0.9048 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_const       | Input x gradient       |  0.0708 |  0.0575 |     0.9286 |    0.0178 | nan      |  42 |
| Kelmarsh | it2_const       | KernelSHAP, 32 samples |  0.0663 |  0.0521 |     0.9286 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_const       | Shapley, exact         |  0.068  |  0.054  |     0.9524 |    0.0178 | nan      |  42 |
| Kelmarsh | it2_const       | Saliency               |  0.0659 |  0.0512 |     0.881  |    0.0179 | nan      |  42 |
| Kelmarsh | it2_const       | Self-rationale         |  0.0638 |  0.0451 |     0.8095 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_plain       | nan                    |  0.0638 |  0.0451 |     0.8095 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_screen      | Attention              |  0.0618 |  0.0423 |     0.7381 |    0.0177 |   0.7778 |  42 |
| Kelmarsh | it2_screen      | Input x gradient       |  0.0681 |  0.0414 |     0.7857 |    0.0185 |   0.8889 |  42 |
| Kelmarsh | it2_screen      | KernelSHAP, 32 samples |  0.0604 |  0.0408 |     0.7857 |    0.0157 |   0.6746 |  42 |
| Kelmarsh | it2_screen      | Shapley, exact         |  0.0611 |  0.0418 |     0.7619 |    0.017  |   0.7778 |  42 |
| Kelmarsh | it2_screen      | Saliency               |  0.0631 |  0.0444 |     0.8095 |    0.0174 |   0.8889 |  42 |
| Kelmarsh | it2_screen      | Self-rationale         |  0.0638 |  0.0451 |     0.8095 |    0.0179 |   1      |  42 |
| Kelmarsh | it2_screen_rand | Attention              |  0.0628 |  0.0413 |     0.7778 |    0.0179 |   0.7778 |  42 |
| Kelmarsh | it2_screen_rand | Input x gradient       |  0.0642 |  0.0425 |     0.7937 |    0.0181 |   0.8889 |  42 |
| Kelmarsh | it2_screen_rand | KernelSHAP, 32 samples |  0.0628 |  0.0388 |     0.7222 |    0.018  |   0.6746 |  42 |
| Kelmarsh | it2_screen_rand | Shapley, exact         |  0.0633 |  0.0406 |     0.754  |    0.018  |   0.7778 |  42 |
| Kelmarsh | it2_screen_rand | Saliency               |  0.0634 |  0.0434 |     0.7937 |    0.0177 |   0.8889 |  42 |
| Kelmarsh | it2_screen_rand | Self-rationale         |  0.0638 |  0.0451 |     0.8095 |    0.0179 |   1      |  42 |
| Kelmarsh | it2_xai         | Attention              |  0.0671 |  0.052  |     0.9048 |    0.018  | nan      |  42 |
| Kelmarsh | it2_xai         | Input x gradient       |  0.0691 |  0.0575 |     0.9048 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_xai         | KernelSHAP, 32 samples |  0.066  |  0.0521 |     0.9286 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_xai         | Shapley, exact         |  0.0682 |  0.054  |     0.881  |    0.018  | nan      |  42 |
| Kelmarsh | it2_xai         | Saliency               |  0.0655 |  0.0512 |     0.881  |    0.0179 | nan      |  42 |
| Kelmarsh | it2_xai         | Self-rationale         |  0.0638 |  0.0451 |     0.8095 |    0.0179 | nan      |  42 |
| Kelmarsh | prob_mc         | nan                    |  0.0612 |  0.018  |     0.5476 |    0.0166 | nan      |  42 |
| Kelmarsh | t1              | nan                    |  0.0604 |  0.0295 |     0.7381 |    0.0176 | nan      |  42 |

### Explanation-aware against its control
| subset   | comparison                       | explainer              |   difference |   relative |   CI low |   CI high |   relative CI low |   relative CI high |        p |   rank-biserial |   n |   turbines tested |   units differing |   Holm p |
|:---------|:---------------------------------|:-----------------------|-------------:|-----------:|---------:|----------:|------------------:|-------------------:|---------:|----------------:|----:|------------------:|------------------:|---------:|
| HoT test | it2_xai minus it2_const          | Shapley, exact         |       0.0003 |     0.0033 |  -0.0009 |    0.0013 |           -0.011  |             0.0158 |   0.3926 |          0.2208 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | KernelSHAP, 32 samples |      -0.0007 |    -0.0083 |  -0.002  |    0.0005 |           -0.0244 |             0.0056 |   0.4733 |         -0.1861 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Saliency               |       0.0006 |     0.0068 |  -0      |    0.0012 |           -0.0002 |             0.015  |   0.046  |          0.4978 |  84 |                21 |                84 |   0.23   |
| HoT test | it2_xai minus it2_const          | Input x gradient       |       0.0013 |     0.0147 |  -0.0007 |    0.0033 |           -0.0076 |             0.0381 |   0.3554 |          0.2381 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Attention              |       0.0008 |     0.0097 |  -0.0003 |    0.002  |           -0.0039 |             0.0246 |   0.3038 |          0.2641 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Self-rationale         |      -0      |    -0      |  -0      |   -0      |           -0      |            -0      | nan      |        nan      |  84 |                 0 |                 0 | nan      |
| HoT test | it2_screen minus it2_screen_rand | Shapley, exact         |       0.0008 |     0.0112 |  -0.0012 |    0.0026 |           -0.0159 |             0.0347 |   0.1564 |          0.3789 |  84 |                19 |                43 |   0.6256 |
| HoT test | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |       0.0033 |     0.0441 |   0.0004 |    0.0071 |            0.0057 |             0.0936 |   0.0637 |          0.4762 |  84 |                20 |                57 |   0.3186 |
| HoT test | it2_screen minus it2_screen_rand | Saliency               |      -0.0009 |    -0.0122 |  -0.0025 |    0.0003 |           -0.0323 |             0.0036 |   0.3755 |         -0.2647 |  84 |                16 |                26 |   0.9354 |
| HoT test | it2_screen minus it2_screen_rand | Input x gradient       |      -0.0007 |    -0.009  |  -0.0025 |    0.001  |           -0.0329 |             0.0133 |   0.7119 |         -0.1111 |  84 |                17 |                27 |   0.9354 |
| HoT test | it2_screen minus it2_screen_rand | Attention              |      -0.0014 |    -0.0189 |  -0.0036 |    0.0006 |           -0.0469 |             0.0077 |   0.3118 |         -0.2667 |  84 |                20 |                52 |   0.9354 |
| HoT test | it2_screen minus it2_screen_rand | Self-rationale         |       0      |     0      |   0      |    0      |            0      |             0      | nan      |        nan      |  84 |                 0 |                 0 | nan      |
| Kelmarsh | it2_xai minus it2_const          | Shapley, exact         |       0.0002 |     0.0036 |  -0.0015 |    0.0019 |           -0.0214 |             0.0286 |   0.8438 |          0.1429 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | KernelSHAP, 32 samples |      -0.0002 |    -0.0036 |  -0.0014 |    0.0012 |           -0.0218 |             0.0178 |   0.8438 |         -0.1429 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Saliency               |      -0.0004 |    -0.0064 |  -0.001  |    0.0002 |           -0.0154 |             0.0032 |   0.2188 |         -0.619  |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Input x gradient       |      -0.0017 |    -0.0237 |  -0.0044 |    0.0009 |           -0.0616 |             0.0126 |   0.3125 |         -0.5238 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Attention              |       0.0006 |     0.0098 |  -0.0007 |    0.0025 |           -0.0108 |             0.0373 |   0.8438 |          0.1429 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Self-rationale         |      -0      |    -0      |  -0      |    0      |           -0      |             0      | nan      |        nan      |  42 |                 0 |                 0 | nan      |
| Kelmarsh | it2_screen minus it2_screen_rand | Shapley, exact         |      -0.0022 |    -0.035  |  -0.0047 |    0.0004 |           -0.0747 |             0.0058 |   0.2188 |         -0.619  |  42 |                 6 |                22 |   0.875  |
| Kelmarsh | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |      -0.0024 |    -0.0387 |  -0.0059 |    0.0018 |           -0.094  |             0.028  |   0.5625 |         -0.3333 |  42 |                 6 |                33 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Saliency               |      -0.0003 |    -0.0041 |  -0.0019 |    0.001  |           -0.0302 |             0.0159 |   1      |          0.0476 |  42 |                 6 |                13 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Input x gradient       |       0.0039 |     0.0603 |   0.0009 |    0.0069 |            0.0138 |             0.1068 |   0.1562 |          0.7143 |  42 |                 6 |                14 |   0.7812 |
| Kelmarsh | it2_screen minus it2_screen_rand | Attention              |      -0.001  |    -0.0161 |  -0.0039 |    0.0017 |           -0.0622 |             0.0272 |   0.8438 |         -0.1429 |  42 |                 6 |                28 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Self-rationale         |       0      |     0      |   0      |    0      |            0      |             0      | nan      |        nan      |  42 |                 0 |                 0 | nan      |
