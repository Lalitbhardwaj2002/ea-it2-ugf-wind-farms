# Computed tables of the article

Made by `tools/make_journal_tables.py`. Each table is also a CSV file in this folder. The source files are in `analysis_xai/` unless a folder is given.

## Table 3

The two wind farms. Stopped and derated shares are means over the turbines, lowest and highest year.

Source: data/real/journal_*_shares.csv, data/journal_benchmark.json. File: `Table3_data.csv`

| Item | Hill of Towie | Kelmarsh |
|---|---|---|
| Role | Development (reports for 2016–2020) and test (2021–2024) | External test (reports for 2017–2023) |
| Turbines | 21 Siemens SWT-2.3-VS-82, 2.3 MW each (48.3 MW) | 6 Senvion MM92, 2.05 MW each (12.3 MW) |
| Rotor diameter, hub height | 82 m, 59 m | 92 m, 78.5 m (68.5 m for two turbines) |
| Commissioned | 2012, with a blade upgrade in 2021–2023 (mostly 2022) | 2016 |
| Expected power | Own power curve of each turbine and year, from normal running | Operator's learned power curve in the SCADA records |
| External causes removed | Grid, environment and communication stops, and setpoints below 10 % of rated | IEC 61400-26-1 stops out of electrical or environmental specification and requested shutdowns, and curtailment |
| Stopped share of a year | 1.0–3.9 % | 0.4–4.2 % |
| Derated share of a year | 0.2–0.9 % | 1.2–2.3 % |
| Turbine-years rated (ratings) | 189 (567) | 42 (126) |
| Licence | CC BY 4.0 | CC BY 4.0 |

## Table 5

Quality of the explanations on the main reports, with the 95 % interval of the gain. Plausibility is 0.81 by chance. Time is per explanation on one T4 GPU (not measured for deletion).

Source: x1_quality, c2_quality. File: `Table5_explain.csv`

| Method | Faithfulness gain | Plausibility | Stability $τ$ | Time (s) |
|---|---|---|---|---|
| *Qwen3-4B* |  |  |  |  |
| Shapley, exact | 0.092 (0.085 to 0.098) | 0.948 | 0.54 | 53.2 |
| KernelSHAP, 32 subsets | 0.081 (0.075 to 0.087) | 0.920 | 0.36 | 8.2 |
| Saliency | 0.017 (0.012 to 0.021) | 0.986 | 0.39 | 0.8 |
| Input × gradient | 0.007 (0.003 to 0.010) | 0.930 | 0.15 | 0.8 |
| Attention | −0.001 (−0.004 to 0.002) | 0.841 | 0.16 | 2.0 |
| Self-rationale | 0.072 (0.067 to 0.078) | 0.904 | 0.61 | 0.6 |
| Deletion | 0.083 (0.079 to 0.087) | 0.872 | 0.09 | – |
| *Phi-3.5-mini* |  |  |  |  |
| Shapley, exact | 0.056 (0.051 to 0.062) | 0.952 | 0.43 | 53.5 |
| KernelSHAP, 32 subsets | 0.045 (0.040 to 0.050) | 0.917 | 0.27 | 8.1 |
| Saliency | 0.037 (0.032 to 0.042) | 0.986 | 0.43 | 0.8 |
| Input × gradient | 0.018 (0.015 to 0.022) | 0.927 | 0.15 | 0.8 |
| Attention | 0.010 (0.007 to 0.013) | 0.880 | 0.30 | 1.9 |
| Self-rationale | 0.030 (0.025 to 0.036) | 0.908 | 0.48 | 0.6 |
| Deletion | 0.059 (0.056 to 0.063) | 0.859 | 0.05 | – |
| *Granite-3.3-2B* |  |  |  |  |
| Shapley, exact | 0.050 (0.045 to 0.054) | 0.816 | 0.42 | 41.9 |
| KernelSHAP, 32 subsets | 0.037 (0.032 to 0.042) | 0.808 | 0.21 | 6.4 |
| Saliency | 0.031 (0.026 to 0.036) | 0.993 | 0.45 | 0.7 |
| Input × gradient | 0.027 (0.023 to 0.032) | 0.932 | 0.15 | 0.7 |
| Attention | 0.018 (0.013 to 0.023) | 0.867 | 0.34 | 2.5 |
| Self-rationale | 0.027 (0.022 to 0.031) | 0.871 | 0.10 | 1.4 |
| Deletion | 0.087 (0.082 to 0.092) | 0.885 | 0.14 | – |
| *Qwen3-8B (4-bit)* |  |  |  |  |
| KernelSHAP, 32 subsets | 0.064 (0.054 to 0.075) | 0.886 | 0.23 | 13.4 |
| Self-rationale | 0.067 (0.057 to 0.077) | 0.900 | 0.66 | 1.0 |
| Deletion | 0.105 (0.097 to 0.114) | 0.871 | 0.10 | – |

## Table 6

Rating changes by one / two misleading facts: mean size, share of ratings that moved by more than half a letter step, and size of the change by the control twin.

Source: c3_steps, unnamed/c3_steps. File: `Table6_change.csv`

