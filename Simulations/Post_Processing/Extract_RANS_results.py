#!/usr/bin/env python3

"""
Extract the sampled OpenFOAM results of every RANS case in Data/ into standard CSV files,
so every case (and the DNS) can be plotted and compared the same way.

Input  (copied from each case):  Data/<case>/sampleLines/<time>/x1..x9_*.csv
                                 Data/<case>/sampleWalls/<time>/wallShearStress_*.raw
Output:                          Output/<case>/
    Cf_bottom.csv   x, Cf          impingement wall, signed C_f,x (as in the DNS)
    Cf_top.csv      x, Cf          top wall (used for the reattachment x_R)
    profiles.csv    xB, y, Ux, Uy, k, uu, vv, ww, minus_uv, nu_t   at x/B = 1..9
    summary.csv     Cf_max, x_peak, x_R_right, x_R_left

Usage (from this folder):  python3 Extract_RANS_results.py
"""

from pathlib import Path
import numpy as np

# -- Paths (relative to this script)
HERE   = Path(__file__).resolve().parent
DATA   = HERE / "Data"
OUTPUT = HERE / "Output"

# -- Units: B = 1, U_b = 1, rho = 1  ->  C_f = tau_w / (1/2 rho U_b^2) = 2 tau_w

def latest_time(folder):
    """
    Latest time folder inside sampleLines/ or sampleWalls/.
    """
    times  = [p for p in folder.iterdir() if p.is_dir()]
    values = [float(p.name) for p in times]
    return times[int(np.argmax(values))]

def write_csv(path, header, columns):
    """
    Columns side by side into one CSV file with a header line.
    """
    np.savetxt(path, np.column_stack(columns), delimiter=",", header=header,
               comments="", fmt="%.6e")

def wall_Cf(case_dir, patch):
    """
    C_f along one wall from the sampled wall shear stress, sorted in x.
    OpenFOAM's wallShearStress is the stress ON THE FLUID, opposite in sign to
    the DNS convention tau_w = mu d<u_x>/dy  ->  C_f,x = -2 tau_x.
    """
    folder = latest_time(case_dir / "sampleWalls")
    d      = np.loadtxt(folder / f"wallShearStress_{patch}.raw", comments="#")
    x      = d[:, 0]                 # face centre x
    tau_x  = d[:, 3]                 # x-component of the wall shear stress
    order  = np.argsort(x)
    return x[order], -2.0 * tau_x[order]

def peak(x, Cf):
    """
    C_f,max and its location, refined with a parabola through the highest face and its two
    neighbours (same method as the GCI study), so x_peak is not tied to the face positions.
    """
    i = np.argmax(Cf)
    a, b, c = np.polyfit(x[i - 1:i + 2], Cf[i - 1:i + 2], 2)
    x_peak  = -b / (2 * a)
    return a * x_peak**2 + b * x_peak + c, x_peak


def reattachment(x, Cf_top, x_min=0.5, x_max=20.0):
    """
    Upper-wall reattachment x_R: LAST sign change of C_f on the top wall for
    x_min < x < x_max, linear interpolation between the two faces.
    (The first sign changes, near x/B ~ 0.6-1.6, are the small corner bubble at the slit.)
    """
    keep   = (x > x_min) & (x < x_max)
    x, c   = x[keep], Cf_top[keep]
    change = np.where(np.sign(c[:-1]) != np.sign(c[1:]))[0]
    if len(change) == 0:
        return np.nan
    i = change[-1]
    return x[i] - c[i] * (x[i + 1] - x[i]) / (c[i + 1] - c[i])


