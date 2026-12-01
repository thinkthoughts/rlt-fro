#!/usr/bin/env python3
"""UR-2 bounded numerical regression. Python 3.10+, mpmath, Docker.
Run prepare, execute and verify in that order; see README.md.
"""
import argparse
import hashlib
import itertools
import math
import re
import subprocess
from pathlib import Path

BASE = "053513016e14d7dbae03ec73477c4e728fa778f7"
CAND = "afc9c1055309e93937db78a374d443f3d4d7be5a"
IMAGE = "ghcr.io/dafyddstephenson/roms_gfortran_build_env@sha256:461bc586f351f1b6f8121f910f0e35571f22fcdbfd2d6104b3c66d52684a6eea"
NAMES = ("baseline_model", "baseline_tools", "candidate_model", "candidate_tools")
THETA = (0.0, 1e-12, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4,
         0.001, 0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
DRIVER = """program evaluate_csf
  implicit none
  real(kind=8) :: sc, ts, tb, result
  real(kind=8), external :: CSF
  integer :: ios
  do
    read(*, *, iostat=ios) sc, ts, tb
    if (ios < 0) exit
    if (ios /= 0) stop 2
    result = CSF(sc, ts, tb)
    write(*, '(ES26.17E3)') result
  end do
end program evaluate_csf
"""

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def cases():
    return list(itertools.product([-i/100 for i in range(101)], THETA, THETA))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def manifest(out, name, files):
    (out / name).write_text("".join(f"{digest(out / f)}  {f}\n" for f in files))

def check_manifest(out, name, files):
    expected = "".join(f"{digest(out / f)}  {f}\n" for f in files)
    require((out / name).read_text() == expected, f"{name}: mismatch")

INPUTS = [n + ".f" for n in NAMES] + ["driver.f90", "inputs.txt", "source-identities.txt"]
RESULTS = [n + ".results" for n in NAMES] + ["execution.log"]
def prepare(repo, out):
    out.mkdir(parents=True, exist_ok=False)
    for version, commit in (("baseline", BASE), ("candidate", CAND)):
        for component, path in (("model", "src/set_scoord.F"),
                                ("tools", "Tools-Roms/set_depth.F")):
            raw = subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:{path}"])
            lines = raw.decode().splitlines()
            start = next(i for i, line in enumerate(lines)
                         if re.match(r"\s*function\s+CSF\s*\(", line, re.I))
            end = next(i for i in range(start+1, len(lines))
                       if lines[i].split("!")[0].strip().lower() == "end")
            (out / f"{version}_{component}.f").write_text("\n".join(lines[start:end+1])+"\n")
    (out / "driver.f90").write_text(DRIVER)
    (out / "inputs.txt").write_text("".join(f"{s!r} {ts!r} {tb!r}\n" for s,ts,tb in cases()))
    (out / "source-identities.txt").write_text(f"baseline {BASE}\ncandidate {CAND}\nimage {IMAGE}\n")
    manifest(out, "INPUT-SHA256SUMS", INPUTS)
    print("PREPARE PASS: four extracted functions; 29189 cases")

def execute(out, sudo):
    check_manifest(out, "INPUT-SHA256SUMS", INPUTS)
    require(not any((out / f).exists() for f in RESULTS), "Use a fresh prepared directory; results already exist")
    shell = """set -eu
cd /evidence
sha256sum -c INPUT-SHA256SUMS
micromamba run -n roms-ci gfortran --version
for name in baseline_model baseline_tools candidate_model candidate_tools
do
    micromamba run -n roms-ci gfortran -O2 "$name.f" driver.f90 -o "/tmp/$name"
    micromamba run -n roms-ci "/tmp/$name" < inputs.txt > "$name.results"
    test "$(wc -l < "$name.results")" -eq 29189
    echo "PASS: $name"
done
"""
    cmd = (["sudo"] if sudo else []) + ["docker", "run", "--rm", "--cpus=2",
        "--memory=4g", "-v", f"{out}:/evidence", "--entrypoint", "/bin/bash", IMAGE, "-c", shell]
    with (out / "execution.log").open("w") as log:
        p = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
    print((out / "execution.log").read_text(), end="")
    require(p.returncode == 0, f"Container exit {p.returncode}")
    check_manifest(out, "INPUT-SHA256SUMS", INPUTS)
    manifest(out, "RESULT-SHA256SUMS", RESULTS)
    print("EXECUTE PASS: 116756 evaluations")

def verify(out):
    import mpmath as mp
    check_manifest(out, "INPUT-SHA256SUMS", INPUTS)
    check_manifest(out, "RESULT-SHA256SUMS", RESULTS)
    registered = cases()
    actual = [tuple(map(float, line.split())) for line in (out / "inputs.txt").read_text().splitlines()]
    require(actual == registered and len(actual) == 29189, "Input grid mismatch")
    mp.mp.dps = 80
    def ref(s, ts, tb):
        s, ts, tb = map(mp.mpf, (s, ts, tb))
        csrf = (1-mp.cosh(ts*s))/(mp.cosh(ts)-1) if ts > 0 else -s**2
        return (mp.exp(tb*csrf)-1)/(1-mp.exp(-tb)) if tb > 0 else csrf
    refs = [ref(*c) for c in actual]
    outputs = {}
    lines = [f"mpmath {mp.__version__}; decimal precision {mp.mp.dps}"]
    accepted = True
    for name in NAMES:
        values = [float(line) for line in (out / (name+".results")).read_text().splitlines()]
        require(len(values) == len(refs), f"{name}: output count")
        errors = [abs(mp.mpf(v)-r) for v,r in zip(values,refs) if math.isfinite(v)]
        nonfinite = len(values)-len(errors)
        maximum = max(errors) if errors else mp.inf
        lines.extend([name, f"Evaluations: {len(values)}", f"Nonfinite: {nonfinite}",
                      f"Maximum finite absolute error: {mp.nstr(maximum,18)}"])
        if name.startswith("candidate"):
            ok = nonfinite == 0 and maximum <= mp.mpf("2e-15")
            accepted = accepted and ok
            lines.append("Numerical acceptance: " + ("PASS" if ok else "FAIL"))
        outputs[name] = values
    equal = outputs["candidate_model"] == outputs["candidate_tools"]
    accepted = accepted and equal
    lines.append("Model and Tools-Roms correspondence: " + ("PASS" if equal else "FAIL"))
    lines.append("UR-2 NUMERICAL VERIFICATION: " + ("PASS" if accepted else "FAIL"))
    report = "\n".join(lines)+"\n"
    (out / "numerical-comparison.txt").write_text(report)
    print(report, end="")
    require(accepted, "Candidate acceptance failed")
    data = dict(zip(actual, outputs["candidate_model"]))
    sc = sorted({s for s,ts,tb in actual})
    eps = 1e-12
    groups = [
        ("Surface", [abs(data[s,eps,b]-data[s,0.0,b]) for s in sc for b in THETA]),
        ("Bottom", [abs(data[s,t,eps]-data[s,t,0.0]) for s in sc for t in THETA]),
        ("Joint", [abs(data[s,eps,eps]-data[s,0.0,0.0]) for s in sc]),
    ]
    boundary = "\n".join(f"{name}: {len(err)} comparisons; maximum difference {max(err):.17g}"
                         for name,err in groups)+"\nUR-2 BOUNDARY ANALYSIS COMPLETE\n"
    (out / "boundary-comparison.txt").write_text(boundary)
    print(boundary, end="")
    manifest(out, "SHA256SUMS", INPUTS+RESULTS+["INPUT-SHA256SUMS","RESULT-SHA256SUMS",
        "numerical-comparison.txt","boundary-comparison.txt"])
    check_manifest(out, "SHA256SUMS", INPUTS+RESULTS+["INPUT-SHA256SUMS","RESULT-SHA256SUMS",
        "numerical-comparison.txt","boundary-comparison.txt"])
    print("EVIDENCE MANIFEST: PASS")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare","execute","verify"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--sudo", action="store_true", help="Use sudo docker for execute")
    a = parser.parse_args()
    out = a.out.resolve()
    if a.stage == "prepare":
        require(a.repo is not None, "--repo required")
        prepare(a.repo.resolve(), out)
    elif a.stage == "execute":
        execute(out, a.sudo)
    else:
        verify(out)
if __name__ == "__main__":
    main()
