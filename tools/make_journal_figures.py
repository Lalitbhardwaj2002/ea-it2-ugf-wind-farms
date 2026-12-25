"""Figures of the article, written to paper/figures/ as PNG, FigN.eps (vector, fonts embedded) and FigN.tif (1000 dpi, RGB, LZW).
Arial lettering, 16 cm wide, no transparency (EPS has none).

    python tools/make_journal_figures.py

Needs analysis_xai/ (tools/analyze_xai_comparison.py, tools/analyze_xai_evidence.py, tools/analyze_twin_split.py, tools/analyze_twin_checks.py, tools/analyze_checks_more.py), the ratings of Qwen3-4B on
the twin reports and data/journal_benchmark_misleading.json (Fig. 2).
Fig. 1 the methodology (each row carries the number of its section), Fig. 2 one twin report with its explanations, Fig. 3 six methods and deletion
compared across LLMs (faithfulness, plausibility, response to misleading facts), Fig. 4 scores against the known change and its split, Fig. 5 which
ratings the misleading facts can move, Fig. S1 (Online Resource 1) weight of each sentence. The three methods that ran on one LLM only are in Table S1. Series differ by marker, hatching or line style as well as colour.
"""
import os, sys, textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import figure_helpers as F  # flowchart helpers and the common look of the figures
import analyze_xai_evidence as V

plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})

