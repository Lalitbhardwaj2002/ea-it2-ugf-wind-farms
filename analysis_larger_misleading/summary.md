# Journal study on real data: results

Hill of Towie development = evidence 2016-2020 (outcomes 2017-2021); test = evidence 2021-2024 (outcomes 2022-2025); Kelmarsh = evidence 2017-2023 (outcomes 2018-2024), external, everything frozen. Unit = turbine-year.

## D1: UGF against observed plant availability (state-coded, plant-valid intervals)
| farm          |   level |   years |   plant_valid_intervals |   observed |    ugf |    mae |   worst |
|:--------------|--------:|--------:|------------------------:|-----------:|-------:|-------:|--------:|
| hill_of_towie |    0.5  |      10 |                 10358.9 |     0.9998 | 1      | 0.0002 |  0.0012 |
| hill_of_towie |    0.67 |      10 |                 10358.9 |     0.9991 | 1      | 0.0009 |  0.0026 |
| hill_of_towie |    0.75 |      10 |                 10358.9 |     0.9976 | 1      | 0.0024 |  0.0104 |
| hill_of_towie |    0.83 |      10 |                 10358.9 |     0.9946 | 0.9995 | 0.0049 |  0.0181 |
| hill_of_towie |    0.9  |      10 |                 10358.9 |     0.9829 | 0.9888 | 0.0102 |  0.0299 |
| hill_of_towie |    0.95 |      10 |                 10358.9 |     0.9269 | 0.9182 | 0.0204 |  0.0561 |
| hill_of_towie |    1    |      10 |                 10358.9 |     0.6551 | 0.611  | 0.0491 |  0.1207 |
| kelmarsh      |    0.5  |       8 |                 23347.5 |     0.9999 | 1      | 0.0001 |  0.0003 |
| kelmarsh      |    0.67 |       8 |                 23347.5 |     0.9968 | 0.994  | 0.004  |  0.0119 |
| kelmarsh      |    0.75 |       8 |                 23347.5 |     0.9956 | 0.9937 | 0.0035 |  0.0106 |
| kelmarsh      |    0.83 |       8 |                 23347.5 |     0.9896 | 0.9863 | 0.006  |  0.0156 |
| kelmarsh      |    0.9  |       8 |                 23347.5 |     0.8872 | 0.8946 | 0.0074 |  0.016  |
| kelmarsh      |    0.95 |       8 |                 23347.5 |     0.8789 | 0.8918 | 0.0128 |  0.0223 |
| kelmarsh      |    1    |       8 |                 23347.5 |     0.8326 | 0.8187 | 0.0139 |  0.0231 |

## D2: persistence of the state shares from one year to the next
| farm          | state   |   turbine-years |   Spearman, pooled |   Spearman, within year |   mean share |
|:--------------|:--------|----------------:|-------------------:|------------------------:|-------------:|
| hill_of_towie | stop    |             189 |             -0.033 |                   0.006 |        0.018 |
| hill_of_towie | der     |             189 |              0.494 |                   0.519 |        0.006 |
| hill_of_towie | full    |             189 |              0.052 |                   0.053 |        0.976 |
| kelmarsh      | stop    |              42 |             -0.306 |                  -0.086 |        0.02  |
| kelmarsh      | der     |              42 |              0.597 |                   0.829 |        0.015 |
| kelmarsh      | full    |              42 |              0.159 |                   0.249 |        0.965 |

## D3: LLM output checks
- Model ['Qwen/Qwen3-8B'], prompt ['rubric_fleet']. Ratings 693 = 231 turbine-years x 3 wordings (HoT development 105, HoT test 84, Kelmarsh 42 turbine-years).
- Letter mass mean 0.9998, minimum 0.9966. Letters chosen: {'B': 0.281, 'C': 0.04, 'D': 0.28, 'E': 0.372, 'F': 0.026}. Mean E 0.493.
- Evidence-free prior: {'A': 0.0, 'B': 0.0, 'C': 0.0, 'D': 0.256, 'E': 0.24, 'F': 0.503, 'G': 0.0}, its E 0.708.
- Triangles clipped at 0 or 1: 38.7%. Mean spread of E across the three wordings 0.136.
- Wording effect: mean E by wording {0: 0.5553, 1: 0.4799, 2: 0.4435}, Friedman chi2 52.1, p = 4.83e-12, 231 turbine-years.
- Explainers that passed the pre-flight: ['kernelshap_budget', 'self_rationale']. Failed: none.