| LLM | Named facts: Size | Named facts: Moved | Named facts: Control | Unnamed facts: Size | Unnamed facts: Moved | Unnamed facts: Control |
|---|---|---|---|---|---|---|
| Qwen3-4B | 0.040 / 0.063 | 18 % / 30 % | 0.024 / 0.030 | 0.066 / 0.120 | 32 % / 57 % | 0.037 / 0.071 |
| Phi-3.5-mini | 0.047 / 0.049 | 17 % / 17 % | 0.022 / 0.034 | 0.075 / 0.101 | 39 % / 52 % | 0.054 / 0.074 |
| Granite-3.3-2B | 0.046 / 0.057 | 16 % / 23 % | 0.024 / 0.035 | 0.063 / 0.079 | 25 % / 32 % | 0.052 / 0.064 |
| Qwen3-8B (4-bit) | 0.075 / 0.103 | 31 % / 39 % | 0.043 / 0.050 | – | – | – |

## Table 7

Reaction to named misleading facts. Response with 95 % interval (0.5 means none), mean weight of the turbine's own sentence and of the other turbine's fact on the same quantity, and share of pairs in which the own sentence weighs more.

Source: x2_detection, e1_length, e4_own_other, c4_response, c8_twins. File: `Table7_response.csv`

| Method | Response | Per token | Own / other | Own ahead |
|---|---|---|---|---|
| *Qwen3-4B* |  |  |  |  |
| Shapley, exact | 0.67 (0.64 to 0.70) | 0.55 | 0.249 / 0.064 | 88 % |
| KernelSHAP, 32 subsets | 0.64 (0.60 to 0.67) | 0.54 | 0.229 / 0.075 | 85 % |
| Saliency | 0.92 (0.90 to 0.94) | 0.89 | 0.109 / 0.124 | 37 % |
| Input × gradient | 0.74 (0.71 to 0.77) | 0.70 | 0.109 / 0.107 | 50 % |
| Attention | 0.74 (0.70 to 0.79) | 0.73 | 0.071 / 0.215 | 8 % |
| Self-rationale | 0.59 (0.58 to 0.61) | 0.59 | 0.369 / 0.056 | 79 % |
| Deletion | 0.57 (0.53 to 0.61) | 0.53 | 0.188 / 0.099 | 63 % |
| *Phi-3.5-mini* |  |  |  |  |
| Shapley, exact | 0.79 (0.75 to 0.82) | 0.73 | 0.200 / 0.091 | 79 % |
| KernelSHAP, 32 subsets | 0.68 (0.65 to 0.72) | 0.62 | 0.179 / 0.103 | 69 % |
| Saliency | 0.96 (0.95 to 0.97) | 0.91 | 0.131 / 0.138 | 45 % |
| Input × gradient | 0.80 (0.77 to 0.83) | 0.74 | 0.139 / 0.130 | 51 % |
| Attention | 0.78 (0.74 to 0.81) | 0.76 | 0.096 / 0.236 | 19 % |
| Self-rationale | 0.60 (0.58 to 0.61) | 0.60 | 0.320 / 0.054 | 76 % |
| Deletion | 0.61 (0.57 to 0.65) | 0.54 | 0.161 / 0.121 | 58 % |
| *Granite-3.3-2B* |  |  |  |  |
| Shapley, exact | 0.39 (0.36 to 0.43) | 0.27 | 0.197 / 0.101 | 75 % |
| KernelSHAP, 32 subsets | 0.45 (0.41 to 0.50) | 0.35 | 0.173 / 0.111 | 68 % |
| Saliency | 0.96 (0.95 to 0.97) | 0.93 | 0.119 / 0.125 | 43 % |
| Input × gradient | 0.78 (0.74 to 0.81) | 0.72 | 0.137 / 0.124 | 52 % |
| Attention | 0.79 (0.76 to 0.82) | 0.72 | 0.101 / 0.199 | 29 % |
| Self-rationale | 0.59 (0.56 to 0.61) | 0.59 | 0.169 / 0.084 | 60 % |
| Deletion | 0.64 (0.60 to 0.67) | 0.58 | 0.186 / 0.113 | 60 % |
| *Qwen3-8B (4-bit)* |  |  |  |  |
| KernelSHAP, 32 subsets | 0.57 (0.52 to 0.62) | 0.50 | 0.229 / 0.095 | 80 % |
| Self-rationale | 0.65 (0.63 to 0.67) | 0.65 | 0.385 / 0.084 | 76 % |
| Deletion | 0.62 (0.59 to 0.65) | 0.58 | 0.169 / 0.142 | 56 % |

## Table 8

Signed credit $X$ against the known change $d$ for one / two misleading facts, with 95 % intervals (98.3 % for unnamed facts). Limit is the upper limit of exchanged scores. Right sign is the share of larger changes whose direction was shown correctly.

Source: t1_split, unnamed/u2_credit. File: `Table8_credit.csv`

