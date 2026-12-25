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
Synthetic U = the real exact-Shapley values of each window re-ordered by w x rank(wording error) + (1 - w) x rank(noise); same threshold and values of U as the real explainer. Gate at q = (0.9, 0.7) against matched random removal; widening at lambda = 0.5 against width-matched widening. 200 (gate) and 200 (widening) noise draws per w; w = 1 is the oracle (one test). Detection = share of draws in which the explanation-aware band is better (rank-biserial < 0) with Wilcoxon p < 0.05 or < 0.01 on per-turbine means; conditional on the observed test data.

| subset   | use      |   setting |    w |   draws |   Spearman of U with the wording error |   Spearman within turbine-years |     kept |   mean relative difference |   detected at p < 0.05 |   detected at p < 0.01 |
|:---------|:---------|----------:|-----:|--------:|---------------------------------------:|--------------------------------:|---------:|---------------------------:|-----------------------:|-----------------------:|
| HoT test | gate     |       0.9 | 0    |     200 |                                 0.0082 |                         -0.0025 |   0.889  |                    -0.0003 |                  0.03  |                  0.005 |
| Kelmarsh | gate     |       0.9 | 0    |     200 |                                 0.004  |                          0.0024 |   0.8889 |                    -0.0006 |                  0.04  |                  0     |
| HoT test | gate     |       0.9 | 0.25 |     200 |                                 0.2901 |                          0.123  |   0.8895 |                    -0.0129 |                  0.29  |                  0.115 |
| Kelmarsh | gate     |       0.9 | 0.25 |     200 |                                 0.2815 |                          0.1227 |   0.8889 |                    -0.0068 |                  0.07  |                  0     |
| HoT test | gate     |       0.9 | 0.5  |     200 |                                 0.6971 |                          0.3432 |   0.891  |                    -0.0193 |                  0.41  |                  0.17  |
| Kelmarsh | gate     |       0.9 | 0.5  |     200 |                                 0.6893 |                          0.3724 |   0.8889 |                    -0.0106 |                  0.05  |                  0     |
| HoT test | gate     |       0.9 | 0.75 |     200 |                                 0.9514 |                          0.6133 |   0.8956 |                    -0.0297 |                  0.6   |                  0.28  |
| Kelmarsh | gate     |       0.9 | 0.75 |     200 |                                 0.9512 |                          0.7155 |   0.8889 |                    -0.0251 |                  0.21  |                  0     |
| HoT test | gate     |       0.9 | 1    |       1 |                                 1      |                          1      |   0.9087 |                    -0.0508 |                  1     |                  1     |
| Kelmarsh | gate     |       0.9 | 1    |       1 |                                 1      |                          1      |   0.8889 |                    -0.0547 |                  1     |                  0     |
| HoT test | gate     |       0.7 | 0    |     200 |                                 0.0033 |                         -0.0004 |   0.7066 |                    -0.0004 |                  0.03  |                  0.005 |
| Kelmarsh | gate     |       0.7 | 0    |     200 |                                -0.0022 |                          0.0085 |   0.6747 |                    -0.0003 |                  0.04  |                  0     |
| HoT test | gate     |       0.7 | 0.25 |     200 |                                 0.2873 |                          0.1189 |   0.7074 |                    -0.0147 |                  0.155 |                  0.035 |
| Kelmarsh | gate     |       0.7 | 0.25 |     200 |                                 0.2553 |                          0.1118 |   0.6763 |                    -0.0104 |                  0.05  |                  0     |
| HoT test | gate     |       0.7 | 0.5  |     200 |                                 0.6965 |                          0.3439 |   0.7191 |                    -0.0427 |                  0.66  |                  0.375 |
| Kelmarsh | gate     |       0.7 | 0.5  |     200 |                                 0.6894 |                          0.3657 |   0.6869 |                    -0.031  |                  0.155 |                  0     |
| HoT test | gate     |       0.7 | 0.75 |     200 |                                 0.9512 |                          0.6083 |   0.7468 |                    -0.0714 |                  0.995 |                  0.885 |
| Kelmarsh | gate     |       0.7 | 0.75 |     200 |                                 0.9514 |                          0.7151 |   0.7066 |                    -0.0589 |                  0.465 |                  0     |
| HoT test | gate     |       0.7 | 1    |       1 |                                 1      |                          1      |   0.75   |                    -0.1122 |                  1     |                  1     |
| Kelmarsh | gate     |       0.7 | 1    |       1 |                                 1      |                          1      |   0.7143 |                    -0.0883 |                  1     |                  0     |
| HoT test | widening |       0.5 | 0    |     200 |                                 0.0019 |                          0.004  | nan      |                     0.0003 |                  0.005 |                  0     |
| Kelmarsh | widening |       0.5 | 0    |     200 |                                -0.0031 |                         -0.0038 | nan      |                     0.0002 |                  0.005 |                  0     |
| HoT test | widening |       0.5 | 0.25 |     200 |                                 0.2861 |                          0.1275 | nan      |                    -0.001  |                  0.07  |                  0.025 |
| Kelmarsh | widening |       0.5 | 0.25 |     200 |                                 0.2557 |                          0.1127 | nan      |                    -0.0005 |                  0.02  |                  0     |
| HoT test | widening |       0.5 | 0.5  |     200 |                                 0.6957 |                          0.3434 | nan      |                    -0.0021 |                  0.29  |                  0.11  |
| Kelmarsh | widening |       0.5 | 0.5  |     200 |                                 0.6898 |                          0.3674 | nan      |                    -0.0016 |                  0.03  |                  0     |
| HoT test | widening |       0.5 | 0.75 |     200 |                                 0.9514 |                          0.609  | nan      |                    -0.0029 |                  0.77  |                  0.235 |
| Kelmarsh | widening |       0.5 | 0.75 |     200 |                                 0.9512 |                          0.714  | nan      |                    -0.0019 |                  0.005 |                  0     |
| HoT test | widening |       0.5 | 1    |       1 |                                 1      |                          1      | nan      |                    -0.0028 |                  1     |                  0     |
| Kelmarsh | widening |       0.5 | 1    |       1 |                                 1      |                          1      | nan      |                    -0.0018 |                  0     |                  0     |

