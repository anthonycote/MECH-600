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
Next: `couplingFactor 1` (the symptom is now on the momentum side).

---

## Step 4 — `couplingFactor 1` (step 3 settings and start)

| Item | Setting |
|---|---|
| Change | `EBRSMCoeffs { couplingFactor 1; }` + `div(devRhoReff) Gauss linear` |

**What it does:** adds an implicit ν_t Laplacian to the momentum equation and subtracts it explicitly (damps the R–U coupling).
**Effect:** convergence only (cancels at convergence, up to a small stencil difference).

| Check (20 iterations) | |
|---|---|
| Difference from step 3 | the two lines above; same start |
| Equations solved | all, every iteration |
| Warnings | none |

| Result (1500 iterations) | Step 3 | Step 4 |
|---|---|---|
| Mean k at 500 / 1000 / 1500 | 6.78 / 6.53 / 5.88 e-3 | 6.73 / 6.48 / 6.00 e-3 |
| Cells k > 1e-6 at 1500 | 43 124 | 43 056 |
| x_R right at 1500 | 12.73 | 13.02 |
| C_f,max at 1500 | 0.0285 | 0.0286 |

**Conclusion:** no real difference: the decay is not from the R–U coupling but inside the turbulence equations. Not kept.
Next: k budget (production vs dissipation) across the wall jet and under the top wall, start vs decayed state.

---

## Diagnostic — k budget (no new run)

Production P = −R:∇U and ε on lines across the flow at x = 2, 4, 8; uniform start (step 2, it. 500 and 3000)
and SST start (step 3, it. 0 and 4500).

| Finding | Example |
|---|---|
| In every dead region, k is at the floor but ε is not | x = 8, y = 0.6, SST start it. 4500: k = 1.5e-15, ε = 1.9e-2 |
| Same in the uniform start, already by it. 500 | wall jet at x = 4 and 8: k = 1e-15, ε ≈ 3e-3 |
| P = 0 there (R = 0), so P/ε = 0: no recovery | |

**Cause, from the EB-RSM source (v2412):** the ε equation has + fvm::Sp(Cstability/k, ε) on the left and
+ Cstability·ε_old/k on the right (cancels at convergence). Each iteration it pulls ε towards its old value with
strength Cstability/k ≈ 10¹⁶ where k → 1e-15: **ε is frozen where k is small.** Then ε/k is huge, any new R is
destroyed immediately (normal stresses pushed negative and clipped), and k cannot come back: a trap that grows.
Both starts fall into it; the start is not the problem.
Next: `Cstability` 10 → 0 (convergence-only term), from the uniform start.

---

## Step 5 — `Cstability 0` (step 2 settings, uniform start)

| Item | Setting |
|---|---|
| Change | `EBRSMCoeffs { Cstability 0; }` (default 10); start = uniform (as step 0/2); no couplingFactor |

**What it does:** removes the term that pulls ε towards its old value with strength Cstability/k.
**Effect:** convergence only (the term cancels at convergence).

| Check (20 iterations) | |
|---|---|
| Difference from step 2 | the line above only |
| Equations solved | all, every iteration |
| Warnings | none |

| Result (1500 iterations) | Step 2 (Cstability 10) | Step 5 (Cstability 0) |
|---|---|---|
| Cells with k > 1e-6 | 12 152 (16 %) | **76 522 (99.6 %)** |
| Mean k | 2.4e-3, stuck | 8.1e-3, still rising |
| x_R right / left | 35.0 / 36.5 (broken-up flow) | **14.73 / 14.74** |
| C_f,max | jumping | 0.0272 → 0.0283, smooth |
| U / p residual | rising | falling: 3e-4 / 3e-3 |

**Conclusion:** the trap is gone: ε follows k, turbulence fills the domain from a normal start, the flow stays
symmetric and the residuals fall. The R instability did not come back (R relaxation 0.25 is enough).
Not yet settled (x_R still creeping, k still rising). **Kept.** Next: continue the same run.

