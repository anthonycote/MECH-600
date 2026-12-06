# MECH 600 — Computational Turbulence

RANS study of a confined planar impinging jet using OpenFOAM, with mesh
verification and comparison against DNS reference data.

**Team:** Ali Al Abed and Anthony Côté  
**Course:** MECH 600, McGill University — Fall 2026

## Study

The project evaluates turbulence models and near-wall treatments using
wall friction, reattachment location, mean-velocity profiles, and turbulence
statistics. Three-mesh studies estimate discretization uncertainty before
the selected cases are compared against DNS.

| Case | Model | Wall treatment |
|---|---|---|
| [A](Simulations/Cases/A_KEps_WF/) | k-epsilon | Wall functions with Spalding wall law |
| [B](Simulations/Cases/B_SST_WF/) | k-omega SST | Wall functions with Spalding wall law |
| [C](Simulations/Cases/C_SST_WR/) | k-omega SST | Wall-resolved |
| [D](Simulations/Cases/D_RSM_WR/) | EB-RSM | Wall-resolved |

## Repository structure

- `Documents/` — proposal, reference papers, presentation, and report.
- `Data/Duponcheel/` — reference DNS database; preserve its attribution headers.
- `Simulations/Cases/` — selected comparison setups, inlet data, and run scripts.
- `Simulations/Mesh_Independence_Study/` — coarse, medium, and fine cases,
  sampled inputs, and GCI analysis for each model.
- `Simulations/Post_Processing/` — extraction scripts, comparison figures,
  sampled inputs, and ParaView contour materials.
- `Simulations/Scripts/` — inlet-profile generation and convergence plotting.

## Requirements

- OpenFOAM **v2412**, MPI, and Bash for the case `Allrun` scripts.
- Python 3, NumPy **2.0 or newer**, and Matplotlib for analysis and plotting.
- ParaView to inspect computed fields and load the supplied contour state.
- A LaTeX installation for editing and building the report source.

## Run a case

Load the OpenFOAM environment, then adjust `NP` and CPU binding in the case's
`Allrun` for your machine. Match `numberOfSubdomains` in
`system/decomposeParDict`. The supplied CPU affinity targets the original
i9-12900K workstation; see the [case instructions](Simulations/Cases/README.md)
for the portable MPI launch example.

From the repository root, for example:

```bash
cd Simulations/Cases/C_SST_WR
bash Allrun
```

`Allrun` builds the mesh, runs the solver, reconstructs fields, and samples
results. Use a fresh case copy for an independent run, and inspect logs,
residuals, and monitored flow quantities before judging convergence.

## Analyze results

Follow the folder READMEs for required inputs and the order of operations:

1. [Mesh verification and GCI](Simulations/Mesh_Independence_Study/README.md).
2. [DNS and RANS extraction and comparison plots](Simulations/Post_Processing/README.md).
3. [Residual and flow-quantity convergence histories](Simulations/Scripts/Convergence/README.md).
4. [Generate mapped inlet profiles](Simulations/Scripts/Inlet_Profiles/README.md), if needed.

Sampled analysis inputs and comparison figures are included. Full solver fields,
processor directories, generated case meshes, and solver logs are excluded from
the shared simulation setups; rerun the cases to regenerate them. ParaView states
require remapping saved paths to your local computed fields.

## Documents and submission status

- [Presentation PDF](Documents/Presentation/CFD_Project_AlAbed_Cote.pdf)
  and [supporting figures](Documents/Presentation/figures/).
- [Report PDF](Documents/Report/CFD_Project_Report_AlAbed_Cote.pdf)
  and [LaTeX source](Documents/Report/mech501report.tex).
- [Proposal](Documents/Proposal/) and [reference papers](Documents/Papers/).

The report editing is complete, and the four comparison cases, mesh studies,
analysis inputs, scripts, figures, and presentation are included. The linked
report PDF is the edited version prepared for submission; its LaTeX source
and supporting materials are in `Documents/Report/`.

For the Git bonus, create the submission ZIP locally with the hidden `.git`
directory included and verify the history in an extracted copy. GitHub's
Download ZIP omits `.git`. The submission tag and archive are prepared separately
once the repository contents are approved for submission.

## Ready-to-upload case archive

[Submission/AlAbed_Cote.zip](Submission/AlAbed_Cote.zip) is the verified case
submission archive, including Git history. See the
[download and upload instructions](Submission/README.md).
