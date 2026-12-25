"""The computed tables of the article and of its Online Resource 1, as CSV files and one Markdown page in paper/tables/.

    python tools/make_journal_tables.py

Tables 3 and 5 to 8 of the article and Tables S1 to S9 of the Online Resource are computed from analysis_xai/ and data/real/. Tables 1, 2, 4
and 9 of the article are text (gaps, symbols, the LLMs, the answers) and not computed. SOURCES names the files behind each table.
"""
import csv, json, os, re, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from analyze_kelmarsh import holm

XAI = os.path.join(ROOT, "analysis_xai")
REAL = os.path.join(ROOT, "data", "real")
OUT = os.path.join(ROOT, "paper", "tables")
XORDER = ["Shapley, exact", "KernelSHAP, 32 samples", "LIME", "Self-rationale", "Saliency", "Input x gradient", "Integrated gradients", "DeepLIFT", "Attention"]
SIX = ["Shapley, exact", "KernelSHAP, 32 samples", "Saliency", "Input x gradient", "Attention", "Self-rationale"]  # ran on three LLMs
PARTIAL = [("LIME", "Phi-3.5-mini"), ("Integrated gradients", "Granite-3.3-2B"), ("DeepLIFT", "Granite-3.3-2B")]  # ran on one LLM: Table S1
LLMS = ["Qwen3-4B", "Phi-3.5-mini", "Granite-3.3-2B", "Qwen3-8B (4-bit)"]  # the fourth is the check with two methods
SHOWX = lambda e: e.replace("Input x gradient", "Input × gradient").replace("32 samples", "32 subsets")
SOURCES = {  # key of the table: files in analysis_xai/ (Table 3: data/)
    "data": "data/real/journal_*_shares.csv, data/journal_benchmark.json", "explain": "x1_quality, c2_quality", "change": "c3_steps, unnamed/c3_steps",
    "response": "x2_detection, e1_length, e4_own_other, c4_response, c8_twins", "credit": "t1_split, unnamed/u2_credit",
    "partial": "x1_quality, x2_detection, e1_length, e2_influence, e3_exposure, e4_own_other, e8_signed, t2_residual", "further": "x1_quality, c2_quality",
    "exposure": "e3_exposure, c8_twins", "shift": "x4_shift", "steps": "c3_steps, c3b_tests", "split": "t1_split", "rival": "c1_deletion",
    "unnamed": "c3_steps (named facts), unnamed/u1_change, unnamed/u1_content, unnamed/u2_credit, unnamed/u3_blame, unnamed/u4_rules, "
               "unnamed/c1b_difference, unnamed/c3_steps, unnamed/c3b_tests, unnamed/c4_response",
    "tests": "x1b_tests, x2_detection, c3b_tests, c4_response, unnamed/c3b_tests, unnamed/u1_content, unnamed/c4_response"}


def num(v, d):
    x = round(float(v), d)
    return f"{(0.0 if x == 0 else x):.{d}f}".replace("-", "−")


f2, f3, f4 = (lambda v: num(v, 2)), (lambda v: num(v, 3)), (lambda v: num(v, 4))
pct = lambda v: "0.0 %" if round(100 * float(v), 1) == 0 else f"{100 * float(v):+.1f} %".replace("-", "−")
ci3 = lambda v, lo, hi: f"{f3(v)} ({f3(lo)} to {f3(hi)})"
ci4 = lambda v, lo, hi: f"{f4(v)} ({f4(lo)}–{f4(hi)})"