|  | Correlation of $X$ with $d$: Exact Shapley, 1 fact | Correlation of $X$ with $d$: Exact Shapley, 2 facts | Correlation of $X$ with $d$: Limit | Correlation of $X$ with $d$: KernelSHAP | Right sign: By sign of $X$ | Right sign: By rating rule |
|---|---|---|---|---|---|---|
| *Qwen3-4B* |  |  |  |  |  |  |
| Named facts | 0.54 (0.39 to 0.67) | 0.59 (0.50 to 0.68) | 0.17 / 0.21 | 0.39 / 0.41 | 90 % / 90 % | 71 % / 81 % |
| Unnamed facts | 0.61 (0.49 to 0.71) | 0.68 (0.58 to 0.78) | 0.14 / 0.22 | 0.46 / 0.48 | 97 % / 98 % | 84 % / 95 % |
| *Phi-3.5-mini* |  |  |  |  |  |  |
| Named facts | 0.47 (0.32 to 0.60) | 0.46 (0.35 to 0.56) | 0.23 / 0.19 | 0.28 / 0.31 | 72 % / 79 % | 79 % / 74 % |
| Unnamed facts | 0.65 (0.52 to 0.75) | 0.58 (0.52 to 0.65) | 0.17 / 0.14 | 0.47 / 0.35 | 97 % / 99 % | 86 % / 92 % |
| *Granite-3.3-2B* |  |  |  |  |  |  |
| Named facts | 0.50 (0.37 to 0.60) | 0.55 (0.46 to 0.64) | 0.22 / 0.24 | 0.37 / 0.39 | 86 % / 87 % | 67 % / 81 % |
| Unnamed facts | 0.63 (0.51 to 0.74) | 0.52 (0.45 to 0.61) | 0.16 / 0.22 | 0.42 / 0.36 | 98 % / 97 % | 60 % / 91 % |

## Table S1

Three methods that gave complete results for one LLM only, with the measures of the article and named facts. The last row is the mean absolute error of Eq. (6) relative to the mean size of the change, which would be zero if the scores added up to the rating.

Source: x1_quality, x2_detection, e1_length, e2_influence, e3_exposure, e4_own_other, e8_signed, t2_residual. File: `TableS1_partial.csv`

| Measure | LIME, Phi-3.5-mini | Integrated gradients, Granite-3.3-2B | DeepLIFT, Granite-3.3-2B |
|---|---|---|---|
| Faithfulness gain | 0.001 (−0.002 to 0.004) | 0.006 (0.002 to 0.011) | 0.019 (0.014 to 0.024) |
| Sufficiency gain | −0.001 | 0.026 | 0.027 |
| Plausibility (average precision) | 0.813 | 0.880 | 0.913 |
| Precision@6 | 0.752 | 0.776 | 0.816 |
| Irrelevant share $U$ | 0.247 | 0.154 | 0.124 |
| Stability $τ$ | 0.01 | 0.05 | 0.10 |
| Seconds per explanation | 25.3 | 8.1 | 1.3 |
| Response (AUROC) | 0.52 (0.47 to 0.56) | 0.63 (0.58 to 0.67) | 0.71 (0.67 to 0.74) |
| Response per token | 0.44 | 0.58 | 0.65 |
| Exposure, 0 / 1 / 2 facts | 0.67 / 0.42 / 0.72 | 0.39 / 0.38 / 0.65 | 0.24 / 0.38 / 0.58 |
| Own ahead | 45 % | 47 % | 54 % |
| $V$ and \|$d$\|, 1 / 2 facts | −0.06 / −0.02 | 0.06 / 0.02 | 0.04 / 0.00 |
| $X$ and $d$, 1 fact | 0.14 (0.06 to 0.23) | −0.02 (−0.17 to 0.13) | −0.11 (−0.27 to 0.04) |
| $X$ and $d$, 2 facts | −0.08 (−0.19 to 0.04) | 0.28 (0.16 to 0.39) | −0.01 (−0.14 to 0.11) |
| Relative error of Eq. (6) | 1.9 | 4.1 | 7.1 |

## Table S2

Further measures on the main reports. A positive sufficiency gain is better than random. By chance precision@6 is 0.75 and the irrelevant share $U$ 0.25. The columns are Qwen3-4B (Q4), Phi-3.5-mini (P), Granite-3.3-2B (G) and Qwen3-8B (Q8).

Source: x1_quality, c2_quality. File: `TableS2_further.csv`

| Method | Sufficiency gain: Q4 | Sufficiency gain: P | Sufficiency gain: G | Sufficiency gain: Q8 | Precision@6: Q4 | Precision@6: P | Precision@6: G | Precision@6: Q8 | Irrelevant share $U$: Q4 | Irrelevant share $U$: P | Irrelevant share $U$: G | Irrelevant share $U$: Q8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shapley, exact | 0.032 | 0.021 | 0.000 | – | 0.850 | 0.859 | 0.759 | – | 0.079 | 0.080 | 0.242 | – |
| KernelSHAP, 32 subsets | 0.039 | 0.025 | −0.005 | −0.023 | 0.811 | 0.812 | 0.749 | 0.777 | 0.111 | 0.124 | 0.249 | 0.148 |
| Saliency | 0.020 | 0.040 | 0.034 | – | 0.949 | 0.954 | 0.970 | – | 0.103 | 0.120 | 0.093 | – |
| Input × gradient | 0.016 | 0.029 | 0.029 | – | 0.827 | 0.829 | 0.833 | – | 0.098 | 0.106 | 0.100 | – |
| Attention | 0.018 | 0.028 | 0.012 | – | 0.800 | 0.852 | 0.831 | – | 0.240 | 0.220 | 0.218 | – |
| Self-rationale | 0.032 | 0.026 | 0.038 | −0.055 | 0.785 | 0.794 | 0.761 | 0.783 | 0.000 | 0.000 | 0.031 | 0.000 |
| Deletion | 0.057 | 0.037 | 0.040 | 0.053 | 0.781 | 0.776 | 0.778 | 0.782 | 0.150 | 0.187 | 0.134 | 0.174 |

