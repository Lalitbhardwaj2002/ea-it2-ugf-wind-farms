"""Journal study on real data: Hill of Towie (development and test years) and Kelmarsh (external). CPU only.

    python tools/analyze_journal.py results/journal/results/journal_shard0.jsonl results/journal/results/journal_shard1.jsonl --out analysis_journal

Units are turbine-years: the report describes year t, the outcome is the turbine's operating-state shares in year t+1. Everything that is
fitted (the rating-to-state link, the statistical models on the facts, the widening factor lambda and the audit percentile q of each
explainer) is fitted on the Hill of Towie development years (outcomes 2017-2021) and then frozen for the Hill of Towie test years
(outcomes 2022-2025) and for Kelmarsh (outcomes 2018-2024). Only farm-specific reference values (fleet medians in the reports, the farm's
own earlier years for the history baselines) come from each farm.

D     data checks: the UGF against observed plant availability, persistence of the state shares, LLM output checks, what the rating follows.
RQ1   explanation quality of each explainer: faithfulness gain over a random ranking, plausibility (six relevant facts against two
      irrelevant metadata sentences, known by construction), irrelevant share U, stability across wordings, agreement, cost.
RQ2a  does U flag ratings that rank a turbine wrongly (against this year's and next year's state)?
RQ2b  forecasts of next year's full-output share and plant availability: the rating with its link against persistence, history means and
      statistical models of the same facts; IT2 bands widened by U against width-matched widening; audit-gated bands against matched
      random removal (exact expectation over all subsets of the same size at turbine level and over all combinations at plant level).
RQ2c  which turbine to overhaul first: hit rate, regret and rank correlation against the true gains.
Statistics: effect sizes with every test; intervals resample whole turbines (within each farm); p-values come from Wilcoxon signed-rank tests on
per-turbine mean differences, because a turbine's years are not independent; Holm within each family (comparisons that are identical by
construction are left out of the family); plant-years are descriptive. The bands are possibilistic, so the interval score (gamma = 0.5) is a stated width-miss loss and hit rates have no nominal level.
"""
import argparse, glob, itertools, json, math, os, sys
import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, rankdata, spearmanr, wilcoxon
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import roc_auc_score

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from analyze_kelmarsh import fit_link, fit_ordinal, holm, link_probs, ordinal_probs, paired
from xfmss import benchmark as bm, metrics as mt, ugf
from xfmss.it2 import ALPHAS, IT2, TERM_CENTERS, dist_summary, interval_score, propagate_monotone, t1_from_dist

KAPPA = math.sqrt(6)  # Lemma 1: the triangle has the standard deviation of the letter distribution
GAMMA, CUT = 0.5, 0.5
K_CUT = int(round(CUT * (len(ALPHAS) - 1)))
EXPLAINERS = ["kernelshap_exact", "kernelshap_budget", "saliency", "input_x_gradient", "attention", "self_rationale"]
NAME = {"kernelshap_exact": "Shapley, exact", "kernelshap_budget": "KernelSHAP, 32 samples", "saliency": "Saliency",
        "input_x_gradient": "Input x gradient", "attention": "Attention", "self_rationale": "Self-rationale"}
FAMILY = {"kernelshap_exact": "Shapley", "kernelshap_budget": "Shapley", "saliency": "gradient", "input_x_gradient": "gradient",
          "attention": "internals", "self_rationale": "self-explanation"}
LAMBDAS = (0.5, 1.0, 2.0, 4.0)  # widening by U, chosen per explainer on the development years
QS = (0.5, 0.6, 0.7, 0.8, 0.9)  # audit percentile, chosen per explainer on the development years
LAMBDA0, Q0 = 1.0, 0.7  # pre-specified values, kept when the development grid is flat
FLAG_Q = 0.7  # RQ2a selective error: drop the judgments above the 70th percentile of U in their window (pre-specified)
RANK_ERR = 1 / 3  # a rating ranks a turbine wrongly when its within-window percentile is off by more than a third
MC_N = 400
PLANT_POINT_DRAWS, DECISION_DRAWS = 50, 50
FACTS = ["fault_stops", "stopped_h", "derated_pct", "gear_oil_t", "gen_bear_t", "transf_t"]
FARMS = ["hill_of_towie", "kelmarsh"]
SUBSET = {"development": "HoT development", "test": "HoT test", "external": "Kelmarsh"}
ORDER = ["HoT development", "HoT test", "Kelmarsh"]
TESTS = ["HoT test", "Kelmarsh"]
STATES = ("stop", "der", "full")


# ---------------------------------------------------------------- helpers
def boot_mean(x, unit, farm, n=2000, seed=0):
    """95 % interval of a mean, resampling whole turbines within each farm (a turbine's years stay together)."""
    d = pd.DataFrame({"x": np.asarray(x, float), "u": np.asarray(unit), "f": np.asarray(farm)}).dropna(subset=["x"])
    if d.empty:
        return np.nan, np.nan
    g = d.groupby(["f", "u"]).x.agg(["sum", "count"]).reset_index()
    rng = np.random.default_rng(seed)
    s, c = np.zeros(n), np.zeros(n)
    for _, gg in g.groupby("f"):
        idx = rng.integers(0, len(gg), (n, len(gg)))
        s += gg["sum"].values[idx].sum(1)
        c += gg["count"].values[idx].sum(1)
    return tuple(np.quantile(s / c, [0.025, 0.975]))


def boot_stat(d, fn, n=1000, seed=0):
    """95 % interval of any statistic, resampling whole turbines within each farm."""
    rng = np.random.default_rng(seed)
    groups = {u: g for u, g in d.groupby("unit")}
    by_farm = {f: [u for u in groups if u.startswith(f)] for f in d.farm.unique()}
    out = []
    for _ in range(n):
        pick = [groups[u] for us in by_farm.values() for u in rng.choice(us, len(us))]
        v = fn(pd.concat(pick))
        if np.isfinite(v):
            out.append(v)
    return tuple(np.quantile(out, [0.025, 0.975])) if len(out) > n / 2 else (np.nan, np.nan)


