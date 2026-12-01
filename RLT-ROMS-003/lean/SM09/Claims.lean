import SM09.Definitions

namespace SM09
open Filter
open scoped Topology

-- Registered propositions, not proof declarations.
def claim01 : Prop :=
  ∀ x : ℝ, Real.cosh x - 1 = 2 * (Real.sinh (x / 2)) ^ 2

def claim02 : Prop :=
  ∀ s a b : ℝ, domain s a b → original s a b = stable s a b

def claim03 : Prop :=
  ∀ a b : ℝ, 0 ≤ a → 0 ≤ b → stable (-1) a b = -1 ∧ stable 0 a b = 0

def claim04 : Prop :=
  ∀ s a b : ℝ, domain s a b → -1 ≤ stable s a b ∧ stable s a b ≤ 0

def claim05 : Prop :=
  ∀ s₁ s₂ a b : ℝ, -1 ≤ s₁ → s₁ ≤ s₂ → s₂ ≤ 0 →
    0 ≤ a → 0 ≤ b → stable s₁ a b ≤ stable s₂ a b

def claim06 : Prop :=
  (∀ s b : ℝ, domain s 0 b →
    Tendsto (fun a : ℝ => stable s a b) (𝓝[Set.Ioi 0] 0) (𝓝 (stable s 0 b))) ∧
  (∀ s a : ℝ, domain s a 0 →
    Tendsto (fun b : ℝ => stable s a b) (𝓝[Set.Ioi 0] 0) (𝓝 (stable s a 0))) ∧
  (∀ s : ℝ, domain s 0 0 →
    Tendsto (fun p : ℝ × ℝ => stable s p.1 p.2)
      (𝓝[Set.Ici (0 : ℝ) ×ˢ Set.Ici (0 : ℝ)] ((0 : ℝ), (0 : ℝ))) (𝓝 (-(s ^ 2))))

end SM09
