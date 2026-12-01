#!/usr/bin/env python3
"""Consolidate local replay records; verify manifests, not independent execution."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import check_correspondence_004c as checker
import context_004d2 as decl

PIN="02dec276b0cc4d9ba65fe651c458d5af4d0af15d"
DIRS={
    "numerical":"ur002-replay-001",
    "lean":"roms003e-replay-001",
    "region":"roms004c-replay-001",
    "regression":"roms004c-gate-001",
    "context_hold":"roms004d-context-001",
    "context_pass":"roms004d2-context-001",
    "make":"roms004e-build-002",
}
def require(ok,msg):
    if not ok:
        raise RuntimeError(msg)
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()
def manifest(directory):
    path=directory/"SHA256SUMS"
    entries={}
    for line in path.read_text().splitlines():
        m=re.fullmatch(r"([0-9a-f]{64})  (.+)",line)
        require(m is not None,"Malformed manifest: "+str(path))
        digest,name=m.groups()
        p=Path(name)
        require(not p.is_absolute() and ".." not in p.parts and name not in entries and name!="SHA256SUMS","Unsafe or duplicate manifest entry")
        f=directory/p
        require(f.resolve().is_relative_to(directory) and f.is_file() and not f.is_symlink(),"Unsafe or missing evidence: "+name)
        require(sha(f)==digest,"Evidence digest mismatch: "+str(f))
        entries[name]=digest
    require(entries,"Empty manifest")
    return entries,sha(path)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence-root",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    base=a.evidence_root.resolve()
    out=a.out.resolve()
    repo=Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())
    require(not out.exists() and not out.is_relative_to(repo),"Use new output outside repository")
    records={}
    def read(key,name):
        require(name in records[key]["entries"],"Unmanifested evidence: "+key+"/"+name)
        return (base/DIRS[key]/name).read_text()
    def report(key,name):
        return json.loads(read(key,name))
    for key,name in DIRS.items():
        directory=(base/name).resolve()
        require(directory.is_relative_to(base) and not out.is_relative_to(directory),"Unsafe evidence/output location")
        entries,digest=manifest(directory)
        records[key]={"directory":name,"manifest_sha256":digest,"entries":entries}
        print("MANIFEST PASS:",key,len(entries),flush=True)
    # Pin the actual checker and recipe bytes preserved by the operator.
    for key,name,rev in (
        ("region","check_correspondence_004c.py","830458453dd303a686059c4f3222c5604c593eee"),
        ("regression","check_correspondence_004c.py","830458453dd303a686059c4f3222c5604c593eee"),
        ("regression","audit_004b.py","830458453dd303a686059c4f3222c5604c593eee"),
        ("context_hold","context_004d.py","bafed9f727aa2c138d06bad44aaf71ee57ed86b6"),
        ("context_pass","context_004d2.py","c4f7e97781e44ba3c22c289d35c3d19d3613230d"),
        ("make","build_004e.py",PIN)):
        source="verify_004c.py" if name=="audit_004b.py" else name
        require(name in records[key]["entries"],"Missing pinned script")
        require((base/DIRS[key]/name).read_bytes()==checker.git(repo,"show",rev+":RLT-ROMS-004/"+source),"Pinned script mismatch: "+key+"/"+name)
    n=read("numerical","numerical-comparison.txt")
    require("UR-2 NUMERICAL VERIFICATION: PASS" in n and "Model and Tools-Roms correspondence: PASS" in n,"Numerical status mismatch")
    blocks=re.findall(r"(baseline_model|baseline_tools|candidate_model|candidate_tools)\nEvaluations: (\d+)\nNonfinite: (\d+)\nMaximum finite absolute error: ([^\n]+)",n)
    require(len(blocks)==4 and {b[0] for b in blocks}=={"baseline_model","baseline_tools","candidate_model","candidate_tools"},"Numerical population mismatch")
    for name,count,bad,error in blocks:
        require(int(count)==29189 and int(bad)==(6868 if name.startswith("baseline") else 0),"Numerical count mismatch")
        require(0<=float(error)<= (1 if name.startswith("baseline") else 2e-15),"Numerical error mismatch")
    l=report("lean","certificate.json")
    require(l["schema"]=="RLT-ROMS-003e-v1" and l["status"]=="PASS" and l["proof_commit"]==checker.LEAN and l["primary_obligations"]==6 and len(l["axiom_inspections"])==14 and len(l["dependencies"])==9,"Lean certificate mismatch")
    require(all(set(v)<={"propext","Classical.choice","Quot.sound"} for v in l["axiom_inspections"].values()),"Unexpected axiom")
    r=report("region","report.json")
    require(r["schema"]=="RLT-ROMS-004c" and r["status"]=="PASS" and len(r["source_records"])==4 and r["negative_mutations_rejected"]==39 and r["positive_fortran_controls"]==4,"Region report mismatch")
    require(r["lean_sha256"]==l["sources"]["SM09/Definitions.lean"]==records["region"]["entries"]["Definitions.lean"],"Lean definition cross-link mismatch")
    g=report("regression","assessment.json")
    require(g["assessment"]=="PASS_REGISTERED_REGION_TESTS" and g["frozen_policy_mismatches"]==16 and g["policy_mismatches"]==0 and g["probe_count"]==40 and g["extra_rejections"]==28 and g["original_regressions_rejected"]==39,"Region regression mismatch")
    require(len(g["probes"])==40 and all(x["actual"]==x["expected"] for x in g["probes"]),"Probe report mismatch")
    hold=report("context_hold","assessment.json")
    passed=report("context_pass","assessment.json")
    require(hold["schema"]=="RLT-ROMS-004d-1" and hold["status"]=="HOLD" and hold["mismatches"]==2,"Historical HOLD mismatch")
    require(passed["schema"]=="RLT-ROMS-004d-2" and passed["status"]=="PASS_REGISTERED_CONTEXTS" and passed["mismatches"]==0 and len(passed["declaration_probes"])==10 and passed["region_regressions"]==107,"Context report mismatch")
    expected={(label+"_"+kind+("_disabled" if disabled else ""),stage):not disabled for label in ("baseline","candidate") for kind in ("model","tools") for stage in ("cpp","mpc") for disabled in (False,True)}
    for data,miss in ((hold,2),(passed,0)):
        rows=data["observations"]
        require(len(rows)==16 and {(x["fixture"],x["stage"]):x["expected"] for x in rows}==expected,"Context population mismatch")
        require(sum(x["accepted"]!=x["expected"] for x in rows)==miss,"Context outcome mismatch")
    probe=["LEGACY 8 64 15 307 2 53 8","KIND8 8 64 15 307 2 53 8","KIND4 4 32","DECLARATION_PROBE_PASS"]
    require(passed["compiler_evidence"]==probe and read("context_pass","outputs/declaration_probe.txt").splitlines()==probe,"Declaration evidence mismatch")
    m=report("make","assessment.json")
    require(m["schema"]=="RLT-ROMS-004e-1a" and m["status"]=="PASS_REGISTERED_MAKE_TARGETS" and m["compiler_evidence"]==probe and read("make","outputs/declaration_probe.txt").splitlines()==probe,"Make report mismatch")
    require(len(m["rows"])==4 and {(x["revision"],x["target"]) for x in m["rows"]}=={(a,b) for a in ("baseline","candidate") for b in ("set_scoord.f","set_depth.f")},"Make population mismatch")
    for row in m["rows"]:
        label,target=row["revision"],row["target"]
        name="outputs/"+label+"/"+target
        require(row["accepted"] and row["count"]==1 and row["sha256"]==records["make"]["entries"][name],"Make output mismatch")
        region,count=decl.locate(read("make",name).encode())
        require(count==1 and region is not None,"Missing unique region")
        require(decl.declaration_match(region,label=="candidate",target=="set_depth.f","mpc",True)==row["reason"],"Make correspondence replay mismatch")
    out.mkdir(parents=True)
    cert={"schema":"RLT-ROMS-004f-v1","status":"PASS_LOCAL_EVIDENCE_CONSOLIDATION","evidence":{k:{"directory":v["directory"],"manifest_sha256":v["manifest_sha256"],"manifest_entries":len(v["entries"])} for k,v in records.items()},"lean":l,"numerical":[dict(zip(("fixture","evaluations","nonfinite","max_error"),b)) for b in blocks],"region_regressions":107,"historical_context_mismatches":2,"context_and_region_expectations":133,"make_targets":m["rows"],"historical_compiler_observations":"8/8 operator-reported, not ingested here","scientific_benchmark":"FAIL exact equality (historical operator report; not re-evaluated)","independent_reproduction":False,"scope":"Local evidence integrity, selected report checks, pinned script correspondence and Make output region recheck; not a fresh execution of all experiments or an authenticated provenance attestation."}
    (out/"certificate.json").write_text(json.dumps(cert,indent=2)+"\n")
    (out/"certificate_004f.py").write_bytes(Path(__file__).read_bytes())
    (out/"SHA256SUMS").write_text("".join(sha(f)+"  "+f.name+"\n" for f in sorted(out.iterdir())))
    print("RLT-ROMS-004f: PASS_LOCAL_EVIDENCE_CONSOLIDATION — 7 manifests; 4 Make regions rechecked",flush=True)
if __name__=="__main__":
    main()
