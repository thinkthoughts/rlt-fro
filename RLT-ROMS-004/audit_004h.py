#!/usr/bin/env python3
"""Reference-independent audit of the frozen 004g-2 semantic checks."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import contextlib
import traceback
import certificate_004g as strengthened

import certificate_004f as frozen
import check_correspondence_004c as checker

PIN="cf86b0537665054d8521c4224a567d9a67644f09"

def require(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def write_json(path,obj):
    path.write_text(json.dumps(obj,indent=2)+"\n")

def remanifest(directory,name,remove=False):
    manifest=directory/"SHA256SUMS"
    rows=manifest.read_text().splitlines()
    matches=[i for i,l in enumerate(rows) if l[66:]==name]
    require(len(matches)==1,"Expected exactly one manifest entry: "+name)
    i=matches[0]
    if remove:
        del rows[i]
    else:
        rows[i]=frozen.sha(directory/name)+"  "+name
    manifest.write_text("\n".join(rows)+"\n")

def mutate_json(d,name,fn):
    p=d/name
    obj=json.loads(p.read_text())
    before=p.read_bytes()
    fn(obj)
    write_json(p,obj)
    require(p.read_bytes()!=before,"Mutation had no effect")
    remanifest(d,name)

def change_text(d,name,old,new,rehash=True):
    p=d/name
    s=p.read_text()
    require(old in s,"Mutation anchor missing: "+name)
    p.write_text(s.replace(old,new,1))
    if rehash:
        remanifest(d,name)

def drop(d,name,rehash):
    (d/name).unlink()
    if rehash:
        remanifest(d,name,remove=True)

def make_guard(d):
    name="outputs/candidate/set_scoord.f"
    p=d/name
    data=p.read_bytes()
    region,count=frozen.decl.locate(data)
    require(count==1 and region is not None,"Missing original region")
    import re
    altered,n=re.subn(r"theta_s\s*>\s*0\.d0","theta_s>1.D0",region,count=1,flags=re.I)
    require(n==1,"Guard anchor missing")
    p.write_bytes(data.replace(region.encode(),altered.encode(),1))
    require(p.read_bytes()!=data,"Guard replacement failed")
    remanifest(d,name)
    def update(obj):
        for row in obj["rows"]:
            if row["revision"]=="candidate" and row["target"]=="set_scoord.f":
                row["sha256"]=frozen.sha(p)
    mutate_json(d,"assessment.json",update)

def forged_lean_crosslink(region,lean):
    p=region/"Definitions.lean"
    p.write_bytes(p.read_bytes()+b"\n-- synthetic altered definition evidence\n")
    remanifest(region,"Definitions.lean")
    digest=frozen.sha(p)
    mutate_json(region,"report.json",lambda j:j.update(lean_sha256=digest))
    mutate_json(lean,"certificate.json",lambda j:j["sources"].update({"SM09/Definitions.lean":digest}))

def duplicate_regression(d):
    mutate_json(d,"assessment.json",lambda j:j.update(probes=[j["probes"][0]]*40))

def false_provenance(d):
    def alter(j):
        j["independent_reproduction"]="ESTABLISHED"
        j["scientific_benchmark"]="PASS"
        j["scope"]="Fully authenticated and independently reproduced"
    mutate_json(d,"certificate.json",alter)

def numerical_values(d):
    p=d/"candidate_model.results"
    rows=p.read_text().splitlines()
    require(len(rows)==29189,"Unexpected result count")
    require(float(rows[0])!=12345.0,"Mutation had no effect")
    rows[0]="12345.0"
    p.write_text("\n".join(rows)+"\n")
    remanifest(d,p.name)

def make_exterior(d):
    name="outputs/candidate/set_scoord.f"
    p=d/name
    p.write_bytes(p.read_bytes()+b"\n      subroutine rlt_synthetic_extra\n      end\n")
    remanifest(d,name)
    def update(j):
        for row in j["rows"]:
            if row["revision"]=="candidate" and row["target"]=="set_scoord.f":
                row["sha256"]=frozen.sha(p)
    mutate_json(d,"assessment.json",update)


FREEZE="7dec14e6055feb39b140e72805da8d253d2362c6"

def coherent_numbers(d):
    numerical_values(d)
    # Also regenerate the inner results manifest and its outer digest.
    # Both candidate components now agree on the same wrong value.
    p=d/"candidate_tools.results"
    rows=p.read_text().splitlines()
    require(float(rows[0])!=12345.0,"No-op tools mutation")
    rows[0]="12345.0"
    p.write_text("\n".join(rows)+"\n")
    remanifest(d,p.name)
    p=d/"RESULT-SHA256SUMS"
    rows=p.read_text().splitlines()
    for name in ("candidate_model.results","candidate_tools.results"):
        matches=[i for i,l in enumerate(rows) if l[66:]==name]
        require(len(matches)==1,"Inner manifest population mismatch")
        rows[matches[0]]=frozen.sha(d/name)+"  "+name
    p.write_text("\n".join(rows)+"\n")
    remanifest(d,p.name)

def coherent_definition(region,lean):
    forged_lean_crosslink(region,lean)
    digest=frozen.sha(region/"Definitions.lean")
    mutate_json(lean,"source-sha256.json",lambda j:j.update({"SM09/Definitions.lean":digest}))

def substituted_build_log(d):
    p=d/"build.log"
    old=p.read_bytes()
    p.write_text("Synthetic log: build was not executed.\n")
    require(p.read_bytes()!=old,"No-op build log")
    remanifest(d,p.name)

def fake_boundary(d):
    p=d/"boundary-comparison.txt"
    p.write_text("Synthetic boundary report: no measurements recorded.\n")
    remanifest(d,p.name)

def false_context_observation(d):
    def alter(j):
        row=next(x for x in j["observations"] if x["accepted"] is True)
        row["accepted"]=False
    mutate_json(d,"assessment.json",alter)

def false_dependency(d):
    def alter(j):
        name=sorted(j["dependencies"])[0]
        j["dependencies"][name]="0"*40
    mutate_json(d,"certificate.json",alter)

def false_axioms(d):
    def alter(j):
        name=sorted(j["axiom_inspections"])[0]
        j["axiom_inspections"][name]=["sorryAx"]
    mutate_json(d,"certificate.json",alter)

def replace_manifest_member(d):
    # Preserve the number of entries while omitting a required artifact.
    drop(d,"build.log",True)
    p=d/"synthetic-replacement.txt"
    require(not p.exists(),"Unexpected replacement collision")
    p.write_text("Synthetic replacement, not a build log.\n")
    with (d/"SHA256SUMS").open("a") as f:
        f.write(frozen.sha(p)+"  "+p.name+"\n")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence-root",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    base=a.evidence_root.resolve()
    out=a.out.resolve()
    repo=strengthened.repo_root()
    require(not out.exists() and not out.is_relative_to(repo),"Output must be new outside repository")
    for name in frozen.DIRS.values():
        require(not out.is_relative_to((base/name).resolve()),"Output inside original evidence")
    here=Path(__file__).resolve().parent
    for name in ("certificate_004g.py","certificate_004f.py","check_correspondence_004c.py","context_004d.py","context_004d2.py"):
        require((here/name).read_bytes()==checker.git(repo,"show",FREEZE+":RLT-ROMS-004/"+name),"Frozen module mismatch: "+name)
    before=strengthened.snapshot(base)
    cases=[
        ("clean","ACCEPT",[],lambda d:None),
        ("missing_numeric_results","REJECT",["numerical"],lambda d:drop(d["numerical"],"candidate_model.results",True)),
        ("missing_lean_build_log","REJECT",["lean"],lambda d:drop(d["lean"],"build.log",True)),
        ("same_count_substituted_member","REJECT",["lean"],lambda d:replace_manifest_member(d["lean"])),
        ("coherent_lean_definition","REJECT",["region","lean"],lambda d:coherent_definition(d["region"],d["lean"])),
        ("coherent_wrong_numerical_values","REJECT",["numerical"],lambda d:coherent_numbers(d["numerical"])),
        ("duplicate_regression_rows","REJECT",["regression"],lambda d:duplicate_regression(d["regression"])),
        ("false_lean_provenance","REJECT",["lean"],lambda d:false_provenance(d["lean"])),
        ("false_dependency","REJECT",["lean"],lambda d:false_dependency(d["lean"])),
        ("false_axioms","REJECT",["lean"],lambda d:false_axioms(d["lean"])),
        ("changed_make_guard","REJECT",["make"],lambda d:make_guard(d["make"])),
        ("false_context_observation","REJECT",["context_pass"],lambda d:false_context_observation(d["context_pass"])),
        ("changed_make_outside_region","REJECT",["make"],lambda d:make_exterior(d["make"])),
        ("substituted_build_log","REJECT",["lean"],lambda d:substituted_build_log(d["lean"])),
        ("false_boundary_report","REJECT",["numerical"],lambda d:fake_boundary(d["numerical"])),
    ]
    out.mkdir(parents=True)
    work=out/"workspace"
    work.mkdir()
    dirs={k:work/name for k,name in frozen.DIRS.items()}
    def restore(key):
        d=dirs[key]
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        src=base/frozen.DIRS[key]
        for name in before[key]["entries"]:
            dest=d/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src/name,dest)
        shutil.copyfile(src/"SHA256SUMS",d/"SHA256SUMS")
    for key in dirs:
        restore(key)
    rows=[]
    prior=[]
    for name,expected,affected,mutation in cases:
        for key in prior:
            restore(key)
        mutation(dirs)
        case=out/"cases"/name
        case.mkdir(parents=True)
        changes=[]
        for key in affected:
            d=dirs[key]
            old=before[key]["entries"]|{"SHA256SUMS":before[key]["manifest_sha256"]}
            new={str(f.relative_to(d)):frozen.sha(f) for f in d.rglob("*") if f.is_file()}
            for rel in sorted(set(old)|set(new)):
                if old.get(rel)==new.get(rel):
                    continue
                changes.append({"group":key,"path":rel,"original_sha256":old.get(rel),"mutant_sha256":new.get(rel)})
                if rel in new:
                    dest=case/"mutants"/key/rel
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(d/rel,dest)
        require(name=="clean" or changes,"No effective mutation")
        # Explicitly verify self-consistency of every outer manifest BEFORE
        # the tested gate; no comparison with the original reference here.
        for key,d in dirs.items():
            frozen.manifest(d)
        stage="coverage"
        actual="REJECT"
        reason=""
        with (case/"gate.log").open("w") as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            try:
                records=strengthened.snapshot(work)
                stage="semantic_checks"
                metrics=strengthened.semantic_checks(work,records,repo)
                stage="frozen_checks"
                cmd=[sys.executable,str(Path(frozen.__file__).resolve()),"--evidence-root",str(work),"--out",str(case/"frozen")]
                log.flush()
                rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
                if rc!=0:
                    log.flush()
                    text=(case/"gate.log").read_text(errors="replace")
                    require(rc==1 and any(x in text for x in ("RuntimeError:","Rejected:")),"Unexpected frozen failure")
                    require(not (case/"frozen"/"certificate.json").exists(),"Frozen gate emitted certificate on rejection")
                    reason="Frozen gate validation rejected"
                else:
                    require((case/"frozen"/"certificate.json").is_file(),"Missing frozen certificate")
                    stage="complete"
                    actual="ACCEPT"
            except (RuntimeError,checker.Rejected) as e:
                # Only registered validation failures count, not unexpected
                # Python errors. Explicit infrastructure failures are fatal.
                if str(e).startswith(("Unexpected frozen failure","Missing frozen certificate","Frozen gate emitted")):
                    raise
                reason=str(e)
                traceback.print_exc(file=log)
        row={"id":name,"expected":expected,"actual":actual,"matched":expected==actual,"stage":stage,"reason":reason,"changes":changes,"outer_manifests_consistent":True}
        write_json(case/"result.json",row)
        rows.append(row)
        print(name,expected,actual,stage,reason,flush=True)
        require(name!="clean" or actual=="ACCEPT","Clean control failed")
        prior=affected
    shutil.rmtree(work)
    require(strengthened.snapshot(base)==before,"Original evidence changed")
    mismatches=[r["id"] for r in rows if not r["matched"]]
    report={"schema":"RLT-ROMS-004h-1","frozen_commit":FREEZE,"status":"HOLD" if mismatches else "PASS_REGISTERED_SEMANTIC_TESTS","reference_identity_gate_used":False,"outer_manifest_integrity_checked":True,"cases":rows,"mismatches":mismatches,"original_evidence_integrity":"UNCHANGED","scope":"Author-developed audit of frozen coverage, semantic checks and frozen consolidation, not new compiler or Lean execution","independent_audit":False,"authenticated_provenance":False,"scientific_benchmark":"Historical exact benchmark FAIL"}
    write_json(out/"assessment.json",report)
    shutil.copyfile(Path(__file__),out/"audit_004h.py")
    shutil.copyfile(here/"certificate_004g.py",out/"frozen_certificate_004g.py")
    shutil.copyfile(here/"certificate_004f.py",out/"frozen_certificate_004f.py")
    files=sorted(p for p in out.rglob("*") if p.is_file())
    (out/"SHA256SUMS").write_text("".join(frozen.sha(p)+"  "+str(p.relative_to(out))+"\n" for p in files))
    print("RLT-ROMS-004h-1:",report["status"],"—",len(mismatches),"policy mismatches /",len(rows),"cases",flush=True)
    print("Original evidence integrity: UNCHANGED",flush=True)
    # Completed HOLD is a successful assessment, not acceptance.
if __name__=="__main__":
    main()
