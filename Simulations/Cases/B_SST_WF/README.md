# Case B — SST with wall functions

This case uses OpenFOAM v2412 `simpleFoam` with `kOmegaSST` and wall-function
boundary conditions for the model and wall-treatment comparisons.

## Wall treatment

Both walls use `nutUSpaldingWallFunction`: Spalding's continuous wall law
connects the viscous sublayer, buffer region, and logarithmic region, allowing
the wall-viscosity treatment to transition across different local y-plus ranges.
The case also uses `omegaWallFunction` and `kqRWallFunction`. Check the resulting
y-plus distribution and mesh sensitivity when interpreting the solution.

## Run

1. Load OpenFOAM v2412 and MPI (`of2412` on the original workstation).
2. Adjust `NP` and CPU binding in `Allrun` for your computer and match
   `numberOfSubdomains` in `system/decomposeParDict`. See the parent Cases
   README for the portable MPI launch example.
3. From the repository root:

   ```bash
   cd Simulations/Cases/B_SST_WF
   bash Allrun
   ```

`0/` contains initial fields and boundary conditions; `constant/` contains
fluid properties, the model, and mapped inlet data; `system/` contains mesh,
solver, and sampling settings.

`Allrun` builds and checks the mesh, runs the parallel solution, reconstructs
fields, and samples results. Inspect `log.simpleFoam` and the monitored
quantities before judging convergence. Use a fresh case copy for an independent
run; previous outputs are not cleaned automatically.

Copy samples into `Simulations/Post_Processing/Data/B_SST_WF/` and follow that
folder's README to extract and plot them. Generated solver results are excluded
from Git. Mesh-refinement cases belong separately in
`Simulations/Mesh_Independence_Study/Cases/B_SST_WF/`.
