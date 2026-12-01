#!/usr/bin/env python3
"""RLT-ROMS-001: six bounded UR-4 shell control-flow tests.
Usage: python3 test_ur004.py /path/to/Examples/code_check/do_test_roms.sh
No real ROMS build or MPI execution. Requires Bash and standard Unix utilities.
"""
from pathlib import Path
import tempfile
import subprocess
import os
import shutil
import sys

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: test_ur004.py PATH_TO_DO_TEST_ROMS_SH")
    source = Path(sys.argv[1]).resolve(strict=True)
    cases = [
        ("cleanup_failure", "github_gnu", 17, 0, 0, 0),
        ("compile_failure", "github_gnu", 0, 18, 0, 0),
        ("mpirun_failure", "github_gnu", 0, 0, 19, 0),
        ("srun_failure", "expanse", 0, 0, 20, 0),
        ("benchmark_failure", "github_gnu", 0, 0, 0, 21),
        ("success", "github_gnu", 0, 0, 0, 0),
    ]
    for name, platform, clean, build, run, compare in cases:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            examples = root / "Examples"
            shared = examples / "code_check"
            work = examples / "test" / "code_check"
            binpath = root / "bin"
            for p in (shared, work, binpath):
                p.mkdir(parents=True)
            for p in (
                shared / "diag.opt", shared / "test_roms.py",
                examples / "Makefile", work.parent / "sample.h",
                work.parent / "cppdefs.opt", work.parent / "param.opt",
                work / "benchmark.in",
            ):
                p.touch()
            shutil.copy(source, work / "do_test_roms.sh")
            stubs = {
                "make": 'if [ "$1" = "compile_clean" ]; then\n'
                        '    echo clean >> "$TRACE"\n'
                        '    exit "$CLEAN_RC"\nfi\n'
                        'echo build >> "$TRACE"\nexit "$BUILD_RC"\n',
                "mpirun": 'echo mpirun >> "$TRACE"\nexit "$RUN_RC"\n',
                "srun": 'echo srun >> "$TRACE"\nexit "$RUN_RC"\n',
                "python3": 'echo compare >> "$TRACE"\nexit "$COMPARE_RC"\n',
            }
            for cmd, body in stubs.items():
                p = binpath / cmd
                p.write_text("#!/bin/bash\n" + body)
                p.chmod(0o755)
            trace = root / "trace.txt"
            env = dict(os.environ, PATH=str(binpath) + ":" + os.environ["PATH"],
                       ROMS_ROOT=str(root), TRACE=str(trace), CLEAN_RC=str(clean),
                       BUILD_RC=str(build), RUN_RC=str(run), COMPARE_RC=str(compare))
            result = subprocess.run(["bash", "do_test_roms.sh", platform],
                                    cwd=work, env=env, capture_output=True,
                                    text=True, timeout=30)
            expected = clean or build or run or compare
            stages = trace.read_text().splitlines()
            wanted = ["clean"]
            if not clean:
                wanted.append("build")
                if not build:
                    wanted.append("srun" if platform == "expanse" else "mpirun")
                    if not run:
                        wanted.append("compare")
            if result.returncode != expected or stages != wanted:
                raise RuntimeError((name, result.returncode, expected, stages, wanted,
                                    result.stdout, result.stderr))
            print(f"PASS: {name}, exit={expected}, stages={stages}")
    print("UR-4: ALL SIX BEHAVIORAL TESTS PASS")

if __name__ == "__main__":
    main()
