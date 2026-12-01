import SM09.NormalizedExpm1

namespace SM09

open Filter
open scoped Topology

noncomputable def surfaceNorm (s a : ℝ) : ℝ :=
  -(s * normalizedSinh (a * s / 2) / normalizedSinh (a / 2)) ^ 2

noncomputable def bottomNorm (u b : ℝ) : ℝ :=
  u * normalizedExpm1 (b * u) / normalizedExpm1 (-b)

theorem surface_normalized (s a : ℝ) (ha : 0 ≤ a) :
    stableSurface s a = surfaceNorm s a := by
  rcases ha.eq_or_lt with h | h
  · subst a
    simp [stableSurface, surfaceNorm]
  · have ha0 : a ≠ 0 := ne_of_gt h
    have hh : a / 2 ≠ 0 := by linarith
    have hz : Real.sinh (a / 2) ≠ 0 :=
      ne_of_gt (Real.sinh_pos_iff.mpr (by linarith))
    by_cases hs : s = 0
    · subst s
      simp [stableSurface, surfaceNorm, h]
    · have harg : a * s / 2 ≠ 0 := div_ne_zero (mul_ne_zero ha0 hs) (by norm_num)
      unfold stableSurface surfaceNorm
      rw [if_pos h, normalizedSinh_of_ne_zero harg, normalizedSinh_of_ne_zero hh]
      field_simp <;> ring

theorem bottom_normalized (u b : ℝ) (hb : 0 ≤ b) :
    stableBottom u b = bottomNorm u b := by
  rcases hb.eq_or_lt with h | h
  · subst b
    simp [stableBottom, bottomNorm]
  · have hb0 : b ≠ 0 := ne_of_gt h
    have hn : -b ≠ 0 := neg_ne_zero.mpr hb0
    have he : Real.exp (-b) < 1 := by
      rw [← Real.exp_zero]
      exact Real.exp_lt_exp.mpr (by linarith)
    have hz : expm1 (-b) ≠ 0 := by
      unfold expm1
      linarith
    by_cases hu : u = 0
    · subst u
      simp [stableBottom, bottomNorm, expm1, h]
    · have harg : b * u ≠ 0 := mul_ne_zero hb0 hu
      unfold stableBottom bottomNorm
      rw [if_pos h, normalizedExpm1_of_ne_zero harg, normalizedExpm1_of_ne_zero hn]
      field_simp [hz, hb0, hu] <;> ring

theorem surfaceNorm_continuousAt_zero (s : ℝ) :
    ContinuousAt (surfaceNorm s) 0 := by
  have h1 : ContinuousAt (fun a : ℝ => normalizedSinh (a * s / 2)) 0 := by
    have hc : ContinuousAt normalizedSinh ((fun a : ℝ => a * s / 2) 0) := by
      simpa using normalizedSinh_continuousAt_zero
    have hi : ContinuousAt (fun a : ℝ => a * s / 2) 0 := by
      exact (continuousAt_id.mul continuousAt_const).div_const 2
    exact ContinuousAt.comp (f := fun a : ℝ => a * s / 2) (x := (0 : ℝ)) hc hi
  have h2 : ContinuousAt (fun a : ℝ => normalizedSinh (a / 2)) 0 := by
    have hc : ContinuousAt normalizedSinh ((fun a : ℝ => a / 2) 0) := by
      simpa using normalizedSinh_continuousAt_zero
    have hi : ContinuousAt (fun a : ℝ => a / 2) 0 := by
      exact continuousAt_id.div_const 2
    exact ContinuousAt.comp (f := fun a : ℝ => a / 2) (x := (0 : ℝ)) hc hi
  unfold surfaceNorm
  exact (((continuousAt_const.mul h1).div h2 (by simp)).pow 2).neg

theorem bottomNorm_continuousAt_zero (u : ℝ) :
    ContinuousAt (bottomNorm u) 0 := by
  have h1 : ContinuousAt (fun b : ℝ => normalizedExpm1 (b * u)) 0 := by
    have hc : ContinuousAt normalizedExpm1 ((fun b : ℝ => b * u) 0) := by
      simpa using normalizedExpm1_continuousAt_zero
    have hi : ContinuousAt (fun b : ℝ => b * u) 0 :=
      continuousAt_id.mul continuousAt_const
    exact ContinuousAt.comp (f := fun b : ℝ => b * u) (x := (0 : ℝ)) hc hi
  have h2 : ContinuousAt (fun b : ℝ => normalizedExpm1 (-b)) 0 := by
    have hc : ContinuousAt normalizedExpm1 ((fun b : ℝ => -b) 0) := by
      simpa using normalizedExpm1_continuousAt_zero
    exact hc.comp (by fun_prop)
  unfold bottomNorm
  exact (continuousAt_const.mul h1).div h2 (by simp)

theorem surface_right_limit (s : ℝ) :
    Tendsto (stableSurface s) (𝓝[Set.Ioi 0] 0) (𝓝 (stableSurface s 0)) := by
  have h : Tendsto (surfaceNorm s) (𝓝[Set.Ioi 0] 0) (𝓝 (stableSurface s 0)) := by
    rw [surface_normalized s 0 (le_refl _)]
    exact (surfaceNorm_continuousAt_zero s).tendsto.mono_left nhdsWithin_le_nhds
  apply h.congr'
  filter_upwards [self_mem_nhdsWithin] with a ha
  exact (surface_normalized s a (Set.mem_Ioi.mp ha).le).symm

theorem bottom_right_limit (u : ℝ) :
    Tendsto (stableBottom u) (𝓝[Set.Ioi 0] 0) (𝓝 (stableBottom u 0)) := by
  have h : Tendsto (bottomNorm u) (𝓝[Set.Ioi 0] 0) (𝓝 (stableBottom u 0)) := by
    rw [bottom_normalized u 0 (le_refl _)]
    exact (bottomNorm_continuousAt_zero u).tendsto.mono_left nhdsWithin_le_nhds
  apply h.congr'
  filter_upwards [self_mem_nhdsWithin] with b hb
  exact (bottom_normalized u b (Set.mem_Ioi.mp hb).le).symm

theorem stableBottom_continuous_input (b u : ℝ) :
    ContinuousAt (fun v : ℝ => stableBottom v b) u := by
  by_cases hb : 0 < b
  · simp only [stableBottom, if_pos hb, expm1, div_eq_mul_inv]
    fun_prop
  · simpa only [stableBottom, if_neg hb] using
      (continuousAt_id : ContinuousAt (fun v : ℝ => v) u)

theorem stable_surface_limit (s b : ℝ) :
    Tendsto (fun a : ℝ => stable s a b) (𝓝[Set.Ioi 0] 0) (𝓝 (stable s 0 b)) := by
  exact (stableBottom_continuous_input b (stableSurface s 0)).tendsto.comp
    (surface_right_limit s)

theorem stable_bottom_limit (s a : ℝ) :
    Tendsto (fun b : ℝ => stable s a b) (𝓝[Set.Ioi 0] 0) (𝓝 (stable s a 0)) := by
  exact bottom_right_limit (stableSurface s a)

#print axioms surface_normalized
#print axioms bottom_normalized
#print axioms stable_surface_limit
#print axioms stable_bottom_limit

end SM09