## Table S3

Exposure, as wordings with 0 / 1 / 2 named facts. By chance it is 0.64 / 0.38 / 0.64. The self-rationale names two sentences only, so its third place is random.

Source: e3_exposure, c8_twins. File: `TableS3_exposure.csv`

| Method | Qwen3-4B | Phi-3.5-mini | Granite-3.3-2B | Qwen3-8B (4-bit) |
|---|---|---|---|---|
| Shapley, exact | 0.04 / 0.16 / 0.21 | 0.05 / 0.20 / 0.40 | 0.79 / 0.26 / 0.48 | – |
| KernelSHAP, 32 subsets | 0.16 / 0.19 / 0.34 | 0.18 / 0.28 / 0.52 | 0.64 / 0.32 / 0.58 | 0.38 / 0.24 / 0.52 |
| Saliency | 0.01 / 0.38 / 0.59 | 0.01 / 0.67 / 0.77 | 0.00 / 0.36 / 0.70 | – |
| Input × gradient | 0.14 / 0.35 / 0.55 | 0.15 / 0.48 / 0.64 | 0.15 / 0.37 / 0.67 | – |
| Attention | 0.60 / 0.88 / 0.98 | 0.49 / 0.81 / 0.95 | 0.61 / 0.74 / 0.87 | – |
| Self-rationale | 0.33 / 0.24 / 0.52 | 0.33 / 0.24 / 0.54 | 0.38 / 0.28 / 0.55 | 0.33 / 0.38 / 0.57 |
| Deletion | 0.36 / 0.33 / 0.56 | 0.47 / 0.48 / 0.64 | 0.33 / 0.40 / 0.58 | 0.39 / 0.42 / 0.66 |

## Table S4

Signed shift by named facts, positive if the rating moved the way the facts point, with 95 % interval. Misled is the share of ratings that moved this way with two facts. The last two columns use the 137 twins whose two facts point in the same direction.

Source: x4_shift. File: `TableS4_shift.csv`

| LLM | Signed shift, 1 fact | Signed shift, 2 facts | Misled |
|---|---|---|---|
| Qwen3-4B | 0.006 (−0.002 to 0.012) | 0.018 (0.002 to 0.031) | 60 % |
| Phi-3.5-mini | −0.005 (−0.011 to 0.001) | 0.004 (−0.005 to 0.014) | 50 % |
| Granite-3.3-2B | −0.001 (−0.009 to 0.007) | 0.005 (−0.008 to 0.018) | 49 % |
| Qwen3-8B (4-bit) | 0.003 (−0.011 to 0.018) | 0.013 (−0.004 to 0.030) | 45 % |

## Table S5

The two steps of the change by named facts, Eq. (S1). Sizes are mean absolute changes for one / two facts. Content is the part of the variation of $d$ that belongs to the content step. The signed shifts use the 368 twins whose facts point one way, with 95 % interval.

Source: c3_steps, c3b_tests. File: `TableS5_steps.csv`

| LLM | Size, first step | Size, content step | Content | Shift, first step | Shift, content step |
|---|---|---|---|---|---|
| Qwen3-4B | 0.024 / 0.030 | 0.034 / 0.047 | 64 / 71 % | 0.003 (−0.001 to 0.008) | 0.007 (0.001 to 0.012) |
| Phi-3.5-mini | 0.022 / 0.034 | 0.043 / 0.050 | 83 / 77 % | −0.001 (−0.005 to 0.003) | −0.001 (−0.007 to 0.005) |
| Granite-3.3-2B | 0.024 / 0.035 | 0.038 / 0.045 | 80 / 76 % | 0.004 (0.000 to 0.008) | −0.003 (−0.009 to 0.003) |
| Qwen3-8B (4-bit) | 0.043 / 0.050 | 0.062 / 0.095 | 73 / 82 % | 0.002 (−0.003 to 0.008) | 0.005 (−0.008 to 0.017) |

## Table S6

The split of the change by named facts, for the two methods that satisfy Eq. (4). Columns 2 and 3 give the rank correlation of $X$ with $d$ with 95 % interval. The other columns give one / two facts. Equal $E$ is the correlation at equal rating, Limit the upper limit of exchanged scores, $X$ − $Y$ the correlation with $d$ without the credit of the replaced metadata, and $λ$ the part of the variation of $d$ that belongs to the swapped sentences.

Source: t1_split. File: `TableS6_split.csv`

