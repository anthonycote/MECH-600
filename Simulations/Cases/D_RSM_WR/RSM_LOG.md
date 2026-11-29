# Case D: EB-RSM, wall-resolved — setup log

Reference: OpenFOAM v2412 tutorial `verificationAndValidation/turbulenceModels/planeChannel` (setup `EBRSM`).
Rule: one change per step; each step keeps everything from the previous one.
Check before every run (20 iterations): model coefficients as intended, every equation solved
(≥ 1 linear-solver iteration), no warnings.

---

## Reference — the tutorial itself

| Item | Result |
|---|---|
| Case | plane channel, Re_τ = 395, 10 × 100 cells, y⁺ = 0.5 |
| Run | 100 000 iterations, ~8 min |
| Residuals | all equations → 1e-11 … 1e-12, smoothly |
| Physics | Re_τ = 394 (target 395) |

**Conclusion:** EB-RSM with default settings converges cleanly in an attached channel flow.

---

## Step 0 — tutorial settings on our case

| Item | Source | Setting |
|---|---|---|
| Mesh, inlet, outlet | our case (C, medium) | 76 800 cells, y⁺ ≈ 0.5; DNS inlet (U, k, ε, R); outlet p = 0 |
| Model | tutorial | `EBRSM`, all defaults (`couplingFactor 0`, `simpleGradientDiffusion false`) |
| Wall BCs | tutorial | R = 0, k = 0, f = 0, ε `epsilonWallFunction` + `lowReCorrection`, ν_t `nutLowReWallFunction` |
| Schemes | tutorial (= C) | linearUpwind (U), limitedLinear 1 (R, ε, f), Gauss linear corrected (laplacian) |
| Linear solvers | tutorial | all: `tolerance 1e-12; relTol 0; minIter 3` |
| Algorithm, relaxation | tutorial | SIMPLEC; U 0.7, R 0.4, ε 0.5, f 0.5 |
| Start | — | uniform: U = 0, k and ε = slit-averaged inlet values, R = ⅔k I, f = 1 |

| Check (20 iterations) | |
|---|---|
| Coefficients | as the tutorial |
| Equations solved | all, every iteration |
| Warnings | none |

| Result | |
|---|---|
| Outcome | **Diverged** at iteration 58 |
| First problem | Top wall, 2nd cell from the wall, just past the slit lip (x = 0.5 → 0.8), from iteration ~20 |
| What happens | Rxx, Ryy → 0 (correct at a wall), but Rxy flips sign every few iterations and grows (−5e-5, +1e-4, −3e-4, +1e-3, −1e-3): a growing numerical oscillation |
| Then | Spreads (iteration 40), ε collapses, blow-up at the bottom wall x ≈ ±1.8 |

**Conclusion (first guess, disproved in step 1):** the tensor turbulent diffusion of R drives Rxy unstable.
Next: `simpleGradientDiffusion true`.

---

## Step 1 — `simpleGradientDiffusion true`

| Item | Setting |
|---|---|
| Change | `EBRSMCoeffs { simpleGradientDiffusion true; }` |

**What it does:** replaces the tensor diffusivity of the R and ε equations, D = (C_μ/σ) τ R + ν I,
by a scalar one, D = ν_t/σ + ν (Lardeau & Manceau 2014).
**Effect:** a model change (diffusion of R and ε), so it can change the results slightly, not only convergence.

| Check (20 iterations) | |
|---|---|
| Coefficients | `simpleGradientDiffusion true`, rest as step 0 |
| Equations solved | all, every iteration |
| Warnings | none |

| Result | |
|---|---|
| Outcome | **Diverged** at iteration 115; all equations solved every iteration |
| First problem | Same cell, same way as step 0 (top wall, 2nd cell, slit lip; Rxy flips sign and grows) |

**Conclusion:** no effect on this failure: diffusion is not the cause. Not kept (it is a model change).

**Cause, from the EB-RSM source (v2412):** the near-wall redistribution term φʷ = −5 (ε/k)[2 sym(R·nn) − ½(R:nn)(nn+I)]
is explicit. For a wall with n = (0,1): φʷ_xy = −5 (ε/k) Rxy, while the implicit near-wall dissipation is only +(ε/k) Rxy.
Where ε/k dominates the cell (k collapsed, ε ≈ 0.7), one iteration gives Rxy_new = (1 − 6α) Rxy_old,
with α the R relaxation factor: **stable only for α < 1/3**. Tutorial α = 0.4 → factor −1.4 (sign flip + growth, as observed).
Ryy has the same term but is clipped at 0 by `boundNormalStress`; Rxy is not clipped.
In the tutorial channel k does not collapse near the wall, so ε/k stays small there.

