"""Deletion test and neutral twins of the twin-report audit (CPU, about 10 min).

    python tools/analyze_twin_checks.py --out analysis_xai --llm "Qwen3-4B" MAIN_PREFIX CONTROL_PREFIX CHECKS_PREFIX [--llm ...]

MAIN and CONTROL are the saved ratings of the main reports and of the twins (as for analyze_twin_split.py), CHECKS is the output of
run_twin_checks.py. Writes c0_repeat.csv, c1_deletion.csv, c1b_difference.csv, c2_quality.csv, c2b_difference.csv, c3_steps.csv,
c3b_tests.csv, c4_response.csv, c5_steps.csv and summary_checks.md.

PLAN. First version 17 December 2026, before the run was started. Revised on the same day while the run was going on and before any of its
output was downloaded, after two independent checks of this file (the first found two unfair comparisons, C1 and C4). The Shapley results of the main
runs were known, the new ratings were not. So the comparisons are specified before the ratings, but the study is not preregistered.
Notation: S = K + R main report, S' = K + M twin, S0 = K + N neutral twin (N = the same kind of metadata as R, but of the turbine that the
misleading fact names). d = E(S') - E(S). Deletion score of sentence k in report T: E(T) - E(T without k). X = sum of the scores of M.
C0  Do the ratings repeat? An LLM passes if the new ratings of S and S' differ from the saved ones by at most 0.001 on average and by more than
    0.001 in at most 5 % of the reports. Deletion meets the new d. Shapley credits meet the saved d, and the new d* and steps only if
    the LLM passes. If an LLM fails, its Shapley values are not set against d* (C1, C2) or the steps (C5), and its saliency results in C4 are left out.
C1  Does the simplest rival follow the known change as well as Shapley values do?
    A tie to avoid: with one misleading fact X of deletion is E(S') - E(K), and d = X - Y holds exactly with Y = E(S) - E(K). Deletion answers
    almost the same question as the swap, so its correlation with d is an upper reference and no evidence of a better explanation. The level that
    this tie alone produces is shown by exchanging Y between twins at random.
    Target without shared ratings: d* = mean over the kept sentences k of [E(S' without k) - E(S without k)], the same swap in reports of seven sentences. It
    shares no rating with the deletion credit of M. Exact Shapley values do share ratings with it, with a weight of 1/56 for each misleading fact, which
    favours them slightly.
    What d* does not remove: it still asks what the swap does to a nearly full report, which is also the question of deletion, while a Shapley value
    averages over reports of every length. So a lead of deletion means that rating the report again without the sentence is the more direct answer
    to this question. It does not mean that deletion explains the rating better in general. The level of the tie is given for d* too.
    Since d* should lie close to d, deletion is expected to lead. The finding is the size of the gap, not the lead itself.
    Main comparison: Spearman correlation of X with d*, averaged over twins with one and two facts, single deletion minus exact Shapley values, for
    the three LLMs that have exact Shapley values, each with a 98.3 % interval from resamples of whole turbines. One method is said to follow the
    swap in a nearly full report more closely for an LLM only if the interval excludes zero, and in general only if this holds for at least two of the three LLMs and for none the other way.
    No clear difference is no evidence of equality, so the interval is always given.
    Qwen3-8B with KernelSHAP-32 is descriptive, as are all other numbers of C1 (with d, at equal E(S'), right directions).
C2  Deletion as a seventh explanation method on the main reports, computed as for the other methods: faithfulness gain, also for the top one, two
    and three sentences alone, sufficiency gain, plausibility, precision@6, irrelevant share, stability. For the top one sentence deletion is the
    best possible by definition, so the sufficiency gain is the fairer number. The differences to exact Shapley values are descriptive. Cost is given as ratings per explanation (9, 32, 256).
C3  d = [E(S0) - E(S)] + [E(S') - E(S0)]: effect of metadata about another turbine (its name, the form of the sentence and other numbers) plus
    effect of the misleading content. Sizes are descriptive. Where the neutral sentence has the same numbers as the metadata it replaces, only
    the name and the form differ; the size of the first step is shown for these twins as well (one fact only, because with two facts a station number always differs).
    Test: shift of the content step in the direction in which the facts point, for all twins whose facts point one way, Wilcoxon on means per
    turbine, Holm over the four LLMs. Placebo: the same for the first step, because a pull of every rating to the middle would also look like an
    effect of the facts. A content effect is claimed for an LLM only if Holm p < 0.05, the content shift is positive and it exceeds the placebo
    shift (95 % interval of the difference above zero).
C4  Is saliency's reaction a reaction to misleading content? Neutral sentences are longer than the metadata they replace, so scores per token are
    primary and raw scores secondary. Share of the response that neutral metadata already cause = mean[U(S0) - U(S)] / mean[U(S') - U(S)], each
    twin against its own main report. "Mainly a reaction to content" is said only if the upper 95 % limit of this share is below 0.5, "mainly a
    reaction to any sentence about another turbine" only if the lower limit is above 0.5. Test: U(S') - U(S0) per token, means per turbine, Holm
    over the three LLMs. AUROC for the three pairs of reports. Twins without a saliency explanation are left out and counted. The same numbers
    for deletion scores are descriptive.
C5  Which step does the signed Shapley credit X follow? Spearman correlations with both steps, also at equal E(S'). Descriptive, because E(S') is
    part of X and of the content step but not of the first step.
Anything added after the output was opened is marked as exploratory.
"""
import argparse, glob, json, os, re, sys
import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_xai_evidence as V
import analyze_twin_split as T

