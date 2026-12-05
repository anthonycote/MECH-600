# Convergence histories

**Status: Included project workflow.** Convergence inputs and plots for cases
B, C, and D are provided. Supply the same input structure to plot another case.

This folder plots solver residuals and monitored flow quantities against
iteration, so convergence can be assessed using both residuals and physical
results. The current examples contain Case B, C, and D data.

## 1. Copy the input data

From a case's `postProcessing/` folder, copy the `solverInfo...`, `CfMax`, and
`sampleWalls` folders into `Data/<case-name>/`, keeping their inner folders:

```text
Data/<case-name>/
├── solverInfo.../0/solverInfo.dat
├── CfMax/0/fieldMinMax.dat
└── sampleWalls/<time>/wallShearStress_topWall.raw
```

Use data from the same run. Include wall samples at multiple saved times to
show how reattachment evolves, rather than only the final sample. The case
must be configured to generate these histories; the plotting script does not
run OpenFOAM or generate missing samples. Keep only one `solverInfo...` folder
per case, since the script selects the first matching folder.

## 2. Run the plotter

Requires Python 3, NumPy, and Matplotlib. Open a terminal in this `Convergence`
folder and specify the case folder name:

```bash
python3 Plot_convergence.py D_RSM_WR
```

Multiple case names can be supplied in the same command. Each must have its
required data; running without a case name does not generate plots.

## 3. Read the outputs

The script creates two PDFs for each case in `Figures/`:

- `convergence_<case-name>.pdf` — maximum wall-friction magnitude, upper-wall
  reattachment location, and initial solver residuals against iteration.
- `convergence_<case-name>_legend.pdf` — a separate legend for the residuals.

To update the figures, refresh the input copies and rerun the command.
Matching PDFs are overwritten.

**Current scope:** the script expects this project's normalized units, wall
names, and OpenFOAM output format. DNS reference lines and plotting ranges are
set in the script. Maximum friction is taken over the walls recorded by
`CfMax`; reattachment uses the right-hand upper wall. At least one finite
reattachment value is needed to set the plot range.
