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
- Letter mass mean 0.9999, minimum 0.9990. Letters chosen: {'B': 0.253, 'C': 0.042, 'D': 0.44, 'E': 0.258, 'F': 0.007}. Mean E 0.476.
- Evidence-free prior: {'A': 0.0, 'B': 0.0, 'C': 0.0, 'D': 0.256, 'E': 0.24, 'F': 0.503, 'G': 0.0}, its E 0.708.
- Triangles clipped at 0 or 1: 30.4%. Mean spread of E across the three wordings 0.119.
- Wording effect: mean E by wording {0: 0.5348, 1: 0.4575, 2: 0.4354}, Friedman chi2 50.4, p = 1.14e-11, 231 turbine-years.
- Explainers that passed the pre-flight: ['kernelshap_budget', 'self_rationale']. Failed: none.

## D4: what the rating follows (Spearman of the turbine-year mean E)
Facts are within-year ranks (higher = more stops, more stopped hours, more derating, hotter).
|                             |   HoT development |   HoT test |   Kelmarsh |     all |
|:----------------------------|------------------:|-----------:|-----------:|--------:|
| n                           |           105     |     84     |     42     | 231     |
| this year stop              |            -0.356 |     -0.352 |     -0.461 |  -0.371 |
| this year der               |            -0.189 |      0.04  |     -0.136 |  -0.005 |
| this year full              |             0.433 |      0.362 |      0.364 |   0.36  |
| next year stop              |            -0.068 |      0.188 |      0.141 |   0.055 |
| next year der               |             0.082 |      0.094 |     -0.043 |   0.129 |
| next year full              |             0.022 |     -0.184 |     -0.071 |  -0.075 |
| this year full, within year |             0.406 |      0.408 |      0.135 |   0.288 |
| next year full, within year |             0.034 |     -0.162 |     -0.339 |  -0.178 |
| fact fault_stops            |            -0.354 |     -0.242 |     -0.462 |  -0.338 |
| fact stopped_h              |            -0.456 |     -0.551 |     -0.385 |  -0.473 |
| fact derated_pct            |            -0.351 |     -0.117 |      0.082 |  -0.21  |
| fact gear_oil_t             |            -0.024 |     -0.025 |     -0.08  |  -0.028 |
| fact gen_bear_t             |            -0.183 |     -0.06  |     -0.001 |  -0.11  |
| fact transf_t               |            -0.081 |     -0.219 |     -0.018 |  -0.119 |

## RQ1: explanation quality
Faithfulness gain = comprehensiveness AOPC minus that of a random ranking (change in E when the top 1-3 sentences are removed); sufficiency gain = random minus own sufficiency AOPC. Precision@6 and average precision: are the six relevant facts ranked above the two irrelevant metadata sentences (chance precision@6 = 0.75)? U = share of |attribution| on the irrelevant sentences (chance 0.25). Stability = Kendall tau across the three wordings. Intervals resample whole turbines.
| explainer              | family           |   n |   faithfulness gain |   CI low |   CI high |   sufficiency gain |   precision@6 |   average precision |   irrelevant share U |   U sd |   U above zero |   stability tau |   seconds |   GPU hours |   named nothing |
|:-----------------------|:-----------------|----:|--------------------:|---------:|----------:|-------------------:|--------------:|--------------------:|---------------------:|-------:|---------------:|----------------:|----------:|------------:|----------------:|
| KernelSHAP, 32 samples | Shapley          | 693 |              0.0645 |   0.0542 |    0.0747 |            -0.023  |        0.7773 |              0.8861 |               0.1477 | 0.0841 |              1 |          0.2282 |   13.398  |      2.5791 |               0 |
| Self-rationale         | self-explanation | 693 |              0.0667 |   0.057  |    0.0766 |            -0.0548 |        0.7833 |              0.8999 |               0      | 0      |              0 |          0.6556 |    0.9821 |      0.1891 |               0 |