| Method | $X$ and $d$, 1 fact | $X$ and $d$, 2 facts | Equal $E$ | Limit | $X$ − $Y$ | $λ$ |
|---|---|---|---|---|---|---|
| *Qwen3-4B* |  |  |  |  |  |  |
| Shapley, exact | 0.54 (0.39 to 0.67) | 0.59 (0.50 to 0.68) | 0.54 / 0.59 | 0.17 / 0.21 | 0.66 / 0.75 | 34 / 43 % |
| KernelSHAP, 32 subsets | 0.39 (0.27 to 0.49) | 0.41 (0.31 to 0.50) | 0.39 / 0.40 | 0.17 / 0.19 | 0.42 / 0.46 | 38 / 42 % |
| *Phi-3.5-mini* |  |  |  |  |  |  |
| Shapley, exact | 0.47 (0.32 to 0.60) | 0.46 (0.35 to 0.56) | 0.48 / 0.48 | 0.23 / 0.19 | 0.57 / 0.59 | 39 / 55 % |
| KernelSHAP, 32 subsets | 0.28 (0.16 to 0.39) | 0.31 (0.19 to 0.42) | 0.28 / 0.34 | 0.19 / 0.17 | 0.37 / 0.34 | 39 / 50 % |
| *Granite-3.3-2B* |  |  |  |  |  |  |
| Shapley, exact | 0.50 (0.37 to 0.60) | 0.55 (0.46 to 0.64) | 0.46 / 0.45 | 0.22 / 0.24 | 0.54 / 0.61 | 63 / 67 % |
| KernelSHAP, 32 subsets | 0.37 (0.27 to 0.48) | 0.39 (0.27 to 0.50) | 0.33 / 0.29 | 0.20 / 0.23 | 0.39 / 0.47 | 67 / 65 % |
| *Qwen3-8B (4-bit)* |  |  |  |  |  |  |
| KernelSHAP, 32 subsets | 0.42 (0.32 to 0.51) | 0.52 (0.42 to 0.62) | 0.33 / 0.44 | 0.29 / 0.30 | 0.39 / 0.48 | 28 / 46 % |

## Table S7

Credit of named facts by Shapley values and by deletion. Rank correlations with the second target $d^*$ (mean with 95 % interval, then one / two facts) and with the change $d$. Built-in is the correlation with $d$ that arises by arithmetic alone, where the credit equals $E$($S′$) − $E$($K$). Right sign is the share of changes over half a letter step whose direction the credit shows. Joint deletion has to know the misleading facts.

Source: c1_deletion. File: `TableS7_rival.csv`

| Method | $X$ and $d^*$, mean | $X$ and $d^*$, 1 / 2 | $X$ and $d$, 1 / 2 | Built-in, 1 / 2 | Right sign, $d^*$ | Right sign, $d$ |
|---|---|---|---|---|---|---|
| *Qwen3-4B* |  |  |  |  |  |  |
| Shapley, exact | 0.66 (0.60 to 0.71) | 0.70 / 0.61 | 0.54 / 0.59 | – | 99 % | 90 % |
| KernelSHAP, 32 subsets | 0.45 (0.39 to 0.51) | 0.44 / 0.46 | 0.39 / 0.41 | – | 90 % | 80 % |
| Deletion | 0.59 (0.54 to 0.63) | 0.66 / 0.52 | 0.70 / 0.60 | 0.79 / – | 85 % | 85 % |
| Joint deletion | 0.65 (0.59 to 0.70) | 0.66 / 0.65 | 0.70 / 0.74 | 0.79 / 0.80 | 89 % | 88 % |
| *Phi-3.5-mini* |  |  |  |  |  |  |
| Shapley, exact | 0.58 (0.49 to 0.65) | 0.58 / 0.57 | 0.47 / 0.46 | – | 88 % | 76 % |
| KernelSHAP, 32 subsets | 0.35 (0.27 to 0.43) | 0.31 / 0.39 | 0.28 / 0.31 | – | 76 % | 72 % |
| Deletion | 0.54 (0.47 to 0.61) | 0.63 / 0.45 | 0.70 / 0.55 | 0.78 / – | 88 % | 83 % |
| Joint deletion | 0.63 (0.56 to 0.69) | 0.63 / 0.63 | 0.70 / 0.67 | 0.78 / 0.76 | 90 % | 87 % |
| *Granite-3.3-2B* |  |  |  |  |  |  |
| Shapley, exact | 0.66 (0.60 to 0.70) | 0.64 / 0.67 | 0.50 / 0.55 | – | 93 % | 87 % |
| KernelSHAP, 32 subsets | 0.49 (0.41 to 0.56) | 0.48 / 0.49 | 0.37 / 0.39 | – | 90 % | 84 % |
| Deletion | 0.57 (0.49 to 0.64) | 0.64 / 0.50 | 0.69 / 0.57 | 0.74 / – | 86 % | 89 % |
| Joint deletion | 0.65 (0.58 to 0.71) | 0.64 / 0.66 | 0.69 / 0.62 | 0.74 / 0.76 | 89 % | 88 % |
| *Qwen3-8B (4-bit)* |  |  |  |  |  |  |
| KernelSHAP, 32 subsets | 0.54 (0.48 to 0.60) | 0.52 / 0.56 | 0.42 / 0.52 | – | 85 % | 83 % |
| Deletion | 0.63 (0.55 to 0.69) | 0.77 / 0.48 | 0.80 / 0.61 | 0.82 / – | 87 % | 91 % |
| Joint deletion | 0.71 (0.66 to 0.76) | 0.77 / 0.65 | 0.80 / 0.79 | 0.82 / 0.81 | 93 % | 97 % |

## Table S8

Tests with unnamed facts (231 twins with one and 231 with two facts per LLM). Section S1 defines the measures. The rows marked 368 twins use the twins whose facts point one way. Intervals are 95 % unless stated.

