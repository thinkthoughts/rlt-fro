import SM09.Proofs

namespace SM09

private theorem surface_mono (s₁ s₂ a : ℝ)
    (h12 : s₁ ≤ s₂) (h2 : s₂ ≤ 0) :
    stableSurface s₁ a ≤ stableSurface s₂ a := by
  unfold stableSurface
  split_ifs with ha
  · have hpos : 0 < Real.sinh (a / 2) :=
      Real.sinh_pos_iff.mpr (by linarith)
    have harg : a * s₁ / 2 ≤ a * s₂ / 2 := by
      linarith [mul_le_mul_of_nonneg_left h12 ha.le]
    have harg2 : a * s₂ / 2 ≤ 0 := by
      linarith [mul_nonpos_of_nonneg_of_nonpos ha.le h2]
    have hnum := Real.sinh_le_sinh.mpr harg
    have hnum2 := Real.sinh_nonpos_iff.mpr harg2
    have hratio := div_le_div_of_nonneg_right hnum hpos.le
    have hratio2 := div_nonpos_of_nonpos_of_nonneg hnum2 hpos.le
    nlinarith [mul_nonneg (sub_nonneg.mpr hratio)
      (show 0 ≤ -(Real.sinh (a * s₁ / 2) / Real.sinh (a / 2) +
        Real.sinh (a * s₂ / 2) / Real.sinh (a / 2)) by linarith)]
  · nlinarith [mul_nonneg (sub_nonneg.mpr h12)
      (show 0 ≤ -(s₁ + s₂) by linarith)]

private theorem bottom_mono (u v b : ℝ) (huv : u ≤ v) :
    stableBottom u b ≤ stableBottom v b := by
  unfold stableBottom expm1
  split_ifs with hb
  · have he : Real.exp (-b) < 1 := by
      rw [← Real.exp_zero]
      exact Real.exp_lt_exp.mpr (by linarith)
    have hden : 0 ≤ -(Real.exp (-b) - 1) := by linarith
    have hnum : Real.exp (b * u) - 1 ≤ Real.exp (b * v) - 1 :=
      sub_le_sub_right (Real.exp_le_exp.mpr
        (mul_le_mul_of_nonneg_left huv hb.le)) 1
    exact div_le_div_of_nonneg_right hnum hden
  · exact huv

theorem prove05 : claim05 := by
  intro s₁ s₂ a b _ h12 h2 _ _
  unfold stable
  exact bottom_mono _ _ _ (surface_mono s₁ s₂ a h12 h2)

theorem prove04 : claim04 := by
  intro s a b hs
  rcases hs with ⟨hl, hr, ha, hb⟩
  obtain ⟨hend₁, hend₂⟩ := prove03 a b ha hb
  have hlo := prove05 (-1) s a b (le_refl _) hl hr ha hb
  have hhi := prove05 s 0 a b hl hr (le_refl _) ha hb
  rw [hend₁] at hlo
  rw [hend₂] at hhi
  exact ⟨hlo, hhi⟩

#print axioms prove04
#print axioms prove05

end SM09
