# EA-IT2-UGF on two wind farms: explanations of language-model health ratings and interval type-2 availability bands

Code, derived data, language-model outputs and analysis outputs of a study that tests whether attribution explanations of large language
model (LLM) health ratings improve the next-year availability forecasts of operating wind farms. The article is under review; it will be
linked here when it is published.

An LLM (Qwen3-4B-Instruct-2507) rates each turbine-year of two open wind-farm datasets from a short condition report of six measured facts
and two irrelevant sentences, in three wordings. Six explainers (exact Shapley values, KernelSHAP with 32 subsets, saliency,
input x gradient, attention and the LLM's self-rationale) attribute each rating to the sentences. The ratings form interval type-2 (IT2)
fuzzy health numbers, which an ordinal link and the universal generating function (UGF) carry exactly to next-year turbine output and plant
availability. Explanations widen the bands (by the share of attribution on irrelevant sentences) or screen wordings (audit gate), and
every such use is compared with a control of the same width or size. Settings are fitted on the Hill of Towie development years
(outcomes 2017-2021) and frozen for its test years (2022-2025) and for Kelmarsh (2018-2024).

Archived on Zenodo: [doi:10.5281/zenodo.24710245](https://doi.org/10.5281/zenodo.24710245) (all versions).

## Contents

| Path | What it is |
|---|---|
| `xfmss/` | Python package: UGF (`ugf.py`), IT2 numbers and propagation (`it2.py`), LLM letter probabilities (`llm.py`), explainers (`explain.py`), metrics (`metrics.py`), reports (`benchmark.py`). `estimators.py`, `windfarm.py` and `dataio.py` serve a synthetic benchmark and are not used here |
| `tools/download_data.py` | Downloads both datasets from Zenodo (MD5-checked) |
| `tools/extract_hill_of_towie.py`, `tools/extract_kelmarsh.py` | Raw SCADA, status and alarm files -> 10-minute tables (pass the folders with `--src` / `--out`) |
| `tools/build_journal_benchmarks.py` | Operating states, yearly state shares, facts and condition reports -> `data/journal_benchmark.json`, `data/real/journal_*.csv` (`--derived <folder of the extracted tables>`) |
| `tools/build_journal_notebook.py`, `kaggle_journal.ipynb`, `run_experiment.py`, `check_methods.py` | The GPU run (Kaggle, 2 x T4, 8 h 23 min) that wrote `results/journal/` |
| `results/journal/` | 693 ratings with letter probabilities and the scores of the six explainers (`results/*.jsonl`), run logs, the explainer pre-flight and the model choice |
| `tools/analyze_journal.py` | All main results -> `analysis_journal/` (CPU, about 40 min) |
| `tools/analyze_journal_headroom.py` | Headroom and power of the controlled test, and the same test for the current-year target -> `analysis_journal/headroom_*.csv`, `analysis_journal/nowcast/` (CPU, about 30 min) |
| `tools/analyze_kelmarsh.py`, `tools/build_kelmarsh.py` | Helpers imported by the analysis (rating-to-state link, ordinal model, tests) |
| `tools/make_journal_figures.py`, `tools/make_article_figures.py` | The figures -> `paper/figures_eaai/` |
| `analysis_journal/` | Every number of the article: `summary.md` and `summary_headroom.md` give an overview; one CSV per result |

## Reproduce

```
pip install -r requirements.txt
python tools/analyze_journal.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal
python tools/analyze_journal_headroom.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal
python tools/make_journal_figures.py
```

The analysis needs no GPU and no raw data: it starts from the ratings in `results/journal/` and the derived data in `data/`. To rebuild
the derived data, download the raw datasets (`python tools/download_data.py --dest <folder>`), extract them and run
`tools/build_journal_benchmarks.py --derived <folder>`. To rerun the LLM, build and run the notebook on two GPUs
(`requirements-gpu.txt`); the code embedded in `kaggle_journal.ipynb` is the code in this package.

## Data and licences

- Hill of Towie wind farm open dataset, version 2.1.0 (Clerc and Lingkan, Zenodo, doi:10.5281/zenodo.22662930, CC BY 4.0).
- Kelmarsh wind farm data (Plumley and Takeuchi, Zenodo, doi:10.5281/zenodo.16807551, CC BY 4.0).

The code is under the MIT licence (`LICENSE`). The derived data, the LLM outputs and the analysis outputs are based on these two datasets
and are released under CC BY 4.0 with that attribution.

## Citation

See `CITATION.cff`.
