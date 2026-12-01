#!/usr/bin/env python3
"""Replay the pinned SM09 proof sources in a new directory, using trusted mathlib cache."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

PROOF = "02c0b31e5918191f7e6c7149561275ab59144689"
REGISTRATION = "381fdce860a8b7632df9a3ade530912e7108c757"
ROOT = "RLT-ROMS-003/lean/"
SOURCES = ["SM09.lean","SM09/Definitions.lean","SM09/Claims.lean","SM09/Proofs.lean","SM09/Order.lean","SM09/NormalizedSinh.lean","SM09/NormalizedExpm1.lean","SM09/SeparateLimits.lean","SM09/JointLimit.lean","lean-toolchain","lakefile.toml","lake-manifest.json"]
REGISTERED = ["SM09/Definitions.lean", "SM09/Claims.lean",
              "lean-toolchain", "lakefile.toml", "lake-manifest.json"]
THEOREMS = {f"prove{i:02d}" for i in range(1, 7)} | {
    "normalizedSinh_continuousAt_zero", "normalizedExpm1_continuousAt_zero",
    "surface_normalized", "bottom_normalized", "stable_surface_limit",
    "stable_bottom_limit", "jointNorm_continuousAt_origin", "stable_joint_limit"}
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def sha(data):
    return hashlib.sha256(data).hexdigest()

def logrun(cmd, cwd, log):
    print("RUN:", " ".join(cmd), flush=True)
    with log.open("wb") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for line in p.stdout:
            f.write(line)
            print(line.decode("utf-8", errors="replace").rstrip(), flush=True)
        rc = p.wait()
    require(rc == 0, f"{cmd}: exit {rc}")

def axiom_check(text):
    found = {}
    for name, raw in re.findall(r"'SM09\.([^']+)' depends on axioms: \[([^\]]*)\]", text):
        require(name not in found, f"Duplicate axiom report: {name}")
        axioms = {s.strip() for s in raw.split(",") if s.strip()}
        require(axioms <= ALLOWED, f"Unapproved axiom: {name}: {axioms}")
        found[name] = sorted(axioms)
    require(set(found) == THEOREMS, f"Axiom reports mismatch: {set(found) ^ THEOREMS}")
    return found

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    here = Path(__file__).resolve().parent
    repo = Path(git(here, "rev-parse", "--show-toplevel").decode().strip())
    out = a.out.resolve()
    require(not out.exists(), "Output directory must be new")
    require(not out.is_relative_to(repo), "Output must be outside repository")
    out.mkdir(parents=True)
    work = out / "project"
    work.mkdir()
    originals = {}
    for name in SOURCES:
        data = git(repo, "show", PROOF + ":" + ROOT + name)
        if name in REGISTERED:
            require(data == git(repo, "show", REGISTRATION + ":" + ROOT + name),
                    f"Registration changed: {name}")
        dest = work / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        originals[name] = sha(data)
    audit = (here / "Audit.lean").read_bytes()
    (work / "Audit.lean").write_bytes(audit)
    originals["Audit.lean"] = sha(audit)
    # Record the actual verifier and audit bytes; they are inputs to this replay.
    (out / "verify.py").write_bytes(Path(__file__).read_bytes())
    (out / "source-sha256.json").write_text(json.dumps(originals, indent=2)+"\n")
    logrun(["lean", "--version"], work, out / "lean-version.log")
    require("version 4.19.0" in (out / "lean-version.log").read_text()
            and "6caaee842e94" in (out / "lean-version.log").read_text(), "Unexpected Lean version")
    logrun(["lake", "--version"], work, out / "lake-version.log")
    logrun(["lake", "exe", "cache", "get"], work, out / "cache.log")
    manifest = json.loads((work / "lake-manifest.json").read_text())
    def deps():
        result = {}
        for pkg in manifest["packages"]:
            d = work / manifest["packagesDir"] / pkg["name"]
            actual = git(d, "rev-parse", "HEAD").decode().strip()
            require(actual == pkg["rev"], f"Dependency revision mismatch: {pkg['name']}")
            require(not git(d, "status", "--porcelain", "--untracked-files=no").strip(),
                    f"Tracked dependency changes: {pkg['name']}")
            result[pkg["name"]] = actual
        return result
    dep_revs = deps()
    logrun(["lake", "build"], work, out / "build.log")
    logrun(["lake", "env", "lean", "Audit.lean"], work, out / "audit.log")
    report = axiom_check((out / "audit.log").read_text())
    require(deps() == dep_revs, "Dependencies changed during build")
    for name, digest in originals.items():
        require(sha((work / name).read_bytes()) == digest, f"Source changed: {name}")
    cert = {"schema": "RLT-ROMS-003e-v1", "status": "PASS",
            "proof_commit": PROOF, "registration_commit": REGISTRATION,
            "primary_obligations": 6, "axiom_inspections": report,
            "dependencies": dep_revs, "sources": originals,
            "scope": "Pinned real-valued SM09 claims; trusted Lean, Lake, Git and mathlib cache",
            "scientific_benchmark": "UR-2 integration exact equality FAIL",
            "independent_reproduction": "not established by this script"}
    (out / "certificate.json").write_text(json.dumps(cert, indent=2)+"\n")
    files = sorted(p for p in out.iterdir() if p.is_file())
    (out / "SHA256SUMS").write_text("".join(f"{sha(p.read_bytes())}  {p.name}\n" for p in files))
    print("RLT-ROMS-003e: PASS — six claims, fourteen axiom reports, nine dependency identities")

if __name__ == "__main__":
    main()
