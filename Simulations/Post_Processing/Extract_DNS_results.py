#!/usr/bin/env python3

"""
Convert the DNS of Duponcheel & Bartosiewicz (2021), case T5700, into the same
standard CSV files as the RANS cases, so it plots as "one more case".

Input:   Data/DNS/Wall_flux_Pr1.txt        x/B, Cf, Nu      (bottom wall, 0 < x/B < 20)
         Data/DNS/Velocity_profiles.txt    y/B, <u>/U, TKE/U^2, <u'2>, <v'2>, <w'2>, -<u'v'>
                                           at x/B = 1..9 (blocks starting with '# x/B =')
Output:  Output/DNS/
    Cf_bottom.csv   x, Cf
    profiles.csv    xB, y, Ux, Uy, k, uu, vv, ww, minus_uv, nu_t   (Uy, nu_t not available: nan)
    summary.csv     Cf_max, x_peak, x_R_right, x_R_left            (x_R ~ 10 from the paper text)

Usage (from this folder):  python3 Extract_DNS_results.py
"""

from pathlib import Path
import numpy as np

# -- Paths (relative to this script)
HERE   = Path(__file__).resolve().parent
DNS    = HERE / "Data" / "DNS"
OUTPUT = HERE / "Output" / "DNS"

# -- Reattachment length from the paper text (no top-wall data in the database)
X_R_DNS = 10.0

def write_csv(path, header, columns):
    """
    Columns side by side into one CSV file with a header line.
    """
    np.savetxt(path, np.column_stack(columns), delimiter=",", header=header,
               comments="", fmt="%.6e")

if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)

    # -- Wall: C_f along the bottom wall (signed C_f,x, x > 0 only)
    w  = np.loadtxt(DNS / "Wall_flux_Pr1.txt", comments="#")
    x  = w[:, 0]
    Cf = w[:, 1]
    write_csv(OUTPUT / "Cf_bottom.csv", "x,Cf", [x, Cf])

    # -- Profiles: one block per station, each starts with '# x/B = ...'
    text   = (DNS / "Velocity_profiles.txt").read_text()
    blocks = text.split("# x/B =")[1:]
    rows   = []
    for blk in blocks:
        lines = blk.strip().splitlines()
        xB    = float(lines[0])                       # station x/B
        data  = [l.split() for l in lines[1:] if l.strip() and not l.startswith("#")]
        d     = np.array(data, dtype=float)
        y, Ux, k, uu, vv, ww, minus_uv = d.T
        nan   = np.full(len(y), np.nan)                # <u_y> and nu_t are not in the database
        rows.append(np.column_stack([np.full(len(y), xB), y, Ux, nan, k, uu, vv, ww, minus_uv, nan]))
    write_csv(OUTPUT / "profiles.csv", "xB,y,Ux,Uy,k,uu,vv,ww,minus_uv,nu_t", [np.vstack(rows)])

    # -- Point quantities
    i      = np.argmax(Cf)
    Cf_max = Cf[i]
    x_peak = x[i]
    write_csv(OUTPUT / "summary.csv", "Cf_max,x_peak,x_R_right,x_R_left",
              [[Cf_max], [x_peak], [X_R_DNS], [X_R_DNS]])

    print(f"DNS: Cf_max = {Cf_max:.5f} at x/B = {x_peak:.3f}   x_R ~ {X_R_DNS:.0f} (paper text)")