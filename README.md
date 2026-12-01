# MECH 600 — Computational Turbulence

RANS study of a planar impinging jet using OpenFOAM.

**Team:** Ali Al Abed and Anthony Côté  
**Course:** MECH 600, McGill University — Fall 2026

## Project aim

Study mesh convergence and assess how turbulence models and wall treatments
affect predictions, using DNS data for validation. 

## Repository structure

- `Documents/` — proposal, reference papers, and presentation.
- `Data/` — reference DNS datasets.
- `Simulations/` — OpenFOAM cases, mesh studies, and supporting tools.

### Simulations

- `Cases/` — selected cases used for the final turbulence-model and
  wall-treatment comparisons, using meshes chosen from the
  mesh-independence studies.
- `Mesh_Independence_Study/` — mesh-refinement cases, results, and
  convergence analysis for each model.
- `Post_Processing/` — tools for extracting results, comparing against
  DNS, and generating plots.
- `Scripts/` — supporting utilities, including inlet-profile generation and convergence-history plotting.

## Status

The four comparison case setups (A–D), their three-mesh studies, and current
post-processing and convergence workflows are included. See the folder READMEs
for required inputs and run instructions. Generated solver fields are kept
locally; sampled analysis inputs and comparison figures are shared.

The presentation PDF is available in `Documents/Presentation/`. Further
refinements to analysis and documentation may follow.
