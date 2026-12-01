import SM09.NormalizedSinh

namespace SM09

/-- Normalized expm1, with its removable singularity filled at zero. -/
noncomputable def normalizedExpm1 (x : ℝ) : ℝ :=
  if x = 0 then 1 else expm1 x / x

@[simp] theorem normalizedExpm1_zero : normalizedExpm1 0 = 1 := by
  simp [normalizedExpm1]

theorem normalizedExpm1_of_ne_zero {x : ℝ} (hx : x ≠ 0) :
    normalizedExpm1 x = expm1 x / x := by
  simp [normalizedExpm1, hx]

theorem normalizedExpm1_continuousAt_zero : ContinuousAt normalizedExpm1 0 := by
  have hd : HasDerivAt Real.exp 1 0 := by
    simpa using Real.hasDerivAt_exp 0
  have hc := hd.continuousAt_div
  have he : normalizedExpm1 =
      Function.update (fun x : ℝ => (Real.exp x - Real.exp 0) / (x - 0)) 0 1 := by
    funext x
    by_cases hx : x = 0
    · subst x
      simp [normalizedExpm1]
    · simp [normalizedExpm1, expm1, Function.update, hx]
  rw [he]
  exact hc

#print axioms normalizedExpm1_continuousAt_zero

end SM09
