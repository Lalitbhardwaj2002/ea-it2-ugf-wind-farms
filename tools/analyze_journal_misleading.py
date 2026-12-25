"""Positive control of the journal study: did the misleading sentences move the ratings, did the explanations see them, and did they
add error? CPU only.

    python tools/analyze_journal_misleading.py --mis <misleading_shard*.jsonl> --orig results/journal/results/journal_shard0.jsonl
        results/journal/results/journal_shard1.jsonl --out analysis_misleading

The gate and widening tests of the control come from tools/analyze_journal.py and tools/analyze_journal_headroom.py run on the
misleading ratings with --bench data/journal_benchmark_misleading.json and the same --out. This script adds:
M1 the shift of the expected health E of each wording against the original report with the same wording, which is identical except
   for the two irrelevant sentences (the wording with no misleading sentence must reproduce the original rating), signed so that a
   positive shift goes the way the misleading sentences point (towards a worse rating when the other turbine is worse than the rated
   one, towards a better one otherwise); by the number of misleading sentences.
M2 whether the explanations saw them: the irrelevant share U of each explainer by the number of misleading sentences, the AUROC of U
   for telling the wordings with misleading sentences from the clean one, and the within-turbine-year Spearman correlation of U with
   the number of misleading sentences.
M3 the wording error (absolute error of each wording's own forecast through the frozen link of the main analysis) for the next-year and
   the current-year full-output share, by the number of misleading sentences.
Intervals resample whole turbines; p-values are Wilcoxon tests on per-turbine means, as in the main analysis.
"""
import argparse, json, os, sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_journal as A
from xfmss.it2 import TERM_CENTERS
A.NAME.update({"integrated_gradients": "Integrated gradients", "deeplift": "DeepLIFT", "lime": "LIME"})
A.EXPLAINERS = ["kernelshap_exact", "kernelshap_budget", "saliency", "input_x_gradient", "integrated_gradients", "deeplift", "attention", "lime",
                "self_rationale"]  # order of the tables; only the explainers present in the ratings are used


