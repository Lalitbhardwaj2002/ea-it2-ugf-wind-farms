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
| all             |                      0 |        231 |   0.3747 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| all             |                      1 |        231 |   0.3728 |       0.0045 |         0.0473 |             -0.005  |  -0.0106 |    0.0009 |   0.0906 |         -0.3757 |                           0.4632 |                27 |
| all             |                      2 |        231 |   0.359  |      -0.0052 |         0.0494 |              0.004  |  -0.0055 |    0.014  |   0.6446 |          0.1058 |                           0.5036 |                27 |
| HoT development |                      0 |        105 |   0.3862 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT development |                      1 |        105 |   0.3803 |       0.0053 |         0.0507 |             -0.0018 |  -0.0142 |    0.0109 |   0.4948 |         -0.1775 |                           0.4857 |                21 |
| HoT development |                      2 |        105 |   0.3586 |      -0.0093 |         0.048  |             -0.0006 |  -0.0191 |    0.0214 |   0.7012 |         -0.1048 |                           0.4127 |                20 |
| HoT test        |                      0 |         84 |   0.3639 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT test        |                      1 |         84 |   0.3704 |       0.0029 |         0.0492 |             -0.0071 |  -0.0187 |    0.0048 |   0.3038 |         -0.2641 |                           0.4643 |                21 |
| HoT test        |                      2 |         84 |   0.3671 |       0.0083 |         0.0466 |              0.0037 |  -0.0132 |    0.0196 |   0.9187 |          0.0303 |                           0.5686 |                21 |
| Kelmarsh        |                      0 |         42 |   0.3676 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| Kelmarsh        |                      1 |         42 |   0.3588 |       0.0057 |         0.0352 |             -0.0091 |  -0.0185 |    0.0004 |   0.1562 |         -0.7143 |                           0.4048 |                 6 |
| Kelmarsh        |                      2 |         42 |   0.3436 |      -0.0221 |         0.0584 |              0.0173 |   0.0068 |    0.04   |   0.0312 |          1      |                           0.6087 |                 6 |

## M2: irrelevant share of each explainer
| subset          | explainer              |   U, 0 misleading |   U, 1 misleading |   U, 2 misleading |   AUROC (any misleading) |   Spearman with count, within turbine-years |
|:----------------|:-----------------------|------------------:|------------------:|------------------:|-------------------------:|--------------------------------------------:|
| all             | Shapley, exact         |            0.0824 |            0.1284 |            0.191  |                   0.7855 |                                      0.5909 |
| all             | KernelSHAP, 32 samples |            0.1299 |            0.1651 |            0.2149 |                   0.6822 |                                      0.3788 |
| all             | Saliency               |            0.1211 |            0.2146 |            0.2589 |                   0.959  |                                      0.8074 |
| all             | Input x gradient       |            0.1066 |            0.2075 |            0.238  |                   0.7985 |                                      0.5065 |
| all             | Attention              |            0.2367 |            0.3785 |            0.4212 |                   0.7761 |                                      0.4632 |
| all             | LIME                   |            0.2627 |            0.2601 |            0.2764 |                   0.5151 |                                      0.0584 |
| all             | Self-rationale         |            0      |            0.0289 |            0.1328 |                   0.5985 |                                      0.7183 |
| HoT development | Shapley, exact         |            0.0823 |            0.1217 |            0.1958 |                   0.7721 |                                      0.5476 |
| HoT development | KernelSHAP, 32 samples |            0.1359 |            0.1628 |            0.2103 |                   0.6561 |                                      0.3857 |
| HoT development | Saliency               |            0.1183 |            0.2105 |            0.2533 |                   0.9637 |                                      0.8095 |
| HoT development | Input x gradient       |            0.1111 |            0.2025 |            0.2374 |                   0.7961 |                                      0.4905 |
| HoT development | Attention              |            0.2289 |            0.3871 |            0.4358 |                   0.7891 |                                      0.5095 |
| HoT development | LIME                   |            0.2606 |            0.2374 |            0.2847 |                   0.4983 |                                      0.0571 |
| HoT development | Self-rationale         |            0      |            0.0286 |            0.1746 |                   0.6167 |                                      0.756  |
| HoT test        | Shapley, exact         |            0.0773 |            0.129  |            0.1871 |                   0.8026 |                                      0.6726 |
| HoT test        | KernelSHAP, 32 samples |            0.1207 |            0.1746 |            0.2191 |                   0.7209 |                                      0.3631 |
| HoT test        | Saliency               |            0.1199 |            0.2198 |            0.2579 |                   0.9668 |                                      0.8095 |
| HoT test        | Input x gradient       |            0.1033 |            0.207  |            0.2329 |                   0.7837 |                                      0.5119 |
| HoT test        | Attention              |            0.2103 |            0.3777 |            0.4131 |                   0.8154 |                                      0.5    |
| HoT test        | LIME                   |            0.2675 |            0.2673 |            0.2789 |                   0.5215 |                                      0.119  |
| HoT test        | Self-rationale         |            0      |            0.0317 |            0.0952 |                   0.5833 |                                      0.6495 |
| Kelmarsh        | Shapley, exact         |            0.0929 |            0.1441 |            0.1868 |                   0.7874 |                                      0.5357 |
| Kelmarsh        | KernelSHAP, 32 samples |            0.1334 |            0.1518 |            0.218  |                   0.6613 |                                      0.3929 |
| Kelmarsh        | Saliency               |            0.1303 |            0.2146 |            0.2751 |                   0.9286 |                                      0.7976 |
| Kelmarsh        | Input x gradient       |            0.1023 |            0.2209 |            0.2495 |                   0.8302 |                                      0.5357 |
| Kelmarsh        | Attention              |            0.3092 |            0.3585 |            0.4007 |                   0.657  |                                      0.2738 |
| Kelmarsh        | LIME                   |            0.2583 |            0.3022 |            0.2508 |                   0.5445 |                                     -0.0595 |
| Kelmarsh        | Self-rationale         |            0      |            0.0238 |            0.1032 |                   0.5833 |                                      0.7328 |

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
