"""What the explanations say about misleading evidence, and controls for sentence length: second part of the explainer comparison
(tools/analyze_xai_comparison.py is the first). CPU only, about 30 minutes. Writes analysis_xai/e*.csv and analysis_xai/summary_evidence.md.

    python tools/analyze_xai_evidence.py --out analysis_xai
        --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard
        --llm "Qwen3-8B (4-bit)" results/larger/results/larger_original_shard results/larger/results/larger_misleading_shard
        --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard
        --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard

Each --llm gives a label and the path prefix of its rating files on the main reports and on the reports of the positive control. These
analyses were added after the planned ones (E1 as a check of the saliency result, E2-E5 as its consequence), so they are exploratory.
E1 length: sentence scores of the gradient methods and attention are sums over tokens, so a longer sentence can score higher for its length
   alone. AUROC of U (positive control) and average precision (main reports) with the scores as they are and divided by the length of the
   sentence, next to the same measures for length alone. Length in tokens counts words, single digits and punctuation marks, which follows
   the tokenizers of these LLMs closely (correlation 0.99 with that of Qwen3 and 0.96 with that of Granite over all sentences).
E2 influence: every wording with misleading sentences has a twin on the main report that differs only in those sentences, so the absolute
   change of E between the twins is the known effect of the misleading sentences. Spearman correlation of the weight V (share of |score| on
   the misleading sentences) with that change, for one and for two misleading sentences; and the paired difference to exact Shapley values.
E3 exposure: share of the wordings with misleading sentences in which at least one is among the three highest-ranked sentences, which is
   what a reader of the explanation would see without any relevance label; ties are broken at random (exact expectation). For the clean
   wordings (0 misleading sentences) the same share for the two metadata sentences.
E4 own against other: the weight of a misleading sentence against the weight of the turbine's own sentence on the same fact (fault stops
   or stopped hours), two sentences of the same content; also per token.
E5 susceptibility: what is known before any misleading fact is added (the spread of the letter distribution on the main report, and the
   total |score| of each explainer there) against the change that the misleading sentences then cause; and the share of ratings moved by
   more than half a letter step (1/12) among the more and the less uncertain ratings, split at the median spread of the development years.
E6 paired differences between saliency and every other explainer in the AUROC of U.
E8 signed influence: Shapley values, LIME, input x gradient, integrated gradients and DeepLIFT also give a sentence a sign. Spearman correlation of
   the signed sum X of the scores of the misleading sentences with the signed change d = E - E(main report). Both hold the rating E of the same
   report, so there are two controls: the same correlation for the summed scores of the turbine's own six facts, and the correlation at equal E
   (partial). Direction: share of the ratings moved by more than half a letter step in which X and d have the same sign, next to the share of
   the more frequent direction and the share that moved the way the facts point (wordings whose facts agree on a direction). Size: Spearman
   correlation of the summed |score| of the misleading sentences, not divided by the total, with |d|, also at equal spread of the main report.
   Added after an internal check had asked why V drops the sign.
E9 wording: mean absolute difference of E between two wordings of the same main report, to judge the size of the changes.
E7 the screen of X10 with the 80th, 90th and 95th percentile as threshold, and with scores per token at the 90th.
All intervals are 95 % and resample whole turbines within each farm.
"""
import argparse, glob, json, os, re, sys
from math import comb
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_journal as A
import analyze_journal_misleading as M

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for k, v in {"integrated_gradients": "Integrated gradients", "deeplift": "DeepLIFT", "lime": "LIME"}.items():
    A.NAME.setdefault(k, v)
SUBS = ["HoT development", "HoT test", "Kelmarsh"]
SIGNED = ["kernelshap_exact", "kernelshap_budget", "lime", "input_x_gradient", "integrated_gradients", "deeplift"]
HALF = 1 / 12  # half a letter step
H = np.arange(7) / 6
tokens = lambda t: len(re.findall(r"[A-Za-z]+|\d|[^\sA-Za-z\d]", t))


def benchmark(name):
    """(window, turbine) -> cue id -> the sentence of each wording; and the misleading facts of each wording"""
    text, facts = {}, {}
    for p in json.load(open(os.path.join(ROOT, "data", name), encoding="utf-8")):
        for s in p["subsystems"]:
            for c in s["components"]:
                text[(p["id"], c["id"])] = {q["cue_id"]: q["templates"] for q in c["cues"]}
                facts[(p["id"], c["id"])] = c.get("misleading_facts")
    return text, facts