def rho(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3 or np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0:
        return np.nan
    return float(spearmanr(x[ok], y[ok]).statistic)


def within_rho(d, a, b, by="system"):
    """mean over windows of the within-window Spearman correlation (ranking turbines of the same farm and year)"""
    v = [rho(g[a], g[b]) for _, g in d.groupby(by)]
    v = [x for x in v if np.isfinite(x)]
    return float(np.mean(v)) if v else np.nan


def paired_units(diff, unit):
    """Wilcoxon p, matched-pairs rank-biserial correlation and the number of turbines with a difference, on the per-turbine means of paired
    differences (a turbine's years are not independent). If no turbine differs the comparison is identical by construction: p is NaN and it
    leaves its Holm family. If fewer than six turbines differ the Wilcoxon test cannot be run: p = 1 (no evidence) and it stays in its family."""
    m = pd.Series(np.asarray(diff, float)).groupby(np.asarray(unit)).mean()
    m[m.abs() < 1e-12] = 0.0  # rounding noise of identical bands (e.g. a width-matched constant found by bisection) is no difference
    nz = m[m != 0].values
    if len(nz) == 0:
        return np.nan, np.nan, 0
    r = rankdata(np.abs(nz))
    rb = float((r[nz > 0].sum() - r[nz < 0].sum()) / r.sum())
    return (1.0 if len(nz) < 6 else float(wilcoxon(nz).pvalue)), rb, len(nz)


def holm_nan(ps):
    """Holm adjustment over the finite p-values only (a comparison that is identical by construction has no p-value and is not in the family)"""
    ps = np.asarray(ps, float)
    out = np.full(len(ps), np.nan)
    ok = np.isfinite(ps)
    if ok.any():
        out[ok] = holm(ps[ok])
    return out


def u_of(r, m):
    """U: share of |attribution| on the two irrelevant metadata sentences (0 when the method gave no non-zero score)"""
    d = r["methods"].get(m, {})
    if "scores" not in d:
        return np.nan
    u = mt.plausibility(d["scores"], r["kinds"])["mass_distractor"]
    return float(u) if np.isfinite(u) else 0.0


def full(par, e):
    return link_probs(par, np.asarray(e, float))[..., 2]


def degenerate(h):
    cut = [(h, h)] * len(ALPHAS)
    return IT2(list(cut), list(cut))


def avail_fn(plant):
    """P(plant output >= demand) for a parallel farm of identical turbines, by counting turbines in each state.
    Equal to ugf.availability_from_probs (checked at start), and about fifty times faster."""
    comps = plant["subsystems"][0]["components"]
    n, cap, dl = len(comps), comps[0]["cap"], comps[0]["degraded_fraction"]
    assert plant["structure"]["type"] == "parallel" and all(c["cap"] == cap and c["degraded_fraction"] == dl for c in comps)
    nf, nd = np.indices((n + 1, n + 1))
    ok = (np.round(cap * (nf + dl * nd), 6) >= plant["demand"] - 1e-9)
    ids = [c["id"] for c in comps]

    def f(probs):
        P = np.zeros((n + 1, n + 1))
        P[0, 0] = 1.0
        for cid in ids:
            s, d, u = probs[cid]
            Q = s * P
            Q[:, 1:] += d * P[:, :-1]
            Q[1:, :] += u * P[:-1, :]
            P = Q
        return float(P[ok].sum())
    return f


def md_table(df, digits=4, index=False):
    return df.round(digits).to_markdown(index=index)


# ---------------------------------------------------------------- data
def load(a):
    rows = [json.loads(l) for f in a.files for l in open(f, encoding="utf-8") if l.strip()]
    bench = {p["id"]: p for p in bm.load(a.bench)}
    for r in rows:
        p = bench[r["system"]]
        r["farm"], r["year"], r["subset"] = p["farm"], p["evidence_year"], SUBSET[p["split"]]
        r["wt"] = int("".join(ch for ch in r["comp"] if ch.isdigit()))
        r["unit"] = f"{r['farm']}:{r['wt']}"
        r["P"] = np.asarray(r["p"], float) / np.sum(r["p"])
        r["E"] = float(r["P"] @ TERM_CENTERS)
    keys = {r["key"] for r in rows}
    assert len(keys) == len(rows), "duplicate ratings"
    sh = pd.concat([pd.read_csv(f"{a.real}/journal_{f}_shares.csv").assign(farm=f) for f in FARMS], ignore_index=True)
    fe = pd.concat([pd.read_csv(f"{a.real}/journal_{f}_features.csv").assign(farm=f) for f in FARMS], ignore_index=True)
    pc = pd.concat([pd.read_csv(f"{a.real}/journal_{f}_plant.csv") for f in FARMS], ignore_index=True)
    return rows, bench, sh, fe, pc


def turbine_table(rows, sh, fe, bench):
    e = pd.DataFrame([{k: r[k] for k in ("farm", "year", "wt", "subset", "unit", "system", "comp", "E")} for r in rows])
    t = e.groupby(["farm", "year", "wt", "subset", "unit", "system", "comp"]).E.agg(E="mean", E_sd="std", n="size").reset_index()
    now = sh.rename(columns={"p_stop": "now_stop", "p_der": "now_der", "p_full": "now_full"})[["farm", "year", "wt", "now_stop", "now_der", "now_full"]]
    nxt = sh.assign(year=sh.year - 1).rename(columns={"p_stop": "y_stop", "p_der": "y_der", "p_full": "y_full"})[["farm", "year", "wt", "y_stop", "y_der", "y_full"]]
    t = t.merge(now, on=["farm", "year", "wt"]).merge(nxt, on=["farm", "year", "wt"])
    for s in STATES:  # history known when the report is written: years up to t
        t[f"own_{s}"] = [sh[(sh.farm == r.farm) & (sh.wt == r.wt) & (sh.year <= r.year)][f"p_{s}"].mean() for r in t.itertuples()]
        t[f"fleet_{s}"] = [sh[(sh.farm == r.farm) & (sh.year <= r.year)][f"p_{s}"].mean() for r in t.itertuples()]
    # the facts as within-window ranks (centred): farm-free, robust to the different counting of faults at the two farms
    f = fe.copy()
    for c in FACTS:
        g = f.groupby(["farm", "year"])[c]
        f[c + "_r"] = (g.rank() - (g.transform("count") + 1) / 2) / g.transform("count")  # centred: mean 0 in every farm-year
    t = t.merge(f[["farm", "year", "wt"] + FACTS + [c + "_r" for c in FACTS]], on=["farm", "year", "wt"], how="left")
    t[[c + "_r" for c in FACTS]] = t[[c + "_r" for c in FACTS]].fillna(0.0)
    # truth in the benchmark must be the measured next-year shares
    for r in t.itertuples():
        c = next(c for c in bench[r.system]["subsystems"][0]["components"] if c["id"] == r.comp)
        assert np.allclose(c["state_probs_true"], [r.y_stop, r.y_der, r.y_full], atol=1e-4), (r.system, r.comp)
    t["h_next"] = t.groupby("system").y_full.rank(pct=True)
    t["h_now"] = t.groupby("system").now_full.rank(pct=True)
    return t.sort_values(["farm", "year", "wt"]).reset_index(drop=True)


# ---------------------------------------------------------------- D: data checks
def data_checks(rows, t, pc, ok_file, md, out):
    pc = pc.copy()
    pc["err"] = (pc.A_obs - pc.A_ugf).abs()
    d1 = pc.groupby(["farm", "level"]).agg(years=("year", "nunique"), plant_valid_intervals=("n_intervals", "mean"), observed=("A_obs", "mean"),
                                           ugf=("A_ugf", "mean"), mae=("err", "mean"), worst=("err", "max")).reset_index()
    d1.to_csv(f"{out}/d1_ugf_check.csv", index=False)
    md += ["## D1: UGF against observed plant availability (state-coded, plant-valid intervals)", md_table(d1), ""]
    pers = []
    for farm, g in t.groupby("farm"):
        for s in STATES:
            pers.append({"farm": farm, "state": s, "turbine-years": len(g), "Spearman, pooled": rho(g[f"now_{s}"], g[f"y_{s}"]),
                         "Spearman, within year": within_rho(g, f"now_{s}", f"y_{s}"), "mean share": g[f"y_{s}"].mean()})
    pers = pd.DataFrame(pers)
    pers.to_csv(f"{out}/d2_persistence.csv", index=False)
    md += ["## D2: persistence of the state shares from one year to the next", md_table(pers, 3), ""]

    cov = np.array([r["coverage"] for r in rows])
    letters = pd.Series([r["answer"] for r in rows]).value_counts(normalize=True).sort_index().round(3).to_dict()
    prior = np.mean([np.asarray(r["p_prior"], float) / np.sum(r["p_prior"]) for r in rows], 0)
    spread = [dist_summary(r["P"]) for r in rows]
    clipped = np.mean([c - KAPPA * max(s, 1 / 12) < 0 or c + KAPPA * max(s, 1 / 12) > 1 for c, s in spread])
    e = pd.DataFrame([{"k": f"{r['system']}|{r['wt']}", "v": r["variant"], "E": r["E"]} for r in rows]).pivot(index="k", columns="v", values="E").dropna()
    fr = friedmanchisquare(*[e[c].values for c in e.columns])
    ok = json.load(open(ok_file)) if ok_file and os.path.exists(ok_file) else {"results": []}
    failed = [f"{x['method']} ({x.get('error', x['status'])[:60]})" for x in ok["results"] if x["status"] != "ok"]
    model = sorted({r["model"] for r in rows})
    lines = [f"Model {model}, prompt {sorted({r['prompt'] for r in rows})}. Ratings {len(rows)} = {len(t)} turbine-years x 3 wordings "
             f"({', '.join(f'{k} {v}' for k, v in t.groupby('subset').size().reindex(ORDER).items())} turbine-years).",
             f"Letter mass mean {cov.mean():.4f}, minimum {cov.min():.4f}. Letters chosen: {letters}. Mean E {np.mean([r['E'] for r in rows]):.3f}.",
             f"Evidence-free prior: {({k: round(float(v), 3) for k, v in zip('ABCDEFG', prior)})}, its E {prior @ TERM_CENTERS:.3f}.",
             f"Triangles clipped at 0 or 1: {clipped:.1%}. Mean spread of E across the three wordings {t.E_sd.mean():.3f}.",
             f"Wording effect: mean E by wording {e.mean().round(4).to_dict()}, Friedman chi2 {fr.statistic:.1f}, p = {fr.pvalue:.3g}, {len(e)} turbine-years.",
             f"Explainers that passed the pre-flight: {ok.get('ok', EXPLAINERS)}. Failed: {failed or 'none'}."]
    md += ["## D3: LLM output checks"] + [f"- {l}" for l in lines] + [""]

    fol = []
    for sub in ORDER + ["all"]:
        g = t if sub == "all" else t[t.subset == sub]
        row = {"subset": sub, "n": len(g)}
        for s in STATES:
            row[f"this year {s}"] = rho(g.E, g[f"now_{s}"])
        for s in STATES:
            row[f"next year {s}"] = rho(g.E, g[f"y_{s}"])
        row["this year full, within year"] = within_rho(g, "E", "now_full")
        row["next year full, within year"] = within_rho(g, "E", "y_full")
        for c in FACTS:
            row[f"fact {c}"] = rho(g.E, g[c + "_r"])
        fol.append(row)
    fol = pd.DataFrame(fol)
    fol.to_csv(f"{out}/d4_rating_follows.csv", index=False)
    md += ["## D4: what the rating follows (Spearman of the turbine-year mean E)",
           "Facts are within-year ranks (higher = more stops, more stopped hours, more derating, hotter).", md_table(fol.set_index("subset").T, 3, index=True), ""]


# ---------------------------------------------------------------- RQ1: explanations
def rq1(rows, md, out):
    rec = []
    for r in rows:
        rc, rs = np.mean([x["comp_aopc"] for x in r["random"]]), np.mean([x["suff_aopc"] for x in r["random"]])
        for m in EXPLAINERS:
            d = r["methods"].get(m, {})
            if "scores" not in d:
                continue
            pl = mt.plausibility(d["scores"], r["kinds"])
            rec.append({"key": r["key"], "system": r["system"], "wt": r["wt"], "unit": r["unit"], "farm": r["farm"], "subset": r["subset"],
                        "variant": r["variant"], "method": m, "comp": d["comp_aopc"], "suff": d["suff_aopc"], "comp_gain": d["comp_aopc"] - rc,
                        "suff_gain": rs - d["suff_aopc"], "prec_at_c": pl["prec_at_c"], "avg_prec": pl["avg_prec"], "U": u_of(r, m),
                        "named_nothing": float(not np.any(np.abs(d["scores"]) > 0)), "seconds": d["time"]})
    j = pd.DataFrame(rec)
    j.to_csv(f"{out}/rq1_judgments.csv", index=False)
    by = {}
    for r in rows:
        by.setdefault((r["system"], r["wt"]), []).append(r)
    stab = []
    for (s, w), rs in by.items():
        rs = sorted(rs, key=lambda x: x["variant"])
        for m in EXPLAINERS:
            vec = [mt.align_by_cue(x["methods"][m]["scores"], x["cue_ids"], rs[0]["cue_ids"]) for x in rs if "scores" in x["methods"].get(m, {})]
            taus = [mt.agreement(u, v)["kendall"] for u, v in itertools.combinations(vec, 2)]
            taus = [x for x in taus if np.isfinite(x)]
            stab.append({"system": s, "wt": w, "unit": rs[0]["unit"], "farm": rs[0]["farm"], "subset": rs[0]["subset"], "method": m,
                         "stability": np.mean(taus) if taus else np.nan})
    stab = pd.DataFrame(stab)

    tab = []
    for sub in ["all"] + ORDER:
        g, gs = (j, stab) if sub == "all" else (j[j.subset == sub], stab[stab.subset == sub])
        for m in EXPLAINERS:
            x, xs = g[g.method == m], gs[gs.method == m]
            lo, hi = boot_mean(x.comp_gain, x.unit, x.farm)
            tab.append({"subset": sub, "explainer": NAME[m], "family": FAMILY[m], "n": len(x), "faithfulness gain": x.comp_gain.mean(), "CI low": lo, "CI high": hi,
                        "sufficiency gain": x.suff_gain.mean(), "precision@6": x.prec_at_c.mean(), "average precision": x.avg_prec.mean(),
                        "irrelevant share U": x.U.mean(), "U sd": x.U.std(), "U above zero": float((x.U > 1e-12).mean()),
                        "stability tau": xs.stability.mean(), "seconds": x.seconds.mean(),
                        "GPU hours": x.seconds.sum() / 3600, "named nothing": x.named_nothing.mean()})
    tab = pd.DataFrame(tab)
    tab.to_csv(f"{out}/rq1_explainers.csv", index=False)
    md += ["## RQ1: explanation quality",
           "Faithfulness gain = comprehensiveness AOPC minus that of a random ranking (change in E when the top 1-3 sentences are removed); "
           "sufficiency gain = random minus own sufficiency AOPC. Precision@6 and average precision: are the six relevant facts ranked above the two "
           "irrelevant metadata sentences (chance precision@6 = 0.75)? U = share of |attribution| on the irrelevant sentences (chance 0.25). "
           "Stability = Kendall tau across the three wordings. Intervals resample whole turbines.",
           md_table(tab[tab.subset == "all"].drop(columns="subset")), "", "By subset:",
           md_table(tab[tab.subset != "all"][["subset", "explainer", "faithfulness gain", "CI low", "CI high", "average precision", "irrelevant share U", "stability tau"]]), ""]

    # tests: best explainer against each other one, per metric (turbine-year means, so the three wordings are not counted as independent)
    tests = []
    for metric, better in (("comp_gain", 1), ("avg_prec", 1), ("U", -1)):
        piv = j.groupby(["system", "wt", "unit", "farm", "method"])[metric].mean().unstack("method")[EXPLAINERS].dropna().reset_index()
        fr = friedmanchisquare(*[piv[m].values for m in EXPLAINERS])
        best = max(EXPLAINERS, key=lambda m: better * piv[m].mean())
        fam = []
        for m in EXPLAINERS:
            if m == best:
                continue
            d = better * (piv[best] - piv[m])
            lo, hi = boot_mean(d, piv.unit, piv.farm)
            p, rb, nt = paired_units(d, piv.unit)
            fam.append({"metric": metric, "best": NAME[best], "versus": NAME[m], "difference (best better > 0)": d.mean(), "CI low": lo, "CI high": hi,
                        "p": p, "rank-biserial": rb, "n turbine-years": len(d), "turbines tested": nt, "Friedman p": fr.pvalue})
        fam = pd.DataFrame(fam)
        fam["Holm p"] = holm_nan(fam.p.values)
        tests.append(fam)
    tests = pd.concat(tests)
    tests.to_csv(f"{out}/rq1_tests.csv", index=False)
    md += ["### RQ1 tests (best explainer against each other one; differences of turbine-year means; Wilcoxon on per-turbine means, Holm within each metric)",
           md_table(tests), ""]

    agree = pd.DataFrame(np.nan, index=[NAME[m] for m in EXPLAINERS], columns=[NAME[m] for m in EXPLAINERS])
    for m1, m2 in itertools.combinations_with_replacement(EXPLAINERS, 2):
        v = [mt.agreement(r["methods"][m1]["scores"], r["methods"][m2]["scores"])["kendall"] for r in rows
             if "scores" in r["methods"].get(m1, {}) and "scores" in r["methods"].get(m2, {})]
        agree.loc[NAME[m1], NAME[m2]] = agree.loc[NAME[m2], NAME[m1]] = np.nanmean(v)
    agree.to_csv(f"{out}/rq1_agreement.csv")
    md += ["### RQ1: agreement between explainers (mean Kendall tau on the same rating)", md_table(agree, 3, index=True), ""]

    # which sentences each explainer weights: mean share of |attribution| and share of ratings in which the sentence ranks first
    facts = []
    for m in EXPLAINERS:
        sh, top, n = {}, {}, 0
        for r in rows:
            d = r["methods"].get(m, {})
            a = np.abs(np.asarray(d.get("scores", []), float))
            if a.size == 0 or a.sum() <= 0:
                continue
            n += 1
            for c, v in zip(r["cue_ids"], a / a.sum()):
                sh[c] = sh.get(c, 0.0) + v
            c1 = r["cue_ids"][int(np.argmax(a))]
            top[c1] = top.get(c1, 0) + 1
        facts += [{"explainer": NAME[m], "sentence": c, "mean share": sh[c] / n, "ranked first": top.get(c, 0) / n, "ratings": n} for c in sh]
    facts = pd.DataFrame(facts)
    facts.to_csv(f"{out}/rq1_fact_shares.csv", index=False)
    md += ["### RQ1: mean share of |attribution| on each sentence", md_table(facts.pivot_table(index="sentence", columns="explainer", values="mean share"), 3, index=True), "",
           "### RQ1: share of ratings in which the sentence ranks first", md_table(facts.pivot_table(index="sentence", columns="explainer", values="ranked first"), 3, index=True), ""]
    return j, tab


# ---------------------------------------------------------------- RQ2a: flagging
def rq2a(rows, t, md, out):
    j = pd.DataFrame([{"system": r["system"], "wt": r["wt"], "unit": r["unit"], "farm": r["farm"], "subset": r["subset"], "variant": r["variant"],
                       "E": r["E"], **{m: u_of(r, m) for m in EXPLAINERS}} for r in rows])
    j["rE"] = j.groupby(["system", "variant"]).E.rank(pct=True)
    j = j.merge(t[["system", "wt", "h_now", "h_next"]], on=["system", "wt"])
    j["err_now"], j["err_next"] = (j.rE - j.h_now).abs(), (j.rE - j.h_next).abs()
    res = []
    for target in ("now", "next"):
        y = f"err_{target}"
        for sub in ["all"] + ORDER:
            g = j if sub == "all" else j[j.subset == sub]
            flag = (g[y] > RANK_ERR + 1e-9).astype(int)  # strictly more than a third; exact thirds occur often and must not depend on rounding
            for m in EXPLAINERS:
                keep = g[m] <= g.groupby("system")[m].transform(lambda x: x.quantile(FLAG_Q))
                row = {"target": "this year" if target == "now" else "next year", "subset": sub, "explainer": NAME[m], "n": len(g), "error rate": flag.mean(),
                       "AUROC": roc_auc_score(flag, g[m]) if 0 < flag.sum() < len(flag) else np.nan, "Spearman U-error": rho(g[m], g[y]),
                       "mean error, all": g[y].mean(), "mean error, kept": g.loc[keep, y].mean(), "share kept": keep.mean()}
                if sub == "all":
                    row["AUROC CI low"], row["AUROC CI high"] = boot_stat(g.assign(flag=flag), lambda d: roc_auc_score(d.flag, d[m]) if 0 < d.flag.sum() < len(d) else np.nan, n=500)
                res.append(row)
    res = pd.DataFrame(res)
    res.to_csv(f"{out}/rq2a_flagging.csv", index=False)
    md += ["## RQ2a: does U flag ratings that rank a turbine wrongly?",
           f"A rating's within-window percentile (among the same wording) against the turbine's percentile of the full-output share this year "
           f"(reading) or next year (forecast); error = absolute difference; flagged when above {RANK_ERR:.2f}. AUROC 0.5 = no information. "
           f"'kept' = judgments at or below the {FLAG_Q:.0%} percentile of U in their window.",
           md_table(res[res.subset == "all"].drop(columns="subset")), "", "By subset (AUROC):",
           md_table(res[res.subset != "all"].pivot_table(index=["target", "explainer"], columns="subset", values="AUROC")[ORDER].reset_index()), ""]


# ---------------------------------------------------------------- RQ2b: point forecasts
def fact_models(t):
    X = [c + "_r" for c in FACTS]
    Y = ["y_stop", "y_der", "y_full"]
    dev = t[t.subset == "HoT development"]
    err = {}
    for lam in (0.1, 1.0, 10.0, 100.0):  # ridge penalty by leave-one-year-out on the development years
        e = []
        for y in sorted(dev.year.unique()):
            tr, va = dev[dev.year != y], dev[dev.year == y]
            e += list(np.abs(ordinal_probs(fit_ordinal(tr[X].values, tr[Y].values, lam), va[X].values)[:, 2] - va.y_full.values))
        err[lam] = float(np.mean(e))
    lam = min(err, key=err.get)
    par = fit_ordinal(dev[X].values, dev[Y].values, lam)
    q = ordinal_probs(par, t[X].values)
    t["ord_stop"], t["ord_der"], t["ord_full"] = q[:, 0], q[:, 1], q[:, 2]
    gb = {c: HistGradientBoostingRegressor(max_depth=2, max_iter=100, learning_rate=0.05, min_samples_leaf=10, random_state=0).fit(dev[X].values, dev[f"y_{c}"].values)
          for c in ("stop", "full")}
    t["gbm_stop"] = np.clip(gb["stop"].predict(t[X].values), 0, 1)
    t["gbm_full"] = np.minimum(np.clip(gb["full"].predict(t[X].values), 0, 1), 1 - t.gbm_stop)
    t["gbm_der"] = 1 - t.gbm_stop - t.gbm_full
    return lam, par


PRED = [("LLM rating + link", "llm"), ("Persistence", "now"), ("Own mean to date", "own"), ("Fleet mean to date", "fleet"),
        ("Ordinal logit on the facts", "ord"), ("Gradient boosting on the facts", "gbm")]


def rq2b_point(t, md, out):
    dev = t[t.subset == "HoT development"]
    par = fit_link(dev.E.values, dev[["y_stop", "y_der", "y_full"]].values)
    q = link_probs(par, t.E.values)
    t["llm_stop"], t["llm_der"], t["llm_full"] = q[:, 0], q[:, 1], q[:, 2]
    rng = np.random.default_rng(0)
    units = dev.unit.unique()
    bs = []
    for _ in range(300):  # slope interval, resampling whole development turbines
        d = pd.concat([dev[dev.unit == u] for u in rng.choice(units, len(units))])
        bs.append(fit_link(d.E.values, d[["y_stop", "y_der", "y_full"]].values)[2])
    lam, opar = fact_models(t)
    long_stop = float(dev.y_stop.quantile(0.9))
    link = pd.DataFrame([{"a1": par[0], "a2": par[1], "b": par[2], "b CI low": np.quantile(bs, 0.025), "b CI high": np.quantile(bs, 0.975),
                          "b at zero in bootstrap": float(np.mean(np.array(bs) < 1e-6)), "fact model ridge penalty": lam, "rare long stop threshold": long_stop}])
    link.to_csv(f"{out}/rq2b_link.csv", index=False)

    res, pairs = [], []
    for sub in ORDER:
        d = t[t.subset == sub]
        ev = (d.y_stop > long_stop).astype(int)
        for name, k in PRED:
            err = (d[f"{k}_full"] - d.y_full).abs()
            lo, hi = boot_mean(err, d.unit, d.farm)
            res.append({"subset": sub, "predictor": name, "MAE full share": err.mean(), "CI low": lo, "CI high": hi,
                        "MAE stopped share": (d[f"{k}_stop"] - d.y_stop).abs().mean(), "MAE derated share": (d[f"{k}_der"] - d.y_der).abs().mean(),
                        "Spearman full, within year": within_rho(d, f"{k}_full", "y_full"), "Spearman stopped, within year": within_rho(d, f"{k}_stop", "y_stop"),
                        "Spearman derated, within year": within_rho(d, f"{k}_der", "y_der"),
                        "skill vs fleet mean": 1 - err.mean() / (d.fleet_full - d.y_full).abs().mean(),
                        "AUC rare long stop": roc_auc_score(ev, d[f"{k}_stop"]) if 0 < ev.sum() < len(ev) and d[f"{k}_stop"].nunique() > 1 else np.nan,
                        "rare long stops": int(ev.sum()), "n": len(d)})
        if sub in TESTS:
            fam = []
            for name, k in PRED[1:]:
                x = (d.llm_full - d.y_full).abs() - (d[f"{k}_full"] - d.y_full).abs()
                lo, hi = boot_mean(x, d.unit, d.farm)
                p, rb, nt = paired_units(x, d.unit)
                fam.append({"subset": sub, "comparison": f"LLM minus {name.lower()}", "difference": x.mean(), "CI low": lo, "CI high": hi,
                            "relative": x.mean() / (d[f"{k}_full"] - d.y_full).abs().mean(), "p": p, "rank-biserial": rb, "turbines tested": nt})
            fam = pd.DataFrame(fam)
            fam["Holm p"] = holm_nan(fam.p.values)
            pairs.append(fam)
    res, pairs = pd.DataFrame(res), pd.concat(pairs)
    res.to_csv(f"{out}/rq2b_point.csv", index=False)
    pairs.to_csv(f"{out}/rq2b_point_pairs.csv", index=False)
    md += ["## RQ2b: point forecasts of next year's state shares",
           f"Link fitted on the {len(dev)} development turbine-years and frozen: a1 {par[0]:.3f}, a2 {par[1]:.3f}, b {par[2]:.3f} "
           f"(95 % turbine bootstrap {np.quantile(bs, 0.025):.3f} to {np.quantile(bs, 0.975):.3f}; b at zero in {np.mean(np.array(bs) < 1e-6):.0%} of resamples). "
           f"Fact models fitted on the same years (ridge penalty {lam} by leave-one-year-out). Rare long stop = next-year stopped share above "
           f"{long_stop:.4f} (90th percentile of the development years). Development rows are in-sample.",
           md_table(res), "", "### LLM minus each baseline, absolute error of the full-output share (negative = LLM better; Wilcoxon on per-turbine means; "
           "Holm within subset)", md_table(pairs), ""]
    return par


# ---------------------------------------------------------------- RQ2b: IT2 bands with controls
class Bands:
    def __init__(self, rows, t, par):
        self.par = par
        self.info, self.U = {}, {m: {} for m in EXPLAINERS}
        by = {}
        for r in rows:
            by.setdefault((r["system"], r["wt"]), []).append(r)
        tt = t.set_index(["system", "wt"])
        for k, rs in by.items():
            rs = sorted(rs, key=lambda x: x["variant"])
            row = tt.loc[k]
            self.info[k] = {"P": [x["P"] for x in rs], "E": float(np.mean([x["E"] for x in rs])), "y": float(row.y_full), "unit": row.unit, "farm": row.farm,
                            "subset": row.subset, "cid": row.comp}
            for m in EXPLAINERS:
                self.U[m][k] = np.nan_to_num(np.array([u_of(x, m) for x in rs], float))
        self.windows = {}
        for k in sorted(self.info):
            self.windows.setdefault(k[0], []).append(k)
        self._plain, self._cent, self.cmatch = {}, {}, {}
        self.k_cut = K_CUT

    def plain(self, k, idx):
        if (k, idx) not in self._plain:
            self._plain[(k, idx)] = IT2.from_t1_list([t1_from_dist(self.info[k]["P"][i], kappa=KAPPA) for i in idx])
        return self._plain[(k, idx)]

    def centroid(self, k, idx):
        if (k, idx) not in self._cent:
            self._cent[(k, idx)] = self.plain(k, idx).defuzz()
        return self._cent[(k, idx)]

    def widened(self, k, us, lam):
        return IT2.from_t1_list([t1_from_dist(p, U=u, lam=lam, kappa=KAPPA) for p, u in zip(self.info[k]["P"], us)])

    def gate(self, keys, m, q):
        """Definition 2: admit a wording if its U is at or below the q-th percentile of U in its window; at least one per turbine"""
        thr = np.quantile(np.concatenate([self.U[m][k] for k in keys]), q)
        return {k: tuple(j for j, u in enumerate(self.U[m][k]) if u <= thr) or (int(np.argmin(self.U[m][k])),) for k in keys}

    def rec(self, k, fz, point=True, cent=None):
        lo, hi = fz.umf[self.k_cut]
        ql, qh = float(full(self.par, lo)), float(full(self.par, hi))
        y = self.info[k]["y"]
        out = {"score": interval_score(ql, qh, y, alpha=GAMMA), "width": qh - ql, "covered": float(ql - 1e-12 <= y <= qh + 1e-12)}
        if point:
            out["abs_err"] = abs(float(full(self.par, fz.defuzz() if cent is None else cent)) - y)
        return out

    def rand_rec(self, k, n_keep, point=True):
        """expected record under random removal: exact mean over all subsets of the same size"""
        subs = list(itertools.combinations(range(len(self.info[k]["P"])), n_keep))
        recs = [self.rec(k, self.plain(k, s), point, self.centroid(k, s) if point else None) for s in subs]
        return {c: float(np.mean([r[c] for r in recs])) for c in recs[0]}

    def base(self, k):
        i = self.info[k]
        return {"system": k[0], "wt": k[1], "unit": i["unit"], "farm": i["farm"], "subset": i["subset"]}

    def baselines(self, systems, rng):
        out = []
        for s in systems:
            for k in self.windows[s]:
                i = self.info[k]
                n = len(i["P"])
                out.append({**self.base(k), "est": "crisp", "explainer": "", **self.rec(k, degenerate(i["E"]))})
                out.append({**self.base(k), "est": "t1", "explainer": "", **self.rec(k, IT2.from_t1_list([t1_from_dist(np.mean(i["P"], 0), kappa=KAPPA)]))})
                out.append({**self.base(k), "est": "it2_plain", "explainer": "", **self.rec(k, self.plain(k, tuple(range(n))), cent=self.centroid(k, tuple(range(n))))})
                e = mc_E(i["P"], rng)
                ql, qh = np.quantile(full(self.par, e), [GAMMA / 2, 1 - GAMMA / 2])
                out.append({**self.base(k), "est": "prob_mc", "explainer": "", "score": interval_score(ql, qh, i["y"], alpha=GAMMA), "width": qh - ql,
                            "covered": float(ql <= i["y"] <= qh), "abs_err": abs(float(full(self.par, e).mean()) - i["y"])})
        return out

    def matched_const(self, s, m, lam, target):
        """the one irrelevant share that, given to every wording of window s, gives the same mean band width as widening each wording by its own U
        (the upper membership function is an envelope, so the mean U would give narrower bands than unequal widening)"""
        key = (s, m, lam, self.k_cut)
        if key not in self.cmatch:
            keys = self.windows[s]
            width = lambda c: float(np.mean([self.rec(k, self.widened(k, [c] * len(self.U[m][k]), lam), point=False)["width"] for k in keys]))
            lo, hi = 0.0, 1.0
            while width(hi) < target and hi < 1e3:
                hi *= 2
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if width(mid) < target else (lo, mid)
            self.cmatch[key] = (lo + hi) / 2
        return self.cmatch[key]

    def xai(self, systems, m, lam, point=True):
        out = []
        for s in systems:
            keys = self.windows[s]
            own = [{**self.base(k), "est": "it2_xai", "explainer": m, "param": lam, **self.rec(k, self.widened(k, self.U[m][k], lam), point)} for k in keys]
            c = self.matched_const(s, m, lam, float(np.mean([r["width"] for r in own])))
            out += own + [{**self.base(k), "est": "it2_const", "explainer": m, "param": lam, "matched U": c,
                           **self.rec(k, self.widened(k, [c] * len(self.U[m][k]), lam), point)} for k in keys]
        return out

    def screen(self, systems, m, q, point=True):
        out = []
        for s in systems:
            keys = self.windows[s]
            kept = self.gate(keys, m, q)
            for k in keys:
                n = len(self.info[k]["P"])
                out.append({**self.base(k), "est": "it2_screen", "explainer": m, "param": q, "kept": len(kept[k]) / n,
                            **self.rec(k, self.plain(k, kept[k]), point, self.centroid(k, kept[k]) if point else None)})
                out.append({**self.base(k), "est": "it2_screen_rand", "explainer": m, "param": q, "kept": len(kept[k]) / n, **self.rand_rec(k, len(kept[k]), point)})
        return out


def mc_E(P, rng, n=MC_N):
    P = np.asarray(P)
    v = rng.integers(len(P), size=n)
    t = np.minimum((rng.random(n)[:, None] > P[v].cumsum(1)).sum(1), len(TERM_CENTERS) - 1)
    return np.clip(TERM_CENTERS[t] + rng.uniform(-1 / 12, 1 / 12, n), 0, 1)


def control_tests(res, comparisons, subsets):
    fam_all = []
    for sub in subsets:
        for use, ctrl in comparisons:
            fam = []
            for m in EXPLAINERS:
                w = res[(res.subset == sub) & (res.explainer == m) & res.est.isin([use, ctrl])].pivot_table(index=["system", "wt", "unit", "farm"], columns="est", values="score").dropna().reset_index()
                if w.empty:
                    continue
                d = w[use] - w[ctrl]
                lo, hi = boot_mean(d, w.unit, w.farm)
                p, rb, nt = paired_units(d, w.unit)
                fam.append({"subset": sub, "comparison": f"{use} minus {ctrl}", "explainer": NAME[m], "difference": d.mean(), "relative": d.mean() / w[ctrl].mean(),
                            "CI low": lo, "CI high": hi, "relative CI low": lo / w[ctrl].mean(), "relative CI high": hi / w[ctrl].mean(), "p": p, "rank-biserial": rb,
                            "n": len(d), "turbines tested": nt, "units differing": int((d.abs() > 1e-12).sum())})
            fam = pd.DataFrame(fam)
            fam["Holm p"] = holm_nan(fam.p.values)
            fam_all.append(fam)
    return pd.concat(fam_all)


def rq2b_bands(rows, t, par, md, out):
    B = Bands(rows, t, par)
    rng = np.random.default_rng(0)
    dev = [s for s in B.windows if B.info[B.windows[s][0]]["subset"] == "HoT development"]
    test = [s for s in B.windows if s not in dev]
    # tuning on the development years only
    grid, cfg = [], {}
    for m in EXPLAINERS:
        gx = {lam: pd.DataFrame(B.xai(dev, m, lam, point=False)) for lam in LAMBDAS}
        gs = {q: pd.DataFrame(B.screen(dev, m, q, point=False)) for q in QS}
        for lam, g in gx.items():
            grid.append({"explainer": NAME[m], "parameter": "lambda", "value": lam, "own": g[g.est == "it2_xai"].score.mean(), "control": g[g.est == "it2_const"].score.mean()})
        for q, g in gs.items():
            grid.append({"explainer": NAME[m], "parameter": "q", "value": q, "own": g[g.est == "it2_screen"].score.mean(), "control": g[g.est == "it2_screen_rand"].score.mean(),
                         "kept": g[g.est == "it2_screen"].kept.mean()})
        # tuned on the hypothesis (explanation-aware minus its control), so that the frozen setting is the one that gave the explanations their best
        # chance on the development years; tuning on the own score alone would only reward width. A grid with no difference anywhere (U never
        # varies, e.g. a rationale that never names an irrelevant sentence) keeps the pre-specified values.
        sx = {l: gx[l][gx[l].est == "it2_xai"].score.mean() - gx[l][gx[l].est == "it2_const"].score.mean() for l in LAMBDAS}
        sq = {q: gs[q][gs[q].est == "it2_screen"].score.mean() - gs[q][gs[q].est == "it2_screen_rand"].score.mean() for q in QS}
        cfg[m] = (LAMBDA0 if max(abs(v) for v in sx.values()) < 1e-12 else min(sx, key=sx.get), Q0 if max(abs(v) for v in sq.values()) < 1e-12 else min(sq, key=sq.get))
    grid = pd.DataFrame(grid)
    grid.to_csv(f"{out}/rq2b_tuning_development.csv", index=False)

    res = B.baselines(list(B.windows), rng)
    for m in EXPLAINERS:
        res += B.xai(list(B.windows), m, cfg[m][0]) + B.screen(list(B.windows), m, cfg[m][1])
    res = pd.DataFrame(res)
    res.to_csv(f"{out}/rq2b_turbines_long.csv", index=False)
    summ = res.groupby(["subset", "est", "explainer"]).agg(score=("score", "mean"), width=("width", "mean"), hit_rate=("covered", "mean"),
                                                         abs_err=("abs_err", "mean"), kept=("kept", "mean"), n=("score", "size")).reset_index()
    summ["explainer"] = summ.explainer.map(lambda m: NAME.get(m, ""))
    summ.to_csv(f"{out}/rq2b_turbine_estimators.csv", index=False)
    tests = control_tests(res, [("it2_xai", "it2_const"), ("it2_screen", "it2_screen_rand")], TESTS)
    tests.to_csv(f"{out}/rq2b_turbine_tests.csv", index=False)

    # sensitivity on the test subsets: the whole grid, own minus control
    sens = []
    for m in EXPLAINERS:
        for lam in LAMBDAS:
            g = pd.DataFrame(B.xai(test, m, lam, point=False))
            for sub, gg in g.groupby("subset"):
                sens.append({"subset": sub, "explainer": NAME[m], "parameter": "lambda", "value": lam, "own": gg[gg.est == "it2_xai"].score.mean(),
                             "control": gg[gg.est == "it2_const"].score.mean()})
        for q in QS:
            g = pd.DataFrame(B.screen(test, m, q, point=False))
            for sub, gg in g.groupby("subset"):
                sens.append({"subset": sub, "explainer": NAME[m], "parameter": "q", "value": q, "own": gg[gg.est == "it2_screen"].score.mean(),
                             "control": gg[gg.est == "it2_screen_rand"].score.mean(), "kept": gg[gg.est == "it2_screen"].kept.mean()})
    sens = pd.DataFrame(sens)
    sens["own minus control"] = sens.own - sens.control
    sens.to_csv(f"{out}/rq2b_sensitivity_test.csv", index=False)
    alpha = []
    for cut in (0.25, 0.75):
        B.k_cut = int(round(cut * (len(ALPHAS) - 1)))
        for m in EXPLAINERS:
            for g in (pd.DataFrame(B.xai(test, m, cfg[m][0], point=False)), pd.DataFrame(B.screen(test, m, cfg[m][1], point=False))):
                for (sub, est), gg in g.groupby(["subset", "est"]):
                    alpha.append({"alpha": cut, "subset": sub, "explainer": NAME[m], "est": est, "score": gg.score.mean()})
    B.k_cut = K_CUT
    alpha = pd.DataFrame(alpha).pivot_table(index=["alpha", "subset", "explainer"], columns="est", values="score").reset_index()
    alpha["widening minus control"] = alpha.it2_xai - alpha.it2_const
    alpha["gate minus random"] = alpha.it2_screen - alpha.it2_screen_rand
    alpha["widening, relative"] = alpha["widening minus control"] / alpha.it2_const
    alpha["gate, relative"] = alpha["gate minus random"] / alpha.it2_screen_rand
    alpha.to_csv(f"{out}/rq2b_alpha_sensitivity.csv", index=False)

    # which wordings the gates admit
    adm = []
    for m in EXPLAINERS:
        for s in B.windows:
            kept = B.gate(B.windows[s], m, cfg[m][1])
            for k in B.windows[s]:
                for v in range(len(B.info[k]["P"])):
                    adm.append({"explainer": NAME[m], "wording": v, "admitted": float(v in kept[k]), "U": B.U[m][k][v]})
    adm = pd.DataFrame(adm).groupby(["explainer", "wording"]).agg(admitted=("admitted", "mean"), mean_U=("U", "mean")).reset_index()
    adm.to_csv(f"{out}/rq2b_gate_by_wording.csv", index=False)

    cfg_t = pd.DataFrame([{"explainer": NAME[m], "lambda (development)": cfg[m][0], "audit percentile q (development)": cfg[m][1]} for m in EXPLAINERS])
    cfg_t.to_csv(f"{out}/rq2b_frozen_settings.csv", index=False)
    show = summ[summ.subset.isin(TESTS)].pivot_table(index=["est", "explainer"], columns="subset", values=["score", "width", "hit_rate", "abs_err"]).round(4)
    md += ["## RQ2b: IT2 bands for next year's full-output share (turbine level)",
           f"Band = alpha-cut at {CUT} of the rating's IT2 number through the frozen link; interval score with gamma = {GAMMA} (lower is better). "
           "it2_xai widens each wording's triangle by lambda x U; it2_const gives every wording of the window one U, chosen so that the mean band width "
           "equals that of it2_xai (same width, no per-judgment information); it2_screen keeps the wordings at or below the q-th percentile of U in the window (Definition 2); it2_screen_rand keeps the same "
           "number per turbine at random (exact expectation over all subsets). lambda and q were chosen per explainer on the development years, as the "
           "values at which the explanation-aware band most improved on its control:",
           md_table(cfg_t), "", show.to_markdown(), "",
           "### Explanation-aware against its control (turbine level; negative = explanations help; intervals by turbine; Holm within each subset and comparison)",
           md_table(tests), "",
           "### Sensitivity to the alpha-cut of the band (test subsets, frozen lambda and q)",
           md_table(alpha[["alpha", "subset", "explainer", "widening minus control", "gate minus random", "widening, relative", "gate, relative"]]), "",
           "### Sensitivity on the test subsets (mean interval score, own minus control, at every lambda and q)",
           md_table(sens.pivot_table(index=["parameter", "value"], columns=["subset", "explainer"], values="own minus control"), 4, index=True), "",
           "### Share of each wording admitted by the gate (all years)", md_table(adm.pivot_table(index="explainer", columns="wording", values="admitted"), 3, index=True), ""]
    return B, cfg, res


def rq2b_plant(B, cfg, bench, pc, md, out):
    rng = np.random.default_rng(1)
    recs = []
    for s, keys in B.windows.items():
        plant = bench[s]
        A = avail_fn(plant)
        cid = {k[1]: B.info[k]["cid"] for k in keys}
        f = lambda h: A({cid[w]: link_probs(B.par, np.array(v)) for w, v in h.items()})
        A_obs, A_true = plant["A_obs"], plant["A_true"]
        sub = B.info[keys[0]]["subset"]

        def score(lo, hi):
            return {"score": interval_score(lo, hi, A_obs, alpha=GAMMA), "score_vs_ugf_truth": interval_score(lo, hi, A_true, alpha=GAMMA), "width": hi - lo,
                    "covered": float(lo - 1e-12 <= A_obs <= hi + 1e-12)}

        def full_rec(est, m, fz):
            o = propagate_monotone({k[1]: fz[k] for k in keys}, f)
            lo, hi = o.umf[K_CUT]
            hat = o.defuzz()
            return {"system": s, "subset": sub, "est": est, "explainer": m, "A_obs": A_obs, "A_true": A_true, "A_hat": hat, "lo": lo, "hi": hi, "abs_err": abs(hat - A_obs), **score(lo, hi)}

        n = {k: len(B.info[k]["P"]) for k in keys}
        p9 = pc[(pc.farm == plant["farm"]) & np.isclose(pc.level, 0.9)].set_index("year").A_obs
        t0 = plant["evidence_year"]
        assert abs(p9.loc[t0 + 1] - A_obs) < 1e-9
        for est, a in (("persistence", float(p9.loc[t0])), ("history mean", float(p9[p9.index <= t0].mean()))):  # point forecasts, zero width
            recs.append({"system": s, "subset": sub, "est": est, "explainer": "", "A_obs": A_obs, "A_true": A_true, "A_hat": a, "lo": a, "hi": a,
                         "abs_err": abs(a - A_obs), **score(a, a)})
        recs.append(full_rec("crisp", "", {k: degenerate(B.info[k]["E"]) for k in keys}))
        recs.append(full_rec("t1", "", {k: IT2.from_t1_list([t1_from_dist(np.mean(B.info[k]["P"], 0), kappa=KAPPA)]) for k in keys}))
        recs.append(full_rec("it2_plain", "", {k: B.plain(k, tuple(range(n[k]))) for k in keys}))
        draws = np.array([A({cid[k[1]]: link_probs(B.par, np.array(e)) for k, e in zip(keys, col)}) for col in np.array([mc_E(B.info[k]["P"], rng) for k in keys]).T])
        lo, hi = np.quantile(draws, [GAMMA / 2, 1 - GAMMA / 2])
        recs.append({"system": s, "subset": sub, "est": "prob_mc", "explainer": "", "A_obs": A_obs, "A_true": A_true, "A_hat": draws.mean(), "lo": lo, "hi": hi,
                     "abs_err": abs(draws.mean() - A_obs), **score(lo, hi)})
        for m in EXPLAINERS:
            lam, q = cfg[m]
            band = lambda fz: (f({k[1]: fz[k].umf[K_CUT][0] for k in keys}), f({k[1]: fz[k].umf[K_CUT][1] for k in keys}))
            own = {k: B.widened(k, B.U[m][k], lam) for k in keys}
            const = lambda c: {k: B.widened(k, [c] * n[k], lam) for k in keys}
            width = lambda c: (lambda b: b[1] - b[0])(band(const(c)))
            target = (lambda b: b[1] - b[0])(band(own))
            a_, b_ = 0.0, 1.0  # the plant band width cannot fall as the common share grows (Theorem 1), so bisection finds the match
            while width(b_) < target and b_ < 1e3:
                b_ *= 2
            for _ in range(40):
                mid = (a_ + b_) / 2
                a_, b_ = (mid, b_) if width(mid) < target else (a_, mid)
            recs.append(full_rec("it2_xai", m, own))
            recs.append({**full_rec("it2_const", m, const((a_ + b_) / 2)), "matched U": (a_ + b_) / 2})
            kept = B.gate(keys, m, q)
            recs.append(full_rec("it2_screen", m, {k: B.plain(k, kept[k]) for k in keys}))
            choices = [list(itertools.combinations(range(n[k]), len(kept[k]))) for k in keys]
            n_comb = int(np.prod([len(c) for c in choices]))
            combos = (list(itertools.product(*choices)) if n_comb <= 20000 else  # exact; a random sample only if the number explodes
                      [tuple(ch[rng.integers(len(ch))] for ch in choices) for _ in range(2000)])
            dr = []
            for combo in combos:
                fz = {k: B.plain(k, sel) for k, sel in zip(keys, combo)}
                dr.append(score(*band(fz)))
            pick = combos if len(combos) <= PLANT_POINT_DRAWS else [combos[i] for i in rng.choice(len(combos), PLANT_POINT_DRAWS, replace=False)]
            pts = [propagate_monotone({k[1]: B.plain(k, sel) for k, sel in zip(keys, combo)}, f).defuzz() for combo in pick]
            mean = {c: float(np.mean([x[c] for x in dr])) for c in dr[0]}
            recs.append({"system": s, "subset": sub, "est": "it2_screen_rand", "explainer": m, "A_obs": A_obs, "A_true": A_true, "A_hat": float(np.mean(pts)),
                         "abs_err": float(np.mean([abs(p - A_obs) for p in pts])), "combinations": len(combos), **mean})
        print("plant", s, "done", flush=True)
    pr = pd.DataFrame(recs)
    pr.to_csv(f"{out}/rq2b_plant_long.csv", index=False)
    summ = pr.groupby(["subset", "est", "explainer"]).agg(score=("score", "mean"), score_vs_ugf_truth=("score_vs_ugf_truth", "mean"), abs_err=("abs_err", "mean"),
                                                        width=("width", "mean"), hit_rate=("covered", "mean"), n=("score", "size")).reset_index()
    summ["explainer"] = summ.explainer.map(lambda m: NAME.get(m, ""))
    summ.to_csv(f"{out}/rq2b_plant_summary.csv", index=False)
    diff = []
    for sub in ORDER:
        for use, ctrl in (("it2_xai", "it2_const"), ("it2_screen", "it2_screen_rand")):
            for m in EXPLAINERS:
                w = pr[(pr.subset == sub) & (pr.explainer == m)].pivot_table(index="system", columns="est", values="score")
                d = (w[use] - w[ctrl]).values
                diff.append({"subset": sub, "comparison": f"{use} minus {ctrl}", "explainer": NAME[m], "mean difference": d.mean(), "plant-years better": int((d < -1e-12).sum()),
                             "plant-years worse": int((d > 1e-12).sum()), "n": len(d)})
    diff = pd.DataFrame(diff)
    diff.to_csv(f"{out}/rq2b_plant_differences.csv", index=False)
    md += [f"## RQ2b: plant availability next year at a demand of {0.9:.0%} of the expected plant output (descriptive: {pr.system.nunique()} plant-years)",
           "Truth = observed plant availability on plant-valid intervals; score_vs_ugf_truth uses the UGF of the measured shares instead. The "
           "width-matched control is matched on the plant band width; random removal is the exact mean over all combinations (point estimate from "
           f"all of them or {PLANT_POINT_DRAWS} random ones).",
           summ.pivot_table(index=["est", "explainer"], columns="subset", values=["score", "abs_err", "width", "hit_rate"]).round(4).to_markdown(), "",
           "### Explanation-aware minus control at plant level (descriptive)", md_table(diff.pivot_table(index=["comparison", "explainer"], columns="subset", values="mean difference")[ORDER].reset_index()), ""]


# ---------------------------------------------------------------- RQ2c: which turbine first
def rq2c(B, cfg, t, bench, md, out):
    rng = np.random.default_rng(2)
    tt = t.set_index(["system", "wt"])
    recs = []
    for s, keys in B.windows.items():
        plant = bench[s]
        A = avail_fn(plant)
        g_true = plant["gain_true"]
        best_true = max(g_true, key=g_true.get)
        cid = {k: B.info[k]["cid"] for k in keys}
        sub = B.info[keys[0]]["subset"]

        def judge(probs):
            base = A(probs)
            best = max(probs.values(), key=lambda q: (q[2], -q[0]))
            est = {c: A({**probs, c: best}) - base for c in probs}
            if np.ptp(list(est.values())) < 1e-12:  # nothing to rank: a random choice
                return {"hit": 1 / len(est), "regret": float(np.mean([g_true[best_true] - g_true[c] for c in est])), "rho": 0.0}
            ch = max(est, key=est.get)
            return {"hit": float(ch == best_true), "regret": g_true[best_true] - g_true[ch], "rho": rho([est[c] for c in est], [g_true[c] for c in est])}

        from_E = lambda e: {cid[k]: link_probs(B.par, np.array(e[k])) for k in keys}
        n = {k: len(B.info[k]["P"]) for k in keys}
        cands = {"LLM rating (IT2 centroid)": judge(from_E({k: B.centroid(k, tuple(range(n[k]))) for k in keys}))}
        for m in EXPLAINERS:
            kept = B.gate(keys, m, cfg[m][1])
            cands[f"LLM gated by {NAME[m]}"] = judge(from_E({k: B.centroid(k, kept[k]) for k in keys}))
            dr = [judge(from_E({k: B.centroid(k, tuple(sorted(rng.choice(n[k], len(kept[k]), replace=False).tolist()))) for k in keys})) for _ in range(DECISION_DRAWS)]
            cands[f"LLM, random removal matched to {NAME[m]}"] = {c: float(np.mean([d[c] for d in dr])) for c in dr[0]}
        for name, k in PRED[1:]:
            if k == "fleet":  # the same value for every turbine: it cannot rank, which is the random choice below
                continue
            cands[name] = judge({cid[kk]: np.array([tt.loc[kk][f"{k}_{st}"] for st in STATES], float) for kk in keys})
        cands["Random choice"] = {"hit": 1 / len(keys), "regret": float(np.mean([g_true[best_true] - g_true[c] for c in g_true])), "rho": 0.0}
        for name, v in cands.items():
            recs.append({"system": s, "subset": sub, "predictor": name, **v, "best gain": g_true[best_true]})
    r = pd.DataFrame(recs)
    r.to_csv(f"{out}/rq2c_priority_long.csv", index=False)
    summ = r.groupby(["subset", "predictor"]).agg(hit_rate=("hit", "mean"), regret_pp=("regret", lambda x: 100 * x.mean()), rank_corr=("rho", "mean"),
                                                windows=("hit", "size")).reset_index()
    rand = summ[summ.predictor == "Random choice"].set_index("subset").regret_pp
    summ["regret relative to random"] = summ.regret_pp / summ.subset.map(rand)
    summ.to_csv(f"{out}/rq2c_priority.csv", index=False)
    md += ["## RQ2c: which turbine to overhaul first (descriptive)",
           "True gain of a turbine = plant availability gained next year if it had run like that year's best turbine (a gain can be negative when the best "
           "turbine by full-output share stopped more). Each predictor picks the turbine with the largest estimated gain; regret_pp = true gain of the best "
           "choice minus that of the chosen turbine, in percentage points of availability, averaged over the plant-years; relative to random = that mean "
           "divided by the mean regret of a random choice; rank_corr = Spearman of estimated and true gains.",
           summ.pivot_table(index="predictor", columns="subset", values=["hit_rate", "regret_pp", "regret relative to random", "rank_corr"]).round(3).to_markdown(), ""]


# ---------------------------------------------------------------- figures
def figures(tab, t, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"Shapley": "#2f9a5a", "gradient": "#3b78c4", "internals": "#8350b8", "self-explanation": "#c4455c", "perturbation": "#d9822b"}
    a = tab[tab.subset == "all"]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), dpi=200)
    for _, r in a.iterrows():
        c = col[r["family"]]
        for i, x in enumerate((r["seconds"], r["irrelevant share U"])):
            ax[i].errorbar(x, r["faithfulness gain"], yerr=[[r["faithfulness gain"] - r["CI low"]], [r["CI high"] - r["faithfulness gain"]]], fmt="o", color=c, capsize=3)
            ax[i].annotate(r["explainer"], (x, r["faithfulness gain"]), fontsize=7, xytext=(4, 3), textcoords="offset points")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("seconds per explanation (log scale)")
    ax[1].set_xlabel("share of attribution on irrelevant sentences, U")
    ax[1].axvline(0.25, color="grey", lw=0.6, ls=":")
    for x in ax:
        x.set_ylabel("faithfulness gain over random")
        x.axhline(0, color="grey", lw=0.6, ls="--")
        x.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_explainers.png")
    plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), dpi=200, sharey=True)
    mk = {"HoT development": ("o", "#3b78c4"), "HoT test": ("s", "#d9822b"), "Kelmarsh": ("^", "#2f9a5a")}
    d = t.copy()
    d["rE"] = d.groupby("system").E.rank(pct=True)
    for i, (h, lab) in enumerate((("h_now", "this year"), ("h_next", "next year"))):
        for sub, g in d.groupby("subset"):
            ax[i].scatter(g[h], g.rE, s=10, alpha=0.6, marker=mk[sub][0], color=mk[sub][1], label=f"{sub} (rho {within_rho(g, 'rE', h):+.2f})")
        ax[i].set_xlabel(f"turbine's percentile of full-output share, {lab}")
        ax[i].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False, handletextpad=0.2, columnspacing=0.8)
        ax[i].grid(alpha=0.25)
    ax[0].set_ylabel("percentile of the LLM rating in its farm-year")
    fig.tight_layout()
    fig.savefig(f"{out}/fig_reading_forecast.png")
    plt.close(fig)