def profiles(case_dir):
    """
    Profiles at x/B = 1..9 from the sampled lines.
    Eddy-viscosity models (Boussinesq):
        R_ab = 2/3 k d_ab - 2 nu_t S_ab,    S_ab = 1/2 (d<u_a>/dx_b + d<u_b>/dx_a)
    Reynolds-stress models: R sampled directly (R_0..R_5 = xx xy xz yy yz zz).
    OpenFOAM grad(U): g_ij = d<u_j>/dx_i, columns xx xy xz yx yy yz zx zy zz -> gradU_0..8
    (numpy renames the header 'grad(U)_0' to 'gradU_0').
    """
    folder = latest_time(case_dir / "sampleLines")
    blocks = []
    for n in range(1, 10):
        f = list(folder.glob(f"x{n}_*.csv"))[0]
        d = np.genfromtxt(f, delimiter=",", names=True)

        y, k, nu_t = d["y"], d["k"], d["nut"]
        Ux, Uy     = d["U_0"], d["U_1"]
        dUx_dx = d["gradU_0"]                 # g_xx
        dUy_dx = d["gradU_1"]                 # g_xy
        dUx_dy = d["gradU_3"]                 # g_yx
        dUy_dy = d["gradU_4"]                 # g_yy

        S_xx = dUx_dx
        S_yy = dUy_dy
        S_xy = 0.5 * (dUx_dy + dUy_dx)

        uu       = 2.0 / 3.0 * k - 2.0 * nu_t * S_xx
        vv       = 2.0 / 3.0 * k - 2.0 * nu_t * S_yy
        ww       = 2.0 / 3.0 * k                       # S_zz = 0 in 2-D
        minus_uv = 2.0 * nu_t * S_xy                   # -<u'v'> = 2 nu_t S_xy

        # -- Reynolds-stress model (EB-RSM): R is solved and sampled, so take the stresses directly
        #    OpenFOAM symmTensor columns: R_0..R_5 = xx xy xz yy yz zz
        if "R_0" in d.dtype.names:
            uu       = d["R_0"]
            vv       = d["R_3"]
            ww       = d["R_5"]
            minus_uv = -d["R_1"]

        xB = np.full(len(y), float(n))
        blocks.append(np.column_stack([xB, y, Ux, Uy, k, uu, vv, ww, minus_uv, nu_t]))
    return np.vstack(blocks)


# -- Main: every folder in Data/ that has sampled results (skips DNS/ and empty ones)
if __name__ == "__main__":
    for case_dir in sorted(DATA.iterdir()):
        if not (case_dir / "sampleLines").is_dir():
            continue
        name = case_dir.name
        out  = OUTPUT / name
        out.mkdir(parents=True, exist_ok=True)

        # -- Walls
        x_b, Cf_b = wall_Cf(case_dir, "bottomWall")
        x_t, Cf_t = wall_Cf(case_dir, "topWall")
        write_csv(out / "Cf_bottom.csv", "x,Cf", [x_b, Cf_b])
        write_csv(out / "Cf_top.csv",    "x,Cf", [x_t, Cf_t])

        # -- Point quantities: right half (x > 0); left half as a symmetry check
        right  = x_b > 0
        Cf_max, x_peak = peak(x_b[right], Cf_b[right])
        Cf_max_left = -np.min(Cf_b[~right])            # C_f,x < 0 on the left
        x_R_right   = reattachment(x_t, Cf_t)
        x_R_left    = reattachment(-x_t[::-1], Cf_t[::-1])   # mirror x -> -x

        write_csv(out / "summary.csv", "Cf_max,x_peak,x_R_right,x_R_left",
                  [[Cf_max], [x_peak], [x_R_right], [x_R_left]])

        # -- Profiles
        write_csv(out / "profiles.csv", "xB,y,Ux,Uy,k,uu,vv,ww,minus_uv,nu_t",
                  [profiles(case_dir)])

        print(f"{name}: Cf_max = {Cf_max:.5f} at x/B = {x_peak:.3f} (left {Cf_max_left:.5f})"
              f"   x_R = {x_R_right:.2f} / {x_R_left:.2f}   [DNS 0.02750 at 0.870, x_R ~ 10]")