By subset:
| subset          | explainer              |   faithfulness gain |   CI low |   CI high |   average precision |   irrelevant share U |   stability tau |
|:----------------|:-----------------------|--------------------:|---------:|----------:|--------------------:|---------------------:|----------------:|
| HoT development | KernelSHAP, 32 samples |              0.0689 |   0.0514 |    0.0861 |              0.8872 |               0.1455 |          0.2141 |
| HoT development | Self-rationale         |              0.0713 |   0.0553 |    0.0873 |              0.9004 |               0      |          0.652  |
| HoT test        | KernelSHAP, 32 samples |              0.0672 |   0.053  |    0.0818 |              0.8795 |               0.1541 |          0.2279 |
| HoT test        | Self-rationale         |              0.0705 |   0.056  |    0.0849 |              0.899  |               0      |          0.641  |
| Kelmarsh        | KernelSHAP, 32 samples |              0.048  |   0.0295 |    0.0732 |              0.8965 |               0.1403 |          0.2642 |
| Kelmarsh        | Self-rationale         |              0.0474 |   0.0319 |    0.0699 |              0.9006 |               0      |          0.6935 |

### RQ1 tests (best explainer against each other one; differences of turbine-year means; Wilcoxon on per-turbine means, Holm within each metric)
| metric    | best           | versus                 |   difference (best better > 0) |   CI low |   CI high |      p |   rank-biserial |   n turbine-years |   turbines tested |   Friedman p |   Holm p |
|:----------|:---------------|:-----------------------|-------------------------------:|---------:|----------:|-------:|----------------:|------------------:|------------------:|-------------:|---------:|
| comp_gain | Self-rationale | KernelSHAP, 32 samples |                         0.0022 |   0.0003 |    0.0041 | 0.0245 |          0.4921 |               231 |                27 |          nan |   0.0245 |
| avg_prec  | Self-rationale | KernelSHAP, 32 samples |                         0.0138 |   0.0074 |    0.0203 | 0.0017 |          0.6667 |               231 |                27 |          nan |   0.0017 |
| U         | Self-rationale | KernelSHAP, 32 samples |                         0.1477 |   0.1415 |    0.1544 | 0      |          1      |               231 |                27 |          nan |   0      |

### RQ1: agreement between explainers (mean Kendall tau on the same rating)
|                        |   KernelSHAP, 32 samples |   Self-rationale |
|:-----------------------|-------------------------:|-----------------:|
| KernelSHAP, 32 samples |                    1     |            0.426 |
| Self-rationale         |                    0.426 |            1     |

### RQ1: mean share of |attribution| on each sentence
| sentence    |   KernelSHAP, 32 samples |   Self-rationale |
|:------------|-------------------------:|-----------------:|
| derated_pct |                    0.089 |            0.108 |
| fault_stops |                    0.296 |            0.518 |
| gear_oil_t  |                    0.085 |            0.005 |
| gen_bear_t  |                    0.09  |            0.02  |
| hub_height  |                    0.074 |            0     |
| site_id     |                    0.074 |            0     |
| stopped_h   |                    0.209 |            0.331 |
| transf_t    |                    0.083 |            0.018 |

### RQ1: share of ratings in which the sentence ranks first
| sentence    |   KernelSHAP, 32 samples |   Self-rationale |
|:------------|-------------------------:|-----------------:|
| derated_pct |                    0.038 |            0.062 |
| fault_stops |                    0.609 |            0.7   |
| gear_oil_t  |                    0.017 |            0.003 |
| gen_bear_t  |                    0.029 |            0.01  |
| hub_height  |                    0.014 |            0     |
| site_id     |                    0.009 |            0     |
| stopped_h   |                    0.261 |            0.221 |
| transf_t    |                    0.023 |            0.004 |

## RQ2a: does U flag ratings that rank a turbine wrongly?
A rating's within-window percentile (among the same wording) against the turbine's percentile of the full-output share this year (reading) or next year (forecast); error = absolute difference; flagged when above 0.33. AUROC 0.5 = no information. 'kept' = judgments at or below the 70% percentile of U in their window.
| target    | explainer              |   n |   error rate |   AUROC |   Spearman U-error |   mean error, all |   mean error, kept |   share kept |   AUROC CI low |   AUROC CI high |
|:----------|:-----------------------|----:|-------------:|--------:|-------------------:|------------------:|-------------------:|-------------:|---------------:|----------------:|
| this year | KernelSHAP, 32 samples | 693 |       0.3102 |  0.4887 |            -0.0184 |            0.2828 |             0.2766 |       0.6926 |         0.4413 |          0.5427 |
| this year | Self-rationale         | 693 |       0.3102 |  0.5    |           nan      |            0.2828 |             0.2828 |       1      |         0.5    |          0.5    |
| next year | KernelSHAP, 32 samples | 693 |       0.3968 |  0.4819 |            -0.0101 |            0.3405 |             0.3431 |       0.6926 |         0.4478 |          0.5162 |
| next year | Self-rationale         | 693 |       0.3968 |  0.5    |           nan      |            0.3405 |             0.3405 |       1      |         0.5    |          0.5    |

