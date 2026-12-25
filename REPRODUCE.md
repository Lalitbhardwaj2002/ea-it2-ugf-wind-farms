# Reproduce every analysis output (CPU only)

Run from the package folder after `pip install -r requirements.txt`. The first blocks write one analysis folder per LLM and set of reports. The last one writes everything the article uses. It needs the folders of the first blocks, which are already in the package, so it can also be run alone. The saved outputs were made with Python 3.14.6, numpy 2.5.3, scipy 1.18.1, pandas 3.0.6, scikit-learn 1.9.1 and matplotlib 3.11.2 on Windows. Other versions can change the last digits.

```
# Qwen3-4B, main reports (about 40 + 30 min)
python tools/analyze_journal.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal
python tools/analyze_journal_headroom.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal

# Qwen3-4B, positive control (misleading reports)
python tools/analyze_journal.py results/misleading/results/misleading_shard0.jsonl results/misleading/results/misleading_shard1.jsonl --bench data/journal_benchmark_misleading.json --out analysis_misleading
python tools/analyze_journal_headroom.py results/misleading/results/misleading_shard0.jsonl results/misleading/results/misleading_shard1.jsonl --bench data/journal_benchmark_misleading.json --out analysis_misleading
python tools/analyze_journal_misleading.py --mis results/misleading/results/misleading_shard0.jsonl results/misleading/results/misleading_shard1.jsonl --orig results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --main analysis_journal --out analysis_misleading

# Qwen3-8B (4-bit), both sets of reports
python tools/analyze_journal_subset.py results/larger/results/larger_original_shard0.jsonl results/larger/results/larger_original_shard1.jsonl --bench data/journal_benchmark.json --out analysis_larger_original
python tools/analyze_journal_subset.py results/larger/results/larger_misleading_shard0.jsonl results/larger/results/larger_misleading_shard1.jsonl --bench data/journal_benchmark_misleading.json --out analysis_larger_misleading
python tools/analyze_journal_misleading.py --mis results/larger/results/larger_misleading_shard0.jsonl results/larger/results/larger_misleading_shard1.jsonl --orig results/larger/results/larger_original_shard0.jsonl results/larger/results/larger_original_shard1.jsonl --main analysis_larger_original --out analysis_larger_misleading

# Phi-3.5-mini, both sets of reports
python tools/analyze_journal_subset.py results/phi/results/phi_original_shard0.jsonl results/phi/results/phi_original_shard1.jsonl --bench data/journal_benchmark.json --methods_ok results/phi/data/methods_ok_Phi-3.5-mini-instruct_original.json --out analysis_phi_original
python tools/analyze_journal_subset.py results/phi/results/phi_misleading_shard0.jsonl results/phi/results/phi_misleading_shard1.jsonl --bench data/journal_benchmark_misleading.json --methods_ok results/phi/data/methods_ok_Phi-3.5-mini-instruct_misleading.json --out analysis_phi_misleading
python tools/analyze_journal_misleading.py --mis results/phi/results/phi_misleading_shard0.jsonl results/phi/results/phi_misleading_shard1.jsonl --orig results/phi/results/phi_original_shard0.jsonl results/phi/results/phi_original_shard1.jsonl --main analysis_phi_original --out analysis_phi_misleading

# Granite-3.3-2B, both sets of reports
python tools/analyze_journal_subset.py results/granite/results/granite_original_shard0.jsonl results/granite/results/granite_original_shard1.jsonl --bench data/journal_benchmark.json --methods_ok results/granite/data/methods_ok_granite-3.3-2b-instruct_original.json --out analysis_granite_original
python tools/analyze_journal_subset.py results/granite/results/granite_misleading_shard0.jsonl results/granite/results/granite_misleading_shard1.jsonl --bench data/journal_benchmark_misleading.json --methods_ok results/granite/data/methods_ok_granite-3.3-2b-instruct_misleading.json --out analysis_granite_misleading
python tools/analyze_journal_misleading.py --mis results/granite/results/granite_misleading_shard0.jsonl results/granite/results/granite_misleading_shard1.jsonl --orig results/granite/results/granite_original_shard0.jsonl results/granite/results/granite_original_shard1.jsonl --main analysis_granite_original --out analysis_granite_misleading

# the results of the article: comparison across the four LLMs, evidence, split, deletion and control twins, unnamed facts, then the figures and tables
python tools/analyze_xai_comparison.py --out analysis_xai --llm "Qwen3-4B" analysis_journal analysis_misleading --llm "Qwen3-8B (4-bit)" analysis_larger_original analysis_larger_misleading --llm "Phi-3.5-mini" analysis_phi_original analysis_phi_misleading --llm "Granite-3.3-2B" analysis_granite_original analysis_granite_misleading
python tools/analyze_xai_evidence.py --out analysis_xai --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard --llm "Qwen3-8B (4-bit)" results/larger/results/larger_original_shard results/larger/results/larger_misleading_shard --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard
python tools/analyze_twin_split.py --out analysis_xai --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard --llm "Qwen3-8B (4-bit)" results/larger/results/larger_original_shard results/larger/results/larger_misleading_shard --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard
python tools/analyze_twin_checks.py --out analysis_xai --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard results/checks/checks_qwen4b_shard --llm "Qwen3-8B (4-bit)" results/larger/results/larger_original_shard results/larger/results/larger_misleading_shard results/checks/checks_qwen8b_shard --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard results/checks/checks_phi_shard --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard results/checks/checks_granite_shard
python tools/analyze_checks_more.py --out analysis_xai --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard results/checks/checks_qwen4b_shard --llm "Qwen3-8B (4-bit)" results/larger/results/larger_original_shard results/larger/results/larger_misleading_shard results/checks/checks_qwen8b_shard --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard results/checks/checks_phi_shard --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard results/checks/checks_granite_shard
python tools/analyze_unnamed.py --out analysis_xai/unnamed --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard results/unnamed/results/unnamed_qwen4b_shard results/unnamed/results/unnamed_checks_qwen4b_shard results/checks/checks_qwen4b_shard --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard results/unnamed/results/unnamed_phi_shard results/unnamed/results/unnamed_checks_phi_shard results/checks/checks_phi_shard --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard results/unnamed/results/unnamed_granite_shard results/unnamed/results/unnamed_checks_granite_shard results/checks/checks_granite_shard
python tools/make_journal_figures.py
python tools/make_journal_tables.py
```

Rows of the Qwen3-8B, Phi-3.5-mini and Granite-3.3-2B runs on the two sets of reports share their keys; they are told apart by file.
