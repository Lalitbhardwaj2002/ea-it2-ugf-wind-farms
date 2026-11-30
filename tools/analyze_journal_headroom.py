"""Headroom, power and a target the ratings follow, for the explanation-aware bands of the journal study (CPU only).

    python tools/analyze_journal_headroom.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal

Run after tools/analyze_journal.py: it reads the frozen settings (lambda, q) from --out and refits the frozen link on the same development
years. Nothing here is tuned on the test years.

A null result invites three questions, answered here for the turbine-level bands of the next-year full-output share:
H1/H2  Was there anything to find, and would the test have found it? A synthetic irrelevant share keeps the real exact-Shapley values of
       each window but re-orders them across that window's wordings by a score w * rank(error) + (1 - w) * rank(noise), where "error" is the
       wording's own absolute error against the truth. The gate (Definition 2, frozen q) then has the same threshold and the same values of U
       as the real explainer (the at-least-one rule can admit slightly more wordings; the kept shares are reported), the widening (frozen
       lambda) the same values of U, and only the information in U changes: w = 0 carries none, w = 1 orders U by the true error (an oracle,
       the headroom of the budget; one deterministic test). Each setting is compared with its control (matched random removal, width-matched
       widening) by the same Wilcoxon test on per-turbine means as in the main analysis. The detection rate is the share of noise draws in
       which the explanation-aware band is better (per-turbine direction, rank-biserial < 0) with p < 0.05 (two-sided, unadjusted) and with
       p < 0.01 (the first step of a Holm adjustment over five explainers). It is conditional on the observed test turbines and years: only the
       flag is random. Its Monte Carlo error is at most 3.5 points with 200 draws. With six turbines the smallest Wilcoxon p is 0.031, so
       Kelmarsh cannot reach p < 0.01.
       The real explainers are placed on the same scales: the Spearman correlation between U and the wording error over all wordings of a
       window (pooled; the scale of widening, whose control spreads width over the window) and within each turbine-year (the scale of the gate,
       whose control is matched per turbine), each averaged over the windows or turbine-years.
H3     A target the ratings do follow: the current year's full-output share (within-year Spearman 0.41 / 0.24 / 0.22). The link is refitted
       on the development years for this target, lambda and q are re-tuned there exactly as in the main analysis, and the same controls are
       used (analyze_journal.rq2b_bands, outputs in <out>/nowcast/).
"""
import argparse, os, sys, time
import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_journal as A
from analyze_kelmarsh import fit_link
from xfmss.it2 import TERM_CENTERS

M = "kernelshap_exact"  # the budget (values of U) of the most faithful explainer
WS = (0.0, 0.25, 0.5, 0.75, 1.0)
R_GATE, R_WIDE = 200, 200  # noise draws per w (w = 1 is deterministic)
QS_POWER = (0.9, 0.7)  # the frozen q of exact Shapley values and the pre-specified q of the conference study


def frozen_settings(out):
    f = pd.read_csv(f"{out}/rq2b_frozen_settings.csv")
    inv = {v: k for k, v in A.NAME.items()}
    return {inv[r["explainer"]]: (float(r["lambda (development)"]), float(r["audit percentile q (development)"])) for _, r in f.iterrows()}


def wording_err(B, k):
    """absolute error of each wording's own point forecast (its expected health through the frozen link) against the truth"""
    i = B.info[k]
    e = np.array([p @ TERM_CENTERS for p in i["P"]])
    return np.abs(A.full(B.par, e) - i["y"])


def flat(keys, d):
    return np.concatenate([d[k] for k in keys])


def unflat(keys, d, v):
    out, j = {}, 0
    for k in keys:
        out[k] = v[j:j + len(d[k])]
        j += len(d[k])
    return out


def within_rho(B, windows, U, err):
    """mean over windows of the Spearman correlation between U and the wording error, over all wordings of the window (pooled scale)"""
    v = [A.rho(flat(B.windows[s], U), flat(B.windows[s], err)) for s in windows]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if v else np.nan


def turbine_rho(B, windows, U, err):
    """mean over turbine-years of the Spearman correlation between U and the wording error over the turbine-year's wordings (within-turbine
    scale; turbine-years whose U or error does not vary are left out)"""
    v = [A.rho(U[k], err[k]) for s in windows for k in B.windows[s]]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if v else np.nan


