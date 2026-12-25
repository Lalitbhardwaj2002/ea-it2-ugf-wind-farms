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
| all             |                      0 |        231 |   0.2682 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| all             |                      1 |        231 |   0.2443 |      -0.0163 |         0.0459 |             -0.0014 |  -0.0093 |    0.0067 |   0.6446 |         -0.1058 |                           0.5022 |                27 |
| all             |                      2 |        231 |   0.234  |      -0.0133 |         0.0571 |              0.0047 |  -0.0081 |    0.0179 |   0.6964 |          0.0899 |                           0.4891 |                27 |
| HoT development |                      0 |        105 |   0.2506 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT development |                      1 |        105 |   0.2319 |      -0.0127 |         0.039  |              0.0009 |  -0.0121 |    0.0145 |   0.9457 |         -0.0216 |                           0.5048 |                21 |
| HoT development |                      2 |        105 |   0.2149 |      -0.0272 |         0.0554 |              0.0069 |  -0.0104 |    0.0242 |   0.7841 |          0.0762 |                           0.5397 |                20 |
| HoT test        |                      0 |         84 |   0.2805 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT test        |                      1 |         84 |   0.2571 |      -0.0114 |         0.0541 |              0.0028 |  -0.0117 |    0.0168 |   0.4948 |          0.1775 |                           0.5357 |                21 |
| HoT test        |                      2 |         84 |   0.2276 |      -0.0044 |         0.0501 |              0.0026 |  -0.0193 |    0.0259 |   0.9729 |         -0.013  |                           0.4706 |                21 |
| Kelmarsh        |                      0 |         42 |   0.2878 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| Kelmarsh        |                      1 |         42 |   0.25   |      -0.0353 |         0.0468 |             -0.0154 |  -0.0295 |   -0.0023 |   0.0938 |         -0.8095 |                           0.4286 |                 6 |
| Kelmarsh        |                      2 |         42 |   0.2946 |       0.0036 |         0.0754 |              0.0036 |  -0.0252 |    0.0336 |   0.8438 |         -0.1429 |                           0.3913 |                 6 |

