"""Deletion test and neutral twins of the twin-report audit: ratings of shortened reports, one JSONL row per wording.

    python run_twin_checks.py --model Qwen/Qwen3-4B-Instruct-2507 --dtype float16 --out results/checks_qwen4b_shard0.jsonl --shard 0/2

Uses xfmss/ unchanged, with the prompts of run_experiment.py. Every prompt is rated alone (batch size 1), as the full reports were in the
main runs, so the ratings of the main reports and of the twins must repeat the saved ones.
For every wording of every turbine-year the script rates
    main report    the full report, the report without each of its eight sentences, and, for the ranking by this deletion effect, the report
                   without the top two or three sentences and with only the top one, two or three (as for the other explanation methods)
    twin           (wordings with one or two misleading facts) the full twin, the twin without each sentence, and the twin without all of
                   its misleading facts, which is also the main report without the metadata that they replaced
    neutral twin   (the same wordings) the full neutral twin and the neutral twin without each sentence
With --saliency it also explains every neutral twin by saliency, with the code of the main runs. Resumable: finished rows are skipped.
"""
from __future__ import annotations
import argparse, json, os, time, warnings
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import numpy as np

warnings.filterwarnings("ignore")
from xfmss import benchmark as bm
from xfmss import metrics as mt
from xfmss.it2 import TERM_CENTERS
from xfmss.llm import LLM, PROMPT_VERSION


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--dtype", default="float16", choices=["float16", "float32"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--saliency", action="store_true")
    ap.add_argument("--max_rows", type=int, default=10**9)
    a = ap.parse_args()
    k, n = (int(x) for x in a.shard.split("/"))
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    done = {json.loads(x)["key"] for x in open(a.out) if x.strip()} if os.path.exists(a.out) else set()
    benches = [bm.load(f"data/journal_benchmark{x}.json") for x in ("", "_misleading", "_neutral")]

    import torch
    llm = LLM(a.model, dtype=getattr(torch, a.dtype))
    ex = None
    if a.saliency:
        from xfmss.explain import Explainer
        ex = Explainer(llm)
    health = lambda comp, segs, keeps: [float(x) for x in llm.expected_health([llm.prompt(comp, segs, keep=q)[0] for q in keeps], batch_size=1)]
    without = lambda *idx: [j not in idx for j in range(8)]

    def rate(comp, segs):
        p, cov = llm.term_probs([llm.prompt(comp, segs)[0]])
        return {"E": float(p[0] @ TERM_CENTERS), "p": p[0].round(5).tolist(), "coverage": float(cov[0])}

    job = rows = 0
    for systems in zip(*benches):
        assert len({s["id"] for s in systems}) == 1
        sid, seed = systems[0]["id"], bm.system_seed(systems[0]["id"])
        for comps in zip(*(list(bm.iter_components(s)) for s in systems)):
            assert len({c["id"] for c in comps}) == 1
            for v in range(3):
                job += 1
                key = f"{sid}|{comps[0]['id']}|{v}"
                if (job - 1) % n != k or key in done or rows >= a.max_rows:
                    continue
                main_, twin, neutral = (bm.component_segments(c, v, seed=seed) for c in comps)
                comp = comps[0]  # the header of the prompt is the same in the three benchmarks
                swapped = [j for j in range(8) if main_[j]["text"] != twin[j]["text"]]
                assert swapped == [j for j in range(8) if main_[j]["text"] != neutral[j]["text"]], key
                assert len(main_) == 8 and len(swapped) == comps[1]["misleading"][v], key
                row = {"key": key, "model": a.model, "dtype": a.dtype, "prompt": PROMPT_VERSION, "swapped": swapped, "main": rate(comp, main_)}
                t0 = time.time()
                row["main"]["without"] = health(comp, main_, [without(j) for j in range(8)])
                row["main"]["seconds"] = time.time() - t0
                score = row["main"]["E"] - np.array(row["main"]["without"])
                masks = mt.faithfulness_masks(score)
                Es = health(comp, main_, [m.tolist() for _, rem, keep in masks for m in (rem, keep)])
                row["main"].update(mt.faithfulness(row["main"]["E"], dict(zip((1, 2, 3), Es[0::2])), dict(zip((1, 2, 3), Es[1::2]))))
                if swapped:
                    row["kept_only"] = health(comp, main_, [without(*swapped)])[0]
                    for name, segs in (("twin", twin), ("neutral", neutral)):
                        row[name] = rate(comp, segs)
                        row[name]["without"] = health(comp, segs, [without(j) for j in range(8)])
                    row["neutral"]["text"] = [neutral[j]["text"] for j in swapped]
                    if ex is not None:
                        prompt, spans = llm.prompt(comp, neutral)
                        answer = "ABCDEFG"[int(np.argmax(row["neutral"]["p"]))]
                        try:
                            s, dt = ex.inseq_attribute(prompt, spans, "saliency", answer=answer)
                            row["neutral"]["saliency"] = [float(x) for x in s]
                        except Exception as e:
                            row["neutral"]["saliency_error"] = f"{type(e).__name__}: {str(e)[:200]}"
                with open(a.out, "a") as fh:
                    fh.write(json.dumps(row) + "\n")
                rows += 1
                print(f"{key}  E={row['main']['E']:.4f}" + (f"  twin={row['twin']['E']:.4f}  neutral={row['neutral']['E']:.4f}" if swapped else ""), flush=True)


if __name__ == "__main__":
    main()
