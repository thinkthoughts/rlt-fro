import Mathlib

namespace SM09

noncomputable def originalSurface (s a : ℝ) : ℝ :=
  if 0 < a then (1 - Real.cosh (a * s)) / (Real.cosh a - 1) else -(s ^ 2)

noncomputable def stableSurface (s a : ℝ) : ℝ :=
  if 0 < a then -(Real.sinh (a * s / 2) / Real.sinh (a / 2)) ^ 2 else -(s ^ 2)

noncomputable def expm1 (x : ℝ) : ℝ := Real.exp x - 1

noncomputable def bottom (u b : ℝ) : ℝ :=
  if 0 < b then (Real.exp (b * u) - 1) / (1 - Real.exp (-b)) else u

noncomputable def stableBottom (u b : ℝ) : ℝ :=
  if 0 < b then expm1 (b * u) / (-expm1 (-b)) else u

noncomputable def original (s a b : ℝ) : ℝ := bottom (originalSurface s a) b
noncomputable def stable (s a b : ℝ) : ℝ := stableBottom (stableSurface s a) b

def domain (s a b : ℝ) : Prop := -1 ≤ s ∧ s ≤ 0 ∧ 0 ≤ a ∧ 0 ≤ b

end SM09
