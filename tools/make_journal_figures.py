"""Figures 1-6 of the journal article (Engineering Applications of Artificial Intelligence), written to paper/figures_eaai/ as PNG (for the
manuscript), FigN.pdf (vector) and FigN.tif (1000 dpi, RGB).

    python tools/make_journal_figures.py

Needs analysis_journal/ (tools/analyze_journal.py, then tools/analyze_journal_headroom.py) and data/real/journal_*.csv (tools/build_journal_benchmarks.py).
Fig. 1 method flowchart, Fig. 2 operating states and the UGF check, Fig. 3 explanation quality, Fig. 4 what the rating follows,
Fig. 5 explanation-aware bands against their controls, Fig. 6 power of the controlled test against the information in U. Series differ by
marker, hatching or line style as well as colour.
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import make_article_figures as F  # flowchart helpers and the look of the conference figures
from analyze_journal import boot_stat, within_rho

plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})

A = os.path.join(ROOT, "analysis_journal")
OUT = os.path.join(ROOT, "paper", "figures_eaai")
BLUE, RED, ORANGE, GREEN, PURPLE, GREY = F.BLUE, F.RED, F.ORANGE, F.GREEN, "#7b5ea7", "#6b6b6b"
FAMCOL = {"Shapley": GREEN, "gradient": BLUE, "internals": PURPLE, "self-explanation": RED}
FAMMARK = {"Shapley": "o", "gradient": "s", "internals": "D", "self-explanation": "^"}


def save(fig, name, n, dpi=500):
    """PNG for the manuscript; for submission a vector PDF (charts are line art) and an RGB TIFF at 1000 dpi without an alpha channel"""
    from PIL import Image
    fig.savefig(os.path.join(OUT, name), dpi=dpi, facecolor="white")
    fig.savefig(os.path.join(OUT, f"Fig{n}.pdf"), facecolor="white")
    tif = os.path.join(OUT, f"Fig{n}.tif")
    fig.savefig(tif, dpi=1000, facecolor="white", pil_kwargs={"compression": "tiff_lzw"})
    Image.open(tif).convert("RGB").save(tif, compression="tiff_lzw", dpi=(1000, 1000))
    plt.close(fig)


# ---------------------------------------------------------------- Fig. 1 flowchart
def fig_flow():
    W, H, XC, BW = 160.0, 176.0, 78.0, 112.0
    sc = 7.45 / 7.76  # 7.45 in = 189 mm
    F.FS = 10.5 * sc
    fig = plt.figure(figsize=(7.45, 7.45 * H / W))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    box = lambda y, h, s, **k: F.box(ax, y, h, s, **{"x": XC, "w": BW, **k})
    arrow = lambda y0, y1, x=XC: F.arrow(ax, (x, y0), (x, y1))
    side = lambda y, h, s: F.box(ax, y, h, s, x=147.5, w=23, lw=1.0, ls=(0, (3, 2)), fontsize=9 * sc, style="italic")
    g, y = 4.0, 1.5
    h = 15.0
    F.para(ax, y, h, "Two open wind-farm datasets, 10-min SCADA records\nHill of Towie: 21 Siemens SWT-2.3-VS-82, 2.3 MW, 2016–2025\n"
                     "Kelmarsh: 6 Senvion MM92, 2.05 MW, 2017–2024", x=XC, w=BW - 8)
    y1 = y + h; y = y1 + g; arrow(y1, y)
    h = 15.0
    box(y, h, "Operating states, Definition 1: $r$ = power / expected power\nstopped < 0.1, derated < 0.8, full ≥ 0.8\nstate shares of each turbine-year on plant-valid intervals")
    side(y, h, "Check: UGF,\nEqs. (1)–(3),\nagainst observed\navailability")
    y1 = y + h; y = y1 + g; arrow(y1, y)
    h = 11.5
    box(y, h, "Condition report of each turbine-year in three wordings: six measured\nfacts against fleet medians and two irrelevant sentences")
    y1 = y + h; y = y1 + g; arrow(y1, y)
    h = 11.5
    box(y, h, "LLM rating of each wording (Qwen3-4B): letter probabilities A–G\ngive the expected health $E$, Eq. (4)")
    y1 = y + h; y = y1 + g; arrow(y1, y)
    h = 15.0
    box(y, h, "Six explainers: exact Shapley values, KernelSHAP, saliency, input × gradient,\nattention, self-rationale; faithfulness, plausibility, stability, cost and\n"
              "the irrelevant share $U$ of every rating, Eqs. (5)–(7)")
    y1 = y + h
    y = y1 + g + 1
    xl, xr, wb = XC - 29, XC + 29, 52
    ax.plot([XC, XC], [y1, y1 + 2.5], color="black", lw=1.3)
    ax.plot([xl, xr], [y1 + 2.5, y1 + 2.5], color="black", lw=1.3)
    F.arrow(ax, (xl, y1 + 2.5), (xl, y))
    F.arrow(ax, (xr, y1 + 2.5), (xr, y))
    h = 15.0
    F.box(ax, y, h, "Widening by $U$, Eq. (9)\ncontrol: one $U$ for all wordings,\nsame mean band width", x=xl, w=wb)
    F.box(ax, y, h, "Audit gate, Definition 2\ncontrol: random removal\nof the same number", x=xr, w=wb)
    ax.add_patch(plt.Polygon([(xl - wb / 2, y), (xl + wb / 2, y), (xl + wb / 2, y + h), (xl - wb / 2, y + h)], closed=True, fc=F.PALE, ec="none", zorder=0))
    ax.add_patch(plt.Polygon([(xr - wb / 2, y), (xr + wb / 2, y), (xr + wb / 2, y + h), (xr - wb / 2, y + h)], closed=True, fc=F.PALE, ec="none", zorder=0))
    y1 = y + h
    y = y1 + g + 1
    ax.plot([xl, xl], [y1, y1 + 2.5], color="black", lw=1.3)
    ax.plot([xr, xr], [y1, y1 + 2.5], color="black", lw=1.3)
    ax.plot([xl, xr], [y1 + 2.5, y1 + 2.5], color="black", lw=1.3)
    F.arrow(ax, (XC, y1 + 2.5), (XC, y))
    h = 27.0
    box(y, h, "", lw=2.8)
    lines = ["EA-IT2-UGF (explanation-audited IT2 fuzzy UGF)", "•  link from $E$ to state probabilities, fitted on development years, Eq. (8)",
             "•  triangle per wording, Remark 1; footprint of uncertainty, Eq. (10)", "•  $\\alpha$-cut end points through the link and the UGF (Theorem 1)",
             "•  band at $\\alpha$ = 0.5 and Karnik–Mendel centroid"]
    for i, s in enumerate(lines):
        F.text(ax, XC if i == 0 else XC - BW / 2 + 3, y + 3.8 + 4.8 * i, s, ha="center" if i == 0 else "left", fontweight="bold" if i == 0 else "normal")
    y1 = y + h; y = y1 + g; arrow(y1, y)
    h = 15.0
    box(y, h, "Frozen evaluation on next-year states: Hill of Towie test years 2022–2025\nand Kelmarsh 2018–2024; baselines: persistence, history means and\n"
              "models of the same facts; width–miss loss, Eq. (11)")
    side(y, h, "independent\ntruth: next-\nyear states")
    y1 = y + h
    y = y1 + g + 2
    h = 11.5
    xs, wp = [XC - 39, XC, XC + 39], 35
    ax.plot([xs[0], xs[2]], [y1 + 2.5, y1 + 2.5], color="black", lw=1.3)
    ax.plot([XC, XC], [y1, y1 + 2.5], color="black", lw=1.3)
    for x, s in zip(xs, ["Turbine: band for next\nfull-output share", "Plant: availability\nband, 90% demand", "Decision: turbine to\noverhaul first, Eq. (12)"]):
        F.arrow(ax, (x, y1 + 2.5), (x, y))
        F.para(ax, y, h, s, x=x, w=wp, slant=2.5)
    print("flowchart bottom", y + h, "of", H)
    save(fig, "fig1_method.png", 1, dpi=400)
    F.FS = 10.5


# ---------------------------------------------------------------- Figs. 2-5: drawn at their printed width, so every text is at least 7.5 pt
PRINT = {"font.size": 8.5, "axes.titlesize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 7.5, "axes.labelsize": 8.5}
FULL, NARROW = 6.3, 5.1  # inches: 16 cm and 13 cm, the widths used in the manuscript
EX_ORDER = ["Shapley, exact", "KernelSHAP, 32 samples", "Self-rationale", "Saliency", "Input x gradient", "Attention"]  # the order of Tables 3 and 4
FAMNAME = {"Shapley": "Shapley values", "gradient": "Gradient", "internals": "Attention", "self-explanation": "Self-explanation"}


def fig_data():
    sh = {f: pd.read_csv(os.path.join(ROOT, "data", "real", f"journal_{f}_shares.csv")) for f in ("hill_of_towie", "kelmarsh")}
    pc = pd.concat([pd.read_csv(os.path.join(ROOT, "data", "real", f"journal_{f}_plant.csv")) for f in sh])
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 3, figsize=(FULL, 2.85), gridspec_kw={"width_ratios": [1.25, 1, 1.15]})
        for ax, (f, name, tag) in zip(axes[:2], [("hill_of_towie", "Hill of Towie", "(a)"), ("kelmarsh", "Kelmarsh", "(b)")]):
            m = sh[f].groupby("year")[["p_stop", "p_der"]].mean() * 100
            x = m.index.values
            ax.bar(x, m.p_stop, 0.72, color=RED, label="stopped")
            ax.bar(x, m.p_der, 0.72, bottom=m.p_stop, color=ORANGE, hatch="////", edgecolor="white", lw=0, label="derated")
            ax.set_xticks(x, [f"’{y % 100:02d}" for y in x], fontsize=7)
            ax.set_xlabel("Year")
            ax.set_ylim(0, 6.9)
            ax.set_title(f"{tag} {name}")
            if f == "hill_of_towie":
                ax.axvline(2021.5, color="black", lw=0.8, ls="--")
                ax.text(2018.9, 6.35, "development", ha="center", fontsize=7.5)
                ax.text(2023.6, 6.35, "test", ha="center", fontsize=7.5)
                ax.set_ylabel("Share of plant-valid intervals (%)")
                ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.62))
        ax = axes[2]
        for f, col, mk, name in [("hill_of_towie", BLUE, "o", "Hill of Towie"), ("kelmarsh", GREEN, "s", "Kelmarsh")]:
            p = pc[(pc.farm == f) & np.isclose(pc.level, 0.9)]
            ax.plot(p.year, p.A_ugf, color=col, marker=mk, ms=3.5, lw=1.2, label=f"{name}: UGF")
            ax.plot(p.year, p.A_obs, color=col, marker=mk, ms=3.5, lw=1.0, ls=":", mfc="white", label=f"{name}: observed")
        ax.set_xticks(range(2016, 2026, 3), [f"’{y % 100:02d}" for y in range(2016, 2026, 3)])
        ax.set_xlabel("Year")
        ax.set_ylabel("Availability at 90% demand")
        ax.set_title("(c) UGF against observed")
        h, l = ax.get_legend_handles_labels()
        fig.tight_layout(w_pad=0.8, rect=(0, 0.1, 1, 1))
        fig.legend(h, l, loc="lower right", ncol=2, bbox_to_anchor=(0.995, 0.0), handlelength=2.2, columnspacing=1.0, frameon=False)
        save(fig, "fig2_data.png", 2)


def fig_explainers():
    t = pd.read_csv(os.path.join(A, "rq1_explainers.csv"))
    t = t[t.subset == "all"].set_index("explainer").loc[EX_ORDER].reset_index()
    label = {"KernelSHAP, 32 samples": "KernelSHAP,\n32 subsets", "Input x gradient": "Input × gradient"}
    # (dx, dy, ha) in points, chosen so that no label covers a marker, an error bar or the chance line
    off = [{"Shapley, exact": (-6, 8, "right"), "KernelSHAP, 32 samples": (6, -14, "left"), "Self-rationale": (6, 3, "left"), "Saliency": (6, 3, "left"),
            "Input x gradient": (6, -2, "left"), "Attention": (6, -11, "left")},
           {"Shapley, exact": (6, 3, "left"), "KernelSHAP, 32 samples": (6, -14, "left"), "Self-rationale": (6, 3, "left"), "Saliency": (6, 1, "left"),
            "Input x gradient": (-6, -4, "right"), "Attention": (-6, -11, "right")}]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 2, figsize=(FULL, 3.05))
        for i, (ax, (col, xlab, tag)) in enumerate(zip(axes, [("seconds", "Seconds per explanation (log scale)", "(a)"), ("irrelevant share U", "Irrelevant share $U$", "(b)")])):
            for _, r in t.iterrows():
                fam = r["family"]
                g, lo, hi = r["faithfulness gain"], r["CI low"], r["CI high"]
                x = r[col]
                ax.errorbar(x, g, yerr=[[g - lo], [hi - g]], fmt=FAMMARK[fam], color=FAMCOL[fam], ms=5, capsize=2.2, lw=1)
                dx, dy, ha = off[i][r["explainer"]]
                ax.annotate(label.get(r["explainer"], r["explainer"]), (x, g), fontsize=7.5, xytext=(dx, dy), textcoords="offset points", ha=ha, va="center")
            ax.axhline(0, color=GREY, lw=0.7, ls="--")
            ax.set_xlabel(xlab)
            ax.set_title(tag)
            ax.grid(alpha=0.25, lw=0.5)
            ax.set_ylim(-0.018, 0.108)
        axes[0].set_xscale("log")
        axes[0].set_xlim(0.12, 600)
        axes[1].set_xlim(-0.03, 0.33)
        axes[1].axvline(0.25, color=GREY, lw=0.7, ls=":")
        axes[1].text(0.256, 0.045, "chance\n(2 of 8)", fontsize=7.5, color=GREY)
        axes[0].set_ylabel("Faithfulness gain over random")
        handles = [plt.Line2D([], [], ls="", marker=FAMMARK[f], color=FAMCOL[f], ms=5) for f in FAMNAME]
        fig.tight_layout(w_pad=1.2, rect=(0, 0.08, 1, 1))
        fig.legend(handles, list(FAMNAME.values()), title=None, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0),
                   handletextpad=0.3, columnspacing=1.4)
        save(fig, "fig3_explainers.png", 3)


def fig_follows():
    t = pd.read_csv(os.path.join(A, "turbine_years.csv"))
    subs = ["HoT development", "HoT test", "Kelmarsh"]
    pairs = [("E", "now_full", "Rating vs current year", BLUE, ""), ("E", "y_full", "Rating vs next year", ORANGE, "////"),
             ("now_full", "y_full", "Current vs next year (persistence)", GREY, "....")]
    with plt.rc_context(PRINT):
        fig, ax = plt.subplots(figsize=(NARROW, 2.95))
        w = 0.26
        for k, (a, b, name, col, hatch) in enumerate(pairs):
            for i, s in enumerate(subs):
                d = t[t.subset == s]
                v = within_rho(d, a, b)
                lo, hi = boot_stat(d, lambda x: within_rho(x, a, b), n=500)
                ax.bar(i + (k - 1) * w, v, w * 0.92, color=col, hatch=hatch, edgecolor="white", lw=0, label=name if i == 0 else None)
                ax.errorbar(i + (k - 1) * w, v, yerr=[[v - lo], [hi - v]], color="black", lw=0.9, capsize=2)
        ax.axhline(0, color="black", lw=0.7)
        ax.set_xticks(range(3), ["Hill of Towie\ndevelopment (105)", "Hill of Towie\ntest (84)", "Kelmarsh\n(42)"])
        ax.set_ylabel("Spearman correlation within\nfarm-year, full-output share")
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False, handlelength=1.6, columnspacing=1.0)
        ax.set_ylim(-0.45, 0.72)
        ax.grid(axis="y", alpha=0.25, lw=0.5)
        fig.tight_layout()
        save(fig, "fig4_follows.png", 4)


def fig_controls():
    tests = pd.read_csv(os.path.join(A, "rq2b_turbine_tests.csv"))
    tests["explainer"] = tests.explainer.str.replace("Input x gradient", "Input × gradient")
    order = [x.replace("Input x gradient", "Input × gradient") for x in EX_ORDER][::-1]  # Table 3 order from the top
    shown = [x.replace("32 samples", "32 subsets") for x in order]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 2, figsize=(FULL, 2.95), sharey=True)
        for ax, (comp, tag, xl) in zip(axes, [("it2_screen minus it2_screen_rand", "(a) Audit gate", "Gate minus matched random removal (%)"),
                                              ("it2_xai minus it2_const", "(b) Widening by $U$", "Widening minus width-matched widening (%)")]):
            for j, (sub, col, mk) in enumerate([("HoT test", BLUE, "o"), ("Kelmarsh", GREEN, "s")]):
                g = tests[(tests.comparison == comp) & (tests.subset == sub)].set_index("explainer").reindex(order)
                y = np.arange(len(order)) + (0.15 if j == 0 else -0.15)
                v, lo, hi = 100 * g["relative"].values, 100 * g["relative CI low"].values, 100 * g["relative CI high"].values
                ax.errorbar(v, y, xerr=[v - lo, hi - v], fmt=mk, color=col, ms=4, capsize=2.2, lw=1, label="Hill of Towie test" if j == 0 else "Kelmarsh")
            ax.axvline(0, color="black", lw=0.8, ls="--")
            ax.set_yticks(range(len(order)), shown)
            ax.set_xlabel(xl)
            ax.set_title(tag)
            ax.grid(alpha=0.25, lw=0.5)
        h, l = axes[0].get_legend_handles_labels()
        fig.tight_layout(w_pad=0.8, rect=(0, 0.07, 1, 1))
        fig.legend(h, l, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0))
        save(fig, "fig5_controls.png", 5)


def fig_power():
    """detection rate of the controlled test against the information that U carries about the wording error. Lines join the synthetic flags
    (omega < 1, 200 draws each); the oracle (omega = 1) is one test, a star at 1 if p < 0.05 and at 0 otherwise; ticks mark the real
    explainers. Panel (a) uses the within-turbine-year correlation (the gate's control is matched per turbine), panel (b) the farm-year one."""
    from matplotlib.lines import Line2D
    pw = pd.read_csv(os.path.join(A, "headroom_power.csv"))
    real = pd.read_csv(os.path.join(A, "headroom_real_flags.csv"))
    Y = "detected at p < 0.05"
    subs = [("HoT test", BLUE, "o"), ("Kelmarsh", GREEN, "s")]
    with plt.rc_context(PRINT):
        fig, axes = plt.subplots(1, 2, figsize=(FULL, 3.15), sharey=True)
        panels = [(axes[0], "gate", "Spearman within turbine-years", "(a) Gate against matched random removal", "Within-turbine correlation of $U$ with the wording error"),
                  (axes[1], "widening", "Spearman of U with the wording error", "(b) Widening against width-matched widening", "Farm-year correlation of $U$ with the wording error")]
        for ax, use, X, title, xl in panels:
            g0 = pw[pw.use == use]
            for setting, ls in zip(sorted(g0.setting.unique(), reverse=True), ("-", "--")):
                for sub, col, mk in subs:
                    g = g0[(g0.setting == setting) & (g0.subset == sub)].sort_values("w")
                    syn, orc = g[g.w < 1], g[g.w == 1]
                    ax.plot(syn[X], syn[Y], ls=ls, marker=mk, color=col, ms=3.5, lw=1.1)
                    dx = (0.0 if sub == "HoT test" else 0.08) + (0.0 if ls == "-" else 0.04)  # the oracles would sit on one point
                    ax.plot(orc[X] + dx, orc[Y], ls="none", marker="*", ms=8, mfc=col if ls == "-" else "white", mec=col, mew=1.0)
            for sub, col, mk in subs:
                r = real[(real.subset == sub) & real[X].notna()][X]
                ax.plot(r, np.full(len(r), -0.04 if sub == "HoT test" else -0.08), "|", color=col, ms=7, mew=1.2)
            ax.set_ylim(-0.12, 1.06)
            ax.set_xlim(-0.32, 1.17)
            ax.set_xlabel(xl)
            ax.set_title(title)
            ax.grid(alpha=0.25, lw=0.5)
        axes[0].set_ylabel("Detection rate (draws with $p$ < 0.05)")
        h = [Line2D([], [], color=BLUE, marker="o", ms=3.5, lw=1.1, label="Hill of Towie test"),
             Line2D([], [], color=GREEN, marker="s", ms=3.5, lw=1.1, label="Kelmarsh"),
             Line2D([], [], color="black", lw=1.1, ls="-", label="gate $q$ = 0.9; widening $λ$ = 4"),
             Line2D([], [], color="black", lw=1.1, ls="--", label="gate $q$ = 0.7"),
             Line2D([], [], color="black", ls="none", marker="*", ms=8, label="oracle, one test (open: $q$ = 0.7)"),
             Line2D([], [], color="black", ls="none", marker="|", ms=7, mew=1.2, label="real explainers")]
        fig.tight_layout(w_pad=0.8, rect=(0, 0.16, 1, 1))
        fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2)
        save(fig, "fig6_power.png", 6)


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_flow()
    fig_data()
    fig_explainers()
    fig_follows()
    fig_controls()
    fig_power()
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