## D4: what the rating follows (Spearman of the turbine-year mean E)
Facts are within-year ranks (higher = more stops, more stopped hours, more derating, hotter).
|                             |   HoT development |   HoT test |   Kelmarsh |     all |
|:----------------------------|------------------:|-----------:|-----------:|--------:|
| n                           |           105     |     84     |     42     | 231     |
| this year stop              |            -0.301 |     -0.378 |     -0.464 |  -0.361 |
| this year der               |            -0.183 |      0.043 |     -0.121 |  -0.045 |
| this year full              |             0.378 |      0.381 |      0.351 |   0.362 |
| next year stop              |            -0.024 |      0.117 |      0.128 |   0.054 |
| next year der               |             0.064 |      0.085 |     -0.108 |   0.083 |
| next year full              |            -0.025 |     -0.137 |     -0.045 |  -0.068 |
| this year full, within year |             0.325 |      0.428 |      0.078 |   0.243 |
| next year full, within year |            -0.014 |     -0.132 |     -0.322 |  -0.178 |
| fact fault_stops            |            -0.287 |     -0.249 |     -0.42  |  -0.302 |
| fact stopped_h              |            -0.39  |     -0.512 |     -0.394 |  -0.431 |
| fact derated_pct            |            -0.401 |      0.051 |      0.089 |  -0.165 |
| fact gear_oil_t             |            -0.029 |     -0.021 |      0.04  |  -0.015 |
| fact gen_bear_t             |            -0.03  |     -0.106 |      0.007 |  -0.039 |
| fact transf_t               |            -0.085 |     -0.082 |      0.056 |  -0.057 |

## RQ1: explanation quality
Faithfulness gain = comprehensiveness AOPC minus that of a random ranking (change in E when the top 1-3 sentences are removed); sufficiency gain = random minus own sufficiency AOPC. Precision@6 and average precision: are the six relevant facts ranked above the two irrelevant metadata sentences (chance precision@6 = 0.75)? U = share of |attribution| on the irrelevant sentences (chance 0.25). Stability = Kendall tau across the three wordings. Intervals resample whole turbines.
| explainer              | family           |   n |   faithfulness gain |   CI low |   CI high |   sufficiency gain |   precision@6 |   average precision |   irrelevant share U |   U sd |   U above zero |   stability tau |   seconds |   GPU hours |   named nothing |
|:-----------------------|:-----------------|----:|--------------------:|---------:|----------:|-------------------:|--------------:|--------------------:|---------------------:|-------:|---------------:|----------------:|----------:|------------:|----------------:|
| KernelSHAP, 32 samples | Shapley          | 693 |              0.0605 |   0.0501 |    0.0711 |            -0.027  |        0.7667 |              0.8692 |               0.1716 | 0.0963 |          1     |          0.2047 |   13.4667 |      2.5923 |               0 |
| Self-rationale         | self-explanation | 693 |              0.0556 |   0.0458 |    0.0657 |            -0.0619 |        0.7706 |              0.8682 |               0.0842 | 0.1857 |          0.202 |          0.5362 |    0.9874 |      0.1901 |               0 |

By subset:
| subset          | explainer              |   faithfulness gain |   CI low |   CI high |   average precision |   irrelevant share U |   stability tau |
|:----------------|:-----------------------|--------------------:|---------:|----------:|--------------------:|---------------------:|----------------:|
| HoT development | KernelSHAP, 32 samples |              0.0608 |   0.0442 |    0.0786 |              0.8705 |               0.1702 |          0.2154 |
| HoT development | Self-rationale         |              0.0558 |   0.0415 |    0.0711 |              0.8668 |               0.0878 |          0.5548 |
| HoT test        | KernelSHAP, 32 samples |              0.0628 |   0.0472 |    0.0781 |              0.8623 |               0.1751 |          0.1916 |
| HoT test        | Self-rationale         |              0.057  |   0.041  |    0.0735 |              0.8706 |               0.0767 |          0.5085 |
| Kelmarsh        | KernelSHAP, 32 samples |              0.0554 |   0.0399 |    0.0729 |              0.8798 |               0.1684 |          0.2041 |
| Kelmarsh        | Self-rationale         |              0.0525 |   0.035  |    0.0709 |              0.8666 |               0.0899 |          0.5452 |

### RQ1 tests (best explainer against each other one; differences of turbine-year means; Wilcoxon on per-turbine means, Holm within each metric)
| metric    | best                   | versus                 |   difference (best better > 0) |   CI low |   CI high |      p |   rank-biserial |   n turbine-years |   turbines tested |   Friedman p |   Holm p |
|:----------|:-----------------------|:-----------------------|-------------------------------:|---------:|----------:|-------:|----------------:|------------------:|------------------:|-------------:|---------:|
| comp_gain | KernelSHAP, 32 samples | Self-rationale         |                         0.0049 |   0.0014 |    0.0088 | 0.0104 |          0.5556 |               231 |                27 |          nan |   0.0104 |
| avg_prec  | KernelSHAP, 32 samples | Self-rationale         |                         0.001  |  -0.0094 |    0.0116 | 0.6277 |          0.1111 |               231 |                27 |          nan |   0.6277 |
| U         | Self-rationale         | KernelSHAP, 32 samples |                         0.0874 |   0.0706 |    0.1035 | 0      |          1      |               231 |                27 |          nan |   0      |