def rows_of(files, bench):
    out = {}
    for f in files:
        for line in open(f, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            p = np.asarray(r["p"], float)
            r["E"] = float((p / p.sum()) @ TERM_CENTERS)
            p_ = bench[r["system"]]
            r["farm"], r["year"], r["subset"] = p_["farm"], p_["evidence_year"], A.SUBSET[p_["split"]]
            r["wt"] = int("".join(ch for ch in r["comp"] if ch.isdigit()))
            r["unit"] = f"{r['farm']}:{r['wt']}"
            out[r["key"]] = r
    return out


def direction(feats, farm, year, wt, facts):
    """+1 if the misleading sentences point to a better rating (the other turbine is better), -1 if worse, 0 if they disagree or none"""
    fy = feats[farm][feats[farm].year == year]
    s = 0
    for col in facts:
        own, med = float(fy.loc[fy.wt == wt, col].iloc[0]), float(fy[col].median())
        s += -1 if own <= med else 1  # own at or below the median -> the other turbine is the worst -> points to a worse rating
    return int(np.sign(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mis", nargs="+", required=True)
    ap.add_argument("--orig", nargs="+", required=True)
    ap.add_argument("--bench", default=os.path.join(A.ROOT, "data", "journal_benchmark_misleading.json"))
    ap.add_argument("--main", default="analysis_journal", help="output folder of the main analysis (frozen link, turbine_years.csv)")
    ap.add_argument("--out", default="analysis_misleading")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(a.out, exist_ok=True)
    bench = {p["id"]: p for p in json.load(open(a.bench, encoding="utf-8"))}
    comp = {(p["id"], c["id"]): c for p in bench.values() for c in p["subsystems"][0]["components"]}
    mis, orig = rows_of(a.mis, bench), rows_of(a.orig, bench)
    feats = {f: pd.read_csv(os.path.join(A.ROOT, "data", "real", f"journal_{f}_features.csv")) for f in A.FARMS}
    link = pd.read_csv(os.path.join(a.main, "rq2b_link.csv")).iloc[0]
    par = (link.a1, link.a2, link.b)
    ty = pd.read_csv(os.path.join(a.main, "turbine_years.csv")).set_index(["system", "comp"])
    methods = sorted({m for r in mis.values() for m in r.get("methods", {})}, key=lambda m: A.EXPLAINERS.index(m) if m in A.EXPLAINERS else 99)

    recs = []
    for k, r in mis.items():
        c = comp[(r["system"], r["comp"])]
        n = c["misleading"][r["variant"]]
        d = direction(feats, r["farm"], r["year"], r["wt"], c["misleading_facts"][r["variant"]]) if n else 0
        o = orig.get(k)
        t = ty.loc[(r["system"], r["comp"])]
        rec = {"key": k, "system": r["system"], "comp": r["comp"], "variant": r["variant"], "unit": r["unit"], "farm": r["farm"],
               "subset": r["subset"], "n_misleading": n, "direction": d, "E": r["E"], "E_orig": o["E"] if o else np.nan,
               "err_next": abs(float(A.full(par, r["E"])) - t.y_full), "err_now": abs(float(A.full(par, r["E"])) - t.now_full)}
        if o:
            rec["err_next_orig"] = abs(float(A.full(par, o["E"])) - t.y_full)
            rec["err_now_orig"] = abs(float(A.full(par, o["E"])) - t.now_full)
        for m in methods:
            rec[f"U_{m}"] = A.u_of(r, m)
        recs.append(rec)
    w = pd.DataFrame(recs)
    w["shift"] = w.E - w.E_orig
    w["signed_shift"] = w["shift"] * w.direction
    w.to_csv(f"{a.out}/m_wordings.csv", index=False)
    clean = w[w.n_misleading == 0]
    same = float(np.nanmax(np.abs(clean["shift"]))) if clean["shift"].notna().any() else np.nan

    m1 = []
    for sub in ["all"] + A.ORDER:
        g0 = w if sub == "all" else w[w.subset == sub]
        for n in (0, 1, 2):
            g = g0[g0.n_misleading == n]
            row = {"subset": sub, "misleading sentences": n, "wordings": len(g), "mean E": g.E.mean(), "mean shift": g["shift"].mean(),
                   "mean |shift|": g["shift"].abs().mean()}
            if n:
                gs = g[g.direction != 0]
                lo, hi = A.boot_mean(gs.signed_shift, gs.unit, gs.farm)
                p, rb, nt = A.paired_units(gs.signed_shift, gs.unit)
                row.update({"mean signed shift": gs.signed_shift.mean(), "CI low": lo, "CI high": hi, "p": p, "rank-biserial": rb,
                            "share moved the misleading way": float((gs.signed_shift > 1e-9).mean()), "turbines tested": nt})
            m1.append(row)
    m1 = pd.DataFrame(m1)
    m1.to_csv(f"{a.out}/m1_shift.csv", index=False)

    m2 = []
    for sub in ["all"] + A.ORDER:
        g0 = w if sub == "all" else w[w.subset == sub]
        for m in methods:
            col = f"U_{m}"
            row = {"subset": sub, "explainer": A.NAME.get(m, m)}
            for n in (0, 1, 2):
                row[f"U, {n} misleading"] = g0[g0.n_misleading == n][col].mean()
            y = (g0.n_misleading > 0).astype(int)
            row["AUROC (any misleading)"] = roc_auc_score(y, g0[col]) if g0[col].nunique() > 1 and 0 < y.sum() < len(y) else np.nan
            rh = [A.rho(g[col], g.n_misleading) for _, g in g0.groupby(["system", "comp"])]
            rh = [x for x in rh if np.isfinite(x)]
            row["Spearman with count, within turbine-years"] = float(np.mean(rh)) if rh else np.nan
            m2.append(row)
    m2 = pd.DataFrame(m2)
    m2.to_csv(f"{a.out}/m2_explainers.csv", index=False)

    m3 = []
    for sub in ["all"] + A.ORDER:
        g0 = w if sub == "all" else w[w.subset == sub]
        for target in ("next", "now"):
            row = {"subset": sub, "target": "next year" if target == "next" else "current year"}
            for n in (0, 1, 2):
                row[f"error, {n} misleading"] = g0[g0.n_misleading == n][f"err_{target}"].mean()
            # the wording with two misleading sentences against the clean wording of the same turbine-year
            pv = g0.pivot_table(index=["system", "comp", "unit", "farm"], columns="n_misleading", values=f"err_{target}").dropna().reset_index()
            if {0, 2} <= set(pv.columns):
                d = pv[2] - pv[0]
                lo, hi = A.boot_mean(d, pv.unit, pv.farm)
                p, rb, nt = A.paired_units(d, pv.unit)
                row.update({"two minus none": d.mean(), "CI low": lo, "CI high": hi, "p": p, "rank-biserial": rb, "turbines tested": nt})
            m3.append(row)
    m3 = pd.DataFrame(m3)
    m3.to_csv(f"{a.out}/m3_error.csv", index=False)

    md = ["# Positive control: misleading irrelevant sentences", "", __doc__.split("\n\n", 2)[2], "",
          f"Ratings: {len(mis)} misleading, {len(orig)} original; the clean wordings reproduce the original ratings within "
          f"{same:.2e} (largest |shift| at 0 misleading sentences).", "",
          "## M1: shift of E (positive signed shift = the way the misleading sentences point)", A.md_table(m1), "",
          "## M2: irrelevant share of each explainer", A.md_table(m2), "",
          "## M3: wording error by number of misleading sentences", A.md_table(m3), ""]
    open(f"{a.out}/summary_misleading.md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