OUT = os.path.join(ROOT, "paper", "figures")
X = os.path.join(ROOT, "analysis_xai")
BLUE, RED, ORANGE, GREEN, PURPLE, GREY = F.BLUE, F.RED, F.ORANGE, F.GREEN, "#7b5ea7", "#6b6b6b"
XAI_ORDER = ["Shapley, exact", "KernelSHAP, 32 samples", "Saliency", "Input x gradient", "Attention", "Self-rationale"]
LLMS = ["Qwen3-4B", "Phi-3.5-mini", "Granite-3.3-2B", "Qwen3-8B (4-bit)"]  # the fourth is the check with two methods
LLM_STYLE = [(BLUE, "o"), (PURPLE, "D"), (GREEN, "^"), (ORANGE, "s")]
SHOW = lambda e: e.replace("32 samples", "32 subsets").replace("Input x gradient", "Input × gradient")
PRINT = {"font.size": 8.5, "axes.titlesize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 7.5, "axes.labelsize": 8.5}
FULL = 6.3  # inches: 16 cm, the width used in the manuscript, so every text is printed at least 7 pt


def save(fig, name, n, dpi=500):
    """PNG, a vector EPS (charts are line art) and an RGB TIFF at 1000 dpi without an alpha channel"""
    from PIL import Image
    fig.savefig(os.path.join(OUT, name), dpi=dpi, facecolor="white")
    fig.savefig(os.path.join(OUT, f"Fig{n}.eps"), facecolor="white")
    tif = os.path.join(OUT, f"Fig{n}.tif")
    fig.savefig(tif, dpi=1000, facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
    Image.open(tif).convert("RGB").save(tif, compression="tiff_lzw", dpi=(1000, 1000))
    plt.close(fig)


# ---------------------------------------------------------------- Fig. 1 flowchart
def fig_flow():
    """rectangles only; every row carries the number and the subject of its section, so no second numbering in steps"""
    W, H, XC, BW = 157.0, 142.0, 89.0, 132.0
    sc = 7.45 / 7.40
    F.FS = 10.5 * sc
    fig = plt.figure(figsize=(7.45, 7.45 * H / W))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    line = lambda a, b: ax.plot(a, b, color="black", lw=1.3)
    wb = 63.5
    xl, xr, g = XC - (BW - wb) / 2, XC + (BW - wb) / 2, 5.5

    def row(y, h, number, name):
        F.text(ax, 1.5, y + h / 2, f"{number}\n{name}", fontweight="bold", ha="left")

    def two(y, h, left, right):
        F.box(ax, y, h, left, x=xl, w=wb)
        F.box(ax, y, h, right, x=xr, w=wb)

    def down(y0, y1):
        for x in (xl, xr):
            F.arrow(ax, (x, y0), (x, y1))

    def merge(y0, y1):
        line([xl, xl], [y0, y0 + 2.6]); line([xr, xr], [y0, y0 + 2.6]); line([xl, xr], [y0 + 2.6, y0 + 2.6])
        F.arrow(ax, (XC, y0 + 2.6), (XC, y1))

    def split(y0, y1, xs):
        line([XC, XC], [y0, y0 + 2.6]); line([xs[0], xs[-1]], [y0 + 2.6, y0 + 2.6])
        for x in xs:
            F.arrow(ax, (x, y0 + 2.6), (x, y1))

    y, h = 1.0, 11.5
    F.box(ax, y, h, "Open operating records of two wind farms\nHill of Towie (21 turbines) and Kelmarsh (6 turbines), 231 turbine-years", x=XC, w=BW)
    y1 = y + h; y = y1 + g + 1; split(y1, y, (xl, xr))
    h = 24.0
    row(y, h, "2.1", "Reports")
    two(y, h, "", "")
    F.text(ax, xl, y + 4.6, "Main report $S$ = $K$ $\\cup$ $R$", fontweight="bold")
    F.text(ax, xl, y + 14.6, "six measured facts and two\nmetadata sentences, such as\nthe hub height")
    F.text(ax, xr, y + 4.6, "Twin report $S′$ = $K$ $\\cup$ $M$", fontweight="bold")
    F.text(ax, xr, y + 14.6, "metadata $R$ replaced by misleading\nfacts $M$, real values of another\nturbine, named or unnamed")
    y1 = y + h; y = y1 + g; down(y1, y)
    h = 11.0
    row(y, h, "2.2", "Rating")
    two(y, h, "The LLM rates the report:\n$E$($S$), with spread $σ$", "The same LLM rates\nthe twin: $E$($S′$)")
    y1 = y + h; y = y1 + g; down(y1, y)
    row(y, h, "2.3", "Explanation")
    two(y, h, "Six methods and deletion\nscore each sentence: $b_k$", "The same methods\nscore each sentence: $a_k$")
    y1 = y + h; y = y1 + g + 1; merge(y1, y)
    h = 22.0
    row(y, h, "2.4", "Split")
    F.box(ax, y, h, "", x=XC, w=BW, lw=2.2)
    F.text(ax, XC, y + 4.3, "Known change $d$ = $E$($S′$) − $E$($S$) = $X$ − $Y$ + $Q$   (Proposition 1)", fontweight="bold")
    F.text(ax, XC, y + 14.0, "$X$  credit of the misleading facts\n$Y$  credit of the replaced metadata\n$Q$  change of credit among the kept sentences (Proposition 2)")
    y1 = y + h; y = y1 + g + 1
    wp, h = 41.0, 30.0
    xs = [XC - (BW - wp) / 2, XC, XC + (BW - wp) / 2]
    split(y1, y, xs)
    row(y, h, "2.5", "Comparison")
    for x, t, b in zip(xs, ["Is a method\nfaithful?", "Does it show what the\nmisleading facts did?", "Which ratings\ncan move?"],
                       ["faithfulness gain,\nplausibility and\nstability on the\nmain reports", "irrelevant share $U$, and\nsigned credit $X$ against\nthe known change $d$",
                        "spread $σ$ of the main\nreport against a\nfixed threshold"]):
        F.box(ax, y, h, "", x=x, w=wp)
        F.text(ax, x, y + 6.2, t, fontweight="bold")
        F.text(ax, x, y + 20.2, b)
    print("flowchart bottom", y + h, "of", H)
    save(fig, "fig1_method.png", 1, dpi=400)
    F.FS = 10.5


# ---------------------------------------------------------------- Fig. 2 one report
def example():
    """the turbine-year shown in Fig. 2: the one whose wording with two misleading facts has irrelevant shares closest to their means over all
    such wordings (least sum of squared standardised deviations over the six explainers of Qwen3-4B)"""
    d = V.frames("Qwen3-4B", "results/journal/results/journal_shard", "results/misleading/results/misleading_shard")
    w = d[(d.reports == "control") & (d.n == 2)].copy()
    ms = [c for c in d.columns if c.startswith("s_") and V.A.NAME[c[2:]] in XAI_ORDER]
    ms = sorted(ms, key=lambda c: XAI_ORDER.index(V.A.NAME[c[2:]]))
    U = np.array([[s[i].sum() / s.sum() for s, i in zip(w[c], w.irr)] for c in ms]).T
    z = (U - U.mean(0)) / U.std(0)
    r = w.iloc[int(np.argmin((z ** 2).sum(1)))]
    twin = d[(d.reports == "main") & (d.key == r.key)].iloc[0]
    return r, twin, ms


def fig_example():
    r, twin, ms = example()
    order = np.argsort([["fault_stops", "stopped_h", "derated_pct", "gear_oil_t", "gen_bear_t", "transf_t", "irrelevant_a", "irrelevant_b"].index(c) for c in r.cue])
    M = np.array([100 * r[c][order] / r[c].sum() for c in ms]).T
    print("example", r.key, "E", round(r.E, 3), "main report", round(twin.E, 3), "positions", (order + 1).tolist())
    with plt.rc_context(PRINT):
        fig = plt.figure(figsize=(FULL, 3.1))
        ax = fig.add_axes([0.535, 0.01, 0.46, 0.88])
        ax.imshow(M, cmap="Blues", vmin=0, vmax=62, aspect="auto")
        for i in range(8):
            for j in range(len(ms)):
                ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=7.8, color="white" if M[i, j] > 38 else "black")
            t = r.text[order[i]]
            ax.text(-0.62, i, "\n".join(textwrap.wrap(t, 62)), ha="right", va="center", fontsize=7.1, style="italic" if i > 5 else "normal", linespacing=1.15)
        ax.axhline(5.5, color=RED, lw=1.4, ls="--")
        ax.set_yticks([])
        head = {"Shapley, exact": "Exact\nShapley", "KernelSHAP, 32 samples": "Kernel-\nSHAP", "Self-rationale": "Self-\nrationale", "Input x gradient": "Input ×\ngradient"}
        ax.set_xticks(range(len(ms)), [head.get(V.A.NAME[c[2:]], V.A.NAME[c[2:]]) for c in ms], fontsize=7.5)
        ax.xaxis.tick_top()
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        save(fig, "fig2_example.png", 2)
    return r, twin


# ---------------------------------------------------------------- Figs. 3-5 and S1
def rows_axis(ax, ex, first):
    ax.set_yticks(range(len(ex)), [SHOW(e) for e in ex])
    ax.set_ylim(-0.6, len(ex) - 0.4)
    ax.grid(axis="x", color="#ebebeb", lw=0.5)
    for i in range(len(ex) - 1):  # separators between explainers, so each marker reads with its own row
        ax.axhline(i + 0.5, color="0.75", lw=0.5)


def dots(ax, tab, col, lo, hi, ex, llms):
    n = len(llms)
    for j, llm in enumerate(llms):
        c, mk = LLM_STYLE[j]
        g = tab[tab.LLM == llm].set_index("explainer")
        for i, e in enumerate(ex):
            if e not in g.index or not np.isfinite(g.loc[e, col]):
                continue
            v = g.loc[e, col]
            err = None if lo is None else [[v - g.loc[e, lo]], [g.loc[e, hi] - v]]
            ax.errorbar(v, i - (j - (n - 1) / 2) * 0.19, xerr=err, fmt=mk, color=c, ms=3.6, capsize=1.8, lw=0.9)


def llm_legend(fig, llms, y=0.0):
    h = [plt.Line2D([], [], ls="-", marker=LLM_STYLE[j][1], color=LLM_STYLE[j][0], ms=4, lw=1) for j in range(len(llms))]
    fig.legend(h, llms, loc="lower center", ncol=len(llms), frameon=False, bbox_to_anchor=(0.5, y))


def fig_xai():
    q = pd.read_csv(os.path.join(X, "x1_quality.csv"))
    q = q[q.subset == "all"]
    d = pd.read_csv(os.path.join(X, "x2_detection.csv"))
    llms = LLMS
    c2, c4 = (pd.read_csv(os.path.join(X, f + ".csv")) for f in ("c2_quality", "c4_response"))
    c2, c4 = c2[c2.subset == "all"], c4[c4.explainer == "Deletion"]
    q = pd.concat([q, c2.rename(columns={"faithfulness gain CI low": "CI low", "faithfulness gain CI high": "CI high"})[["LLM", "explainer", "faithfulness gain", "CI low", "CI high", "average precision"]]])
    d = pd.concat([d, c4.rename(columns={"AUROC, twin against clean" + k: "AUROC" + k for k in ("", " CI low", " CI high")})[["LLM", "explainer", "AUROC", "AUROC CI low", "AUROC CI high"]]])
    ex = (XAI_ORDER[:2] + ["Deletion"] + XAI_ORDER[2:])[::-1]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 3, figsize=(FULL, 0.40 * len(ex) + 1.25), sharey=True, gridspec_kw={"width_ratios": [1.15, 0.85, 1.0]})
        for ax, (tab, col, lo, hi, xl, tag, ref, xlim) in zip(axes, [
                (q, "faithfulness gain", "CI low", "CI high", "Gain over random rankings", "(a) Faithfulness", 0.0, None),
                (q, "average precision", None, None, "Average precision", "(b) Plausibility", 0.8114, (0.70, 1.005)),
                (d, "AUROC", "AUROC CI low", "AUROC CI high", "AUROC of $U$", "(c) Response", 0.5, (0.32, 1.0))]):
            dots(ax, tab, col, lo, hi, ex, llms)
            ax.axvline(ref, color="black", lw=0.8, ls="--")
            if xlim:
                ax.set_xlim(*xlim)
            rows_axis(ax, ex, ax is axes[0])
            ax.set_xlabel(xl)
            ax.set_title(tag)
        fig.tight_layout(w_pad=0.6, rect=(0, 0.07, 1, 1))
        llm_legend(fig, llms)
        save(fig, "fig3_xai.png", 3)


