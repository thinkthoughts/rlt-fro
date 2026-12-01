#!/usr/bin/env python3
"""Regression gate for repaired 004c; preserve the frozen 004a comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import types
import check_correspondence_004c as repaired

PIN = "fdab4246bf822329dbbae07daead990a34b1fb3d"
CHECKER = "RLT-ROMS-004/check_correspondence.py"

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def insert(source, line):
    lines = source.splitlines(keepends=True)
    return "".join(lines[:-1]) + line + "\n" + lines[-1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    repo = Path(git(Path(__file__).resolve().parent, "rev-parse", "--show-toplevel").decode().strip())
    out = a.out.resolve()
    require(not out.exists(), "Output must be new")
    require(not out.is_relative_to(repo) and not out.is_relative_to(a.roms.resolve()),
            "Evidence must be outside source repositories")
    out.mkdir(parents=True)
    frozen = git(repo, "show", PIN+":"+CHECKER)
    m = types.ModuleType("frozen004a")
    exec(compile(frozen, CHECKER, "exec"), m.__dict__)
    (out/"frozen_checker.py").write_bytes(frozen)
    (out/"audit_004b.py").write_bytes(Path(__file__).read_bytes())
    (out/"check_correspondence_004c.py").write_bytes(Path(repaired.__file__).read_bytes())
    regions, rows, context, extra = [], [], [], []
    for commit,path,blob,start,end,candidate in m.SOURCES:
        data = git(a.roms, "show", commit+":"+path)
        require(m.blob_id(data)==blob, "Source identity mismatch")
        source = m.extract(data,start,end)
        tools = path.startswith("Tools")
        name = ("candidate" if candidate else "baseline")+("_tools" if tools else "_model")
        m.check_region(source,candidate,tools)
        repaired.check_region(source,candidate,tools)
        regions.append((name,source,candidate,tools))
        (out/(name+".f")).write_text(source)
        context.append({"fixture":name,"commit":commit,"path":path,"blob":blob,
            "lines":[start,end],"prefix_directives":[{"line":i,"text":line}
              for i,line in enumerate(data.decode().splitlines()[:start-1],1)
              if line.lstrip().startswith("#")]})
        probes = [
            ("omp_bang", insert(source,"!$    CSF=0.D0"),"REJECT"),
            ("omp_c", insert(source,"c$    CSF=0.D0"),"REJECT"),
            ("omp_star", insert(source,"*$    CSF=0.D0"),"REJECT"),
            ("cpp_splice", source.replace("        CSF=csrf", "! comment "+chr(92)+"\n        CSF=csrf",1),"REJECT"),
            ("cpp_directive", insert(source,"#define CSF altered"),"REJECT"),
            ("label", insert(source,"  100 CSF=0.D0"),"REJECT"),
            ("tab", insert(source,"\tCSF=0.D0"),"REJECT"),
            ("semicolon", source.replace("CSF=csrf","CSF=csrf; CSF=0.D0",1),"REJECT"),
            ("ordinary_comment", insert(source,"! ordinary comment"),"ACCEPT"),
            ("case", source.replace("function CSF","function csf",1),"ACCEPT"),
        ]
        for label, mutant, expected in probes:
            require(mutant != source, "No-op probe: "+name+"/"+label)
            try:
                m.check_region(mutant,candidate,tools)
                old_actual = "ACCEPT"
            except m.Rejected:
                old_actual = "REJECT"
            try:
                repaired.check_region(mutant,candidate,tools)
                actual, reason = "ACCEPT", ""
            except repaired.Rejected as e:
                actual, reason = "REJECT", str(e)
            rows.append({"fixture":name,"probe":label,"expected":expected,"actual":actual,
                         "matched":expected==actual,"frozen_actual":old_actual,"reason":reason,
                         "mutant_sha256":digest(mutant.encode())})
            (out/(name+"_"+label+".f")).write_text(mutant)
            print(name,label,expected,actual,flush=True)
        extra_probes = [
            ("uppercase_sentinel", insert(source,"C$    CSF=0.D0")),
            ("indented_sentinel", insert(source,"      !$omp parallel")),
            ("vendor_directive", insert(source,"!DIR$ FREEFORM")),
            ("inline_splice", source.replace("CSF=csrf", "CSF=csrf ! "+chr(92),1)),
            ("vertical_tab", insert(source,"\v      CSF=0.D0")),
            ("unicode_space", source.replace("theta_s >","theta_s\u00a0>",1)),
            ("carriage_return", insert(source,"! comment\r")),
        ]
        for label, mutant in extra_probes:
            require(mutant!=source,"No-op extra probe")
            try:
                repaired.check_region(mutant,candidate,tools)
            except repaired.Rejected as e:
                extra.append({"fixture":name,"probe":label,"status":"REJECTED","reason":str(e)})
            else:
                raise RuntimeError("Extra probe survived: "+name+"/"+label)
            (out/(name+"_extra_"+label+".f")).write_bytes(mutant.encode())
        wrapped = "#if 0\n"+source+"#endif\n"
        extracted = m.extract(wrapped.encode(),2,len(source.splitlines())+1)
        m.check_region(extracted,candidate,tools)
        repaired.check_region(extracted,candidate,tools)
        require(extracted==source,"Synthetic context control mismatch")
        context[-1]["synthetic_disabled_region_accepted"] = True
    lean = git(repo,"show",m.LEAN+":"+m.LEAN_PATH)
    m.check_lean((repo/m.LEAN_PATH).read_bytes(),lean)
    require(len(m.mutation_tests(regions,lean))==39,"Frozen original regression failed")
    repaired.check_lean((repo/m.LEAN_PATH).read_bytes(),lean)
    original_tests = repaired.mutation_tests(regions,lean)
    require(len(original_tests)==39,"Repaired original regression failed")
    require(len(extra)==28,"Unexpected extra probe population")
    (out/"original_regressions.json").write_text(json.dumps(original_tests,indent=2)+"\n")
    (out/"extra_probes.json").write_text(json.dumps(extra,indent=2)+"\n")
    require(len(rows)==40,"Unexpected probe count")
    mismatches = [r for r in rows if not r["matched"]]
    (out/"driver.f90").write_text("program probe\n  implicit none\n  real*8, external :: csf\n  print *, csf(-0.5d0,0.d0,0.d0)\nend program probe\n")
    report = {"schema":"RLT-ROMS-004c","frozen_checker_commit":PIN,
        "frozen_checker_sha256":digest(frozen),"original_regressions_rejected":39,
        "probe_count":len(rows),"policy_mismatches":len(mismatches),
        "assessment":"HOLD_REGION_MATCHER" if mismatches else "PASS_REGISTERED_REGION_TESTS",
        "frozen_policy_mismatches":sum(r["expected"]!=r["frozen_actual"] for r in rows),
        "extra_rejections":len(extra),"preprocessor_context":"NOT_VERIFIED",
        "pinned_blob_gate_bypassed":False,
        "compiler_confirmation":"Operator-reported 004b-1 baseline sentinel counterexamples; not rerun here","context":context,"probes":rows}
    (out/"assessment.json").write_text(json.dumps(report,indent=2)+"\n")
    files=sorted(out.iterdir())
    (out/"SHA256SUMS").write_text("".join(f"{digest(f.read_bytes())}  {f.name}\n" for f in files))
    print("RLT-ROMS-004c:",report["assessment"],"—",len(mismatches),"policy mismatches /",len(rows),"probes")
    require(report["frozen_policy_mismatches"]==16,"Frozen assessment not reproduced")
    require(not mismatches,"Repaired checker policy mismatches")
    print("PASS: 39 original mutations, 40 adversarial expectations, 28 extra rejections; context NOT_VERIFIED")

if __name__=="__main__":
    main()
