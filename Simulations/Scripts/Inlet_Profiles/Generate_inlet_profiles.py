 #!/usr/bin/env python3

"""
Inlet (slit) profiles from the channel DNS of Duponcheel & Bartosiewicz (2021).
Writes OpenFOAM boundary data for a timeVaryingMappedFixedValue inlet.
"""

from pathlib import Path
import numpy as np

# -- Case constants (Non-dimensional) 
Re_b   = 5700        # Bulk Reynolds number at inlet  
Re_tau = 181.5       # Friction Reynolds number at inlet 
C_mu   = 0.09        # Model constant (k-epsilon turbulence model)
NU     = 1.0 / Re_b # Kinematic viscosity   
Y_slit = 2.0         # Inlet slit y coordinate (top wall y = H = 2B)
 
# -- Path to the DNS data file 
HERE = Path(__file__).resolve().parent
DNS  = HERE / "Channel_profiles.txt"

def dns_profiles(): 
    """
    Read the half-channel DNS data (in wall units) and convert to our case units. 
    """ 
    d = np.loadtxt(DNS, comments="#")  # skip the header lines
    s         = d[:, 0]    # y/B: distance from the slit wall (0 ... 0.49)  
    u_plus    = d[:, 2]    # <u>+   mean velocity  
    k_plus    = d[:, 3]    # TKE+   turbulent kinetic energy  
    uv_plus   = d[:, 7]    # -<u'v'>+  Reynolds shear stress   
    dudy_plus = d[:, 8]    # tau+_nu = dU+/dy+  (viscous stress = velocity gradient) 

    u_tau  = Re_tau * NU / 0.5         # legnth scale is B/2 
    u      = u_plus * u_tau             
    k      = k_plus * u_tau**2          
    nu_t = NU * uv_plus / dudy_plus   
    
    return s, u, k, nu_t, u_tau 

def inlet_fields():
    """
    Full slit (-0.5 < x < 0.5) with U, k, omega, epsilon.
    """
    s, u, k, nu_t, u_tau = dns_profiles()

    # Half profile starts at the left slit wall x = -0.5; mirror about x = 0
    x   = np.concatenate([-0.5 + s, (0.5 - s)[::-1]])
    u   = np.concatenate([u,   u[::-1]])
    k   = np.concatenate([k,   k[::-1]])
    nu_t = np.concatenate([nu_t, nu_t[::-1]])

    # Bulk velocity across the slit (walls at +-0.5 have U = 0); rescale to exactly 1
    u_b = np.trapezoid(np.concatenate([[0], u, [0]]),
                       np.concatenate([[-0.5], x, [0.5]]))
    u = u / u_b

    omega = k / nu_t                    # SST:        nu_t = k / omega
    eps   = C_mu * k**2 / nu_t          # k-epsilon:  nu_t = C_mu k^2 / eps

    return x, u, k, omega, eps, nu_t, u_b, u_tau

def write_list(path, cls, rows):
    """
    One OpenFOAM list file: header, number of entries, then one entry per line.
    """
    head = ("FoamFile\n{\n    version     2.0;\n    format      ascii;\n"
            f"    class       {cls};\n    object      {path.name};\n}}\n\n")
    path.write_text(head + f"{len(rows)}\n(\n" + "\n".join(rows) + "\n)\n")

def write_boundary_data(case, x, u, k, omega, eps):
    """
    Writes constant/boundaryData/inlet/{points, 0/U, 0/k, 0/omega, 0/epsilon}.
    """
    out = Path(case) / "boundaryData" / "inlet"
    (out / "0").mkdir(parents=True, exist_ok=True)

    # Every point twice (z = 0 and z = 0.1): OpenFOAM interpolates by triangulating
    # the points, which needs a plane, not a single line
    n      = len(x)
    x2     = np.concatenate([x, x])
    z2     = np.concatenate([np.zeros(n), 0.1 * np.ones(n)])
    u2     = np.concatenate([u, u])
    k2     = np.concatenate([k, k])
    omega2 = np.concatenate([omega, omega])
    eps2   = np.concatenate([eps, eps])

    write_list(out / "points", "vectorField",
               [f"({xi:.8f} {Y_slit} {zi})" for xi, zi in zip(x2, z2)])
    write_list(out / "0" / "U", "vectorField",
               [f"(0 {-ui:.8e} 0)" for ui in u2])          # jet flows in -y
    write_list(out / "0" / "k",       "scalarField", [f"{v:.8e}" for v in k2])
    write_list(out / "0" / "omega",   "scalarField", [f"{v:.8e}" for v in omega2])
    write_list(out / "0" / "epsilon", "scalarField", [f"{v:.8e}" for v in eps2]) 

    return out


if __name__ == "__main__":
    import sys
    case = sys.argv[1] if len(sys.argv) > 1 else "."      # case folder (default: here)

    x, u, k, omega, eps, nu_t, u_b, u_tau = inlet_fields()
    out = write_boundary_data(case, x, u, k, omega, eps)

    # Double Checks: these numbers should match the DNS paper
    print(f"wrote {out}  ({len(x)} points across the slit)")
    print(f"  u_tau        = {u_tau:.5f}   (expected 0.06368)")
    print(f"  raw DNS U_b  = {u_b:.4f}    -> rescaled to 1")
    print(f"  centreline U = {u.max():.3f}    (expected ~1.17)")
    print(f"  nu_t/nu      : {nu_t.min()/NU:.2e} ... {nu_t.max()/NU:.1f}")
    print(f"  omega        : {omega.min():.2f} ... {omega.max():.0f}")