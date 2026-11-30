# Case D — EB-RSM with wall-resolved treatment

**Status: Finalized case setup.** This case uses OpenFOAM v2412 `simpleFoam`
with the elliptic-blending Reynolds-stress model (`EBRSM`). The selected setup
uses `Cstability 0`; the experiments behind this choice are in `RSM_LOG.md`.

## Contents

- `0/` — initial fields and boundary conditions, including Reynolds stresses.
- `constant/` — transport properties, model settings, and mapped inlet profiles.
- `system/` — mesh, solver, parallel decomposition, and sampling settings.
- `Allrun` — mesh generation, parallel solution, reconstruction, and sampling.
- `RSM_LOG.md` — troubleshooting experiments and observations.

## Run

1. Load OpenFOAM v2412 and MPI (`of2412` on the original workstation).
2. Adjust `NP` and CPU binding in `Allrun` for your computer, and match
   `numberOfSubdomains` in `system/decomposeParDict`. See the parent Cases
   README for the portable MPI launch example.
3. From the repository root:

   ```bash
   cd Simulations/Cases/D_RSM_WR
   bash Allrun
   ```

The configured end iteration is 20000. Check the logs and monitored quantities
before judging convergence. Use a fresh case copy for an independent run;
`Allrun` does not clean previous outputs.

## Outputs

`Allrun` writes command logs, solution fields, and samples. It samples profiles
at the latest time, including `R` directly, and walls at every saved nonzero
time for the reattachment history. Run information is appended to
`Simulations/run_log.csv`.

Copy the relevant samples into the post-processing or convergence workflow's
`Data/D_RSM_WR/` folder and follow its README. Check that the analysis reads
RSM stresses directly before using stress comparisons.

Generated solver outputs are excluded from Git; required inlet data are included.
