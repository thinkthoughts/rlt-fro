# RT-6D.1 — Post-merge verification

**Observed:** 2026-12-07  
**Scope:** ROMS-Tools PR [#744](https://github.com/CWorthy-ocean/roms-tools/pull/744), automatically included velocity component vertical regridding.  
**Result:** PASS for scoped post-merge regression verification.

## Revision identity

- Submitted head: `f38b1aa7692ef637ac987f8dc6b264499f2c7d30`
- Upstream merge: `9de7a8d7fb27683c446adebc0868bee0859f98f4`
- GitHub merge time: 2026-12-07T18:46:22Z
- Operator worktree: `~/rt-744-merged`

Operator reported exact HEAD identity and clean working tree. Git diff between submitted and merged revisions returned exit 0 for `roms_tools/analysis/roms_output.py` and `roms_tools/tests/test_analysis/test_roms_output.py`.

## Operator-executed independent VPS replay

```sh
PY="$HOME/micromamba/envs/rlt-rt744/bin/python"
PYTHONPATH="$PWD" "$PY" -m pytest -q -rs roms_tools/tests/test_analysis/test_roms_output.py
PYTHONPATH="$PWD" "$PY" -m pytest -q -rs roms_tools/tests/test_analysis/test_roms_output.py --use_dask
```

| Mode | Passed | Skipped | Failures | Runtime |
|---|---:|---:|---:|---:|
| Eager | 26 | 2 | 0 | 63.83 s |
| Dask | 26 | 2 | 0 | 121.34 s |

Both skips per mode require ffmpeg (test lines 323 and 365). Each run reported one matplotlib open-figure warning. Eager warning traceback identifies the merged worktree. Results are transcribed from operator terminal output; raw logs and package-version inventory for this replay were not supplied. Source correspondence is scoped to the two named files.

## Limits

This is an independent operator replay of the accepted software correction, not a full upstream CI replay, external audit, Lean kernel proof, or physical ocean model validation. No new source changes or upstream pull request were required.