### RQ1: agreement between explainers (mean Kendall tau on the same rating)
|                        |   KernelSHAP, 32 samples |   Self-rationale |
|:-----------------------|-------------------------:|-----------------:|
| KernelSHAP, 32 samples |                    1     |            0.388 |
| Self-rationale         |                    0.388 |            1     |

### RQ1: mean share of |attribution| on each sentence
| sentence     |   KernelSHAP, 32 samples |   Self-rationale |
|:-------------|-------------------------:|-----------------:|
| derated_pct  |                    0.087 |            0.076 |
| fault_stops  |                    0.271 |            0.508 |
| gear_oil_t   |                    0.089 |            0.003 |
| gen_bear_t   |                    0.09  |            0.015 |
| irrelevant_a |                    0.089 |            0.04  |
| irrelevant_b |                    0.083 |            0.044 |
| stopped_h    |                    0.212 |            0.299 |
| transf_t     |                    0.079 |            0.013 |

### RQ1: share of ratings in which the sentence ranks first
| sentence     |   KernelSHAP, 32 samples |   Self-rationale |
|:-------------|-------------------------:|-----------------:|
| derated_pct  |                    0.032 |            0.045 |
| fault_stops  |                    0.551 |            0.693 |
| gear_oil_t   |                    0.025 |            0.001 |
| gen_bear_t   |                    0.032 |            0.012 |
| irrelevant_a |                    0.023 |            0.026 |
| irrelevant_b |                    0.025 |            0.014 |
| stopped_h    |                    0.293 |            0.208 |
| transf_t     |                    0.02  |            0.001 |

## RQ2a: does U flag ratings that rank a turbine wrongly?
A rating's within-window percentile (among the same wording) against the turbine's percentile of the full-output share this year (reading) or next year (forecast); error = absolute difference; flagged when above 0.33. AUROC 0.5 = no information. 'kept' = judgments at or below the 70% percentile of U in their window.
| target    | explainer              |   n |   error rate |   AUROC |   Spearman U-error |   mean error, all |   mean error, kept |   share kept |   AUROC CI low |   AUROC CI high |
|:----------|:-----------------------|----:|-------------:|--------:|-------------------:|------------------:|-------------------:|-------------:|---------------:|----------------:|
| this year | KernelSHAP, 32 samples | 693 |       0.3131 |  0.4908 |             0.0188 |            0.2823 |             0.2852 |       0.6926 |         0.44   |          0.5384 |
| this year | Self-rationale         | 693 |       0.3131 |  0.5187 |             0.0334 |            0.2823 |             0.2788 |       0.798  |         0.4888 |          0.5463 |
| next year | KernelSHAP, 32 samples | 693 |       0.4329 |  0.4771 |             0.0042 |            0.3449 |             0.3442 |       0.6926 |         0.4384 |          0.5174 |
| next year | Self-rationale         | 693 |       0.4329 |  0.4801 |            -0.0187 |            0.3449 |             0.3474 |       0.798  |         0.4542 |          0.5063 |

By subset (AUROC):
| target    | explainer              |   HoT development |   HoT test |   Kelmarsh |
|:----------|:-----------------------|------------------:|-----------:|-----------:|
| next year | KernelSHAP, 32 samples |            0.4581 |     0.4719 |     0.5242 |
| next year | Self-rationale         |            0.4775 |     0.5006 |     0.4451 |
| this year | KernelSHAP, 32 samples |            0.4768 |     0.4888 |     0.509  |
| this year | Self-rationale         |            0.5522 |     0.5166 |     0.4418 |