def figure_controls(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tests = pd.read_csv(f"{out}/rq2b_turbine_tests.csv")
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), dpi=200, sharey=True)
    for i, comp in enumerate(["it2_screen minus it2_screen_rand", "it2_xai minus it2_const"]):
        g = tests[tests.comparison == comp]
        for j, (sub, gg) in enumerate(g.groupby("subset")):
            y = np.arange(len(gg)) + (0.15 if j else -0.15)
            ax[i].errorbar(1000 * gg["difference"], y, xerr=[1000 * (gg["difference"] - gg["CI low"]), 1000 * (gg["CI high"] - gg["difference"])], fmt="o", capsize=3, label=sub)
        ax[i].set_yticks(np.arange(len(EXPLAINERS)))
        ax[i].set_yticklabels(g[g.subset == g.subset.iloc[0]].explainer)
        ax[i].axvline(0, color="grey", lw=0.8, ls="--")
        ax[i].set_xlabel(("audit gate minus matched random removal" if i == 0 else "widening by U minus width-matched widening") + "\n(interval score x 1000; < 0 = explanations help)")
        ax[i].grid(alpha=0.25)
        ax[i].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{out}/fig_controls.png")
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--bench", default=os.path.join(ROOT, "data", "journal_benchmark.json"))
    ap.add_argument("--real", default=os.path.join(ROOT, "data", "real"))
    ap.add_argument("--methods_ok", default=None, help="pre-flight result (default: data/methods_ok_*.json next to the results)")
    ap.add_argument("--out", default="analysis_journal")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(a.out, exist_ok=True)
    ok_file = a.methods_ok or next(iter(glob.glob(os.path.join(os.path.dirname(os.path.abspath(a.files[0])), "..", "data", "methods_ok_*.json"))), None)
    rows, bench, sh, fe, pc = load(a)
    rng = np.random.default_rng(5)
    for p in bench.values():  # the fast availability must equal the UGF
        A = avail_fn(p)
        for _ in range(3):
            probs = {c["id"]: rng.dirichlet([1, 1, 4]) for c in p["subsystems"][0]["components"]}
            assert abs(A(probs) - ugf.availability_from_probs(p, probs)) < 1e-9, p["id"]
    t = turbine_table(rows, sh, fe, bench)
    md = ["# Journal study on real data: results", "",
          "Hill of Towie development = evidence 2016-2020 (outcomes 2017-2021); test = evidence 2021-2024 (outcomes 2022-2025); Kelmarsh = evidence 2017-2023 "
          "(outcomes 2018-2024), external, everything frozen. Unit = turbine-year.", ""]
    data_checks(rows, t, pc, ok_file, md, a.out)
    print("data checks done", flush=True)
    j, tab = rq1(rows, md, a.out)
    print("RQ1 done", flush=True)
    rq2a(rows, t, md, a.out)
    print("RQ2a done", flush=True)
    par = rq2b_point(t, md, a.out)
    t.to_csv(f"{a.out}/turbine_years.csv", index=False)
    print("RQ2b point done", flush=True)
    B, cfg, _ = rq2b_bands(rows, t, par, md, a.out)
    print("RQ2b bands done", flush=True)
    rq2b_plant(B, cfg, bench, pc, md, a.out)
    rq2c(B, cfg, t, bench, md, a.out)
    figures(tab, t, a.out)
    figure_controls(a.out)
    open(f"{a.out}/summary.md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
