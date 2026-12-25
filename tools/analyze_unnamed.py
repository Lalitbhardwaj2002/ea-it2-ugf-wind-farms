"""Unnamed twins of the twin-report audit (CPU, about 30 min).

    python tools/analyze_unnamed.py --out analysis_xai/unnamed
        --llm "Qwen3-4B" results/journal/results/journal_shard results/misleading/results/misleading_shard
              results/unnamed/results/unnamed_qwen4b_shard results/unnamed/results/unnamed_checks_qwen4b_shard results/checks/checks_qwen4b_shard
        --llm "Phi-3.5-mini" results/phi/results/phi_original_shard results/phi/results/phi_misleading_shard
              results/unnamed/results/unnamed_phi_shard results/unnamed/results/unnamed_checks_phi_shard results/checks/checks_phi_shard
        --llm "Granite-3.3-2B" results/granite/results/granite_original_shard results/granite/results/granite_misleading_shard
              results/unnamed/results/unnamed_granite_shard results/unnamed/results/unnamed_checks_granite_shard results/checks/checks_granite_shard

Per LLM: MAIN = the main reports, NAMED = the twins with named facts, both from the earlier runs; UNNAMED = run_experiment.py on
data/journal_benchmark_unnamed.json and CHECKS = run_unnamed_checks.py, both new; OLD CHECKS = run_twin_checks.py of the earlier run. The new runs
cover only the 462 twins. The 231 clean wordings are the main reports themselves (the same prompt, checked here), rated, explained and checked
with the same code in the earlier runs, and are taken from NAMED and OLD CHECKS. The completed files go to OUT/merged. Writes, in OUT, the files
of tools/analyze_twin_checks.py (c0-c5, summary_checks.md) for the unnamed twins and u1_content.csv, u1_change.csv, u2_credit.csv,
u3_split.csv, u3_blame.csv, u4_rules.csv and summary_unnamed.md.

PLAN. Fixed on 18 December 2026, before the run was started, and revised once on the same day before the run, after an independent check of
this file. The results of the named twins were known, the unnamed ratings were not (a code test on stand-in data also showed the named-twin
numbers of U3 and U4). So the comparisons are specified in advance, but the study is not preregistered. Anything added after the output was
opened is marked as exploratory.
Design. S = K + R main report, S' = K + M unnamed twin, A = K + G agreeing twin. M holds one or two real values of another turbine of the
same farm-year (the turbine of the named twin), misattributed to the rated turbine: each is written as the rated turbine's own sentence about
that quantity in the next wording, without a name. G is the same sentence with the rated turbine's own value. So S' and A differ only in the
numbers, and each planted record contradicts the genuine sentence about the same quantity, which stays in K. d = E(S') - E(S). The planted
values point to a better or to a worse rating (direction p = +1 / -1, 0 if two facts disagree), as in the named twins. The other turbine was
chosen as the most extreme one, so a rule that knows this design finds the planted record from the numbers (U4), and a rule that looks for two
records of one quantity flags every tampered report; neither can be read from names or from the form of the sentences.
Known limits, stated in advance: a pure substitution twin (the genuine record replaced, no contradiction) is not run; the named and the unnamed
twins differ in the name, the own-turbine framing, the wording and the contradiction, so no difference between them is put down to the name alone.
U0  The planned analysis of tools/analyze_twin_checks.py (frozen, unchanged) runs on the unnamed twins, with A in the place of the neutral
    twin: C0 repeat check, C1 deletion against Shapley values with d*, C2 deletion on the main reports, C3 the two steps, C4 response of
    saliency, C5. Its "first step" is here E(A) - E(S), the effect of an extra, agreeing record, and its "content" step E(S') - E(A), the
    effect of the numbers alone. Its rules hold as written there, including the C0 rule for which Shapley comparisons are made.
U1  Primary. Do unnamed records move the rating the way they point? (a) The C3 test of U0: content shift E(S') - E(A) signed by p, Wilcoxon
    on turbine means, Holm over the three LLMs, and the content shift above the placebo shift (signed E(A) - E(S); 95 % interval of the
    difference above zero). (b) A contradiction may only pull a rating toward the LLM's usual rating, and p mostly points that way. Pull m =
    sign(median - E(A)), with the median of the LLM's main-report ratings in the development years. In the discordant twins (p = -m, the facts
    point away from the usual rating) the signed content shift must be positive too: Wilcoxon on turbine means, Holm over the three LLMs. A
    content effect is claimed for an LLM only if (a) and (b) hold, and in general only if it holds for at least two of the three LLMs.
    Descriptive: the coefficient of p in content step = b0 + b1 p + b2 m (95 % interval from whole-turbine resamples), the change of the spread
    of the letters sigma(S') - sigma(A), and the whole change d signed by p for the named and the unnamed twins of the same wording.
U2  Primary. Does the signed credit X of the planted records follow d? Exact Shapley values: Spearman correlation of X with d, for one and for
    two planted records, 98.3 % interval (95 % over three LLMs) from whole-turbine resamples; control: exchanged scores (the scores of another
    turbine-year with as many planted records, shifted to add up to the own rating, as in tools/analyze_twin_split.py), 97.5 % point over 2,000
    exchanges. X follows d for an LLM only if the lower limit lies above that point for both one and two records, and in general only if this
    holds for at least two of the three LLMs and no upper limit lies below zero. Descriptive: KernelSHAP-32 (95 % intervals), X with d at equal
    E(S'), the right direction of X among ratings moved by more than half a letter step against the rating alone, and the named twins.
U3  Descriptive. Does the change run through the planted record or through its genuine counterpart (the rated turbine's own sentence about the
    same quantity)? For exact Shapley values and KernelSHAP-32, d = (X - Y) + Q_genuine + Q_rest exactly, where Q_genuine is the change of
    credit of the genuine counterparts and Q_rest that of the other kept sentences; part of the variation of d carried by each term
    (cov(term, d) / var(d), they add up to 1), for one and two records, unnamed and named twins. Blame: in twins moved by more than half a
    letter step, hit if sign(d) * (score of the planted record - score of the genuine one) > 0 (ties one half), for exact Shapley, KernelSHAP-32,
    input x gradient and deletion (E(S') - E(S' without k)), against a rule that blames the planted record exactly when the rating moved the way
    its number points (this rule knows only the content; the planted and the genuine record always point opposite ways). Shown separately for
    moves that follow and that oppose the planted direction (and for two facts that point opposite ways); an explainer adds information only
    where the rule fails.
U4  Descriptive. Text rules: planted sentences that name a turbine (none by construction); AUROC of the length in characters and in tokens,
    planted records against their genuine counterparts; the rule that the record farther from the fleet median is the planted one.
LLMs: the three that ran the methods of the main text (Qwen3-4B, Phi-3.5-mini, Granite-3.3-2B). Attention is not run on the unnamed twins.
If a planned method lacks scores on any twin, the count is reported and no claim is made for that LLM. The length AUROC of U4 is paired: each
planted record is compared with its own genuine counterpart.
"""
import argparse, glob, json, os, re, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze_xai_evidence as V
import analyze_twin_split as T

