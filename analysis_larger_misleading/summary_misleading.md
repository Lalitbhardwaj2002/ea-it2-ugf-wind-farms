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
| all             |                      0 |        231 |   0.4956 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| all             |                      1 |        231 |   0.4628 |      -0.0008 |         0.0753 |              0.0034 |  -0.0108 |    0.0178 |   0.4698 |          0.164  |                           0.5022 |                27 |
| all             |                      2 |        231 |   0.5204 |       0.0519 |         0.1034 |              0.0127 |  -0.0038 |    0.0305 |   0.3735 |          0.2011 |                           0.4453 |                27 |
| HoT development |                      0 |        105 |   0.4921 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT development |                      1 |        105 |   0.4645 |       0.0033 |         0.0602 |              0.0034 |  -0.0102 |    0.0165 |   0.4733 |          0.1861 |                           0.5333 |                21 |
| HoT development |                      2 |        105 |   0.523  |       0.0628 |         0.1061 |              0.0438 |   0.0145 |    0.0752 |   0.0215 |          0.581  |                           0.5238 |                20 |
| HoT test        |                      0 |         84 |   0.4846 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| HoT test        |                      1 |         84 |   0.4621 |       0.0089 |         0.0906 |              0.01   |  -0.0184 |    0.0365 |   0.2428 |          0.2987 |                           0.4881 |                21 |
| HoT test        |                      2 |         84 |   0.498  |       0.0386 |         0.1104 |             -0.0109 |  -0.0418 |    0.0189 |   0.2157 |         -0.316  |                           0.4706 |                21 |
| Kelmarsh        |                      0 |         42 |   0.5262 |       0      |         0      |            nan      | nan      |  nan      | nan      |        nan      |                         nan      |               nan |
| Kelmarsh        |                      1 |         42 |   0.46   |      -0.0307 |         0.0822 |             -0.0101 |  -0.0639 |    0.0306 |   0.8438 |          0.1429 |                           0.4524 |                 6 |
| Kelmarsh        |                      2 |         42 |   0.5587 |       0.0513 |         0.0825 |             -0.0199 |  -0.0801 |    0.0388 |   0.4375 |         -0.4286 |                           0.1739 |                 6 |

## M2: irrelevant share of each explainer
| subset          | explainer              |   U, 0 misleading |   U, 1 misleading |   U, 2 misleading |   AUROC (any misleading) |   Spearman with count, within turbine-years |
|:----------------|:-----------------------|------------------:|------------------:|------------------:|-------------------------:|--------------------------------------------:|
| all             | KernelSHAP, 32 samples |            0.1557 |            0.166  |            0.1932 |                   0.5685 |                                      0.171  |
| all             | Self-rationale         |            0      |            0.0981 |            0.1544 |                   0.6515 |                                      0.6371 |
| HoT development | KernelSHAP, 32 samples |            0.1572 |            0.1647 |            0.1886 |                   0.5526 |                                      0.1    |
| HoT development | Self-rationale         |            0      |            0.1048 |            0.1587 |                   0.6643 |                                      0.6123 |
| HoT test        | KernelSHAP, 32 samples |            0.151  |            0.1697 |            0.2046 |                   0.6007 |                                      0.2619 |
| HoT test        | Self-rationale         |            0      |            0.0913 |            0.1389 |                   0.6339 |                                      0.6366 |
| Kelmarsh        | KernelSHAP, 32 samples |            0.1615 |            0.1618 |            0.1819 |                   0.5411 |                                      0.1667 |
| Kelmarsh        | Self-rationale         |            0      |            0.0952 |            0.1746 |                   0.6548 |                                      0.7062 |

## M3: wording error by number of misleading sentences
| subset          | target       |   error, 0 misleading |   error, 1 misleading |   error, 2 misleading |   two minus none |   CI low |   CI high |      p |   rank-biserial |   turbines tested |
|:----------------|:-------------|----------------------:|----------------------:|----------------------:|-----------------:|---------:|----------:|-------:|----------------:|------------------:|
| all             | next year    |                0.0174 |                0.0181 |                0.0175 |           0.0002 |  -0.0007 |    0.001  | 0.4996 |          0.1534 |                27 |
| all             | current year |                0.0159 |                0.0165 |                0.0157 |          -0.0002 |  -0.0009 |    0.0005 | 0.804  |         -0.0582 |                27 |
| HoT development | next year    |                0.0166 |                0.0174 |                0.0161 |          -0.0005 |  -0.0018 |    0.001  | 0.412  |         -0.2121 |                21 |
| HoT development | current year |                0.013  |                0.0137 |                0.0122 |          -0.0008 |  -0.0021 |    0.0005 | 0.3554 |         -0.2381 |                21 |
| HoT test        | next year    |                0.0172 |                0.0178 |                0.018  |           0.0008 |  -0.0008 |    0.0024 | 0.4319 |          0.2035 |                21 |
| HoT test        | current year |                0.0194 |                0.0203 |                0.0194 |          -0      |  -0.0011 |    0.0011 | 0.9187 |          0.0303 |                21 |
| Kelmarsh        | next year    |                0.0197 |                0.0204 |                0.0201 |           0.0004 |  -0.0012 |    0.0018 | 0.4375 |          0.4286 |                 6 |
| Kelmarsh        | current year |                0.0161 |                0.0157 |                0.017  |           0.0009 |  -0.0001 |    0.0019 | 0.2188 |          0.619  |                 6 |