def fig_facts():
    """weight of each sentence on the main reports, by explainer family and LLM"""
    f = pd.concat([pd.read_csv(os.path.join(X, n + ".csv")) for n in ("x8_fact_shares", "c6_facts")])
    llms = LLMS
    cues = [("fault_stops", "Fault stops"), ("stopped_h", "Stopped hours"), ("derated_pct", "Derated share"), ("gear_oil_t", "Gear oil temp."),
            ("gen_bear_t", "Gen. bearing temp."), ("transf_t", "Transformer temp."), ("hub_height", "Hub and rotor"), ("site_id", "Station, position")]
    short = {"Qwen3-4B": "Qwen3\n4B", "Qwen3-8B (4-bit)": "Qwen3\n8B", "Phi-3.5-mini": "Phi\n3.5", "Granite-3.3-2B": "Gran.\n3.3"}
    panels = [("(a) Shapley values", "Shapley, exact"), ("(b) Deletion", "Deletion"), ("(c) Self-rationale", "Self-rationale"), ("(d) Saliency", "Saliency")]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 4, figsize=(FULL, 2.9), sharey=True, gridspec_kw={"width_ratios": [4, 4, 4, 3]})
        for ax, (tag, e) in zip(axes, panels):
            cols = []
            for llm in llms:
                g = f[(f.LLM == llm) & (f.explainer == e)]
                if g.empty and e == "Shapley, exact":
                    g = f[(f.LLM == llm) & (f.explainer == "KernelSHAP, 32 samples")]
                if len(g):
                    cols.append((short[llm] + ("*" if e == "Shapley, exact" and "8B" in llm else ""), 100 * g.set_index("sentence")["mean share"].reindex([c for c, _ in cues]).values))
            M = np.array([c for _, c in cols]).T
            ax.imshow(M, cmap="Blues", vmin=0, vmax=48, aspect="auto")
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):
                    ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=8, color="white" if M[i, j] > 30 else "black")
            ax.axhline(5.5, color=RED, lw=1.4, ls="--")
            ax.set_xticks(range(len(cols)), [c for c, _ in cols], fontsize=7.5)
            ax.set_yticks(range(8), [t for _, t in cues])
            ax.tick_params(length=0)
            ax.set_title(tag)
            for s in ax.spines.values():
                s.set_visible(False)
        fig.tight_layout(w_pad=0.5)
        save(fig, "figS1_facts.png", "S1")


