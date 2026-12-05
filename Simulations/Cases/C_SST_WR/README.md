# Case C — SST with wall-resolved treatment

**Status: Completed comparison setup.** Uses OpenFOAM v2412 `simpleFoam` with
`kOmegaSST` and a wall-resolved mesh.

Load OpenFOAM and MPI, adjust `NP` and CPU binding in `Allrun` for your machine,
and match `numberOfSubdomains` in `system/decomposeParDict`. From the repository root:

```bash
cd Simulations/Cases/C_SST_WR
bash Allrun
```

`0/`, `constant/`, and `system/` contain initial fields, required inlet data,
model settings, mesh definition, solver settings, and sampling dictionaries.
Residual-based early stopping is disabled: the configured run reaches 5000
iterations so wall friction and reattachment can be assessed for settling.
Check these monitored quantities and the logs before accepting convergence.

`Allrun` builds the mesh, solves in parallel, reconstructs fields, and samples
profiles and wall histories. Copy the samples to
`Simulations/Post_Processing/Data/C_SST_WR/` for comparison, or to the
convergence workflow for history plots. See the parent Cases README for
portable run settings. Generated solver fields and meshes are excluded from Git.