## RQ2b: point forecasts of next year's state shares
Link fitted on the 105 development turbine-years and frozen: a1 3.329, a2 3.032, b 1.585 (95 % turbine bootstrap 0.000 to 4.910; b at zero in 17% of resamples). Fact models fitted on the same years (ridge penalty 1.0 by leave-one-year-out). Rare long stop = next-year stopped share above 0.0401 (90th percentile of the development years). Development rows are in-sample.
| subset          | predictor                      |   MAE full share |   CI low |   CI high |   MAE stopped share |   MAE derated share |   Spearman full, within year |   Spearman stopped, within year |   Spearman derated, within year |   skill vs fleet mean |   AUC rare long stop |   rare long stops |   n |
|:----------------|:-------------------------------|-----------------:|---------:|----------:|--------------------:|--------------------:|-----------------------------:|--------------------------------:|--------------------------------:|----------------------:|---------------------:|------------------:|----:|
| HoT development | LLM rating + link              |           0.0167 |   0.0132 |    0.0207 |              0.0141 |              0.0045 |                      -0.0135 |                          0.0405 |                         -0.05   |               -0.0571 |               0.588  |                11 | 105 |
| HoT development | Persistence                    |           0.0203 |   0.0147 |    0.0268 |              0.017  |              0.006  |                      -0.0052 |                         -0.0427 |                          0.5119 |               -0.2882 |               0.5488 |                11 | 105 |
| HoT development | Own mean to date               |           0.0176 |   0.0125 |    0.0234 |              0.0143 |              0.0062 |                       0.0397 |                          0.0277 |                          0.5332 |               -0.115  |               0.4923 |                11 | 105 |
| HoT development | Fleet mean to date             |           0.0158 |   0.0122 |    0.02   |              0.0127 |              0.0054 |                     nan      |                        nan      |                        nan      |                0      |               0.4391 |                11 | 105 |
| HoT development | Ordinal logit on the facts     |           0.0165 |   0.0132 |    0.0205 |              0.0141 |              0.0043 |                       0.1677 |                          0.09   |                          0.2952 |               -0.0489 |               0.6074 |                11 | 105 |
| HoT development | Gradient boosting on the facts |           0.0128 |   0.01   |    0.0162 |              0.0115 |              0.0044 |                       0.5319 |                          0.4749 |                          0.3313 |                0.1869 |               0.8598 |                11 | 105 |
| HoT test        | LLM rating + link              |           0.0175 |   0.0106 |    0.028  |              0.0172 |              0.0028 |                      -0.1322 |                         -0.0961 |                         -0.0451 |                0.0039 |               0.3257 |                 8 |  84 |
| HoT test        | Persistence                    |           0.0251 |   0.0143 |    0.0412 |              0.025  |              0.0025 |                       0.1251 |                          0.0678 |                          0.5279 |               -0.4351 |               0.5724 |                 8 |  84 |
| HoT test        | Own mean to date               |           0.0197 |   0.0103 |    0.035  |              0.0189 |              0.0032 |                       0.049  |                          0.107  |                          0.4757 |               -0.1229 |               0.4408 |                 8 |  84 |
| HoT test        | Fleet mean to date             |           0.0175 |   0.011  |    0.028  |              0.0174 |              0.0026 |                     nan      |                        nan      |                        nan      |                0      |               0.3273 |                 8 |  84 |
| HoT test        | Ordinal logit on the facts     |           0.0167 |   0.01   |    0.0273 |              0.0169 |              0.0024 |                       0.0819 |                         -0.0074 |                          0.416  |                0.0477 |               0.3964 |                 8 |  84 |
| HoT test        | Gradient boosting on the facts |           0.0201 |   0.0127 |    0.0315 |              0.0195 |              0.0054 |                      -0.088  |                         -0.0799 |                          0.2801 |               -0.1464 |               0.3536 |                 8 |  84 |
| Kelmarsh        | LLM rating + link              |           0.0196 |   0.0108 |    0.0294 |              0.0201 |              0.0096 |                      -0.3224 |                         -0.1265 |                         -0.1592 |               -0.0168 |               0.3592 |                 7 |  42 |
| Kelmarsh        | Persistence                    |           0.028  |   0.0158 |    0.0428 |              0.0271 |              0.0042 |                       0.249  |                         -0.0857 |                          0.8286 |               -0.4527 |               0.249  |                 7 |  42 |
| Kelmarsh        | Own mean to date               |           0.0183 |   0.0108 |    0.027  |              0.0179 |              0.0035 |                       0.5347 |                         -0.0286 |                          0.8286 |                0.0505 |               0.4571 |                 7 |  42 |
| Kelmarsh        | Fleet mean to date             |           0.0193 |   0.0122 |    0.0272 |              0.0175 |              0.0051 |                     nan      |                        nan      |                        nan      |                0      |               0.598  |                 7 |  42 |
| Kelmarsh        | Ordinal logit on the facts     |           0.0194 |   0.0115 |    0.0281 |              0.0198 |              0.0094 |                      -0.1184 |                         -0.0857 |                          0.0449 |               -0.0036 |               0.4224 |                 7 |  42 |
| Kelmarsh        | Gradient boosting on the facts |           0.0217 |   0.0153 |    0.0286 |              0.0224 |              0.0109 |                      -0.1347 |                         -0.0041 |                         -0.0043 |               -0.126  |               0.3082 |                 7 |  42 |