def fig_split():
    """twins with two misleading facts: (a) share of weight V against the size of the change, (b) signed credit X against the signed change; (c) part of
    the variation of the change that the swapped sentences carry themselves, for one and two misleading facts"""
    e2, e8, t1 = (pd.read_csv(os.path.join(X, f + ".csv")) for f in ("e2_influence", "e8_signed", "t1_split"))
    ex = XAI_ORDER[::-1]
    n = "misleading sentences"
    with plt.rc_context(PRINT):
        fig = plt.figure(figsize=(FULL, 3.75))
        gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.1], left=0.222, right=0.975, top=0.93, bottom=0.215, wspace=0.12)
        axes = [fig.add_subplot(gs[0, 0])]
        axes.append(fig.add_subplot(gs[0, 1], sharey=axes[0]))
        for ax, (tab, col, xl, tag) in zip(axes, [(e2[e2[n] == 2], "Spearman with change", "Correlation of $V$ with |$d$|", "(a) Share of weight"),
                                                  (e8[(e8[n] == 2) & e8.signed.notna()], "signed", "Correlation of $X$ with $d$", "(b) Signed credit")]):
            pre = "signed " if col == "signed" else ""
            dots(ax, tab, col, pre + "CI low", pre + "CI high", ex, LLMS)
            ax.axvline(0, color="black", lw=0.8, ls="--")
            rows_axis(ax, ex, ax is axes[0])
            ax.set_xlabel(xl)
            ax.set_title(tag)
            ax.set_xlim(-0.38, 0.74)
            ax.set_xticks([-0.25, 0, 0.25, 0.5], ["−0.25", "0", "0.25", "0.50"])
        axes[1].tick_params(labelleft=False)
        for i, e in enumerate(ex):
            if e in ("Saliency", "Attention", "Self-rationale"):
                axes[1].text(0.18, i, "no sign", ha="center", va="center", fontsize=7.5, color=GREY, style="italic")
        box = fig.add_subplot(gs[0, 2])
        pos = box.get_position()
        box.set_position([pos.x0 + 0.062, pos.y0, pos.width - 0.062, pos.height])
        ticks, y = [], 0.0
        for j, llm in enumerate(LLMS):
            e = "Shapley, exact" if len(t1[(t1.LLM == llm) & (t1.explainer == "Shapley, exact")]) else "KernelSHAP, 32 samples"
            for k in (1, 2):
                r = t1[(t1.LLM == llm) & (t1.explainer == e) & (t1["planted facts"] == k)].iloc[0]
                v, lo, hi = (100 * r["carried" + q] for q in ("", " CI low", " CI high"))
                box.barh(y, v, 0.72, color=LLM_STYLE[j][0], edgecolor=LLM_STYLE[j][0], lw=0.8)
                box.barh(y, 100 - v, 0.72, left=v, color="white", edgecolor=LLM_STYLE[j][0], lw=0.8, hatch="////")
                box.errorbar(v, y, xerr=[[v - lo], [hi - v]], fmt="none", ecolor="black", capsize=1.8, lw=0.9)
                ticks.append((y, f"{k} fact" + ("s" if k > 1 else "") + ("*" if e.startswith("Kernel") else "")))
                y += 0.85
            y += 0.45
        box.set_yticks([t for t, _ in ticks], [t for _, t in ticks], fontsize=7.5)
        box.invert_yaxis()
        box.set_xlim(0, 100)
        box.set_xlabel("Variation of $d$ (%)")
        box.set_title("(c) Split of $d$")
        h = [plt.Line2D([], [], ls="-", marker=LLM_STYLE[j][1], color=LLM_STYLE[j][0], ms=4, lw=1) for j in range(4)]
        fig.legend(h, LLMS, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.045))
        h = [plt.Rectangle((0, 0), 1, 1, fc=GREY, ec=GREY), plt.Rectangle((0, 0), 1, 1, fc="white", ec=GREY, hatch="////")]
        fig.legend(h, ["(c) swapped sentences, $λ$", "(c) kept sentences, 1 − $λ$"], loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.005))
        save(fig, "fig4_split.png", 4)


