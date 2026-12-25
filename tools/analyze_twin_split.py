"""The exact split of a rating change between two twin reports (Section 2.5 of the article). CPU only, about 30 minutes; run it after
tools/analyze_xai_evidence.py, whose reader, labels and bootstrap it uses. Writes analysis_xai/t1_split.csv, t1b_direction.csv, t2_residual.csv, t3_example.csv,
t4_warning.csv, t5_top_two.csv, t6_pronoun.csv and summary_split.md.

    python tools/analyze_twin_split.py --out analysis_xai
        --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard
        (and one --llm for every other LLM, as in tools/analyze_xai_evidence.py)

A main report holds the kept sentences K and the replaced sentences R, its twin the same K and the planted sentences M. With the scores a (twin)
and b (main report):
    X = sum of a over M       credit of the planted facts
    Y = sum of b over R       credit that the replaced metadata had
    Q = sum of a - b over K   change of the credit of the kept sentences
If the scores of a report add up to E(report) - E(no sentence), as exact Shapley values and KernelSHAP do, then d = X - Y + Q exactly.
T1 split: largest error of the identity; Spearman correlation with d of X, of X - Y and of Q; carried: cov(X - Y, d) / var(d), the part of the
   variation of d that the replaced sentences carry themselves (the rest, cov(Q, d) / var(d), runs through the kept sentences); share of the
   ratings moved by more than half a letter step whose direction X and X - Y give; share of these with |X| > |Q - Y|, for which the sign of X
   is certain by the identity. Two controls, because X is one term of d and d contains the rating of the twin: X with d at equal rating E (partial
   rank correlation), and exchanged scores: every twin gets the scores of another turbine-year with as many planted facts, shifted equally over the
   eight sentences so that they still add up to its own rating; mean and 97.5 % point of the correlation with d over 2,000 exchanges. The credit of
   the metadata sentence that stays in a twin with one planted fact is a second placebo (it varies less than X, so it is only a rough guide). Baselines
   for the direction: the rating alone (moved up if E is above the median main-report rating of the development years) and the more frequent direction.
T1b direction: hit rate of X minus that of the rating alone, pooled over one and two planted facts.
T2 residual: mean |d - (X - Y + Q)| over mean |d| for every explainer with signed scores; it is zero only if the scores add up to the rating.
T4 warning: correlation of the size of the change with the spread of the letters on the main report and with a simpler rival, the closeness of the
   main rating to the middle of the scale (-|E - 0.5|), and on new data (not the development years) the share of ratings above the development
   median of the spread and the share of the moved ratings among them (recall).
T5 top two: faithfulness gain on the main reports when only the one or two sentences with the largest |score| are removed (the self-rationale
   names two sentences only), and the number of clean wordings whose rating is the same in both runs.
T6 pronoun: in some twins a kept sentence that names its turbine only by It or Its directly follows a planted fact, so the pronoun can be read as the other turbine.
   Number of these twins, and the part carried in them and in the others.
T3 example: the split for the report of Fig. 2, sentence by sentence (exact Shapley values of the first LLM).
"""
import argparse, glob, json, os, re, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_xai_evidence as V

SHAPLEY = ["kernelshap_exact", "kernelshap_budget"]
HALF = 1 / 12  # half a letter step


def rho(x, y):
    x, y = pd.Series(np.asarray(x)).rank(), pd.Series(np.asarray(y)).rank()
    return float(np.corrcoef(x, y)[0, 1]) if x.std() > 0 and y.std() > 0 else np.nan


def exchanged(g, n, reps=2000):
    """correlation with d when the scores come from another turbine-year but still add up to E(twin) - E(no sentence)"""
    rng = np.random.default_rng(0)
    X, T, d = g.X.values, g.total.values, g.d.values
    r = []
    for _ in range(reps):
        i = rng.permutation(len(g))
        r.append(rho(X[i] + n / 8 * (T - T[i]), d))
    return float(np.mean(r)), float(np.quantile(r, 0.975))


