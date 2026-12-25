"""Drawing helpers and the common look of the figures, used by tools/make_journal_figures.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

BLUE, RED, ORANGE, GREEN = "#1f6fa8", "#d14a5c", "#f0ad45", "#66a380"
plt.rcParams.update({"font.family": "Arial", "font.size": 10, "axes.linewidth": 0.8, "xtick.major.width": 0.8, "ytick.major.width": 0.8,
                     "axes.titlesize": 10.5, "axes.titlelocation": "left", "legend.frameon": False, "savefig.dpi": 500,
                     "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold"})
W, H, XC, BW, FS = 155.0, 179.0, 74.0, 100.0, 10.5


def text(ax, x, y, s, **k):
    k.setdefault("ha", "center")
    k.setdefault("va", "center")
    k.setdefault("fontsize", FS)
    k.setdefault("linespacing", 1.28)
    ax.text(x, y, s, **k)


def box(ax, y, h, s, x=XC, w=BW, lw=1.3, ls="-", **k):
    ax.add_patch(Rectangle((x - w / 2, y), w, h, fill=False, lw=lw, ls=ls, ec="black"))
    if s:
        text(ax, x, y + h / 2, s, **k)


def arrow(ax, *pts):
    for (x0, y0), (x1, y1) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x0, x1], [y0, y1], color="black", lw=1.3, solid_capstyle="butt")
    ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.5", lw=1.3, color="black", shrinkA=0, shrinkB=0))
