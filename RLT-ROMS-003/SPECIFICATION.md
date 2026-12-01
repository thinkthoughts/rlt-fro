# RLT-ROMS-003 — SM09 mathematical specification

Status: all six registered propositions kernel-verified; operator replay PASS. December 1, 2026. See [replay report](REPLAY-REPORT.md).

## Scope and source identity

Baseline: 053513016e14d7dbae03ec73477c4e728fa778f7.
UR-2: afc9c1055309e93937db78a374d443f3d4d7be5a.
Sources: src/set_scoord.F and Tools-Roms/set_depth.F, active SM09 CSF implementations only. The registered domain is real s in [-1,0] and real a,b >= 0, where a=theta_s and b=theta_b. Negative parameter branches, floating-point overflow/underflow, compiler semantics and other stretching variants are outside this specification.

## Definitions over the reals

    A(s,a) = (1-cosh(a*s))/(cosh(a)-1)   if a>0
             -s^2                         otherwise
    S(s,a) = -(sinh(a*s/2)/sinh(a/2))^2   if a>0
             -s^2                         otherwise
    B(u,b) = (exp(b*u)-1)/(1-exp(-b))     if b>0
             u                            otherwise
    C_old(s,a,b) = B(A(s,a),b)
    C_new(s,a,b) = B(S(s,a),b)

Define expm1(x)=exp(x)-1 mathematically, not as a statement about the C library implementation. For b>0, B(u,b)=expm1(b*u)/(-expm1(-b)). Both denominators are positive on their positive-parameter branches. All theorems use the domain above except where explicitly broadened.

## Obligation register

| ID | Exact intended claim | Status |
|---|---|---|
| SM09-01 | For every real x, cosh(x)-1=2*sinh(x/2)^2. | Kernel-verified; operator replay PASS |
| SM09-02 | C_old(s,a,b)=C_new(s,a,b) on registered domain. | Kernel-verified; operator replay PASS |
| SM09-03 | C_new(-1,a,b)=-1 and C_new(0,a,b)=0. | Kernel-verified; operator replay PASS |
| SM09-04 | -1 <= C_new(s,a,b) <= 0. | Kernel-verified; operator replay PASS |
| SM09-05 | If -1 <= s1 <= s2 <= 0 then C_new(s1,a,b) <= C_new(s2,a,b). | Kernel-verified; operator replay PASS |
| SM09-06 | For fixed admissible s,b, right limit as a tends to 0 is C_new(s,0,b); for fixed admissible s,a, right limit as b tends to 0 is C_new(s,a,0); joint right limit as (a,b) tends to (0,0) is -s^2. | Kernel-verified; operator replay PASS |

## Derivations (not kernel certificates)

01. Expand sinh(x/2) using exp, square, and use exp(x/2)*exp(-x/2)=1. The result is (exp(x)+exp(-x))/2-1=cosh(x)-1.

02. For a>0, sinh(a/2)>0; apply 01 to numerator and denominator and cancel the common factor 2. At a=0 both branches are -s^2. For b>0, exp(-b)<1 gives a positive denominator; substitution of expm1 is definitional. At b=0 both branches return their surface input.

03. Oddness of sinh gives S(-1,a)=-1; sinh(0)=0 gives S(0,a)=0. The quadratic branch gives the same endpoints. B(-1,b)=-1 and B(0,b)=0, by direct substitution for b>0 and identity for b=0.

04. For -1<=s<=0, 0<=-a*s/2<=a/2; sinh is increasing and nonnegative on nonnegative arguments, so its ratio is in [0,1] and the negative square is in [-1,0]. At a=0 use 0<=s^2<=1. B maps [-1,0] into itself by monotonicity and its endpoint values.

05. For fixed a>0, as s increases from -1 to 0 the nonnegative quantity sinh(-a*s/2)/sinh(a/2) decreases; its negative square increases. For a=0 the negative square is increasing on [-1,0]. For b>0, exp(b*u) is increasing in u and its denominator is positive; for b=0 B is identity. Composition preserves monotonicity.

06. Define normalized functions H(x)=sinh(x)/x and E(x)=(exp(x)-1)/x for x!=0, extended by 1 at zero. Their continuity at zero follows from the derivatives of sinh and exp at zero. For a>0 the surface ratio rewrites as s*H(a*s/2)/H(a/2), including s=0 by the extension. For b>0, B(u,b)=u*E(b*u)/E(-b), including u=0. These expressions also equal the zero branches. For fixed s, continuity of these normalized expressions near a=b=0, with denominators tending to 1, yields the separate and joint limits; for the surface limit at a fixed positive b use continuity of B in u. No claim about uniform convergence or arbitrary finite-precision inputs is made.

## Lean proof roadmap (historical)

Pin Lean and mathlib revisions in a separate research project before claiming a build. Define the real-valued piecewise expressions and expm1 explicitly. Prove 01 and denominator positivity first, then 02, endpoints, bounds and monotonicity. For 06 register normalized functions and prove their continuous extensions using derivative/limit lemmas, then prove the separate right limits and joint limit on the nonnegative quadrant. Record exact theorem types, proof dependencies, axiom inspection, source correspondence and clean replay. No sorry, admit or new axioms as substitutes for proof. This roadmap has been executed for all six claims in the pinned Lean project; see the replay report. Do not treat numerical evidence as a proof or real identities as floating-point equivalence.

## Acceptance boundary

RLT-ROMS-002 reports a successful bounded numerical replay (116,756 evaluations). RLT-ROMS-001 records Integration-001 exact scientific benchmark FAIL, despite aggregate differences within three ULPs. UR-2 is not approved for scientific acceptance by this specification. No benchmark modification, physical validation, or upstream submission is implied. The formal research remains independent of PRs #112 and #113.
