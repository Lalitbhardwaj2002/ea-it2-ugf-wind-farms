"""Further numbers on the deletion test and the neutral twins (CPU, about 2 min). EXPLORATORY: written on 17 December 2026 after the planned
results of tools/analyze_twin_checks.py had been opened, to place deletion beside the other methods in the tables of the article.

    python tools/analyze_checks_more.py --out analysis_xai --llm "Qwen3-4B" MAIN_PREFIX CONTROL_PREFIX CHECKS_PREFIX [--llm ...]

Run it after analyze_xai_comparison.py and analyze_twin_checks.py. Writes
c6_facts.csv   mean share of the weight and mean size of the score of every sentence of the main reports, deletion and Shapley values
c7_order.csv   rank of seven methods (six and deletion) by faithfulness gain for each LLM and period, with Kendall's W
c8_twins.csv   deletion in the twins, with the definitions of analyze_xai_evidence.py: AUROC per token, exposure, own against other turbine,
               share of weight V against the size c of the change
c9_split.csv   correlation with d*, single and joint deletion minus exact Shapley values, for twins with one fact, with two facts and the mean of both
               (95 % intervals; added after an internal check had pointed out that the planned comparison mixes the two kinds of twins)
c10_limits.csv the main comparison of c1b_difference.csv (98.3 % interval, 2,000 resamples) repeated with 20 seeds, to see whether its verdict depends on the
               random numbers, and the interval of all 40,000 resamples together (added after an internal check)
c11_steps.csv  exact Shapley credit at equal E(S'): correlation with the content step minus correlation with the neutral step (95 % interval)
and summary_checks_more.md."""
import argparse, os, sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_xai_evidence as V
import analyze_twin_checks as C
import analyze_twin_split as T
from analyze_xai_comparison import kendall_w

SIX = ["Shapley, exact", "KernelSHAP, 32 samples", "Saliency", "Input x gradient", "Attention", "Self-rationale"]


def fast_rho(x, y):
    x, y = rankdata(x) - (len(x) + 1) / 2, rankdata(y) - (len(y) + 1) / 2
    return float(x @ y / np.sqrt((x @ x) * (y @ y)))


def repeated_limits(t, x, y, seeds=20, n=2000, level=1 - 0.05 / 3):
    """limits of rho(x, d*) - rho(y, d*), mean of twins with one and two facts, for every seed (seed 0 gives the draws of V.boot) and for all resamples together"""
    t = t.reset_index(drop=True)
    groups = {u: g.index.values for u, g in t.groupby("unit")}
    by_farm = [[u for u in groups if u.startswith(f)] for f in t.farm.unique()]
    X, Y, D, N = t[x].values, t[y].values, t["d*"].values, t.n.values
    q = [round((1 - level) / 2, 12), round((1 + level) / 2, 12)]
    per, all_ = [], []
    for seed in range(seeds):
        rng, v = np.random.default_rng(seed), []
        for _ in range(n):
            i = np.concatenate([groups[u] for us in by_farm for u in rng.choice(us, len(us))])
            v.append(np.mean([fast_rho(X[j], D[j]) - fast_rho(Y[j], D[j]) for j in (i[N[i] == 1], i[N[i] == 2])]))
        per.append(np.quantile(v, q))
        all_ += v
    return np.array(per), np.quantile(all_, q)