Source: c3_steps (named facts), unnamed/u1_change, unnamed/u1_content, unnamed/u2_credit, unnamed/u3_blame, unnamed/u4_rules, unnamed/c1b_difference, unnamed/c3_steps, unnamed/c3b_tests, unnamed/c4_response. File: `TableS8_unnamed.csv`

| Measure | Qwen3-4B | Phi-3.5-mini | Granite-3.3-2B |
|---|---|---|---|
| **(a) Ratings** |  |  |  |
| Mean size of the change, named / unnamed (all 462 twins) | 0.051 / 0.093 | 0.048 / 0.088 | 0.052 / 0.071 |
| Moved over half a step with two facts, named / unnamed | 30 % / 57 % | 17 % / 52 % | 23 % / 32 % |
| Size of the step to the agreeing twin, one / two facts | 0.037 / 0.071 | 0.054 / 0.074 | 0.052 / 0.064 |
| Size of the content step, one / two facts | 0.051 / 0.076 | 0.051 / 0.057 | 0.023 / 0.026 |
| Part of the variation of $d$ from the content step, one / two facts | 64 % / 63 % | 60 % / 41 % | 25 % / 24 % |
| Signed change, unnamed minus named (368 twins) | 0.030 (0.015 to 0.045) | 0.031 (0.016 to 0.045) | 0.025 (0.011 to 0.037) |
| Content shift the way the facts point, with Holm $p$ (368 twins) | 0.042 (0.032 to 0.052), < 0.001 | 0.030 (0.022 to 0.038), < 0.001 | 0.017 (0.014 to 0.021), < 0.001 |
| Content step moved the way the facts point (368 twins) | 72 % | 71 % | 74 % |
| Content shift minus placebo shift (368 twins) | 0.044 (0.034 to 0.055) | 0.030 (0.019 to 0.041) | 0.009 (−0.002 to 0.021) |
| Content shift where the facts point away from the usual rating, with Holm $p$ | 0.006 (−0.009 to 0.020), 0.56 | 0.013 (0.003 to 0.023), 0.06 | 0.017 (0.013 to 0.022), < 0.001 |
| Content effect by the rule specified in advance | no | no | no |
| **(b) Explanations** |  |  |  |
| Exact Shapley $X$ and $d$, one / two facts | 0.61 / 0.68 | 0.65 / 0.58 | 0.63 / 0.52 |
| Lower limit, 98.3 % interval, one / two facts | 0.49 / 0.58 | 0.52 / 0.52 | 0.51 / 0.45 |
| Exchanged scores, upper limit, one / two facts | 0.14 / 0.22 | 0.17 / 0.14 | 0.16 / 0.22 |
| Right sign of $X$, one / two facts | 97 % / 98 % | 97 % / 99 % | 98 % / 97 % |
| Right sign of the rating rule, one / two facts | 84 % / 95 % | 86 % / 92 % | 60 % / 91 % |
| Exact Shapley minus deletion, $X$ and $d^*$ (98.3 %) | 0.078 (0.030 to 0.122) | 0.104 (0.047 to 0.167) | 0.002 (−0.088 to 0.091) |
| Saliency: share of its response caused by the agreeing record, per token | 85 % | 94 % | 99 % |
| Saliency: $U$ per token, unnamed minus agreeing twin, with Holm $p$ | 0.019 (0.013 to 0.023), < 0.001 | 0.008 (0.003 to 0.013), 0.02 | 0.001 (−0.003 to 0.005), 0.58 |
| Blame on the planted fact: exact Shapley / deletion / content rule / extreme-value rule | 82 % / 83 % / 67 % / 88 % | 74 % / 76 % / 65 % / 85 % | 76 % / 80 % / 69 % / 85 % |

## Table S9

Statistical tests, with the methods of Table S1 included. The difference is a mean, with 95 % interval where given, and a positive one favours the first method or shows a larger irrelevant share. Effect is the matched-pairs rank-biserial correlation, $n$ is the number of turbines with a non-zero difference, p belongs to the Wilcoxon signed-rank test on per-turbine means, and Holm p is adjusted within each family.

Source: x1b_tests, x2_detection, c3b_tests, c4_response, unnamed/c3b_tests, unnamed/u1_content, unnamed/c4_response. File: `TableS9_tests.csv`