By subset (AUROC):
| target    | explainer              |   HoT development |   HoT test |   Kelmarsh |
|:----------|:-----------------------|------------------:|-----------:|-----------:|
| next year | KernelSHAP, 32 samples |            0.4907 |     0.481  |     0.4431 |
| next year | Self-rationale         |            0.5    |     0.5    |     0.5    |
| this year | KernelSHAP, 32 samples |            0.4583 |     0.4828 |     0.5544 |
| this year | Self-rationale         |            0.5    |     0.5    |     0.5    |

## RQ2b: point forecasts of next year's state shares
Link fitted on the 105 development turbine-years and frozen: a1 3.477, a2 3.180, b 1.332 (95 % turbine bootstrap 0.000 to 3.966; b at zero in 16% of resamples). Fact models fitted on the same years (ridge penalty 1.0 by leave-one-year-out). Rare long stop = next-year stopped share above 0.0401 (90th percentile of the development years). Development rows are in-sample.
| subset          | predictor                      |   MAE full share |   CI low |   CI high |   MAE stopped share |   MAE derated share |   Spearman full, within year |   Spearman stopped, within year |   Spearman derated, within year |   skill vs fleet mean |   AUC rare long stop |   rare long stops |   n |
|:----------------|:-------------------------------|-----------------:|---------:|----------:|--------------------:|--------------------:|-----------------------------:|--------------------------------:|--------------------------------:|----------------------:|---------------------:|------------------:|----:|
| HoT development | LLM rating + link              |           0.0165 |   0.0132 |    0.0205 |              0.014  |              0.0044 |                       0.0336 |                          0.0636 |                         -0.0394 |               -0.0503 |               0.6025 |                11 | 105 |
| HoT development | Persistence                    |           0.0203 |   0.0147 |    0.0268 |              0.017  |              0.006  |                      -0.0052 |                         -0.0427 |                          0.5119 |               -0.2882 |               0.5488 |                11 | 105 |
| HoT development | Own mean to date               |           0.0176 |   0.0125 |    0.0234 |              0.0143 |              0.0062 |                       0.0397 |                          0.0277 |                          0.5332 |               -0.115  |               0.4923 |                11 | 105 |
| HoT development | Fleet mean to date             |           0.0158 |   0.0122 |    0.02   |              0.0127 |              0.0054 |                     nan      |                        nan      |                        nan      |                0      |               0.4391 |                11 | 105 |
| HoT development | Ordinal logit on the facts     |           0.0165 |   0.0132 |    0.0205 |              0.0141 |              0.0043 |                       0.1677 |                          0.09   |                          0.2952 |               -0.0489 |               0.6074 |                11 | 105 |
| HoT development | Gradient boosting on the facts |           0.0128 |   0.01   |    0.0162 |              0.0115 |              0.0044 |                       0.5319 |                          0.4749 |                          0.3313 |                0.1869 |               0.8598 |                11 | 105 |
| HoT test        | LLM rating + link              |           0.0172 |   0.0104 |    0.0277 |              0.0172 |              0.0027 |                      -0.1621 |                         -0.1663 |                         -0.0473 |                0.0174 |               0.3947 |                 8 |  84 |
| HoT test        | Persistence                    |           0.0251 |   0.0143 |    0.0412 |              0.025  |              0.0025 |                       0.1251 |                          0.0678 |                          0.5279 |               -0.4351 |               0.5724 |                 8 |  84 |
| HoT test        | Own mean to date               |           0.0197 |   0.0103 |    0.035  |              0.0189 |              0.0032 |                       0.049  |                          0.107  |                          0.4757 |               -0.1229 |               0.4408 |                 8 |  84 |
| HoT test        | Fleet mean to date             |           0.0175 |   0.011  |    0.028  |              0.0174 |              0.0026 |                     nan      |                        nan      |                        nan      |                0      |               0.3273 |                 8 |  84 |
| HoT test        | Ordinal logit on the facts     |           0.0167 |   0.01   |    0.0273 |              0.0169 |              0.0024 |                       0.0819 |                         -0.0074 |                          0.416  |                0.0477 |               0.3964 |                 8 |  84 |
| HoT test        | Gradient boosting on the facts |           0.0201 |   0.0127 |    0.0315 |              0.0195 |              0.0054 |                      -0.088  |                         -0.0799 |                          0.2801 |               -0.1464 |               0.3536 |                 8 |  84 |
| Kelmarsh        | LLM rating + link              |           0.0196 |   0.011  |    0.0292 |              0.0198 |              0.0097 |                      -0.3388 |                         -0.0939 |                         -0.2327 |               -0.0179 |               0.4122 |                 7 |  42 |
| Kelmarsh        | Persistence                    |           0.028  |   0.0158 |    0.0428 |              0.0271 |              0.0042 |                       0.249  |                         -0.0857 |                          0.8286 |               -0.4527 |               0.249  |                 7 |  42 |
| Kelmarsh        | Own mean to date               |           0.0183 |   0.0108 |    0.027  |              0.0179 |              0.0035 |                       0.5347 |                         -0.0286 |                          0.8286 |                0.0505 |               0.4571 |                 7 |  42 |
| Kelmarsh        | Fleet mean to date             |           0.0193 |   0.0122 |    0.0272 |              0.0175 |              0.0051 |                     nan      |                        nan      |                        nan      |                0      |               0.598  |                 7 |  42 |
| Kelmarsh        | Ordinal logit on the facts     |           0.0194 |   0.0115 |    0.0281 |              0.0198 |              0.0094 |                      -0.1184 |                         -0.0857 |                          0.0449 |               -0.0036 |               0.4224 |                 7 |  42 |
| Kelmarsh        | Gradient boosting on the facts |           0.0217 |   0.0153 |    0.0286 |              0.0224 |              0.0109 |                      -0.1347 |                         -0.0041 |                         -0.0043 |               -0.126  |               0.3082 |                 7 |  42 |