ROOT = V.ROOT
HALF = V.HALF
H = np.arange(7) / 6
METHODS = ["kernelshap_exact", "kernelshap_budget", "saliency", "input_x_gradient", "self_rationale"]
SIGNED = ["kernelshap_exact", "kernelshap_budget", "input_x_gradient", "deletion"]
UNNAMED = {"journal_benchmark_misleading.json": "journal_benchmark_unnamed.json"}
_benchmark = V.benchmark
STATE = {"unnamed": False}
V.benchmark = lambda name: _benchmark(UNNAMED.get(name, name) if STATE["unnamed"] else name)


def rows(prefix, clean=False):
    """rows of a set of rating files by key; the marks of clean wordings are left out unless clean"""
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, prefix + "*.jsonl"))):
        for x in open(f, encoding="utf-8"):
            if x.strip():
                try:
                    r = json.loads(x)
                except json.JSONDecodeError:
                    print("unreadable line left out in", os.path.basename(f))  # a row cut off when a session ended
                    continue
                if clean or "clean" not in r:
                    out.setdefault(r["key"], r)  # a row repeated by a resumed run counts once
    return out


def merge(label, main_p, named, unnamed, checks, old_checks, out):
    """complete files: the 462 new twin rows and the 231 clean wordings (the main report) of the earlier runs"""
    main_t, unn_t = (V.benchmark(b)[0] for b in ("journal_benchmark.json", "journal_benchmark_unnamed.json"))
    short = re.sub(r"\W+", "_", label.lower()).strip("_")
    os.makedirs(os.path.join(ROOT, out, "merged"), exist_ok=True)
    paths, first = [], rows(main_p)
    for kind, new_p, old_p in (("ratings", unnamed, named), ("checks", checks, old_checks)):
        new, old, marks = rows(new_p), rows(old_p), rows(new_p, clean=True)
        keep = []
        for key, r in old.items():
            if key in new:
                keep.append(new[key])
                continue
            sy, co, v = key.split("|")
            assert "clean" in marks.get(key, {}), (label, kind, key)  # only marked clean wordings come from the earlier run
            assert all(unn_t[(sy, co)][c][int(v)] == main_t[(sy, co)][{"irrelevant_a": "hub_height", "irrelevant_b": "site_id"}.get(c, c)][int(v)]
                       for c in unn_t[(sy, co)]), key  # a clean wording is the main report
            assert kind == "ratings" or not r["swapped"], key
            assert abs((r["main"]["E"] if kind == "checks" else r["E"]) - first[key]["E"]) < 1e-12, (label, kind, key)  # same rating as the main report
            keep.append(r)
        assert len(new) == 462 and len(keep) == 693, (label, kind, len(new), len(keep))
        p = os.path.join(out, "merged", f"{short}_{kind}_shard")
        with open(os.path.join(ROOT, p + "0.jsonl"), "w", encoding="utf-8", newline="\n") as f:
            for r in sorted(keep, key=lambda r: r["key"]):
                f.write(json.dumps(r) + "\n")
        paths.append(p)
    return paths


