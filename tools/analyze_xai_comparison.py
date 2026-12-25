"""Comparison of the explainers across LLMs: the central result of the journal article. CPU only, a few minutes.

    python tools/analyze_xai_comparison.py --out analysis_xai --llm "Qwen3-4B" analysis_journal analysis_misleading
        --llm "Qwen3-8B (4-bit)" analysis_larger_original analysis_larger_misleading --llm "Phi-3.5-mini" analysis_phi_original analysis_phi_misleading
        --llm "Granite-3.3-2B" analysis_granite_original analysis_granite_misleading

Each --llm gives a label, the analysis folder of its ratings on the original reports (tools/analyze_journal.py or
analyze_journal_subset.py) and the folder of its ratings on the misleading reports (the same, plus tools/analyze_journal_misleading.py).
X1 quality on the original reports: faithfulness gain over random rankings (with its 95 % interval over whole turbines), sufficiency
   gain, precision@6, average precision, irrelevant share U, stability (Kendall's tau-b across wordings) and seconds per explanation;
   X1b the tests of the most faithful explainer of each LLM against its others (rq1_tests.csv, Holm within each LLM).
X2 detection on the misleading reports: U by the number of misleading sentences; the AUROC of U for telling the wordings with misleading
   sentences from the clean wording of the same turbine-year, with a 95 % interval that resamples whole turbines; the within-turbine-year
   Spearman correlation of U with that number; and a Wilcoxon test (per-turbine means) of U with two misleading sentences minus U with none.
X3 consistency of the order of the explainers by faithfulness gain over LLMs, farms and periods: Kendall's W over the explainers that all
   LLMs share; Kendall's W within each LLM over its own explainers (three periods); and for each pair of LLMs, Kendall's W over the six
   settings (two LLMs x three periods) on the explainers that the pair shares.
X4 how strongly each LLM was moved by the misleading sentences (m1_shift.csv) and whether the wording error grew (m3_error.csv).
X5 flagging of wrong ratings by U (rq2a_flagging.csv): AUROC with its interval, current and next year.
X6 what each LLM's rating follows and forecasts: within-farm-year Spearman correlation with the current and the next year's full-output
   share (d4_rating_follows.csv), the slope b of the frozen link (rq2b_link.csv), the error of the point forecast and its difference
   from persistence and from the fleet mean to date (rq2b_point.csv, rq2b_point_pairs.csv; Holm within each LLM and test set).
X7 explanation-aware bands minus their controls (rq2b_turbine_tests.csv) for each LLM, report set and test set.
X8 the share of attribution on each sentence (rq1_fact_shares.csv) for the Shapley methods and the self-rationale.
X9 agreement of the LLMs' ratings of the same original wordings: Spearman correlation over all wordings and within farm-years.
X10 a frozen screen for misleading evidence: the threshold is the 90th percentile of U over the clean wordings of the Hill of Towie
   development years (a 10 % false-alarm rate there), frozen and applied to the test years and to Kelmarsh: false alarms on clean
   wordings, detection of wordings with one and with two misleading sentences, the AUROC within the subset, and the share of
   turbine-years whose wording with the highest U is the one with two misleading sentences (chance 1/3; ties share the credit), with a
   95 % interval that resamples whole turbines.
"""
import argparse, os, sys
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_journal as A

for k, v in {"integrated_gradients": "Integrated gradients", "deeplift": "DeepLIFT", "lime": "LIME"}.items():
    A.NAME.setdefault(k, v)
INV = {v: k for k, v in A.NAME.items()}
SUBS = ["HoT development", "HoT test", "Kelmarsh"]


def kendall_w(ranks):
    """ranks: settings x items (each row a ranking 1..k); Kendall's coefficient of concordance without tie correction"""
    r = np.asarray(ranks, float)
    m, k = r.shape
    s = ((r.sum(0) - m * (k + 1) / 2) ** 2).sum()
    return float(12 * s / (m ** 2 * (k ** 3 - k)))


def auroc_ci(w, col, n=1000, seed=0):
    d = w.assign(y=(w.n_misleading > 0).astype(int))
    fn = lambda x: roc_auc_score(x.y, x[col]) if x[col].nunique() > 1 and 0 < x.y.sum() < len(x) else np.nan
    return A.boot_stat(d, fn, n=n, seed=seed)


