"""Run tools/analyze_journal.py on ratings that carry only some of the six explainers (the larger-LLM run), unchanged otherwise.

    python tools/analyze_journal_subset.py <shard*.jsonl> --bench data/journal_benchmark.json --out analysis_larger_original

The explainers are the ones present in every rating, in the order of the main analysis (integrated gradients, DeepLIFT and LIME
are added when an LLM could run them). With fewer than three explainers the Friedman
test of the explainer comparison is not defined and is reported as missing; the pairwise tests are unchanged. A figure that needs an
explainer that is absent is skipped with a message.
"""
import json, sys, types
import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import analyze_journal as A

files = [f for f in sys.argv[1:] if f.endswith(".jsonl")]
present = None
for f in files:
    for line in open(f, encoding="utf-8"):
        if line.strip():
            m = set(json.loads(line).get("methods", {}))
            present = m if present is None else present & m
# explainers that only some LLMs can run (Qwen's 152k vocabulary put integrated gradients and DeepLIFT out of T4 memory)
A.NAME.update({"integrated_gradients": "Integrated gradients", "deeplift": "DeepLIFT", "lime": "LIME"})
A.FAMILY.update({"integrated_gradients": "gradient", "deeplift": "gradient", "lime": "perturbation"})
ALL = ["kernelshap_exact", "kernelshap_budget", "saliency", "input_x_gradient", "integrated_gradients", "deeplift", "attention", "lime",
       "self_rationale"]
A.EXPLAINERS = [m for m in ALL if m in (present or set())]
print("explainers analysed:", A.EXPLAINERS, flush=True)
friedman = A.friedmanchisquare
A.friedmanchisquare = lambda *x: friedman(*x) if len(x) > 2 else types.SimpleNamespace(statistic=np.nan, pvalue=np.nan)
for name in ("figures", "figure_controls"):
    f = getattr(A, name)

    def safe(*a, _f=f, _n=name, **k):
        try:
            return _f(*a, **k)
        except Exception as e:
            print(f"{_n} skipped: {type(e).__name__}: {e}", flush=True)
    setattr(A, name, safe)

if __name__ == "__main__":
    A.main()
