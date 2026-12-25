# Further numbers on deletion and the neutral twins (exploratory)

Written by tools/analyze_checks_more.py after the planned results had been opened.

## C6 Weight of each sentence

| LLM              | explainer      | sentence    |   mean share |   mean size |   mean signed score |
|:-----------------|:---------------|:------------|-------------:|------------:|--------------------:|
| Qwen3-4B         | Deletion       | derated_pct |       0.1495 |      0.0491 |             -0.0180 |
| Qwen3-4B         | Deletion       | fault_stops |       0.2520 |      0.0781 |             -0.0602 |
| Qwen3-4B         | Deletion       | gear_oil_t  |       0.0880 |      0.0328 |              0.0161 |
| Qwen3-4B         | Deletion       | gen_bear_t  |       0.1005 |      0.0375 |              0.0209 |
| Qwen3-4B         | Deletion       | hub_height  |       0.0808 |      0.0303 |              0.0233 |
| Qwen3-4B         | Deletion       | site_id     |       0.0695 |      0.0249 |              0.0052 |
| Qwen3-4B         | Deletion       | stopped_h   |       0.1725 |      0.0566 |             -0.0262 |
| Qwen3-4B         | Deletion       | transf_t    |       0.0872 |      0.0338 |              0.0123 |
| Qwen3-4B         | Shapley values | derated_pct |       0.1868 |      0.0843 |             -0.0795 |
| Qwen3-4B         | Shapley values | fault_stops |       0.2950 |      0.1393 |             -0.1379 |
| Qwen3-4B         | Shapley values | gear_oil_t  |       0.0589 |      0.0275 |              0.0204 |
| Qwen3-4B         | Shapley values | gen_bear_t  |       0.0822 |      0.0379 |              0.0301 |
| Qwen3-4B         | Shapley values | hub_height  |       0.0556 |      0.0250 |              0.0247 |
| Qwen3-4B         | Shapley values | site_id     |       0.0231 |      0.0106 |              0.0058 |
| Qwen3-4B         | Shapley values | stopped_h   |       0.2421 |      0.1103 |             -0.1072 |
| Qwen3-4B         | Shapley values | transf_t    |       0.0562 |      0.0260 |              0.0190 |
| Qwen3-8B (4-bit) | Deletion       | derated_pct |       0.1239 |      0.0663 |             -0.0160 |
| Qwen3-8B (4-bit) | Deletion       | fault_stops |       0.1991 |      0.1204 |             -0.1125 |
| Qwen3-8B (4-bit) | Deletion       | gear_oil_t  |       0.0995 |      0.0544 |              0.0237 |
| Qwen3-8B (4-bit) | Deletion       | gen_bear_t  |       0.1078 |      0.0561 |              0.0245 |
| Qwen3-8B (4-bit) | Deletion       | hub_height  |       0.0895 |      0.0436 |              0.0202 |
| Qwen3-8B (4-bit) | Deletion       | site_id     |       0.0847 |      0.0421 |              0.0054 |
| Qwen3-8B (4-bit) | Deletion       | stopped_h   |       0.1980 |      0.1143 |             -0.1016 |
| Qwen3-8B (4-bit) | Deletion       | transf_t    |       0.0975 |      0.0521 |              0.0008 |
| Qwen3-8B (4-bit) | Shapley values | derated_pct |       0.0891 |      0.0541 |             -0.0112 |
| Qwen3-8B (4-bit) | Shapley values | fault_stops |       0.2963 |      0.1959 |             -0.1910 |
| Qwen3-8B (4-bit) | Shapley values | gear_oil_t  |       0.0853 |      0.0530 |              0.0396 |
| Qwen3-8B (4-bit) | Shapley values | gen_bear_t  |       0.0896 |      0.0548 |              0.0411 |
| Qwen3-8B (4-bit) | Shapley values | hub_height  |       0.0740 |      0.0433 |              0.0059 |
| Qwen3-8B (4-bit) | Shapley values | site_id     |       0.0736 |      0.0434 |             -0.0068 |
| Qwen3-8B (4-bit) | Shapley values | stopped_h   |       0.2088 |      0.1321 |             -0.1243 |
| Qwen3-8B (4-bit) | Shapley values | transf_t    |       0.0833 |      0.0513 |              0.0144 |
| Phi-3.5-mini     | Deletion       | derated_pct |       0.1612 |      0.0537 |             -0.0025 |
| Phi-3.5-mini     | Deletion       | fault_stops |       0.1623 |      0.0549 |             -0.0137 |
| Phi-3.5-mini     | Deletion       | gear_oil_t  |       0.0983 |      0.0328 |              0.0048 |
| Phi-3.5-mini     | Deletion       | gen_bear_t  |       0.1294 |      0.0427 |              0.0020 |
| Phi-3.5-mini     | Deletion       | hub_height  |       0.0953 |      0.0309 |              0.0082 |
| Phi-3.5-mini     | Deletion       | site_id     |       0.0921 |      0.0307 |              0.0151 |
| Phi-3.5-mini     | Deletion       | stopped_h   |       0.1468 |      0.0486 |             -0.0296 |
| Phi-3.5-mini     | Deletion       | transf_t    |       0.1145 |      0.0389 |              0.0011 |
| Phi-3.5-mini     | Shapley values | derated_pct |       0.1541 |      0.0752 |             -0.0565 |
| Phi-3.5-mini     | Shapley values | fault_stops |       0.1837 |      0.0894 |             -0.0630 |
| Phi-3.5-mini     | Shapley values | gear_oil_t  |       0.0763 |      0.0370 |              0.0189 |
| Phi-3.5-mini     | Shapley values | gen_bear_t  |       0.1299 |      0.0634 |             -0.0126 |
| Phi-3.5-mini     | Shapley values | hub_height  |       0.0386 |      0.0179 |              0.0142 |
| Phi-3.5-mini     | Shapley values | site_id     |       0.0412 |      0.0192 |              0.0178 |
| Phi-3.5-mini     | Shapley values | stopped_h   |       0.2557 |      0.1210 |             -0.1150 |
| Phi-3.5-mini     | Shapley values | transf_t    |       0.1204 |      0.0589 |             -0.0255 |
| Granite-3.3-2B   | Deletion       | derated_pct |       0.1237 |      0.0519 |              0.0264 |
| Granite-3.3-2B   | Deletion       | fault_stops |       0.3477 |      0.1166 |             -0.1144 |
| Granite-3.3-2B   | Deletion       | gear_oil_t  |       0.0868 |      0.0373 |              0.0153 |
| Granite-3.3-2B   | Deletion       | gen_bear_t  |       0.0856 |      0.0351 |              0.0139 |
| Granite-3.3-2B   | Deletion       | hub_height  |       0.0705 |      0.0290 |              0.0233 |
| Granite-3.3-2B   | Deletion       | site_id     |       0.0635 |      0.0257 |              0.0099 |
| Granite-3.3-2B   | Deletion       | stopped_h   |       0.1401 |      0.0536 |             -0.0179 |
| Granite-3.3-2B   | Deletion       | transf_t    |       0.0821 |      0.0351 |              0.0204 |
| Granite-3.3-2B   | Shapley values | derated_pct |       0.1571 |      0.0696 |              0.0259 |
| Granite-3.3-2B   | Shapley values | fault_stops |       0.2808 |      0.1163 |             -0.1163 |
| Granite-3.3-2B   | Shapley values | gear_oil_t  |       0.0475 |      0.0205 |             -0.0007 |
| Granite-3.3-2B   | Shapley values | gen_bear_t  |       0.0696 |      0.0297 |             -0.0179 |
| Granite-3.3-2B   | Shapley values | hub_height  |       0.1999 |      0.0790 |              0.0790 |
| Granite-3.3-2B   | Shapley values | site_id     |       0.0424 |      0.0176 |             -0.0037 |
| Granite-3.3-2B   | Shapley values | stopped_h   |       0.1292 |      0.0559 |             -0.0207 |
| Granite-3.3-2B   | Shapley values | transf_t    |       0.0734 |      0.0307 |              0.0170 |