---

## Step 2 — R relaxation 0.4 → 0.25 (step 0 settings)

| Item | Setting |
|---|---|
| Change | `relaxationFactors { equations { R 0.25; } }`; `simpleGradientDiffusion` back to default (false) |

**What it does:** keeps the explicit near-wall redistribution of Rxy stable: factor (1 − 6α) = −0.5 per iteration.
**Effect:** convergence only.

| Check (20 iterations) | |
|---|---|
| Difference from step 0 | R relaxation only |
| Equations solved | all, every iteration |
| Warnings | none |

| Result (3000 iterations) | |
|---|---|
| Outcome | **Stable**: no divergence, no non-realizable cells, all equations solved every iteration |
| But | Turbulence dies out: cells with k > 1e-6 fall from 15 548 (it. 500) to 8 927 (it. 3000), 12 % of the domain; only the jet core keeps k (fed by the inlet) |
| Flow | Laminar-like and unsteady: U, p residuals ~1e-2 and rising, C_f,max jumps 0.023–0.032, 15–25 sign changes on the top wall |

**Conclusion:** the relaxation fixes the numerical instability. But the run starts from rest (U = 0):
no shear → no production while the uniform turbulence decays; with P = −R·∇U, R ≈ 0 cannot grow back,
so the solver drifts to a "no turbulence" solution. (The tutorial starts with U = U_bulk.)
Next: start from a flow with turbulence where the flow is: the converged SST solution of case C.

---

## Step 3 — start from the SST solution (case C)

| Item | Setting |
|---|---|
| Change | 0/ internal fields from C (medium, converged): U, p, k, ν_t copied; R = ⅔k I − 2ν_t S; ε = 0.09 k ω |

**What it does:** starts with velocity gradients and turbulence already consistent with each other.
**Effect:** convergence only (the converged answer does not depend on the start).

| Check (20 iterations) | |
|---|---|
| Difference from step 2 | internal fields of 0/ only (settings and BCs identical) |
| Equations solved | all, every iteration |
| Warnings | none |

| Result (3000 iterations) | it. 250 | it. 1000 | it. 2000 | it. 3000 |
|---|---|---|---|---|
| Cells with k > 1e-6 | 70 217 | 50 097 | 39 106 | 36 390 |
| Mean k | 6.9e-3 | 6.5e-3 | 5.5e-3 | 4.6e-3 |
| x_R right / left | 15.0 / 15.0 | 13.3 / 13.3 | 12.8 / 12.8 | 12.7 / 13.1 |
| Top-wall sign changes | 1 | 2 | 2 | 12 |
| C_f,max | 0.0263 | 0.0280 | 0.0282 | 0.0296 |

**Conclusion:** stable (all equations solved, realizable), but not settling: turbulence decays in the wall jet
(y < 0.05) and under the top wall; mean k at 3 < |x| < 10 falls from ~1e-2 to ~3e-3; from ~2500 the flow breaks up.
Same direction as step 2, slower. Note: the normalised R and ε residuals (~1e-13) are not meaningful here
(dominated by the near-wall diagonal); convergence is judged from the fields and point quantities.
Next: k budget (P vs ε) across the wall jet, start vs iteration 3000 — model or numerics?

Continued 3000 → 4500 (nothing changed), to see whether the decay was a start-up transient:

| Iteration | Mean k | Cells k > 1e-6 | x_R right / left | Top-wall sign changes | C_f,max |
|---|---|---|---|---|---|
| 3000 | 4.6e-3 | 36 390 | 12.7 / 13.1 | 12 | 0.0296 |
| 4000 | 3.5e-3 | 32 016 | 15.3 / 15.1 | 9 | 0.0302 |
| 4500 | 3.0e-3 | 29 964 | 16.1 / 13.7 | 7 | 0.0274 |

**Conclusion:** not a transient: k keeps decaying, the flow is unsteady and asymmetric (x_R 12.4–16.1, left ≠ right).
Next: k budget (P vs ε) across the wall jet and shear layer, SST start vs iteration 4500.