### LLM minus each baseline, absolute error of the full-output share (negative = LLM better; Wilcoxon on per-turbine means; Holm within subset)
| subset   | comparison                               |   difference |   CI low |   CI high |   relative |      p |   rank-biserial |   turbines tested |   Holm p |
|:---------|:-----------------------------------------|-------------:|---------:|----------:|-----------:|-------:|----------------:|------------------:|---------:|
| HoT test | LLM minus persistence                    |      -0.0079 |  -0.0137 |   -0.0035 |    -0.3153 | 0.0001 |         -0.8788 |                21 |   0.0005 |
| HoT test | LLM minus own mean to date               |      -0.0025 |  -0.0078 |    0.0007 |    -0.1249 | 0.7079 |         -0.0996 |                21 |   1      |
| HoT test | LLM minus fleet mean to date             |      -0.0003 |  -0.0013 |    0.0007 |    -0.0174 | 0.5854 |         -0.1429 |                21 |   1      |
| HoT test | LLM minus ordinal logit on the facts     |       0.0005 |  -0.0003 |    0.0013 |     0.0319 | 0.2029 |          0.3247 |                21 |   0.6088 |
| HoT test | LLM minus gradient boosting on the facts |      -0.0029 |  -0.0052 |   -0.0008 |    -0.1429 | 0.0263 |         -0.5498 |                21 |   0.1053 |
| Kelmarsh | LLM minus persistence                    |      -0.0084 |  -0.0154 |   -0.0038 |    -0.2993 | 0.0312 |         -1      |                 6 |   0.1562 |
| Kelmarsh | LLM minus own mean to date               |       0.0013 |  -0.0013 |    0.0046 |     0.072  | 0.8438 |          0.1429 |                 6 |   1      |
| Kelmarsh | LLM minus fleet mean to date             |       0.0003 |  -0.0016 |    0.0021 |     0.0179 | 0.6875 |          0.2381 |                 6 |   1      |
| Kelmarsh | LLM minus ordinal logit on the facts     |       0.0003 |  -0.001  |    0.0018 |     0.0142 | 1      |          0.0476 |                 6 |   1      |
| Kelmarsh | LLM minus gradient boosting on the facts |      -0.0021 |  -0.0055 |    0.0012 |    -0.096  | 0.5625 |         -0.3333 |                 6 |   1      |

## RQ2b: IT2 bands for next year's full-output share (turbine level)
Band = alpha-cut at 0.5 of the rating's IT2 number through the frozen link; interval score with gamma = 0.5 (lower is better). it2_xai widens each wording's triangle by lambda x U; it2_const gives every wording of the window one U, chosen so that the mean band width equals that of it2_xai (same width, no per-judgment information); it2_screen keeps the wordings at or below the q-th percentile of U in the window (Definition 2); it2_screen_rand keeps the same number per turbine at random (exact expectation over all subsets). lambda and q were chosen per explainer on the development years, as the values at which the explanation-aware band most improved on its control:
| explainer              |   lambda (development) |   audit percentile q (development) |
|:-----------------------|-----------------------:|-----------------------------------:|
| KernelSHAP, 32 samples |                      1 |                                0.8 |
| Self-rationale         |                      1 |                                0.7 |