def read(prefix):
    files = sorted(glob.glob(os.path.join(ROOT, prefix + "*.jsonl")))
    assert files, f"no rating files {prefix}*"
    rows = [json.loads(l) for f in files for l in open(f, encoding="utf-8") if l.strip()]
    out = {(r["system"], r["comp"], r["variant"]): r for r in rows}
    assert len(out) == len(rows) == 693, (prefix, len(rows))
    return out


def scores(r, m):
    s = np.abs(np.asarray(r["methods"].get(m, {}).get("scores", []), float))
    return s if len(s) == 8 and np.isfinite(s).all() else None


def signed(r, m):
    s = np.asarray(r["methods"].get(m, {}).get("scores", []), float)
    return s if len(s) == 8 and np.isfinite(s).all() else None


def avg_prec(s, rel):
    """average precision of the relevant sentences, ties broken by position as in xfmss/metrics.py"""
    o = np.argsort(-s, kind="stable")
    hit = rel[o].astype(float)
    return float((np.cumsum(hit) / np.arange(1, 9) * hit).sum() / hit.sum())


def exposure(s, mis, k=3):
    """probability that at least one misleading sentence is among the k highest scores, ties broken at random"""
    cut = np.sort(s)[-k]
    sure, tie = s > cut, s == cut
    if (sure & mis).any():
        return 1.0
    r, t, mt = k - sure.sum(), tie.sum(), (tie & mis).sum()
    return 1.0 - comb(t - mt, r) / comb(t, r)


def partial(x, y, z):
    x, y, z = (rankdata(v) for v in (x, y, z))
    res = lambda u: u - np.polyval(np.polyfit(z, u, 1), z)
    return float(np.corrcoef(res(x), res(y))[0, 1])


def boot(d, fn, n, seed=0, level=0.95):
    """interval (95 % unless level says otherwise) of fn(d), resampling whole turbines within each farm: the draws of analyze_journal.boot_stat, on numeric columns only"""
    d = d[[c for c in d.columns if c in ("unit", "farm") or pd.api.types.is_numeric_dtype(d[c]) or d[c].dtype == bool]].reset_index(drop=True)
    rng = np.random.default_rng(seed)
    groups = {u: g.index.values for u, g in d.groupby("unit")}
    by_farm = {f: [u for u in groups if u.startswith(f)] for f in d.farm.unique()}
    d, out = d.drop(columns=["unit", "farm"]), []
    for _ in range(n):
        v = fn(d.take(np.concatenate([groups[u] for us in by_farm.values() for u in rng.choice(us, len(us))])))
        if np.isfinite(v):
            out.append(v)
    return tuple(np.quantile(out, [round((1 - level) / 2, 12), round((1 + level) / 2, 12)])) if len(out) > n / 2 else (np.nan, np.nan)