A, rho, HALF = V.A, V.A.rho, V.HALF
DEL = "deletion"
A.NAME.setdefault(DEL, "Deletion")


def read_checks(prefix):
    rows = []
    for f in sorted(glob.glob(os.path.join(V.ROOT, prefix + "*.jsonl"))):
        for x in open(f, encoding="utf-8"):
            try:
                rows.append(json.loads(x))
            except json.JSONDecodeError:
                print("unreadable line left out in", os.path.basename(f))  # a row cut off when a session ended
    out = {}
    for r in rows:
        sy, co, v = r["key"].split("|")
        out.setdefault((sy, co, int(v)), r)  # a row repeated by a resumed run counts once
    assert len(out) == 693, (prefix, len(out))
    return out


def both(f):
    """mean of f over the twins with one and with two facts"""
    return lambda g: float(np.mean([f(g[g.n == n]) for n in (1, 2)]))


def test(x, unit):
    p, rb, n = A.paired_units(x, unit)
    return {"p": p, "rank-biserial": rb, "turbines tested": n}


def tied_level(t, n, y, reps=500, seed=0):
    """mean Spearman correlation of d + Y with y (d or d*) when Y = E(S) - E(K) is exchanged between the twins: the agreement that the tie d = X - Y gives"""
    g, rng = t[t.n == n], np.random.default_rng(seed)
    return float(np.mean([rho(g.d.values + rng.permutation(g.Y_joint.values), g[y].values) for _ in range(reps)]))