def fig_susceptible():
    """(a) correlation of the spread on the main report with the later change; (b) ratings moved by more than half a letter step above and
    below the median spread of the development years"""
    e5, b = pd.read_csv(os.path.join(X, "e5_susceptibility.csv")), pd.read_csv(os.path.join(X, "e5b_split.csv"))
    llms = LLMS
    subs = [("HoT development", "Hill of Towie\ndevelopment"), ("HoT test", "Hill of Towie\ntest"), ("Kelmarsh", "Kelmarsh")]
    s = e5[e5["known before"] == "Spread of the letters"]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 2, figsize=(FULL, 2.95), gridspec_kw={"width_ratios": [1.0, 1.25]})
        ax = axes[0]
        for j, llm in enumerate(llms):
            c, mk = LLM_STYLE[j]
            g = s[s.LLM == llm].set_index("subset").loc[[k for k, _ in subs]]
            v = g["Spearman with change"].values
            ax.errorbar(np.arange(3) + (j - 1.5) * 0.17, v, yerr=[v - g["CI low"], g["CI high"] - v], fmt=mk, color=c, ms=4, capsize=1.8, lw=0.9, label=llm)
        ax.axhline(0, color="black", lw=0.8, ls="--")
        ax.set_xticks(range(3), [t for _, t in subs], fontsize=7.5)
        ax.set_xlim(-0.5, 2.5)
        ax.set_ylabel("Spearman correlation of the\nspread $σ$ with the later change")
        ax.set_title("(a) Spread against change")
        ax.grid(axis="y", color="#ebebeb", lw=0.5)
        ax = axes[1]
        x, ticks = 0.0, []
        for sub, name in subs[1:]:
            start = x
            for j, llm in enumerate(llms):
                r = b[(b.LLM == llm) & (b.subset == sub)].iloc[0]
                ax.bar(x, 100 * r["moved, below"], 0.36, color="white", edgecolor=LLM_STYLE[j][0], lw=1.0, hatch="////")
                ax.bar(x + 0.38, 100 * r["moved, above"], 0.36, color=LLM_STYLE[j][0], edgecolor=LLM_STYLE[j][0], lw=1.0)
                x += 1.0
            ticks.append(((start + x - 1 + 0.38) / 2, name.replace("\n", " ")))
            x += 0.6
        ax.set_xticks([t for t, _ in ticks], [t for _, t in ticks])
        ax.set_ylabel("Ratings moved by more than\nhalf a letter step (%)")
        ax.set_title("(b) Split at the fixed median spread")
        ax.grid(axis="y", color="#ebebeb", lw=0.5)
        ax.set_axisbelow(True)
        ax.legend([plt.Rectangle((0, 0), 1, 1, fc="white", ec=GREY, hatch="////"), plt.Rectangle((0, 0), 1, 1, fc=GREY, ec=GREY)],
                  ["spread at or below", "spread above"], loc="upper center", ncol=2)
        ax.set_ylim(0, 72)
        fig.tight_layout(w_pad=0.8, rect=(0, 0.07, 1, 1))
        llm_legend(fig, llms)
        save(fig, "fig5_susceptible.png", 5)


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_flow()
    fig_example()
    fig_xai()
    fig_facts()
    fig_split()
    fig_susceptible()
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