def order_ranks(x1, llms, explainers):
    """faithfulness rank (1 = most faithful) of the given explainers in every LLM x period"""
    rows = []
    for llm in llms:
        for s in SUBS:
            g = x1[(x1.LLM == llm) & (x1.subset == s)].set_index("explainer").reindex(explainers)
            if g["faithfulness gain"].isna().any():
                continue
            rows.append({"LLM": llm, "subset": s, **dict(zip(explainers, rankdata(-g["faithfulness gain"].values, method="average")))})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=3, action="append", metavar=("LABEL", "ORIG", "MISLEADING"), required=True)
    ap.add_argument("--out", default="analysis_xai")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(a.out, exist_ok=True)
    rd = lambda d, f: pd.read_csv(os.path.join(d, f)) if os.path.exists(os.path.join(d, f)) else None

    x1, x1b, x2, x4a, x4b, x5, x6, x7, x8, words = [], [], [], [], [], [], [], [], [], {}
    for label, orig, mis in a.llm:
        q = rd(orig, "rq1_explainers.csv")
        for _, r in q.iterrows():
            x1.append({"LLM": label, "subset": r["subset"], "explainer": r["explainer"], "faithfulness gain": r["faithfulness gain"],
                       "CI low": r["CI low"], "CI high": r["CI high"], "sufficiency gain": r["sufficiency gain"], "precision@6": r["precision@6"],
                       "average precision": r["average precision"], "irrelevant share U": r["irrelevant share U"],
                       "stability tau": r["stability tau"], "seconds": r["seconds"]})
        t = rd(orig, "rq1_tests.csv")
        if t is not None:
            for _, r in t.iterrows():
                x1b.append({"LLM": label, **r.to_dict()})
        w = rd(mis, "m_wordings.csv")
        if w is not None:
            words[label] = w
            for col in [c for c in w.columns if c.startswith("U_")]:
                m = col[2:]
                pv = w.pivot_table(index=["system", "comp", "unit", "farm"], columns="n_misleading", values=col).dropna().reset_index()
                d = pv[2] - pv[0]
                p, rb, nt = A.paired_units(d, pv.unit)
                y = (w.n_misleading > 0).astype(int)
                auc = roc_auc_score(y, w[col]) if w[col].nunique() > 1 else np.nan
                lo, hi = auroc_ci(w, col) if np.isfinite(auc) else (np.nan, np.nan)
                rh = [A.rho(g[col], g.n_misleading) for _, g in w.groupby(["system", "comp"])]
                rh = [x for x in rh if np.isfinite(x)]
                x2.append({"LLM": label, "explainer": A.NAME.get(m, m), "U, 0 misleading": w[w.n_misleading == 0][col].mean(),
                           "U, 1 misleading": w[w.n_misleading == 1][col].mean(), "U, 2 misleading": w[w.n_misleading == 2][col].mean(),
                           "AUROC": auc, "AUROC CI low": lo, "AUROC CI high": hi,
                           "Spearman with count, within turbine-years": float(np.mean(rh)) if rh else np.nan,
                           "U two minus none": d.mean(), "p": p, "rank-biserial": rb, "turbines tested": nt,
                           "share U > 0, 1 misleading": (w[w.n_misleading == 1][col] > 0).mean(),
                           "share U > 0, 2 misleading": (w[w.n_misleading == 2][col] > 0).mean()})
        s, e = rd(mis, "m1_shift.csv"), rd(mis, "m3_error.csv")
        if s is not None:
            for _, r in s[(s.subset == "all") & (s["misleading sentences"] > 0)].iterrows():
                x4a.append({"LLM": label, "misleading sentences": int(r["misleading sentences"]), "mean |shift|": r["mean |shift|"],
                            "mean signed shift": r["mean signed shift"], "CI low": r["CI low"], "CI high": r["CI high"], "p": r["p"],
                            "rank-biserial": r["rank-biserial"], "share moved the misleading way": r["share moved the misleading way"]})
            for _, r in e.iterrows():
                x4b.append({"LLM": label, "subset": r["subset"], "target": r["target"], "error, 0 misleading": r["error, 0 misleading"],
                            "error, 1 misleading": r["error, 1 misleading"], "error, 2 misleading": r["error, 2 misleading"],
                            "two minus none": r["two minus none"], "CI low": r["CI low"], "CI high": r["CI high"], "p": r["p"],
                            "rank-biserial": r["rank-biserial"]})
        f = rd(orig, "rq2a_flagging.csv")
        if f is not None:
            for _, r in f[f.subset == "all"].iterrows():
                x5.append({"LLM": label, "target": r["target"], "explainer": r["explainer"], "error rate": r["error rate"], "AUROC": r["AUROC"],
                           "AUROC CI low": r["AUROC CI low"], "AUROC CI high": r["AUROC CI high"]})
        fo, lk, pt, pp = rd(orig, "d4_rating_follows.csv"), rd(orig, "rq2b_link.csv"), rd(orig, "rq2b_point.csv"), rd(orig, "rq2b_point_pairs.csv")
        for sub in SUBS:
            r = fo[fo.subset == sub].iloc[0]
            row = {"LLM": label, "subset": sub, "Spearman with current full share": r["this year full, within year"],
                   "Spearman with next full share": r["next year full, within year"], "link b": lk["b"].iloc[0],
                   "b CI low": lk["b CI low"].iloc[0], "b CI high": lk["b CI high"].iloc[0]}
            if sub != "HoT development":
                m = pt[(pt.subset == sub) & (pt.predictor == "LLM rating + link")].iloc[0]
                row.update({"MAE": m["MAE full share"], "MAE CI low": m["CI low"], "MAE CI high": m["CI high"]})
                for comp, tag in [("LLM minus persistence", "persistence"), ("LLM minus fleet mean to date", "fleet mean")]:
                    c = pp[(pp.subset == sub) & (pp.comparison == comp)].iloc[0]
                    row.update({f"minus {tag}": c["difference"], f"{tag} CI low": c["CI low"], f"{tag} CI high": c["CI high"],
                                f"{tag} relative": c["relative"], f"{tag} rank-biserial": c["rank-biserial"], f"{tag} Holm p": c["Holm p"]})
            x6.append(row)
        for bench, folder in [("original", orig), ("misleading", mis)]:
            tt = rd(folder, "rq2b_turbine_tests.csv")
            if tt is None:
                continue
            for _, r in tt.iterrows():
                x7.append({"LLM": label, "reports": bench, "subset": r["subset"],
                           "use": "widening" if r["comparison"].startswith("it2_xai") else "gate", "explainer": r["explainer"],
                           "difference": r["difference"], "CI low": r["CI low"], "CI high": r["CI high"], "relative": r["relative"],
                           "relative CI low": r["relative CI low"], "relative CI high": r["relative CI high"],
                           "rank-biserial": r["rank-biserial"], "turbines tested": r["turbines tested"], "p": r["p"], "Holm p": r["Holm p"]})
        fs = rd(orig, "rq1_fact_shares.csv")
        for _, r in fs.iterrows():
            x8.append({"LLM": label, **r.to_dict()})

    x1, x1b, x2, x4a, x4b, x5, x6, x7, x8 = map(pd.DataFrame, (x1, x1b, x2, x4a, x4b, x5, x6, x7, x8))
    for name, df in [("x1_quality", x1), ("x1b_tests", x1b), ("x2_detection", x2), ("x4_shift", x4a), ("x4_error", x4b), ("x5_flagging", x5),
                     ("x6_forecast", x6), ("x7_controls", x7), ("x8_fact_shares", x8)]:
        df.to_csv(f"{a.out}/{name}.csv", index=False)

    # X3: order of the explainers by faithfulness gain
    llms = [l for l, _, _ in a.llm]
    shared = sorted(set.intersection(*[set(g.explainer) for _, g in x1.groupby("LLM")]))
    rk = order_ranks(x1, llms, shared)
    rk.to_csv(f"{a.out}/x3_ranks.csv", index=False)
    W = kendall_w(rk[shared].values) if len(shared) > 1 and len(rk) > 1 else np.nan
    conc = []
    for llm in llms:
        ex = sorted(set(x1[x1.LLM == llm].explainer))
        r = order_ranks(x1, [llm], ex)
        conc.append({"LLMs": llm, "explainers": len(ex), "settings": len(r), "Kendall's W": kendall_w(r[ex].values) if len(ex) > 1 else np.nan,
                     "explainer list": "; ".join(ex)})
    for l1, l2 in combinations(llms, 2):
        ex = sorted(set(x1[x1.LLM == l1].explainer) & set(x1[x1.LLM == l2].explainer))
        if len(ex) < 2:
            continue
        r = order_ranks(x1, [l1, l2], ex)
        allr = [rankdata(-x1[(x1.LLM == l).__and__(x1.subset == "all")].set_index("explainer").reindex(ex)["faithfulness gain"].values) for l in (l1, l2)]
        conc.append({"LLMs": f"{l1} and {l2}", "explainers": len(ex), "settings": len(r), "Kendall's W": kendall_w(r[ex].values),
                     "same order on all ratings": bool(np.array_equal(allr[0], allr[1])), "explainer list": "; ".join(ex)})
    # groups of three or more LLMs that share at least three explainers: W over all their settings (LLMs x periods)
    for k in range(3, len(llms) + 1):
        for grp in combinations(llms, k):
            ex = sorted(set.intersection(*[set(x1[x1.LLM == l].explainer) for l in grp]))
            if len(ex) < 3:
                continue
            r = order_ranks(x1, list(grp), ex)
            allr = [rankdata(-x1[(x1.LLM == l) & (x1.subset == "all")].set_index("explainer").reindex(ex)["faithfulness gain"].values) for l in grp]
            conc.append({"LLMs": ", ".join(grp[:-1]) + f" and {grp[-1]}", "explainers": len(ex), "settings": len(r),
                         "Kendall's W": kendall_w(r[ex].values),
                         "same order on all ratings": bool(all(np.array_equal(allr[0], x) for x in allr[1:])), "explainer list": "; ".join(ex)})
    conc = pd.DataFrame(conc)
    conc.to_csv(f"{a.out}/x3_concordance.csv", index=False)

    # X9: agreement of the ratings of the same original wordings
    x9 = []
    for l1, l2 in combinations(words, 2):
        # E_orig is the rating of the same wording of the original report (all three wordings of every turbine-year)
        m = words[l1][["key", "system", "subset", "E_orig"]].merge(words[l2][["key", "E_orig"]], on="key", suffixes=("_1", "_2"))
        x9.append({"LLM 1": l1, "LLM 2": l2, "wordings": len(m), "Spearman, all": A.rho(m.E_orig_1, m.E_orig_2),
                   "Spearman within farm-years": A.within_rho(m, "E_orig_1", "E_orig_2"),
                   "mean E 1": m.E_orig_1.mean(), "mean E 2": m.E_orig_2.mean()})
    x9 = pd.DataFrame(x9)
    x9.to_csv(f"{a.out}/x9_rating_agreement.csv", index=False)

    # X10: a frozen screen for misleading evidence (threshold fixed on the clean wordings of the development years)
    x10, rng = [], np.random.default_rng(0)
    for label, w in words.items():
        for col in [c for c in w.columns if c.startswith("U_")]:
            thr = float(np.quantile(w[(w.subset == "HoT development") & (w.n_misleading == 0)][col], 0.9))
            for sset in SUBS:
                g = w[w.subset == sset]
                flag = g[col] > thr
                top = []
                for (_, _), h in g.groupby(["system", "comp"]):
                    hit = h[h[col] == h[col].max()]
                    top.append({"unit": h.unit.iloc[0], "top": float((hit.n_misleading == 2).mean())})
                top = pd.DataFrame(top)
                units = top.unit.unique()
                per = {u: top[top.unit == u].top.values for u in units}
                boots = []
                for _ in range(1000):
                    pick = rng.choice(units, len(units))
                    boots.append(np.concatenate([per[u] for u in pick]).mean())
                auc = roc_auc_score((g.n_misleading > 0).astype(int), g[col]) if g[col].nunique() > 1 else np.nan
                x10.append({"LLM": label, "explainer": A.NAME.get(col[2:], col[2:]), "subset": sset, "threshold": thr,
                            "false alarms, clean": flag[g.n_misleading == 0].mean(),
                            "detected, 1 misleading": flag[g.n_misleading == 1].mean(),
                            "detected, 2 misleading": flag[g.n_misleading == 2].mean(), "AUROC": auc,
                            "top wording has 2 misleading": top.top.mean(), "top CI low": float(np.quantile(boots, 0.025)),
                            "top CI high": float(np.quantile(boots, 0.975)), "turbine-years": len(top)})
    x10 = pd.DataFrame(x10)
    x10.to_csv(f"{a.out}/x10_screen.csv", index=False)

    md = ["# Comparison of the explainers across LLMs", "", __doc__.split("\n\n", 2)[2], "",
          "## X1: quality on the original reports (all turbine-years)", A.md_table(x1[x1.subset == "all"]), "",
          "### X1 by period", A.md_table(x1[x1.subset != "all"][["LLM", "subset", "explainer", "faithfulness gain", "CI low", "CI high"]]), "",
          "### X1b: most faithful explainer against the others, per LLM", A.md_table(x1b), "",
          "## X2: detection of the misleading sentences", A.md_table(x2), "",
          f"## X3: order by faithfulness gain over LLMs and periods (shared explainers: {shared}; Kendall's W = {W:.3f})",
          A.md_table(rk), "", "### Concordance within each LLM and for each pair of LLMs", A.md_table(conc), "",
          "## X4: how far the misleading sentences moved each LLM", A.md_table(x4a), "", "### Wording error by number of misleading sentences",
          A.md_table(x4b), "",
          "## X5: flagging of wrong ratings by U (all 693 ratings)", A.md_table(x5), "",
          "## X6: what the rating follows and forecasts", A.md_table(x6), "",
          "## X7: explanation-aware bands minus their controls (negative favours the explanations)", A.md_table(x7), "",
          "## X8: share of attribution per sentence", A.md_table(x8), "",
          "## X9: agreement of the ratings between LLMs (original wordings)", A.md_table(x9), "",
          "## X10: frozen screen for misleading evidence (threshold from the clean development wordings)", A.md_table(x10), ""]
    open(f"{a.out}/summary_xai.md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