share = lambda s, sel: float(s[sel].sum() / s.sum()) if s.sum() > 0 else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=4, action="append", required=True, metavar=("LABEL", "MAIN", "CONTROL", "CHECKS"))
    ap.add_argument("--out", default="analysis_xai")
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()
    out = os.path.join(V.ROOT, a.out)
    c6, c8, c9, c10, c11 = [], [], [], [], []
    feats = {f: pd.read_csv(os.path.join(V.ROOT, "data", "real", f"journal_{f}_features.csv")) for f in V.A.FARMS}
    for label, pm, pc, pk in a.llm:
        fr, K = V.frames(label, pm, pc), C.read_checks(pk)
        m = {r["key"]: r for r in fr[fr.reports == "main"].to_dict("records")}
        c = {r["key"]: r for r in fr[fr.reports == "control"].to_dict("records")}
        rows = []
        for k, r in K.items():
            q = m[k]
            sh = next(q[x] for x in ("r_kernelshap_exact", "r_kernelshap_budget") if isinstance(q.get(x), np.ndarray))
            for name, s in (("Deletion", r["main"]["E"] - np.array(r["main"]["without"])), ("Shapley values", sh)):
                for i, cue in enumerate(q["cue"]):
                    if q["irr"][i]:
                        cue = "hub_height" if "rotor" in q["text"][i].lower() else "site_id"
                    rows.append({"explainer": name, "sentence": cue, "share": abs(s[i]) / np.abs(s).sum(), "size": abs(s[i]), "signed": s[i]})
        g = pd.DataFrame(rows).groupby(["explainer", "sentence"]).mean().reset_index()
        g.insert(0, "LLM", label)
        c6.append(g.rename(columns={"share": "mean share", "size": "mean size", "signed": "mean signed score"}))

        t, ex = C.twins(label, K, m, c, feats), "X_kernelshap_exact"
        if ex in t and t[ex].notna().all():
            for x, name in (("X_" + C.DEL, "Deletion"), ("X_joint", "Joint deletion")):
                z = {"LLM": label, "credit": name, "minus": "Shapley, exact"}
                f = lambda g, x=x: T.rho(g[x], g["d*"]) - T.rho(g[ex], g["d*"])
                for tag, g, h in (("1 fact", t[t.n == 1], f), ("2 facts", t[t.n == 2], f), ("mean of both", t, C.both(f))):
                    z[tag] = h(g)
                    z[tag + " CI low"], z[tag + " CI high"] = V.boot(g, h, a.boot)
                c9.append(z)
            per, (lo, hi) = repeated_limits(t, "X_" + C.DEL, ex)
            c10.append({"LLM": label, "lower limit, seed 0": per[0, 0], "upper limit, seed 0": per[0, 1], "smallest upper limit": per[:, 1].min(), "largest upper limit": per[:, 1].max(),
                        "seeds whose interval excludes zero": int(((per[:, 1] < 0) | (per[:, 0] > 0)).sum()), "seeds": len(per), "all resamples, lower": lo, "all resamples, upper": hi})
            z, h = {"LLM": label}, C.both(lambda g: V.partial(g[ex], g.content, g.E) - V.partial(g[ex], g["first"], g.E))
            z["content minus neutral step, at equal E"] = h(t)
            z["CI low"], z["CI high"] = V.boot(t, h, a.boot)
            c11.append(z)

        # the twins and the clean wordings, with deletion scores
        w, pair = [], []
        for k, r in K.items():
            q, rep = c[k], r["twin"] if "twin" in r else r["main"]
            s = np.abs(rep["E"] - np.array(rep["without"]))
            mark = q["mis"] if q["n"] else q["irr"]
            w.append({"unit": q["unit"], "farm": q["farm"], "n": q["n"], "U": share(s, q["irr"]), "Ut": share(s / q["len"], q["irr"]), "top3": V.exposure(s, mark), "V": share(s, q["mis"]),
                      "c": abs(q["E"] - m[k]["E"])})
            for i in np.flatnonzero(q["mis"]):
                j = q["cue"].index("fault_stops" if "fault" in q["text"][i] else "stopped_h")
                pair.append({"unit": q["unit"], "farm": q["farm"], "own": s[j] / s.sum(), "other": s[i] / s.sum(), "len_own": q["len"][j], "len_other": q["len"][i]})
        w, pair = pd.DataFrame(w), pd.DataFrame(pair)
        row = {"LLM": label, "explainer": "Deletion"}

        def add(name, d, f):
            row[name] = f(d)
            row[name + " CI low"], row[name + " CI high"] = V.boot(d, f, a.boot)

        auc = lambda col: lambda d: roc_auc_score(d.n > 0, d[col]) if 0 < (d.n > 0).sum() < len(d) else np.nan
        add("AUROC", w, auc("U"))
        add("AUROC per token", w, auc("Ut"))
        for n in (0, 1, 2):
            add(f"in the top three, {n} facts", w[w.n == n], lambda d: float(d.top3.mean()))
        row["weight, own sentence"], row["weight, other turbine"], row["pairs"] = pair.own.mean(), pair.other.mean(), len(pair)
        add("own ranked above other", pair, lambda d: float(np.mean((d.own > d.other) + 0.5 * (d.own == d.other))))
        add("own ahead per token", pair, lambda d: float(np.mean((d.own / d.len_own > d.other / d.len_other) + 0.5 * (d.own / d.len_own == d.other / d.len_other))))
        for n in (1, 2):
            add(f"V with c, {n} facts", w[w.n == n], lambda d: T.rho(d.V, d.c))
        c8.append(row)

    x1, c2 = (pd.read_csv(os.path.join(out, f)) for f in ("x1_quality.csv", "c2_quality.csv"))
    c7 = []
    for label in [l for l, *_ in a.llm]:
        for sub in V.SUBS:
            g = x1[(x1.LLM == label) & (x1.subset == sub)].set_index("explainer")["faithfulness gain"].reindex(SIX)
            if g.isna().any():
                continue  # only LLMs that ran all six methods
            g["Deletion"] = c2[(c2.LLM == label) & (c2.subset == sub)]["faithfulness gain"].iloc[0]
            c7.append({"LLM": label, "subset": sub, **dict(zip(g.index, rankdata(-g.values)))})
    c7 = pd.DataFrame(c7)
    W = kendall_w(c7[SIX + ["Deletion"]].values)
    pairs = {f"without {l}": kendall_w(c7[c7.LLM != l][SIX + ["Deletion"]].values) for l in c7.LLM.unique()}
    c6 = pd.concat(c6, ignore_index=True)
    c8, c9, c10, c11 = (pd.DataFrame(q) for q in (c8, c9, c10, c11))
    with open(os.path.join(out, "summary_checks_more.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Further numbers on deletion and the neutral twins (exploratory)\n\nWritten by tools/analyze_checks_more.py after the planned results had been opened.\n")
        for name, q, title in (("c6_facts", c6, "C6 Weight of each sentence"), ("c7_order", c7, "C7 Order of seven methods"), ("c8_twins", c8, "C8 Deletion in the twins"),
                               ("c9_split", c9, "C9 Deletion minus exact Shapley values, correlation with d*, by number of facts"),
                               ("c10_limits", c10, "C10 Does the verdict of the main comparison depend on the random numbers?"), ("c11_steps", c11, "C11 Content step against neutral step")):
            q.to_csv(os.path.join(out, name + ".csv"), index=False)
            f.write(f"\n## {title}\n\n{q.to_markdown(index=False, floatfmt='.4f')}\n")
        f.write(f"\nKendall's W of the {len(c7)} rankings of seven methods: {W:.4f}; " + ", ".join(f"{k}: {v:.4f}" for k, v in pairs.items()) + "\n")
    print("W", W, pairs)


if __name__ == "__main__":
    main()