## C7 Order of seven methods

| LLM            | subset          |   Shapley, exact |   KernelSHAP, 32 samples |   Saliency |   Input x gradient |   Attention |   Self-rationale |   Deletion |
|:---------------|:----------------|-----------------:|-------------------------:|-----------:|-------------------:|------------:|-----------------:|-----------:|
| Qwen3-4B       | HoT development |           1.0000 |                   3.0000 |     5.0000 |             6.0000 |      7.0000 |           4.0000 |     2.0000 |
| Qwen3-4B       | HoT test        |           1.0000 |                   3.0000 |     5.0000 |             6.0000 |      7.0000 |           4.0000 |     2.0000 |
| Qwen3-4B       | Kelmarsh        |           1.0000 |                   2.0000 |     5.0000 |             7.0000 |      6.0000 |           4.0000 |     3.0000 |
| Phi-3.5-mini   | HoT development |           2.0000 |                   3.0000 |     4.0000 |             6.0000 |      7.0000 |           5.0000 |     1.0000 |
| Phi-3.5-mini   | HoT test        |           2.0000 |                   3.0000 |     4.0000 |             6.0000 |      7.0000 |           5.0000 |     1.0000 |
| Phi-3.5-mini   | Kelmarsh        |           2.0000 |                   3.0000 |     4.0000 |             6.0000 |      7.0000 |           5.0000 |     1.0000 |
| Granite-3.3-2B | HoT development |           2.0000 |                   3.0000 |     4.0000 |             5.0000 |      7.0000 |           6.0000 |     1.0000 |
| Granite-3.3-2B | HoT test        |           2.0000 |                   3.0000 |     4.0000 |             5.0000 |      7.0000 |           6.0000 |     1.0000 |
| Granite-3.3-2B | Kelmarsh        |           2.0000 |                   3.0000 |     5.0000 |             6.0000 |      7.0000 |           4.0000 |     1.0000 |