### LLM minus each baseline, absolute error of the full-output share (negative = LLM better; Wilcoxon on per-turbine means; Holm within subset)
| subset   | comparison                               |   difference |   CI low |   CI high |   relative |      p |   rank-biserial |   turbines tested |   Holm p |
|:---------|:-----------------------------------------|-------------:|---------:|----------:|-----------:|-------:|----------------:|------------------:|---------:|
| HoT test | LLM minus persistence                    |      -0.0077 |  -0.0134 |   -0.0036 |    -0.3059 | 0.0001 |         -0.8874 |                21 |   0.0004 |
| HoT test | LLM minus own mean to date               |      -0.0022 |  -0.0074 |    0.0008 |    -0.1129 | 0.9457 |         -0.0216 |                21 |   1      |
| HoT test | LLM minus fleet mean to date             |      -0.0001 |  -0.0011 |    0.001  |    -0.0039 | 0.7593 |         -0.0823 |                21 |   1      |
| HoT test | LLM minus ordinal logit on the facts     |       0.0008 |  -0.0001 |    0.0016 |     0.0461 | 0.1571 |          0.3593 |                21 |   0.4714 |
| HoT test | LLM minus gradient boosting on the facts |      -0.0026 |  -0.005  |   -0.0005 |    -0.1311 | 0.046  |         -0.4978 |                21 |   0.184  |
| Kelmarsh | LLM minus persistence                    |      -0.0084 |  -0.0153 |   -0.0041 |    -0.3001 | 0.0312 |         -1      |                 6 |   0.1562 |
| Kelmarsh | LLM minus own mean to date               |       0.0013 |  -0.0011 |    0.0045 |     0.0708 | 0.6875 |          0.2381 |                 6 |   1      |
| Kelmarsh | LLM minus fleet mean to date             |       0.0003 |  -0.0017 |    0.0023 |     0.0168 | 0.6875 |          0.2381 |                 6 |   1      |
| Kelmarsh | LLM minus ordinal logit on the facts     |       0.0003 |  -0.001  |    0.0017 |     0.0131 | 1      |         -0.0476 |                 6 |   1      |
| Kelmarsh | LLM minus gradient boosting on the facts |      -0.0021 |  -0.0058 |    0.0014 |    -0.097  | 0.5625 |         -0.3333 |                 6 |   1      |

## RQ2b: IT2 bands for next year's full-output share (turbine level)
Band = alpha-cut at 0.5 of the rating's IT2 number through the frozen link; interval score with gamma = 0.5 (lower is better). it2_xai widens each wording's triangle by lambda x U; it2_const gives every wording of the window one U, chosen so that the mean band width equals that of it2_xai (same width, no per-judgment information); it2_screen keeps the wordings at or below the q-th percentile of U in the window (Definition 2); it2_screen_rand keeps the same number per turbine at random (exact expectation over all subsets). lambda and q were chosen per explainer on the development years, as the values at which the explanation-aware band most improved on its control:
| explainer              |   lambda (development) |   audit percentile q (development) |
|:-----------------------|-----------------------:|-----------------------------------:|
| KernelSHAP, 32 samples |                    0.5 |                                0.9 |
| Self-rationale         |                    0.5 |                                0.5 |

|                                               |   ('abs_err', 'HoT test') |   ('abs_err', 'Kelmarsh') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('score', 'HoT test') |   ('score', 'Kelmarsh') |   ('width', 'HoT test') |   ('width', 'Kelmarsh') |
|:----------------------------------------------|--------------------------:|--------------------------:|---------------------------:|---------------------------:|------------------------:|------------------------:|------------------------:|------------------------:|
| ('crisp', '')                                 |                    0.0175 |                    0.0196 |                     0      |                     0      |                  0.0698 |                  0.0785 |                  0      |                  0      |
| ('it2_const', 'KernelSHAP, 32 samples')       |                    0.0171 |                    0.0193 |                     0.3929 |                     0.5952 |                  0.0617 |                  0.0715 |                  0.0198 |                  0.0187 |
| ('it2_const', 'Self-rationale')               |                    0.0171 |                    0.0193 |                     0.381  |                     0.5714 |                  0.0618 |                  0.0715 |                  0.0195 |                  0.0185 |
| ('it2_plain', '')                             |                    0.0172 |                    0.0193 |                     0.369  |                     0.5476 |                  0.062  |                  0.0716 |                  0.0193 |                  0.0183 |
| ('it2_screen', 'KernelSHAP, 32 samples')      |                    0.0173 |                    0.0196 |                     0.3452 |                     0.5476 |                  0.062  |                  0.0725 |                  0.0185 |                  0.0178 |
| ('it2_screen', 'Self-rationale')              |                    0.0174 |                    0.0196 |                     0.3571 |                     0.5    |                  0.0623 |                  0.0723 |                  0.0173 |                  0.016  |
| ('it2_screen_rand', 'KernelSHAP, 32 samples') |                    0.0172 |                    0.0195 |                     0.3492 |                     0.5159 |                  0.0621 |                  0.0724 |                  0.0184 |                  0.0174 |
| ('it2_screen_rand', 'Self-rationale')         |                    0.0173 |                    0.0195 |                     0.3532 |                     0.5159 |                  0.062  |                  0.0723 |                  0.0176 |                  0.0162 |
| ('it2_xai', 'KernelSHAP, 32 samples')         |                    0.0172 |                    0.0193 |                     0.4048 |                     0.5952 |                  0.0618 |                  0.0714 |                  0.0198 |                  0.0187 |
| ('it2_xai', 'Self-rationale')                 |                    0.0172 |                    0.0193 |                     0.369  |                     0.619  |                  0.062  |                  0.0715 |                  0.0195 |                  0.0185 |
| ('prob_mc', '')                               |                    0.0179 |                    0.0196 |                     0.2024 |                     0.2857 |                  0.0647 |                  0.0725 |                  0.0098 |                  0.0092 |
| ('t1', '')                                    |                    0.0171 |                    0.0195 |                     0.2738 |                     0.4048 |                  0.0621 |                  0.0714 |                  0.0137 |                  0.0129 |