### The oracle (w = 1): headroom of the budget
| subset   | use      |   setting |     kept |   difference |   relative |   relative CI low |   relative CI high |      p |   rank-biserial |   turbines tested |
|:---------|:---------|----------:|---------:|-------------:|-----------:|------------------:|-------------------:|-------:|----------------:|------------------:|
| HoT test | gate     |       0.9 |   0.9087 |      -0.0032 |    -0.0508 |           -0.0835 |            -0.0234 | 0.001  |         -1      |                11 |
| Kelmarsh | gate     |       0.9 |   0.8889 |      -0.0042 |    -0.0547 |           -0.0826 |            -0.0253 | 0.0312 |         -1      |                 6 |
| HoT test | gate     |       0.7 |   0.75   |      -0.0072 |    -0.1122 |           -0.1516 |            -0.0767 | 0      |         -1      |                17 |
| Kelmarsh | gate     |       0.7 |   0.7143 |      -0.0068 |    -0.0883 |           -0.1206 |            -0.062  | 0.0312 |         -1      |                 6 |
| HoT test | widening |       0.5 | nan      |      -0.0002 |    -0.0028 |           -0.005  |            -0.001  | 0.0195 |         -0.5758 |                21 |
| Kelmarsh | widening |       0.5 | nan      |      -0.0001 |    -0.0018 |           -0.0034 |             0      | 0.1562 |         -0.7143 |                 6 |

