#!/usr/bin/env python3

"""
Plot every case in Output/ against the DNS, in one consistent style for the slides.

Input:   Output/<case>/{Cf_bottom.csv, profiles.csv, summary.csv}   (DNS + RANS cases)
Output:  Figures/
    Cf_wall.pdf            C_f along the impingement wall, 0 < x/B < 20
    profiles.pdf           <u_x>, k, -<u'v'> at x/B = 1, 5, 9
    anisotropy.pdf         <u'u'>/k, <v'v'>/k, <w'w'>/k at x/B = 1, 5, 9 (isotropic = 2/3)
    along_x.pdf            along the wall jet, x/B = 1..9: mixing per unit k, peak k, peak <u_x>
    point_quantities.txt   Cf_max, x_peak, x_R and their errors vs. DNS

Usage (from this folder):  python3 Plot_results.py
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

from export import export_figure, set_latex_style

HERE = Path(__file__).resolve().parent
# project root = first parent folder that holds Simulations/ (Report/ sits at a different depth
# in the shared repo, Documents/Report/, than in the local project, Report/)
REPO_ROOT = next(p for p in HERE.parents if (p / "Simulations").is_dir())
OUTPUT = REPO_ROOT / "Simulations" / "Post_Processing" / "Output"
FIGURES = HERE.parent / "figs"

# -- One fixed style per case, keyed by the case letter (a case keeps its look whatever else is plotted)
#    colour     = one per run: four distinct hues, dark enough to read on white
#    line style = wall treatment: dashed = wall functions (A, B), solid = wall-resolved (C, D)
WALL_FUNCTION = (0, (5, 2.5))
STYLE = {
    "A": {"color": "#E66100", "ls": WALL_FUNCTION, "lw": 1.5},   # k-epsilon, wall functions    (dark orange)
    "B": {"color": "#2166AC", "ls": WALL_FUNCTION, "lw": 1.5},   # SST, wall functions          (blue, same as C: both SST)
    "C": {"color": "#2166AC", "ls": "-",           "lw": 1.5},   # SST, wall-resolved           (blue)
    "D": {"color": "#1B7837", "ls": "-",           "lw": 1.5},   # EB-RSM, wall-resolved        (green)
}
LABELS = {
    "A": r"A: $k$-$\varepsilon$, WF",
    "B": r"B: SST, WF",
    "C": r"C: SST, WR",
    "D": r"D: EB-RSM, WR",
}
DNS_STYLE = {"color": "black", "marker": "o", "ms": 5, "mfc": "none", "ls": "none", "mew": 0.9}
DNS_LINE  = {"color": "black", "lw": 0.5, "alpha": 0.6}           # all DNS points, thin line

STATIONS = [1, 5, 9]                       # start / middle / end (all 1..9 are in Output/)
ANISOTROPY_STATIONS = [5, 9]               # as on the slides: wall jet developed (5) and decaying (9)
REPORT_FONT = 9                            # pt; report text is 11 pt, captions 10 pt
REPORT_DNS_STYLE = dict(DNS_STYLE, ms=3.5, mew=0.7)   # smaller DNS markers at report size
ALL_STATIONS = list(range(1, 10))          # along-x figure: every station

plt.rcParams.update({"font.size": 11, "axes.labelsize": 11, "xtick.labelsize": 11, "ytick.labelsize": 11,
                     "legend.fontsize": 11, "axes.linewidth": 0.8, "lines.linewidth": 1.8,
                     "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
                     "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
                     "mathtext.fontset": "cm"})
CM = 1 / 2.54


def export_report_fig(fig, filename, column="single", fontsize=11):
    export_figure(fig, filename, column=column, fontsize=fontsize)
    plt.close(fig)


def dns_markers(y, n=22):
    """
    Indices of ~n DNS points evenly spaced in y (the DNS grid is clustered at the walls,
    so taking every k-th point would hide the near-wall peaks).
    """
    targets = np.linspace(y.min(), y.max(), n)
    idx = [int(np.argmin(np.abs(y - yt))) for yt in targets]
    return np.unique(idx)


def read_csv(path):
    return np.genfromtxt(path, delimiter=",", names=True)


def rans_cases():
    """All case folders in Output/ except DNS, sorted A, B, C, D."""
    names = [p.name for p in OUTPUT.iterdir() if p.is_dir() and p.name != "DNS"]
    return sorted(names)


def ISO_LINE():
    """Legend handle for the isotropic value 2/3 (anisotropy plot)."""
    return matplotlib.lines.Line2D([], [], color="0.5", lw=0.8, ls="--")


def label(name):
    """C_SST_WR -> 'C: SST, wall-resolved'."""
    return LABELS[name[0]]


def legend_two_rows(fig, extra=None, fontsize=11, below=False):
    handles, labels = fig.axes[0].get_legend_handles_labels()
    entry = dict(zip(labels, handles))
    blank = matplotlib.lines.Line2D([], [], ls="none")
    raw_order = [("DNS", entry.get("DNS", blank)), (extra[0], extra[1]) if extra else ("", blank)]
    for letter in ["A", "C", "B", "D"]:
        name = LABELS[letter]
        raw_order.append((name, entry[name]) if name in entry else ("", blank))

    order = [(lbl, h) for lbl, h in raw_order if lbl]

    if below:
        fig.legend([h for _, h in order], [lbl for lbl, _ in order],
                   loc="upper center", bbox_to_anchor=(0.5, 0.02),
                   ncol=3, fontsize=fontsize,
                   columnspacing=1.0, labelspacing=0.3, borderaxespad=0.1,
                   handlelength=2.2)
    else:
        fig.legend([h for _, h in order], [lbl for lbl, _ in order],
                   loc="lower center", bbox_to_anchor=(0.5, 0.99),
                   ncol=3, fontsize=fontsize,
                   columnspacing=1.0, labelspacing=0.3, borderaxespad=0.1,
                   handlelength=2.2)


def legend_row(fig, cases, extra=None, fontsize=8):
    """
    Report: one legend row under the panels, in the fixed order DNS, A, B, C, D (+ extra).
    Built from the styles, so it does not depend on which panel carries the labels.
    """
    handles = [matplotlib.lines.Line2D([], [], **REPORT_DNS_STYLE)]
    labels  = ["DNS"]
    for name in cases:
        handles.append(matplotlib.lines.Line2D([], [], **STYLE[name[0]]))
        labels.append(label(name))
    if extra:
        handles.append(extra[1])
        labels.append(extra[0])
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=len(labels),
               fontsize=fontsize, columnspacing=1.4, handlelength=2.4, handletextpad=0.5, borderaxespad=0.0)


# -- Slide figures: one fixed canvas (twice the free area of the slide column, 10.9 x 7.8 cm) and
#    identical margins, NOT cropped to the content -> panels have the same size on every slide.
#    Layout only: data and axis limits are the same as in the report figures.
SLIDE_SIZE   = (21.8, 15.6)                                   # cm
SLIDE_LAYOUT = {"left": 0.075, "right": 0.80, "bottom": 0.09, "top": 0.94, "hspace": 0.38, "wspace": 0.12}
# anisotropy: x tick labels only on the bottom row, so the rows can sit closer (same panel widths)
# along-x: three panels across the full slide width (14.7 cm), legend row above -> 29.4 x 12.8 cm at twice size
ALONG_X_SLIDE_SIZE = (29.4, 12.8)
ALONG_X_LAYOUT     = {"left": 0.065, "right": 0.99, "bottom": 0.15, "top": 0.87, "wspace": 0.32}
SLIDE_LAYOUT_SHARED_X = {"left": 0.075, "right": 0.80, "bottom": 0.11, "top": 0.94, "hspace": 0.16, "wspace": 0.12}


def save_figure(fig, filename, layout):
    """Report: tight layout, cropped. Slides (layout given): fixed margins, full canvas kept."""
    if layout is None:
        fig.savefig(FIGURES / filename)
    else:
        fig.subplots_adjust(**layout)
        with matplotlib.rc_context({"savefig.bbox": "standard"}):
            fig.savefig(FIGURES / filename)


def save_legend(cases, filename, extra=None, fontsize=11):
    """
    Legend on its own (vertical list), for the slides: the figure keeps all its width for the
    panels and the legend is placed next to it in LaTeX.
    """
    fig = plt.figure(figsize=(6.9 * CM, 4.4 * CM))      # same canvas for every legend -> same text size on the slides
    handles = [matplotlib.lines.Line2D([], [], **DNS_STYLE)]
    labels  = ["DNS"]
    if extra:
        handles.append(extra[1])
        labels.append(extra[0])
    for name in cases:
        handles.append(matplotlib.lines.Line2D([], [], **STYLE[name[0]]))
        labels.append(label(name))
    fig.legend(handles, labels, loc="center left", bbox_to_anchor=(0.0, 0.5), ncol=1, fontsize=fontsize,
               handlelength=2.6, labelspacing=0.7, borderaxespad=0.0)
    with matplotlib.rc_context({"savefig.bbox": "standard"}):        # not cropped to the content
        fig.savefig(FIGURES / filename)
    plt.close(fig)


def save_legend_row(cases, filename, fontsize=11):
    """One-row legend on its own (DNS + runs), for a slide where the legend sits above the panels."""
    fig = plt.figure(figsize=(23 * CM, 0.9 * CM))
    handles = [matplotlib.lines.Line2D([], [], **DNS_STYLE)]
    labels  = ["DNS"]
    for name in cases:
        handles.append(matplotlib.lines.Line2D([], [], **STYLE[name[0]]))
        labels.append(label(name))
    fig.legend(handles, labels, loc="center", ncol=len(labels), fontsize=fontsize,
               handlelength=2.6, columnspacing=1.5, borderaxespad=0.0)
    fig.savefig(FIGURES / filename)                                  # cropped to the legend (only one such legend)
    plt.close(fig)


# ---------------------------------------------------------------- C_f along the wall
def plot_Cf(cases, column="single", fontsize=REPORT_FONT):
    set_latex_style(fontsize)
    fig, ax = plt.subplots(figsize=(3.5, 2.35))
    dns = read_csv(OUTPUT / "DNS" / "Cf_bottom.csv")
    near = dns_markers(dns["x"][dns["x"] < 2], 11)
    far  = dns_markers(dns["x"], 41)
    j    = np.unique(np.concatenate([near, far[dns["x"][far] >= 2.3]]))
    ax.plot(dns["x"], dns["Cf"], **DNS_LINE)
    ax.plot(dns["x"][j], dns["Cf"][j], label="DNS", **REPORT_DNS_STYLE)
    for name in cases:
        d = read_csv(OUTPUT / name / "Cf_bottom.csv")
        right = d["x"] > 0
        ax.plot(d["x"][right], d["Cf"][right], label=label(name), **STYLE[name[0]])
    ax.axhline(0, color="0.7", lw=0.5)
    ax.set_xlim(0, 20)
    ax.set_xticks([0, 5, 10, 15, 20])
    ax.set_xlabel(r"$x/B$")
    ax.set_ylabel(r"$C_f = \tau_w/\left( \frac{1}{2}\rho U_b^2 \right)$")
    ax.set_ylim(bottom=0)
    ax.grid(False)
    ax.legend(loc="upper right", fontsize=fontsize - 1, frameon=False, handlelength=2.4, labelspacing=0.3)

    export_report_fig(fig, "Cf_wall.pdf", column=column, fontsize=fontsize)


# ---------------------------------------------------------------- profiles
def plot_profiles(cases, fields, labels, stations, filename, width, height,
                  axes_cfg, legend=True, layout=None, column="double", fontsize=11):
    """
    One row per quantity, one column per station; y/B vertical (as in the DNS paper).
    Each row shares its x-axis, so the decay from station to station is visible.
    """
    set_latex_style(fontsize)
    nr, nc = len(fields), len(stations)
    fig, axes = plt.subplots(nr, nc, figsize=(width * CM, height * CM),
                             sharey=True, sharex="row", squeeze=False)
    dns  = read_csv(OUTPUT / "DNS" / "profiles.csv")
    data = {name: read_csv(OUTPUT / name / "profiles.csv") for name in cases}

    for r, (f, lab, cfg) in enumerate(zip(fields, labels, axes_cfg)):
        s = cfg["scale"]                                  # e.g. 100 -> axis shows 10^2 k
        for c, xB in enumerate(stations):
            ax = axes[r, c]
            m  = dns["xB"] == xB
            j  = dns_markers(dns["y"][m])
            ax.plot(s * dns[f][m], dns["y"][m], **DNS_LINE)
            ax.plot(s * dns[f][m][j], dns["y"][m][j], **DNS_STYLE,
                    label="DNS" if (r, c) == (0, 0) else None)
            for name in cases:
                d = data[name]
                m = d["xB"] == xB
                ax.plot(s * d[f][m], d["y"][m], **STYLE[name[0]],
                        label=label(name) if (r, c) == (0, 0) else None)
            ax.axvline(0, color="0.8", lw=0.5, zorder=0)
            ax.set_ylim(0, 2)
            ax.set_yticks([0, 1, 2])
            ax.set_xlim(cfg["lim"])
            ax.set_xticks(cfg["ticks"])
            ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
            if r == 0:
                ax.set_title(rf"$x/B={xB}$", pad=6)
            if c == 0:
                ax.set_ylabel(r"$y/B$")
        axes[r, nc - 1].text(1.06, 0.5, lab, transform=axes[r, nc - 1].transAxes,
                             ha="left", va="center")
    if legend:
        legend_two_rows(fig, fontsize=fontsize, below=True)
    if layout is None:
        fig.tight_layout(h_pad=1.0, w_pad=0.5)
        export_figure(fig, filename, column=column, fontsize=fontsize)
        plt.close(fig)
    else:
        save_figure(fig, filename, layout)
        plt.close(fig)


# ---------------------------------------------------------------- anisotropy
def plot_anisotropy(cases, stations, filename, width=18, height=6.0,
                    legend=True, layout=None, column="double", fontsize=REPORT_FONT):
    """
    Normal stresses divided by k: <u'u'>/k, <v'v'>/k, <w'w'>/k, one pair of panels per
    component (one panel per station), all in one row.
    Isotropic turbulence gives 2/3 (dashed line); dividing by k removes the
    "too little k" effect, so only the SHARING between directions is compared.
    """
    set_latex_style(fontsize)
    fields = ["uu", "vv", "ww"]
    names  = [r"$\langle u'u'\rangle/k$", r"$\langle v'v'\rangle/k$", r"$\langle w'w'\rangle/k$"]
    ns     = len(stations)
    # panel columns, with a narrow empty column between the components
    ratios = []
    for f in fields:
        ratios += [1] * ns + [0.35]
    ratios = ratios[:-1]
    fig = plt.figure(figsize=(width * CM, height * CM))
    gs  = fig.add_gridspec(1, len(ratios), width_ratios=ratios, wspace=0.08)
    dns  = read_csv(OUTPUT / "DNS" / "profiles.csv")
    data = {name: read_csv(OUTPUT / name / "profiles.csv") for name in cases}

    first = None
    pairs = []
    for g, (f, nm) in enumerate(zip(fields, names)):
        pair = []
        for c, xB in enumerate(stations):
            ax = fig.add_subplot(gs[0, g * (ns + 1) + c], sharey=first)
            first = first or ax
            pair.append(ax)
            m  = (dns["xB"] == xB) & (dns["k"] > 0)
            j  = dns_markers(dns["y"][m], 16)
            ax.plot(dns[f][m] / dns["k"][m], dns["y"][m], **DNS_LINE)
            ax.plot(dns[f][m][j] / dns["k"][m][j], dns["y"][m][j], **REPORT_DNS_STYLE)
            for name in cases:
                d = data[name]
                m = (d["xB"] == xB) & (d["k"] > 1e-8)          # skip the wall point (k = 0)
                ax.plot(d[f][m] / d["k"][m], d["y"][m], **STYLE[name[0]])
            ax.axvline(2.0 / 3.0, color="0.5", lw=0.8, ls="--", zorder=0)
            ax.set_xlim(0, 1.4)
            ax.set_xticks([0.5, 1.0])                     # no 0: keeps the corner free
            ax.set_ylim(0, 2)
            ax.set_yticks([0, 1, 2])
            ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
            ax.set_title(rf"$x/B={xB}$", pad=3, fontsize=fontsize - 1)
            ax.grid(False)
            if g == 0 and c == 0:
                ax.set_ylabel(r"$y/B$")
            else:
                ax.tick_params(labelleft=False)
        pairs.append((pair, nm))
    # fixed margins (figure fractions): panels, then the component names, then the legend row
    fig.set_size_inches(6.5, 6.5 * height / width)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.91, bottom=0.30)
    for pair, nm in pairs:                               # component name centred under its pair of panels
        left, right = pair[0].get_position(), pair[-1].get_position()
        fig.text((left.x0 + right.x1) / 2, 0.175, nm, ha="center", va="center")
    if legend:
        legend_row(fig, cases, extra=("isotropic, 2/3", ISO_LINE()), fontsize=fontsize - 1)
        fig.legends[0].set_bbox_to_anchor((0.5, 0.045))
        fig.legends[0].set_loc("center")
    fig.savefig(FIGURES / filename, bbox_inches="tight", pad_inches=0.01)
    print(f"Saved figure: {FIGURES / filename}")
    plt.close(fig)


# ---------------------------------------------------------------- along the wall jet
def along_x(name):
    """
    One number per station x/B = 1..9 (from the profiles):
        ratio : |-<u'v'>| / k at the strongest mixing (most negative -<u'v'>, above the wall-jet peak)
        k_peak: largest k across the channel (shear-layer turbulence), x 10^2
        u_peak: largest <u_x> across the channel (wall-jet speed)
    """
    d = read_csv(OUTPUT / name / "profiles.csv")
    ratio, k_peak, u_peak = [], [], []
    for xB in ALL_STATIONS:
        m  = d["xB"] == xB
        uv = d["minus_uv"][m]
        k  = d["k"][m]
        i  = np.argmin(uv)
        ratio.append(-uv[i] / k[i])
        k_peak.append(100 * k.max())
        u_peak.append(d["Ux"][m].max())
    return np.array(ratio), np.array(k_peak), np.array(u_peak)


def plot_along_x(cases, filename, width=33, height=10,
                 legend=True, layout=None, column="double", fontsize=REPORT_FONT):
    """
    The story along the wall jet, read left to right:
    1. how much mixing each unit of turbulence gives (|<u'v'>|/k; shear layers ~0.3)
    2. how fast the shear-layer turbulence builds up (peak k)
    3. how fast the wall jet slows down (peak <u_x>)
    """
    set_latex_style(fontsize)
    fig, axes = plt.subplots(1, 3, figsize=(width * CM, height * CM))
    x = np.array(ALL_STATIONS)
    for name in ["DNS"] + cases:
        values = along_x(name)
        for ax, v in zip(axes, values):
            if name == "DNS":
                ax.plot(x, v, **DNS_LINE)
                ax.plot(x, v, **REPORT_DNS_STYLE, label="DNS" if ax is axes[0] else None)
            else:
                ax.plot(x, v, **STYLE[name[0]], label=label(name) if ax is axes[0] else None)

    ylabels = [r"$|\langle u'v'\rangle|\,/\,k$", r"peak $10^2\,k/U_b^2$", r"peak $\langle u_x\rangle/U_b$"]
    limits  = [(0.15, 0.5), (0, 7.5), (0.4, 1.2)]
    for ax, yl, lim in zip(axes, ylabels, limits):
        ax.set_ylabel(yl)
        ax.set_xlabel(r"$x/B$")
        ax.set_xlim(1, 9)
        ax.set_xticks(x)
        ax.set_ylim(lim)
        ax.grid(False)

    if legend:
        legend_row(fig, cases, fontsize=fontsize - 1)
        fig.legends[0].set_loc("lower center")
        fig.legends[0].set_bbox_to_anchor((0.5, 0.0))
    if layout is None:
        # fixed margins at the printed width: panels, x labels, then the legend row just below
        fig.set_size_inches(6.5, 6.5 * height / width)
        fig.subplots_adjust(left=0.07, right=0.99, top=0.97, bottom=0.36, wspace=0.32)
        fig.savefig(FIGURES / filename, bbox_inches="tight", pad_inches=0.03)
        print(f"Saved figure: {FIGURES / filename}")
        plt.close(fig)
    else:
        save_figure(fig, filename, layout)
        plt.close(fig)


# ---------------------------------------------------------------- point quantities
def point_table(cases):
    dns = read_csv(OUTPUT / "DNS" / "summary.csv")
    lines = [f"{'case':<12}{'Cf_max':>9}{'err %':>8}{'x_peak':>8}{'dx':>7}{'x_R':>7}{'err %':>8}"]
    lines.append(f"{'DNS':<12}{float(dns['Cf_max']):9.5f}{'':>8}{float(dns['x_peak']):8.3f}{'':>7}"
                 f"{float(dns['x_R_right']):7.1f}{'':>8}")
    for name in cases:
        s = read_csv(OUTPUT / name / "summary.csv")
        err_cf = 100 * (float(s["Cf_max"]) - float(dns["Cf_max"])) / float(dns["Cf_max"])
        dx     = float(s["x_peak"]) - float(dns["x_peak"])
        err_xr = 100 * (float(s["x_R_right"]) - float(dns["x_R_right"])) / float(dns["x_R_right"])
        lines.append(f"{name:<12}{float(s['Cf_max']):9.5f}{err_cf:8.1f}{float(s['x_peak']):8.3f}"
                     f"{dx:7.3f}{float(s['x_R_right']):7.2f}{err_xr:8.0f}")
    text = "\n".join(lines)
    (FIGURES / "point_quantities.txt").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    FIGURES.mkdir(exist_ok=True)
    cases = rans_cases()
    print("cases:", ", ".join(cases))

    profile_fields = ["Ux", "k", "minus_uv"]
    profile_labels = [r"$\langle u_x\rangle/U_b$", r"$10^2\,k/U_b^2$", r"$-10^2\,\langle u'v'\rangle/U_b^2$"]
    profile_axes   = [{"scale": 1,   "lim": (-0.4, 1.3), "ticks": [0, 0.5, 1]},
                      {"scale": 100, "lim": (0, 7),      "ticks": [0, 2, 4, 6]},
                      {"scale": 100, "lim": (-2.8, 0.6), "ticks": [-2, -1, 0]}]

    # -- report: all runs, legend on top
    plot_Cf(cases)
    # profiles.pdf (u_x, k, -u'v' at x/B = 1, 5, 9) is not used in the report; uncomment to regenerate
    # plot_profiles(cases, profile_fields, profile_labels, STATIONS, "profiles.pdf",
    #               width=18, height=15.5, axes_cfg=profile_axes, column="double", fontsize=11)
    plot_anisotropy(cases, ANISOTROPY_STATIONS, "anisotropy.pdf", width=18, height=5.0)
    plot_along_x(cases, "along_x.pdf", width=10, height=2.6)

    # -- slides: wide format (slide is 16:9), no legend on the figure (saved separately);
    #    profiles split into two clicks,
    #    wall functions (A, B) then wall-resolved (C, D), on identical axes
    # wall_functions = [name for name in cases if name[0] in "AB"]
    # wall_resolved  = [name for name in cases if name[0] in "CD"]
    # plot_profiles(wall_functions, profile_fields, profile_labels, STATIONS, "profiles_AB_slide.pdf",
    #               *SLIDE_SIZE, axes_cfg=profile_axes, legend=False, layout=SLIDE_LAYOUT)
    # plot_profiles(wall_resolved, profile_fields, profile_labels, STATIONS, "profiles_CD_slide.pdf",
    #               *SLIDE_SIZE, axes_cfg=profile_axes, legend=False, layout=SLIDE_LAYOUT)
    # save_legend(wall_functions, "legend_AB_slide.pdf")
    # save_legend(wall_resolved, "legend_CD_slide.pdf")
    # plot_anisotropy(cases, STATIONS, "anisotropy_slide.pdf", *SLIDE_SIZE, legend=False, layout=SLIDE_LAYOUT_SHARED_X)
    # save_legend(cases, "legend_anisotropy_slide.pdf", extra=("isotropic, 2/3", ISO_LINE()))
    # plot_along_x(cases, "along_x_slide.pdf", *ALONG_X_SLIDE_SIZE, legend=False, layout=ALONG_X_LAYOUT)
    # save_legend_row(cases, "legend_along_x_slide.pdf")
    # point_table(cases)
    # print(f"figures in {FIGURES}")