### Explanation-aware against its control (turbine level; negative = explanations help; intervals by turbine; Holm within each subset and comparison)
| subset   | comparison                       | explainer              |   difference |   relative |   CI low |   CI high |   relative CI low |   relative CI high |      p |   rank-biserial |   n |   turbines tested |   units differing |   Holm p |
|:---------|:---------------------------------|:-----------------------|-------------:|-----------:|---------:|----------:|------------------:|-------------------:|-------:|----------------:|----:|------------------:|------------------:|---------:|
| HoT test | it2_xai minus it2_const          | KernelSHAP, 32 samples |       0.0001 |     0.0009 |  -0      |    0.0001 |           -0.0005 |             0.0023 | 0.179  |          0.342  |  84 |                21 |                69 |   0.179  |
| HoT test | it2_xai minus it2_const          | Self-rationale         |       0.0001 |     0.0023 |  -0.0001 |    0.0003 |           -0.0013 |             0.0054 | 0.0384 |          0.5152 |  84 |                21 |                76 |   0.0769 |
| HoT test | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |      -0.0001 |    -0.0018 |  -0.0009 |    0.0007 |           -0.0141 |             0.0112 | 0.865  |         -0.0526 |  84 |                18 |                27 |   1      |
| HoT test | it2_screen minus it2_screen_rand | Self-rationale         |       0.0003 |     0.0053 |  -0.0011 |    0.0016 |           -0.0172 |             0.0259 | 0.768  |          0.0842 |  84 |                19 |                36 |   1      |
| Kelmarsh | it2_xai minus it2_const          | KernelSHAP, 32 samples |      -0      |    -0.0006 |  -0.0002 |    0.0001 |           -0.0023 |             0.001  | 0.6875 |         -0.2381 |  42 |                 6 |                34 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Self-rationale         |       0.0001 |     0.0007 |  -0.0001 |    0.0002 |           -0.0009 |             0.0027 | 0.6875 |          0.2381 |  42 |                 6 |                29 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |       0.0002 |     0.0022 |  -0.0007 |    0.0014 |           -0.0098 |             0.0197 | 0.5625 |         -0.3333 |  42 |                 6 |                14 |   1      |
| Kelmarsh | it2_screen minus it2_screen_rand | Self-rationale         |      -0      |    -0.0007 |  -0.0015 |    0.0018 |           -0.0206 |             0.0244 | 0.8438 |         -0.1429 |  42 |                 6 |                20 |   1      |

### Sensitivity to the alpha-cut of the band (test subsets, frozen lambda and q)
|   alpha | subset   | explainer              |   widening minus control |   gate minus random |   widening, relative |   gate, relative |
|--------:|:---------|:-----------------------|-------------------------:|--------------------:|---------------------:|-----------------:|
|    0.25 | HoT test | KernelSHAP, 32 samples |                   0.0001 |             -0.0001 |               0.0014 |          -0.0016 |
|    0.25 | HoT test | Self-rationale         |                   0.0002 |              0.0004 |               0.0032 |           0.0061 |
|    0.25 | Kelmarsh | KernelSHAP, 32 samples |                  -0      |              0.0003 |              -0.0004 |           0.0048 |
|    0.25 | Kelmarsh | Self-rationale         |                   0      |             -0.0001 |               0      |          -0.0014 |
|    0.75 | HoT test | KernelSHAP, 32 samples |                   0      |              0.0001 |               0.0004 |           0.0016 |
|    0.75 | HoT test | Self-rationale         |                   0.0001 |              0.0002 |               0.0011 |           0.0038 |
|    0.75 | Kelmarsh | KernelSHAP, 32 samples |                  -0      |              0.0002 |              -0.0002 |           0.0023 |
|    0.75 | Kelmarsh | Self-rationale         |                  -0      |             -0.0001 |              -0.0002 |          -0.0013 |

### Sensitivity on the test subsets (mean interval score, own minus control, at every lambda and q)
|                 |   ('HoT test', 'KernelSHAP, 32 samples') |   ('HoT test', 'Self-rationale') |   ('Kelmarsh', 'KernelSHAP, 32 samples') |   ('Kelmarsh', 'Self-rationale') |
|:----------------|-----------------------------------------:|---------------------------------:|-----------------------------------------:|---------------------------------:|
| ('lambda', 0.5) |                                   0.0001 |                           0.0001 |                                  -0      |                           0.0001 |
| ('lambda', 1.0) |                                   0.0001 |                           0.0002 |                                  -0      |                           0.0001 |
| ('lambda', 2.0) |                                   0.0001 |                           0.0003 |                                   0.0001 |                           0.0003 |
| ('lambda', 4.0) |                                  -0.0001 |                           0.0002 |                                   0      |                           0.0004 |
| ('q', 0.5)      |                                   0.0011 |                           0.0003 |                                   0.0006 |                          -0      |
| ('q', 0.6)      |                                   0.0014 |                           0.0003 |                                   0.0012 |                          -0      |
| ('q', 0.7)      |                                   0.001  |                           0.0003 |                                   0.0008 |                          -0      |
| ('q', 0.8)      |                                   0.0002 |                           0.0006 |                                   0.0003 |                           0.0002 |
| ('q', 0.9)      |                                  -0.0001 |                           0.0007 |                                   0.0002 |                           0      |