|                                               |   ('abs_err', 'HoT test') |   ('abs_err', 'Kelmarsh') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('score', 'HoT test') |   ('score', 'Kelmarsh') |   ('width', 'HoT test') |   ('width', 'Kelmarsh') |
|:----------------------------------------------|--------------------------:|--------------------------:|---------------------------:|---------------------------:|------------------------:|------------------------:|------------------------:|------------------------:|
| ('crisp', '')                                 |                    0.0172 |                    0.0196 |                     0      |                     0      |                  0.0689 |                  0.0786 |                  0      |                  0      |
| ('it2_const', 'KernelSHAP, 32 samples')       |                    0.017  |                    0.0195 |                     0.2738 |                     0.4524 |                  0.0614 |                  0.0703 |                  0.0151 |                  0.0143 |
| ('it2_const', 'Self-rationale')               |                    0.0171 |                    0.0195 |                     0.2619 |                     0.4524 |                  0.062  |                  0.0705 |                  0.0144 |                  0.0137 |
| ('it2_plain', '')                             |                    0.0171 |                    0.0195 |                     0.2619 |                     0.4524 |                  0.062  |                  0.0705 |                  0.0144 |                  0.0137 |
| ('it2_screen', 'KernelSHAP, 32 samples')      |                    0.0174 |                    0.0198 |                     0.25   |                     0.3571 |                  0.0631 |                  0.072  |                  0.0135 |                  0.0123 |
| ('it2_screen', 'Self-rationale')              |                    0.0171 |                    0.0195 |                     0.2619 |                     0.4524 |                  0.062  |                  0.0705 |                  0.0144 |                  0.0137 |
| ('it2_screen_rand', 'KernelSHAP, 32 samples') |                    0.0171 |                    0.0196 |                     0.246  |                     0.3889 |                  0.062  |                  0.0715 |                  0.0132 |                  0.0121 |
| ('it2_screen_rand', 'Self-rationale')         |                    0.0171 |                    0.0195 |                     0.2619 |                     0.4524 |                  0.062  |                  0.0705 |                  0.0144 |                  0.0137 |
| ('it2_xai', 'KernelSHAP, 32 samples')         |                    0.017  |                    0.0195 |                     0.2738 |                     0.4524 |                  0.0613 |                  0.0703 |                  0.0151 |                  0.0143 |
| ('it2_xai', 'Self-rationale')                 |                    0.0171 |                    0.0195 |                     0.2619 |                     0.4524 |                  0.062  |                  0.0705 |                  0.0144 |                  0.0137 |
| ('prob_mc', '')                               |                    0.0175 |                    0.0197 |                     0.2024 |                     0.1905 |                  0.0649 |                  0.0726 |                  0.0068 |                  0.0068 |
| ('t1', '')                                    |                    0.0169 |                    0.0195 |                     0.2262 |                     0.3333 |                  0.0623 |                  0.0714 |                  0.0104 |                  0.0098 |

### Explanation-aware against its control (turbine level; negative = explanations help; intervals by turbine; Holm within each subset and comparison)
| subset   | comparison                       | explainer              |   difference |   relative |   CI low |   CI high |   relative CI low |   relative CI high |        p |   rank-biserial |   n |   turbines tested |   units differing |   Holm p |
|:---------|:---------------------------------|:-----------------------|-------------:|-----------:|---------:|----------:|------------------:|-------------------:|---------:|----------------:|----:|------------------:|------------------:|---------:|
| HoT test | it2_xai minus it2_const          | KernelSHAP, 32 samples |      -0.0001 |    -0.0011 |  -0.0002 |    0.0001 |           -0.0032 |             0.0008 |   0.3205 |         -0.2554 |  84 |                21 |                80 |   0.3205 |
| HoT test | it2_xai minus it2_const          | Self-rationale         |       0      |     0      |   0      |    0      |            0      |             0      | nan      |        nan      |  84 |                 0 |                 0 | nan      |
| HoT test | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |       0.001  |     0.0164 |   0.0001 |    0.002  |            0.0022 |             0.0318 |   0.0888 |          0.4286 |  84 |                21 |                40 |   0.0888 |
| HoT test | it2_screen minus it2_screen_rand | Self-rationale         |       0      |     0      |   0      |    0      |            0      |             0      | nan      |        nan      |  84 |                 0 |                 0 | nan      |
| Kelmarsh | it2_xai minus it2_const          | KernelSHAP, 32 samples |       0      |     0.0002 |  -0.0001 |    0.0002 |           -0.0016 |             0.0023 |   1      |          0.0476 |  42 |                 6 |                37 |   1      |
| Kelmarsh | it2_xai minus it2_const          | Self-rationale         |       0      |     0      |  -0      |    0      |           -0      |             0      | nan      |        nan      |  42 |                 0 |                 0 | nan      |
| Kelmarsh | it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |       0.0004 |     0.0057 |  -0.001  |    0.0017 |           -0.0143 |             0.0235 |   0.6875 |          0.2381 |  42 |                 6 |                23 |   0.6875 |
| Kelmarsh | it2_screen minus it2_screen_rand | Self-rationale         |       0      |     0      |   0      |    0      |            0      |             0      | nan      |        nan      |  42 |                 0 |                 0 | nan      |

