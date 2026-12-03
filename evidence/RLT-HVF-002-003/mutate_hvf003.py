"""Isolated mutation checks for RLT-HVF-003; run with candidate venv Python.

Usage: python mutate_hvf003.py ~/hvf-003
No modifications to the candidate checkout. Requires numpy, scipy, xarray, pytest.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PIN = "73042d00481770e549f6b2ccddab9c88b6273403"
MUTANTS = {
    "count_guard_removed": ('if isinstance(n, (bool, np.bool_)) or not isinstance(n, (int, np.integer)) or n < 2:', 'if False:'),
    "empty_guard_removed": ('values.size == 0 or not np.all(np.isfinite(values))', 'not np.all(np.isfinite(values))'),
    "source_finite_guard_removed": ('values.size == 0 or not np.all(np.isfinite(values))', 'values.size == 0'),
    "bounds_guard_removed": ('if not b > a:', 'if False:'),
    "count_postcheck_removed": ('len(axis) == n', 'True'),
    "finite_postcheck_removed": ('and np.all(np.isfinite(axis))', 'and True'),
    "first_postcheck_removed": ('and axis[0] == a', 'and True'),
    "monotonicity_postcheck_removed": ('and np.all(axis[1:] > axis[:-1])', 'and True'),
    "halfopen_postcheck_removed": ('and axis[-1] < b', 'and True'),
    "closed_endpoint": ('num=int(n), endpoint=False', 'num=int(n), endpoint=True'),
    "arange_reintroduced": ('np.linspace(a, b, num=int(n), endpoint=False)', 'np.arange(a, b, (b - a) / n)'),
    "longitude_pairing_swapped": ('_target_axis(grid.lon, len(grid.eta_rho))', '_target_axis(grid.lon, len(grid.xi_rho))'),
    "latitude_pairing_swapped": ('_target_axis(grid.lat, len(grid.xi_rho))', '_target_axis(grid.lat, len(grid.eta_rho))'),
    "interpolation_method_changed": ('"bilinear"', '"conservative"'),
}

def main():
    root = Path(sys.argv[1]).expanduser().resolve()
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if head != PIN:
        raise SystemExit(f"Expected {PIN}, got {head}")
    # Read committed files, not potentially modified working-tree copies.
    def committed(path):
        return subprocess.check_output(["git", "-C", str(root), "show", f"{PIN}:{path}"])
    src = committed("analysis/roms_regrid.py").decode()
    tests = ["test_roms_regrid_metadata.py", "test_roms_regrid_cardinality.py"]
    failures = []
    killed = []
    redundant = []
    with tempfile.TemporaryDirectory(prefix="hvf003-mutations-") as tmp:
        work = Path(tmp)
        (work / "analysis").mkdir()
        (work / "tests").mkdir()
        for name in tests:
            (work / "tests" / name).write_bytes(committed("tests/" + name))
        target = work / "analysis/roms_regrid.py"
        def run(label, code):
            target.write_text(code)
            cache = work / "analysis/__pycache__"
            if cache.exists():
                shutil.rmtree(cache)
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
            p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--tb=short", "tests"],
                               cwd=work, env=env, text=True, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT)
            print(f"{label}: exit={p.returncode}", flush=True)
            print(p.stdout, flush=True)
            return p.returncode, p.stdout
        rc, output = run("candidate", src)
        if rc != 0 or "39 passed" not in output:
            raise SystemExit("Baseline gate failed")
        for label, (old, new) in MUTANTS.items():
            if old not in src:
                raise SystemExit(f"Mutation anchor missing: {label}")
            mutated = src.replace(old, new)
            compile(mutated, label, "exec")
            rc, output = run(label, mutated)
            if rc == 1 and " failed" in output and "ERROR collecting" not in output:
                killed.append(label)
            elif rc == 0 and label == "finite_postcheck_removed":
                # With ordered finite endpoints, monotonicity and endpoint guards,
                # interior finiteness is implied. Retain the explicit defensive check.
                redundant.append(label)
            else:
                failures.append((label, rc))
    print(f"Killed: {len(killed)}/{len(MUTANTS)}")
    print("Redundant guard survivors:", redundant)
    print("Unexpected results:", failures)
    return int(bool(failures))

if __name__ == "__main__":
    sys.exit(main())