def pairs(d, e):
    """one row per wording with planted facts: the terms of the split for explainer e"""
    main = {r["key"]: r for r in d[d.reports == "main"].to_dict("records")}
    out = []
    for c in d[(d.reports == "control") & (d.n > 0)].to_dict("records"):
        m = main[c["key"]]
        a, b, M = c.get("r_" + e), m.get("r_" + e), c["mis"]
        if not isinstance(a, np.ndarray) or not isinstance(b, np.ndarray):
            continue
        assert [i for i in range(8) if c["text"][i] != m["text"][i]] == list(np.where(M)[0]), c["key"]  # only the planted sentences differ
        it = any(M[i] and not M[i + 1] and re.match(r"(It|Its|For .* it)\b", c["text"][i + 1]) is not None for i in range(7))
        out.append({"pronoun": it, "unit": c["unit"], "farm": c["farm"], "n": c["n"], "d": c["E"] - m["E"], "X": a[M].sum(), "Y": b[M].sum(), "Q": (a[~M] - b[~M]).sum(),
                    "total": a.sum(), "E": c["E"], "P": a[c["irr"] & ~M].sum() if c["n"] == 1 else np.nan})
    t = pd.DataFrame(out)
    if len(t):
        t["D"] = t.X - t.Y
        t["error"] = t.d - t.D - t.Q
    return t


