# RLT-ROMS-004 — Mathematical-to-implementation correspondence

Historical initial restricted correspondence checker (004a); operator replay passed, subsequently challenged by 004b. December 1, 2026.

## Registered mapping

The active SM09 CSF function in each of two Fortran files is selected by its pinned full-file Git blob and exact line range. Baseline 053513016e14d7dbae03ec73477c4e728fa778f7; UR-2 afc9c1055309e93937db78a374d443f3d4d7be5a; Lean definitions at 02c0b31e5918191f7e6c7149561275ab59144689.

| Fortran representation | Lean mathematical representation |
|---|---|
| sc, theta_s, theta_b, csrf | s, a, b, u |
| theta_s > 0.D0 | 0 < a |
| (1.D0-cosh(theta_s*sc))/(cosh(theta_s)-1.D0) | originalSurface positive branch |
| -(sinh(0.5D0*theta_s*sc)/sinh(0.5D0*theta_s))**2 | stableSurface positive branch |
| -sc**2 | both surface else branches: -(s^2) |
| theta_b > 0.D0 | 0 < b |
| (exp(theta_b*csrf)-1.D0)/(1.D0-exp(-theta_b)) | bottom positive branch |
| expm1(theta_b*csrf)/(-expm1(-theta_b)) | stableBottom positive branch |
| CSF=csrf | both bottom else branches: u |
| sequential csrf then CSF assignments | original and stable compositions |

The factor 0.5 is exactly one half in the intended real interpretation. Fortran unary minus and exponentiation are interpreted according to the registered expressions. The Lean definitions preserve the else branches, while the six proof claims are registered on nonnegative parameters. The mapping is manually reviewed, not mechanically derived from a parser or verified compiler.

## Acceptance gates

COR-01: pin four full source blobs and exact function ranges. COR-02/03/04: match the complete restricted tokenized statement sequence, including declarations, control flow, assignments and function termination, rather than searching for substrings. COR-05: check the exact candidate C binding declaration (name, c_double, value argument); the mathematical expm1 is exp(x)-1 over reals. The C function's actual rounding and ABI behavior are not proved by the declaration. COR-06: reject 39 fixed negative mutations and accept four benign lexical controls; compare working Lean definition bytes with the frozen source. The mutation population is finite and not exhaustive.

The checker accepts only the registered lexical patterns (case/whitespace and supported comments/continuation). It is not a general Fortran parser, does not model all fixed-form syntax, does not prove preprocessing selects the function, and does not certify floating-point semantics. Mutants exercise the region matcher or Lean byte lock, not the Git blob gate alone. The checker deliberately rejects unregistered equivalent rewrites; source correspondence is narrower than semantic equivalence.

## Reproduction

From a trusted checkout of rlt-fro with the pinned Lean commit available, use Python 3.10+ and a local UCLA-ROMS repository containing both pinned commits. The output directory must be new and outside both repositories.

```bash
python3 /var/www/rlt-fro/RLT-ROMS-004/check_correspondence.py \
  --roms "$HOME/rlt-research/ucla-roms-ur002" \
  --out "$HOME/rlt-research/roms004a-replay-001"
(cd "$HOME/rlt-research/roms004a-replay-001" && sha256sum -c SHA256SUMS)
```

The initial checker replay passed but 004b identified 16 policy mismatches. See [CONSOLIDATED-004f.md](CONSOLIDATED-004f.md) for subsequent repaired checker, context experiments and their scope. Independent review remains pending. RLT-ROMS-003 real-valued proof replay PASS and RLT-ROMS-002 numerical replay PASS are separate results. Integration-001 exact benchmark FAIL remains unchanged. No new upstream PR or physical validation is implied.