Continued (nothing changed):

| Iteration | x_R right / left | C_f,max | Mean k | U / p residual |
|---|---|---|---|---|
| 1500 | 14.73 / 14.74 | 0.02832 | 8.09e-3 | 3e-4 / 3e-3 |
| 2000 | 14.94 / 14.93 | 0.02822 | 8.61e-3 | |
| 2500 | 15.10 / 15.10 | 0.02809 | 8.95e-3 | |
| 3000 | 15.06 / 15.07 | 0.02803 | 9.16e-3 | 1.3e-4 / 1.1e-3 |

x_R levelling off at ~15.1, symmetric; C_f,max drifting down slowly; k rise slowing; residuals falling.
Secondary vortex inside the bubble still moving downstream (top-wall crossing 9.3 → 10.8).

| Iteration | Top-wall sign changes (x) | x_R right / left | C_f,max | Mean k | U / p residual |
|---|---|---|---|---|---|
| 3000 | 4.6, 7.5, 10.8, 15.1 | 15.06 / 15.07 | 0.02803 | 9.16e-3 | 1.3e-4 / 1.1e-3 |
| 4500 | 3.6, 8.6, 13.0, 15.0 | 15.02 / 15.03 | 0.02799 | 9.43e-3 | |
| 5000 | 3.2, 8.9 | 8.88 / 8.88 | 0.02799 | 9.49e-3 | |
| 6000 | 9.5 | 9.50 / 9.48 | 0.02802 | 9.59e-3 | 6e-5 / 1.7e-4 |

Up to 4500 the "x_R ≈ 15" was the end of a small attached region (x ≈ 13–15) inside the recirculation zone;
it shrank and vanished at ~5000, leaving one clean bubble reattaching at x ≈ 9.5 (DNS ≈ 10).
C_f,max steady at 0.0280; residuals still falling; x_R still creeping (+0.3 per 500 iterations): not yet converged.

| Iteration | x_R right / left | C_f,max | Mean k | U / p / ε residual |
|---|---|---|---|---|
| 6000 | 9.50 / 9.48 | 0.02802 | 9.59e-3 | 6e-5 / 1.7e-4 / 1e-4 |
| 7000 | 9.97 / 9.97 | 0.02805 | 9.68e-3 | |
| 8000 | 10.39 / 10.39 | 0.02807 | 9.77e-3 | |
| 9000 | 10.74 / 10.73 | 0.02809 | 9.84e-3 | 3e-5 / 5e-5 / 3e-5 |

Still one bubble, symmetric, all equations solved, no warnings. x_R still growing but slowing
(+0.24 → +0.17 per 500 iterations); C_f,max and k rising slowly. Not yet converged.
Scratch plot at 9000 (intermediate): C_f,max +2 % vs DNS, x_R +7 %; profiles and anisotropy closer to DNS than C (SST).

## Step 6 — linear-solver relTol 0.05 for p and U (tutorial 0)

**What it does:** each iteration, the p and U linear solves stop once their residual has dropped 20× (instead of
solving to 1e-12). `tolerance 1e-12; minIter 3` kept, so they are never skipped. **Only convergence cost, not the
result**: at convergence the equations are satisfied the same way.

Test: both from the step 5 solution at 9000, 3000 iterations, same 8 cores.

| | Inner iterations p / Ux / Uy | Wall time (3000 it.) | x_R at 10000 / 11000 / 12000 | C_f,max at 12000 | Mean k at 12000 |
|---|---|---|---|---|---|
| Step 5 (relTol 0) | 28 / 15 / 14 | 172 s | 11.02 / 11.24 / 11.42 | 0.02809 | 1.001e-2 |
| Step 6 (relTol 0.05) | 3 / 3 / 3 | 87 s | 11.02 / 11.24 / 11.41 | 0.02809 | 1.001e-2 |

