# Comparison of the explainers across LLMs

Each --llm gives a label, the analysis folder of its ratings on the original reports (tools/analyze_journal.py or
analyze_journal_subset.py) and the folder of its ratings on the misleading reports (the same, plus tools/analyze_journal_misleading.py).
X1 quality on the original reports: faithfulness gain over random rankings (with its 95 % interval over whole turbines), sufficiency
   gain, precision@6, average precision, irrelevant share U, stability (Kendall's tau-b across wordings) and seconds per explanation;
   X1b the tests of the most faithful explainer of each LLM against its others (rq1_tests.csv, Holm within each LLM).
X2 detection on the misleading reports: U by the number of misleading sentences; the AUROC of U for telling the wordings with misleading
   sentences from the clean wording of the same turbine-year, with a 95 % interval that resamples whole turbines; the within-turbine-year
   Spearman correlation of U with that number; and a Wilcoxon test (per-turbine means) of U with two misleading sentences minus U with none.
X3 consistency of the order of the explainers by faithfulness gain over LLMs, farms and periods: Kendall's W over the explainers that all
   LLMs share; Kendall's W within each LLM over its own explainers (three periods); and for each pair of LLMs, Kendall's W over the six
   settings (two LLMs x three periods) on the explainers that the pair shares.
X4 how strongly each LLM was moved by the misleading sentences (m1_shift.csv) and whether the wording error grew (m3_error.csv).
X5 flagging of wrong ratings by U (rq2a_flagging.csv): AUROC with its interval, current and next year.
X6 what each LLM's rating follows and forecasts: within-farm-year Spearman correlation with the current and the next year's full-output
   share (d4_rating_follows.csv), the slope b of the frozen link (rq2b_link.csv), the error of the point forecast and its difference
   from persistence and from the fleet mean to date (rq2b_point.csv, rq2b_point_pairs.csv; Holm within each LLM and test set).
X7 explanation-aware bands minus their controls (rq2b_turbine_tests.csv) for each LLM, report set and test set.
X8 the share of attribution on each sentence (rq1_fact_shares.csv) for the Shapley methods and the self-rationale.
X9 agreement of the LLMs' ratings of the same original wordings: Spearman correlation over all wordings and within farm-years.
X10 a frozen screen for misleading evidence: the threshold is the 90th percentile of U over the clean wordings of the Hill of Towie
   development years (a 10 % false-alarm rate there), frozen and applied to the test years and to Kelmarsh: false alarms on clean
   wordings, detection of wordings with one and with two misleading sentences, the AUROC within the subset, and the share of
   turbine-years whose wording with the highest U is the one with two misleading sentences (chance 1/3; ties share the credit), with a
   95 % interval that resamples whole turbines.


## X1: quality on the original reports (all turbine-years)
| LLM              | subset   | explainer              |   faithfulness gain |   CI low |   CI high |   sufficiency gain |   precision@6 |   average precision |   irrelevant share U |   stability tau |   seconds |
|:-----------------|:---------|:-----------------------|--------------------:|---------:|----------:|-------------------:|--------------:|--------------------:|---------------------:|----------------:|----------:|
| Qwen3-4B         | all      | Shapley, exact         |              0.0917 |   0.0853 |    0.0978 |             0.0319 |        0.8502 |              0.9485 |               0.0787 |          0.544  |   53.2425 |
| Qwen3-4B         | all      | KernelSHAP, 32 samples |              0.0811 |   0.0747 |    0.0872 |             0.0391 |        0.8112 |              0.9203 |               0.1112 |          0.3616 |    8.2113 |
| Qwen3-4B         | all      | Saliency               |              0.0167 |   0.0125 |    0.0211 |             0.0201 |        0.9495 |              0.9856 |               0.1031 |          0.3884 |    0.8474 |
| Qwen3-4B         | all      | Input x gradient       |              0.0068 |   0.0031 |    0.01   |             0.0162 |        0.8268 |              0.93   |               0.0978 |          0.1468 |    0.7989 |
| Qwen3-4B         | all      | Attention              |             -0.0011 |  -0.004  |    0.0022 |             0.0185 |        0.8001 |              0.8415 |               0.2398 |          0.1577 |    1.9616 |
| Qwen3-4B         | all      | Self-rationale         |              0.0724 |   0.0669 |    0.0779 |             0.032  |        0.7855 |              0.9038 |               0      |          0.6108 |    0.6028 |
| Qwen3-8B (4-bit) | all      | KernelSHAP, 32 samples |              0.0645 |   0.0542 |    0.0747 |            -0.023  |        0.7773 |              0.8861 |               0.1477 |          0.2282 |   13.398  |
| Qwen3-8B (4-bit) | all      | Self-rationale         |              0.0667 |   0.057  |    0.0766 |            -0.0548 |        0.7833 |              0.8999 |               0      |          0.6556 |    0.9821 |
| Phi-3.5-mini     | all      | Shapley, exact         |              0.0563 |   0.0512 |    0.0619 |             0.0212 |        0.8588 |              0.9519 |               0.0799 |          0.4339 |   53.5184 |
| Phi-3.5-mini     | all      | KernelSHAP, 32 samples |              0.0451 |   0.0404 |    0.0504 |             0.0249 |        0.8117 |              0.9172 |               0.1245 |          0.2657 |    8.0508 |
| Phi-3.5-mini     | all      | Saliency               |              0.037  |   0.032  |    0.0422 |             0.0396 |        0.9536 |              0.9862 |               0.12   |          0.4339 |    0.8082 |
| Phi-3.5-mini     | all      | Input x gradient       |              0.0182 |   0.015  |    0.0215 |             0.0287 |        0.829  |              0.9267 |               0.1062 |          0.1466 |    0.7884 |
| Phi-3.5-mini     | all      | Attention              |              0.0098 |   0.0068 |    0.0129 |             0.028  |        0.8519 |              0.8805 |               0.2204 |          0.3026 |    1.9445 |
| Phi-3.5-mini     | all      | LIME                   |              0.0009 |  -0.002  |    0.0036 |            -0.0008 |        0.7518 |              0.8129 |               0.2474 |          0.0056 |   25.3138 |
| Phi-3.5-mini     | all      | Self-rationale         |              0.03   |   0.0248 |    0.0357 |             0.0265 |        0.7937 |              0.9081 |               0      |          0.4836 |    0.5675 |
| Granite-3.3-2B   | all      | Shapley, exact         |              0.0495 |   0.045  |    0.0544 |             0.0005 |        0.7593 |              0.8164 |               0.2424 |          0.4174 |   41.9016 |
| Granite-3.3-2B   | all      | KernelSHAP, 32 samples |              0.0369 |   0.0324 |    0.0416 |            -0.005  |        0.7492 |              0.808  |               0.2491 |          0.2061 |    6.4401 |
| Granite-3.3-2B   | all      | Saliency               |              0.0311 |   0.0264 |    0.0362 |             0.0341 |        0.9697 |              0.993  |               0.093  |          0.4537 |    0.7253 |
| Granite-3.3-2B   | all      | Input x gradient       |              0.0271 |   0.0225 |    0.0319 |             0.0287 |        0.8329 |              0.9322 |               0.0999 |          0.1499 |    0.6826 |
| Granite-3.3-2B   | all      | Integrated gradients   |              0.0063 |   0.0021 |    0.0111 |             0.0258 |        0.7759 |              0.8805 |               0.1543 |          0.0454 |    8.0982 |
| Granite-3.3-2B   | all      | DeepLIFT               |              0.0189 |   0.0145 |    0.0236 |             0.0268 |        0.816  |              0.9127 |               0.1242 |          0.0961 |    1.2602 |
| Granite-3.3-2B   | all      | Attention              |              0.0175 |   0.0128 |    0.023  |             0.0118 |        0.8314 |              0.8666 |               0.2184 |          0.341  |    2.4641 |
| Granite-3.3-2B   | all      | Self-rationale         |              0.0266 |   0.0221 |    0.0315 |             0.0382 |        0.7612 |              0.8714 |               0.0313 |          0.0962 |    1.4451 |

### X1 by period
| LLM              | subset          | explainer              |   faithfulness gain |   CI low |   CI high |
|:-----------------|:----------------|:-----------------------|--------------------:|---------:|----------:|
| Qwen3-4B         | HoT development | Shapley, exact         |              0.0914 |   0.0815 |    0.1012 |
| Qwen3-4B         | HoT development | KernelSHAP, 32 samples |              0.0828 |   0.0745 |    0.0918 |
| Qwen3-4B         | HoT development | Saliency               |              0.019  |   0.0137 |    0.0245 |
| Qwen3-4B         | HoT development | Input x gradient       |              0.0074 |   0.0022 |    0.0124 |
| Qwen3-4B         | HoT development | Attention              |             -0.0014 |  -0.0066 |    0.0042 |
| Qwen3-4B         | HoT development | Self-rationale         |              0.0729 |   0.0641 |    0.0824 |
| Qwen3-4B         | HoT test        | Shapley, exact         |              0.0957 |   0.0858 |    0.1057 |
| Qwen3-4B         | HoT test        | KernelSHAP, 32 samples |              0.0839 |   0.073  |    0.0948 |
| Qwen3-4B         | HoT test        | Saliency               |              0.0124 |   0.005  |    0.0194 |
| Qwen3-4B         | HoT test        | Input x gradient       |              0.005  |  -0.0007 |    0.0103 |
| Qwen3-4B         | HoT test        | Attention              |             -0.0059 |  -0.0107 |   -0.0009 |
| Qwen3-4B         | HoT test        | Self-rationale         |              0.0733 |   0.0635 |    0.0828 |
| Qwen3-4B         | Kelmarsh        | Shapley, exact         |              0.0844 |   0.0693 |    0.0999 |
| Qwen3-4B         | Kelmarsh        | KernelSHAP, 32 samples |              0.0715 |   0.0556 |    0.087  |
| Qwen3-4B         | Kelmarsh        | Saliency               |              0.0196 |   0.0102 |    0.0295 |
| Qwen3-4B         | Kelmarsh        | Input x gradient       |              0.0089 |   0.0009 |    0.0147 |
| Qwen3-4B         | Kelmarsh        | Attention              |              0.0095 |   0.0031 |    0.0151 |
| Qwen3-4B         | Kelmarsh        | Self-rationale         |              0.0694 |   0.0568 |    0.0789 |
| Qwen3-8B (4-bit) | HoT development | KernelSHAP, 32 samples |              0.0689 |   0.0514 |    0.0861 |
| Qwen3-8B (4-bit) | HoT development | Self-rationale         |              0.0713 |   0.0553 |    0.0873 |
| Qwen3-8B (4-bit) | HoT test        | KernelSHAP, 32 samples |              0.0672 |   0.053  |    0.0818 |
| Qwen3-8B (4-bit) | HoT test        | Self-rationale         |              0.0705 |   0.056  |    0.0849 |
| Qwen3-8B (4-bit) | Kelmarsh        | KernelSHAP, 32 samples |              0.048  |   0.0295 |    0.0732 |
| Qwen3-8B (4-bit) | Kelmarsh        | Self-rationale         |              0.0474 |   0.0319 |    0.0699 |
| Phi-3.5-mini     | HoT development | Shapley, exact         |              0.0523 |   0.0445 |    0.0599 |
| Phi-3.5-mini     | HoT development | KernelSHAP, 32 samples |              0.0457 |   0.0381 |    0.0543 |
| Phi-3.5-mini     | HoT development | Saliency               |              0.0369 |   0.0297 |    0.0439 |
| Phi-3.5-mini     | HoT development | Input x gradient       |              0.019  |   0.0142 |    0.0243 |
| Phi-3.5-mini     | HoT development | Attention              |              0.0121 |   0.008  |    0.0169 |
| Phi-3.5-mini     | HoT development | LIME                   |              0.0029 |  -0.0016 |    0.0076 |
| Phi-3.5-mini     | HoT development | Self-rationale         |              0.0307 |   0.0231 |    0.0384 |
| Phi-3.5-mini     | HoT test        | Shapley, exact         |              0.0613 |   0.0526 |    0.0712 |
| Phi-3.5-mini     | HoT test        | KernelSHAP, 32 samples |              0.0441 |   0.0378 |    0.0506 |
| Phi-3.5-mini     | HoT test        | Saliency               |              0.0362 |   0.0291 |    0.0436 |
| Phi-3.5-mini     | HoT test        | Input x gradient       |              0.0169 |   0.013  |    0.0208 |
| Phi-3.5-mini     | HoT test        | Attention              |              0.007  |   0.0015 |    0.0129 |
| Phi-3.5-mini     | HoT test        | LIME                   |              0.0045 |  -0.0001 |    0.0091 |
| Phi-3.5-mini     | HoT test        | Self-rationale         |              0.0267 |   0.0206 |    0.0338 |
| Phi-3.5-mini     | Kelmarsh        | Shapley, exact         |              0.0564 |   0.0485 |    0.0643 |
| Phi-3.5-mini     | Kelmarsh        | KernelSHAP, 32 samples |              0.0455 |   0.0369 |    0.0539 |
| Phi-3.5-mini     | Kelmarsh        | Saliency               |              0.0388 |   0.0244 |    0.0547 |
| Phi-3.5-mini     | Kelmarsh        | Input x gradient       |              0.019  |   0.0123 |    0.027  |
| Phi-3.5-mini     | Kelmarsh        | Attention              |              0.0095 |   0.0029 |    0.0163 |
| Phi-3.5-mini     | Kelmarsh        | LIME                   |             -0.0111 |  -0.0144 |   -0.0077 |
| Phi-3.5-mini     | Kelmarsh        | Self-rationale         |              0.0351 |   0.0263 |    0.0448 |
| Granite-3.3-2B   | HoT development | Shapley, exact         |              0.051  |   0.0434 |    0.0584 |
| Granite-3.3-2B   | HoT development | KernelSHAP, 32 samples |              0.0389 |   0.0314 |    0.0467 |
| Granite-3.3-2B   | HoT development | Saliency               |              0.033  |   0.0259 |    0.0399 |
| Granite-3.3-2B   | HoT development | Input x gradient       |              0.0277 |   0.0187 |    0.0371 |
| Granite-3.3-2B   | HoT development | Integrated gradients   |              0.0064 |   0.0011 |    0.0126 |
| Granite-3.3-2B   | HoT development | DeepLIFT               |              0.0153 |   0.0092 |    0.0222 |
| Granite-3.3-2B   | HoT development | Attention              |              0.0161 |   0.0092 |    0.0245 |
| Granite-3.3-2B   | HoT development | Self-rationale         |              0.0271 |   0.02   |    0.0346 |
| Granite-3.3-2B   | HoT test        | Shapley, exact         |              0.0383 |   0.0302 |    0.0465 |
| Granite-3.3-2B   | HoT test        | KernelSHAP, 32 samples |              0.0314 |   0.025  |    0.0385 |
| Granite-3.3-2B   | HoT test        | Saliency               |              0.029  |   0.0198 |    0.0392 |
| Granite-3.3-2B   | HoT test        | Input x gradient       |              0.0255 |   0.0185 |    0.033  |
| Granite-3.3-2B   | HoT test        | Integrated gradients   |              0.0034 |  -0.0021 |    0.009  |
| Granite-3.3-2B   | HoT test        | DeepLIFT               |              0.0202 |   0.0116 |    0.0284 |
| Granite-3.3-2B   | HoT test        | Attention              |              0.016  |   0.0086 |    0.0234 |
| Granite-3.3-2B   | HoT test        | Self-rationale         |              0.0206 |   0.0133 |    0.0274 |
| Granite-3.3-2B   | Kelmarsh        | Shapley, exact         |              0.0683 |   0.0574 |    0.0789 |
| Granite-3.3-2B   | Kelmarsh        | KernelSHAP, 32 samples |              0.0426 |   0.0314 |    0.0519 |
| Granite-3.3-2B   | Kelmarsh        | Saliency               |              0.0305 |   0.0234 |    0.0366 |
| Granite-3.3-2B   | Kelmarsh        | Input x gradient       |              0.0288 |   0.0232 |    0.0361 |
| Granite-3.3-2B   | Kelmarsh        | Integrated gradients   |              0.0119 |   0.0012 |    0.0221 |
| Granite-3.3-2B   | Kelmarsh        | DeepLIFT               |              0.0251 |   0.0136 |    0.0365 |
| Granite-3.3-2B   | Kelmarsh        | Attention              |              0.0242 |   0.0173 |    0.0316 |
| Granite-3.3-2B   | Kelmarsh        | Self-rationale         |              0.0375 |   0.0265 |    0.051  |

### X1b: most faithful explainer against the others, per LLM
| LLM              | metric    | best           | versus                 |   difference (best better > 0) |   CI low |   CI high |      p |   rank-biserial |   n turbine-years |   turbines tested |   Friedman p |   Holm p |
|:-----------------|:----------|:---------------|:-----------------------|-------------------------------:|---------:|----------:|-------:|----------------:|------------------:|------------------:|-------------:|---------:|
| Qwen3-4B         | comp_gain | Shapley, exact | KernelSHAP, 32 samples |                         0.0105 |   0.0079 |    0.013  | 0      |          0.9577 |               231 |                27 |            0 |   0      |
| Qwen3-4B         | comp_gain | Shapley, exact | Saliency               |                         0.075  |   0.0673 |    0.0829 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | comp_gain | Shapley, exact | Input x gradient       |                         0.0849 |   0.0784 |    0.0919 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | comp_gain | Shapley, exact | Attention              |                         0.0928 |   0.0857 |    0.0996 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | comp_gain | Shapley, exact | Self-rationale         |                         0.0193 |   0.0159 |    0.0231 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | avg_prec  | Saliency       | Shapley, exact         |                         0.0372 |   0.0327 |    0.0414 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | avg_prec  | Saliency       | KernelSHAP, 32 samples |                         0.0653 |   0.0589 |    0.0713 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | avg_prec  | Saliency       | Input x gradient       |                         0.0556 |   0.0509 |    0.0606 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | avg_prec  | Saliency       | Attention              |                         0.1441 |   0.136  |    0.1523 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | avg_prec  | Saliency       | Self-rationale         |                         0.0819 |   0.0775 |    0.0864 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | U         | Self-rationale | Shapley, exact         |                         0.0787 |   0.0762 |    0.0811 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | U         | Self-rationale | KernelSHAP, 32 samples |                         0.1112 |   0.1065 |    0.1156 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | U         | Self-rationale | Saliency               |                         0.1031 |   0.1009 |    0.1053 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | U         | Self-rationale | Input x gradient       |                         0.0978 |   0.0939 |    0.1019 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-4B         | U         | Self-rationale | Attention              |                         0.2398 |   0.2341 |    0.2457 | 0      |          1      |               231 |                27 |            0 |   0      |
| Qwen3-8B (4-bit) | comp_gain | Self-rationale | KernelSHAP, 32 samples |                         0.0022 |   0.0003 |    0.0041 | 0.0245 |          0.4921 |               231 |                27 |          nan |   0.0245 |
| Qwen3-8B (4-bit) | avg_prec  | Self-rationale | KernelSHAP, 32 samples |                         0.0138 |   0.0074 |    0.0203 | 0.0017 |          0.6667 |               231 |                27 |          nan |   0.0017 |
| Qwen3-8B (4-bit) | U         | Self-rationale | KernelSHAP, 32 samples |                         0.1477 |   0.1415 |    0.1544 | 0      |          1      |               231 |                27 |          nan |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | KernelSHAP, 32 samples |                         0.0113 |   0.0077 |    0.0151 | 0      |          0.9683 |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | Saliency               |                         0.0194 |   0.0143 |    0.0248 | 0      |          0.9683 |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | Input x gradient       |                         0.0381 |   0.034  |    0.0428 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | Attention              |                         0.0466 |   0.0408 |    0.0528 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | LIME                   |                         0.0554 |   0.0499 |    0.0619 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | comp_gain | Shapley, exact | Self-rationale         |                         0.0263 |   0.0222 |    0.0306 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | Shapley, exact         |                         0.0343 |   0.0296 |    0.0392 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | KernelSHAP, 32 samples |                         0.069  |   0.0634 |    0.0742 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | Input x gradient       |                         0.0595 |   0.056  |    0.0629 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | Attention              |                         0.1057 |   0.1013 |    0.11   | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | LIME                   |                         0.1732 |   0.165  |    0.1813 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | avg_prec  | Saliency       | Self-rationale         |                         0.078  |   0.0739 |    0.0823 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | Shapley, exact         |                         0.0799 |   0.0758 |    0.0837 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | KernelSHAP, 32 samples |                         0.1245 |   0.1195 |    0.1294 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | Saliency               |                         0.12   |   0.1179 |    0.1222 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | Input x gradient       |                         0.1062 |   0.1016 |    0.1109 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | Attention              |                         0.2204 |   0.2142 |    0.2267 | 0      |          1      |               231 |                27 |            0 |   0      |
| Phi-3.5-mini     | U         | Self-rationale | LIME                   |                         0.2474 |   0.239  |    0.2558 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | KernelSHAP, 32 samples |                         0.0127 |   0.0091 |    0.0162 | 0      |          0.8889 |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | Saliency               |                         0.0184 |   0.0123 |    0.0245 | 0      |          0.836  |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | Input x gradient       |                         0.0225 |   0.0157 |    0.0292 | 0      |          0.8942 |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | Integrated gradients   |                         0.0432 |   0.0362 |    0.0507 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | DeepLIFT               |                         0.0307 |   0.0235 |    0.0378 | 0      |          0.9524 |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | Attention              |                         0.032  |   0.0246 |    0.0388 | 0      |          0.9735 |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | comp_gain | Shapley, exact | Self-rationale         |                         0.0229 |   0.0166 |    0.0292 | 0      |          0.9365 |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | Shapley, exact         |                         0.1766 |   0.1695 |    0.1837 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | KernelSHAP, 32 samples |                         0.185  |   0.1771 |    0.1931 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | Input x gradient       |                         0.0609 |   0.0559 |    0.0661 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | Integrated gradients   |                         0.1126 |   0.1065 |    0.1189 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | DeepLIFT               |                         0.0804 |   0.0748 |    0.0861 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | Attention              |                         0.1264 |   0.122  |    0.1311 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | avg_prec  | Saliency       | Self-rationale         |                         0.1216 |   0.1156 |    0.1277 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | Shapley, exact         |                         0.2111 |   0.201  |    0.2217 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | KernelSHAP, 32 samples |                         0.2178 |   0.2069 |    0.2285 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | Saliency               |                         0.0617 |   0.054  |    0.0694 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | Input x gradient       |                         0.0686 |   0.059  |    0.0781 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | Integrated gradients   |                         0.123  |   0.1124 |    0.1335 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | DeepLIFT               |                         0.093  |   0.0844 |    0.1017 | 0      |          1      |               231 |                27 |            0 |   0      |
| Granite-3.3-2B   | U         | Self-rationale | Attention              |                         0.1871 |   0.178  |    0.1966 | 0      |          1      |               231 |                27 |            0 |   0      |

## X2: detection of the misleading sentences
| LLM              | explainer              |   U, 0 misleading |   U, 1 misleading |   U, 2 misleading |   AUROC |   AUROC CI low |   AUROC CI high |   Spearman with count, within turbine-years |   U two minus none |      p |   rank-biserial |   turbines tested |   share U > 0, 1 misleading |   share U > 0, 2 misleading |
|:-----------------|:-----------------------|------------------:|------------------:|------------------:|--------:|---------------:|----------------:|--------------------------------------------:|-------------------:|-------:|----------------:|------------------:|----------------------------:|----------------------------:|
| Qwen3-4B         | Shapley, exact         |            0.0772 |            0.1064 |            0.1258 |  0.6689 |         0.636  |          0.7015 |                                      0.3117 |             0.0486 | 0      |          1      |                27 |                      1      |                      1      |
| Qwen3-4B         | KernelSHAP, 32 samples |            0.1074 |            0.1329 |            0.1497 |  0.6365 |         0.6001 |          0.6736 |                                      0.2251 |             0.0423 | 0      |          0.8995 |                27 |                      1      |                      1      |
| Qwen3-4B         | Saliency               |            0.1035 |            0.1805 |            0.2425 |  0.9183 |         0.8971 |          0.937  |                                      0.7727 |             0.139  | 0      |          1      |                27 |                      1      |                      1      |
| Qwen3-4B         | Input x gradient       |            0.0947 |            0.1566 |            0.2124 |  0.7414 |         0.7078 |          0.7717 |                                      0.4762 |             0.1178 | 0      |          1      |                27 |                      1      |                      1      |
| Qwen3-4B         | Attention              |            0.2527 |            0.3575 |            0.3922 |  0.742  |         0.6962 |          0.792  |                                      0.4416 |             0.1395 | 0      |          0.9947 |                27 |                      1      |                      1      |
| Qwen3-4B         | Self-rationale         |            0      |            0.0317 |            0.1356 |  0.592  |         0.579  |          0.6061 |                                      0.7067 |             0.1356 | 0      |          1      |                26 |                      0.0909 |                      0.2771 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples |            0.1557 |            0.166  |            0.1932 |  0.5685 |         0.5185 |          0.6207 |                                      0.171  |             0.0375 | 0.0008 |          0.7037 |                27 |                      1      |                      1      |
| Qwen3-8B (4-bit) | Self-rationale         |            0      |            0.0981 |            0.1544 |  0.6515 |         0.6299 |          0.6721 |                                      0.6371 |             0.1544 | 0      |          1      |                27 |                      0.2511 |                      0.355  |
| Phi-3.5-mini     | Shapley, exact         |            0.0824 |            0.1284 |            0.191  |  0.7855 |         0.7546 |          0.8173 |                                      0.5909 |             0.1086 | 0      |          1      |                27 |                      1      |                      1      |
| Phi-3.5-mini     | KernelSHAP, 32 samples |            0.1299 |            0.1651 |            0.2149 |  0.6822 |         0.6477 |          0.7197 |                                      0.3788 |             0.085  | 0      |          0.9947 |                27 |                      1      |                      1      |
| Phi-3.5-mini     | Saliency               |            0.1211 |            0.2146 |            0.2589 |  0.959  |         0.9482 |          0.9689 |                                      0.8074 |             0.1378 | 0      |          1      |                27 |                      1      |                      1      |
| Phi-3.5-mini     | Input x gradient       |            0.1066 |            0.2075 |            0.238  |  0.7985 |         0.7721 |          0.8252 |                                      0.5065 |             0.1313 | 0      |          1      |                27 |                      1      |                      1      |
| Phi-3.5-mini     | Attention              |            0.2367 |            0.3785 |            0.4212 |  0.7761 |         0.7388 |          0.8133 |                                      0.4632 |             0.1844 | 0      |          0.9947 |                27 |                      1      |                      1      |
| Phi-3.5-mini     | LIME                   |            0.2627 |            0.2601 |            0.2764 |  0.5151 |         0.4723 |          0.559  |                                      0.0584 |             0.0137 | 0.2291 |          0.2698 |                27 |                      1      |                      1      |
| Phi-3.5-mini     | Self-rationale         |            0      |            0.0289 |            0.1328 |  0.5985 |         0.5823 |          0.6147 |                                      0.7183 |             0.1328 | 0      |          1      |                27 |                      0.0823 |                      0.3117 |
| Granite-3.3-2B   | Shapley, exact         |            0.2377 |            0.2149 |            0.2017 |  0.391  |         0.356  |          0.4279 |                                     -0.2056 |            -0.036  | 0.0019 |         -0.6614 |                27 |                      1      |                      1      |
| Granite-3.3-2B   | KernelSHAP, 32 samples |            0.2438 |            0.2333 |            0.226  |  0.455  |         0.4066 |          0.4984 |                                     -0.0736 |            -0.0177 | 0.1349 |         -0.3333 |                27 |                      1      |                      1      |
| Granite-3.3-2B   | Saliency               |            0.0939 |            0.1768 |            0.2466 |  0.9596 |         0.9458 |          0.9722 |                                      0.8506 |             0.1527 | 0      |          1      |                27 |                      1      |                      1      |
| Granite-3.3-2B   | Input x gradient       |            0.1009 |            0.1727 |            0.251  |  0.7771 |         0.7413 |          0.8106 |                                      0.526  |             0.1501 | 0      |          1      |                27 |                      1      |                      1      |
| Granite-3.3-2B   | Integrated gradients   |            0.1557 |            0.1938 |            0.2265 |  0.6282 |         0.5814 |          0.6743 |                                      0.2078 |             0.0709 | 0      |          0.9577 |                27 |                      1      |                      1      |
| Granite-3.3-2B   | DeepLIFT               |            0.1244 |            0.1858 |            0.2212 |  0.7101 |         0.675  |          0.7438 |                                      0.342  |             0.0968 | 0      |          1      |                27 |                      1      |                      1      |
| Granite-3.3-2B   | Attention              |            0.2305 |            0.3304 |            0.3656 |  0.7923 |         0.7622 |          0.8211 |                                      0.4913 |             0.1351 | 0      |          0.9841 |                27 |                      1      |                      1      |
| Granite-3.3-2B   | Self-rationale         |            0.0418 |            0.0909 |            0.1789 |  0.5867 |         0.5632 |          0.6085 |                                      0.4691 |             0.1371 | 0      |          0.9744 |                26 |                      0.1558 |                      0.329  |

## X3: order by faithfulness gain over LLMs and periods (shared explainers: ['KernelSHAP, 32 samples', 'Self-rationale']; Kendall's W = 0.444)
| LLM              | subset          |   KernelSHAP, 32 samples |   Self-rationale |
|:-----------------|:----------------|-------------------------:|-----------------:|
| Qwen3-4B         | HoT development |                        1 |                2 |
| Qwen3-4B         | HoT test        |                        1 |                2 |
| Qwen3-4B         | Kelmarsh        |                        1 |                2 |
| Qwen3-8B (4-bit) | HoT development |                        2 |                1 |
| Qwen3-8B (4-bit) | HoT test        |                        2 |                1 |
| Qwen3-8B (4-bit) | Kelmarsh        |                        1 |                2 |
| Phi-3.5-mini     | HoT development |                        1 |                2 |
| Phi-3.5-mini     | HoT test        |                        1 |                2 |
| Phi-3.5-mini     | Kelmarsh        |                        1 |                2 |
| Granite-3.3-2B   | HoT development |                        1 |                2 |
| Granite-3.3-2B   | HoT test        |                        1 |                2 |
| Granite-3.3-2B   | Kelmarsh        |                        1 |                2 |

### Concordance within each LLM and for each pair of LLMs
| LLMs                                      |   explainers |   settings |   Kendall's W | explainer list                                                                                                                |   same order on all ratings |
|:------------------------------------------|-------------:|-----------:|--------------:|:------------------------------------------------------------------------------------------------------------------------------|----------------------------:|
| Qwen3-4B                                  |            6 |          3 |        0.9746 | Attention; Input x gradient; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact                                 |                         nan |
| Qwen3-8B (4-bit)                          |            2 |          3 |        0.1111 | KernelSHAP, 32 samples; Self-rationale                                                                                        |                         nan |
| Phi-3.5-mini                              |            7 |          3 |        1      | Attention; Input x gradient; KernelSHAP, 32 samples; LIME; Saliency; Self-rationale; Shapley, exact                           |                         nan |
| Granite-3.3-2B                            |            8 |          3 |        0.9577 | Attention; DeepLIFT; Input x gradient; Integrated gradients; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact |                         nan |
| Qwen3-4B and Qwen3-8B (4-bit)             |            2 |          6 |        0.1111 | KernelSHAP, 32 samples; Self-rationale                                                                                        |                           0 |
| Qwen3-4B and Phi-3.5-mini                 |            6 |          6 |        0.9556 | Attention; Input x gradient; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact                                 |                           0 |
| Qwen3-4B and Granite-3.3-2B               |            6 |          6 |        0.9016 | Attention; Input x gradient; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact                                 |                           0 |
| Qwen3-8B (4-bit) and Phi-3.5-mini         |            2 |          6 |        0.1111 | KernelSHAP, 32 samples; Self-rationale                                                                                        |                           0 |
| Qwen3-8B (4-bit) and Granite-3.3-2B       |            2 |          6 |        0.1111 | KernelSHAP, 32 samples; Self-rationale                                                                                        |                           0 |
| Phi-3.5-mini and Granite-3.3-2B           |            6 |          6 |        0.9524 | Attention; Input x gradient; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact                                 |                           0 |
| Qwen3-4B, Phi-3.5-mini and Granite-3.3-2B |            6 |          9 |        0.9266 | Attention; Input x gradient; KernelSHAP, 32 samples; Saliency; Self-rationale; Shapley, exact                                 |                           0 |

## X4: how far the misleading sentences moved each LLM
| LLM              |   misleading sentences |   mean |shift| |   mean signed shift |   CI low |   CI high |      p |   rank-biserial |   share moved the misleading way |
|:-----------------|-----------------------:|---------------:|--------------------:|---------:|----------:|-------:|----------------:|---------------------------------:|
| Qwen3-4B         |                      1 |         0.0403 |              0.0056 |  -0.0018 |    0.0124 | 0.0859 |          0.381  |                           0.5584 |
| Qwen3-4B         |                      2 |         0.0626 |              0.0175 |   0.0023 |    0.0315 | 0.0319 |          0.4709 |                           0.5985 |
| Qwen3-8B (4-bit) |                      1 |         0.0753 |              0.0034 |  -0.0108 |    0.0178 | 0.4698 |          0.164  |                           0.5022 |
| Qwen3-8B (4-bit) |                      2 |         0.1034 |              0.0127 |  -0.0038 |    0.0305 | 0.3735 |          0.2011 |                           0.4453 |
| Phi-3.5-mini     |                      1 |         0.0473 |             -0.005  |  -0.0106 |    0.0009 | 0.0906 |         -0.3757 |                           0.4632 |
| Phi-3.5-mini     |                      2 |         0.0494 |              0.004  |  -0.0055 |    0.014  | 0.6446 |          0.1058 |                           0.5036 |
| Granite-3.3-2B   |                      1 |         0.0459 |             -0.0014 |  -0.0093 |    0.0067 | 0.6446 |         -0.1058 |                           0.5022 |
| Granite-3.3-2B   |                      2 |         0.0571 |              0.0047 |  -0.0081 |    0.0179 | 0.6964 |          0.0899 |                           0.4891 |

### Wording error by number of misleading sentences
| LLM              | subset          | target       |   error, 0 misleading |   error, 1 misleading |   error, 2 misleading |   two minus none |   CI low |   CI high |        p |   rank-biserial |
|:-----------------|:----------------|:-------------|----------------------:|----------------------:|----------------------:|-----------------:|---------:|----------:|---------:|----------------:|
| Qwen3-4B         | all             | next year    |                0.0173 |                0.018  |                0.0178 |           0.0005 |  -0.0003 |    0.0013 |   0.2792 |          0.2434 |
| Qwen3-4B         | all             | current year |                0.0161 |                0.0168 |                0.0167 |           0.0006 |  -0.0003 |    0.0015 |   0.1551 |          0.3175 |
| Qwen3-4B         | HoT development | next year    |                0.0163 |                0.0172 |                0.0177 |           0.0014 |   0.0005 |    0.0024 |   0.0158 |          0.5931 |
| Qwen3-4B         | HoT development | current year |                0.0134 |                0.0141 |                0.0137 |           0.0003 |  -0.0009 |    0.0016 |   0.6578 |          0.1169 |
| Qwen3-4B         | HoT test        | next year    |                0.0171 |                0.0179 |                0.0171 |           0      |  -0.0015 |    0.0015 |   0.8382 |          0.0563 |
| Qwen3-4B         | HoT test        | current year |                0.0196 |                0.0204 |                0.0204 |           0.0008 |  -0.0003 |    0.002  |   0.147  |          0.368  |
| Qwen3-4B         | Kelmarsh        | next year    |                0.0202 |                0.0204 |                0.0194 |          -0.0008 |  -0.0013 |   -0.0003 |   0.0312 |         -1      |
| Qwen3-4B         | Kelmarsh        | current year |                0.0159 |                0.0162 |                0.0167 |           0.0008 |  -0.001  |    0.0025 |   0.8438 |          0.1429 |
| Qwen3-8B (4-bit) | all             | next year    |                0.0174 |                0.0181 |                0.0175 |           0.0002 |  -0.0007 |    0.001  |   0.4996 |          0.1534 |
| Qwen3-8B (4-bit) | all             | current year |                0.0159 |                0.0165 |                0.0157 |          -0.0002 |  -0.0009 |    0.0005 |   0.804  |         -0.0582 |
| Qwen3-8B (4-bit) | HoT development | next year    |                0.0166 |                0.0174 |                0.0161 |          -0.0005 |  -0.0018 |    0.001  |   0.412  |         -0.2121 |
| Qwen3-8B (4-bit) | HoT development | current year |                0.013  |                0.0137 |                0.0122 |          -0.0008 |  -0.0021 |    0.0005 |   0.3554 |         -0.2381 |
| Qwen3-8B (4-bit) | HoT test        | next year    |                0.0172 |                0.0178 |                0.018  |           0.0008 |  -0.0008 |    0.0024 |   0.4319 |          0.2035 |
| Qwen3-8B (4-bit) | HoT test        | current year |                0.0194 |                0.0203 |                0.0194 |          -0      |  -0.0011 |    0.0011 |   0.9187 |          0.0303 |
| Qwen3-8B (4-bit) | Kelmarsh        | next year    |                0.0197 |                0.0204 |                0.0201 |           0.0004 |  -0.0012 |    0.0018 |   0.4375 |          0.4286 |
| Qwen3-8B (4-bit) | Kelmarsh        | current year |                0.0161 |                0.0157 |                0.017  |           0.0009 |  -0.0001 |    0.0019 |   0.2188 |          0.619  |
| Phi-3.5-mini     | all             | next year    |                0.0172 |                0.0172 |                0.0172 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | all             | current year |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | HoT development | next year    |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | HoT development | current year |                0.0138 |                0.0138 |                0.0138 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | HoT test        | next year    |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | HoT test        | current year |                0.0203 |                0.0203 |                0.0203 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | Kelmarsh        | next year    |                0.0194 |                0.0194 |                0.0194 |           0      |   0      |    0      | nan      |        nan      |
| Phi-3.5-mini     | Kelmarsh        | current year |                0.0168 |                0.0168 |                0.0168 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | all             | next year    |                0.0172 |                0.0172 |                0.0172 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | all             | current year |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | HoT development | next year    |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | HoT development | current year |                0.0138 |                0.0138 |                0.0138 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | HoT test        | next year    |                0.0167 |                0.0167 |                0.0167 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | HoT test        | current year |                0.0203 |                0.0203 |                0.0203 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | Kelmarsh        | next year    |                0.0194 |                0.0194 |                0.0194 |           0      |   0      |    0      | nan      |        nan      |
| Granite-3.3-2B   | Kelmarsh        | current year |                0.0168 |                0.0168 |                0.0168 |           0      |   0      |    0      | nan      |        nan      |

## X5: flagging of wrong ratings by U (all 693 ratings)
| LLM              | target    | explainer              |   error rate |   AUROC |   AUROC CI low |   AUROC CI high |
|:-----------------|:----------|:-----------------------|-------------:|--------:|---------------:|----------------:|
| Qwen3-4B         | this year | Shapley, exact         |       0.3348 |  0.541  |         0.4898 |          0.5941 |
| Qwen3-4B         | this year | KernelSHAP, 32 samples |       0.3348 |  0.519  |         0.4773 |          0.5596 |
| Qwen3-4B         | this year | Saliency               |       0.3348 |  0.4903 |         0.4372 |          0.542  |
| Qwen3-4B         | this year | Input x gradient       |       0.3348 |  0.4912 |         0.4516 |          0.5346 |
| Qwen3-4B         | this year | Attention              |       0.3348 |  0.5534 |         0.5164 |          0.5979 |
| Qwen3-4B         | this year | Self-rationale         |       0.3348 |  0.5    |         0.5    |          0.5    |
| Qwen3-4B         | next year | Shapley, exact         |       0.4214 |  0.4849 |         0.4361 |          0.531  |
| Qwen3-4B         | next year | KernelSHAP, 32 samples |       0.4214 |  0.4885 |         0.4503 |          0.53   |
| Qwen3-4B         | next year | Saliency               |       0.4214 |  0.4964 |         0.4501 |          0.5425 |
| Qwen3-4B         | next year | Input x gradient       |       0.4214 |  0.5287 |         0.4867 |          0.5704 |
| Qwen3-4B         | next year | Attention              |       0.4214 |  0.4816 |         0.4338 |          0.5257 |
| Qwen3-4B         | next year | Self-rationale         |       0.4214 |  0.5    |         0.5    |          0.5    |
| Qwen3-8B (4-bit) | this year | KernelSHAP, 32 samples |       0.3102 |  0.4887 |         0.4413 |          0.5427 |
| Qwen3-8B (4-bit) | this year | Self-rationale         |       0.3102 |  0.5    |         0.5    |          0.5    |
| Qwen3-8B (4-bit) | next year | KernelSHAP, 32 samples |       0.3968 |  0.4819 |         0.4478 |          0.5162 |
| Qwen3-8B (4-bit) | next year | Self-rationale         |       0.3968 |  0.5    |         0.5    |          0.5    |
| Phi-3.5-mini     | this year | Shapley, exact         |       0.3651 |  0.5065 |         0.4602 |          0.5509 |
| Phi-3.5-mini     | this year | KernelSHAP, 32 samples |       0.3651 |  0.4987 |         0.4465 |          0.5506 |
| Phi-3.5-mini     | this year | Saliency               |       0.3651 |  0.4814 |         0.423  |          0.5306 |
| Phi-3.5-mini     | this year | Input x gradient       |       0.3651 |  0.481  |         0.4312 |          0.5284 |
| Phi-3.5-mini     | this year | Attention              |       0.3651 |  0.4927 |         0.4531 |          0.5295 |
| Phi-3.5-mini     | this year | LIME                   |       0.3651 |  0.5128 |         0.4619 |          0.5573 |
| Phi-3.5-mini     | this year | Self-rationale         |       0.3651 |  0.5    |         0.5    |          0.5    |
| Phi-3.5-mini     | next year | Shapley, exact         |       0.4127 |  0.5158 |         0.4676 |          0.5676 |
| Phi-3.5-mini     | next year | KernelSHAP, 32 samples |       0.4127 |  0.5009 |         0.4602 |          0.5403 |
| Phi-3.5-mini     | next year | Saliency               |       0.4127 |  0.5099 |         0.4642 |          0.5634 |
| Phi-3.5-mini     | next year | Input x gradient       |       0.4127 |  0.5124 |         0.4685 |          0.5593 |
| Phi-3.5-mini     | next year | Attention              |       0.4127 |  0.494  |         0.4504 |          0.537  |
| Phi-3.5-mini     | next year | LIME                   |       0.4127 |  0.4505 |         0.4101 |          0.4943 |
| Phi-3.5-mini     | next year | Self-rationale         |       0.4127 |  0.5    |         0.5    |          0.5    |
| Granite-3.3-2B   | this year | Shapley, exact         |       0.381  |  0.5022 |         0.4545 |          0.5544 |
| Granite-3.3-2B   | this year | KernelSHAP, 32 samples |       0.381  |  0.5078 |         0.4618 |          0.5553 |
| Granite-3.3-2B   | this year | Saliency               |       0.381  |  0.5158 |         0.4821 |          0.5471 |
| Granite-3.3-2B   | this year | Input x gradient       |       0.381  |  0.5133 |         0.4689 |          0.5576 |
| Granite-3.3-2B   | this year | Integrated gradients   |       0.381  |  0.4898 |         0.4434 |          0.5313 |
| Granite-3.3-2B   | this year | DeepLIFT               |       0.381  |  0.5165 |         0.4801 |          0.5579 |
| Granite-3.3-2B   | this year | Attention              |       0.381  |  0.5148 |         0.4764 |          0.5569 |
| Granite-3.3-2B   | this year | Self-rationale         |       0.381  |  0.4922 |         0.4784 |          0.506  |
| Granite-3.3-2B   | next year | Shapley, exact         |       0.4156 |  0.5231 |         0.4808 |          0.5664 |
| Granite-3.3-2B   | next year | KernelSHAP, 32 samples |       0.4156 |  0.5616 |         0.5303 |          0.5951 |
| Granite-3.3-2B   | next year | Saliency               |       0.4156 |  0.4849 |         0.4379 |          0.5324 |
| Granite-3.3-2B   | next year | Input x gradient       |       0.4156 |  0.5029 |         0.4519 |          0.5575 |
| Granite-3.3-2B   | next year | Integrated gradients   |       0.4156 |  0.5333 |         0.4925 |          0.5771 |
| Granite-3.3-2B   | next year | DeepLIFT               |       0.4156 |  0.5186 |         0.4702 |          0.5672 |
| Granite-3.3-2B   | next year | Attention              |       0.4156 |  0.4668 |         0.4258 |          0.5043 |
| Granite-3.3-2B   | next year | Self-rationale         |       0.4156 |  0.5008 |         0.4847 |          0.5158 |

## X6: what the rating follows and forecasts
| LLM              | subset          |   Spearman with current full share |   Spearman with next full share |   link b |   b CI low |   b CI high |      MAE |   MAE CI low |   MAE CI high |   minus persistence |   persistence CI low |   persistence CI high |   persistence relative |   persistence rank-biserial |   persistence Holm p |   minus fleet mean |   fleet mean CI low |   fleet mean CI high |   fleet mean relative |   fleet mean rank-biserial |   fleet mean Holm p |
|:-----------------|:----------------|-----------------------------------:|--------------------------------:|---------:|-----------:|------------:|---------:|-------------:|--------------:|--------------------:|---------------------:|----------------------:|-----------------------:|----------------------------:|---------------------:|-------------------:|--------------------:|---------------------:|----------------------:|---------------------------:|--------------------:|
| Qwen3-4B         | HoT development |                             0.4106 |                          0.0829 |   2.1654 |          0 |      5.1733 | nan      |     nan      |      nan      |            nan      |             nan      |              nan      |               nan      |                    nan      |             nan      |           nan      |            nan      |             nan      |              nan      |                   nan      |            nan      |
| Qwen3-4B         | HoT test        |                             0.2369 |                         -0.0612 |   2.1654 |          0 |      5.1733 |   0.0172 |       0.0104 |        0.0277 |             -0.008  |              -0.0137 |               -0.0038 |                -0.3175 |                     -0.9394 |               0.0001 |            -0.0004 |             -0.0013 |               0.0005 |               -0.0205 |                    -0.1342 |              1      |
| Qwen3-4B         | Kelmarsh        |                             0.2245 |                         -0.1429 |   2.1654 |          0 |      5.1733 |   0.0198 |       0.0113 |        0.0292 |             -0.0082 |              -0.015  |               -0.0039 |                -0.2923 |                     -1      |               0.1562 |             0.0005 |             -0.0012 |               0.0022 |                0.0281 |                     0.1429 |              1      |
| Qwen3-8B (4-bit) | HoT development |                             0.406  |                          0.0336 |   1.3318 |          0 |      3.9657 | nan      |     nan      |      nan      |            nan      |             nan      |              nan      |               nan      |                    nan      |             nan      |           nan      |            nan      |             nan      |              nan      |                   nan      |            nan      |
| Qwen3-8B (4-bit) | HoT test        |                             0.4077 |                         -0.1621 |   1.3318 |          0 |      3.9657 |   0.0172 |       0.0104 |        0.0277 |             -0.0079 |              -0.0137 |               -0.0035 |                -0.3153 |                     -0.8788 |               0.0005 |            -0.0003 |             -0.0013 |               0.0007 |               -0.0174 |                    -0.1429 |              1      |
| Qwen3-8B (4-bit) | Kelmarsh        |                             0.1347 |                         -0.3388 |   1.3318 |          0 |      3.9657 |   0.0196 |       0.011  |        0.0292 |             -0.0084 |              -0.0154 |               -0.0038 |                -0.2993 |                     -1      |               0.1562 |             0.0003 |             -0.0016 |               0.0021 |                0.0179 |                     0.2381 |              1      |
| Phi-3.5-mini     | HoT development |                             0.1878 |                          0.0668 |   0      |          0 |      1.8257 | nan      |     nan      |      nan      |            nan      |             nan      |              nan      |               nan      |                    nan      |             nan      |           nan      |            nan      |             nan      |              nan      |                   nan      |            nan      |
| Phi-3.5-mini     | HoT test        |                             0.2027 |                          0.0718 |   0      |          0 |      1.8257 |   0.0167 |       0.01   |        0.0272 |             -0.0085 |              -0.0141 |               -0.0041 |                -0.3373 |                     -0.8442 |               0.0012 |            -0.0009 |             -0.0012 |              -0.0005 |               -0.049  |                    -0.7792 |              0.0069 |
| Phi-3.5-mini     | Kelmarsh        |                            -0.0694 |                         -0.1184 |   0      |          0 |      1.8257 |   0.0194 |       0.0113 |        0.0284 |             -0.0086 |              -0.0157 |               -0.004  |                -0.3071 |                     -1      |               0.1562 |             0.0001 |             -0.0013 |               0.0016 |                0.0066 |                     0.0476 |              1      |
| Granite-3.3-2B   | HoT development |                             0.1686 |                         -0.116  |   0      |          0 |      2.5936 | nan      |     nan      |      nan      |            nan      |             nan      |              nan      |               nan      |                    nan      |             nan      |           nan      |            nan      |             nan      |              nan      |                   nan      |            nan      |
| Granite-3.3-2B   | HoT test        |                             0.1197 |                         -0.0518 |   0      |          0 |      2.5936 |   0.0167 |       0.01   |        0.0272 |             -0.0085 |              -0.0141 |               -0.0041 |                -0.3373 |                     -0.8442 |               0.0012 |            -0.0009 |             -0.0012 |              -0.0005 |               -0.049  |                    -0.7792 |              0.0069 |
| Granite-3.3-2B   | Kelmarsh        |                             0.0449 |                          0.102  |   0      |          0 |      2.5936 |   0.0194 |       0.0113 |        0.0284 |             -0.0086 |              -0.0157 |               -0.004  |                -0.3071 |                     -1      |               0.1562 |             0.0001 |             -0.0013 |               0.0016 |                0.0066 |                     0.0476 |              1      |

## X7: explanation-aware bands minus their controls (negative favours the explanations)
| LLM              | reports    | subset   | use      | explainer              |   difference |   CI low |   CI high |   relative |   relative CI low |   relative CI high |   rank-biserial |   turbines tested |        p |   Holm p |
|:-----------------|:-----------|:---------|:---------|:-----------------------|-------------:|---------:|----------:|-----------:|------------------:|-------------------:|----------------:|------------------:|---------:|---------:|
| Qwen3-4B         | original   | HoT test | widening | Shapley, exact         |      -0.0001 |  -0.0005 |    0.0001 |    -0.0024 |           -0.0076 |             0.0023 |         -0.0736 |                21 |   0.7854 |   1      |
| Qwen3-4B         | original   | HoT test | widening | KernelSHAP, 32 samples |      -0.0001 |  -0.0005 |    0.0004 |    -0.001  |           -0.008  |             0.0063 |         -0.0909 |                21 |   0.7335 |   1      |
| Qwen3-4B         | original   | HoT test | widening | Saliency               |      -0      |  -0.0002 |    0.0001 |    -0.0007 |           -0.0033 |             0.0019 |         -0.1082 |                21 |   0.6827 |   1      |
| Qwen3-4B         | original   | HoT test | widening | Input x gradient       |      -0      |  -0.0005 |    0.0005 |    -0      |           -0.0085 |             0.0078 |          0.0736 |                21 |   0.7854 |   1      |
| Qwen3-4B         | original   | HoT test | widening | Attention              |      -0.0005 |  -0.001  |    0.0001 |    -0.0076 |           -0.0164 |             0.0019 |         -0.4113 |                21 |   0.1032 |   0.5161 |
| Qwen3-4B         | original   | HoT test | widening | Self-rationale         |       0      |  -0      |    0      |     0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-4B         | original   | HoT test | gate     | Shapley, exact         |       0.0008 |   0.0002 |    0.0013 |     0.0123 |            0.0038 |             0.0217 |          0.5439 |                18 |   0.0432 |   0.2158 |
| Qwen3-4B         | original   | HoT test | gate     | KernelSHAP, 32 samples |      -0.0001 |  -0.0009 |    0.0006 |    -0.0018 |           -0.015  |             0.0096 |         -0.0095 |                14 |   1      |   1      |
| Qwen3-4B         | original   | HoT test | gate     | Saliency               |      -0      |  -0.0004 |    0.0003 |    -0.0008 |           -0.0073 |             0.0053 |          0.0147 |                16 |   0.9799 |   1      |
| Qwen3-4B         | original   | HoT test | gate     | Input x gradient       |       0.0002 |  -0.0002 |    0.0006 |     0.0035 |           -0.0028 |             0.0093 |          0.3595 |                17 |   0.2069 |   0.8276 |
| Qwen3-4B         | original   | HoT test | gate     | Attention              |      -0.0001 |  -0.0004 |    0.0003 |    -0.0013 |           -0.0071 |             0.0047 |         -0.1167 |                15 |   0.7197 |   1      |
| Qwen3-4B         | original   | HoT test | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-4B         | original   | Kelmarsh | widening | Shapley, exact         |       0      |  -0.0005 |    0.0004 |     0.0001 |           -0.0063 |             0.0062 |          0.0476 |                 6 |   1      |   1      |
| Qwen3-4B         | original   | Kelmarsh | widening | KernelSHAP, 32 samples |      -0      |  -0.0007 |    0.0007 |    -0.0003 |           -0.0093 |             0.0097 |         -0.0476 |                 6 |   1      |   1      |
| Qwen3-4B         | original   | Kelmarsh | widening | Saliency               |      -0      |  -0.0002 |    0.0001 |    -0.0007 |           -0.0027 |             0.0014 |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-4B         | original   | Kelmarsh | widening | Input x gradient       |       0.0004 |  -0.0004 |    0.0009 |     0.0052 |           -0.0055 |             0.0132 |          0.4286 |                 6 |   0.4375 |   1      |
| Qwen3-4B         | original   | Kelmarsh | widening | Attention              |      -0.0006 |  -0.0017 |    0.0007 |    -0.0081 |           -0.024  |             0.0097 |         -0.5238 |                 6 |   0.3125 |   1      |
| Qwen3-4B         | original   | Kelmarsh | widening | Self-rationale         |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-4B         | original   | Kelmarsh | gate     | Shapley, exact         |      -0.0004 |  -0.0014 |    0.0005 |    -0.0059 |           -0.0188 |             0.0064 |         -0.4286 |                 6 |   0.4375 |   1      |
| Qwen3-4B         | original   | Kelmarsh | gate     | KernelSHAP, 32 samples |      -0.0002 |  -0.0009 |    0.0005 |    -0.0031 |           -0.0128 |             0.007  |         -0.2    |                 5 |   1      |   1      |
| Qwen3-4B         | original   | Kelmarsh | gate     | Saliency               |       0.0002 |  -0.0004 |    0.0009 |     0.0028 |           -0.0054 |             0.0127 |          0.1429 |                 6 |   0.8438 |   1      |
| Qwen3-4B         | original   | Kelmarsh | gate     | Input x gradient       |      -0      |  -0.0007 |    0.0008 |    -0.0002 |           -0.0095 |             0.0116 |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-4B         | original   | Kelmarsh | gate     | Attention              |       0.001  |  -0.0001 |    0.0021 |     0.0133 |           -0.0017 |             0.0286 |          0.7143 |                 6 |   0.1562 |   0.7812 |
| Qwen3-4B         | original   | Kelmarsh | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-4B         | misleading | HoT test | widening | Shapley, exact         |      -0.0001 |  -0.0004 |    0.0001 |    -0.0019 |           -0.0058 |             0.0011 |         -0.1342 |                21 |   0.6091 |   1      |
| Qwen3-4B         | misleading | HoT test | widening | KernelSHAP, 32 samples |      -0.0003 |  -0.0011 |    0.0004 |    -0.0044 |           -0.0167 |             0.0057 |         -0.0736 |                21 |   0.7854 |   1      |
| Qwen3-4B         | misleading | HoT test | widening | Saliency               |      -0.0006 |  -0.0012 |   -0      |    -0.0096 |           -0.0189 |            -0.0006 |         -0.4286 |                21 |   0.0888 |   0.3552 |
| Qwen3-4B         | misleading | HoT test | widening | Input x gradient       |      -0.0014 |  -0.0024 |   -0.0003 |    -0.0212 |           -0.0376 |            -0.0053 |         -0.6017 |                21 |   0.0142 |   0.0708 |
| Qwen3-4B         | misleading | HoT test | widening | Attention              |      -0.0006 |  -0.001  |   -0.0003 |    -0.0093 |           -0.0146 |            -0.004  |         -0.6883 |                21 |   0.0043 |   0.0257 |
| Qwen3-4B         | misleading | HoT test | widening | Self-rationale         |      -0.0001 |  -0.0008 |    0.0004 |    -0.0017 |           -0.0124 |             0.0065 |          0.0909 |                21 |   0.7335 |   1      |
| Qwen3-4B         | misleading | HoT test | gate     | Shapley, exact         |       0.0008 |  -0.0002 |    0.0019 |     0.0132 |           -0.0027 |             0.0307 |          0.3203 |                17 |   0.2633 |   1      |
| Qwen3-4B         | misleading | HoT test | gate     | KernelSHAP, 32 samples |       0.0011 |   0.0002 |    0.0022 |     0.0185 |            0.0031 |             0.0357 |          0.4947 |                19 |   0.0602 |   0.3612 |
| Qwen3-4B         | misleading | HoT test | gate     | Saliency               |       0.001  |  -0.0018 |    0.0038 |     0.0156 |           -0.0282 |             0.0608 |          0.2208 |                21 |   0.3926 |   1      |
| Qwen3-4B         | misleading | HoT test | gate     | Input x gradient       |       0.0007 |  -0.0016 |    0.0028 |     0.0109 |           -0.0257 |             0.0456 |          0.2294 |                21 |   0.3737 |   1      |
| Qwen3-4B         | misleading | HoT test | gate     | Attention              |      -0.0001 |  -0.0012 |    0.0011 |    -0.0015 |           -0.0195 |             0.0175 |         -0.15   |                15 |   0.6387 |   1      |
| Qwen3-4B         | misleading | HoT test | gate     | Self-rationale         |       0.0005 |  -0.0002 |    0.0014 |     0.0078 |           -0.0028 |             0.0234 |          0.3333 |                 9 |   0.4258 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | Shapley, exact         |      -0.0001 |  -0.0002 |    0.0001 |    -0.0008 |           -0.0032 |             0.0014 |         -0.1429 |                 6 |   0.8438 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | KernelSHAP, 32 samples |      -0.0005 |  -0.0014 |    0.0006 |    -0.0065 |           -0.0184 |             0.0075 |         -0.4286 |                 6 |   0.4375 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | Saliency               |      -0.0006 |  -0.0021 |    0.001  |    -0.008  |           -0.0273 |             0.0132 |         -0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | Input x gradient       |      -0.0011 |  -0.0029 |    0.0006 |    -0.0143 |           -0.0381 |             0.0079 |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | Attention              |      -0.0004 |  -0.0009 |    0.0002 |    -0.0045 |           -0.012  |             0.003  |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | widening | Self-rationale         |      -0.0004 |  -0.0013 |    0.0005 |    -0.0055 |           -0.0169 |             0.0063 |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | Shapley, exact         |      -0.0007 |  -0.0024 |    0.0006 |    -0.01   |           -0.0325 |             0.0074 |         -0.0476 |                 6 |   1      |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | KernelSHAP, 32 samples |      -0.0006 |  -0.0013 |    0.0001 |    -0.0074 |           -0.0168 |             0.0016 |         -0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | Saliency               |       0.0011 |  -0.001  |    0.0035 |     0.0143 |           -0.0134 |             0.0465 |          0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | Input x gradient       |      -0.0006 |  -0.0028 |    0.0014 |    -0.0081 |           -0.0374 |             0.0182 |         -0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | Attention              |       0.0003 |  -0.0005 |    0.0011 |     0.0046 |           -0.0065 |             0.0145 |          0.4667 |                 5 |   1      |   1      |
| Qwen3-4B         | misleading | Kelmarsh | gate     | Self-rationale         |       0.0011 |  -0.0002 |    0.0026 |     0.0152 |           -0.0022 |             0.0348 |          0.6667 |                 3 |   1      |   1      |
| Qwen3-8B (4-bit) | original   | HoT test | widening | KernelSHAP, 32 samples |      -0.0001 |  -0.0002 |    0.0001 |    -0.0011 |           -0.0032 |             0.0008 |         -0.2554 |                21 |   0.3205 |   0.3205 |
| Qwen3-8B (4-bit) | original   | HoT test | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-8B (4-bit) | original   | HoT test | gate     | KernelSHAP, 32 samples |       0.001  |   0.0001 |    0.002  |     0.0164 |            0.0022 |             0.0318 |          0.4286 |                21 |   0.0888 |   0.0888 |
| Qwen3-8B (4-bit) | original   | HoT test | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-8B (4-bit) | original   | Kelmarsh | widening | KernelSHAP, 32 samples |       0      |  -0.0001 |    0.0002 |     0.0002 |           -0.0016 |             0.0023 |          0.0476 |                 6 |   1      |   1      |
| Qwen3-8B (4-bit) | original   | Kelmarsh | widening | Self-rationale         |       0      |  -0      |    0      |     0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-8B (4-bit) | original   | Kelmarsh | gate     | KernelSHAP, 32 samples |       0.0004 |  -0.001  |    0.0017 |     0.0057 |           -0.0143 |             0.0235 |          0.2381 |                 6 |   0.6875 |   0.6875 |
| Qwen3-8B (4-bit) | original   | Kelmarsh | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Qwen3-8B (4-bit) | misleading | HoT test | widening | KernelSHAP, 32 samples |       0.0001 |  -0      |    0.0001 |     0.0009 |           -0.0005 |             0.0023 |          0.342  |                21 |   0.179  |   0.179  |
| Qwen3-8B (4-bit) | misleading | HoT test | widening | Self-rationale         |       0.0001 |  -0.0001 |    0.0003 |     0.0023 |           -0.0013 |             0.0054 |          0.5152 |                21 |   0.0384 |   0.0769 |
| Qwen3-8B (4-bit) | misleading | HoT test | gate     | KernelSHAP, 32 samples |      -0.0001 |  -0.0009 |    0.0007 |    -0.0018 |           -0.0141 |             0.0112 |         -0.0526 |                18 |   0.865  |   1      |
| Qwen3-8B (4-bit) | misleading | HoT test | gate     | Self-rationale         |       0.0003 |  -0.0011 |    0.0016 |     0.0053 |           -0.0172 |             0.0259 |          0.0842 |                19 |   0.768  |   1      |
| Qwen3-8B (4-bit) | misleading | Kelmarsh | widening | KernelSHAP, 32 samples |      -0      |  -0.0002 |    0.0001 |    -0.0006 |           -0.0023 |             0.001  |         -0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-8B (4-bit) | misleading | Kelmarsh | widening | Self-rationale         |       0.0001 |  -0.0001 |    0.0002 |     0.0007 |           -0.0009 |             0.0027 |          0.2381 |                 6 |   0.6875 |   1      |
| Qwen3-8B (4-bit) | misleading | Kelmarsh | gate     | KernelSHAP, 32 samples |       0.0002 |  -0.0007 |    0.0014 |     0.0022 |           -0.0098 |             0.0197 |         -0.3333 |                 6 |   0.5625 |   1      |
| Qwen3-8B (4-bit) | misleading | Kelmarsh | gate     | Self-rationale         |      -0      |  -0.0015 |    0.0018 |    -0.0007 |           -0.0206 |             0.0244 |         -0.1429 |                 6 |   0.8438 |   1      |
| Phi-3.5-mini     | original   | HoT test | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | LIME                   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | LIME                   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | HoT test | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | LIME                   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | LIME                   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | original   | Kelmarsh | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Phi-3.5-mini     | misleading | HoT test | widening | Shapley, exact         |      -0      |  -0.0001 |    0      |    -0.0007 |           -0.0017 |             0.0002 |         -0.3247 |                21 |   0.2029 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | KernelSHAP, 32 samples |      -0.0001 |  -0.0002 |    0.0001 |    -0.0009 |           -0.0032 |             0.0014 |         -0.0476 |                21 |   0.8649 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | Saliency               |      -0      |  -0.0001 |    0      |    -0.0001 |           -0.001  |             0.0007 |         -0.039  |                21 |   0.8917 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | Input x gradient       |      -0.0002 |  -0.0004 |    0.0001 |    -0.0029 |           -0.0074 |             0.0018 |         -0.29   |                21 |   0.2572 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | Attention              |      -0      |  -0.0002 |    0.0001 |    -0.0005 |           -0.0026 |             0.0016 |         -0.1342 |                21 |   0.6091 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | LIME                   |       0.0001 |  -0.0001 |    0.0002 |     0.0014 |           -0.001  |             0.0038 |          0.2208 |                21 |   0.3926 |   1      |
| Phi-3.5-mini     | misleading | HoT test | widening | Self-rationale         |      -0.0001 |  -0.0006 |    0.0003 |    -0.0021 |           -0.0093 |             0.0044 |          0.0043 |                21 |   1      |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | Shapley, exact         |       0.0002 |  -0.0004 |    0.0007 |     0.0027 |           -0.0061 |             0.0114 |          0.2814 |                21 |   0.2722 |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | KernelSHAP, 32 samples |       0.0004 |  -0.0004 |    0.0013 |     0.0063 |           -0.0071 |             0.0214 |          0.1169 |                21 |   0.6578 |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | Saliency               |      -0.0001 |  -0.0011 |    0.001  |    -0.0013 |           -0.0176 |             0.0165 |         -0.0476 |                21 |   0.8649 |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | Input x gradient       |      -0.0001 |  -0.0011 |    0.0009 |    -0.0017 |           -0.0174 |             0.0145 |         -0.1169 |                21 |   0.6578 |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | Attention              |      -0.0003 |  -0.0007 |    0      |    -0.005  |           -0.0109 |             0.0004 |         -0.3971 |                16 |   0.1754 |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | LIME                   |       0.0001 |  -0.0003 |    0.0004 |     0.0009 |           -0.0048 |             0.0061 |          0.0882 |                16 |   0.782  |   1      |
| Phi-3.5-mini     | misleading | HoT test | gate     | Self-rationale         |       0      |  -0.0002 |    0.0002 |     0.0002 |           -0.0038 |             0.0038 |          0.0737 |                19 |   0.7983 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | Shapley, exact         |      -0      |  -0.0001 |    0.0001 |    -0.0002 |           -0.0017 |             0.001  |          0.1429 |                 6 |   0.8438 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | KernelSHAP, 32 samples |      -0      |  -0.0002 |    0.0002 |    -0.0003 |           -0.0028 |             0.0023 |         -0.2381 |                 6 |   0.6875 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | Saliency               |       0      |  -0.0001 |    0.0001 |     0.0002 |           -0.0013 |             0.0014 |          0.0476 |                 6 |   1      |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | Input x gradient       |       0      |  -0.0002 |    0.0002 |     0.0004 |           -0.0028 |             0.0031 |          0.0476 |                 6 |   1      |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | Attention              |       0      |  -0.0001 |    0.0002 |     0.0004 |           -0.0018 |             0.0022 |          0.3333 |                 6 |   0.5625 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | LIME                   |       0      |  -0.0002 |    0.0004 |     0.0006 |           -0.0031 |             0.006  |         -0.2381 |                 6 |   0.6875 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | widening | Self-rationale         |      -0      |  -0.0006 |    0.0005 |    -0.0003 |           -0.0084 |             0.0071 |          0.0476 |                 6 |   1      |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | Shapley, exact         |       0.0009 |  -0.0004 |    0.0022 |     0.0121 |           -0.0059 |             0.031  |          0.3333 |                 6 |   0.5625 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | KernelSHAP, 32 samples |      -0      |  -0.0012 |    0.001  |    -0.0004 |           -0.0172 |             0.0132 |          0.1429 |                 6 |   0.8438 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | Saliency               |      -0      |  -0.0023 |    0.0021 |    -0.0001 |           -0.0319 |             0.0294 |         -0.0476 |                 6 |   1      |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | Input x gradient       |      -0.0005 |  -0.0021 |    0.0013 |    -0.0075 |           -0.0294 |             0.0178 |         -0.3333 |                 6 |   0.5625 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | Attention              |       0.0001 |  -0.0006 |    0.0008 |     0.0018 |           -0.008  |             0.0119 |          0.1429 |                 6 |   0.8438 |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | LIME                   |       0      |  -0.0006 |    0.0007 |     0.0006 |           -0.0087 |             0.0104 |          0.0667 |                 5 |   1      |   1      |
| Phi-3.5-mini     | misleading | Kelmarsh | gate     | Self-rationale         |       0.0007 |  -0      |    0.0014 |     0.0095 |           -0.0003 |             0.0196 |          0.7143 |                 6 |   0.1562 |   1      |
| Granite-3.3-2B   | original   | HoT test | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Shapley, exact         |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | KernelSHAP, 32 samples |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Saliency               |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Input x gradient       |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | DeepLIFT               |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Attention              |      -0      |  -0      |    0      |    -0      |           -0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | HoT test | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | original   | Kelmarsh | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | HoT test | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | widening | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Shapley, exact         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | KernelSHAP, 32 samples |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Saliency               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Input x gradient       |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Integrated gradients   |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | DeepLIFT               |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Attention              |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |
| Granite-3.3-2B   | misleading | Kelmarsh | gate     | Self-rationale         |       0      |   0      |    0      |     0      |            0      |             0      |        nan      |                 0 | nan      | nan      |

## X8: share of attribution per sentence
| LLM              | explainer              | sentence    |   mean share |   ranked first |   ratings |
|:-----------------|:-----------------------|:------------|-------------:|---------------:|----------:|
| Qwen3-4B         | Shapley, exact         | gear_oil_t  |       0.0589 |         0      |       693 |
| Qwen3-4B         | Shapley, exact         | fault_stops |       0.295  |         0.6003 |       693 |
| Qwen3-4B         | Shapley, exact         | gen_bear_t  |       0.0822 |         0.0058 |       693 |
| Qwen3-4B         | Shapley, exact         | hub_height  |       0.0556 |         0      |       693 |
| Qwen3-4B         | Shapley, exact         | derated_pct |       0.1868 |         0.0996 |       693 |
| Qwen3-4B         | Shapley, exact         | transf_t    |       0.0562 |         0      |       693 |
| Qwen3-4B         | Shapley, exact         | stopped_h   |       0.2421 |         0.2944 |       693 |
| Qwen3-4B         | Shapley, exact         | site_id     |       0.0231 |         0      |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | gear_oil_t  |       0.0663 |         0.0058 |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | fault_stops |       0.2768 |         0.5599 |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | gen_bear_t  |       0.083  |         0.0159 |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | hub_height  |       0.0645 |         0      |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | derated_pct |       0.169  |         0.1212 |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | transf_t    |       0.0657 |         0.0072 |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | stopped_h   |       0.2281 |         0.29   |       693 |
| Qwen3-4B         | KernelSHAP, 32 samples | site_id     |       0.0466 |         0      |       693 |
| Qwen3-4B         | Saliency               | gear_oil_t  |       0.1618 |         0.2237 |       693 |
| Qwen3-4B         | Saliency               | fault_stops |       0.1231 |         0.0563 |       693 |
| Qwen3-4B         | Saliency               | gen_bear_t  |       0.1608 |         0.2092 |       693 |
| Qwen3-4B         | Saliency               | hub_height  |       0.0409 |         0      |       693 |
| Qwen3-4B         | Saliency               | derated_pct |       0.158  |         0.2179 |       693 |
| Qwen3-4B         | Saliency               | transf_t    |       0.1528 |         0.1573 |       693 |
| Qwen3-4B         | Saliency               | stopped_h   |       0.1403 |         0.1356 |       693 |
| Qwen3-4B         | Saliency               | site_id     |       0.0622 |         0      |       693 |
| Qwen3-4B         | Input x gradient       | gear_oil_t  |       0.1707 |         0.2049 |       693 |
| Qwen3-4B         | Input x gradient       | fault_stops |       0.1065 |         0.0866 |       693 |
| Qwen3-4B         | Input x gradient       | gen_bear_t  |       0.1605 |         0.1861 |       693 |
| Qwen3-4B         | Input x gradient       | hub_height  |       0.0471 |         0.0014 |       693 |
| Qwen3-4B         | Input x gradient       | derated_pct |       0.1472 |         0.1703 |       693 |
| Qwen3-4B         | Input x gradient       | transf_t    |       0.1713 |         0.2006 |       693 |
| Qwen3-4B         | Input x gradient       | stopped_h   |       0.1459 |         0.1457 |       693 |
| Qwen3-4B         | Input x gradient       | site_id     |       0.0507 |         0.0043 |       693 |
| Qwen3-4B         | Attention              | gear_oil_t  |       0.119  |         0.0924 |       693 |
| Qwen3-4B         | Attention              | fault_stops |       0.1014 |         0.1068 |       693 |
| Qwen3-4B         | Attention              | gen_bear_t  |       0.1299 |         0.1082 |       693 |
| Qwen3-4B         | Attention              | hub_height  |       0.0623 |         0.0159 |       693 |
| Qwen3-4B         | Attention              | derated_pct |       0.2181 |         0.3319 |       693 |
| Qwen3-4B         | Attention              | transf_t    |       0.1211 |         0.0981 |       693 |
| Qwen3-4B         | Attention              | stopped_h   |       0.0706 |         0.0029 |       693 |
| Qwen3-4B         | Attention              | site_id     |       0.1775 |         0.2439 |       693 |
| Qwen3-4B         | Self-rationale         | gear_oil_t  |       0.0005 |         0      |       693 |
| Qwen3-4B         | Self-rationale         | fault_stops |       0.4271 |         0.5354 |       693 |
| Qwen3-4B         | Self-rationale         | gen_bear_t  |       0.0029 |         0.0014 |       693 |
| Qwen3-4B         | Self-rationale         | hub_height  |       0      |         0      |       693 |
| Qwen3-4B         | Self-rationale         | derated_pct |       0.2376 |         0.1833 |       693 |
| Qwen3-4B         | Self-rationale         | transf_t    |       0.0043 |         0      |       693 |
| Qwen3-4B         | Self-rationale         | stopped_h   |       0.3276 |         0.2799 |       693 |
| Qwen3-4B         | Self-rationale         | site_id     |       0      |         0      |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | gear_oil_t  |       0.0853 |         0.0173 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | fault_stops |       0.2963 |         0.6089 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | gen_bear_t  |       0.0896 |         0.0289 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | hub_height  |       0.074  |         0.0144 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | derated_pct |       0.0891 |         0.0375 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | transf_t    |       0.0833 |         0.0231 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | stopped_h   |       0.2088 |         0.2612 |       693 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | site_id     |       0.0736 |         0.0087 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | gear_oil_t  |       0.0048 |         0.0029 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | fault_stops |       0.518  |         0.6999 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | gen_bear_t  |       0.0202 |         0.0101 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | hub_height  |       0      |         0      |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | derated_pct |       0.1082 |         0.062  |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | transf_t    |       0.0178 |         0.0043 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | stopped_h   |       0.3309 |         0.2208 |       693 |
| Qwen3-8B (4-bit) | Self-rationale         | site_id     |       0      |         0      |       693 |
| Phi-3.5-mini     | Shapley, exact         | gear_oil_t  |       0.0763 |         0.0101 |       693 |
| Phi-3.5-mini     | Shapley, exact         | fault_stops |       0.1837 |         0.2294 |       693 |
| Phi-3.5-mini     | Shapley, exact         | gen_bear_t  |       0.1299 |         0.1053 |       693 |
| Phi-3.5-mini     | Shapley, exact         | hub_height  |       0.0386 |         0      |       693 |
| Phi-3.5-mini     | Shapley, exact         | derated_pct |       0.1541 |         0.1039 |       693 |
| Phi-3.5-mini     | Shapley, exact         | transf_t    |       0.1204 |         0.0967 |       693 |
| Phi-3.5-mini     | Shapley, exact         | stopped_h   |       0.2557 |         0.4517 |       693 |
| Phi-3.5-mini     | Shapley, exact         | site_id     |       0.0412 |         0.0029 |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | gear_oil_t  |       0.0809 |         0.013  |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | fault_stops |       0.1738 |         0.241  |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | gen_bear_t  |       0.1249 |         0.1068 |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | hub_height  |       0.058  |         0.0014 |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | derated_pct |       0.1526 |         0.1241 |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | transf_t    |       0.1178 |         0.101  |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | stopped_h   |       0.2256 |         0.404  |       693 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | site_id     |       0.0665 |         0.0087 |       693 |
| Phi-3.5-mini     | Saliency               | gear_oil_t  |       0.1315 |         0.153  |       693 |
| Phi-3.5-mini     | Saliency               | fault_stops |       0.1524 |         0.1414 |       693 |
| Phi-3.5-mini     | Saliency               | gen_bear_t  |       0.1344 |         0.1385 |       693 |
| Phi-3.5-mini     | Saliency               | hub_height  |       0.0513 |         0      |       693 |
| Phi-3.5-mini     | Saliency               | derated_pct |       0.1802 |         0.2338 |       693 |
| Phi-3.5-mini     | Saliency               | transf_t    |       0.1279 |         0.1328 |       693 |
| Phi-3.5-mini     | Saliency               | stopped_h   |       0.1536 |         0.2006 |       693 |
| Phi-3.5-mini     | Saliency               | site_id     |       0.0688 |         0      |       693 |
| Phi-3.5-mini     | Input x gradient       | gear_oil_t  |       0.1377 |         0.1457 |       693 |
| Phi-3.5-mini     | Input x gradient       | fault_stops |       0.1471 |         0.1443 |       693 |
| Phi-3.5-mini     | Input x gradient       | gen_bear_t  |       0.1436 |         0.1602 |       693 |
| Phi-3.5-mini     | Input x gradient       | hub_height  |       0.0525 |         0.0058 |       693 |
| Phi-3.5-mini     | Input x gradient       | derated_pct |       0.1863 |         0.2597 |       693 |
| Phi-3.5-mini     | Input x gradient       | transf_t    |       0.1324 |         0.1241 |       693 |
| Phi-3.5-mini     | Input x gradient       | stopped_h   |       0.1466 |         0.1472 |       693 |
| Phi-3.5-mini     | Input x gradient       | site_id     |       0.0537 |         0.013  |       693 |
| Phi-3.5-mini     | Attention              | gear_oil_t  |       0.0939 |         0.0188 |       693 |
| Phi-3.5-mini     | Attention              | fault_stops |       0.0987 |         0.0823 |       693 |
| Phi-3.5-mini     | Attention              | gen_bear_t  |       0.1104 |         0.0361 |       693 |
| Phi-3.5-mini     | Attention              | hub_height  |       0.0471 |         0      |       693 |
| Phi-3.5-mini     | Attention              | derated_pct |       0.2552 |         0.518  |       693 |
| Phi-3.5-mini     | Attention              | transf_t    |       0.1106 |         0.0404 |       693 |
| Phi-3.5-mini     | Attention              | stopped_h   |       0.1109 |         0.1082 |       693 |
| Phi-3.5-mini     | Attention              | site_id     |       0.1733 |         0.1962 |       693 |
| Phi-3.5-mini     | LIME                   | gear_oil_t  |       0.1303 |         0.153  |       693 |
| Phi-3.5-mini     | LIME                   | fault_stops |       0.1121 |         0.0794 |       693 |
| Phi-3.5-mini     | LIME                   | gen_bear_t  |       0.1362 |         0.1674 |       693 |
| Phi-3.5-mini     | LIME                   | hub_height  |       0.129  |         0.1255 |       693 |
| Phi-3.5-mini     | LIME                   | derated_pct |       0.1203 |         0.1126 |       693 |
| Phi-3.5-mini     | LIME                   | transf_t    |       0.1329 |         0.1342 |       693 |
| Phi-3.5-mini     | LIME                   | stopped_h   |       0.1208 |         0.1097 |       693 |
| Phi-3.5-mini     | LIME                   | site_id     |       0.1184 |         0.1183 |       693 |
| Phi-3.5-mini     | Self-rationale         | gear_oil_t  |       0.0202 |         0.0072 |       693 |
| Phi-3.5-mini     | Self-rationale         | fault_stops |       0.4339 |         0.5758 |       693 |
| Phi-3.5-mini     | Self-rationale         | gen_bear_t  |       0.0577 |         0.0404 |       693 |
| Phi-3.5-mini     | Self-rationale         | hub_height  |       0      |         0      |       693 |
| Phi-3.5-mini     | Self-rationale         | derated_pct |       0.1544 |         0.127  |       693 |
| Phi-3.5-mini     | Self-rationale         | transf_t    |       0.0414 |         0.0332 |       693 |
| Phi-3.5-mini     | Self-rationale         | stopped_h   |       0.2924 |         0.2165 |       693 |
| Phi-3.5-mini     | Self-rationale         | site_id     |       0      |         0      |       693 |
| Granite-3.3-2B   | Shapley, exact         | gear_oil_t  |       0.0475 |         0      |       693 |
| Granite-3.3-2B   | Shapley, exact         | fault_stops |       0.2808 |         0.6046 |       693 |
| Granite-3.3-2B   | Shapley, exact         | gen_bear_t  |       0.0696 |         0.0029 |       693 |
| Granite-3.3-2B   | Shapley, exact         | hub_height  |       0.1999 |         0.1443 |       693 |
| Granite-3.3-2B   | Shapley, exact         | derated_pct |       0.1571 |         0.1645 |       693 |
| Granite-3.3-2B   | Shapley, exact         | transf_t    |       0.0734 |         0.0216 |       693 |
| Granite-3.3-2B   | Shapley, exact         | stopped_h   |       0.1292 |         0.0606 |       693 |
| Granite-3.3-2B   | Shapley, exact         | site_id     |       0.0424 |         0.0014 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | gear_oil_t  |       0.0714 |         0.0144 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | fault_stops |       0.234  |         0.4329 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | gen_bear_t  |       0.0845 |         0.0274 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | hub_height  |       0.1746 |         0.2092 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | derated_pct |       0.1469 |         0.1717 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | transf_t    |       0.0845 |         0.0346 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | stopped_h   |       0.1297 |         0.0938 |       693 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | site_id     |       0.0744 |         0.0159 |       693 |
| Granite-3.3-2B   | Saliency               | gear_oil_t  |       0.1534 |         0.1429 |       693 |
| Granite-3.3-2B   | Saliency               | fault_stops |       0.1598 |         0.1861 |       693 |
| Granite-3.3-2B   | Saliency               | gen_bear_t  |       0.1509 |         0.1602 |       693 |
| Granite-3.3-2B   | Saliency               | hub_height  |       0.0401 |         0      |       693 |
| Granite-3.3-2B   | Saliency               | derated_pct |       0.1854 |         0.3348 |       693 |
| Granite-3.3-2B   | Saliency               | transf_t    |       0.1377 |         0.1198 |       693 |
| Granite-3.3-2B   | Saliency               | stopped_h   |       0.1198 |         0.0563 |       693 |
| Granite-3.3-2B   | Saliency               | site_id     |       0.0529 |         0      |       693 |
| Granite-3.3-2B   | Input x gradient       | gear_oil_t  |       0.1376 |         0.1371 |       693 |
| Granite-3.3-2B   | Input x gradient       | fault_stops |       0.1932 |         0.2583 |       693 |
| Granite-3.3-2B   | Input x gradient       | gen_bear_t  |       0.1494 |         0.1631 |       693 |
| Granite-3.3-2B   | Input x gradient       | hub_height  |       0.0509 |         0.0058 |       693 |
| Granite-3.3-2B   | Input x gradient       | derated_pct |       0.1613 |         0.176  |       693 |
| Granite-3.3-2B   | Input x gradient       | transf_t    |       0.1315 |         0.1328 |       693 |
| Granite-3.3-2B   | Input x gradient       | stopped_h   |       0.127  |         0.1241 |       693 |
| Granite-3.3-2B   | Input x gradient       | site_id     |       0.049  |         0.0029 |       693 |
| Granite-3.3-2B   | Integrated gradients   | gear_oil_t  |       0.2348 |         0.381  |       693 |
| Granite-3.3-2B   | Integrated gradients   | fault_stops |       0.108  |         0.0837 |       693 |
| Granite-3.3-2B   | Integrated gradients   | gen_bear_t  |       0.1255 |         0.1472 |       693 |
| Granite-3.3-2B   | Integrated gradients   | hub_height  |       0.0618 |         0.0058 |       693 |
| Granite-3.3-2B   | Integrated gradients   | derated_pct |       0.1383 |         0.1371 |       693 |
| Granite-3.3-2B   | Integrated gradients   | transf_t    |       0.1188 |         0.114  |       693 |
| Granite-3.3-2B   | Integrated gradients   | stopped_h   |       0.1203 |         0.0938 |       693 |
| Granite-3.3-2B   | Integrated gradients   | site_id     |       0.0925 |         0.0375 |       693 |
| Granite-3.3-2B   | DeepLIFT               | gear_oil_t  |       0.1459 |         0.1472 |       693 |
| Granite-3.3-2B   | DeepLIFT               | fault_stops |       0.1609 |         0.1775 |       693 |
| Granite-3.3-2B   | DeepLIFT               | gen_bear_t  |       0.1471 |         0.1688 |       693 |
| Granite-3.3-2B   | DeepLIFT               | hub_height  |       0.058  |         0.0072 |       693 |
| Granite-3.3-2B   | DeepLIFT               | derated_pct |       0.162  |         0.2136 |       693 |
| Granite-3.3-2B   | DeepLIFT               | transf_t    |       0.1321 |         0.14   |       693 |
| Granite-3.3-2B   | DeepLIFT               | stopped_h   |       0.1277 |         0.1299 |       693 |
| Granite-3.3-2B   | DeepLIFT               | site_id     |       0.0662 |         0.0159 |       693 |
| Granite-3.3-2B   | Attention              | gear_oil_t  |       0.104  |         0.0245 |       693 |
| Granite-3.3-2B   | Attention              | fault_stops |       0.1099 |         0.0909 |       693 |
| Granite-3.3-2B   | Attention              | gen_bear_t  |       0.1071 |         0.0274 |       693 |
| Granite-3.3-2B   | Attention              | hub_height  |       0.0624 |         0      |       693 |
| Granite-3.3-2B   | Attention              | derated_pct |       0.2383 |         0.4935 |       693 |
| Granite-3.3-2B   | Attention              | transf_t    |       0.0999 |         0.0202 |       693 |
| Granite-3.3-2B   | Attention              | stopped_h   |       0.1224 |         0.1429 |       693 |
| Granite-3.3-2B   | Attention              | site_id     |       0.156  |         0.2006 |       693 |
| Granite-3.3-2B   | Self-rationale         | gear_oil_t  |       0.1626 |         0.176  |       693 |
| Granite-3.3-2B   | Self-rationale         | fault_stops |       0.1669 |         0.1587 |       693 |
| Granite-3.3-2B   | Self-rationale         | gen_bear_t  |       0.2198 |         0.1717 |       693 |
| Granite-3.3-2B   | Self-rationale         | hub_height  |       0.0106 |         0.0159 |       693 |
| Granite-3.3-2B   | Self-rationale         | derated_pct |       0.139  |         0.153  |       693 |
| Granite-3.3-2B   | Self-rationale         | transf_t    |       0.1318 |         0.1558 |       693 |
| Granite-3.3-2B   | Self-rationale         | stopped_h   |       0.1486 |         0.1385 |       693 |
| Granite-3.3-2B   | Self-rationale         | site_id     |       0.0207 |         0.0303 |       693 |

## X9: agreement of the ratings between LLMs (original wordings)
| LLM 1            | LLM 2            |   wordings |   Spearman, all |   Spearman within farm-years |   mean E 1 |   mean E 2 |
|:-----------------|:-----------------|-----------:|----------------:|-----------------------------:|-----------:|-----------:|
| Qwen3-4B         | Qwen3-8B (4-bit) |        693 |          0.6858 |                       0.6442 |     0.4182 |     0.4759 |
| Qwen3-4B         | Phi-3.5-mini     |        693 |          0.4792 |                       0.4361 |     0.4182 |     0.3691 |
| Qwen3-4B         | Granite-3.3-2B   |        693 |          0.374  |                       0.4108 |     0.4182 |     0.2587 |
| Qwen3-8B (4-bit) | Phi-3.5-mini     |        693 |          0.4693 |                       0.4877 |     0.4759 |     0.3691 |
| Qwen3-8B (4-bit) | Granite-3.3-2B   |        693 |          0.4206 |                       0.4127 |     0.4759 |     0.2587 |
| Phi-3.5-mini     | Granite-3.3-2B   |        693 |          0.3333 |                       0.3663 |     0.3691 |     0.2587 |

## X10: frozen screen for misleading evidence (threshold from the clean development wordings)
| LLM              | explainer              | subset          |   threshold |   false alarms, clean |   detected, 1 misleading |   detected, 2 misleading |   AUROC |   top wording has 2 misleading |   top CI low |   top CI high |   turbine-years |
|:-----------------|:-----------------------|:----------------|------------:|----------------------:|-------------------------:|-------------------------:|--------:|-------------------------------:|-------------:|--------------:|----------------:|
| Qwen3-4B         | Shapley, exact         | HoT development |      0.1285 |                0.1048 |                   0.2952 |                   0.419  |  0.6625 |                         0.5143 |       0.419  |        0.619  |             105 |
| Qwen3-4B         | Shapley, exact         | HoT test        |      0.1285 |                0.1071 |                   0.2857 |                   0.3571 |  0.6742 |                         0.4762 |       0.4048 |        0.5595 |              84 |
| Qwen3-4B         | Shapley, exact         | Kelmarsh        |      0.1285 |                0.0476 |                   0.381  |                   0.3333 |  0.6848 |                         0.4524 |       0.3089 |        0.619  |              42 |
| Qwen3-4B         | KernelSHAP, 32 samples | HoT development |      0.192  |                0.1048 |                   0.1524 |                   0.2381 |  0.6031 |                         0.4286 |       0.3429 |        0.5048 |             105 |
| Qwen3-4B         | KernelSHAP, 32 samples | HoT test        |      0.192  |                0.0714 |                   0.2024 |                   0.2857 |  0.6533 |                         0.4048 |       0.3095 |        0.5    |              84 |
| Qwen3-4B         | KernelSHAP, 32 samples | Kelmarsh        |      0.192  |                0      |                   0.1905 |                   0.1905 |  0.6927 |                         0.4762 |       0.3095 |        0.5958 |              42 |
| Qwen3-4B         | Saliency               | HoT development |      0.1423 |                0.1048 |                   0.6857 |                   0.9333 |  0.9039 |                         0.7524 |       0.6855 |        0.819  |             105 |
| Qwen3-4B         | Saliency               | HoT test        |      0.1423 |                0.0833 |                   0.8095 |                   0.9524 |  0.9485 |                         0.7619 |       0.6667 |        0.8455 |              84 |
| Qwen3-4B         | Saliency               | Kelmarsh        |      0.1423 |                0.0714 |                   0.619  |                   0.881  |  0.8832 |                         0.6905 |       0.619  |        0.7619 |              42 |
| Qwen3-4B         | Input x gradient       | HoT development |      0.2044 |                0.1048 |                   0.2381 |                   0.4095 |  0.6919 |                         0.5238 |       0.419  |        0.6095 |             105 |
| Qwen3-4B         | Input x gradient       | HoT test        |      0.2044 |                0.0476 |                   0.3095 |                   0.4881 |  0.7778 |                         0.5833 |       0.5    |        0.6551 |              84 |
| Qwen3-4B         | Input x gradient       | Kelmarsh        |      0.2044 |                0.0952 |                   0.3571 |                   0.5238 |  0.7823 |                         0.5476 |       0.381  |        0.6905 |              42 |
| Qwen3-4B         | Attention              | HoT development |      0.5167 |                0.1048 |                   0.0476 |                   0.1524 |  0.7185 |                         0.5429 |       0.4381 |        0.6476 |             105 |
| Qwen3-4B         | Attention              | HoT test        |      0.5167 |                0.0714 |                   0.0476 |                   0.0357 |  0.7652 |                         0.4405 |       0.3095 |        0.5714 |              84 |
| Qwen3-4B         | Attention              | Kelmarsh        |      0.5167 |                0.0714 |                   0.0714 |                   0.1429 |  0.7432 |                         0.4762 |       0.381  |        0.5714 |              42 |
| Qwen3-4B         | Self-rationale         | HoT development |      0      |                0      |                   0.1143 |                   0.3048 |  0.6048 |                         0.5016 |       0.454  |        0.5524 |             105 |
| Qwen3-4B         | Self-rationale         | HoT test        |      0      |                0      |                   0.0476 |                   0.2262 |  0.5685 |                         0.4683 |       0.4206 |        0.5198 |              84 |
| Qwen3-4B         | Self-rationale         | Kelmarsh        |      0      |                0      |                   0.119  |                   0.3095 |  0.6071 |                         0.504  |       0.4127 |        0.5595 |              42 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | HoT development |      0.2872 |                0.1048 |                   0.1333 |                   0.1714 |  0.5526 |                         0.3905 |       0.3048 |        0.4762 |             105 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | HoT test        |      0.2872 |                0.0238 |                   0.131  |                   0.1905 |  0.6007 |                         0.5    |       0.4048 |        0.5833 |              84 |
| Qwen3-8B (4-bit) | KernelSHAP, 32 samples | Kelmarsh        |      0.2872 |                0.119  |                   0.0952 |                   0.119  |  0.5411 |                         0.4286 |       0.2857 |        0.5714 |              42 |
| Qwen3-8B (4-bit) | Self-rationale         | HoT development |      0      |                0      |                   0.2857 |                   0.3714 |  0.6643 |                         0.4683 |       0.4095 |        0.527  |             105 |
| Qwen3-8B (4-bit) | Self-rationale         | HoT test        |      0      |                0      |                   0.2143 |                   0.3214 |  0.6339 |                         0.4583 |       0.3929 |        0.5218 |              84 |
| Qwen3-8B (4-bit) | Self-rationale         | Kelmarsh        |      0      |                0      |                   0.2381 |                   0.381  |  0.6548 |                         0.5079 |       0.4048 |        0.6151 |              42 |
| Phi-3.5-mini     | Shapley, exact         | HoT development |      0.1445 |                0.1048 |                   0.3429 |                   0.7143 |  0.7721 |                         0.6762 |       0.6    |        0.7429 |             105 |
| Phi-3.5-mini     | Shapley, exact         | HoT test        |      0.1445 |                0.0833 |                   0.3929 |                   0.5595 |  0.8026 |                         0.6786 |       0.5952 |        0.75   |              84 |
| Phi-3.5-mini     | Shapley, exact         | Kelmarsh        |      0.1445 |                0.119  |                   0.4048 |                   0.5952 |  0.7874 |                         0.6429 |       0.4762 |        0.7857 |              42 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | HoT development |      0.2241 |                0.1048 |                   0.219  |                   0.4095 |  0.6561 |                         0.581  |       0.514  |        0.6571 |             105 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | HoT test        |      0.2241 |                0.0238 |                   0.2857 |                   0.4524 |  0.7209 |                         0.5119 |       0.4286 |        0.6071 |              84 |
| Phi-3.5-mini     | KernelSHAP, 32 samples | Kelmarsh        |      0.2241 |                0.0714 |                   0.1429 |                   0.381  |  0.6613 |                         0.6429 |       0.5238 |        0.7619 |              42 |
| Phi-3.5-mini     | Saliency               | HoT development |      0.1506 |                0.1048 |                   0.8857 |                   0.981  |  0.9637 |                         0.6952 |       0.581  |        0.7905 |             105 |
| Phi-3.5-mini     | Saliency               | HoT test        |      0.1506 |                0.1429 |                   0.8452 |                   0.9524 |  0.9668 |                         0.6905 |       0.619  |        0.7619 |              84 |
| Phi-3.5-mini     | Saliency               | Kelmarsh        |      0.1506 |                0.2143 |                   0.7619 |                   1      |  0.9286 |                         0.7143 |       0.5714 |        0.8333 |              42 |
| Phi-3.5-mini     | Input x gradient       | HoT development |      0.2082 |                0.1048 |                   0.4381 |                   0.5143 |  0.7961 |                         0.5429 |       0.4667 |        0.619  |             105 |
| Phi-3.5-mini     | Input x gradient       | HoT test        |      0.2082 |                0.0714 |                   0.4167 |                   0.5238 |  0.7837 |                         0.5952 |       0.4762 |        0.7024 |              84 |
| Phi-3.5-mini     | Input x gradient       | Kelmarsh        |      0.2082 |                0.0714 |                   0.4524 |                   0.5476 |  0.8302 |                         0.5    |       0.4524 |        0.5476 |              42 |
| Phi-3.5-mini     | Attention              | HoT development |      0.5104 |                0.1048 |                   0.1714 |                   0.3429 |  0.7891 |                         0.5429 |       0.4379 |        0.6476 |             105 |
| Phi-3.5-mini     | Attention              | HoT test        |      0.5104 |                0      |                   0.1548 |                   0.2619 |  0.8154 |                         0.5595 |       0.4405 |        0.667  |              84 |
| Phi-3.5-mini     | Attention              | Kelmarsh        |      0.5104 |                0.0952 |                   0.119  |                   0.2143 |  0.657  |                         0.4524 |       0.3333 |        0.5952 |              42 |
| Phi-3.5-mini     | LIME                   | HoT development |      0.4156 |                0.1048 |                   0.0857 |                   0.1429 |  0.4983 |                         0.4476 |       0.3429 |        0.5619 |             105 |
| Phi-3.5-mini     | LIME                   | HoT test        |      0.4156 |                0.1548 |                   0.1548 |                   0.0833 |  0.5215 |                         0.369  |       0.2619 |        0.4762 |              84 |
| Phi-3.5-mini     | LIME                   | Kelmarsh        |      0.4156 |                0.1667 |                   0.2381 |                   0.0952 |  0.5445 |                         0.1667 |       0.1429 |        0.2143 |              42 |
| Phi-3.5-mini     | Self-rationale         | HoT development |      0      |                0      |                   0.0857 |                   0.381  |  0.6167 |                         0.5587 |       0.4888 |        0.6413 |             105 |
| Phi-3.5-mini     | Self-rationale         | HoT test        |      0      |                0      |                   0.0833 |                   0.25   |  0.5833 |                         0.4722 |       0.4246 |        0.5159 |              84 |
| Phi-3.5-mini     | Self-rationale         | Kelmarsh        |      0      |                0      |                   0.0714 |                   0.2619 |  0.5833 |                         0.4802 |       0.4524 |        0.5079 |              42 |
| Granite-3.3-2B   | Shapley, exact         | HoT development |      0.3448 |                0.1048 |                   0.0667 |                   0.1238 |  0.3556 |                         0.3048 |       0.2    |        0.4095 |             105 |
| Granite-3.3-2B   | Shapley, exact         | HoT test        |      0.3448 |                0.0357 |                   0.2024 |                   0.131  |  0.4318 |                         0.2024 |       0.119  |        0.2976 |              84 |
| Granite-3.3-2B   | Shapley, exact         | Kelmarsh        |      0.3448 |                0.0714 |                   0.0952 |                   0.0952 |  0.4161 |                         0.2857 |       0.1905 |        0.381  |              42 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | HoT development |      0.3876 |                0.1048 |                   0.0571 |                   0.0667 |  0.4086 |                         0.2857 |       0.2    |        0.3619 |             105 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | HoT test        |      0.3876 |                0.0833 |                   0.1429 |                   0.0595 |  0.4953 |                         0.2976 |       0.2143 |        0.381  |              84 |
| Granite-3.3-2B   | KernelSHAP, 32 samples | Kelmarsh        |      0.3876 |                0.0238 |                   0.1429 |                   0.0238 |  0.4787 |                         0.2619 |       0.119  |        0.381  |              42 |
| Granite-3.3-2B   | Saliency               | HoT development |      0.1292 |                0.1048 |                   0.8095 |                   0.9524 |  0.9577 |                         0.7905 |       0.7333 |        0.8571 |             105 |
| Granite-3.3-2B   | Saliency               | HoT test        |      0.1292 |                0.0714 |                   0.8333 |                   0.9762 |  0.9689 |                         0.7857 |       0.6905 |        0.869  |              84 |
| Granite-3.3-2B   | Saliency               | Kelmarsh        |      0.1292 |                0.0238 |                   0.7381 |                   0.9524 |  0.943  |                         0.881  |       0.8095 |        0.9524 |              42 |
| Granite-3.3-2B   | Input x gradient       | HoT development |      0.2147 |                0.1048 |                   0.2667 |                   0.5429 |  0.744  |                         0.6381 |       0.5238 |        0.7429 |             105 |
| Granite-3.3-2B   | Input x gradient       | HoT test        |      0.2147 |                0.0476 |                   0.2619 |                   0.5238 |  0.7928 |                         0.6429 |       0.5714 |        0.7143 |              84 |
| Granite-3.3-2B   | Input x gradient       | Kelmarsh        |      0.2147 |                0.0476 |                   0.3333 |                   0.6429 |  0.8126 |                         0.5952 |       0.5238 |        0.6667 |              42 |
| Granite-3.3-2B   | Integrated gradients   | HoT development |      0.2725 |                0.1048 |                   0.2    |                   0.2571 |  0.6171 |                         0.3905 |       0.3048 |        0.4857 |             105 |
| Granite-3.3-2B   | Integrated gradients   | HoT test        |      0.2725 |                0.1071 |                   0.2024 |                   0.2857 |  0.6526 |                         0.4286 |       0.3452 |        0.5357 |              84 |
| Granite-3.3-2B   | Integrated gradients   | Kelmarsh        |      0.2725 |                0.1429 |                   0.2381 |                   0.3571 |  0.6037 |                         0.381  |       0.2619 |        0.5238 |              42 |
| Granite-3.3-2B   | DeepLIFT               | HoT development |      0.2635 |                0.1048 |                   0.2667 |                   0.2952 |  0.6608 |                         0.381  |       0.2857 |        0.4857 |             105 |
| Granite-3.3-2B   | DeepLIFT               | HoT test        |      0.2635 |                0.0357 |                   0.1548 |                   0.3571 |  0.7594 |                         0.5595 |       0.464  |        0.6667 |              84 |
| Granite-3.3-2B   | DeepLIFT               | Kelmarsh        |      0.2635 |                0.0476 |                   0.2143 |                   0.2857 |  0.7375 |                         0.4762 |       0.3333 |        0.5958 |              42 |
| Granite-3.3-2B   | Attention              | HoT development |      0.4253 |                0.1048 |                   0.419  |                   0.619  |  0.8046 |                         0.5905 |       0.4952 |        0.6857 |             105 |
| Granite-3.3-2B   | Attention              | HoT test        |      0.4253 |                0.0476 |                   0.4286 |                   0.619  |  0.8182 |                         0.5595 |       0.4405 |        0.6786 |              84 |
| Granite-3.3-2B   | Attention              | Kelmarsh        |      0.4253 |                0      |                   0.2857 |                   0.5238 |  0.6987 |                         0.5476 |       0.4048 |        0.7143 |              42 |
| Granite-3.3-2B   | Self-rationale         | HoT development |      0      |                0.0952 |                   0.1143 |                   0.3429 |  0.5626 |                         0.4857 |       0.4206 |        0.5556 |             105 |
| Granite-3.3-2B   | Self-rationale         | HoT test        |      0      |                0.0357 |                   0.2262 |                   0.2976 |  0.6132 |                         0.4464 |       0.379  |        0.5238 |              84 |
| Granite-3.3-2B   | Self-rationale         | Kelmarsh        |      0      |                0.0476 |                   0.119  |                   0.3571 |  0.5935 |                         0.504  |       0.4087 |        0.6071 |              42 |