### Sensitivity to the alpha-cut of the band (test subsets, frozen lambda and q)
|   alpha | subset   | explainer              |   widening minus control |   gate minus random |   widening, relative |   gate, relative |
|--------:|:---------|:-----------------------|-------------------------:|--------------------:|---------------------:|-----------------:|
|    0.25 | HoT test | KernelSHAP, 32 samples |                  -0.0001 |              0.001  |              -0.0016 |           0.0158 |
|    0.25 | HoT test | Self-rationale         |                   0      |              0      |               0      |           0      |
|    0.25 | Kelmarsh | KernelSHAP, 32 samples |                  -0.0001 |              0.0004 |              -0.0008 |           0.0057 |
|    0.25 | Kelmarsh | Self-rationale         |                   0      |              0      |               0      |           0      |
|    0.75 | HoT test | KernelSHAP, 32 samples |                  -0      |              0.0013 |              -0.0004 |           0.0199 |
|    0.75 | HoT test | Self-rationale         |                   0      |              0      |               0      |           0      |
|    0.75 | Kelmarsh | KernelSHAP, 32 samples |                   0      |              0.0006 |               0.0001 |           0.0082 |
|    0.75 | Kelmarsh | Self-rationale         |                   0      |              0      |               0      |           0      |

### Sensitivity on the test subsets (mean interval score, own minus control, at every lambda and q)
|                 |   ('HoT test', 'KernelSHAP, 32 samples') |   ('HoT test', 'Self-rationale') |   ('Kelmarsh', 'KernelSHAP, 32 samples') |   ('Kelmarsh', 'Self-rationale') |
|:----------------|-----------------------------------------:|---------------------------------:|-----------------------------------------:|---------------------------------:|
| ('lambda', 0.5) |                                  -0      |                                0 |                                   0      |                                0 |
| ('lambda', 1.0) |                                  -0.0001 |                                0 |                                   0      |                                0 |
| ('lambda', 2.0) |                                  -0.0001 |                                0 |                                   0      |                                0 |
| ('lambda', 4.0) |                                  -0.0001 |                                0 |                                  -0.0002 |                                0 |
| ('q', 0.5)      |                                   0.001  |                                0 |                                  -0.0005 |                                0 |
| ('q', 0.6)      |                                   0.002  |                                0 |                                  -0.0009 |                                0 |
| ('q', 0.7)      |                                   0.0011 |                                0 |                                  -0.0007 |                                0 |
| ('q', 0.8)      |                                   0.001  |                                0 |                                   0.0004 |                                0 |
| ('q', 0.9)      |                                   0.0004 |                                0 |                                   0.0009 |                                0 |

### Share of each wording admitted by the gate (all years)
| explainer              |     0 |     1 |    2 |
|:-----------------------|------:|------:|-----:|
| KernelSHAP, 32 samples | 0.801 | 0.753 | 0.84 |
| Self-rationale         | 1     | 1     | 1    |

