# Twin-report audit of explanation methods for LLM health ratings of wind turbines

Code, derived data, large language model (LLM) outputs and analysis outputs of a study on two operating wind farms, Hill of Towie and
Kelmarsh. The study asks which explanation methods show how misleading evidence moves an LLM's health rating of a wind turbine. The article
is not published yet and will be linked here when it is.

Archived on Zenodo: [doi:10.5281/zenodo.24710245](https://doi.org/10.5281/zenodo.24710245) (all versions).

![Methodology of the twin-report audit](paper/figures/fig1_method.png)

**Main reports.** Four open LLMs of three families (Qwen3-4B-Instruct-2507, Phi-3.5-mini-instruct and Granite-3.3-2B-Instruct in 16-bit, and
Qwen3-8B in 4-bit NF4 with thinking off) rate 231 turbine-years from short condition reports. A report holds six measured facts and two
irrelevant sentences and comes in three wordings.

**Twin reports.** In a twin, one or both irrelevant sentences are replaced by misleading facts, which are real values of another turbine of
the same farm and year. The change of the rating between a report and its twin is therefore known. Named facts mention the other turbine.
Unnamed facts are written as if they were the rated turbine's own record. Control twins make the same swap without misleading content
(neutral twins for named facts, agreeing twins for unnamed facts).

**Explanation methods.** Exact Shapley values, KernelSHAP with 32 subsets, saliency, input x gradient, attention and the LLM's self-rationale
score every sentence on three LLMs. Qwen3-8B serves as a check with KernelSHAP and the self-rationale. LIME, integrated gradients and
DeepLIFT gave complete results for one LLM each. Simple deletion of one sentence at a time is the rival. The methods are compared on
faithfulness, plausibility, stability, cost and their reaction to the misleading facts, and the change of a rating is split exactly into
signed Shapley credits of the misleading, the replaced and the kept sentences.

**Availability forecasts.** The package also holds a second part that is not in the article: the ratings form interval type-2 fuzzy health
numbers, which an ordinal link and the universal generating function (UGF) carry to next-year turbine output and plant availability.
Explanations widen the bands or screen wordings, and every such use is compared with a control of the same width or size
(`analysis_journal/` and the other `analysis_*` folders except `analysis_xai/`). This part gave the repository its name.

Version 1.1.0 adds the twin reports, three further LLMs, the comparison of the methods across LLMs, deletion, the control twins, the unnamed
facts, and the figures and computed tables of the article. Version 1.0.0 held the Qwen3-4B run on the main reports.

## Where the numbers of the article are

All computed tables are in [`paper/tables/tables.md`](paper/tables/tables.md), which also names the source files of each table, and the
figures are in `paper/figures/`.

| In the article | Files in `analysis_xai/` |
|---|---|
| The two farms (Table 3) | `data/real/journal_*_shares.csv`, `data/journal_benchmark.json` (not in `analysis_xai/`) |
| Faithfulness, plausibility, stability and cost (Table 5, Fig. 3, Table S2) | `x1_quality.csv`, `c2_quality.csv`, `t5_top_two.csv` |
| Effect of the twins on the ratings (Table 6, Tables S4 and S5) | `c3_steps.csv`, `unnamed/c3_steps.csv`, `x4_shift.csv`, `c3b_tests.csv` |
| Reaction of the methods to misleading facts (Table 7, Fig. 3, Table S3) | `x2_detection.csv`, `e1_length.csv`, `e3_exposure.csv`, `e4_own_other.csv`, `c4_response.csv`, `c8_twins.csv` |
| Signed credit and split of the change (Table 8, Fig. 4, Tables S6 and S7) | `t1_split.csv`, `t1b_direction.csv`, `t2_residual.csv`, `e2_influence.csv`, `e8_signed.csv`, `c1_deletion.csv`, `c1b_difference.csv`, `unnamed/u2_credit.csv` |
| Warning from the main report (Fig. 5) | `e5_susceptibility.csv`, `e5b_split.csv`, `t4_warning.csv` |
| Weight of each sentence (Fig. S1) | `x8_fact_shares.csv`, `c6_facts.csv` |
| Methods that ran on one LLM only (Table S1) | `x1_quality.csv`, `x2_detection.csv`, `e1_length.csv`, `e2_influence.csv`, `e3_exposure.csv`, `e4_own_other.csv`, `e8_signed.csv`, `t2_residual.csv` |
| Unnamed facts (Table S8) | `unnamed/`, and `c3_steps.csv` for the named facts |
| All tests (Table S9) | `x1b_tests.csv`, `x2_detection.csv`, `c3b_tests.csv`, `c4_response.csv`, `unnamed/c3b_tests.csv`, `unnamed/u1_content.csv`, `unnamed/c4_response.csv` |

**Status of the analyses.** The quality measures and the response were planned. The analyses of `analyze_xai_evidence.py`,
`analyze_twin_split.py` and `analyze_checks_more.py` were added after the first results and are exploratory. The comparisons of
`analyze_twin_checks.py` and `analyze_unnamed.py` were specified before their ratings were seen, but after the earlier results were known.
Their plans are in the docstrings and were recorded with SHA-256 checksums in `results/checks/plan_fixed.txt` and
`results/unnamed/plan_fixed.txt`. The study is not preregistered.

## Contents

| Path | What it is |
|---|---|
| `xfmss/` | Python package: LLM letter probabilities (`llm.py`), explanation methods (`explain.py`), metrics (`metrics.py`), reports (`benchmark.py`), UGF (`ugf.py`), IT2 numbers and propagation (`it2.py`). `estimators.py`, `windfarm.py` and `dataio.py` serve a synthetic benchmark and are not used here |
| `data/journal_benchmark.json` | Main reports. The twins are in `data/journal_benchmark_misleading.json` (named facts), `_neutral.json`, `_unnamed.json` and `_agreeing.json` |
| `data/real/` | Derived yearly state shares, facts and plant values of both farms, and the Zenodo records of the raw data |
| `results/<run>/` | Ratings with letter probabilities and the scores of the explanation methods, run logs, the pre-flight of the methods and the model choice |
| `analysis_xai/` | Analysis outputs of the article: one CSV per result and `summary_*.md` |
| `analysis_journal/`, `analysis_misleading/`, `analysis_larger_*`, `analysis_phi_*`, `analysis_granite_*` | Outputs per LLM and set of reports, with the availability forecasts |
| `paper/figures/`, `paper/tables/` | Figures and computed tables of the article |

Build the data and the reports:

| Script | What it does |
|---|---|
| `tools/download_data.py` | Downloads both datasets from Zenodo (MD5-checked) |
| `tools/extract_hill_of_towie.py`, `tools/extract_kelmarsh.py` | Raw SCADA, status and alarm files -> 10-minute tables (pass the folders with `--src` and `--out`) |
| `tools/build_journal_benchmarks.py` | Operating states, yearly state shares, facts and main reports (`--derived <folder of the extracted tables>`) |
| `tools/build_journal_misleading.py`, `tools/build_journal_neutral.py`, `tools/build_journal_unnamed.py` | Twins with named facts, neutral twins, and unnamed and agreeing twins |

Run the LLMs (Kaggle, 2 x T4). Each notebook embeds the code and reports it needs:

| Notebook | Run | Output |
|---|---|---|
| `kaggle_journal.ipynb`, `kaggle_misleading.ipynb` | Qwen3-4B, main reports and twins with named facts | `results/journal/`, `results/misleading/` |
| `kaggle_larger.ipynb` | Qwen3-8B, both sets | `results/larger/` |
| `kaggle_phi_original.ipynb`, `kaggle_phi_misleading.ipynb` | Phi-3.5-mini, both sets | `results/phi/` |
| `kaggle_granite_original.ipynb`, `kaggle_granite_misleading.ipynb` | Granite-3.3-2B, both sets | `results/granite/` |
| `kaggle_twin_checks.ipynb` | Deletion and neutral twins, four LLMs | `results/checks/` |
| `kaggle_unnamed_a.ipynb`, `kaggle_unnamed_b.ipynb` | Unnamed and agreeing twins with deletion, three LLMs (all methods but attention) | `results/unnamed/` |

`run_experiment.py` and `check_methods.py` are the rating loop and the pre-flight of the methods, `run_twin_checks.py` runs deletion and the
control twins, and `run_unnamed_checks.py` points it to the unnamed facts. The notebooks are written by `tools/build_*notebook*.py`.

Analyse the ratings (CPU):

| Script | Output |
|---|---|
| `tools/analyze_journal.py`, `tools/analyze_journal_subset.py`, `tools/analyze_journal_headroom.py`, `tools/analyze_journal_misleading.py` | One folder per LLM and set of reports |
| `tools/analyze_xai_comparison.py` | Comparison of the methods across LLMs -> `analysis_xai/x*.csv` |
| `tools/analyze_xai_evidence.py` | Sentence length, exposure, influence and the warning -> `analysis_xai/e*.csv` |
| `tools/analyze_twin_split.py` | Exact split of the rating change into signed credits, with its controls -> `analysis_xai/t*.csv` |
| `tools/analyze_twin_checks.py`, `tools/analyze_checks_more.py` | Deletion and neutral twins -> `analysis_xai/c*.csv` |
| `tools/analyze_unnamed.py` | Unnamed facts -> `analysis_xai/unnamed/` |
| `tools/make_journal_figures.py`, `tools/make_journal_tables.py` | Figures and computed tables |
| `tools/analyze_kelmarsh.py`, `tools/build_kelmarsh.py`, `tools/figure_helpers.py` | Helpers that the scripts above import |

## Reproduce

The commands, in order, are in `REPRODUCE.md`. The analysis needs no GPU and no raw data. It starts from the ratings in `results/` and the
derived data in `data/`. To rebuild the derived data, download the raw datasets (`python tools/download_data.py --dest <folder>`), extract
them and run `tools/build_journal_benchmarks.py --derived <folder>`. To rerun an LLM, run its notebook on two GPUs (`requirements-gpu.txt`).

Notes on the runs:

- A notebook stops before Kaggle's 12-hour limit and keeps every rating it finished. Run again with the earlier output attached as input, it
  continues from there. Phi-3.5-mini's run on the misleading reports stopped at 681 of 693 ratings and was completed
  this way. Granite-3.3-2B's run on the main reports was set to stop after 5 hours, to stay within the weekly GPU quota, and was completed
  from 419 of 693 ratings. The notebook in this package carries the standard 11.5-hour setting. The logs of the second parts are `*_resume*.log`,
  with the account name in their paths replaced by `user`.
- The code and reports embedded in each notebook are the files of this package, apart from `requirements.txt`. In the two notebooks for the unnamed facts, one cell that
  resumes a stopped run was changed after the runs had started and was never needed (see `results/unnamed/plan_fixed.txt`).
- LIME passed Granite-3.3-2B's pre-flight on the main reports but then returned NaN values on 14 of the 64 ratings it was tried on. The rating
  loop skips a method after two failures in a row, so LIME has scores on only 50 of the 693 ratings and is left out of Granite's analysis. On
  the misleading reports it already failed the pre-flight.
- The code, the plans and the results were checked by the authors before this release. The independent checks that the plans mention were
  internal checks made during the project, not reviews by people outside it.

## Data and licences

- Hill of Towie wind farm open dataset, version 2.1.0 (Clerc and Lingkan, Zenodo, doi:10.5281/zenodo.22662930, CC BY 4.0).
- Kelmarsh wind farm data (Plumley and Takeuchi, Zenodo, doi:10.5281/zenodo.16807551, CC BY 4.0).

The code is under the MIT licence (`LICENSE`). The derived data, the LLM outputs, the analysis outputs, the figures and the tables are based
on these two datasets and are released under CC BY 4.0 with that attribution.

## Citation

See `CITATION.cff`.
