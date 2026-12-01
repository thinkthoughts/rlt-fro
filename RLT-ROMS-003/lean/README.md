# RLT-ROMS-003e — Formal verification replay

The operator reported a successful build of proof commit 02c0b31e5918191f7e6c7149561275ab59144689, six proved claims, fourteen accepted axiom reports and unchanged registered statements/configuration. The operator subsequently reported saved replay exit 0 and all eight top-level evidence checksums OK. See [replay report](../REPLAY-REPORT.md). Raw evidence is retained on the operator VPS; independent inspection remains pending.

Run on a trusted Linux host with Python 3.10+, Git, elan and network access:

```bash
python3 verify.py "$HOME/rlt-research/roms003e-replay-002" &&
(cd "$HOME/rlt-research/roms003e-replay-002" && sha256sum -c SHA256SUMS)
```

The output directory must be new and outside the source repository. A new project is extracted from the pinned proof commit; no existing .lake build is reused. Mathlib's published cache is retrieved and trusted (not a source rebuild of the entire dependency closure). The script checks nine dependency revisions and tracked cleanliness, compares the five original registered files byte-for-byte, compiles the local proof modules and separately elaborates Audit.lean against all six registered claims. It requires exactly fourteen named axiom reports with no axiom outside the permitted set. It checks source hashes and dependency identities again before writing certificate.json and a local evidence checksum manifest. The certificate is an operator-generated replay record, not a signature or standalone proof object. The SHA256SUMS file covers the top-level evidence files; project source hashes are in the certificate. The verifier and audit are themselves trusted inputs; retain the repository revision when sharing results.

No change to the scientific benchmark verdict or physical validation follows from this proof replay. Independent reproduction and a full dependency-source rebuild remain separate obligations. Do not run lake update or silently change pins.
