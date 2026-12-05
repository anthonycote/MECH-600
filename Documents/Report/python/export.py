"""
MECH 501/600 - figure export helper.

Run it from the report folder (or anywhere):
    python python/export.py

It (re)generates the example figures directly into the report's  figs/  folder,
which mech501report.tex includes via  \includegraphics{figs/plot_single.pdf}
etc.  This keeps your figures and your report in sync: edit the plots below,
re-run this script, recompile the report.

Replace the example plots in the __main__ block with your own, and keep calling
export_figure(fig, "name.pdf", column="single"|"double") so every figure comes
out at the correct report width and with a consistent style.
"""

import os
import matplotlib.pyplot as plt

# The report's figs/ folder lives one level up from this script
# (report_template/python/export.py  ->  report_template/figs/).
FIGS_DIR = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figs")
)


def set_latex_style(fontsize=11):
    """Configure matplotlib to use LaTeX-like fonts."""
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["cmr10"],                 # Computer Modern, as the report text
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,     # cmr10 has no minus sign: draw tick labels as math
        "axes.unicode_minus": False,
        "axes.labelsize": fontsize,
        "axes.titlesize": fontsize,
        "font.size": fontsize,
        "legend.fontsize": fontsize - 1,
        "xtick.labelsize": fontsize - 1,
        "ytick.labelsize": fontsize - 1,
        "axes.grid": True,
        "grid.linestyle": "--",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def export_figure(fig, filename, column="single", fontsize=11, dpi=300):
    """
    Export a matplotlib figure with LaTeX-friendly dimensions.

    A bare filename (e.g. "plot_single.pdf") is written into the report's
    figs/ folder automatically, so the report picks it up with no path edits.
    Pass an absolute path or a path with directories to override that.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
    filename : str        output name, e.g. "plot_single.pdf"
    column : str          "single" (3.45 in) or "double" (7.1 in)
    fontsize : int        base font size (default 11)
    dpi : int             export resolution
    """
    # Column widths in inches (this template: 1 in margins, letter paper, two columns):
    # \textwidth = 469.76 pt = 6.5 in, \columnwidth = (469.76 - 10) / 2 pt = 3.18 in.
    # Saving at the printed width keeps the font sizes as set (no scaling in LaTeX).
    widths = {"single": 3.18, "double": 6.5}
    new_width = widths[column]
    old_width, old_height = fig.get_size_inches()
    aspect = old_height / old_width
    fig.set_size_inches(new_width, new_width * aspect)

    set_latex_style(fontsize)
    fig.tight_layout()

    # Route bare filenames into the report's figs/ folder.
    if os.path.dirname(filename) == "" and not os.path.isabs(filename):
        os.makedirs(FIGS_DIR, exist_ok=True)
        filename = os.path.join(FIGS_DIR, filename)

    fig.savefig(filename, dpi=dpi, bbox_inches="tight", pad_inches=0.01)
    print(f"Saved figure: {filename}")


if __name__ == "__main__":
    import numpy as np

    x = np.linspace(0, 10, 200)
    set_latex_style(11)

    # --- Single-column example (e.g. QoI vs. mesh refinement) ---
    fig, ax = plt.subplots()
    ax.plot(x, np.sin(x), label="sin(x)")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()
    export_figure(fig, "plot_single.pdf", column="single")

    # --- Double-column example (e.g. side-by-side model profiles) ---
    fig, axes = plt.subplots(1, 3, figsize=(9, 3))
    axes[0].plot(x, np.sin(x));          axes[0].set_title("sin(x)")
    axes[1].plot(x, np.cos(x));          axes[1].set_title("cos(x)")
    axes[2].plot(x, np.sin(x) * np.cos(x)); axes[2].set_title("sin(x)cos(x)")
    for ax in axes:
        ax.set_xlabel("x")
        ax.grid(True)
    export_figure(fig, "plot_double.pdf", column="double")

    print(f"\nFigures written to: {FIGS_DIR}")
    print("Now recompile mech501report.tex to pick them up.")
