import SM09.Order

namespace SM09

/-- Normalized sinh with its removable singularity filled by the derivative at zero. -/
noncomputable def normalizedSinh (x : ℝ) : ℝ :=
  if x = 0 then 1 else Real.sinh x / x

@[simp] theorem normalizedSinh_zero : normalizedSinh 0 = 1 := by
  simp [normalizedSinh]

theorem normalizedSinh_of_ne_zero {x : ℝ} (hx : x ≠ 0) :
    normalizedSinh x = Real.sinh x / x := by
  simp [normalizedSinh, hx]

theorem normalizedSinh_continuousAt_zero : ContinuousAt normalizedSinh 0 := by
  have hd : HasDerivAt Real.sinh 1 0 := by
    simpa using Real.hasDerivAt_sinh 0
  have hc := hd.continuousAt_div
  have he : normalizedSinh =
      Function.update (fun x : ℝ => (Real.sinh x - Real.sinh 0) / (x - 0)) 0 1 := by
    funext x
    by_cases hx : x = 0
    · subst x
      simp [normalizedSinh]
    · simp [normalizedSinh, Function.update, hx]
  rw [he]
  exact hc

#print axioms normalizedSinh_continuousAt_zero

end SM09