def synthetic_U(B, windows, err, w, rng):
    """the real exact-Shapley U values of each window, re-ordered by w * rank(error) + (1 - w) * rank(noise)"""
    U = {}
    for s in windows:
        keys = B.windows[s]
        e = flat(keys, err)
        real = np.sort(flat(keys, B.U[M]))
        score = w * rankdata(e) + (1 - w) * rankdata(rng.random(len(e)))
        v = np.empty(len(e))
        v[np.argsort(score, kind="stable")] = real  # the largest U to the largest score
        U.update(unflat(keys, {k: err[k] for k in keys}, v))
    return U


def compare(rec, use, ctrl):
    """per subset: mean difference, relative to the control, interval over turbines, Wilcoxon p on per-turbine means"""
    w = rec[rec.est.isin([use, ctrl])].pivot_table(index=["system", "wt", "unit", "farm", "subset"], columns="est", values="score").dropna().reset_index()
    out = {}
    for sub, g in w.groupby("subset"):
        d = g[use] - g[ctrl]
        p, rb, nt = A.paired_units(d, g.unit)
        out[sub] = {"difference": float(d.mean()), "relative": float(d.mean() / g[ctrl].mean()), "p": p, "rank-biserial": rb, "turbines tested": nt,
                    "d": d, "unit": g.unit, "farm": g.farm, "control": float(g[ctrl].mean())}
    return out


def power(B, cfg, test, md, out):
    rng = np.random.default_rng(11)
    err = {k: wording_err(B, k) for s in test for k in B.windows[s]}
    real = []
    for m in A.EXPLAINERS:
        for sub in A.TESTS:
            ws = [s for s in test if B.info[B.windows[s][0]]["subset"] == sub]
            kept = pd.DataFrame(B.screen(ws, m, cfg[m][1], point=False))
            real.append({"subset": sub, "explainer": A.NAME[m], "Spearman of U with the wording error": within_rho(B, ws, B.U[m], err),
                         "Spearman within turbine-years": turbine_rho(B, ws, B.U[m], err),
                         "kept by its gate": kept[kept.est == "it2_screen"].kept.mean()})
    real = pd.DataFrame(real)
    real.to_csv(f"{out}/headroom_real_flags.csv", index=False)

    lam = cfg[M][0]
    uses = [("gate", q) for q in QS_POWER] + [("widening", lam)]
    rows, head = [], []
    for use, par in uses:
        for w in WS:
            reps = 1 if w == 1.0 else (R_GATE if use == "gate" else R_WIDE)
            t0 = time.time()
            per = []
            for r in range(reps):
                B.U["synthetic"] = synthetic_U(B, test, err, w, rng)
                if use == "gate":
                    rec = pd.DataFrame(B.screen(test, "synthetic", par, point=False))
                    c = compare(rec, "it2_screen", "it2_screen_rand")
                    kept = rec[rec.est == "it2_screen"].groupby("subset").kept.mean()
                else:
                    B.cmatch = {k: v for k, v in B.cmatch.items() if k[1] != "synthetic"}  # the matched constant depends on the draw
                    rec = pd.DataFrame(B.xai(test, "synthetic", par, point=False))
                    c = compare(rec, "it2_xai", "it2_const")
                for sub, v in c.items():
                    ws = [s for s in test if B.info[B.windows[s][0]]["subset"] == sub]
                    better = bool(np.isfinite(v["p"]) and v["rank-biserial"] < 0)
                    per.append({"subset": sub, "rep": r, "rho": within_rho(B, ws, B.U["synthetic"], err),
                                "rho_t": turbine_rho(B, ws, B.U["synthetic"], err), **{k: v[k] for k in ("difference", "relative", "p")},
                                "kept": float(kept[sub]) if use == "gate" else np.nan,
                                "det05": better and v["p"] < 0.05, "det01": better and v["p"] < 0.01})
                    if w == 1.0:  # the oracle: headroom of this budget, with its interval and test
                        lo, hi = A.boot_mean(v["d"], v["unit"], v["farm"])
                        head.append({"subset": sub, "use": use, "setting": par, "kept": float(kept[sub]) if use == "gate" else np.nan,
                                     "difference": v["difference"], "relative": v["relative"],
                                     "relative CI low": lo / v["control"], "relative CI high": hi / v["control"], "p": v["p"],
                                     "rank-biserial": v["rank-biserial"], "turbines tested": v["turbines tested"]})
            per = pd.DataFrame(per)
            for sub, g in per.groupby("subset"):
                rows.append({"subset": sub, "use": use, "setting": par, "w": w, "draws": reps, "Spearman of U with the wording error": g.rho.mean(),
                             "Spearman within turbine-years": g.rho_t.mean(), "kept": g.kept.mean(), "mean relative difference": g.relative.mean(),
                             "detected at p < 0.05": g.det05.mean(), "detected at p < 0.01": g.det01.mean()})
            print(f"{use} {par} w={w}: {reps} draws in {time.time() - t0:.0f} s", flush=True)
    B.U.pop("synthetic", None)
    pw, head = pd.DataFrame(rows), pd.DataFrame(head)
    pw.to_csv(f"{out}/headroom_power.csv", index=False)
    head.to_csv(f"{out}/headroom_oracle.csv", index=False)
    md += ["## H1-H2: headroom and power of the explanation-aware bands (next-year full-output share, turbine level)",
           f"Synthetic U = the real exact-Shapley values of each window re-ordered by w x rank(wording error) + (1 - w) x rank(noise); same "
           f"threshold and values of U as the real explainer. Gate at q = {QS_POWER} against matched random removal; widening at lambda = {lam:g} "
           f"against width-matched widening. {R_GATE} (gate) and {R_WIDE} (widening) noise draws per w; w = 1 is the oracle (one test). Detection = "
           "share of draws in which the explanation-aware band is better (rank-biserial < 0) with Wilcoxon p < 0.05 or < 0.01 on per-turbine "
           "means; conditional on the observed test data.", "",
           A.md_table(pw), "", "### The oracle (w = 1): headroom of the budget", A.md_table(head), "",
           "### How informative were the real explainers? Within-window Spearman correlation of U with the wording error", A.md_table(real), ""]
    return pw, head, real