### How informative were the real explainers? Within-window Spearman correlation of U with the wording error
| subset   | explainer              |   Spearman of U with the wording error |   Spearman within turbine-years |   kept by its gate |
|:---------|:-----------------------|---------------------------------------:|--------------------------------:|-------------------:|
| HoT test | Shapley, exact         |                                -0.1075 |                         -0.119  |             0.8889 |
| Kelmarsh | Shapley, exact         |                                 0.0287 |                         -0.0238 |             0.8889 |
| HoT test | KernelSHAP, 32 samples |                                -0.1388 |                         -0.0476 |             0.8889 |
| Kelmarsh | KernelSHAP, 32 samples |                                 0.1505 |                         -0.0714 |             0.8889 |
| HoT test | Saliency               |                                 0.014  |                         -0.0595 |             0.5119 |
| Kelmarsh | Saliency               |                                -0.0164 |                         -0.0595 |             0.5    |
| HoT test | Input x gradient       |                                -0.0059 |                         -0.0893 |             0.5397 |
| Kelmarsh | Input x gradient       |                                 0.0231 |                         -0.0714 |             0.5238 |
| HoT test | Attention              |                                 0.1248 |                         -0.0357 |             0.8889 |
| Kelmarsh | Attention              |                                -0.0081 |                         -0.1786 |             0.8889 |
| HoT test | Self-rationale         |                                -0.0179 |                          0.1506 |             0.9563 |
| Kelmarsh | Self-rationale         |                                 0.053  |                         -0.0229 |             0.9603 |

## H3: a target the ratings follow (the current year's full-output share, turbine level)
Link refitted on the development years for this target: b = 6.734. lambda and q re-tuned on the development years (nowcast/rq2b_frozen_settings.csv).