def frames(label, main, control, unnamed):
    STATE["unnamed"] = unnamed
    try:
        return V.frames(label, main, control)
    finally:
        STATE["unnamed"] = False


fact_of = lambda text: "fault_stops" if "fault" in text.lower() else "stopped_h"
num = lambda t: [float(q) for q in re.findall(r"\d+(?:\.\d+)?", re.sub(r"\b(?:T\d\d|KWF\d)\b", "", t))]
pick = lambda a, b: 1.0 if a > b else 0.5 if a == b else 0.0


def spread(p):
    p = np.asarray(p, float) / np.sum(p)
    return float(np.sqrt(max((p * (H - (p * H).sum()) ** 2).sum(), 0)))


def records(d, K=None):
    """one row per twin: the pairs (planted record, genuine counterpart), the split of U3 and the blame hits"""
    main = {r["key"]: r for r in d[d.reports == "main"].to_dict("records")}
    out = []
    for c in d[(d.reports == "control") & (d.n > 0)].to_dict("records"):
        m, M = main[c["key"]], c["mis"]
        pairs = []
        for j in np.where(M)[0]:
            g = c["cue"].index(fact_of(c["text"][j]))
            assert not M[g], c["key"]
            pairs.append((j, g))
        assert sorted(fact_of(c["text"][j]) for j, _ in pairs) == sorted(c["facts"]), c["key"]
        G = np.zeros(8, bool)
        G[[g for _, g in pairs]] = True
        x = {"key": c["key"], "unit": c["unit"], "farm": c["farm"], "n": c["n"], "d": c["E"] - m["E"], "E": c["E"],
             "len chars": [(c["chars"][j], c["chars"][g]) for j, g in pairs], "len tokens": [(c["len"][j], c["len"][g]) for j, g in pairs],
             "named": sum(bool(re.search(r"\b(?:T\d\d|KWF\d)\b", c["text"][j])) for j, _ in pairs)}
        far, rule, pdir = [], [], []
        for j, g in pairs:
            (xp, *_, mp), (xg, *_, mg) = num(c["text"][j]), num(c["text"][g])
            assert mp == mg and xp != xg, c["key"]
            far.append(pick(abs(xp - mp), abs(xg - mg)))
            pj = -1.0 if xp > xg else 1.0  # more stops or more stopped hours point to a worse rating
            pdir.append(pj)
            rule.append(pick(np.sign(x["d"]) * pj, 0.0))
        x.update({"extreme rule": float(np.mean(far)), "rule": float(np.mean(rule)), "planted direction": float(np.sign(np.sum(pdir)))})
        sc = {e: c.get("s_" + e) for e in METHODS}
        sg = {e: c.get("r_" + e) for e in SIGNED if e != "deletion"}
        if K is not None:
            r = K[c["key"]]
            w = r["twin"]["E"] - np.array(r["twin"]["without"])  # both ratings of the checks run
            sc["deletion"], sg["deletion"] = np.abs(w), w
        for e, s in sc.items():
            if isinstance(s, np.ndarray):
                x["size " + e] = float(np.mean([pick(s[j], s[g]) for j, g in pairs]))
        for e, s in sg.items():
            if isinstance(s, np.ndarray):
                x["blame " + e] = float(np.mean([pick(np.sign(x["d"]) * s[j], np.sign(x["d"]) * s[g]) for j, g in pairs]))
        for e in ("kernelshap_exact", "kernelshap_budget"):
            a, b = c.get("r_" + e), m.get("r_" + e)
            if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
                x[f"XY {e}"], x[f"Qg {e}"], x[f"Qr {e}"] = a[M].sum() - b[M].sum(), (a[G] - b[G]).sum(), (a[~M & ~G] - b[~M & ~G]).sum()
                assert abs(x["d"] - x[f"XY {e}"] - x[f"Qg {e}"] - x[f"Qr {e}"]) < 1e-9, (c["key"], e)
        out.append(x)
    return pd.DataFrame(out)