## M2: irrelevant share of each explainer
| subset          | explainer              |   U, 0 misleading |   U, 1 misleading |   U, 2 misleading |   AUROC (any misleading) |   Spearman with count, within turbine-years |
|:----------------|:-----------------------|------------------:|------------------:|------------------:|-------------------------:|--------------------------------------------:|
| all             | Shapley, exact         |            0.2377 |            0.2149 |            0.2017 |                   0.391  |                                     -0.2056 |
| all             | KernelSHAP, 32 samples |            0.2438 |            0.2333 |            0.226  |                   0.455  |                                     -0.0736 |
| all             | Saliency               |            0.0939 |            0.1768 |            0.2466 |                   0.9596 |                                      0.8506 |
| all             | Input x gradient       |            0.1009 |            0.1727 |            0.251  |                   0.7771 |                                      0.526  |
| all             | Integrated gradients   |            0.1557 |            0.1938 |            0.2265 |                   0.6282 |                                      0.2078 |
| all             | DeepLIFT               |            0.1244 |            0.1858 |            0.2212 |                   0.7101 |                                      0.342  |
| all             | Attention              |            0.2305 |            0.3304 |            0.3656 |                   0.7923 |                                      0.4913 |
| all             | Self-rationale         |            0.0418 |            0.0909 |            0.1789 |                   0.5867 |                                      0.4691 |
| HoT development | Shapley, exact         |            0.2489 |            0.2037 |            0.2027 |                   0.3556 |                                     -0.2381 |
| HoT development | KernelSHAP, 32 samples |            0.253  |            0.2221 |            0.2232 |                   0.4086 |                                     -0.1429 |
| HoT development | Saliency               |            0.0951 |            0.1744 |            0.2426 |                   0.9577 |                                      0.8333 |
| HoT development | Input x gradient       |            0.1111 |            0.1702 |            0.2532 |                   0.744  |                                      0.4762 |
| HoT development | Integrated gradients   |            0.1543 |            0.189  |            0.2269 |                   0.6171 |                                      0.1571 |
| HoT development | DeepLIFT               |            0.1393 |            0.1991 |            0.2127 |                   0.6608 |                                      0.1952 |
| HoT development | Attention              |            0.2243 |            0.3284 |            0.3706 |                   0.8046 |                                      0.5476 |
| HoT development | Self-rationale         |            0.0635 |            0.0667 |            0.181  |                   0.5626 |                                      0.4282 |
| HoT test        | Shapley, exact         |            0.2363 |            0.2382 |            0.207  |                   0.4318 |                                     -0.1964 |
| HoT test        | KernelSHAP, 32 samples |            0.2438 |            0.2504 |            0.2389 |                   0.4953 |                                     -0.0119 |
| HoT test        | Saliency               |            0.0929 |            0.1865 |            0.2514 |                   0.9689 |                                      0.869  |
| HoT test        | Input x gradient       |            0.0941 |            0.1763 |            0.2355 |                   0.7928 |                                      0.5833 |
| HoT test        | Integrated gradients   |            0.1504 |            0.1955 |            0.2224 |                   0.6526 |                                      0.2857 |
| HoT test        | DeepLIFT               |            0.1094 |            0.1755 |            0.227  |                   0.7594 |                                      0.5119 |
| HoT test        | Attention              |            0.2183 |            0.3556 |            0.3663 |                   0.8182 |                                      0.4881 |
| HoT test        | Self-rationale         |            0.0198 |            0.127  |            0.1706 |                   0.6132 |                                      0.46   |
| Kelmarsh        | Shapley, exact         |            0.2124 |            0.1965 |            0.1883 |                   0.4161 |                                     -0.1429 |
| Kelmarsh        | KernelSHAP, 32 samples |            0.2205 |            0.227  |            0.2075 |                   0.4787 |                                     -0.0238 |
| Kelmarsh        | Saliency               |            0.0927 |            0.1632 |            0.2468 |                   0.943  |                                      0.8571 |
| Kelmarsh        | Input x gradient       |            0.0889 |            0.1716 |            0.2764 |                   0.8126 |                                      0.5357 |
| Kelmarsh        | Integrated gradients   |            0.1696 |            0.2021 |            0.2338 |                   0.6037 |                                      0.1786 |
| Kelmarsh        | DeepLIFT               |            0.1172 |            0.1731 |            0.2311 |                   0.7375 |                                      0.369  |
| Kelmarsh        | Attention              |            0.2701 |            0.2846 |            0.3515 |                   0.6987 |                                      0.3571 |
| Kelmarsh        | Self-rationale         |            0.0317 |            0.0794 |            0.1905 |                   0.5935 |                                      0.5925 |

## M3: wording error by number of misleading sentences
| subset          | target       |   error, 0 misleading |   error, 1 misleading |   error, 2 misleading |   two minus none |   CI low |   CI high |   p |   rank-biserial |   turbines tested |
|:----------------|:-------------|----------------------:|----------------------:|----------------------:|-----------------:|---------:|----------:|----:|----------------:|------------------:|
| all             | next year    |                0.0172 |                0.0172 |                0.0172 |                0 |        0 |         0 | nan |             nan |                 0 |
| all             | current year |                0.0167 |                0.0167 |                0.0167 |                0 |        0 |         0 | nan |             nan |                 0 |
| HoT development | next year    |                0.0167 |                0.0167 |                0.0167 |                0 |        0 |         0 | nan |             nan |                 0 |
| HoT development | current year |                0.0138 |                0.0138 |                0.0138 |                0 |        0 |         0 | nan |             nan |                 0 |
| HoT test        | next year    |                0.0167 |                0.0167 |                0.0167 |                0 |        0 |         0 | nan |             nan |                 0 |
| HoT test        | current year |                0.0203 |                0.0203 |                0.0203 |                0 |        0 |         0 | nan |             nan |                 0 |
| Kelmarsh        | next year    |                0.0194 |                0.0194 |                0.0194 |                0 |        0 |         0 | nan |             nan |                 0 |
| Kelmarsh        | current year |                0.0168 |                0.0168 |                0.0168 |                0 |        0 |         0 | nan |             nan |                 0 |
