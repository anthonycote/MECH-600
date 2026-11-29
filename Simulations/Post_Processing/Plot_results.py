#!/usr/bin/env python3

"""
Plot every case in Output/ against the DNS, in one consistent style for the slides.

Input:   Output/<case>/{Cf_bottom.csv, profiles.csv, summary.csv}   (DNS + RANS cases)
Output:  Figures/
    Cf_wall.pdf            C_f along the impingement wall, 0 < x/B < 20
    profiles.pdf           <u_x>, k, -<u'v'> at x/B = 1, 5, 9
    anisotropy.pdf         <u'u'>/k, <v'v'>/k, <w'w'>/k at x/B = 1, 5, 9 (isotropic = 2/3)
    point_quantities.txt   Cf_max, x_peak, x_R and their errors vs. DNS

Usage (from this folder):  python3 Plot_results.py
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

# -- Paths (relative to this script)
HERE    = Path(__file__).resolve().parent
OUTPUT  = HERE / "Output"
FIGURES = HERE / "Figures"

# -- One fixed style per case (colour + line style, so it also reads in grey/print)
#    keyed by the case letter, so a case keeps its colour whatever else is plotted
STYLE = {
    "A": {"color": "#257de0", "ls": "--"},     # k-epsilon, wall functions
    "B": {"color": "#f47230", "ls": "-."},     # SST, wall functions
    "C": {"color": "#00b894", "ls": "-"},      # SST, wall-resolved
    "D": {"color": "#6a4ce2", "ls": ":"},      # EB-RSM, wall-resolved
}
DNS_STYLE = {"color": "black", "marker": "o", "ms": 5, "mfc": "none", "ls": "none", "mew": 0.9}
DNS_LINE  = {"color": "black", "lw": 0.5, "alpha": 0.6}           # all DNS points, thin line

STATIONS = [1, 5, 9]                       # start / middle / end (all 1..9 are in Output/)

plt.rcParams.update({"font.size": 12, "axes.labelsize": 13, "xtick.labelsize": 11, "ytick.labelsize": 11,
                     "legend.fontsize": 11, "axes.linewidth": 0.8, "lines.linewidth": 1.8,
                     "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
                     "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
                     "mathtext.fontset": "cm"})
CM = 1 / 2.54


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


def label(name):
    """C_SST_WR -> 'C: SST WR'."""
    parts = name.split("_")
    return f"{parts[0]}: " + " ".join(parts[1:])


# ---------------------------------------------------------------- C_f along the wall
def plot_Cf(cases):
    fig, ax = plt.subplots(figsize=(8, 4))
    dns = read_csv(OUTPUT / "DNS" / "Cf_bottom.csv")
    near = dns_markers(dns["x"][dns["x"] < 2], 11)      # every ~0.2 B around the peak
    far  = dns_markers(dns["x"], 41)                    # every ~0.5 B elsewhere
    j    = np.unique(np.concatenate([near, far[dns["x"][far] >= 2.3]]))
    ax.plot(dns["x"], dns["Cf"], **DNS_LINE)
    ax.plot(dns["x"][j], dns["Cf"][j], label="DNS", **DNS_STYLE)
    for name in cases:
        d = read_csv(OUTPUT / name / "Cf_bottom.csv")
        right = d["x"] > 0
        ax.plot(d["x"][right], d["Cf"][right], label=label(name), **STYLE[name[0]])
    ax.axhline(0, color="0.7", lw=0.5)
    ax.set_xlim(0, 20)
    ax.set_xticks([0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20])
    ax.set_xlabel(r"$x/B$")
    ax.set_ylabel(r"$C_f=\tau_w\,/\,(\frac{1}{2}\rho U_b^2)$")
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper right")
    fig.savefig(FIGURES / "Cf_wall.pdf")
    plt.close(fig)


# ---------------------------------------------------------------- profiles
def plot_profiles(cases, fields, labels, stations, filename, width, height, axes_cfg):
    """
    One row per quantity, one column per station; y/B vertical (as in the DNS paper).
    Each row shares its x-axis, so the decay from station to station is visible.
    """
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
            ax.tick_params(labelsize=13)
            if r == 0:
                ax.set_title(rf"$x/B={xB}$", fontsize=17, pad=6)
            if c == 0:
                ax.set_ylabel(r"$y/B$", fontsize=17)
        axes[r, nc - 1].text(1.06, 0.5, lab, transform=axes[r, nc - 1].transAxes,
                             ha="left", va="center", fontsize=17)      # row name on the right
    fig.legend(loc="upper center", ncol=len(cases) + 1, bbox_to_anchor=(0.5, 1.05), fontsize=15)
    fig.tight_layout(h_pad=1.0, w_pad=0.5)
    fig.savefig(FIGURES / filename)
    plt.close(fig)


# ---------------------------------------------------------------- anisotropy
def plot_anisotropy(cases, stations, filename):
    """
    Normal stresses divided by k: <u'u'>/k, <v'v'>/k, <w'w'>/k.
    Isotropic turbulence gives 2/3 for all three (dashed line); dividing by k removes the
    "too little k" effect, so only the SHARING between directions is compared.
    All panels share one x-axis (same quantity, same range); labels on the bottom row only.
    """
    fields = ["uu", "vv", "ww"]
    names  = [r"$\langle u'u'\rangle/k$", r"$\langle v'v'\rangle/k$", r"$\langle w'w'\rangle/k$"]
    nr, nc = len(fields), len(stations)
    fig, axes = plt.subplots(nr, nc, figsize=(20 * CM, 20 * CM), sharex=True, sharey=True, squeeze=False)
    dns  = read_csv(OUTPUT / "DNS" / "profiles.csv")
    data = {name: read_csv(OUTPUT / name / "profiles.csv") for name in cases}

    for r, (f, nm) in enumerate(zip(fields, names)):
        for c, xB in enumerate(stations):
            ax = axes[r, c]
            m  = (dns["xB"] == xB) & (dns["k"] > 0)
            j  = dns_markers(dns["y"][m])
            ax.plot(dns[f][m] / dns["k"][m], dns["y"][m], **DNS_LINE)
            ax.plot(dns[f][m][j] / dns["k"][m][j], dns["y"][m][j], **DNS_STYLE,
                    label="DNS" if (r, c) == (0, 0) else None)
            for name in cases:
                d = data[name]
                m = (d["xB"] == xB) & (d["k"] > 1e-8)          # skip the wall point (k = 0)
                ax.plot(d[f][m] / d["k"][m], d["y"][m], **STYLE[name[0]],
                        label=label(name) if (r, c) == (0, 0) else None)
            ax.axvline(2.0 / 3.0, color="0.5", lw=0.8, ls="--", zorder=0)
            ax.set_xlim(0, 1.4)
            ax.set_xticks([0.5, 1.0])                     # no 0: keeps the corner free
            ax.set_ylim(0, 2)
            ax.set_yticks([0, 1, 2])
            ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
            ax.tick_params(labelsize=13)
            if c == nc - 1:                                   # row name outside, on the right
                ax.text(1.06, 0.5, nm, transform=ax.transAxes, ha="left", va="center", fontsize=17)
            if r == 0:
                ax.set_title(rf"$x/B={xB}$", fontsize=17, pad=6)
            if c == 0:
                ax.set_ylabel(r"$y/B$", fontsize=17)
            if r == nr - 1:
                ax.set_xlabel(r"$R_{\alpha\alpha}/k$" if c == nc // 2 else "", fontsize=19)
    axes[0, 0].plot([], [], color="0.5", lw=0.8, ls="--", label="isotropic, 2/3")
    fig.legend(loc="upper center", ncol=len(cases) + 2, bbox_to_anchor=(0.5, 1.05), fontsize=15)
    fig.tight_layout(h_pad=0.8, w_pad=0.5)
    fig.savefig(FIGURES / filename)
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

    plot_Cf(cases)
    plot_profiles(cases, ["Ux", "k", "minus_uv"],
                  [r"$\langle u_x\rangle/U_b$", r"$10^2\,k/U_b^2$", r"$-10^2\,\langle u'v'\rangle/U_b^2$"],
                  STATIONS, "profiles.pdf", width=20, height=20,
                  axes_cfg=[{"scale": 1,   "lim": (-0.4, 1.3), "ticks": [0, 0.5, 1]},
                            {"scale": 100, "lim": (0, 7),      "ticks": [0, 2, 4, 6]},
                            {"scale": 100, "lim": (-2.8, 0.6), "ticks": [-2, -1, 0]}])
    plot_anisotropy(cases, STATIONS, "anisotropy.pdf")
    point_table(cases)
    print(f"figures in {FIGURES}")