| subset   | est             | explainer              |   score |   width |   hit_rate |   abs_err |     kept |   n |
|:---------|:----------------|:-----------------------|--------:|--------:|-----------:|----------:|---------:|----:|
| HoT test | crisp           | nan                    |  0.0766 |  0      |     0      |    0.0192 | nan      |  84 |
| HoT test | it2_const       | Attention              |  0.0978 |  0.0761 |     0.8929 |    0.0192 | nan      |  84 |
| HoT test | it2_const       | Input x gradient       |  0.0964 |  0.0745 |     0.881  |    0.0193 | nan      |  84 |
| HoT test | it2_const       | KernelSHAP, 32 samples |  0.0813 |  0.053  |     0.7857 |    0.0193 | nan      |  84 |
| HoT test | it2_const       | Shapley, exact         |  0.0808 |  0.0521 |     0.7857 |    0.0193 | nan      |  84 |
| HoT test | it2_const       | Saliency               |  0.0987 |  0.0771 |     0.8929 |    0.0192 | nan      |  84 |
| HoT test | it2_const       | Self-rationale         |  0.0806 |  0.0519 |     0.7857 |    0.0193 | nan      |  84 |
| HoT test | it2_plain       | nan                    |  0.0797 |  0.0502 |     0.7738 |    0.0193 | nan      |  84 |
| HoT test | it2_screen      | Attention              |  0.0748 |  0.0435 |     0.6905 |    0.02   |   0.6984 |  84 |
| HoT test | it2_screen      | Input x gradient       |  0.0753 |  0.0381 |     0.6786 |    0.02   |   0.5397 |  84 |
| HoT test | it2_screen      | KernelSHAP, 32 samples |  0.076  |  0.0417 |     0.6667 |    0.0202 |   0.623  |  84 |
| HoT test | it2_screen      | Shapley, exact         |  0.0782 |  0.0467 |     0.6786 |    0.0201 |   0.8016 |  84 |
| HoT test | it2_screen      | Saliency               |  0.0781 |  0.0437 |     0.7024 |    0.0194 |   0.6984 |  84 |
| HoT test | it2_screen      | Self-rationale         |  0.079  |  0.0495 |     0.7619 |    0.0193 |   0.9563 |  84 |
| HoT test | it2_screen_rand | Attention              |  0.0771 |  0.0435 |     0.6786 |    0.02   |   0.6984 |  84 |
| HoT test | it2_screen_rand | Input x gradient       |  0.0764 |  0.0393 |     0.623  |    0.0205 |   0.5397 |  84 |
| HoT test | it2_screen_rand | KernelSHAP, 32 samples |  0.075  |  0.0411 |     0.6429 |    0.0201 |   0.623  |  84 |
| HoT test | it2_screen_rand | Shapley, exact         |  0.0784 |  0.0467 |     0.7103 |    0.0197 |   0.8016 |  84 |
| HoT test | it2_screen_rand | Saliency               |  0.077  |  0.0438 |     0.6984 |    0.0197 |   0.6984 |  84 |
| HoT test | it2_screen_rand | Self-rationale         |  0.0792 |  0.0496 |     0.7579 |    0.0193 |   0.9563 |  84 |
| HoT test | it2_xai         | Attention              |  0.0979 |  0.0761 |     0.8929 |    0.0189 | nan      |  84 |
| HoT test | it2_xai         | Input x gradient       |  0.097  |  0.0745 |     0.9167 |    0.0194 | nan      |  84 |
| HoT test | it2_xai         | KernelSHAP, 32 samples |  0.0814 |  0.053  |     0.7857 |    0.0193 | nan      |  84 |
| HoT test | it2_xai         | Shapley, exact         |  0.0809 |  0.0521 |     0.7857 |    0.0193 | nan      |  84 |
| HoT test | it2_xai         | Saliency               |  0.0987 |  0.0771 |     0.9286 |    0.0189 | nan      |  84 |
| HoT test | it2_xai         | Self-rationale         |  0.0811 |  0.0519 |     0.7738 |    0.0193 | nan      |  84 |
| HoT test | prob_mc         | nan                    |  0.0679 |  0.0187 |     0.4881 |    0.0197 | nan      |  84 |
| HoT test | t1              | nan                    |  0.0704 |  0.0332 |     0.7024 |    0.0192 | nan      |  84 |
| Kelmarsh | crisp           | nan                    |  0.0703 |  0      |     0      |    0.0176 | nan      |  42 |
| Kelmarsh | it2_const       | Attention              |  0.0844 |  0.0667 |     0.9524 |    0.0181 | nan      |  42 |
| Kelmarsh | it2_const       | Input x gradient       |  0.0832 |  0.0642 |     0.9524 |    0.0181 | nan      |  42 |
| Kelmarsh | it2_const       | KernelSHAP, 32 samples |  0.0691 |  0.0459 |     0.8571 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_const       | Shapley, exact         |  0.0687 |  0.0452 |     0.8571 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_const       | Saliency               |  0.0848 |  0.0668 |     0.9524 |    0.0181 | nan      |  42 |
| Kelmarsh | it2_const       | Self-rationale         |  0.0693 |  0.0456 |     0.8333 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_plain       | nan                    |  0.0681 |  0.0438 |     0.8333 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_screen      | Attention              |  0.0691 |  0.0363 |     0.7381 |    0.0171 |   0.6667 |  42 |
| Kelmarsh | it2_screen      | Input x gradient       |  0.0652 |  0.0333 |     0.7143 |    0.0173 |   0.5238 |  42 |
| Kelmarsh | it2_screen      | KernelSHAP, 32 samples |  0.0645 |  0.0369 |     0.7381 |    0.0177 |   0.627  |  42 |
| Kelmarsh | it2_screen      | Shapley, exact         |  0.0664 |  0.0404 |     0.7857 |    0.0173 |   0.7778 |  42 |
| Kelmarsh | it2_screen      | Saliency               |  0.0684 |  0.0359 |     0.7143 |    0.0174 |   0.6667 |  42 |
| Kelmarsh | it2_screen      | Self-rationale         |  0.0673 |  0.042  |     0.8095 |    0.0181 |   0.9603 |  42 |
| Kelmarsh | it2_screen_rand | Attention              |  0.0686 |  0.0356 |     0.7302 |    0.0175 |   0.6667 |  42 |
| Kelmarsh | it2_screen_rand | Input x gradient       |  0.0662 |  0.0327 |     0.6905 |    0.0178 |   0.5238 |  42 |
| Kelmarsh | it2_screen_rand | KernelSHAP, 32 samples |  0.0661 |  0.0359 |     0.7143 |    0.0182 |   0.627  |  42 |
| Kelmarsh | it2_screen_rand | Shapley, exact         |  0.0661 |  0.0391 |     0.7619 |    0.0179 |   0.7778 |  42 |
| Kelmarsh | it2_screen_rand | Saliency               |  0.0673 |  0.0362 |     0.746  |    0.0176 |   0.6667 |  42 |
| Kelmarsh | it2_screen_rand | Self-rationale         |  0.068  |  0.0431 |     0.8254 |    0.018  |   0.9603 |  42 |
| Kelmarsh | it2_xai         | Attention              |  0.0837 |  0.0667 |     0.9524 |    0.018  | nan      |  42 |
| Kelmarsh | it2_xai         | Input x gradient       |  0.083  |  0.0642 |     0.9286 |    0.0179 | nan      |  42 |
| Kelmarsh | it2_xai         | KernelSHAP, 32 samples |  0.0692 |  0.0459 |     0.8571 |    0.018  | nan      |  42 |
| Kelmarsh | it2_xai         | Shapley, exact         |  0.0688 |  0.0452 |     0.8333 |    0.018  | nan      |  42 |
| Kelmarsh | it2_xai         | Saliency               |  0.0829 |  0.0668 |     0.9524 |    0.0182 | nan      |  42 |
| Kelmarsh | it2_xai         | Self-rationale         |  0.0698 |  0.0456 |     0.8333 |    0.0179 | nan      |  42 |
| Kelmarsh | prob_mc         | nan                    |  0.0605 |  0.0165 |     0.6429 |    0.0155 | nan      |  42 |
| Kelmarsh | t1              | nan                    |  0.0625 |  0.0285 |     0.7381 |    0.0176 | nan      |  42 |