def twins(label, K, m, c, feats):
    """one row per twin with every quantity of the plan"""
    share = lambda s, sel: float(s[sel].sum() / s.sum()) if s.sum() > 0 else 0.0
    num = lambda x: re.findall(r"\d+(?:\.\d+)?", re.sub(r"\b(?:T\d\d|KWF\d)\b", "", x))
    out = []
    for k, r in K.items():
        if "twin" not in r:
            continue
        M, irr = np.zeros(8, bool), c[k]["irr"]
        M[r["swapped"]] = True
        assert (M == c[k]["mis"]).all(), k
        E, Et, E0, EK = r["main"]["E"], r["twin"]["E"], r["neutral"]["E"], r["kept_only"]
        wt, wm, w0 = (np.array(r[q]["without"]) for q in ("twin", "main", "neutral"))
        a_, b_, n_ = Et - wt, E - wm, E0 - w0
        x = {"unit": c[k]["unit"], "farm": c[k]["farm"], "n": int(M.sum()), "d": Et - E, "d saved": c[k]["E"] - m[k]["E"], "d*": float((wt - wm)[~M].mean()), "E": Et,
             "first": E0 - E, "content": Et - E0, "X_" + DEL: a_[M].sum(), "X_joint": Et - EK, "Y_joint": E - EK,
             "same numbers": all(sorted(num(t)) == sorted(num(m[k]["text"][j])) for t, j in zip(r["neutral"]["text"], r["swapped"])),
             "U_twin_" + DEL: share(np.abs(a_), irr), "U_neutral_" + DEL: share(np.abs(n_), irr), "U_main_" + DEL: share(np.abs(b_), irr),
             "points": V.M.direction(feats, c[k]["farm"], int(k[0].rsplit("_", 1)[1]), int("".join(filter(str.isdigit, k[1]))), c[k]["facts"])}
        sal = r["neutral"].get("saliency")
        if sal is not None and np.isfinite(sal).all() and isinstance(c[k].get("s_saliency"), np.ndarray):
            ln, sal = m[k]["len"].copy(), np.abs(np.array(sal))
            ln[r["swapped"]] = [V.tokens(t) for t in r["neutral"]["text"]]
            for tag, dv in (("", (1, 1, 1)), (" per token", (c[k]["len"], m[k]["len"], ln))):
                x["U_twin_saliency" + tag] = share(c[k]["s_saliency"] / dv[0], irr)
                x["U_main_saliency" + tag] = share(m[k]["s_saliency"] / dv[1], irr)
                x["U_neutral_saliency" + tag] = share(sal / dv[2], irr)
        for e in T.SHAPLEY:
            s = c[k].get("r_" + e)
            if isinstance(s, np.ndarray):
                x["X_" + e] = s[M].sum()
        out.append(x)
    t = pd.DataFrame(out)
    assert len(t) == 462 and (t.d - t.X_joint + t.Y_joint).abs().max() < 1e-9
    assert (t[t.n == 1]["X_" + DEL] - t[t.n == 1].X_joint).abs().max() < 1e-9  # the tie of C1
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=4, action="append", required=True, metavar=("LABEL", "MAIN", "CONTROL", "CHECKS"))
    ap.add_argument("--out", default="analysis_xai")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    feats = {f: pd.read_csv(os.path.join(A.ROOT, "data", "real", f"journal_{f}_features.csv")) for f in A.FARMS}
    share = lambda s, sel: float(s[sel].sum() / s.sum()) if s.sum() > 0 else 0.0
    c0, c1, c1b, c2, c2b, c3, c3b, c4, c5 = ([] for _ in range(9))

    def add(row, name, g, f, level=0.95):
        row[name] = f(g)
        row[name + " CI low"], row[name + " CI high"] = V.boot(g, f, a.boot, level=level)

    for label, pm, pc, pk in a.llm:
        fr, K, raw = V.frames(label, pm, pc), read_checks(pk), V.read(pm)
        m = {r["key"]: r for r in fr[fr.reports == "main"].to_dict("records")}
        c = {r["key"]: r for r in fr[fr.reports == "control"].to_dict("records")}

        # C0
        dif = np.abs(np.array([K[k]["main"]["E"] - m[k]["E"] for k in K] + [K[k]["twin"]["E"] - c[k]["E"] for k in K if "twin" in K[k]]))
        passed = bool(dif.mean() <= 0.001 and (dif > 0.001).mean() <= 0.05)
        c0.append({"LLM": label, "reports": len(dif), "mean |difference|": dif.mean(), "largest": dif.max(), "share above 0.001": (dif > 0.001).mean(), "passed": passed,
                   "neutral twins without saliency": sum("saliency" not in r["neutral"] for r in K.values() if "neutral" in r)})
        t = twins(label, K, m, c, feats)

        # C1
        xs = [x for x in ("X_" + DEL, "X_joint", "X_kernelshap_exact", "X_kernelshap_budget") if x in t and t[x].notna().all()]
        nm = {x: "Joint deletion" if x == "X_joint" else A.NAME.get(x[2:], x[2:]) for x in xs}
        right = lambda g, x, y: float((np.sign(g[x]) == np.sign(g[y]))[g[y].abs() > HALF].mean()) if (g[y].abs() > HALF).any() else np.nan
        for x in xs:
            y = "d" if x in ("X_" + DEL, "X_joint") else "d saved"  # each credit meets the change of its own run
            row, ok = {"LLM": label, "credit": nm[x]}, passed or y == "d"  # saved credits meet new targets only if the ratings repeat
            for n in (1, 2) if ok else ():
                add(row, f"with d*, n = {n}", t[t.n == n], lambda g, x=x: rho(g[x], g["d*"]))
            if ok:
                add(row, "with d*", t, both(lambda g, x=x: rho(g[x], g["d*"])))
                add(row, "with d* at equal E", t, both(lambda g, x=x: V.partial(g[x], g["d*"], g.E)))
                add(row, "right direction, d*", t, lambda g, x=x: right(g, x, "d*"))
            for n in (1, 2):
                add(row, f"with d, n = {n}", t[t.n == n], lambda g, x=x, y=y: rho(g[x], g[y]))
                for y_ in ("d", "d*"):
                    row[f"level of the tie, {y_}, n = {n}"] = tied_level(t, n, y_) if x == "X_joint" or (n == 1 and x == "X_" + DEL) else np.nan
            add(row, "right direction, d", t, lambda g, x=x, y=y: right(g, x, y))
            row["d* over half a step"], row["d over half a step"] = int((t["d*"].abs() > HALF).sum()), int((t[y].abs() > HALF).sum())
            row["d* with d"] = both(lambda g: rho(g["d*"], g.d))(t)
            c1.append(row)
        if passed:
            for y in ("X_kernelshap_exact", "X_kernelshap_budget"):
                if y in xs:
                    main_ = y == "X_kernelshap_exact"
                    row = {"LLM": label, "credit": nm["X_" + DEL], "minus": nm[y], "status": "main comparison" if main_ else "descriptive"}
                    f = both(lambda g, y=y: rho(g["X_" + DEL], g["d*"]) - rho(g[y], g["d*"]))
                    add(row, "difference, d*", t, f, 1 - 0.05 / 3)
                    add(row, "right direction, d*", t, lambda g, y=y: right(g, "X_" + DEL, "d*") - right(g, y, "d*"))
                    lo, hi = row["difference, d* CI low"], row["difference, d* CI high"]
                    row["verdict"] = "deletion follows d* more closely" if lo > 0 else "Shapley follows d* more closely" if hi < 0 else "no clear difference"
                    c1b.append(row)

        # C2
        z, tab = [], {}
        for k, r in K.items():
            s, irr, q = np.abs(r["main"]["E"] - np.array(r["main"]["without"])), m[k]["irr"], raw[k]["random"]
            rk = np.mean([w["comp_k"] for w in q], 0)
            x = {"unit": m[k]["unit"], "farm": m[k]["farm"], "subset": m[k]["subset"], "gain": r["main"]["comp_aopc"] - rk.mean(), "suff": np.mean([w["suff_aopc"] for w in q]) - r["main"]["suff_aopc"],
                 "ap": V.avg_prec(s, ~irr), "p6": float((~irr)[np.argsort(-s, kind="stable")[:6]].mean()), "U": share(s, irr)}
            for i in range(3):
                x[f"top {i + 1}"] = r["main"]["comp_k"][i] - rk[i]
            e = raw[k]["methods"].get("kernelshap_exact")
            if e:
                x.update({"gain S": e["comp_aopc"] - rk.mean(), "suff S": np.mean([w["suff_aopc"] for w in q]) - e["suff_aopc"], **{f"top {i + 1} S": e["comp_k"][i] - rk[i] for i in range(3)}})
            z.append(x)
            tab.setdefault(k[:2], {})[k[2]] = dict(zip(m[k]["cue"], s))
        z = pd.DataFrame(z)
        tau = [kendalltau([w[i][q] for q in w[i]], [w[j][q] for q in w[i]]).statistic for w in tab.values() for i, j in ((0, 1), (0, 2), (1, 2))]
        col = {"faithfulness gain": "gain", "sufficiency gain": "suff", "precision@6": "p6", "average precision": "ap", "irrelevant share U": "U", **{f"top {i} alone": f"top {i}" for i in (1, 2, 3)}}
        for sub in ["all"] + V.SUBS:
            g, row = z if sub == "all" else z[z.subset == sub].reset_index(drop=True), {"LLM": label, "subset": sub, "explainer": A.NAME[DEL]}
            for name, q in col.items():
                add(row, name, g, lambda w, q=q: float(w[q].mean()))
            c2.append({**row, "stability tau": float(np.nanmean(tau)) if sub == "all" else np.nan, "ratings per explanation": 9})
        if passed and "gain S" in z:
            row = {"LLM": label, "comparison": "Deletion minus exact Shapley"}
            for name, q in (("faithfulness gain", "gain"), ("sufficiency gain", "suff"), ("top 1 alone", "top 1"), ("top 2 alone", "top 2"), ("top 3 alone", "top 3")):
                add(row, name, z, lambda w, q=q: float((w[q] - w[q + " S"]).mean()))
            c2b.append(row)

        # C3
        for n in (1, 2):
            g = t[t.n == n].reset_index(drop=True)
            row = {"LLM": label, "facts": n, "twins": len(g)}
            for name, q in (("whole change", "d"), ("metadata of another turbine", "first"), ("content", "content")):
                add(row, f"mean size, {name}", g, lambda w, q=q: float(w[q].abs().mean()))
                row[f"moved over half a step, {name}"] = float((g[q].abs() > HALF).mean())
            row["twins with the same numbers"] = int(g["same numbers"].sum())
            row["mean size of the first step, same numbers"] = float(g[g["same numbers"]]["first"].abs().mean())
            add(row, "part of the variation of d, content", g, lambda w: float(np.cov(w.content, w.d)[0, 1] / w.d.var()))
            c3.append(row)
        g = t[t.points != 0].reset_index(drop=True)
        g["s"], g["p0"] = g.content * g.points, g["first"] * g.points
        row = {"LLM": label, "twins": len(g)}
        add(row, "content shift", g, lambda w: float(w.s.mean()))
        add(row, "placebo shift", g, lambda w: float(w.p0.mean()))
        add(row, "content minus placebo", g, lambda w: float((w.s - w.p0).mean()))
        c3b.append({**row, "content moved the way the facts point": float((g.s > 0).mean()), **test(g.s, g.unit)})

        # C4
        for e, tag in (("saliency", " per token"), ("saliency", ""), (DEL, "")):
            q = e + tag
            if "U_neutral_" + q not in t or (e == "saliency" and not passed):
                continue
            h = t[t["U_neutral_" + q].notna()].reset_index(drop=True)
            clean = [k for k in K if "twin" not in K[k]]
            s_ = lambda k: np.abs(K[k]["main"]["E"] - np.array(K[k]["main"]["without"])) if e == DEL else m[k]["s_saliency"] / (m[k]["len"] if tag else 1)
            part = lambda U, y: pd.DataFrame({"unit": h.unit, "farm": h.farm, "U": h[U + q], "y": y})
            cu = pd.DataFrame({"unit": [m[k]["unit"] for k in clean], "farm": [m[k]["farm"] for k in clean], "U": [share(s_(k), m[k]["irr"]) for k in clean], "y": 0})
            auc = lambda w: roc_auc_score(w.y, w.U) if 0 < w.y.sum() < len(w) else np.nan
            row = {"LLM": label, "explainer": A.NAME.get(e, e), "scores": "per token" if tag else "as they are", "twins": len(h), "left out": len(t) - len(h)}
            for rep_ in ("main", "neutral", "twin"):
                row[f"mean U, {rep_}"] = h[f"U_{rep_}_{q}"].mean()
            add(row, "share of the response that neutral metadata cause", h,
                lambda w: float((w["U_neutral_" + q] - w["U_main_" + q]).mean() / (w["U_twin_" + q] - w["U_main_" + q]).mean()))
            add(row, "AUROC, twin against clean", pd.concat([cu, part("U_twin_", 1)], ignore_index=True), auc)
            add(row, "AUROC, neutral against clean", pd.concat([cu, part("U_neutral_", 1)], ignore_index=True), auc)
            add(row, "AUROC, twin against neutral", pd.concat([part("U_neutral_", 0), part("U_twin_", 1)], ignore_index=True), auc)
            add(row, "U twin minus neutral", h, lambda w: float((w["U_twin_" + q] - w["U_neutral_" + q]).mean()))
            row["twin above neutral, same wording"] = float((h["U_twin_" + q] > h["U_neutral_" + q]).mean())
            c4.append({**row, **test(h["U_twin_" + q] - h["U_neutral_" + q], h.unit)})

        # C5
        for x in [q for q in xs if passed and q not in ("X_joint", "X_" + DEL)]:
            row = {"LLM": label, "credit": nm[x]}
            for name, q in (("first step", "first"), ("content step", "content")):
                add(row, f"with the {name}", t, both(lambda g, x=x, q=q: rho(g[x], g[q])))
                add(row, f"with the {name} at equal E", t, both(lambda g, x=x, q=q: V.partial(g[x], g[q], g.E)))
            c5.append(row)
        print(label, "done", flush=True)

    c3b, c4 = pd.DataFrame(c3b), pd.DataFrame(c4)
    c3b["Holm p"] = A.holm_nan(list(c3b.p))
    c3b["content effect claimed"] = (c3b["Holm p"] < 0.05) & (c3b["content shift"] > 0) & (c3b["content minus placebo CI low"] > 0)
    c4["Holm p"] = np.nan
    for _, g in c4.groupby(["explainer", "scores"]):
        c4.loc[g.index, "Holm p"] = A.holm_nan(list(g.p))
    out = os.path.join(V.ROOT, a.out)
    with open(os.path.join(out, "summary_checks.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Deletion test and neutral twins\n\nWritten by tools/analyze_twin_checks.py. The plan in its docstring was fixed before the ratings were opened.\n")
        for name, rows, title in (("c0_repeat", c0, "C0 Do the ratings repeat?"), ("c1_deletion", c1, "C1 Credit of the misleading facts against the known change"),
                                  ("c1b_difference", c1b, "C1 Deletion minus Shapley (98.3 % intervals for the difference with d*, 95 % for the directions)"), ("c2_quality", c2, "C2 Deletion as an explanation method"),
                                  ("c2b_difference", c2b, "C2 Deletion minus exact Shapley"), ("c3_steps", c3, "C3 The two steps of the change"), ("c3b_tests", c3b, "C3 Test of the content step"),
                                  ("c4_response", c4, "C4 Response to neutral twins"), ("c5_steps", c5, "C5 Which step does the credit follow?")):
            q = pd.DataFrame(rows)
            q.to_csv(os.path.join(out, name + ".csv"), index=False)
            f.write(f"\n## {title}\n\n{q.to_markdown(index=False, floatfmt='.4f')}\n")
    print("wrote c0-c5 and summary_checks.md to", a.out)


if __name__ == "__main__":
    main()
