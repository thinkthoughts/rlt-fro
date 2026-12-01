import SM09.SeparateLimits

namespace SM09

open Filter
open scoped Topology

noncomputable def jointNorm (s : ℝ) (p : ℝ × ℝ) : ℝ :=
  bottomNorm (surfaceNorm s p.1) p.2

theorem jointNorm_continuousAt_origin (s : ℝ) :
    ContinuousAt (jointNorm s) ((0 : ℝ), (0 : ℝ)) := by
  let z : ℝ × ℝ := (0, 0)
  have hfst : ContinuousAt (fun p : ℝ × ℝ => p.1) z :=
    continuous_fst.continuousAt
  have hsnd : ContinuousAt (fun p : ℝ × ℝ => p.2) z :=
    continuous_snd.continuousAt
  have hs : ContinuousAt (fun p : ℝ × ℝ => surfaceNorm s p.1) z :=
    ContinuousAt.comp (f := fun p : ℝ × ℝ => p.1) (x := z)
      (surfaceNorm_continuousAt_zero s) hfst
  have harg : ContinuousAt (fun p : ℝ × ℝ => p.2 * surfaceNorm s p.1) z :=
    hsnd.mul hs
  have hneg : ContinuousAt (fun p : ℝ × ℝ => -p.2) z := hsnd.neg
  have hc1 : ContinuousAt normalizedExpm1
      ((fun p : ℝ × ℝ => p.2 * surfaceNorm s p.1) z) := by
    simpa [z] using normalizedExpm1_continuousAt_zero
  have hc2 : ContinuousAt normalizedExpm1 ((fun p : ℝ × ℝ => -p.2) z) := by
    simpa [z] using normalizedExpm1_continuousAt_zero
  have he1 : ContinuousAt
      (fun p : ℝ × ℝ => normalizedExpm1 (p.2 * surfaceNorm s p.1)) z :=
    ContinuousAt.comp (f := fun p : ℝ × ℝ => p.2 * surfaceNorm s p.1)
      (x := z) hc1 harg
  have he2 : ContinuousAt (fun p : ℝ × ℝ => normalizedExpm1 (-p.2)) z :=
    ContinuousAt.comp (f := fun p : ℝ × ℝ => -p.2) (x := z) hc2 hneg
  have hn : (fun p : ℝ × ℝ => normalizedExpm1 (-p.2)) z ≠ 0 := by
    simp [z]
  exact (hs.mul he1).div he2 hn

theorem stable_joint_limit (s : ℝ) :
    Tendsto (fun p : ℝ × ℝ => stable s p.1 p.2)
      (𝓝[Set.Ici (0 : ℝ) ×ˢ Set.Ici (0 : ℝ)] ((0 : ℝ), (0 : ℝ)))
      (𝓝 (-(s ^ 2))) := by
  have hzero : jointNorm s (0, 0) = -(s ^ 2) := by
    simp [jointNorm, bottomNorm, surfaceNorm]
  have h : Tendsto (jointNorm s)
      (𝓝[Set.Ici (0 : ℝ) ×ˢ Set.Ici (0 : ℝ)] ((0 : ℝ), (0 : ℝ)))
      (𝓝 (-(s ^ 2))) := by
    rw [← hzero]
    exact (jointNorm_continuousAt_origin s).tendsto.mono_left nhdsWithin_le_nhds
  apply h.congr'
  filter_upwards [self_mem_nhdsWithin] with p hp
  have ha : 0 ≤ p.1 := hp.1
  have hb : 0 ≤ p.2 := hp.2
  unfold stable jointNorm
  rw [surface_normalized s p.1 ha, bottom_normalized _ p.2 hb]

theorem prove06 : claim06 := by
  refine ⟨?_, ?_, ?_⟩
  · intro s b _
    exact stable_surface_limit s b
  · intro s a _
    exact stable_bottom_limit s a
  · intro s _
    exact stable_joint_limit s

#print axioms jointNorm_continuousAt_origin
#print axioms stable_joint_limit
#print axioms prove06

end SM09