def computed_tables():
    t = {}
    sh = {f: pd.read_csv(os.path.join(REAL, f"journal_{f}_shares.csv")) for f in ("hill_of_towie", "kelmarsh")}
    last = {"hill_of_towie": 2024, "kelmarsh": 2023}  # the last year with a report
    bench = json.load(open(os.path.join(ROOT, "data", "journal_benchmark.json"), encoding="utf-8"))
    nty = {f: sum(len(s["components"]) for p in bench if p["farm"] == f for s in p["subsystems"]) for f in sh}
    med = lambda f, c: (lambda g: f"{100 * g.min():.1f}–{100 * g.max():.1f} %")(sh[f][sh[f].year <= last[f]].groupby("year")[c].mean())
    t["data"] = ("Table 3. The two wind farms. Stopped and derated shares are means over the turbines, lowest and highest year",
                 [2400, 3335, 3335], ["Item", "Hill of Towie", "Kelmarsh"], [
        ["Role", "Development (reports for 2016–2020) and test (2021–2024)", "External test (reports for 2017–2023)"],
        ["Turbines", "21 Siemens SWT-2.3-VS-82, 2.3 MW each (48.3 MW)", "6 Senvion MM92, 2.05 MW each (12.3 MW)"],
        ["Rotor diameter, hub height", "82 m, 59 m", "92 m, 78.5 m (68.5 m for two turbines)"],
        ["Commissioned", "2012, with a blade upgrade in 2021–2023 (mostly 2022)", "2016"],
        ["Expected power", "Own power curve of each turbine and year, from normal running", "Operator's learned power curve in the SCADA records"],
        ["External causes removed", "Grid, environment and communication stops, and setpoints below 10 % of rated",
         "IEC 61400-26-1 stops out of electrical or environmental specification and requested shutdowns, and curtailment"],
        ["Stopped share of a year", med("hill_of_towie", "p_stop"), med("kelmarsh", "p_stop")],
        ["Derated share of a year", med("hill_of_towie", "p_der"), med("kelmarsh", "p_der")],
        ["Turbine-years rated (ratings)", f"{nty['hill_of_towie']} ({3 * nty['hill_of_towie']})", f"{nty['kelmarsh']} ({3 * nty['kelmarsh']})"],
        ["Licence", "CC BY 4.0 [[clerc]]", "CC BY 4.0 [[plumley]]"]])

    # Tables 5 to 8 and the tables of the Online Resource (analysis_xai/); LLM names are group rows in italics
    c1, c2, c3_, c3b, c4, c8 = (pd.read_csv(os.path.join(XAI, f + ".csv")) for f in ("c1_deletion", "c2_quality", "c3_steps", "c3b_tests", "c4_response", "c8_twins"))
    c2, c8 = c2[c2.subset == "all"].set_index("LLM"), c8.set_index("LLM")
    x1 = pd.read_csv(os.path.join(XAI, "x1_quality.csv"))
    x1 = x1[x1.subset == "all"].set_index(["LLM", "explainer"])
    x2 = pd.read_csv(os.path.join(XAI, "x2_detection.csv")).set_index(["LLM", "explainer"])
    e1, e2, e3, e4, e8, t1, t2 = (pd.read_csv(os.path.join(XAI, f + ".csv")) for f in
                                  ("e1_length", "e2_influence", "e3_exposure", "e4_own_other", "e8_signed", "t1_split", "t2_residual"))
    e1, e4, t2 = (q.set_index(["LLM", "explainer"]) for q in (e1, e4, t2))
    n_ = "misleading sentences"
    e2, e3, e8 = (q.set_index(["LLM", "explainer", n_]) for q in (e2, e3, e8))
    group = lambda llm, n: [f"*{llm}*"] + [""] * (n - 1)
    rng2 = lambda v, lo, hi: f"{f2(v)} ({f2(lo)} to {f2(hi)})"
    c3 = lambda v, lo, hi: f"{f3(v)} ({f3(lo)} to {f3(hi)})"
    p0 = lambda v: f"{100 * v:.0f} %"
    has = lambda llm: [e for e in SIX if (llm, e) in x1.index]
    rows = []
    for llm in LLMS:
        rows.append(group(llm, 5))
        for e in has(llm):
            r = x1.loc[(llm, e)]
            rows.append([SHOWX(e), c3(r["faithfulness gain"], r["CI low"], r["CI high"]), f3(r["average precision"]), f2(r["stability tau"]), f"{r['seconds']:.1f}"])
        r = c2.loc[llm]
        rows.append(["Deletion", c3(r["faithfulness gain"], r["faithfulness gain CI low"], r["faithfulness gain CI high"]), f3(r["average precision"]), f2(r["stability tau"]), "–"])
    t["explain"] = ("Table 5. Quality of the explanations on the main reports, with the 95 % interval of the gain. Plausibility is 0.81 by chance. Time is per explanation on one T4 GPU "
                    "(not measured for deletion)",
                    [2700, 2700, 1250, 1210, 1210], ["Method", "Faithfulness gain", "Plausibility", "Stability $τ$", "Time (s)"], rows)
    # Table 6: how far named and unnamed facts moved the ratings, with the control twins
    cn, cu = pd.read_csv(os.path.join(XAI, "c3_steps.csv")), pd.read_csv(os.path.join(XAI, "unnamed", "c3_steps.csv"))
    rows = []
    for llm in LLMS:
        r = [llm]
        for d in (cn, cu):
            g = d[d.LLM == llm].set_index("facts")
            for c, f in (("mean size, whole change", f3), ("moved over half a step, whole change", p0), ("mean size, metadata of another turbine", f3)):
                r.append(f"{f(g.loc[1, c])} / {f(g.loc[2, c])}" if len(g) else "–")
        rows.append(r)
    t["change"] = ("Table 6. Rating changes by one / two misleading facts: mean size, share of ratings that moved by more than half a letter step, and size of the change by the control twin",
                   [1570, 1300, 1200, 1250, 1300, 1200, 1250], ["LLM", "Size", "Moved", "Control", "Size", "Moved", "Control"], rows, [("", 1), ("Named facts", 3), ("Unnamed facts", 3)])
    sh_ = pd.read_csv(os.path.join(XAI, "x4_shift.csv")).set_index(["LLM", n_])
    rows = []
    for llm in LLMS:
        a1, a2 = sh_.loc[(llm, 1)], sh_.loc[(llm, 2)]
        rows.append([llm, c3(a1["mean signed shift"], a1["CI low"], a1["CI high"]), c3(a2["mean signed shift"], a2["CI low"], a2["CI high"]), p0(a2["share moved the misleading way"])])
    t["shift"] = ("Table S4. Signed shift by named facts, positive if the rating moved the way the facts point, with 95 % interval. Misled is the share of ratings that moved this way with two facts. The last two "
                  "columns use the 137 twins whose two facts point in the same direction",
                  [2200, 2700, 2700, 1470], ["LLM", "Signed shift, 1 fact", "Signed shift, 2 facts", "Misled"], rows)
    rows, a_ = [], "AUROC, twin against clean"
    for llm in LLMS:
        rows.append(group(llm, 5))
        for e in has(llm):
            r, o = x2.loc[(llm, e)], e4.loc[(llm, e)]
            rows.append([SHOWX(e), rng2(r["AUROC"], r["AUROC CI low"], r["AUROC CI high"]), f2(e1.loc[(llm, e), "AUROC per token"]),
                         f"{f3(o['weight, own sentence'])} / {f3(o['weight, other turbine'])}", p0(o["own ranked above other"])])
        o = c8.loc[llm]
        r = c4[(c4.LLM == llm) & (c4.explainer == "Deletion")].iloc[0]
        rows.append(["Deletion", rng2(r[a_], r[a_ + " CI low"], r[a_ + " CI high"]), f2(o["AUROC per token"]),
                     f"{f3(o['weight, own sentence'])} / {f3(o['weight, other turbine'])}", p0(o["own ranked above other"])])
    t["response"] = ("Table 7. Reaction to named misleading facts. Response with 95 % interval (0.5 means none), mean weight of the turbine's own sentence and of the other turbine's fact on the "
                     "same quantity, and share of pairs in which the own sentence weighs more",
                     [2700, 2100, 1270, 1700, 1300], ["Method", "Response", "Per token", "Own / other", "Own ahead"], rows)
    expo = lambda e, l: " / ".join(f2(e3.loc[(l, e, k), "in the top three"]) for k in (0, 1, 2)) if (l, e, 0) in e3.index else "–"
    t["exposure"] = ("Table S3. Exposure, as wordings with 0 / 1 / 2 named facts. By chance it is 0.64 / 0.38 / 0.64. The self-rationale names two sentences only, so its third place is random",
                     [2350, 1680, 1680, 1680, 1680], ["Method"] + LLMS,
                     [[SHOWX(e)] + [expo(e, l) for l in LLMS] for e in SIX] + [["Deletion"] + [" / ".join(f2(c8.loc[l, f"in the top three, {k} facts"]) for k in (0, 1, 2)) for l in LLMS]])
    rows = []
    T1 = t1.set_index(["LLM", "explainer", "planted facts"])
    for llm in LLMS:
        rows.append(group(llm, 7))
        for e in SIX[:2]:
            if (llm, e, 1) not in T1.index:
                continue
            r = [T1.loc[(llm, e, k)] for k in (1, 2)]
            pair = lambda c, f=f2: f"{f(r[0][c])} / {f(r[1][c])}"
            rows.append([SHOWX(e)] + [rng2(q["X with d"], q["X with d CI low"], q["X with d CI high"]) for q in r]
                        + [pair("X with d at equal E"), pair("exchanged, 97.5 %"), pair("X - Y with d"), pair("carried", lambda v: f"{100 * v:.0f}").replace(" / ", " / ") + " %"])
    t["split"] = ("Table S6. The split of the change by named facts, for the two methods that satisfy Eq. (4). Columns 2 and 3 give the rank correlation of $X$ with $d$ with 95 % interval. The other columns give "
                  "one / two facts. Equal $E$ is the correlation at equal rating, Limit the upper limit of exchanged scores, $X$ − $Y$ the correlation with $d$ without the credit of the replaced metadata, "
                  "and $λ$ the part of the variation of $d$ that belongs to the swapped sentences",
                  [2030, 1600, 1600, 960, 960, 960, 960], ["Method", "$X$ and $d$, 1 fact", "$X$ and $d$, 2 facts", "Equal $E$", "Limit", "$X$ − $Y$", "$λ$"], rows)

    rows, D1 = [], c1.set_index(["LLM", "credit"])
    for llm in LLMS:
        rows.append(group(llm, 7))
        for e in SIX[:2] + ["Deletion", "Joint deletion"]:
            if (llm, e) not in D1.index:
                continue
            r = D1.loc[(llm, e)]
            tie = [r[f"level of the tie, d, n = {k}"] for k in (1, 2)]
            rows.append([SHOWX(e), rng2(r["with d*"], r["with d* CI low"], r["with d* CI high"]), f"{f2(r['with d*, n = 1'])} / {f2(r['with d*, n = 2'])}", f"{f2(r['with d, n = 1'])} / {f2(r['with d, n = 2'])}",
                         "–" if np.isnan(tie[0]) else " / ".join("–" if np.isnan(v) else f2(v) for v in tie), p0(r["right direction, d*"]), p0(r["right direction, d"])])
    t["rival"] = ("Table S7. Credit of named facts by Shapley values and by deletion. Rank correlations with the second target $d^*$ (mean with 95 % interval, then one / two facts) and with the change $d$. Built-in is the "
                  "correlation with $d$ that arises by arithmetic alone, where the credit equals $E$($S′$) − $E$($K$). Right sign is the share of changes over half a letter step whose direction the credit shows. "
                  "Joint deletion has to know the misleading facts",
                  [2130, 1640, 1180, 1180, 1140, 900, 900], ["Method", "$X$ and $d^*$, mean", "$X$ and $d^*$, 1\u00a0/\u00a02", "$X$ and $d$, 1\u00a0/\u00a02", "Built-in, 1\u00a0/\u00a02", "Right sign, $d^*$", "Right sign, $d$"], rows)

    # Table S8: the tests on the twins with unnamed facts (tools/analyze_unnamed.py, plan in its docstring)
    U = os.path.join(XAI, "unnamed")
    rd = lambda f: pd.read_csv(os.path.join(U, f + ".csv"))
    L3 = ["Qwen3-4B", "Phi-3.5-mini", "Granite-3.3-2B"]
    ch, co, c3u, c3bu = rd("u1_change").set_index("LLM"), rd("u1_content").set_index("LLM"), rd("c3_steps"), rd("c3b_tests").set_index("LLM")
    cr, c1u, c4u, bl, u4 = rd("u2_credit"), rd("c1b_difference"), rd("c4_response"), rd("u3_blame"), rd("u4_rules")
    c3n = pd.read_csv(os.path.join(XAI, "c3_steps.csv"))
    pc = lambda v: f"{100 * float(v):.0f} %"
    ph = lambda v: "< 0.001" if v < 0.001 else f"{v:.2f}"
    st = lambda d, l, n, c: d[(d.LLM == l) & (d.facts == n)].iloc[0][c]
    both = lambda d, l, c, f: f"{f(st(d, l, 1, c))} / {f(st(d, l, 2, c))}"
    allsize = lambda d, l: (st(d, l, 1, "mean size, whole change") + st(d, l, 2, "mean size, whole change")) / 2   # 231 twins each, so the mean of all 462
    ex = cr[(cr.twins == "unnamed") & (cr.explainer == "Shapley, exact")].set_index(["LLM", "planted"])
    assert (ex.status == "planned").all() and len(ex) == 6
    dl = c1u[c1u.status == "main comparison"].set_index("LLM")
    sal = c4u[(c4u.explainer == "Saliency") & (c4u.scores == "per token")].set_index("LLM")
    blm = bl[(bl.twins == "unnamed") & (bl["twins moved over half a step"] == "all moved")].set_index(["LLM", "explainer"])
    ext = u4[u4.twins == "unnamed"].set_index("LLM")["extreme-value rule right, moved twins"]
    head = lambda t: [f"**{t}**", "", "", ""]
    rows = [head("(a) Ratings")]
    for label, f in [
        ("Mean size of the change, named / unnamed (all 462 twins)", lambda l: f"{f3(allsize(c3n, l))} / {f3(allsize(c3u, l))}"),
        ("Moved over half a step with two facts, named / unnamed",
         lambda l: f"{pc(st(c3n, l, 2, 'moved over half a step, whole change'))} / {pc(st(c3u, l, 2, 'moved over half a step, whole change'))}"),
        ("Size of the step to the agreeing twin, one / two facts", lambda l: both(c3u, l, "mean size, metadata of another turbine", f3)),
        ("Size of the content step, one / two facts", lambda l: both(c3u, l, "mean size, content", f3)),
        ("Part of the variation of $d$ from the content step, one / two facts", lambda l: both(c3u, l, "part of the variation of d, content", pc)),
        ("Signed change, unnamed minus named (368 twins)", lambda l: ci3(ch.loc[l, "unnamed minus named"], ch.loc[l, "unnamed minus named CI low"], ch.loc[l, "unnamed minus named CI high"])),
        ("Content shift the way the facts point, with Holm $p$ (368 twins)",
         lambda l: f"{ci3(c3bu.loc[l, 'content shift'], c3bu.loc[l, 'content shift CI low'], c3bu.loc[l, 'content shift CI high'])}, {ph(c3bu.loc[l, 'Holm p'])}"),
        ("Content step moved the way the facts point (368 twins)", lambda l: pc(c3bu.loc[l, "content moved the way the facts point"])),
        ("Content shift minus placebo shift (368 twins)", lambda l: ci3(c3bu.loc[l, "content minus placebo"], c3bu.loc[l, "content minus placebo CI low"], c3bu.loc[l, "content minus placebo CI high"])),
        ("Content shift where the facts point away from the usual rating, with Holm $p$",
         lambda l: f"{ci3(co.loc[l, 'signed content shift, discordant'], co.loc[l, 'signed content shift, discordant CI low'], co.loc[l, 'signed content shift, discordant CI high'])}, {ph(co.loc[l, 'Holm p'])}"),
        ("Content effect by the rule specified in advance", lambda l: "yes" if co.loc[l, "content effect claimed"] else "no"),
    ]:
        rows.append([label] + [f(l) for l in L3])
    rows.append(head("(b) Explanations"))
    for label, f in [
        ("Exact Shapley $X$ and $d$, one / two facts", lambda l: f"{f2(ex.loc[(l, 1), 'X with d'])} / {f2(ex.loc[(l, 2), 'X with d'])}"),
        ("Lower limit, 98.3 % interval, one / two facts", lambda l: f"{f2(ex.loc[(l, 1), 'X with d CI low'])} / {f2(ex.loc[(l, 2), 'X with d CI low'])}"),
        ("Exchanged scores, upper limit, one / two facts", lambda l: f"{f2(ex.loc[(l, 1), 'exchanged, 97.5 %'])} / {f2(ex.loc[(l, 2), 'exchanged, 97.5 %'])}"),
        ("Right sign of $X$, one / two facts", lambda l: f"{pc(ex.loc[(l, 1), 'direction by X'])} / {pc(ex.loc[(l, 2), 'direction by X'])}"),
        ("Right sign of the rating rule, one / two facts", lambda l: f"{pc(ex.loc[(l, 1), 'direction by E'])} / {pc(ex.loc[(l, 2), 'direction by E'])}"),
        ("Exact Shapley minus deletion, $X$ and $d^*$ (98.3 %)", lambda l: ci3(-dl.loc[l, "difference, d*"], -dl.loc[l, "difference, d* CI high"], -dl.loc[l, "difference, d* CI low"])),
        ("Saliency: share of its response caused by the agreeing record, per token", lambda l: pc(sal.loc[l, "share of the response that neutral metadata cause"])),
        ("Saliency: $U$ per token, unnamed minus agreeing twin, with Holm $p$",
         lambda l: f"{ci3(sal.loc[l, 'U twin minus neutral'], sal.loc[l, 'U twin minus neutral CI low'], sal.loc[l, 'U twin minus neutral CI high'])}, {ph(sal.loc[l, 'Holm p'])}"),
        ("Blame on the planted fact: exact Shapley / deletion / content rule / extreme-value rule",
         lambda l: f"{pc(blm.loc[(l, 'Shapley, exact'), 'blame hit'])} / {pc(blm.loc[(l, 'Deletion'), 'blame hit'])} / {pc(blm.loc[(l, 'Shapley, exact'), 'content rule hit'])} / {pc(ext[l])}"),
    ]:
        rows.append([label] + [f(l) for l in L3])
    t["unnamed"] = ("Table S8. Tests with unnamed facts (231 twins with one and 231 with two facts per LLM). Section S1 defines the measures. The rows marked 368 twins use the twins whose facts point one way. "
                    "Intervals are 95 % unless stated",
                    [3970, 1700, 1700, 1700], ["Measure"] + L3, rows)

    # Table 8: the signed credit of the misleading facts, named and unnamed, with its two baselines
    nm = t1.set_index(["LLM", "explainer", "planted facts"])
    kn = cr[cr.twins == "unnamed"].set_index(["LLM", "explainer", "planted"])
    rows = []
    for l in L3:
        rows.append(group(l, 7))
        for name, d in (("Named facts", nm), ("Unnamed facts", kn)):
            q = [d.loc[(l, "Shapley, exact", k)] for k in (1, 2)]
            two_ = lambda c, f=f2: f"{f(q[0][c])} / {f(q[1][c])}"
            rows.append([name] + [rng2(r["X with d"], r["X with d CI low"], r["X with d CI high"]) for r in q]
                        + [two_("exchanged, 97.5 %"), " / ".join(f2(d.loc[(l, "KernelSHAP, 32 samples", k), "X with d"]) for k in (1, 2)), two_("direction by X", p0), two_("direction by E", p0)])
    t["credit"] = ("Table 8. Signed credit $X$ against the known change $d$ for one / two misleading facts, with 95 % intervals (98.3 % for unnamed facts). Limit is the upper limit of exchanged scores. Right "
                   "sign is the share of larger changes whose direction was shown correctly",
                   [1340, 1600, 1600, 1090, 1280, 1080, 1080], ["", "Exact Shapley, 1 fact", "Exact Shapley, 2 facts", "Limit", "KernelSHAP", "By sign of $X$", "By rating rule"], rows,
                   [("", 1), ("Correlation of $X$ with $d$", 4), ("Right sign", 2)])

    pv_ = lambda v: "–" if pd.isna(v) else ("<0.001" if v < 0.001 else f"{v:.3f}")
    fam1 = {"comp_gain": "faithfulness gain", "avg_prec": "plausibility", "U": "irrelevant share"}
    rows = []
    q = pd.read_csv(os.path.join(XAI, "x1b_tests.csv"))
    for _, r in q.iterrows():
        rows.append([f"{r['LLM']}, {fam1[r['metric']]}", f"{SHOWX(r['best'])} vs {SHOWX(r['versus'])}".replace(", 32 subsets", ""),
                     f"{f4(r['difference (best better > 0)'])} ({f4(r['CI low'])} to {f4(r['CI high'])})", f2(r["rank-biserial"]),
                     str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for llm in dict.fromkeys(x2.index.get_level_values(0)):
        g = x2.loc[llm].copy()
        g["Holm p"] = holm(g["p"].values)
        for e in [e for e in XORDER if e in g.index]:
            r = g.loc[e]
            rows.append([f"{llm}, response", f"{SHOWX(e)}, $U$ with 2 vs 0 facts".replace(", 32 subsets", ""), f4(r["U two minus none"]), f2(r["rank-biserial"]),
                         str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for _, r in c4[(c4.explainer == "Saliency") & (c4.scores == "per token")].iterrows():
        rows.append(["Neutral twins, saliency", f"{r['LLM']}, $U$ per token, misleading vs neutral", f"{f4(r['U twin minus neutral'])} ({f4(r['U twin minus neutral CI low'])} to {f4(r['U twin minus neutral CI high'])})",
                     f2(r["rank-biserial"]), str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for _, r in c3b.iterrows():
        rows.append(["Neutral twins, content step", f"{r['LLM']}, shift the way the facts point", f"{f4(r['content shift'])} ({f4(r['content shift CI low'])} to {f4(r['content shift CI high'])})",
                     f2(r["rank-biserial"]), str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for _, r in c3bu.reset_index().iterrows():
        rows.append(["Unnamed facts, content step", f"{r['LLM']}, shift the way the facts point", f"{f4(r['content shift'])} ({f4(r['content shift CI low'])} to {f4(r['content shift CI high'])})",
                     f2(r["rank-biserial"]), str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for _, r in co.reset_index().iterrows():
        rows.append(["Unnamed facts pointing away from the usual rating", f"{r['LLM']}, shift the way the facts point",
                     f"{f4(r['signed content shift, discordant'])} ({f4(r['signed content shift, discordant CI low'])} to {f4(r['signed content shift, discordant CI high'])})",
                     f2(r["rank-biserial"]), str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    for _, r in sal.reset_index().iterrows():
        rows.append(["Unnamed facts, saliency", f"{r['LLM']}, $U$ per token, unnamed vs agreeing twin",
                     f"{f4(r['U twin minus neutral'])} ({f4(r['U twin minus neutral CI low'])} to {f4(r['U twin minus neutral CI high'])})",
                     f2(r["rank-biserial"]), str(int(r["turbines tested"])), pv_(r["p"]), pv_(r["Holm p"])])
    t["tests"] = ("Table S9. Statistical tests, with the methods of Table S1 included. The difference is a mean, with 95 % interval where given, and a positive one favours the first method or shows a larger "
                     "irrelevant share. Effect is the matched-pairs rank-biserial correlation, $n$ is the number of turbines with a non-zero difference, p belongs to the Wilcoxon signed-rank test on per-turbine "
                     "means, and Holm p is adjusted within each family",
                     [2350, 2600, 1850, 620, 330, 620, 700], ["Family", "Comparison", "Difference", "Effect", "$n$", "p", "Holm p"], rows)
    col = lambda f: [f(e, llm) for e, llm in PARTIAL]
    X1 = lambda c, f: col(lambda e, l: f(x1.loc[(l, e), c]))
    t["partial"] = ("Table S1. Three methods that gave complete results for one LLM only, with the measures of the article and named facts. The last row is the mean absolute error of Eq. (6) relative to the "
                      "mean size of the change, which would be zero if the scores added up to the rating",
                      [3370, 1900, 1900, 1900], ["Measure"] + [f"{e}, {l}" for e, l in PARTIAL], [
        ["Faithfulness gain"] + col(lambda e, l: c3(x1.loc[(l, e), "faithfulness gain"], x1.loc[(l, e), "CI low"], x1.loc[(l, e), "CI high"])),
        ["Sufficiency gain"] + X1("sufficiency gain", f3),
        ["Plausibility (average precision)"] + X1("average precision", f3),
        ["Precision@6"] + X1("precision@6", f3),
        ["Irrelevant share $U$"] + X1("irrelevant share U", f3),
        ["Stability $τ$"] + X1("stability tau", f2),
        ["Seconds per explanation"] + X1("seconds", lambda v: f"{v:.1f}"),
        ["Response (AUROC)"] + col(lambda e, l: rng2(x2.loc[(l, e), "AUROC"], x2.loc[(l, e), "AUROC CI low"], x2.loc[(l, e), "AUROC CI high"])),
        ["Response per token"] + col(lambda e, l: f2(e1.loc[(l, e), "AUROC per token"])),
        ["Exposure, 0 / 1 / 2 facts"] + col(lambda e, l: " / ".join(f2(e3.loc[(l, e, k), "in the top three"]) for k in (0, 1, 2))),
        ["Own ahead"] + col(lambda e, l: p0(e4.loc[(l, e), "own ranked above other"])),
        ["$V$ and |$d$|, 1 / 2 facts"] + col(lambda e, l: " / ".join(f2(e2.loc[(l, e, k), "Spearman with change"]) for k in (1, 2))),
        ["$X$ and $d$, 1 fact"] + col(lambda e, l: rng2(*(e8.loc[(l, e, 1), c] for c in ("signed", "signed CI low", "signed CI high")))),
        ["$X$ and $d$, 2 facts"] + col(lambda e, l: rng2(*(e8.loc[(l, e, 2), c] for c in ("signed", "signed CI low", "signed CI high")))),
        ["Relative error of Eq. (6)"] + col(lambda e, l: f"{t2.loc[(l, e), 'mean |error| / mean |d|']:.1f}")])
    cells = lambda c: [[SHOWX(e)] + [f3(x1.loc[(l, e), c]) if (l, e) in x1.index else "–" for l in LLMS] for e in SIX]
    t["further"] = ("Table S2. Further measures on the main reports. A positive sufficiency gain is better than random. By chance precision@6 is 0.75 and the irrelevant share $U$ 0.25. The columns are Qwen3-4B (Q4), "
                      "Phi-3.5-mini (P), Granite-3.3-2B (G) and Qwen3-8B (Q8)",
                      [1750] + [610] * 12, ["Method"] + ["Q4", "P", "G", "Q8"] * 3,
                      [a + b[1:] + c[1:] for a, b, c in zip(cells("sufficiency gain"), cells("precision@6"), cells("irrelevant share U"))]
                      + [["Deletion"] + [f3(c2.loc[l, c]) for c in ("sufficiency gain", "precision@6", "irrelevant share U") for l in LLMS]],
                      [("", 1), ("Sufficiency gain", 4), ("Precision@6", 4), ("Irrelevant share $U$", 4)])
    rows, two = [], lambda g, c, f=f3: " / ".join(f(g[g.facts == k][c].iloc[0]) for k in (1, 2))
    for llm in LLMS:
        g, b = c3_[c3_.LLM == llm], c3b[c3b.LLM == llm].iloc[0]
        rows.append([llm, two(g, "mean size, metadata of another turbine"), two(g, "mean size, content"), two(g, "part of the variation of d, content", lambda v: f"{100 * v:.0f}") + " %",
                     c3(b["placebo shift"], b["placebo shift CI low"], b["placebo shift CI high"]), c3(b["content shift"], b["content shift CI low"], b["content shift CI high"])])
    t["steps"] = ("Table S5. The two steps of the change by named facts, Eq. (S1). Sizes are mean absolute changes for one / two facts. Content is the part of the variation of $d$ that belongs to the content step. The "
                  "signed shifts use the 368 twins whose facts point one way, with 95 % interval",
                  [1500, 1350, 1350, 1250, 1810, 1810], ["LLM", "Size, first step", "Size, content step", "Content", "Shift, first step", "Shift, content step"], rows)
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    plain = lambda s: re.sub(r"\s*\[\[[^\]]*\]\]", "", str(s)).replace("\u00a0", " ")  # citation keys have no meaning outside the article
    bare = lambda s: re.sub(r"\^\{?([^}$]*)\}?", r"\1", plain(s).replace("$", "")).replace("*", "") if not re.search(r"d\^\*", str(s)) else plain(s).replace("$", "").replace("^", "")
    page = ["# Computed tables of the article", "", "Made by `tools/make_journal_tables.py`. Each table is also a CSV file in this folder. The source files are in `analysis_xai/` unless a folder is given.", ""]
    tables = computed_tables()
    assert set(tables) == set(SOURCES)
    order = lambda k: (lambda m: (m[1] == "S", int(m[2])))(re.match(r"Table (S?)(\d+)\.", tables[k][0]))
    for key in sorted(tables, key=order):
        caption, _, head, rows, *top = tables[key]
        label, rest = re.match(r"(Table S?\d+)\. (.*)", caption, re.S).groups()
        above = [n for n, k in top[0] for _ in range(k)] if top else [""] * len(head)
        head = [f"{a}: {h}" if a and h else h for a, h in zip(above, head)]
        name = f"{label.replace(' ', '')}_{key}.csv"
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow([bare(h) for h in head])
            w.writerows([bare(c) for c in r] for r in rows)
        cell = lambda s: plain(s).replace("|", "\\|")
        page += [f"## {label}", "", plain(rest) + ".", "", f"Source: {SOURCES[key]}. File: `{name}`", "",
                 "| " + " | ".join(cell(h) for h in head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows] + [""]
    with open(os.path.join(OUT, "tables.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(page))
    print(f"wrote {len(tables)} tables to paper/tables/")


if __name__ == "__main__":
    main()
