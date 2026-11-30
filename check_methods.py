"""Pre-flight check: run every explainer ONCE, each in its own process, and record which work.

Why separate processes: a CUDA "device-side assert" cannot be caught in Python and poisons the
whole process, so one broken method would crash everything after it. Here each method is tested
in isolation; the result is saved to data/methods_ok_<model>.json and run_experiment.py
(--methods auto) then uses only the methods that passed.

Usage:  python check_methods.py --model Qwen/Qwen2.5-1.5B-Instruct --dtype float32
"""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time

ALL = ["saliency", "input_x_gradient", "integrated_gradients", "gradient_shap", "deeplift",
       "attention", "occlusion", "lime", "reagent", "kernelshap_exact", "kernelshap_budget", "self_rationale"]


def slug(model: str) -> str:
    return model.rstrip("/").split("/")[-1]


def probe(model, dtype, method, bench_path="data/benchmark.json"):
    import warnings
    warnings.filterwarnings("ignore")
    import numpy as np, torch
    from xfmss import benchmark as bm
    from xfmss.llm import LLM
    from xfmss.explain import Explainer
    llm = LLM(model, dtype=None if dtype == "auto" else getattr(torch, dtype))
    ex = Explainer(llm)
    bench = bm.load(bench_path) if os.path.exists(bench_path) else __import__("xfmss.windfarm", fromlist=["x"]).make_windfarm_benchmark(6, seed=11)
    comp = bench[0]["subsystems"][0]["components"][0]
    segs = bm.component_segments(comp, 0, seed=0)
    prompt, spans = llm.prompt(comp, segs)
    p, cov = llm.term_probs([prompt])
    answer = "ABCDEFG"[int(np.argmax(p[0]))]
    t0 = time.time()
    if method in ("kernelshap_exact", "kernelshap_budget", "self_rationale"):
        sc = ex.explain(comp, segs, method)[0]
    else:
        sc, _ = ex.inseq_attribute(prompt, spans, method, answer=answer)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    dt = time.time() - t0
    sc = np.asarray(sc, float)
    status = "ok" if np.all(np.isfinite(sc)) else "nan"
    print("RESULT" + json.dumps({"method": method, "status": status, "seconds": round(dt, 2),
                                 "letter_mass": round(float(cov[0]), 3), "scores": [round(float(x), 5) for x in sc]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--dtype", default="auto")
    ap.add_argument("--methods", default=",".join(ALL))
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--max_seconds", type=float, default=90,
                    help="methods slower than this per explanation are marked slow and excluded")
    ap.add_argument("--bench", default="data/benchmark.json", help="benchmark whose first report is used for the test")
    ap.add_argument("--_single", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a._single:
        probe(a.model, a.dtype, a._single, a.bench)
        return
    env = dict(os.environ, CUDA_LAUNCH_BLOCKING="1", TRANSFORMERS_VERBOSITY="error", TOKENIZERS_PARALLELISM="false")
    results = []
    print(f"{'method':22s} {'status':8s} {'sec':>7s}  note")
    for m in a.methods.split(","):
        t0 = time.time()
        try:
            cp = subprocess.run([sys.executable, __file__, "--model", a.model, "--dtype", a.dtype, "--bench", a.bench, "--_single", m],
                                capture_output=True, text=True, timeout=a.timeout, env=env)
            line = [l for l in cp.stdout.splitlines() if l.startswith("RESULT")]
            if line:
                r = json.loads(line[-1][6:])
            else:
                err = (cp.stderr.strip().splitlines() or ["no output"])[-1]
                r = {"method": m, "status": "FAIL", "seconds": round(time.time() - t0, 1), "error": err[:300]}
        except subprocess.TimeoutExpired:
            r = {"method": m, "status": "TIMEOUT", "seconds": a.timeout}
        if r["status"] == "ok" and r["seconds"] > a.max_seconds:
            r["status"] = "slow"
            r["error"] = f"{r['seconds']}s per explanation > {a.max_seconds}s limit (excluded to keep the run within Kaggle limits)"
        results.append(r)
        note = r.get("error", f"letter mass {r.get('letter_mass', '')}")
        print(f"{m:22s} {r['status']:8s} {r['seconds']:7.1f}  {note}", flush=True)
    ok = [r["method"] for r in results if r["status"] == "ok"]
    os.makedirs("data", exist_ok=True)
    path = f"data/methods_ok_{slug(a.model)}.json"
    with open(path, "w") as f:
        json.dump({"model": a.model, "ok": ok, "results": results}, f, indent=1)
    print(f"\n{len(ok)}/{len(results)} methods passed -> saved {path}")
    print("Estimated seconds per judgment (explainers only):", round(sum(r["seconds"] for r in results if r["status"] == "ok"), 1))


if __name__ == "__main__":
    main()