## RQ2b: plant availability next year at a demand of 90% of the expected plant output (descriptive: 16 plant-years)
Truth = observed plant availability on plant-valid intervals; score_vs_ugf_truth uses the UGF of the measured shares instead. The width-matched control is matched on the plant band width; random removal is the exact mean over all combinations (point estimate from all of them or 50 random ones).
|                                               |   ('abs_err', 'HoT development') |   ('abs_err', 'HoT test') |   ('abs_err', 'Kelmarsh') |   ('hit_rate', 'HoT development') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('score', 'HoT development') |   ('score', 'HoT test') |   ('score', 'Kelmarsh') |   ('width', 'HoT development') |   ('width', 'HoT test') |   ('width', 'Kelmarsh') |
|:----------------------------------------------|---------------------------------:|--------------------------:|--------------------------:|----------------------------------:|---------------------------:|---------------------------:|-------------------------------:|------------------------:|------------------------:|-------------------------------:|------------------------:|------------------------:|
| ('crisp', '')                                 |                           0.0055 |                    0.014  |                    0.0796 |                             0     |                        0   |                     0      |                         0.022  |                  0.0562 |                  0.3183 |                         0      |                  0      |                  0      |
| ('history mean', '')                          |                           0.0048 |                    0.0144 |                    0.0831 |                             0     |                        0   |                     0      |                         0.0191 |                  0.0577 |                  0.3323 |                         0      |                  0      |                  0      |
| ('it2_const', 'KernelSHAP, 32 samples')       |                           0.0041 |                    0.0126 |                    0.0815 |                             0.8   |                        0.5 |                     0.1429 |                         0.0186 |                  0.0481 |                  0.2682 |                         0.0178 |                  0.0183 |                  0.0595 |
| ('it2_const', 'Self-rationale')               |                           0.0037 |                    0.0134 |                    0.0817 |                             0.8   |                        0.5 |                     0.1429 |                         0.0182 |                  0.0484 |                  0.27   |                         0.017  |                  0.0175 |                  0.0569 |
| ('it2_plain', '')                             |                           0.0037 |                    0.0134 |                    0.0817 |                             0.8   |                        0.5 |                     0.1429 |                         0.0182 |                  0.0484 |                  0.27   |                         0.017  |                  0.0175 |                  0.0569 |
| ('it2_screen', 'KernelSHAP, 32 samples')      |                           0.0039 |                    0.0125 |                    0.0829 |                             0.8   |                        0.5 |                     0.1429 |                         0.0174 |                  0.0478 |                  0.2811 |                         0.016  |                  0.0166 |                  0.051  |
| ('it2_screen', 'Self-rationale')              |                           0.0037 |                    0.0134 |                    0.0817 |                             0.8   |                        0.5 |                     0.1429 |                         0.0182 |                  0.0484 |                  0.27   |                         0.017  |                  0.0175 |                  0.0569 |
| ('it2_screen_rand', 'KernelSHAP, 32 samples') |                           0.0038 |                    0.0131 |                    0.0813 |                             0.772 |                        0.5 |                     0.1429 |                         0.0173 |                  0.0495 |                  0.2761 |                         0.0156 |                  0.0157 |                  0.0505 |
| ('it2_screen_rand', 'Self-rationale')         |                           0.0037 |                    0.0134 |                    0.0817 |                             0.8   |                        0.5 |                     0.1429 |                         0.0182 |                  0.0484 |                  0.27   |                         0.017  |                  0.0175 |                  0.0569 |
| ('it2_xai', 'KernelSHAP, 32 samples')         |                           0.0046 |                    0.0125 |                    0.0814 |                             0.8   |                        0.5 |                     0.1429 |                         0.0186 |                  0.0481 |                  0.268  |                         0.0178 |                  0.0183 |                  0.0595 |
| ('it2_xai', 'Self-rationale')                 |                           0.0037 |                    0.0134 |                    0.0817 |                             0.8   |                        0.5 |                     0.1429 |                         0.0182 |                  0.0484 |                  0.27   |                         0.017  |                  0.0175 |                  0.0569 |
| ('persistence', '')                           |                           0.0073 |                    0.0134 |                    0.0919 |                             0     |                        0   |                     0      |                         0.029  |                  0.0536 |                  0.3677 |                         0      |                  0      |                  0      |
| ('prob_mc', '')                               |                           0.0052 |                    0.0138 |                    0.0798 |                             0.2   |                        0   |                     0      |                         0.0192 |                  0.0534 |                  0.3083 |                         0.0018 |                  0.0018 |                  0.0108 |
| ('t1', '')                                    |                           0.004  |                    0.0133 |                    0.0799 |                             0.6   |                        0.5 |                     0.1429 |                         0.0172 |                  0.0516 |                  0.2817 |                         0.0117 |                  0.012  |                  0.0409 |

