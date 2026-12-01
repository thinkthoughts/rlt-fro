import SM09.Claims

namespace SM09

theorem prove01 : claim01 := by
  intro x
  have h := Real.cosh_two_mul (x / 2)
  rw [show 2 * (x / 2) = x by ring] at h
  have hp := Real.cosh_sq_sub_sinh_sq (x / 2)
  nlinarith

private theorem sinh_half_ne {a : ℝ} (ha : 0 < a) :
    Real.sinh (a / 2) ≠ 0 := by
  have hp : 0 < a / 2 := by linarith
  exact ne_of_gt (Real.sinh_pos_iff.mpr hp)

private theorem surface_eq (s a : ℝ) :
    originalSurface s a = stableSurface s a := by
  unfold originalSurface stableSurface
  split_ifs with ha
  · have hn := prove01 (a * s)
    have hd := prove01 a
    have hz := sinh_half_ne ha
    rw [show 1 - Real.cosh (a * s) = - (2 * Real.sinh (a * s / 2) ^ 2) by linarith, hd]
    field_simp <;> ring
  · rfl

private theorem bottom_eq (u b : ℝ) :
    bottom u b = stableBottom u b := by
  unfold bottom stableBottom expm1
  split_ifs
  · rw [show -(Real.exp (-b) - 1) = 1 - Real.exp (-b) by ring]
  · rfl

theorem prove02 : claim02 := by
  intro s a b _
  unfold original stable
  rw [surface_eq, bottom_eq]

private theorem surface_left (a : ℝ) : stableSurface (-1) a = -1 := by
  unfold stableSurface
  split_ifs with ha
  · rw [show a * (-1) / 2 = -(a / 2) by ring, Real.sinh_neg]
    rw [neg_div, div_self (sinh_half_ne ha)]
    norm_num
  · norm_num

private theorem surface_right (a : ℝ) : stableSurface 0 a = 0 := by
  unfold stableSurface
  split_ifs <;> simp

private theorem bottom_left (b : ℝ) : bottom (-1) b = -1 := by
  unfold bottom
  split_ifs with hb
  · have he : Real.exp (-b) < 1 := by
      rw [← Real.exp_zero]
      exact Real.exp_lt_exp.mpr (by linarith)
    have hz : 1 - Real.exp (-b) ≠ 0 := by linarith
    rw [show b * (-1) = -b by ring]
    apply (div_eq_iff hz).2
    ring
  · rfl

private theorem bottom_right (b : ℝ) : bottom 0 b = 0 := by
  unfold bottom
  split_ifs <;> simp

theorem prove03 : claim03 := by
  intro a b _ _
  unfold stable
  rw [surface_left, surface_right, ← bottom_eq, ← bottom_eq, bottom_left, bottom_right]
  exact ⟨rfl, rfl⟩

#print axioms prove01
#print axioms prove02
#print axioms prove03

end SM09