def nowcast(rows, t, md, out):
    """H3: the same bands and controls for the current year's full-output share"""
    tn = t.copy()
    for s in A.STATES:
        tn[f"y_{s}"] = tn[f"now_{s}"]
    dev = tn[tn.subset == "HoT development"]
    par = fit_link(dev.E.values, dev[["y_stop", "y_der", "y_full"]].values)
    o = os.path.join(out, "nowcast")
    os.makedirs(o, exist_ok=True)
    pd.DataFrame([{"a1": par[0], "a2": par[1], "b": par[2]}]).to_csv(f"{o}/rq2b_link.csv", index=False)
    sub_md = []
    A.rq2b_bands(rows, tn, par, sub_md, o)
    open(f"{o}/summary.md", "w", encoding="utf-8").write("\n".join(["# Nowcast: the current year's full-output share", "",
                                                                   f"Link refitted on the development years: a1 {par[0]:.3f}, a2 {par[1]:.3f}, b {par[2]:.3f}", ""] + sub_md))
    tests = pd.read_csv(f"{o}/rq2b_turbine_tests.csv")
    est = pd.read_csv(f"{o}/rq2b_turbine_estimators.csv")
    md += ["## H3: a target the ratings follow (the current year's full-output share, turbine level)",
           f"Link refitted on the development years for this target: b = {par[2]:.3f}. lambda and q re-tuned on the development years "
           "(nowcast/rq2b_frozen_settings.csv).", "", A.md_table(est[est.subset.isin(A.TESTS)]), "",
           "### Explanation-aware against its control", A.md_table(tests), ""]
    return par


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--bench", default=os.path.join(A.ROOT, "data", "journal_benchmark.json"))
    ap.add_argument("--real", default=os.path.join(A.ROOT, "data", "real"))
    ap.add_argument("--out", default="analysis_journal")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows, bench, sh, fe, pc = A.load(a)
    t = A.turbine_table(rows, sh, fe, bench)
    dev = t[t.subset == "HoT development"]
    par = fit_link(dev.E.values, dev[["y_stop", "y_der", "y_full"]].values)
    link = pd.read_csv(f"{a.out}/rq2b_link.csv").iloc[0]
    assert np.allclose(par, [link.a1, link.a2, link.b], atol=1e-9), "the link differs from the main analysis"
    cfg = frozen_settings(a.out)
    B = A.Bands(rows, t, par)
    test = [s for s in B.windows if B.info[B.windows[s][0]]["subset"] in A.TESTS]
    md = ["# Headroom, power and a target the ratings follow", "", __doc__.split("\n\n", 2)[2], ""]
    power(B, cfg, test, md, a.out)
    print("H1-H2 done", flush=True)
    nowcast(rows, t, md, a.out)
    print("H3 done", flush=True)
    open(f"{a.out}/summary_headroom.md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
