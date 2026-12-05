# OpenFOAM comparison cases

This folder holds the selected case setups for the final model and wall-treatment
comparisons. Mesh-refinement cases are kept separately in
`Simulations/Mesh_Independence_Study/`.

**Status: Completed comparison setups.** The four selected cases are:

- `A_KEps_WF` — k-epsilon with wall functions and Spalding wall-law treatment.
- `B_SST_WF` — SST with wall functions and Spalding wall-law treatment.
- `C_SST_WR` — SST with wall-resolved treatment.
- `D_RSM_WR` — EB-RSM with wall-resolved treatment, including its troubleshooting log.

See each case's settings and README, where provided, before running.

## Case contents

- `0/` — initial fields and boundary conditions.
- `constant/` — fluid properties, turbulence model, and required inlet data.
- `system/` — mesh definition, solver settings, decomposition, and sampling.
- `Allrun` — builds the mesh, runs the solver, reconstructs the results, and samples them.

## Run a case (Case C example)

1. Load OpenFOAM **v2412** and ensure MPI is available. On the original
   workstation, `of2412` loads the environment; this shortcut may differ on
   another computer.
2. Open `C_SST_WR/Allrun` and adjust the parallel settings for your machine:
   - `NP` is the number of MPI processes, currently 8.
   - Set `numberOfSubdomains` in `system/decomposeParDict` to the same number.
   - `CPUS` and the `mpirun` binding options target the original i9-12900K.
     Adjust them, or replace the launch line with the portable form below,
     keeping its final `&` so the live-monitoring code can run:

   ```bash
   mpirun -np "$NP" simpleFoam -parallel < /dev/null > log.simpleFoam 2>&1 &
   ```

3. From the repository root, run:

   ```bash
   cd Simulations/Cases/C_SST_WR
   bash Allrun
   ```

The required mapped inlet profiles are included under `constant/boundaryData/`.
To regenerate them, see the README in `Simulations/Scripts/Inlet_Profiles/`.

## What Allrun produces

`Allrun` runs `blockMesh`, `checkMesh`, and `decomposePar`, then launches
`simpleFoam` with a live display of residuals, wall-friction monitoring,
iteration, and elapsed time. It reconstructs the parallel results and samples
the final profiles after the solver exits. Wall sampling is also performed
at saved times where configured, to support reattachment histories.

- `log.*` — logs for the individual commands; start with `log.simpleFoam`
  when checking solver behavior.
- Time directories and `processor*` — computed fields and parallel results.
- `postProcessing/sampleLines/` and `postProcessing/sampleWalls/` — samples
  used by the comparison workflow.
- `Simulations/run_log.csv` — appended run information, including iterations
  and solver wall time. The CPU description is currently hard-coded to the
  original workstation; update it when running elsewhere.

Copy the samples into `Simulations/Post_Processing/Data/<case-name>/` and follow
that folder's README to extract and plot the results.

Check the command logs and convergence before using the results. The script
continues after some failures and does not clean previous results automatically;
use a fresh case copy for an independent run. Generated meshes, solver outputs,
and logs are excluded from the shared case setup by this folder's `.gitignore`.