All equations solved every iteration, no warnings, residuals identical. Same answer (≤ 0.01 in x_R), 2× faster. **Kept.**
x_R still growing but slowing (+0.15 → +0.08 per 500 iterations); residuals at 12000: U 1.2e-5, p 1e-5, ε 9e-6.

Continued with step 6 settings (nothing else changed):

| Iteration | x_R right / left | C_f,max | Mean k | U / p / ε residual |
|---|---|---|---|---|
| 12000 | 11.41 / 11.41 | 0.02809 | 1.001e-2 | 1.2e-5 / 1e-5 / 9e-6 |
| 14000 | 11.64 / 11.64 | 0.02809 | 1.011e-2 | |
| 16500 | 11.77 / 11.77 | 0.02808 | 1.021e-2 | 3.7e-6 / 3.7e-6 / 1.7e-6 |
| 18000 | 11.81 / 11.81 | 0.02808 | 1.024e-2 | |
| 19500 | 11.84 / 11.84 | 0.02809 | 1.027e-2 | 1.8e-6 / 6e-6 / 6e-7 |

**Settled:** x_R +0.01 per 500 iterations (final ≈ 11.9), C_f,max constant to 4 digits, mean k +0.1 % per 500,
residuals ~1e-6. 19 500 iterations in total (9000–19 500 cost ~5 min with step 6).

## Fine mesh check (scratch, 172 800 cells) — same settings as step 6, started from the converged medium solution (mapFields)

| Iteration | x_R right / left | C_f,max | Mean k | U / p residual |
|---|---|---|---|---|
| 1000 | 11.83 / 11.83 | 0.02810 | 1.034e-2 | |
| 2000 | 10.57 / 11.94 | 0.02811 | 1.044e-2 | (transient after mapping) |
| 3000 | 11.76 / 11.75 | 0.02812 | 1.051e-2 | 5e-5 / 2e-4 |
| 4500 | 11.40 / 11.40 | 0.02812 | 1.044e-2 | |
| 6000 | 11.59 / 11.55 | 0.02810 | 1.035e-2 | 4.5e-6 / 1.6e-5 |

All equations solved, no warnings. Not fully settled: x_R wanders 11.4–11.8, residuals flat at ~1e-5.
Compared with medium: C_f,max identical (0.0281), profiles of U, k, −uv at x/B = 1, 5, 9 overlap, x_R within ~0.3.
**The mesh is not what separates RSM from the DNS**: the remaining differences are the model.

## Coarse mesh check (scratch, 34 160 cells) — same settings as step 6, uniform start from rest (as the medium)

| Iteration | x_R right / left | C_f,max | Mean k | U / p residual |
|---|---|---|---|---|
| 3000 | 16.23 / 16.20 (3 crossings) | 0.02793 | 9.48e-3 | |
| 4000 | 10.61 / 10.64 (one bubble) | 0.02799 | 9.85e-3 | |
| 6000 | 11.50 / 11.51 | 0.02801 | 1.012e-2 | 2e-5 / 1.3e-5 |
| 10000 | 11.78 / 11.78 | 0.02801 | 1.033e-2 | |
| 20000 | 11.78 / 11.78 | 0.02801 | 1.035e-2 | 1e-8 / 3.6e-6 |

All equations solved, no warnings (one "bounding k" at iteration 1 only, from the 1.5e-16 wall value).
Fully converged by ~11 000 iterations (nothing changes after; U residual 1e-8). 3.5 min in total.
Same path as the medium from rest (multi-crossing phase, then one bubble). Same answer as medium and fine.

**Three meshes (scratch):** C_f,max 0.02801 / 0.02809 / 0.02810; x_R 11.78 / ~11.9 / 11.4–11.8 (coarse / medium / fine).
C_f,max mesh-independent at medium; x_R within ±0.2 on all meshes, vs DNS 10 → the x_R error is the model.
The finer the mesh, the harder it is to converge fully (coarse: exact; medium: slow creep; fine: slow wander).
