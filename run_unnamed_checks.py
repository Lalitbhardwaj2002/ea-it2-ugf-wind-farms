"""Deletion ratings and agreeing placebo for the unnamed twins: run_twin_checks.py, unchanged, on other report sets.

    python run_unnamed_checks.py --model Qwen/Qwen3-4B-Instruct-2507 --dtype float16 --out results/unnamed_checks_qwen4b_shard0.jsonl --shard 0/2 [--saliency]

run_twin_checks.py reads the main reports, the twins and the neutral twins. Here the twins are the unnamed twins
(data/journal_benchmark_unnamed.json) and the place of the neutral twins is taken by the agreeing twins (data/journal_benchmark_agreeing.json),
so in every output row "twin" is the unnamed twin and "neutral" is the agreeing twin. Nothing else changes: every prompt is rated alone,
the main reports are rated again in full and without each sentence, and with --saliency every agreeing twin is explained by saliency.
"""
import run_twin_checks
from xfmss import benchmark as bm

SETS = {"data/journal_benchmark_misleading.json": "data/journal_benchmark_unnamed.json",
        "data/journal_benchmark_neutral.json": "data/journal_benchmark_agreeing.json"}
_load = bm.load
bm.load = lambda path: _load(SETS.get(path, path))

if __name__ == "__main__":
    run_twin_checks.main()