### Explanation-aware against its control
| subset   | comparison                       | explainer              |   difference |   relative |   CI low |   CI high |   relative CI low |   relative CI high |      p |   rank-biserial |   n |   turbines tested |   units differing |   Holm p |
|:---------|:---------------------------------|:-----------------------|-------------:|-----------:|---------:|----------:|------------------:|-------------------:|-------:|----------------:|----:|------------------:|------------------:|---------:|
| HoT test | it2_xai minus it2_const          | Shapley, exact         |       0.0001 |     0.0011 |  -0.0002 |    0.0004 |           -0.003  |             0.0051 | 0.7079 |          0.0996 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | KernelSHAP, 32 samples |       0.0001 |     0.0017 |  -0.0003 |    0.0005 |           -0.0033 |             0.0064 | 0.5392 |          0.1602 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Saliency               |      -0.0001 |    -0.0006 |  -0.0008 |    0.0006 |           -0.0083 |             0.0058 | 0.8917 |         -0.039  |  84 |                21 |                83 |   1      |
| HoT test | it2_xai minus it2_const          | Input x gradient       |       0.0005 |     0.0053 |  -0.0013 |    0.002  |           -0.0131 |             0.0204 | 0.229  |          0.3074 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Attention              |       0.0001 |     0.0015 |  -0.0008 |    0.001  |           -0.0087 |             0.0107 | 0.412  |          0.2121 |  84 |                21 |                84 |   1      |
| HoT test | it2_xai minus it2_const          | Self-rationale         |       0.0005 |     0.0065 |  -0.0002 |    0.0013 |           -0.0028 |             0.0163 | 0.4319 |          0.2035 |  84 |                21 |                84 |   1      |
| HoT test | it2_screen minus it2_screen_rand | Shapley, exact         |      -0.0002 |    -0.0022 |  -0.0014 |    0.0012 |           -0.0181 |             0.0147 | 0.8124 |         -0.0667 |  84 |                20 |                43 |   1      |
| HoT test | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |       0.0011 |     0.0144 |  -0.0023 |    0.0048 |           -0.0303 |             0.0645 | 0.7335 |          0.0909 |  84 |                21 |                68 |   1      |
| HoT test | it2_screen minus it2_screen_rand | Saliency               |       0.0011 |     0.0145 |  -0.0021 |    0.0055 |           -0.0276 |             0.0718 | 1      |          0.0043 |  84 |                21 |                64 |   1      |
| HoT test | it2_screen minus it2_screen_rand | Input x gradient       |      -0.0011 |    -0.0147 |  -0.0042 |    0.0023 |           -0.0546 |             0.0295 | 0.229  |         -0.3074 |  84 |                21 |                78 |   1      |
| HoT test | it2_screen minus it2_screen_rand | Attention              |      -0.0022 |    -0.0289 |  -0.0048 |   -0.0002 |           -0.0628 |            -0.0031 | 0.0701 |         -0.4545 |  84 |                21 |                62 |   0.4208 |
| HoT test | it2_screen minus it2_screen_rand | Self-rationale         |      -0.0002 |    -0.0026 |  -0.001  |    0.0004 |           -0.0125 |             0.0044 | 1      |          0.0222 |  84 |                 9 |                11 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Shapley, exact         |       0.0001 |     0.0021 |  -0.0002 |    0.0005 |           -0.0029 |             0.0077 | 0.5625 |          0.3333 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | KernelSHAP, 32 samples |       0.0001 |     0.0018 |  -0.0001 |    0.0004 |           -0.0018 |             0.0058 | 0.4375 |          0.4286 |  42 |                 6 |                42 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Saliency               |      -0.0019 |    -0.0226 |  -0.0046 |    0.0003 |           -0.0544 |             0.0031 | 0.2188 |         -0.619  |  42 |                 6 |                41 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Input x gradient       |      -0.0002 |    -0.0021 |  -0.0028 |    0.0026 |           -0.0337 |             0.0314 | 1      |          0.0476 |  42 |                 6 |                41 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Attention              |      -0.0006 |    -0.0075 |  -0.0015 |    0.0002 |           -0.0176 |             0.0029 | 0.4375 |         -0.4286 |  42 |                 6 |                41 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Self-rationale         |       0.0005 |     0.0071 |  -0.0003 |    0.0013 |           -0.0045 |             0.0194 | 0.4375 |          0.4286 |  42 |                 6 |                36 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Shapley, exact         |       0.0002 |     0.0036 |  -0.0022 |    0.0024 |           -0.0339 |             0.0367 | 0.8438 |          0.1429 |  42 |                 6 |                21 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |      -0.0016 |    -0.0236 |  -0.0031 |   -0.0001 |           -0.0465 |            -0.0012 | 0.2188 |         -0.619  |  42 |                 6 |                31 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Saliency               |       0.0011 |     0.016  |  -0.0038 |    0.0057 |           -0.0564 |             0.0846 | 0.6875 |          0.2381 |  42 |                 6 |                35 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Input x gradient       |      -0.0011 |    -0.0161 |  -0.0073 |    0.006  |           -0.1102 |             0.0908 | 0.8438 |         -0.1429 |  42 |                 6 |                41 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Attention              |       0.0005 |     0.0075 |  -0.0037 |    0.0047 |           -0.0542 |             0.0692 | 1      |          0.0476 |  42 |                 6 |                33 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Self-rationale         |      -0.0006 |    -0.0094 |  -0.0014 |   -0      |           -0.0199 |            -0.0006 | 1      |         -1      |  42 |                 3 |                 5 |   1      |
