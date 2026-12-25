# Positive control: misleading irrelevant sentences

The gate and widening tests of the control come from tools/analyze_journal.py and tools/analyze_journal_headroom.py run on the
misleading ratings with --bench data/journal_benchmark_misleading.json and the same --out. This script adds:
M1 the shift of the expected health E of each wording against the original report with the same wording, which is identical except
   for the two irrelevant sentences (the wording with no misleading sentence must reproduce the original rating), signed so that a
   positive shift goes the way the misleading sentences point (towards a worse rating when the other turbine is worse than the rated
   one, towards a better one otherwise); by the number of misleading sentences.
M2 whether the explanations saw them: the irrelevant share U of each explainer by the number of misleading sentences, the AUROC of U
   for telling the wordings with misleading sentences from the clean one, and the within-turbine-year Spearman correlation of U with
   the number of misleading sentences.
M3 the wording error (absolute error of each wording's own forecast through the frozen link of the main analysis) for the next-year and
   the current-year full-output share, by the number of misleading sentences.
Intervals resample whole turbines; p-values are Wilcoxon tests on per-turbine means, as in the main analysis.


Ratings: 693 misleading, 693 original; the clean wordings reproduce the original ratings within 0.00e+00 (largest |shift| at 0 misleading sentences).

## M1: shift of E (positive signed shift = the way the misleading sentences point)
| subset          |   misleading sentences |   wordings |   mean E |   mean shift |   mean |shift| |   mean signed shift |   CI low |   CI high |        p |   rank-biserial |   share moved the misleading way |   turbines tested |
|:----------------|-----------------------:|-----------:|---------:|-------------:|---------------:|--------------------:|---------:|----------:|---------:|----------------:|---------------------------------:|------------------:|
| all             |                      0 |        231 |   0.4293 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| all             |                      1 |        231 |   0.4023 |      -0.0057 |         0.0403 |              0.0056 |  -0.0018 |    0.0124 |   0.0859 |          0.381  |                           0.5584 |                27 |
| all             |                      2 |        231 |   0.3961 |      -0.0212 |         0.0626 |              0.0175 |   0.0023 |    0.0315 |   0.0319 |          0.4709 |                           0.5985 |                27 |
| HoT development |                      0 |        105 |   0.4291 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT development |                      1 |        105 |   0.4009 |      -0.0137 |         0.0389 |              0.0144 |   0.0016 |    0.0264 |   0.0239 |          0.5584 |                           0.619  |                21 |
| HoT development |                      2 |        105 |   0.3922 |      -0.0238 |         0.0642 |              0.0328 |   0.0074 |    0.0542 |   0.0215 |          0.581  |                           0.6508 |                20 |
| HoT test        |                      0 |         84 |   0.4195 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT test        |                      1 |         84 |   0.3931 |      -0.0015 |         0.0419 |             -0.0029 |  -0.0134 |    0.0066 |   0.9729 |         -0.013  |                           0.5238 |                21 |
| HoT test        |                      2 |         84 |   0.3816 |      -0.0224 |         0.0575 |              0.0058 |  -0.0135 |    0.0267 |   0.7854 |          0.0736 |                           0.6078 |                21 |
| Kelmarsh        |                      0 |         42 |   0.4497 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| Kelmarsh        |                      1 |         42 |   0.4243 |       0.0058 |         0.0409 |              0.001  |  -0.0135 |    0.0174 |   1      |         -0.0476 |                           0.4762 |                 6 |
| Kelmarsh        |                      2 |         42 |   0.4348 |      -0.0122 |         0.0688 |              0.0016 |  -0.0086 |    0.0114 |   0.5625 |          0.3333 |                           0.4348 |                 6 |

## M2: irrelevant share of each explainer
| subset          | explainer              |   U, 0 misleading |   U, 1 misleading |   U, 2 misleading |   AUROC (any misleading) |   Spearman with count, within turbine-years |
|:----------------|:-----------------------|------------------:|------------------:|------------------:|-------------------------:|--------------------------------------------:|
| all             | Shapley, exact         |            0.0772 |            0.1064 |            0.1258 |                   0.6689 |                                      0.3117 |
| all             | KernelSHAP, 32 samples |            0.1074 |            0.1329 |            0.1497 |                   0.6365 |                                      0.2251 |
| all             | Saliency               |            0.1035 |            0.1805 |            0.2425 |                   0.9183 |                                      0.7727 |
| all             | Input x gradient       |            0.0947 |            0.1566 |            0.2124 |                   0.7414 |                                      0.4762 |
| all             | Attention              |            0.2527 |            0.3575 |            0.3922 |                   0.742  |                                      0.4416 |
| all             | Self-rationale         |            0      |            0.0317 |            0.1356 |                   0.592  |                                      0.7067 |
| HoT development | Shapley, exact         |            0.081  |            0.1037 |            0.1307 |                   0.6625 |                                      0.3    |
| HoT development | KernelSHAP, 32 samples |            0.112  |            0.1249 |            0.1495 |                   0.6031 |                                      0.1905 |
| HoT development | Saliency               |            0.1053 |            0.1739 |            0.2378 |                   0.9039 |                                      0.7714 |
| HoT development | Input x gradient       |            0.1003 |            0.1499 |            0.1943 |                   0.6919 |                                      0.4095 |
| HoT development | Attention              |            0.2605 |            0.3552 |            0.4002 |                   0.7185 |                                      0.4476 |
| HoT development | Self-rationale         |            0      |            0.0413 |            0.1397 |                   0.6048 |                                      0.6995 |
| HoT test        | Shapley, exact         |            0.0733 |            0.1082 |            0.1201 |                   0.6742 |                                      0.3036 |
| HoT test        | KernelSHAP, 32 samples |            0.1103 |            0.1426 |            0.155  |                   0.6533 |                                      0.2202 |
| HoT test        | Saliency               |            0.1016 |            0.1896 |            0.2494 |                   0.9485 |                                      0.8155 |
| HoT test        | Input x gradient       |            0.0886 |            0.1526 |            0.2241 |                   0.7778 |                                      0.5476 |
| HoT test        | Attention              |            0.2428 |            0.3563 |            0.3809 |                   0.7652 |                                      0.4524 |
| HoT test        | Self-rationale         |            0      |            0.0159 |            0.1111 |                   0.5685 |                                      0.7154 |
| Kelmarsh        | Shapley, exact         |            0.0753 |            0.1098 |            0.1247 |                   0.6848 |                                      0.3571 |
| Kelmarsh        | KernelSHAP, 32 samples |            0.0901 |            0.1337 |            0.1394 |                   0.6927 |                                      0.3214 |
| Kelmarsh        | Saliency               |            0.1025 |            0.1788 |            0.2404 |                   0.8832 |                                      0.6905 |
| Kelmarsh        | Input x gradient       |            0.0926 |            0.1813 |            0.2344 |                   0.7823 |                                      0.5    |
| Kelmarsh        | Attention              |            0.2528 |            0.3658 |            0.3948 |                   0.7432 |                                      0.4048 |
| Kelmarsh        | Self-rationale         |            0      |            0.0397 |            0.1746 |                   0.6071 |                                      0.712  |

## M3: wording error by number of misleading sentences
| subset          | target       |   error, 0 misleading |   error, 1 misleading |   error, 2 misleading |   two minus none |   CI low |   CI high |      p |   rank-biserial |   turbines tested |
|:----------------|:-------------|----------------------:|----------------------:|----------------------:|-----------------:|---------:|----------:|-------:|----------------:|------------------:|
| all             | next year    |                0.0173 |                0.018  |                0.0178 |           0.0005 |  -0.0003 |    0.0013 | 0.2792 |          0.2434 |                27 |
| all             | current year |                0.0161 |                0.0168 |                0.0167 |           0.0006 |  -0.0003 |    0.0015 | 0.1551 |          0.3175 |                27 |
| HoT development | next year    |                0.0163 |                0.0172 |                0.0177 |           0.0014 |   0.0005 |    0.0024 | 0.0158 |          0.5931 |                21 |
| HoT development | current year |                0.0134 |                0.0141 |                0.0137 |           0.0003 |  -0.0009 |    0.0016 | 0.6578 |          0.1169 |                21 |
| HoT test        | next year    |                0.0171 |                0.0179 |                0.0171 |           0      |  -0.0015 |    0.0015 | 0.8382 |          0.0563 |                21 |
| HoT test        | current year |                0.0196 |                0.0204 |                0.0204 |           0.0008 |  -0.0003 |    0.002  | 0.147  |          0.368  |                21 |
| Kelmarsh        | next year    |                0.0202 |                0.0204 |                0.0194 |          -0.0008 |  -0.0013 |   -0.0003 | 0.0312 |         -1      |                 6 |
| Kelmarsh        | current year |                0.0159 |                0.0162 |                0.0167 |           0.0008 |  -0.001  |    0.0025 | 0.8438 |          0.1429 |                 6 |