def frames(label, main, mis):
    """one row per LLM x report set x wording with the scores, lengths and labels"""
    out = []
    for rep, prefix, bench in (("main", main, "journal_benchmark.json"), ("control", mis, "journal_benchmark_misleading.json")):
        text, facts = benchmark(bench)
        for (sy, co, v), r in read(prefix).items():
            farm, year = sy.rsplit("_", 1)
            t = [text[(sy, co)][c][v] for c in r["cue_ids"]]
            f = facts[(sy, co)][v] if facts[(sy, co)] else []
            irr = np.array([k != "causal" for k in r["kinds"]])
            m = irr & np.array(["fleet median" in x for x in t]) if f else np.zeros(8, bool)
            assert m.sum() == len(f), (sy, co, v)
            p = np.asarray(r["p"], float) / np.sum(r["p"])
            out.append({"LLM": label, "reports": rep, "key": (sy, co, v), "farm": farm, "unit": farm + "|" + co,
                        "subset": "Kelmarsh" if farm == "kelmarsh" else SUBS[0] if int(year) <= 2020 else SUBS[1],
                        "n": len(f), "facts": f, "text": t, "cue": r["cue_ids"], "irr": irr, "mis": m, "E": r["E"],
                        "spread": float(np.sqrt(max((p * (H - (p * H).sum()) ** 2).sum(), 0))),
                        "len": np.array([tokens(x) for x in t], float), "chars": np.array([len(x) for x in t], float),
                        **{"s_" + k: scores(r, k) for k in r["methods"]}, **{"r_" + k: signed(r, k) for k in r["methods"] if k in SIGNED}})
    return pd.DataFrame(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=3, action="append", metavar=("LABEL", "MAIN", "CONTROL"), required=True)
    ap.add_argument("--out", default="analysis_xai")
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    e1, e2, e3, e4, e5, e5b, e6, e7, e8, e9 = ([] for _ in range(10))
    feats = {f: pd.read_csv(os.path.join(A.ROOT, "data", "real", f"journal_{f}_features.csv")) for f in A.FARMS}
    ci = lambda d, f: boot(d, f, a.boot)
    share = lambda s, sel: float(s[sel].sum() / s.sum()) if s.sum() > 0 else 0.0
    auc = lambda c: (lambda x: roc_auc_score(x.n > 0, x[c]) if 0 < (x.n > 0).sum() < len(x) and x[c].nunique() > 1 else np.nan)
    for label, main_, mis in a.llm:
        d = frames(label, main_, mis)
        o, w = d[d.reports == "main"].copy(), d[d.reports == "control"].copy()
        ms = [c[2:] for c in d.columns if c.startswith("s_") and o[c].notna().all() and w[c].notna().all()]
        twin = o.set_index("key")
        w["shift"] = [abs(e - twin.E[k]) for e, k in zip(w.E, w.key)]
        assert w[w.n == 0]["shift"].max() < 1e-9  # the clean wording reproduces the main report
        nm = lambda m: A.NAME.get(m, m)

        # E8: signed influence
        w["d"] = [e - twin.E[k] for e, k in zip(w.E, w.key)]
        w["s0"] = [twin.spread[k] for k in w.key]
        w["points"] = [M.direction(feats, r.farm, int(r.key[0].rsplit("_", 1)[1]), int("".join(filter(str.isdigit, r.key[1]))), r.facts) if r.n else 0 for r in w.itertuples()]
        w["big"] = w["shift"] > HALF
        for n in (1, 2):
            g = w[w.n == n].copy()
            b = g[g.big]
            base = {"moved over half a step": int(g.big.sum()), "more frequent direction": max((b.d > 0).mean(), (b.d < 0).mean()),
                    "moved as the facts point": (np.sign(b.d) == b.points)[b.points != 0].mean(), "of": int((b.points != 0).sum())}
            for m in ms:
                g["T"] = [x[i].sum() for x, i in zip(g["s_" + m], g.mis)]
                size, part = (lambda z: A.rho(z["T"], z["shift"])), (lambda z: partial(z["T"], z["shift"], z.s0))
                row = {"LLM": label, "misleading sentences": n, "explainer": nm(m), "size": size(g)}
                row["size CI low"], row["size CI high"] = ci(g, size)
                row["size at equal spread"] = part(g)
                row["size at equal spread CI low"], row["size at equal spread CI high"] = ci(g, part)
                if m in SIGNED:
                    g["S"], g["O"] = [x[i].sum() for x, i in zip(g["r_" + m], g.mis)], [x[~i].sum() for x, i in zip(g["r_" + m], g.irr)]
                    for k, f in (("signed", lambda z: A.rho(z.S, z.d)), ("own facts", lambda z: A.rho(z.O, z.d)), ("signed at equal E", lambda z: partial(z.S, z.d, z.E)),
                                 ("signed minus own facts", lambda z: A.rho(z.S, z.d) - A.rho(z.O, z.d)),
                                 ("right direction", lambda z: float((np.sign(z.S) == np.sign(z.d))[z.big].mean()) if z.big.any() else np.nan)):
                        row[k] = f(g)
                        row[k + " CI low"], row[k + " CI high"] = ci(g, f)
                e8.append({**row, **base})
        v = o.assign(tt=[k[:2] for k in o.key], v=[k[2] for k in o.key]).pivot(index="tt", columns="v", values="E")
        dif = np.abs(np.stack([v[i] - v[j] for i, j in ((0, 1), (0, 2), (1, 2))]))
        e9.append({"LLM": label, "mean |difference| between two wordings": dif.mean(), "over half a step": (dif > HALF).mean(), "pairs": dif.size})

        # E1: length
        for c, tag in (("len", "Length in tokens"), ("chars", "Length in characters")):
            w["U"] = [share(s, i) for s, i in zip(w[c], w.irr)]
            ap_ = np.array([avg_prec(s, ~i) for s, i in zip(o[c], o.irr)])
            e1.append({"LLM": label, "explainer": tag, "AUROC": auc("U")(w), "AUROC per token": np.nan, "average precision": ap_.mean()})
        for m in ms:
            s, so = w["s_" + m], o["s_" + m]
            w["U"], w["Ut"] = [share(x, i) for x, i in zip(s, w.irr)], [share(x / l, i) for x, l, i in zip(s, w.len, w.irr)]
            w["U_" + m], w["Ut_" + m] = w.U, w.Ut
            w["Uc"] = [share(x / l, i) for x, l, i in zip(s, w.chars, w.irr)]
            lo, hi = ci(w, auc("Ut"))
            e1.append({"LLM": label, "explainer": nm(m), "AUROC": auc("U")(w), "AUROC per token": auc("Ut")(w), "CI low": lo, "CI high": hi,
                       "AUROC per character": auc("Uc")(w), "average precision": np.mean([avg_prec(x, ~i) for x, i in zip(so, o.irr)]),
                       "average precision per token": np.mean([avg_prec(x / l, ~i) for x, l, i in zip(so, o.len, o.irr)]),
                       "Spearman of score and length": np.nanmean([A.rho(x, l) for x, l in zip(so, o.len)])})

        # E2, E3, E4: wordings with misleading sentences
        for m in ms:
            w["V_" + m] = [share(x, i) for x, i in zip(w["s_" + m], w.mis)]
            w["X_" + m] = [exposure(x, i if i.any() else j) for x, i, j in zip(w["s_" + m], w.mis, w.irr)]
        for m in ms:
            x = lambda z, c="X_" + m: float(z[c].mean())
            lo, hi = ci(w[w.n == 0], x)
            e3.append({"LLM": label, "misleading sentences": 0, "explainer": nm(m), "in the top three": x(w[w.n == 0]), "CI low": lo, "CI high": hi,
                       "chance": 1 - comb(6, 3) / comb(8, 3)})
        for n in (1, 2):
            g = w[w.n == n].copy()
            g["moved"] = g["shift"] > HALF
            for m in ms:
                r = lambda x, c="V_" + m: A.rho(x[c], x["shift"])
                lo, hi = ci(g, r)
                row = {"LLM": label, "misleading sentences": n, "explainer": nm(m), "mean weight V": g["V_" + m].mean(), "Spearman with change": r(g),
                       "CI low": lo, "CI high": hi, "AUROC, moved over half a step": roc_auc_score(g.moved, g["V_" + m]), "moved": g.moved.mean()}
                if "kernelshap_exact" in ms and m != "kernelshap_exact":
                    diff = lambda x: A.rho(x["V_kernelshap_exact"], x["shift"]) - A.rho(x["V_" + m], x["shift"])
                    lo, hi = ci(g, diff)
                    row.update({"exact Shapley minus this": diff(g), "difference CI low": lo, "difference CI high": hi})
                e2.append(row)
                x = lambda z, c="X_" + m: float(z[c].mean())
                lo, hi = ci(g, x)
                e3.append({"LLM": label, "misleading sentences": n, "explainer": nm(m), "in the top three": x(g), "CI low": lo, "CI high": hi,
                           "chance": 1 - comb(8 - n, 3) / comb(8, 3)})
        # own sentence against the other turbine's sentence on the same fact
        pair = []
        for _, r in w[w.n > 0].iterrows():
            idx = np.flatnonzero(r.mis)
            for i in idx:
                fact = "fault_stops" if "fault" in r.text[i] else "stopped_h"
                assert fact in r.facts
                j = r.cue.index(fact)
                pair.append({"farm": r.farm, "unit": r.unit, "len_own": r.len[j], "len_other": r.len[i],
                             **{f"own_{m}": share(r["s_" + m], np.arange(8) == j) for m in ms},
                             **{f"other_{m}": share(r["s_" + m], np.arange(8) == i) for m in ms}})
        pair = pd.DataFrame(pair)
        for m in ms:
            f = lambda z: float(np.mean(np.where(z["own_" + m] > z["other_" + m], 1.0, np.where(z["own_" + m] == z["other_" + m], 0.5, 0.0))))
            ft = lambda z: float(np.mean(np.where(z["own_" + m] / z.len_own > z["other_" + m] / z.len_other, 1.0,
                                                  np.where(z["own_" + m] / z.len_own == z["other_" + m] / z.len_other, 0.5, 0.0))))
            lo, hi = ci(pair, f)
            tl, th = ci(pair, ft)
            e4.append({"LLM": label, "explainer": nm(m), "pairs": len(pair), "weight, own sentence": pair["own_" + m].mean(),
                       "weight, other turbine": pair["other_" + m].mean(), "own ranked above other": f(pair), "CI low": lo, "CI high": hi,
                       "per token": ft(pair), "per token CI low": tl, "per token CI high": th, "tokens, own": pair.len_own.mean(), "tokens, other": pair.len_other.mean()})

        # E5: susceptibility, from the main report only
        g = w[w.n > 0].copy()
        g["Spread of the letters"] = [twin.spread[k] for k in g.key]
        pred = ["Spread of the letters"]
        for m in ms:
            if m != "self_rationale":  # its total score is the same for every rating
                g["Total of " + nm(m)] = [twin["s_" + m][k].sum() for k in g.key]
                pred.append("Total of " + nm(m))
        both = lambda z, c: np.mean([A.rho(z[z.n == n][c], z[z.n == n]["shift"]) for n in (1, 2)])
        for sub in ["all"] + SUBS:
            h = g if sub == "all" else g[g.subset == sub]
            for c in pred:
                f = lambda z, c=c: both(z, c)
                lo, hi = ci(h, f)
                row = {"LLM": label, "subset": sub, "known before": c, "Spearman with change": f(h), "CI low": lo, "CI high": hi}
                if c == "Total of Saliency":
                    q = lambda z: np.mean([partial(z[z.n == n][c], z[z.n == n]["shift"], z[z.n == n]["Spread of the letters"]) for n in (1, 2)])
                    lo, hi = ci(h, q)
                    row.update({"partial, given the spread": q(h), "partial CI low": lo, "partial CI high": hi,
                                "Spearman with the spread": A.rho(h[c], h["Spread of the letters"])})
                e5.append(row)
        cut = float(o[o.subset == SUBS[0]].spread.median())
        g["moved"], g["hi"] = g["shift"] > HALF, g["Spread of the letters"] > cut
        for sub in SUBS[1:]:
            h = g[g.subset == sub]
            f = lambda z: z[z.hi].moved.mean() - z[~z.hi].moved.mean()
            lo, hi = ci(h, f)
            e5b.append({"LLM": label, "subset": sub, "median spread, development": cut, "share above": h.hi.mean(),
                        "moved, above": h[h.hi].moved.mean(), "moved, below": h[~h.hi].moved.mean(), "difference": f(h), "CI low": lo, "CI high": hi,
                        "wordings": len(h)})

        # E6: saliency against the others; E7: threshold of the screen
        if "saliency" in ms:
            for m in ms:
                if m != "saliency":
                    f = lambda x: auc("U_saliency")(x) - auc("U_" + m)(x)
                    lo, hi = ci(w, f)
                    e6.append({"LLM": label, "versus": nm(m), "AUROC difference": f(w), "CI low": lo, "CI high": hi})
        for m in ms:
            for col, per in (("U_" + m, "as they are"), ("Ut_" + m, "per token")):
                for q in ((0.8, 0.9, 0.95) if per == "as they are" else (0.9,)):
                    thr = float(np.quantile(w[(w.subset == SUBS[0]) & (w.n == 0)][col], q))
                    for sub in SUBS[1:]:
                        h = w[w.subset == sub]
                        fl = h[col] > thr
                        e7.append({"LLM": label, "explainer": nm(m), "scores": per, "percentile": int(100 * q), "subset": sub, "threshold": thr,
                                   "false alarms, clean": fl[h.n == 0].mean(), "detected, 1 misleading": fl[h.n == 1].mean(),
                                   "detected, 2 misleading": fl[h.n == 2].mean()})
        print("done", label, flush=True)

    parts = [("e1_length", e1, "E1: sentence length"), ("e2_influence", e2, "E2: weight on the misleading sentences and the change they caused"),
             ("e3_exposure", e3, "E3: a misleading sentence among the three highest-ranked"),
             ("e4_own_other", e4, "E4: own sentence against the other turbine's sentence on the same fact"),
             ("e5_susceptibility", e5, "E5: what predicts the change before any misleading fact is added"),
             ("e5b_split", e5b, "E5b: ratings moved by more than half a letter step, split at the development median of the spread"),
             ("e6_saliency_pairs", e6, "E6: AUROC of saliency minus that of the others"), ("e7_thresholds", e7, "E7: threshold of the screen"),
             ("e8_signed", e8, "E8: signed score of the misleading sentences and the signed change"), ("e9_wordings", e9, "E9: change between wordings")]
    md = ["# Misleading evidence and sentence length", "", __doc__.split("\n\n", 2)[2], ""]
    for name, rows, title in parts:
        t = pd.DataFrame(rows)
        t.to_csv(f"{a.out}/{name}.csv", index=False)
        md += ["## " + title, A.md_table(t), ""]
    open(f"{a.out}/summary_evidence.md", "w", encoding="utf-8").write("\n".join(md))


if __name__ == "__main__":
    main()
