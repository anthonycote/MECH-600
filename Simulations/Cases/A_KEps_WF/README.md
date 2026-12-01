# Case A — k-epsilon with wall functions

**Status: Completed case setup.** This case uses OpenFOAM v2412 `simpleFoam`
with `kEpsilon`, `epsilonWallFunction`, `kqRWallFunction`, and Spalding's
continuous wall law (`nutUSpaldingWallFunction`) on both walls.

## Run

1. Load OpenFOAM v2412 and MPI.
2. Adjust `NP` and CPU binding in `Allrun` for your computer and match
   `numberOfSubdomains` in `system/decomposeParDict`. See the parent Cases
   README for a portable MPI launch example.
3. From the repository root:

   ```bash
   cd Simulations/Cases/A_KEps_WF
   bash Allrun
   ```

`0/` contains initial fields and boundary conditions, `constant/` contains
properties, model settings and inlet data, and `system/` contains the mesh,
solver and sampling settings. `Allrun` builds the mesh, runs the solution,
reconstructs fields and samples results. Check its logs and monitored physical
quantities when assessing convergence; use a fresh copy for an independent run.

Copy samples into `Simulations/Post_Processing/Data/A_KEps_WF/` and follow that
folder's README. Generated solver fields, meshes and logs are excluded from Git.
Mesh-refinement cases are in
`Simulations/Mesh_Independence_Study/Cases/A_KEps_WF/`.
