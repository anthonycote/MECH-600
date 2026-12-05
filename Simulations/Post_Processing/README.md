# Post-processing

**Status: Completed project workflow.** Inputs, extracted comparisons, and
figures for cases A–D are included. Rerun the workflow when input data change.

This folder extracts the available simulation results and DNS reference data
into a common format, then plots them together for comparison.

## 1. Copy the sampled results

After sampling a simulation case, copy its `sampleLines` and `sampleWalls`
folders from openFOAM:

```text
<case>/postProcessing/
```

into here:

```text
Post_Processing/Data/<case-name>/
```

Keep the time folders inside them. For example:

```text
Data/C_SST_WR/
├── sampleLines/<time>/
└── sampleWalls/<time>/
```

Copy both folders from the same run and time. Repeat for each case you want
to compare. The extractor finds the case folders automatically and selects
the latest time available in each sampling folder.

The DNS reference inputs belong in `Data/DNS/`; the two required files are
already provided in the working folder. Keep them there when copying this
workflow elsewhere.

## 2. Extract the results

With Python 3, NumPy, and Matplotlib installed, open a terminal in this
`Post_Processing` folder and run:

```bash
python3 Extract_DNS_results.py
python3 Extract_RANS_results.py
```

These convert the reference data and sampled simulation results into CSV
files under `Output/DNS/` and `Output/<case-name>/`. The files contain wall
friction, flow profiles, and summary quantities for comparison.

## 3. Generate the comparisons

Run:

```bash
python3 Plot_results.py
```

This combines the extracted cases with the DNS reference and saves the
comparison plots and summary table in `Figures/`:

- `Cf_wall.pdf` — wall-friction comparison.
- `profiles.pdf` — velocity and turbulence profiles.
- `anisotropy.pdf` — distribution of turbulence among the three directions.
- `point_quantities.txt` — peak friction, its location, and reattachment comparison.
- `along_x.pdf` — comparisons of profile-derived quantities along the wall jet.
- `*_slide.pdf` and `legend_*_slide.pdf` — slide-format figures and separate
  legends, including profiles grouped as A/B and C/D.

`ParaView/` contains the Case D contour state, color presets, and exported
images. When loading the state on another computer, remap its saved input paths
to your own Case D solution. The state needs locally generated solver fields;
these are not included with the shared setup.

To update the figures after a new run, refresh the copied samples and repeat
steps 2 and 3. Matching output files are overwritten; old case folders in
`Output/` remain included in the plots.

**Current scope:** this workflow expects the project's sampling format and
case-name prefixes `A`–`D`. For eddy-viscosity models, stresses are reconstructed
from `k`, `nut`, and velocity gradients. When sampled `R` columns are present
(as in Case D), the extractor uses the Reynolds stresses directly instead.
Keep the expected `U`, `k`, `nut`, and `grad(U)` columns in both cases; include
`R` when sampling an RSM case.
