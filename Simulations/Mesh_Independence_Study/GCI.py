#!/usr/bin/env python3

"""
Grid-convergence study (GCI, Celik et al. 2008) for every model in Data/.

Input  (copied from each mesh level of a model):
    Data/<model>/<Coarse|Medium|Fine>/sampleWalls/<time>/wallShearStress_{bottom,top}Wall.raw
    Data/<model>/<Coarse|Medium|Fine>/yPlus/0/yPlus.dat
    Data/run_log.csv                                     (cells, iterations, wall time)
Output:
    Output/<model>_meshes.csv   one row per mesh: cells, y+ max, Cf_max, x_peak, x_R, iterations, time
    Output/<model>_GCI.csv      per quantity: f1 f2 f3, order p, extrapolated value, GCI_fine [%]

Usage (from this folder):  python3 GCI.py
"""

from pathlib import Path
import numpy as np

# -- Paths (relative to this script)
HERE   = Path(__file__).resolve().parent
DATA   = HERE / "Data"
OUTPUT = HERE / "Output"
LEVELS = ["Fine", "Medium", "Coarse"]          # 1 = fine, 2 = medium, 3 = coarse (Celik notation)

# -- Units: B = 1, U_b = 1, rho = 1  ->  C_f = 2 tau_w


def latest_time(folder):
    """
    Latest time folder inside sampleWalls/.
    """
    times  = [p for p in folder.iterdir() if p.is_dir()]
    values = [float(p.name) for p in times]
    return times[int(np.argmax(values))]


def wall_Cf(level_dir, patch):
    """
    C_f,x along one wall (sign as in the DNS: C_f,x = -2 tau_x, OpenFOAM gives the stress on the fluid).
    """
    folder = latest_time(level_dir / "sampleWalls")
    d      = np.loadtxt(folder / f"wallShearStress_{patch}.raw", comments="#")
    order  = np.argsort(d[:, 0])
    return d[order, 0], -2.0 * d[order, 3]


def peak(x, Cf):
    """
    C_f,max and its location on the right half (x > 0), refined with a parabola through the
    highest face and its two neighbours, so the location is not tied to the face positions
    (which differ from mesh to mesh).
    """
    right = x > 0
    x, c  = x[right], Cf[right]
    i     = np.argmax(c)
    a, b, cc = np.polyfit(x[i - 1:i + 2], c[i - 1:i + 2], 2)
    x_peak = -b / (2 * a)
    return a * x_peak**2 + b * x_peak + cc, x_peak


def reattachment(x, Cf_top, x_min=0.5, x_max=20.0):
    """
    Upper-wall reattachment x_R: last sign change of the top-wall C_f for x_min < x < x_max.
    """
    keep   = (x > x_min) & (x < x_max)
    x, c   = x[keep], Cf_top[keep]
    change = np.where(np.sign(c[:-1]) != np.sign(c[1:]))[0]
    if len(change) == 0:
        return np.nan
    i = change[-1]
    return x[i] - c[i] * (x[i + 1] - x[i]) / (c[i + 1] - c[i])


def y_plus_max(level_dir):
    """
    Maximum y+ on the bottom and top walls at the last iteration.
    """
    lines = (level_dir / "yPlus" / "0" / "yPlus.dat").read_text().splitlines()
    last  = {}
    for l in lines:
        if l.startswith("#") or not l.strip():
            continue
        f = l.split()
        last[f[1]] = float(f[3])                   # columns: time, patch, min, max, average
    return last["bottomWall"], last["topWall"]


def run_info(model, level):
    """
    cells, iterations, wall time [s] from the last run_log line of <model>/<level>.
    """
    info = [np.nan, np.nan, np.nan]
    for line in (DATA / "run_log.csv").read_text().splitlines()[1:]:
        f = line.split(",")
        if f[1] == f"{model}/{level}":
            info = [float(f[3]), float(f[5]), float(f[6])]
    return info