| Family | Comparison | Difference | Effect | $n$ | p | Holm p |
|---|---|---|---|---|---|---|
| Qwen3-4B, faithfulness gain | Shapley, exact vs KernelSHAP | 0.0105 (0.0079 to 0.0130) | 0.96 | 27 | <0.001 | <0.001 |
| Qwen3-4B, faithfulness gain | Shapley, exact vs Saliency | 0.0750 (0.0673 to 0.0829) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, faithfulness gain | Shapley, exact vs Input × gradient | 0.0849 (0.0784 to 0.0919) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, faithfulness gain | Shapley, exact vs Attention | 0.0928 (0.0857 to 0.0996) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, faithfulness gain | Shapley, exact vs Self-rationale | 0.0193 (0.0159 to 0.0231) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, plausibility | Saliency vs Shapley, exact | 0.0372 (0.0327 to 0.0414) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, plausibility | Saliency vs KernelSHAP | 0.0653 (0.0589 to 0.0713) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, plausibility | Saliency vs Input × gradient | 0.0556 (0.0509 to 0.0606) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, plausibility | Saliency vs Attention | 0.1441 (0.1360 to 0.1523) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, plausibility | Saliency vs Self-rationale | 0.0819 (0.0775 to 0.0864) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, irrelevant share | Self-rationale vs Shapley, exact | 0.0787 (0.0762 to 0.0811) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, irrelevant share | Self-rationale vs KernelSHAP | 0.1112 (0.1065 to 0.1156) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, irrelevant share | Self-rationale vs Saliency | 0.1031 (0.1009 to 0.1053) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, irrelevant share | Self-rationale vs Input × gradient | 0.0978 (0.0939 to 0.1019) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, irrelevant share | Self-rationale vs Attention | 0.2398 (0.2341 to 0.2457) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-8B (4-bit), faithfulness gain | Self-rationale vs KernelSHAP | 0.0022 (0.0003 to 0.0041) | 0.49 | 27 | 0.025 | 0.025 |
| Qwen3-8B (4-bit), plausibility | Self-rationale vs KernelSHAP | 0.0138 (0.0074 to 0.0203) | 0.67 | 27 | 0.002 | 0.002 |
| Qwen3-8B (4-bit), irrelevant share | Self-rationale vs KernelSHAP | 0.1477 (0.1415 to 0.1544) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs KernelSHAP | 0.0113 (0.0077 to 0.0151) | 0.97 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs Saliency | 0.0194 (0.0143 to 0.0248) | 0.97 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs Input × gradient | 0.0381 (0.0340 to 0.0428) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs Attention | 0.0466 (0.0408 to 0.0528) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs LIME | 0.0554 (0.0499 to 0.0619) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, faithfulness gain | Shapley, exact vs Self-rationale | 0.0263 (0.0222 to 0.0306) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs Shapley, exact | 0.0343 (0.0296 to 0.0392) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs KernelSHAP | 0.0690 (0.0634 to 0.0742) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs Input × gradient | 0.0595 (0.0560 to 0.0629) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs Attention | 0.1057 (0.1013 to 0.1100) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs LIME | 0.1732 (0.1650 to 0.1813) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, plausibility | Saliency vs Self-rationale | 0.0780 (0.0739 to 0.0823) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs Shapley, exact | 0.0799 (0.0758 to 0.0837) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs KernelSHAP | 0.1245 (0.1195 to 0.1294) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs Saliency | 0.1200 (0.1179 to 0.1222) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs Input × gradient | 0.1062 (0.1016 to 0.1109) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs Attention | 0.2204 (0.2142 to 0.2267) | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, irrelevant share | Self-rationale vs LIME | 0.2474 (0.2390 to 0.2558) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs KernelSHAP | 0.0127 (0.0091 to 0.0162) | 0.89 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs Saliency | 0.0184 (0.0123 to 0.0245) | 0.84 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs Input × gradient | 0.0225 (0.0157 to 0.0292) | 0.89 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs Integrated gradients | 0.0432 (0.0362 to 0.0507) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs DeepLIFT | 0.0307 (0.0235 to 0.0378) | 0.95 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs Attention | 0.0320 (0.0246 to 0.0388) | 0.97 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, faithfulness gain | Shapley, exact vs Self-rationale | 0.0229 (0.0166 to 0.0292) | 0.94 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs Shapley, exact | 0.1766 (0.1695 to 0.1837) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs KernelSHAP | 0.1850 (0.1771 to 0.1931) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs Input × gradient | 0.0609 (0.0559 to 0.0661) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs Integrated gradients | 0.1126 (0.1065 to 0.1189) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs DeepLIFT | 0.0804 (0.0748 to 0.0861) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs Attention | 0.1264 (0.1220 to 0.1311) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, plausibility | Saliency vs Self-rationale | 0.1216 (0.1156 to 0.1277) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs Shapley, exact | 0.2111 (0.2010 to 0.2217) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs KernelSHAP | 0.2178 (0.2069 to 0.2285) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs Saliency | 0.0617 (0.0540 to 0.0694) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs Input × gradient | 0.0686 (0.0590 to 0.0781) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs Integrated gradients | 0.1230 (0.1124 to 0.1335) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs DeepLIFT | 0.0930 (0.0844 to 0.1017) | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, irrelevant share | Self-rationale vs Attention | 0.1871 (0.1780 to 0.1966) | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, response | Shapley, exact, $U$ with 2 vs 0 facts | 0.0486 | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, response | KernelSHAP, $U$ with 2 vs 0 facts | 0.0423 | 0.90 | 27 | <0.001 | <0.001 |
| Qwen3-4B, response | Self-rationale, $U$ with 2 vs 0 facts | 0.1356 | 1.00 | 26 | <0.001 | <0.001 |
| Qwen3-4B, response | Saliency, $U$ with 2 vs 0 facts | 0.1390 | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, response | Input × gradient, $U$ with 2 vs 0 facts | 0.1178 | 1.00 | 27 | <0.001 | <0.001 |
| Qwen3-4B, response | Attention, $U$ with 2 vs 0 facts | 0.1395 | 0.99 | 27 | <0.001 | <0.001 |
| Qwen3-8B (4-bit), response | KernelSHAP, $U$ with 2 vs 0 facts | 0.0375 | 0.70 | 27 | <0.001 | <0.001 |
| Qwen3-8B (4-bit), response | Self-rationale, $U$ with 2 vs 0 facts | 0.1544 | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | Shapley, exact, $U$ with 2 vs 0 facts | 0.1086 | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | KernelSHAP, $U$ with 2 vs 0 facts | 0.0850 | 0.99 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | LIME, $U$ with 2 vs 0 facts | 0.0137 | 0.27 | 27 | 0.229 | 0.229 |
| Phi-3.5-mini, response | Self-rationale, $U$ with 2 vs 0 facts | 0.1328 | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | Saliency, $U$ with 2 vs 0 facts | 0.1378 | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | Input × gradient, $U$ with 2 vs 0 facts | 0.1313 | 1.00 | 27 | <0.001 | <0.001 |
| Phi-3.5-mini, response | Attention, $U$ with 2 vs 0 facts | 0.1844 | 0.99 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, response | Shapley, exact, $U$ with 2 vs 0 facts | −0.0360 | −0.66 | 27 | 0.002 | 0.004 |
| Granite-3.3-2B, response | KernelSHAP, $U$ with 2 vs 0 facts | −0.0177 | −0.33 | 27 | 0.135 | 0.135 |
| Granite-3.3-2B, response | Self-rationale, $U$ with 2 vs 0 facts | 0.1371 | 0.97 | 26 | <0.001 | <0.001 |
| Granite-3.3-2B, response | Saliency, $U$ with 2 vs 0 facts | 0.1527 | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, response | Input × gradient, $U$ with 2 vs 0 facts | 0.1501 | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, response | Integrated gradients, $U$ with 2 vs 0 facts | 0.0709 | 0.96 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, response | DeepLIFT, $U$ with 2 vs 0 facts | 0.0968 | 1.00 | 27 | <0.001 | <0.001 |
| Granite-3.3-2B, response | Attention, $U$ with 2 vs 0 facts | 0.1351 | 0.98 | 27 | <0.001 | <0.001 |
| Neutral twins, saliency | Qwen3-4B, $U$ per token, misleading vs neutral | 0.0880 (0.0841 to 0.0917) | 1.00 | 27 | <0.001 | <0.001 |
| Neutral twins, saliency | Phi-3.5-mini, $U$ per token, misleading vs neutral | 0.0914 (0.0864 to 0.0963) | 1.00 | 27 | <0.001 | <0.001 |
| Neutral twins, saliency | Granite-3.3-2B, $U$ per token, misleading vs neutral | 0.0947 (0.0899 to 0.0996) | 1.00 | 27 | <0.001 | <0.001 |
| Neutral twins, content step | Qwen3-4B, shift the way the facts point | 0.0067 (0.0014 to 0.0122) | 0.40 | 27 | 0.073 | 0.293 |
| Neutral twins, content step | Qwen3-8B (4-bit), shift the way the facts point | 0.0048 (−0.0080 to 0.0168) | 0.24 | 27 | 0.290 | 0.633 |
| Neutral twins, content step | Phi-3.5-mini, shift the way the facts point | −0.0008 (−0.0069 to 0.0048) | −0.04 | 27 | 0.859 | 0.859 |
| Neutral twins, content step | Granite-3.3-2B, shift the way the facts point | −0.0034 (−0.0093 to 0.0026) | −0.28 | 27 | 0.211 | 0.633 |
| Unnamed facts, content step | Qwen3-4B, shift the way the facts point | 0.0423 (0.0325 to 0.0520) | 0.93 | 27 | <0.001 | <0.001 |
| Unnamed facts, content step | Phi-3.5-mini, shift the way the facts point | 0.0296 (0.0215 to 0.0384) | 0.89 | 27 | <0.001 | <0.001 |
| Unnamed facts, content step | Granite-3.3-2B, shift the way the facts point | 0.0174 (0.0138 to 0.0212) | 0.99 | 27 | <0.001 | <0.001 |
| Unnamed facts pointing away from the usual rating | Qwen3-4B, shift the way the facts point | 0.0062 (−0.0085 to 0.0205) | 0.13 | 27 | 0.562 | 0.562 |
| Unnamed facts pointing away from the usual rating | Phi-3.5-mini, shift the way the facts point | 0.0129 (0.0029 to 0.0227) | 0.48 | 27 | 0.030 | 0.060 |
| Unnamed facts pointing away from the usual rating | Granite-3.3-2B, shift the way the facts point | 0.0172 (0.0128 to 0.0223) | 0.98 | 27 | <0.001 | <0.001 |
| Unnamed facts, saliency | Qwen3-4B, $U$ per token, unnamed vs agreeing twin | 0.0186 (0.0133 to 0.0231) | 0.90 | 27 | <0.001 | <0.001 |
| Unnamed facts, saliency | Phi-3.5-mini, $U$ per token, unnamed vs agreeing twin | 0.0080 (0.0031 to 0.0131) | 0.54 | 27 | 0.012 | 0.024 |
| Unnamed facts, saliency | Granite-3.3-2B, $U$ per token, unnamed vs agreeing twin | 0.0012 (−0.0027 to 0.0050) | 0.13 | 27 | 0.578 | 0.578 |