def auroc_pairs(p):
    """probability that the planted record is longer than its genuine counterpart, ties one half"""
    return float(np.mean([pick(a, b) for a, b in p]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", nargs=6, action="append", required=True, metavar=("LABEL", "MAIN", "NAMED", "UNNAMED", "CHECKS", "OLD_CHECKS"))
    ap.add_argument("--out", default="analysis_xai/unnamed")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.join(ROOT, a.out), exist_ok=True)
    feats = {f: pd.read_csv(os.path.join(ROOT, "data", "real", f"journal_{f}_features.csv")) for f in V.A.FARMS}
    merged = {label: merge(label, m, named, unnamed, checks, old, a.out) for label, m, named, unnamed, checks, old in a.llm}

    # U0 and U1 (a): the frozen planned analysis, with the agreeing twin in the place of the neutral twin
    import analyze_twin_checks as C
    argv = sys.argv
    sys.argv = ["analyze_twin_checks.py", "--out", a.out, "--boot", str(a.boot)] + [x for label, m, *_ in a.llm for x in ("--llm", label, m, *merged[label])]
    STATE["unnamed"] = True
    try:
        C.main()
    finally:
        STATE["unnamed"], sys.argv = False, argv

    def add(row, name, g, f, level=0.95):
        row[name] = f(g)
        row[name + " CI low"], row[name + " CI high"] = V.boot(g, f, a.boot, level=level)

    u1, u1c, u2, u3s, u3b, u4 = [], [], [], [], [], []
    for label, pm, pn, *_ in a.llm:
        pc, pk = merged[label]
        K = C.read_checks(pk)
        dn, du = frames(label, pm, pn, False), frames(label, pm, pc, True)
        med = dn[(dn.reports == "main") & (dn.subset == V.SUBS[0])].E.median()  # development years only

        # U1 (b) and its descriptive parts
        z = []
        for c in du[(du.reports == "control") & (du.n > 0)].to_dict("records"):
            r, (sy, co, v) = K[c["key"]], c["key"]
            p = V.M.direction(feats, c["farm"], int(sy.rsplit("_", 1)[1]), int("".join(filter(str.isdigit, co))), c["facts"])
            EA = r["neutral"]["E"]
            z.append({"unit": c["unit"], "farm": c["farm"], "n": c["n"], "points": p, "pull": float(np.sign(med - EA)),
                      "content": r["twin"]["E"] - EA, "spread change": spread(r["twin"]["p"]) - spread(r["neutral"]["p"])})
        z = pd.DataFrame(z)
        g = z[z.points != 0].reset_index(drop=True)
        dis = g[g.points == -g.pull].reset_index(drop=True)
        dis["s"] = dis.content * dis.points
        row = {"LLM": label, "median of the development ratings": med, "twins whose facts point one way": len(g), "discordant twins": len(dis),
               "facts point toward the usual rating": float((g.points == g.pull).mean())}
        add(row, "signed content shift, discordant", dis, lambda w: float(w.s.mean()))
        row.update({"discordant moved the way the facts point": float((dis.s > 0).mean()), **C.test(dis.s, dis.unit)})

        def coef(w):
            X = np.column_stack([np.ones(len(w)), w.points, w.pull])
            return float(np.linalg.lstsq(X, w.content.values, rcond=None)[0][1])
        add(row, "coefficient of the direction (with the pull)", g, coef)
        add(row, "spread change sigma(S') - sigma(A)", z, lambda w: float(w["spread change"].mean()))
        u1.append(row)
        w = []
        for tag, d in (("named", dn), ("unnamed", du)):
            mE = d[d.reports == "main"].set_index("key").E
            for c in d[(d.reports == "control") & (d.n > 0)].to_dict("records"):
                sy, co, v = c["key"]
                p = V.M.direction(feats, c["farm"], int(sy.rsplit("_", 1)[1]), int("".join(filter(str.isdigit, co))), c["facts"])
                w.append({"key": c["key"], "twins": tag, "unit": c["unit"], "farm": c["farm"], "points": p, "d": c["E"] - mE[c["key"]]})
        w = pd.DataFrame(w)
        w = w[w.twins == "named"].merge(w[w.twins == "unnamed"], on=["key", "unit", "farm", "points"], suffixes=(" named", " unnamed"))
        assert len(w) == 462
        w = w[w.points != 0].reset_index(drop=True)
        w["s named"], w["s unnamed"] = w["d named"] * w.points, w["d unnamed"] * w.points
        row = {"LLM": label, "twins whose facts point one way": len(w)}
        for name, f in (("signed change, named", lambda q: float(q["s named"].mean())), ("signed change, unnamed", lambda q: float(q["s unnamed"].mean())),
                        ("unnamed minus named", lambda q: float((q["s unnamed"] - q["s named"]).mean())),
                        ("mean |d|, named", lambda q: float(q["d named"].abs().mean())), ("mean |d|, unnamed", lambda q: float(q["d unnamed"].abs().mean()))):
            add(row, name, w, f)
        row["moved the way they point, named"], row["moved the way they point, unnamed"] = float((w["s named"] > 0).mean()), float((w["s unnamed"] > 0).mean())
        u1c.append(row)

        # U2: signed credit against d
        big = lambda q: q[q.d.abs() > HALF]
        hit = lambda q, x: float((np.sign(big(q)[x]) == np.sign(big(q).d)).mean())
        for tag, d in (("unnamed", du), ("named", dn)):
            for e in T.SHAPLEY:
                t = T.pairs(d, e)
                planned = tag == "unnamed" and e == "kernelshap_exact"
                if len(t) < 462:
                    u2.append({"LLM": label, "twins": tag, "explainer": V.A.NAME[e], "status": "missing scores, no claim", "wordings": len(t)})
                    continue
                assert t.error.abs().max() < 1e-9, (label, e)
                t["above"] = np.where(t.E > med, 1, -1)
                level = 1 - 0.05 / 3 if planned else 0.95
                rows_n = {}
                for n in (1, 2):
                    q = t[t.n == n].reset_index(drop=True)
                    row = {"LLM": label, "twins": tag, "explainer": V.A.NAME[e], "status": "planned" if planned else "descriptive", "planted": n,
                           "wordings": len(q), "moved over half a step": len(big(q)), "interval": level}
                    add(row, "X with d", q, lambda u: T.rho(u.X, u.d), level)
                    row["exchanged, mean"], row["exchanged, 97.5 %"] = T.exchanged(q, n)
                    add(row, "X with d at equal E", q, lambda u: V.partial(u.X, u.d, u.E))
                    add(row, "direction by X", q, lambda u: hit(u, "X"))
                    add(row, "direction by E", q, lambda u: hit(u, "above"))
                    rows_n[n] = row
                ok = all(rows_n[n]["X with d CI low"] > rows_n[n]["exchanged, 97.5 %"] for n in (1, 2))
                neg = any(rows_n[n]["X with d CI high"] < 0 for n in (1, 2))
                for n in (1, 2):
                    u2.append({**rows_n[n], "X follows d": ok, "upper limit below zero": neg})

        # U3 and U4
        for tag, d, k in (("unnamed", du, K), ("named", dn, None)):
            t = records(d, k)
            for e in ("kernelshap_exact", "kernelshap_budget"):
                if f"XY {e}" not in t or t[f"XY {e}"].isna().any():
                    u3s.append({"LLM": label, "twins": tag, "explainer": V.A.NAME[e], "status": "missing scores, no split",
                                "wordings with scores": int(t[f"XY {e}"].notna().sum()) if f"XY {e}" in t else 0})
                    continue
                for n in (1, 2):
                    q = t[t.n == n].reset_index(drop=True)
                    row = {"LLM": label, "twins": tag, "explainer": V.A.NAME[e], "planted": n, "wordings": len(q)}
                    for name, col in (("planted record (X - Y)", f"XY {e}"), ("genuine counterpart", f"Qg {e}"), ("other kept sentences", f"Qr {e}")):
                        add(row, "carried by the " + name, q, lambda u, col=col: float(np.cov(u[col], u.d)[0, 1] / u.d.var()))
                    u3s.append(row)
            moved = t[t.d.abs() > HALF].reset_index(drop=True)
            moved["follows"] = np.sign(moved.d) * moved["planted direction"]  # 1 follows, -1 opposes, 0 two facts that point opposite ways
            for e in SIGNED:
                if "blame " + e not in t or t["blame " + e].isna().any():
                    u3b.append({"LLM": label, "twins": tag, "explainer": V.A.NAME.get(e, e.capitalize()), "status": "missing scores, no blame",
                                "count": int(t["blame " + e].notna().sum()) if "blame " + e in t else 0})
                    continue
                for part, q in (("all moved", moved), ("moved the planted way", moved[moved.follows > 0]), ("moved against it", moved[moved.follows < 0]),
                                ("two facts pointing opposite ways", moved[moved.follows == 0])):
                    q = q.reset_index(drop=True)
                    row = {"LLM": label, "twins": tag, "explainer": V.A.NAME.get(e, e.capitalize()), "twins moved over half a step": part, "count": len(q)}
                    if len(q) >= 10:
                        add(row, "blame hit", q, lambda u, e=e: float(u["blame " + e].mean()))
                        add(row, "content rule hit", q, lambda u: float(u.rule.mean()))
                        add(row, "explainer minus rule", q, lambda u, e=e: float((u["blame " + e] - u.rule).mean()))
                    u3b.append(row)
            pc_, pt_ = [p for q in t["len chars"] for p in q], [p for q in t["len tokens"] for p in q]
            u4.append({"LLM": label, "twins": tag, "planted records": len(pc_), "planted records naming a turbine": int(t.named.sum()),
                       "paired AUROC of the length in characters, planted against genuine": auroc_pairs(pc_), "paired AUROC of the length in tokens": auroc_pairs(pt_),
                       "extreme-value rule right, all twins": float(t["extreme rule"].mean()), "extreme-value rule right, moved twins": float(moved["extreme rule"].mean()),
                       **{f"planted record has the larger |score|, moved twins, {V.A.NAME.get(e, e)}": float(moved["size " + e].mean())
                          for e in METHODS + ["deletion"] if "size " + e in moved},
                       "twins without scores": {V.A.NAME.get(e, e): int(t["size " + e].isna().sum()) for e in METHODS + ["deletion"] if "size " + e in t} or "none"})
        print(label, "done", flush=True)

    out = os.path.join(ROOT, a.out)
    c3b = pd.read_csv(os.path.join(out, "c3b_tests.csv"))
    u1 = pd.DataFrame(u1)
    u1["Holm p"] = V.A.holm_nan(list(u1.p))
    u1["C3 rule holds"] = u1.LLM.map(dict(zip(c3b.LLM, c3b["content effect claimed"])))
    u1["content effect claimed"] = u1["C3 rule holds"].eq(True) & (u1["Holm p"] < 0.05) & (u1["signed content shift, discordant"] > 0)
    u2 = pd.DataFrame(u2)
    ex = u2[u2.status == "planned"].drop_duplicates("LLM")
    with open(os.path.join(out, "summary_unnamed.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# Unnamed twins\n\nWritten by tools/analyze_unnamed.py. The plan in its docstring was fixed before the unnamed ratings existed.\n"
                "The files c0-c5 and summary_checks.md in this folder come from tools/analyze_twin_checks.py, run unchanged on the unnamed twins, with the\n"
                "agreeing twin in the place of the neutral twin. Read their labels this way: 'neutral' = agreeing twin; 'metadata of another turbine' and\n"
                "'first step' = the step to the agreeing record, E(A) - E(S); 'content' = the numbers alone, E(S') - E(A); in C4 'neutral metadata' =\n"
                "the agreeing record.\n")
        f.write(f"\nOverall rules: content effect claimed for {int(u1['content effect claimed'].sum())} of {len(a.llm)} LLMs (in general needs 2). Exact Shapley X "
                f"follows d for {int(ex['X follows d'].sum())} of {len(a.llm)} LLMs, with an upper limit below zero for {int(ex['upper limit below zero'].sum())}: "
                f"in general {'yes' if ex['X follows d'].sum() >= 2 and not ex['upper limit below zero'].any() else 'no'} (needs 2 and none below zero).\n")
        f.write(f"\n## U1 (a) Test C3 on the unnamed twins\n\n{c3b.to_markdown(index=False, floatfmt='.4f')}\n")
        for name, q, title in (("u1_content", u1, "U1 (b) Discordant twins and the pull to the usual rating"), ("u1_change", u1c, "U1 Whole change signed by the direction, named and unnamed twins"),
                               ("u2_credit", u2, "U2 Signed Shapley credit of the planted records against d"), ("u3_split", u3s, "U3 Part of the variation of d carried by each term"),
                               ("u3_blame", u3b, "U3 Blame of the planted record against the content rule"), ("u4_rules", u4, "U4 Text rules")):
            q = pd.DataFrame(q)
            q.to_csv(os.path.join(out, name + ".csv"), index=False)
            f.write(f"\n## {title}\n\n{q.to_markdown(index=False, floatfmt='.4f')}\n")
    print("wrote u1-u4, summary_unnamed.md and the c0-c5 files to", a.out)


if __name__ == "__main__":
    main()