### Share of each wording admitted by the gate (all years)
| explainer              |     0 |     1 |     2 |
|:-----------------------|------:|------:|------:|
| KernelSHAP, 32 samples | 0.879 | 0.84  | 0.948 |
| Self-rationale         | 0.801 | 0.745 | 0.848 |

## RQ2b: plant availability next year at a demand of 90% of the expected plant output (descriptive: 16 plant-years)
Truth = observed plant availability on plant-valid intervals; score_vs_ugf_truth uses the UGF of the measured shares instead. The width-matched control is matched on the plant band width; random removal is the exact mean over all combinations (point estimate from all of them or 50 random ones).
|                                               |   ('abs_err', 'HoT development') |   ('abs_err', 'HoT test') |   ('abs_err', 'Kelmarsh') |   ('hit_rate', 'HoT development') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('score', 'HoT development') |   ('score', 'HoT test') |   ('score', 'Kelmarsh') |   ('width', 'HoT development') |   ('width', 'HoT test') |   ('width', 'Kelmarsh') |
|:----------------------------------------------|---------------------------------:|--------------------------:|--------------------------:|----------------------------------:|---------------------------:|---------------------------:|-------------------------------:|------------------------:|------------------------:|-------------------------------:|------------------------:|------------------------:|
| ('crisp', '')                                 |                           0.0055 |                    0.0139 |                    0.0785 |                               0   |                       0    |                     0      |                         0.0221 |                  0.0554 |                  0.3141 |                         0      |                  0      |                  0      |
| ('history mean', '')                          |                           0.0048 |                    0.0144 |                    0.0831 |                               0   |                       0    |                     0      |                         0.0191 |                  0.0577 |                  0.3323 |                         0      |                  0      |                  0      |
| ('it2_const', 'KernelSHAP, 32 samples')       |                           0.0065 |                    0.0128 |                    0.0808 |                               1   |                       0.5  |                     0.1429 |                         0.0241 |                  0.0408 |                  0.254  |                         0.0241 |                  0.026  |                  0.0774 |
| ('it2_const', 'Self-rationale')               |                           0.0075 |                    0.0119 |                    0.0808 |                               1   |                       0.5  |                     0.1429 |                         0.0239 |                  0.0413 |                  0.2541 |                         0.0239 |                  0.0257 |                  0.0767 |
| ('it2_plain', '')                             |                           0.0075 |                    0.0121 |                    0.0809 |                               1   |                       0.5  |                     0.1429 |                         0.0235 |                  0.0413 |                  0.2553 |                         0.0235 |                  0.0254 |                  0.0757 |
| ('it2_screen', 'KernelSHAP, 32 samples')      |                           0.0064 |                    0.0122 |                    0.0797 |                               1   |                       0.5  |                     0.1429 |                         0.0232 |                  0.0421 |                  0.2586 |                         0.0232 |                  0.0242 |                  0.0735 |
| ('it2_screen', 'Self-rationale')              |                           0.0051 |                    0.013  |                    0.0823 |                               1   |                       0.5  |                     0.1429 |                         0.0197 |                  0.0465 |                  0.2731 |                         0.0197 |                  0.0218 |                  0.0662 |
| ('it2_screen_rand', 'KernelSHAP, 32 samples') |                           0.0058 |                    0.012  |                    0.0802 |                               1   |                       0.5  |                     0.1429 |                         0.022  |                  0.0422 |                  0.2584 |                         0.022  |                  0.0238 |                  0.0722 |
| ('it2_screen_rand', 'Self-rationale')         |                           0.0059 |                    0.0121 |                    0.0801 |                               1   |                       0.5  |                     0.1429 |                         0.0204 |                  0.0431 |                  0.2662 |                         0.0204 |                  0.0225 |                  0.0672 |
| ('it2_xai', 'KernelSHAP, 32 samples')         |                           0.0063 |                    0.0116 |                    0.0809 |                               1   |                       0.5  |                     0.1429 |                         0.0241 |                  0.0408 |                  0.2541 |                         0.0241 |                  0.026  |                  0.0774 |
| ('it2_xai', 'Self-rationale')                 |                           0.008  |                    0.0121 |                    0.0808 |                               1   |                       0.5  |                     0.1429 |                         0.0239 |                  0.0413 |                  0.2545 |                         0.0239 |                  0.0257 |                  0.0767 |
| ('persistence', '')                           |                           0.0073 |                    0.0134 |                    0.0919 |                               0   |                       0    |                     0      |                         0.029  |                  0.0536 |                  0.3677 |                         0      |                  0      |                  0      |
| ('prob_mc', '')                               |                           0.0049 |                    0.0134 |                    0.0794 |                               0.4 |                       0.25 |                     0.1429 |                         0.0174 |                  0.0521 |                  0.3022 |                         0.0024 |                  0.0024 |                  0.0153 |
| ('t1', '')                                    |                           0.0042 |                    0.0132 |                    0.0795 |                               0.8 |                       0.5  |                     0.1429 |                         0.0174 |                  0.0487 |                  0.2701 |                         0.0154 |                  0.0165 |                  0.0538 |

