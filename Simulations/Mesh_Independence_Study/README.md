# Mesh-independence study

**Status: Completed project studies.** Coarse, medium, and fine setups and
sampled inputs are included for cases A–D. Run `GCI.py` to regenerate the
mesh summaries and uncertainty tables; generated tables are excluded from
the shared repository.

This folder compares coarse, medium, and fine meshes for each model. It extracts
quantities of interest and estimates discretization uncertainty using the Grid
Convergence Index (GCI), supporting the choice of mesh for the final comparisons.

## Contents

- `Cases/<model>/Coarse`, `Medium`, `Fine` — OpenFOAM setups for the three meshes.
- `Data/<model>/<level>/` — copied results used by the analysis.
- `run_log.csv` — run information recorded by the mesh cases' `Allrun` scripts.
- `Data/run_log.csv` — copy of the run log read by the analysis.
- `GCI.py` — extraction and three-mesh convergence analysis.
- `Output/` — generated mesh summaries and GCI tables.

## 1. Run the meshes and copy the results

Run the coarse, medium, and fine cases for the model being studied. Keep the
physical setup consistent and check that each solution has converged before
using it for the mesh comparison. Check the processor settings in `Allrun`
before running on another computer.

From each mesh case's `postProcessing/` folder, copy `sampleWalls` and `yPlus`
into the corresponding `Data/<model>/<level>/` folder. Keep their inner folders:

```text
Data/<model>/
├── Coarse/
│   ├── sampleWalls/<time>/
│   └── yPlus/0/yPlus.dat
├── Medium/
│   ├── sampleWalls/<time>/
│   └── yPlus/0/yPlus.dat
└── Fine/
    ├── sampleWalls/<time>/
    └── yPlus/0/yPlus.dat
```

Use results from the same run for each level's wall samples, `yPlus`, and run
information. Both top- and bottom-wall samples are required. `sampleLines`
can also be kept here, but `GCI.py` does not use them.

From this `Mesh_Independence_Study` folder, refresh the analysis run log:

```bash
cp run_log.csv Data/run_log.csv
```

The log must contain matching case names such as `C_SST_WR/Coarse`,
`C_SST_WR/Medium`, and `C_SST_WR/Fine`, with cell counts and run information.

## 2. Run the analysis

Requires Python 3 and NumPy. From this folder, run:

```bash
python3 GCI.py
```

The script discovers models with all three `sampleWalls` folders, selects the
latest numeric wall-sampling time for each mesh, and reads the last recorded
wall `yPlus` values and matching run-log entries. All required files must be
present; models without all three sampling folders are skipped.

## 3. Read the outputs

For each model, the script writes:

- `Output/<model>_meshes.csv` — cell counts, maximum wall `yPlus`, peak
  bottom-wall friction and its location, top-wall reattachment location,
  iterations, and run time for each mesh.
- `Output/<model>_GCI.csv` — the three-mesh values, estimated convergence
  order, extrapolated value, fine- and medium-mesh GCI percentages, and
  convergence type for peak friction, peak location, and reattachment.

Results are also printed in the terminal. Review the convergence behavior and
uncertainty before selecting the mesh used in the final `Simulations/Cases/`
comparisons; the script does not select or copy that mesh automatically.

To update the study, refresh the copied data and run log, then rerun `GCI.py`.
Matching output tables are overwritten.

**Current scope:** the analysis assumes this project's wall names, normalized
units, and two-dimensional mesh refinement, with effective spacing based on
cell count. GCI estimates need interpretation, especially for oscillatory or
poorly converged results.