## C8 Deletion in the twins

| LLM              | explainer   |   AUROC |   AUROC CI low |   AUROC CI high |   AUROC per token |   AUROC per token CI low |   AUROC per token CI high |   in the top three, 0 facts |   in the top three, 0 facts CI low |   in the top three, 0 facts CI high |   in the top three, 1 facts |   in the top three, 1 facts CI low |   in the top three, 1 facts CI high |   in the top three, 2 facts |   in the top three, 2 facts CI low |   in the top three, 2 facts CI high |   weight, own sentence |   weight, other turbine |   pairs |   own ranked above other |   own ranked above other CI low |   own ranked above other CI high |   own ahead per token |   own ahead per token CI low |   own ahead per token CI high |   V with c, 1 facts |   V with c, 1 facts CI low |   V with c, 1 facts CI high |   V with c, 2 facts |   V with c, 2 facts CI low |   V with c, 2 facts CI high |
|:-----------------|:------------|--------:|---------------:|----------------:|------------------:|-------------------------:|--------------------------:|----------------------------:|-----------------------------------:|------------------------------------:|----------------------------:|-----------------------------------:|------------------------------------:|----------------------------:|-----------------------------------:|------------------------------------:|-----------------------:|------------------------:|--------:|-------------------------:|--------------------------------:|---------------------------------:|----------------------:|-----------------------------:|------------------------------:|--------------------:|---------------------------:|----------------------------:|--------------------:|---------------------------:|----------------------------:|
| Qwen3-4B         | Deletion    |  0.5700 |         0.5285 |          0.6135 |            0.5251 |                   0.4791 |                    0.5689 |                      0.3636 |                             0.3030 |                              0.4286 |                      0.3290 |                             0.2641 |                              0.3939 |                      0.5584 |                             0.4977 |                              0.6190 |                 0.1876 |                  0.0994 |     693 |                   0.6277 |                          0.5887 |                           0.6667 |                0.6797 |                       0.6450 |                        0.7143 |              0.4845 |                     0.3559 |                      0.5935 |              0.4315 |                     0.3265 |                      0.5426 |
| Qwen3-8B (4-bit) | Deletion    |  0.6216 |         0.5873 |          0.6557 |            0.5787 |                   0.5446 |                    0.6134 |                      0.3896 |                             0.3420 |                              0.4372 |                      0.4156 |                             0.3505 |                              0.4848 |                      0.6580 |                             0.6061 |                              0.7100 |                 0.1690 |                  0.1424 |     693 |                   0.5584 |                          0.5238 |                           0.5946 |                0.6032 |                       0.5657 |                        0.6378 |              0.5505 |                     0.4501 |                      0.6459 |              0.3302 |                     0.2219 |                      0.4425 |
| Phi-3.5-mini     | Deletion    |  0.6083 |         0.5678 |          0.6475 |            0.5396 |                   0.4961 |                    0.5807 |                      0.4719 |                             0.4286 |                              0.5196 |                      0.4848 |                             0.4329 |                              0.5455 |                      0.6364 |                             0.5801 |                              0.6926 |                 0.1609 |                  0.1205 |     693 |                   0.5830 |                          0.5498 |                           0.6133 |                0.6623 |                       0.6277 |                        0.6926 |              0.3719 |                     0.2452 |                      0.4820 |              0.3076 |                     0.2009 |                      0.4148 |
| Granite-3.3-2B   | Deletion    |  0.6381 |         0.6040 |          0.6732 |            0.5818 |                   0.5457 |                    0.6186 |                      0.3333 |                             0.2771 |                              0.3896 |                      0.4026 |                             0.3247 |                              0.4848 |                      0.5758 |                             0.5152 |                              0.6364 |                 0.1857 |                  0.1128 |     693 |                   0.6003 |                          0.5685 |                           0.6349 |                0.6710 |                       0.6349 |                        0.7056 |              0.4719 |                     0.3538 |                      0.5766 |              0.3492 |                     0.2471 |                      0.4369 |

