#!/usr/bin/env python3
"""Restricted SM09 source correspondence checker, not a Fortran semantics proof."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

BASE = "053513016e14d7dbae03ec73477c4e728fa778f7"
CAND = "afc9c1055309e93937db78a374d443f3d4d7be5a"
LEAN = "02c0b31e5918191f7e6c7149561275ab59144689"
LEAN_PATH = "RLT-ROMS-003/lean/SM09/Definitions.lean"
SOURCES = [
    (BASE, "src/set_scoord.F", "a63e4e7927abd9f53ee1483faac7e04c03dd4aa1", 52, 66, False),
    (BASE, "Tools-Roms/set_depth.F", "d6d0505d30e7de655633fd982ebdda5f6c9f977c", 83, 97, False),
    (CAND, "src/set_scoord.F", "843aa0377feef4fe3576c9a6bdcdc624b2172920", 52, 79, True),
    (CAND, "Tools-Roms/set_depth.F", "4acacf2088b6503d9e8c1afb88f2f4bdcf62f3d1", 83, 110, True),
]

class Rejected(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise Rejected(message)

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def sha(data):
    return hashlib.sha256(data).hexdigest()

def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def extract(data, start, end):
    # Preserve physical bytes until the region has been selected.
    lines = data.decode("utf-8").split("\n")
    require(len(lines) >= end, "Truncated source")
    region = lines[start-1:end]
    require(re.fullmatch(r"\s*function\s+CSF\s*\(.*", region[0], re.I), "CSF entry mismatch")
    require(region[-1].split("!")[0].strip().lower() == "end", "CSF end mismatch")
    result = "\n".join(region)+"\n"
    check_physical_lines(result)
    return result

def check_physical_lines(source):
    # Check before any comment stripping or splitlines normalization.
    require(all(c == "\n" or 32 <= ord(c) <= 126 for c in source),
            "Only printable ASCII and LF are supported")
    for line in source.split("\n"):
        require("\\" not in line, "Backslash unsupported (preprocessing-sensitive)")
        require(not re.match(r"^[cC*!]\s*[$]", line),
                "Conditional compilation or directive sentinel unsupported")
        require(not re.match(r"^\s*!\s*[$]", line),
                "Conditional compilation or directive sentinel unsupported")
        require(not re.match(r"^[cC*!]\s*(?:dir\$|dec\$|gcc\$|ibm\*|mic\$)", line, re.I),
                "Compiler directive unsupported")

def fixed_statements(source):
    check_physical_lines(source)
    # Only the fixed-form layout actually used by the registered functions.
    # Reject tabs, nonblank label fields, unexpected continuation markers,
    # long active statements, directives, strings outside the exact template.
    result = []
    for line in source.splitlines():
        require("\t" not in line, "Tabs unsupported")
        if not line.strip() or line[0] in "cC*!":
            continue
        require(len(line) >= 6 and line[:5] == "     ", "Unsupported fixed-form layout")
        marker = line[5]
        require(marker in (" ", "&"), "Unsupported continuation")
        body = line[6:].split("!", 1)[0].rstrip()
        if not body.strip():
            require(marker == " ", "Empty continuation")
            continue
        require(len(line[6:6+len(body)]) <= 66, "Statement extends beyond column 72")
        # Preserve lexical boundaries: remove whitespace only by tokenization.
        tokens = tokenize(body)
        if marker == "&":
            require(bool(result), "Orphan continuation")
            result[-1].extend(tokens)
        else:
            result.append(tokens)
    return result

TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*|[0-9]+(?:\.[0-9]*)?(?:[dDeE][+-]?[0-9]+)?|'[^']*'|\*\*|::|[(),=+*/:>\-]")

def tokenize(text):
    out = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        m = TOKEN.match(text, pos)
        require(m is not None, "Unsupported token: "+text[pos:])
        tok = m.group()
        out.append(tok if tok.startswith("'") else tok.lower())
        pos = m.end()
    return out

def expected(candidate, tools):
    header = ["function CSF(sc, theta_s,theta_b)"]
    if candidate:
        header.append("use, intrinsic :: iso_c_binding, only: c_double")
    header += ["implicit none",
        ("real(kind=8)" if tools else "real*8")+" CSF,sc,theta_s,theta_b,csrf"]
    if candidate:
        header += ["interface", "function expm1(x) bind(C, name='expm1')",
            "import :: c_double", "real(c_double), value :: x",
            "real(c_double) :: expm1", "end function expm1", "end interface"]
    surface = ("csrf=-(sinh(0.5D0*theta_s*sc)/sinh(0.5D0*theta_s))**2" if candidate
               else "csrf=(1.D0-cosh(theta_s*sc))/(cosh(theta_s)-1.D0)")
    bottom = ("CSF=expm1(theta_b*csrf)/(-expm1(-theta_b))" if candidate
              else "CSF=(exp(theta_b*csrf)-1.D0)/(1.D0-exp(-theta_b))")
    return [tokenize(s) for s in header+["if (theta_s > 0.D0) then", surface,
        "else", "csrf=-sc**2", "endif", "if (theta_b > 0.D0) then",
        bottom, "else", "CSF=csrf", "endif", "end"]]

def check_region(source, candidate, tools):
    actual = fixed_statements(source)
    want = expected(candidate, tools)
    require(len(actual) == len(want), "Statement count mismatch")
    for n, (a, b) in enumerate(zip(actual, want), 1):
        require(a == b, f"Statement {n} mismatch: {a!r} != {b!r}")
    return actual

# This is a source lock, not a Lean parser. The exact pinned definition file
# is compared byte-for-byte; a human-reviewed mapping is recorded in SPECIFICATION.md.
def check_lean(actual, frozen):
    require(actual == frozen, "Lean definition source mismatch")

def replace_once(source, old, new):
    require(source.count(old) == 1, f"Mutation anchor not unique: {old}")
    return source.replace(old, new, 1)

def mutation_tests(regions, lean):
    tests = []
    for name, source, candidate, tools in regions:
        mutations = [
            ("surface_guard", "theta_s > 0.D0", "theta_s >= 0.D0"),
            ("bottom_guard", "theta_b > 0.D0", "theta_b > 1.D0"),
            ("zero_surface", "csrf=-sc**2", "csrf=sc**2"),
            ("zero_bottom", "CSF=csrf ", "CSF=-csrf "),
            ("coordinate", "theta_s*sc", "theta_s*theta_b"),
            ("extra_assignment", source.splitlines()[-1], "        CSF=0.D0\n"+source.splitlines()[-1]),
        ]
        if candidate:
            mutations += [
                ("half_factor", "0.5D0*theta_s*sc", "0.25D0*theta_s*sc"),
                ("bottom_sign", "(-expm1(-theta_b))", "(expm1(-theta_b))"),
                ("binding", "name='expm1'", "name='exp'"),
                ("abi", "real(c_double), value :: x", "real(c_double) :: x"),
            ]
        else:
            mutations += [
                ("surface_denominator", "cosh(theta_s)-1.D0", "cosh(theta_s)+1.D0"),
                ("bottom_denominator", "1.D0-exp(-theta_b)", "1.D0-exp(theta_b)"),
            ]
        for label, old, new in mutations:
            mutant = replace_once(source, old, new)
            try:
                check_region(mutant, candidate, tools)
            except Rejected as e:
                tests.append({"fixture": name, "mutation": label, "status": "REJECTED", "reason": str(e)})
            else:
                raise Rejected(f"Mutation survived: {name}/{label}")
        # Positive control: benign case change, whitespace and comment changes.
        control = source.replace("function CSF", "function csf", 1)
        control = control.replace("theta_s > 0.D0", "theta_s>0.d0", 1)
        check_region(control, candidate, tools)
    for label, old, new in [
        ("lean_guard", b"if 0 < a then", b"if 0 <= a then"),
        ("lean_expm1", b"Real.exp x - 1", b"Real.exp x + 1"),
        ("lean_composition", b"bottom (originalSurface s a) b", b"bottom (originalSurface s b) a"),
    ]:
        require(old in lean, "Lean mutation anchor missing")
        mutant = lean.replace(old,new,1)
        try:
            check_lean(mutant, lean)
        except Rejected as e:
            tests.append({"fixture":"Lean","mutation":label,"status":"REJECTED","reason":str(e)})
        else:
            raise Rejected("Lean mutation survived")
    return tests

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    repo = Path(git(Path(__file__).resolve().parent, "rev-parse", "--show-toplevel").decode().strip())
    out = a.out.resolve()
    require(not out.exists(), "Output directory must be new")
    require(not out.is_relative_to(repo) and not out.is_relative_to(a.roms.resolve()),
            "Evidence must be outside source repositories")
    out.mkdir(parents=True)
    regions, records = [], []
    for commit, path, blob, start, end, candidate in SOURCES:
        data = git(a.roms, "show", commit+":"+path)
        require(blob_id(data) == blob, "Pinned Fortran blob mismatch")
        name = ("candidate" if candidate else "baseline") + ("_tools" if path.startswith("Tools") else "_model")
        source = extract(data, start, end)
        tools = path.startswith("Tools")
        statements = check_region(source, candidate, tools)
        (out / (name+".f")).write_text(source)
        records.append({"fixture":name,"commit":commit,"path":path,"git_blob":blob,
            "lines":[start,end],"full_source_sha256":sha(data),"region_sha256":sha(source.encode()),
            "statements":statements})
        regions.append((name, source, candidate, tools))
        print("PASS:", name, flush=True)
    lean = git(repo, "show", LEAN+":"+LEAN_PATH)
    check_lean((repo/LEAN_PATH).read_bytes(), lean)
    (out/"Definitions.lean").write_bytes(lean)
    tests = mutation_tests(regions, lean)
    require(len(tests) == 39, f"Unexpected mutation population: {len(tests)}")
    (out/"mutations.json").write_text(json.dumps(tests,indent=2)+"\n")
    report = {"schema":"RLT-ROMS-004c","status":"PASS","source_records":records,
        "lean_commit":LEAN,"lean_sha256":sha(lean),"negative_mutations_rejected":len(tests),
        "positive_fortran_controls":4,
        "scope":"Restricted printable-ASCII LF region correspondence; manually registered real-expression mapping",
        "preprocessor_context":"NOT_VERIFIED",
        "not_established":["Fortran semantics or preprocessing proof","Lean translation proof",
           "C expm1 implementation accuracy","scientific benchmark acceptance","physical validation"]}
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    (out/"check_correspondence_004c.py").write_bytes(Path(__file__).read_bytes())
    files = sorted(out.iterdir())
    (out/"SHA256SUMS").write_text("".join(f"{sha(f.read_bytes())}  {f.name}\n" for f in files))
    print(f"RLT-ROMS-004c: PASS — 4 pinned functions, {len(tests)} mutations rejected, 4 positive controls")

if __name__ == "__main__":
    main()