def gci(f1, f2, f3, N1, N2, N3, dim=2):
    """
    Celik et al. (2008), J. Fluids Eng. 130, 078001.
    h = (1/N)^(1/dim); r21 = h2/h1, r32 = h3/h2; order p solved by fixed-point iteration.
    Returns p, extrapolated value, GCI_fine (fraction), and the convergence type.
    """
    h1, h2, h3 = (1 / N1) ** (1 / dim), (1 / N2) ** (1 / dim), (1 / N3) ** (1 / dim)
    r21, r32   = h2 / h1, h3 / h2
    e21, e32   = f2 - f1, f3 - f2
    if e21 == 0 or e32 == 0:
        return np.nan, f1, 0.0, "converged"
    s = np.sign(e32 / e21)
    kind = "monotonic" if s > 0 else "oscillatory"
    p = np.log(abs(e32 / e21)) / np.log(r21)
    for _ in range(50):
        q = np.log((r21**p - s) / (r32**p - s))
        p = abs(np.log(abs(e32 / e21)) + q) / np.log(r21)
    f_ext = (r21**p * f1 - f2) / (r21**p - 1)
    ea21  = abs((f1 - f2) / f1)
    gci21 = 1.25 * ea21 / (r21**p - 1)
    return p, f_ext, gci21, kind


if __name__ == "__main__":
    OUTPUT.mkdir(exist_ok=True)
    for model_dir in sorted(DATA.iterdir()):
        if not model_dir.is_dir() or not all((model_dir / g / "sampleWalls").is_dir() for g in LEVELS):
            continue                                   # skip models without all three meshes yet
        model = model_dir.name

        # -- One row per mesh
        rows = {}
        for g in LEVELS:
            x_b, Cf_b = wall_Cf(model_dir / g, "bottomWall")
            x_t, Cf_t = wall_Cf(model_dir / g, "topWall")
            Cf_max, x_peak = peak(x_b, Cf_b)
            x_R = reattachment(x_t, Cf_t)
            yp_bottom, yp_top = y_plus_max(model_dir / g)
            cells, iterations, wall_s = run_info(model, g)
            rows[g] = [cells, yp_bottom, yp_top, Cf_max, x_peak, x_R, iterations, wall_s]

        header = "mesh,cells,yplus_max_bottom,yplus_max_top,Cf_max,x_peak,x_R,iterations,wall_s"
        text   = [header] + [g + "," + ",".join(f"{v:.6g}" for v in rows[g]) for g in ["Coarse", "Medium", "Fine"]]
        (OUTPUT / f"{model}_meshes.csv").write_text("\n".join(text) + "\n")

        # -- GCI per quantity of interest
        N1, N2, N3 = rows["Fine"][0], rows["Medium"][0], rows["Coarse"][0]
        out = ["quantity,f_fine,f_medium,f_coarse,p,f_extrapolated,GCI_fine_percent,GCI_medium_percent,type"]
        print(f"\n{model}")
        print(f"  {'mesh':<8}{'cells':>8}{'y+ max':>8}{'Cf_max':>10}{'x_peak':>8}{'x_R':>7}{'iter':>6}{'time':>6}")
        for g in ["Coarse", "Medium", "Fine"]:
            c, yb, yt, cf, xp, xr, it, ws = rows[g]
            print(f"  {g:<8}{c:8.0f}{max(yb, yt):8.2f}{cf:10.5f}{xp:8.3f}{xr:7.2f}{it:6.0f}{ws:6.0f}")
        for k, name in [(3, "Cf_max"), (4, "x_peak"), (5, "x_R")]:
            f1, f2, f3 = rows["Fine"][k], rows["Medium"][k], rows["Coarse"][k]
            p, f_ext, g21, kind = gci(f1, f2, f3, N1, N2, N3)
            r32 = (N2 / N3) ** 0.5
            g32 = 1.25 * abs((f2 - f3) / f2) / (r32**p - 1) if np.isfinite(p) else 0.0   # medium-mesh GCI
            out.append(f"{name},{f1:.6g},{f2:.6g},{f3:.6g},{p:.3g},{f_ext:.6g},{100*g21:.3g},{100*g32:.3g},{kind}")
            print(f"  {name:<7} p = {p:5.2f}  extrapolated = {f_ext:.5g}  GCI fine = {100*g21:.2f}%  "
                  f"GCI medium = {100*g32:.2f}%  ({kind})")
        (OUTPUT / f"{model}_GCI.csv").write_text("\n".join(out) + "\n")