### Explanation-aware minus control at plant level (descriptive)
| comparison                       | explainer              |   HoT development |   HoT test |   Kelmarsh |
|:---------------------------------|:-----------------------|------------------:|-----------:|-----------:|
| it2_screen minus it2_screen_rand | KernelSHAP, 32 samples |            0.0001 |    -0.0018 |     0.005  |
| it2_screen minus it2_screen_rand | Self-rationale         |            0      |     0      |     0      |
| it2_xai minus it2_const          | KernelSHAP, 32 samples |            0      |     0      |    -0.0002 |
| it2_xai minus it2_const          | Self-rationale         |           -0      |     0      |     0      |

## RQ2c: which turbine to overhaul first (descriptive)
True gain of a turbine = plant availability gained next year if it had run like that year's best turbine (a gain can be negative when the best turbine by full-output share stopped more). Each predictor picks the turbine with the largest estimated gain; regret_pp = true gain of the best choice minus that of the chosen turbine, in percentage points of availability, averaged over the plant-years; relative to random = that mean divided by the mean regret of a random choice; rank_corr = Spearman of estimated and true gains.
| predictor                                             |   ('hit_rate', 'HoT development') |   ('hit_rate', 'HoT test') |   ('hit_rate', 'Kelmarsh') |   ('rank_corr', 'HoT development') |   ('rank_corr', 'HoT test') |   ('rank_corr', 'Kelmarsh') |   ('regret relative to random', 'HoT development') |   ('regret relative to random', 'HoT test') |   ('regret relative to random', 'Kelmarsh') |   ('regret_pp', 'HoT development') |   ('regret_pp', 'HoT test') |   ('regret_pp', 'Kelmarsh') |
|:------------------------------------------------------|----------------------------------:|---------------------------:|---------------------------:|-----------------------------------:|----------------------------:|----------------------------:|---------------------------------------------------:|--------------------------------------------:|--------------------------------------------:|-----------------------------------:|----------------------------:|----------------------------:|
| Gradient boosting on the facts                        |                             0.6   |                      0     |                      0.143 |                              0.538 |                      -0.067 |                      -0.004 |                                              0.133 |                                       1.133 |                                       1.127 |                              0.047 |                       0.945 |                       4     |
| LLM gated by KernelSHAP, 32 samples                   |                             0     |                      0.25  |                      0     |                              0.123 |                      -0.268 |                      -0.078 |                                              1.142 |                                       0.129 |                                       1.316 |                              0.408 |                       0.108 |                       4.672 |
| LLM gated by Self-rationale                           |                             0     |                      0.25  |                      0     |                              0.059 |                      -0.191 |                      -0.11  |                                              1.144 |                                       0.129 |                                       1.341 |                              0.409 |                       0.108 |                       4.761 |
| LLM rating (IT2 centroid)                             |                             0     |                      0.25  |                      0     |                              0.059 |                      -0.191 |                      -0.11  |                                              1.144 |                                       0.129 |                                       1.341 |                              0.409 |                       0.108 |                       4.761 |
| LLM, random removal matched to KernelSHAP, 32 samples |                             0     |                      0.25  |                      0     |                              0.05  |                      -0.146 |                      -0.049 |                                              1.13  |                                       0.133 |                                       1.331 |                              0.404 |                       0.111 |                       4.726 |
| LLM, random removal matched to Self-rationale         |                             0     |                      0.25  |                      0     |                              0.059 |                      -0.191 |                      -0.11  |                                              1.144 |                                       0.129 |                                       1.341 |                              0.409 |                       0.108 |                       4.761 |
| Ordinal logit on the facts                            |                             0.2   |                      0     |                      0.143 |                              0.167 |                       0.03  |                      -0.086 |                                              0.932 |                                       1.046 |                                       0.909 |                              0.333 |                       0.872 |                       3.228 |
| Own mean to date                                      |                             0.2   |                      0.25  |                      0     |                              0.025 |                       0.01  |                      -0.029 |                                              0.959 |                                       0.142 |                                       1.043 |                              0.343 |                       0.118 |                       3.704 |
| Persistence                                           |                             0     |                      0.25  |                      0     |                             -0.002 |                       0.111 |                      -0.086 |                                              1.052 |                                       0.129 |                                       1.202 |                              0.376 |                       0.108 |                       4.268 |
| Random choice                                         |                             0.048 |                      0.048 |                      0.167 |                              0     |                       0     |                       0     |                                              1     |                                       1     |                                       1     |                              0.358 |                       0.834 |                       3.55  |