### Explanation-aware minus control at plant level (descriptive)
| comparison                       | explainer              |   HoT development |   HoT test |   Kelmarsh |
|:---------------------------------|:-----------------------|------------------:|-----------:|-----------:|
| it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |            0.0012 |    -0.0001 |     0.0003 |
| it2_screen minus it2_screen_rand | Self-rationale         |           -0.0007 |     0.0034 |     0.007  |
| it2_xai minus it2_const          | KernelSHAP, 32 samples |            0      |     0      |     0.0001 |
| it2_xai minus it2_const          | Self-rationale         |           -0      |     0      |     0.0005 |

## RQ2c: which turbine to overhaul first (descriptive)
True gain of a turbine = plant availability gained next year if it had run like that year's best turbine (a gain can be negative when the best turbine by full-output share stopped more). Each predictor picks the turbine with the largest estimated gain; regret_pp = true gain of the best choice minus that of the chosen turbine, in percentage points of availability, averaged over the plant-years; relative to random = that mean divided by the mean regret of a random choice; rank_corr = Spearman of estimated and true gains.
| predictor                                             |   ('hit_rate', 'HoT development') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('rank_corr', 'HoT development') |   ('rank_corr', 'HoT test') |   ('rank_corr', 'Kelmarsh') |   ('regret relative to random', 'HoT development') |   ('regret relative to random', 'HoT test') |   ('regret relative to random', 'Kelmarsh') |   ('regret_pp', 'HoT development') |   ('regret_pp', 'HoT test') |   ('regret_pp', 'Kelmarsh') |
|:------------------------------------------------------|----------------------------------:|---------------------------:|---------------------------:|-----------------------------------:|----------------------------:|----------------------------:|---------------------------------------------------:|--------------------------------------------:|--------------------------------------------:|-----------------------------------:|----------------------------:|----------------------------:|
| Gradient boosting on the facts                        |                             0.6   |                      0     |                      0.143 |                              0.538 |                      -0.067 |                      -0.004 |                                              0.133 |                                       1.133 |                                       1.127 |                              0.047 |                       0.945 |                       4     |
| LLM gated by KernelSHAP, 32 samples                   |                             0     |                      0     |                      0.143 |                              0.03  |                      -0.075 |                      -0.184 |                                              0.951 |                                       1.037 |                                       1.118 |                              0.34  |                       0.865 |                       3.969 |
| LLM gated by Self-rationale                           |                             0.2   |                      0     |                      0.143 |                             -0.023 |                      -0.08  |                      -0.11  |                                              0.905 |                                       1.037 |                                       1.112 |                              0.324 |                       0.865 |                       3.946 |
| LLM rating (IT2 centroid)                             |                             0     |                      0     |                      0.143 |                             -0.034 |                      -0.103 |                      -0.11  |                                              1.16  |                                       1.037 |                                       1.098 |                              0.415 |                       0.865 |                       3.897 |
| LLM, random removal matched to KernelSHAP, 32 samples |                             0     |                      0.075 |                      0.143 |                             -0.043 |                      -0.082 |                      -0.103 |                                              1.082 |                                       0.765 |                                       1.105 |                              0.387 |                       0.638 |                       3.922 |
| LLM, random removal matched to Self-rationale         |                             0.04  |                      0     |                      0.143 |                             -0.034 |                      -0.088 |                      -0.128 |                                              1.04  |                                       1.037 |                                       1.11  |                              0.372 |                       0.866 |                       3.94  |
| Ordinal logit on the facts                            |                             0.2   |                      0     |                      0.143 |                              0.167 |                       0.03  |                      -0.086 |                                              0.932 |                                       1.046 |                                       0.909 |                              0.333 |                       0.872 |                       3.228 |
| Own mean to date                                      |                             0.2   |                      0.25  |                      0     |                              0.025 |                       0.01  |                      -0.029 |                                              0.959 |                                       0.142 |                                       1.043 |                              0.343 |                       0.118 |                       3.704 |
| Persistence                                           |                             0     |                      0.25  |                      0     |                             -0.002 |                       0.111 |                      -0.086 |                                              1.052 |                                       0.129 |                                       1.202 |                              0.376 |                       0.108 |                       4.268 |
| Random choice                                         |                             0.048 |                      0.048 |                      0.167 |                              0     |                       0     |                       0     |                                              1     |                                       1     |                                       1     |                              0.358 |                       0.834 |                       3.55  |
