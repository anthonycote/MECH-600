#!/usr/bin/env python3

"""
Convergence history of one RANS case: residuals, C_f,max and x_R against iteration.

Input  (copied from the case's postProcessing/):
    Data/<case>/solverInfo*/0/solverInfo.dat     initial residual of every equation, every iteration
    Data/<case>/CfMax/0/fieldMinMax.dat          max |tau_w| on the walls, every iteration
    Data/<case>/sampleWalls/<time>/               wall shear stress at every saved time (for x_R)
Output:
    Figures/convergence_<case>.pdf          C_f,max, x_R, residuals against iteration
    Figures/convergence_<case>_legend.pdf   legend of the residual panel

Usage (from this folder):  python3 Plot_convergence.py D_RSM_WR
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
DATA = REPO_ROOT / "Simulations" / "Scripts" / "Convergence" / "Data"

from export import export_figure, set_latex_style

# -- DNS reference (Duponcheel & Bartosiewicz 2021)
CF_MAX_DNS = 0.02755
X_R_DNS    = 10.0

# -- Units: B = 1, U_b = 1, rho = 1  ->  C_f = 2 tau_w

plt.rcParams.update({"font.size": 11, "axes.labelsize": 11, "xtick.labelsize": 11, "ytick.labelsize": 11,
                     "legend.fontsize": 11, "axes.linewidth": 0.8, "lines.linewidth": 1.4,
                     "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
                     "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.05,
                     "mathtext.fontset": "cm"})
CM = 1 / 2.54

# -- One fixed colour per equation (same in every case)
COLOURS = {"p": "black", "Ux": "#257de0", "Uy": "#6fa8f0",
           "k": "#00b894", "omega": "#f47230", "epsilon": "#f47230", "f": "#d63384",
           "Rxx": "#6a4ce2", "Rxy": "#9b87ee", "Ryy": "#4b2fb8", "Rzz": "#b9acf3"}
NAMES   = {"p": r"$p$", "Ux": r"$\langle u_x\rangle$", "Uy": r"$\langle u_y\rangle$",
           "k": r"$k$", "omega": r"$\omega$", "epsilon": r"$\varepsilon$", "f": r"$f$",
           "Rxx": r"$R_{xx}$", "Rxy": r"$R_{xy}$", "Ryy": r"$R_{yy}$", "Rzz": r"$R_{zz}$"}


def reattachment(x, Cf_top, x_min=0.5, x_max=20.0):
    """
    Upper-wall reattachment x_R: LAST sign change of C_f on the top wall for
    x_min < x < x_max, linear interpolation between the two faces
    (same definition as Post_Processing/Extract_RANS_results.py).
    """
    keep   = (x > x_min) & (x < x_max)
    x, c   = x[keep], Cf_top[keep]
    change = np.where(np.sign(c[:-1]) != np.sign(c[1:]))[0]
    if len(change) == 0:
        return np.nan
    i = change[-1]
    return x[i] - c[i] * (x[i + 1] - x[i]) / (c[i + 1] - c[i])


def residuals(case_dir):
    """
    Initial residual of every equation against iteration, from solverInfo.dat.
    Returns the iterations and a dict {equation: residuals}.
    """
    folder = list(case_dir.glob("solverInfo*"))[0]
    path   = folder / "0" / "solverInfo.dat"
    header = [l for l in path.read_text().splitlines() if l.startswith("#")][-1]
    names  = header[1:].split()
    rows   = [l.split() for l in path.read_text().splitlines() if not l.startswith("#") and l.strip()]
    it     = np.array([float(r[0]) for r in rows])
    res    = {}
    for j, name in enumerate(names):
        if name.endswith("_initial"):
            res[name[:-len("_initial")]] = np.array([float(r[j]) for r in rows])
    return it, res


def Cf_max_history(case_dir):
    """
    C_f,max = 2 max|tau_w| against iteration, from the fieldMinMax output (column 'max').
    """
    path = case_dir / "CfMax" / "0" / "fieldMinMax.dat"
    it, Cf = [], []
    for l in path.read_text().splitlines():
        if l.startswith("#") or not l.strip():
            continue
        f = l.split("\t")                  # tab-separated: time, field, min, location, processor, max, ...
        it.append(float(f[0]))
        Cf.append(2.0 * float(f[5]))
    return np.array(it), np.array(Cf)


def x_R_history(case_dir):
    """
    Upper-wall reattachment x_R at every saved time, from the sampled wall shear stress
    (last sign change of C_f on the top wall).
    """
    folders = [p for p in (case_dir / "sampleWalls").iterdir() if p.is_dir()]
    times   = np.array([float(p.name) for p in folders])
    folders = [folders[i] for i in np.argsort(times)]
    it, x_R = [], []
    for folder in folders:
        d     = np.loadtxt(folder / "wallShearStress_topWall.raw", comments="#")
        order = np.argsort(d[:, 0])
        it.append(float(folder.name))
        x_R.append(reattachment(d[order, 0], -2.0 * d[order, 3]))
    return np.array(it), np.array(x_R)


def thousands(value, position):
    """Tick label in thousands of iterations: 5000 -> 5k."""
    return f"{value / 1000:g}k" if value >= 1000 else f"{value:g}"


def plot_convergence(case):
    """
    Three panels on one iteration axis (top to bottom): C_f,max, x_R, residuals.
    Writes convergence_<case>.pdf and convergence_<case>_legend.pdf to Report/figs/.
    """
    case_dir = DATA / case
    it_res, res = residuals(case_dir)
    it_cf, Cf   = Cf_max_history(case_dir)
    it_xr, x_R  = x_R_history(case_dir)

    set_latex_style(11)
    fig, axes = plt.subplots(3, 1, figsize=(3.5, 3.5), sharex=True)

    # -- C_f,max
    ax = axes[0]
    ax.plot(it_cf, Cf, color="black")
    ax.axhline(CF_MAX_DNS, color="0.5", lw=0.8, ls="--")
    ax.text(1.02, CF_MAX_DNS, "DNS", transform=ax.get_yaxis_transform(), ha="left", va="center", color="0.4")
    lo = min(Cf[-1], CF_MAX_DNS)
    hi = max(Cf[-1], CF_MAX_DNS)
    ax.set_ylim(lo - 0.25 * (hi - lo) - 0.001, hi + 0.25 * (hi - lo) + 0.001)
    ax.set_ylabel(r"$C_{f,\max}$")

    # -- x_R (saved times only)
    ax = axes[1]
    ax.plot(it_xr, x_R, color="black", marker="o", ms=3.5, mfc="white")
    ax.axhline(X_R_DNS, color="0.5", lw=0.8, ls="--")
    ax.text(1.02, X_R_DNS, "DNS", transform=ax.get_yaxis_transform(), ha="left", va="center", color="0.4")
    ax.set_ylim(7.5, np.nanmax(x_R) + 1.0)
    ax.set_ylabel(r"$x_R/B$")

    # -- Residuals (initial residual of each linear solve, normalised by OpenFOAM)
    # -- Residuals (initial residual of each linear solve, normalised by OpenFOAM)
    ax = axes[2]
    order = [n for n in ["p", "Ux", "Uy", "k", "omega", "epsilon", "f", "Rxy", "Rxx", "Ryy", "Rzz"] if n in res]
    for name in order:
        ax.semilogy(it_res, res[name], color=COLOURS.get(name, "0.5"), lw=1.0, label=NAMES.get(name, name))
    ax.set_ylabel("initial residual")
    ax.set_xlim(0, it_res[-1])
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5, steps=[1, 2, 2.5, 5, 10]))
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(thousands))

    # ax.legend(
    #     loc="upper center",
    #     bbox_to_anchor=(0.5, -0.22),
    #     ncol=3,
    #     columnspacing=1.2,
    #     handlelength=1.6,
    #     handletextpad=0.5,
    #     frameon=False,
    # )
    for ax in axes:
        ax.grid(False)

    handles, labels = ax.get_legend_handles_labels()

    fig.align_ylabels(axes)
    fig.subplots_adjust(hspace=0.25)
    export_figure(fig, f"convergence_{case}.pdf", column="single")
    plt.close(fig)

    # -- Residual legend on its own
    fig_leg = plt.figure(figsize=(2.4, 1.2))
    fig_leg.legend(handles, labels, loc="center", ncol=3, columnspacing=1.2,
                   handlelength=1.6, handletextpad=0.5, frameon=False)
    export_figure(fig_leg, f"convergence_{case}_legend.pdf", column="single")
    plt.close(fig_leg)

    print(f"{case}: {len(it_res)} iterations, C_f,max {Cf[-1]:.5f}, x_R {x_R[-1]:.2f}"
          f"  -> Report/figs/convergence_{case}.pdf (+ _legend.pdf)")


if __name__ == "__main__":
    for case in sys.argv[1:]:
        plot_convergence(case)