def top_two(label, main, control):
    load = lambda p: {r["key"]: r for f in sorted(glob.glob(os.path.join(V.ROOT, p + "*.jsonl"))) for r in map(json.loads, open(f, encoding="utf-8"))}
    R, C, g = load(main), load(control), {}
    same = sum(C[k]["E"] == R[k]["E"] for k in C)
    for r in R.values():
        base = np.mean([x["comp_k"] for x in r["random"]], 0)
        for e, v in r["methods"].items():
            if "comp_k" in v:
                g.setdefault(e, []).append(np.array(v["comp_k"]) - base)
    return [{"LLM": label, "explainer": V.A.NAME[e], "ratings": len(x), "top one or two": np.mean(x, 0)[:2].mean(), "top one to three": np.mean(x, 0).mean(),
             "equal ratings in both runs": same} for e, x in g.items()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=3, action="append", required=True, metavar=("LABEL", "MAIN", "CONTROL"))
    ap.add_argument("--out", default="analysis_xai")
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()
    big = lambda g: g[g.d.abs() > HALF]
    hit = lambda g, x: float((np.sign(big(g)[x]) == np.sign(big(g).d)).mean())
    stats = {"X with d": lambda g: rho(g.X, g.d), "X - Y with d": lambda g: rho(g.D, g.d), "Q with d": lambda g: rho(g.Q, g.d),
             "Q minus X with d": lambda g: rho(g.Q, g.d) - rho(g.X, g.d),
             "carried": lambda g: float(np.cov(g.D, g.d)[0, 1] / g.d.var()), "carried by X alone": lambda g: float(np.cov(g.X, g.d)[0, 1] / g.d.var()),
             "X with d at equal E": lambda g: V.partial(g.X, g.d, g.E), "placebo with d": lambda g: rho(g.P, g.d), "E with d": lambda g: rho(g.E, g.d),
             "direction by X": lambda g: hit(g, "X"), "direction by X - Y": lambda g: hit(g, "D"), "direction by E": lambda g: hit(g, "above"),
             "more frequent direction": lambda g: float(max((big(g).d > 0).mean(), (big(g).d < 0).mean())),
             "direction certain": lambda g: float((big(g).X.abs() > (big(g).Q - big(g).Y).abs()).mean())}
    t1, t1b, t2, t3, t4, t5, t6 = [], [], [], [], [], [], []
    for label, pm, pc in a.llm:
        d = V.frames(label, pm, pc)
        t5 += top_two(label, pm, pc)
        med = d[(d.reports == "main") & (d.subset == V.SUBS[0])].E.median()  # development years only
        m = d[d.reports == "main"].set_index("key")
        w = d[(d.reports == "control") & (d.n > 0)].set_index("key").join(m[["E", "spread"]].add_suffix(" main")).reset_index()
        w["c"], w["middle"] = (w.E - w["E main"]).abs(), -(w["E main"] - 0.5).abs()
        w["above"] = w["spread main"] > m[m.subset == V.SUBS[0]].spread.median()
        row, new = {"LLM": label}, w[w.subset != V.SUBS[0]].reset_index(drop=True)
        both = lambda g, x: float(np.mean([rho(g[x][g.n == n], g.c[g.n == n]) for n in (1, 2)]))  # mean over one and two planted facts, as in E5
        for k, g, f in (("spread with size", w, lambda g: both(g, "spread main")), ("closeness to the middle with size", w, lambda g: both(g, "middle")),
                        ("difference", w, lambda g: both(g, "spread main") - both(g, "middle")), ("flagged, new data", new, lambda g: float(g.above.mean())),
                        ("recall, new data", new, lambda g: float(g.above[g.c > HALF].mean())), ("precision, new data", new, lambda g: float((g.c[g.above] > HALF).mean()))):
            lo, hi = V.boot(g, f, a.boot)
            row.update({k: f(g), k + " CI low": lo, k + " CI high": hi})
        t4.append(row)
        for e in V.SIGNED:
            if "r_" + e not in d.columns:
                continue
            t = pairs(d, e)
            if len(t) < 462:  # scores on every wording with planted facts are needed
                continue
            t2.append({"LLM": label, "explainer": V.A.NAME[e], "mean |error| / mean |d|": t.error.abs().mean() / t.d.abs().mean(), "largest |error|": t.error.abs().max()})
            if e not in SHAPLEY:
                continue
            assert t.error.abs().max() < 1e-9, (label, e, t.error.abs().max())
            t["above"] = np.where(t.E > med, 1, -1)
            f = lambda g: hit(g, "X") - hit(g, "above")
            lo, hi = V.boot(t, f, a.boot)
            t1b.append({"LLM": label, "explainer": V.A.NAME[e], "moved over half a step": len(big(t)), "direction by X": hit(t, "X"), "direction by E": hit(t, "above"),
                        "difference": f(t), "CI low": lo, "CI high": hi,
                        "direction certain": stats["direction certain"](t)})
            gap = lambda g: stats["carried"](g[g.pronoun]) - stats["carried"](g[~g.pronoun])
            lo, hi = V.boot(t, gap, 1000)
            hit_up, hit_low = big(t)[big(t).above > 0], big(t)[big(t).above < 0]
            t1b[-1].update({"high ratings": len(hit_up), "high, moved up": float((hit_up.d > 0).mean()), "low ratings": len(hit_low), "low, moved down": float((hit_low.d < 0).mean())})
            t6.append({"LLM": label, "explainer": V.A.NAME[e], "twins with the pronoun": int(t.pronoun.sum()), "twins": len(t),
                       "carried, with the pronoun": stats["carried"](t[t.pronoun]), "carried, others": stats["carried"](t[~t.pronoun]),
                       "difference": gap(t), "difference CI low": lo, "difference CI high": hi})
            for n in (1, 2):
                g = t[t.n == n].reset_index(drop=True)
                row = {"LLM": label, "explainer": V.A.NAME[e], "planted facts": n, "wordings": len(g), "moved over half a step": len(big(g)),
                       "mean |d|": g.d.abs().mean(), "mean |X - Y|": g.D.abs().mean(), "mean |Q|": g.Q.abs().mean(), "largest |error|": g.error.abs().max()}
                row["exchanged, mean"], row["exchanged, 97.5 %"] = exchanged(g, n)
                for k, f in stats.items():
                    if n == 2 and k.startswith("placebo"):
                        continue  # no metadata sentence stays
                    lo, hi = V.boot(g, f, a.boot)
                    row.update({k: f(g), k + " CI low": lo, k + " CI high": hi})
                t1.append(row)
                print(label, e, n, {k: round(row[k], 2) for k in stats if k in row}, flush=True)
        if not t3:  # the report of Fig. 2
            import make_journal_figures as F
            r, twin, _ = F.example()
            for i in range(8):
                t3.append({"key": "|".join(map(str, r.key)), "sentence": r.cue[i], "planted": bool(r.mis[i]), "main text": twin.text[i], "twin text": r.text[i],
                           "main": twin["r_kernelshap_exact"][i], "twin": r["r_kernelshap_exact"][i], "E main": twin.E, "E twin": r.E})
    out = os.path.join(V.ROOT, a.out)
    with open(os.path.join(out, "summary_split.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# The exact split of the change between twin reports\n\nWritten by tools/analyze_twin_split.py (see its docstring for the terms). Exploratory.\n")
        for name, rows, title in (("t1_split", t1, "T1 Split for the Shapley methods"), ("t1b_direction", t1b, "T1b Direction against the rating alone"), ("t2_residual", t2, "T2 Residual of the identity"), ("t3_example", t3, "T3 Example"), ("t4_warning", t4, "T4 Warning by the spread and by a simpler rival"),
                                  ("t5_top_two", t5, "T5 Faithfulness gain for the top one or two sentences"), ("t6_pronoun", t6, "T6 Pronoun after a planted fact")):
            q = pd.DataFrame(rows)
            q.to_csv(os.path.join(out, name + ".csv"), index=False)
            f.write(f"\n## {title}\n\n{q.to_markdown(index=False, floatfmt='.3f')}\n")
    print("wrote t1-t6, t1b and summary_split.md to", a.out)


if __name__ == "__main__":
    main()