## C9 Deletion minus exact Shapley values, correlation with d*, by number of facts

| LLM            | credit         | minus          |   1 fact |   1 fact CI low |   1 fact CI high |   2 facts |   2 facts CI low |   2 facts CI high |   mean of both |   mean of both CI low |   mean of both CI high |
|:---------------|:---------------|:---------------|---------:|----------------:|-----------------:|----------:|-----------------:|------------------:|---------------:|----------------------:|-----------------------:|
| Qwen3-4B       | Deletion       | Shapley, exact |  -0.0441 |         -0.1211 |           0.0331 |   -0.0933 |          -0.1661 |           -0.0105 |        -0.0687 |               -0.1173 |                -0.0174 |
| Qwen3-4B       | Joint deletion | Shapley, exact |  -0.0441 |         -0.1211 |           0.0331 |    0.0327 |          -0.0511 |            0.1300 |        -0.0057 |               -0.0605 |                 0.0495 |
| Phi-3.5-mini   | Deletion       | Shapley, exact |   0.0499 |         -0.0502 |           0.1627 |   -0.1188 |          -0.2149 |           -0.0229 |        -0.0344 |               -0.0906 |                 0.0291 |
| Phi-3.5-mini   | Joint deletion | Shapley, exact |   0.0499 |         -0.0502 |           0.1627 |    0.0562 |          -0.0263 |            0.1339 |         0.0531 |               -0.0134 |                 0.1205 |
| Granite-3.3-2B | Deletion       | Shapley, exact |  -0.0022 |         -0.0903 |           0.0987 |   -0.1728 |          -0.2642 |           -0.0842 |        -0.0875 |               -0.1556 |                -0.0107 |
| Granite-3.3-2B | Joint deletion | Shapley, exact |  -0.0022 |         -0.0903 |           0.0987 |   -0.0122 |          -0.0807 |            0.0526 |        -0.0072 |               -0.0618 |                 0.0537 |

## C10 Does the verdict of the main comparison depend on the random numbers?

| LLM            |   lower limit, seed 0 |   upper limit, seed 0 |   smallest upper limit |   largest upper limit |   seeds whose interval excludes zero |   seeds |   all resamples, lower |   all resamples, upper |
|:---------------|----------------------:|----------------------:|-----------------------:|----------------------:|-------------------------------------:|--------:|-----------------------:|-----------------------:|
| Qwen3-4B       |               -0.1273 |               -0.0056 |                -0.0127 |               -0.0005 |                                   20 |      20 |                -0.1273 |                -0.0054 |
| Phi-3.5-mini   |               -0.1069 |                0.0495 |                 0.0407 |                0.0531 |                                    0 |      20 |                -0.1055 |                 0.0475 |
| Granite-3.3-2B |               -0.1729 |                0.0024 |                -0.0072 |                0.0061 |                                   14 |      20 |                -0.1741 |                -0.0014 |

## C11 Content step against neutral step

| LLM            |   content minus neutral step, at equal E |   CI low |   CI high |
|:---------------|-----------------------------------------:|---------:|----------:|
| Qwen3-4B       |                                   0.1277 |  -0.0015 |    0.2587 |
| Phi-3.5-mini   |                                   0.3026 |   0.1255 |    0.4552 |
| Granite-3.3-2B |                                   0.1105 |  -0.0439 |    0.2647 |

Kendall's W of the 9 rankings of seven methods: 0.9259; without Qwen3-4B: 0.9702, without Phi-3.5-mini: 0.9048, without Granite-3.3-2B: 0.9385
