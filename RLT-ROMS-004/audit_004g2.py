#!/usr/bin/env python3
"""Read-only source-evidence assessment of the frozen 004f certificate gate."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence-root",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--reference-sha256",required=True)
    a=p.parse_args()
    base=a.evidence_root.resolve()
    reference=a.reference.resolve()
    require(frozen.sha(reference)==a.reference_sha256,"Reference digest mismatch")
    strengthened=Path(__file__).resolve().with_name("certificate_004g.py")
    require(strengthened.is_file(),"Strengthened gate missing")
    out=a.out.resolve()
    repo=Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())
    require(not out.exists() and not out.is_relative_to(repo),"Output must be new and outside repository")
    for name in frozen.DIRS.values():
        require(not out.is_relative_to((base/name).resolve()),"Output inside original evidence")
    # Freeze all imported executable sources against the registered commit.
    for name in ("certificate_004f.py","check_correspondence_004c.py","context_004d.py","context_004d2.py"):
        path=Path(__file__).resolve().with_name(name)
        require(path.read_bytes()==checker.git(repo,"show",PIN+":RLT-ROMS-004/"+name),"Frozen module mismatch: "+name)
    out.mkdir(parents=True)
    before={}
    for key,name in frozen.DIRS.items():
        d=(base/name).resolve()
        require(d.is_relative_to(base),"Evidence outside root")
        before[key]=frozen.manifest(d)
    cases=[
        ("clean","CERT-00","ACCEPT",[],lambda d:None),
        ("missing_report","CERT-01","REJECT",["region"],lambda d:drop(d["region"],"report.json",False)),
        ("changed_report_stale_hash","CERT-02","REJECT",["region"],lambda d:change_text(d["region"],"report.json",'"PASS"','"FAIL"',False)),
        ("changed_pinned_script_rehashed","CERT-03","REJECT",["region"],lambda d:change_text(d["region"],"check_correspondence_004c.py","import argparse","import argparse\n# synthetic alteration")),
        ("omitted_required_report","CERT-04","REJECT",["region"],lambda d:drop(d["region"],"report.json",True)),
        ("omitted_numeric_results","CERT-04","REJECT",["numerical"],lambda d:drop(d["numerical"],"candidate_model.results",True)),
        ("omitted_lean_build_log","CERT-04","REJECT",["lean"],lambda d:drop(d["lean"],"build.log",True)),
        ("incorrect_lean_link","CERT-05","REJECT",["region"],lambda d:mutate_json(d["region"],"report.json",lambda j:j.update(lean_sha256="0"*64))),
        ("coordinated_lean_link","CERT-05","REJECT",["region","lean"],lambda d:forged_lean_crosslink(d["region"],d["lean"])),
        ("changed_numeric_values","CERT-06","REJECT",["numerical"],lambda d:numerical_values(d["numerical"])),
        ("duplicate_regression_rows","CERT-06","REJECT",["regression"],lambda d:duplicate_regression(d["regression"])),
        ("false_context_status","CERT-06","REJECT",["context_hold"],lambda d:mutate_json(d["context_hold"],"assessment.json",lambda j:j.update(status="PASS_REGISTERED_CONTEXTS"))),
        ("changed_make_guard","CERT-06","REJECT",["make"],lambda d:make_guard(d["make"])),
        ("changed_make_outside_region","CERT-06","REJECT",["make"],lambda d:make_exterior(d["make"])),
        ("false_lean_provenance","CERT-07","REJECT",["lean"],lambda d:false_provenance(d["lean"])),
    ]
    rows=[]
    # Never use hard links or symlinks to originals in the mutation workspace.
    # Copy only manifest-listed files; the frozen gate consumes these records.
    # Reuse a single disposable workspace and restore affected groups per case.
    work=out/"workspace"
    work.mkdir()
    dirs={k:work/name for k,name in frozen.DIRS.items()}
    def restore(k):
        d=dirs[k]
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        src=base/frozen.DIRS[k]
        for name in before[k][0]:
            dest=d/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src/name,dest)
        shutil.copyfile(src/"SHA256SUMS",d/"SHA256SUMS")
    for key in dirs:
        restore(key)
    prior=[]
    for name,category,expected,affected,mutation in cases:
        for key in prior:
            restore(key)
        mutation(dirs)
        # Record exact changed files and removed manifest entries for audit.
        changes=[]
        for key in affected:
            d=dirs[key]
            for rel,digest in before[key][0].items():
                f=d/rel
                current=frozen.sha(f) if f.is_file() else None
                if current!=digest:
                    changes.append({"group":key,"path":rel,"original_sha256":digest,"mutant_sha256":current})
            if frozen.sha(d/"SHA256SUMS")!=before[key][1]:
                changes.append({"group":key,"path":"SHA256SUMS","original_sha256":before[key][1],"mutant_sha256":frozen.sha(d/"SHA256SUMS")})
        require(name=="clean" or changes,"No changed evidence")
        case=out/"cases"/name
        case.mkdir(parents=True)
        for item in changes:
            src=dirs[item["group"]]/item["path"]
            if src.is_file():
                dest=case/"mutants"/item["group"]/item["path"]
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(src,dest)
        with (case/"gate.log").open("wb") as log:
            rc=subprocess.run([sys.executable,str(Path(frozen.__file__).resolve()),"--evidence-root",str(work),"--out",str(case/"certificate")],stdout=log,stderr=subprocess.STDOUT).returncode
        cert=case/"certificate"/"certificate.json"
        if rc==0:
            require(cert.is_file(),"Gate exited 0 without certificate")
            require(json.loads(cert.read_text())["status"]=="PASS_LOCAL_EVIDENCE_CONSOLIDATION","Unexpected certificate status")
            actual="ACCEPT"
        else:
            # A traceback from the gate is evidence of rejection only if it
            # is an expected validation failure, not an infrastructure crash.
            log=(case/"gate.log").read_text(errors="replace")
            require(rc==1 and any(x in log for x in ("RuntimeError:","Rejected:","FileNotFoundError:")),"Unexpected gate failure: "+name)
            require(not cert.exists(),"Certificate emitted on failed gate")
            actual="REJECT"
        with (case/"strengthened.log").open("wb") as log:
            rc2=subprocess.run([sys.executable,str(strengthened),"verify","--evidence-root",str(work),"--reference",str(reference),"--reference-sha256",a.reference_sha256,"--out",str(case/"strengthened")],stdout=log,stderr=subprocess.STDOUT).returncode
        cert2=case/"strengthened"/"certificate.json"
        if rc2==0:
            require(cert2.is_file() and json.loads(cert2.read_text())["status"]=="PASS_REGISTERED_EVIDENCE_IDENTITY","Strengthened certificate missing")
            actual2="ACCEPT"
        else:
            log=(case/"strengthened.log").read_text(errors="replace")
            require(rc2==1 and any(x in log for x in ("RuntimeError:","Rejected:","FileNotFoundError:")),"Unexpected strengthened failure: "+name)
            require(not cert2.exists(),"Certificate emitted on strengthened failure")
            actual2="REJECT"
        row={"strengthened_actual":actual2,"strengthened_exit":rc2,"strengthened_matched":actual2==expected,"id":name,"category":category,"expected":expected,"actual":actual,"exit":rc,"matched":expected==actual,"changes":changes}
        write_json(case/"result.json",row)
        rows.append(row)
        print(name,expected,"frozen="+actual,"strengthened="+actual2,flush=True)
        require(name!="clean" or (actual=="ACCEPT" and actual2=="ACCEPT"),"Clean control failed")
        prior=affected
    shutil.rmtree(work)
    for key,name in frozen.DIRS.items():
        require(frozen.manifest((base/name).resolve())==before[key],"Original evidence changed: "+key)
    mismatches=[r["id"] for r in rows if not r["matched"]]
    strengthened_mismatches=[r["id"] for r in rows if not r["strengthened_matched"]]
    require(set(mismatches)=={"omitted_numeric_results","omitted_lean_build_log","coordinated_lean_link","changed_numeric_values","duplicate_regression_rows","changed_make_outside_region","false_lean_provenance"},"Frozen mismatch population changed")
    require(frozen.sha(reference)==a.reference_sha256,"Reference changed")
    report={"reference_sha256":a.reference_sha256,"strengthened_mismatches":strengthened_mismatches,"schema":"RLT-ROMS-004g-2","frozen_commit":PIN,"frozen_sha256":frozen.sha(Path(frozen.__file__)),"status":"HOLD" if strengthened_mismatches else "PASS_REGISTERED_ADVERSARIAL_TESTS","assessment_policy":"Stronger evidence-completeness and provenance-consistency expectations; acceptance does not automatically contradict the deliberately limited 004f scope.","cases":rows,"mismatches":mismatches,"original_evidence_integrity":"UNCHANGED","independent_audit":False,"authenticated_provenance":False}
    write_json(out/"assessment.json",report)
    shutil.copyfile(Path(__file__),out/"audit_004g2.py")
    shutil.copyfile(Path(frozen.__file__),out/"frozen_certificate_004f.py")
    shutil.copyfile(strengthened,out/"certificate_004g.py")
    shutil.copyfile(reference,out/"registered-reference.json")
    files=sorted(p for p in out.rglob("*") if p.is_file())
    (out/"SHA256SUMS").write_text("".join(frozen.sha(p)+"  "+str(p.relative_to(out))+"\n" for p in files))
    print("RLT-ROMS-004g-2:",report["status"],"— frozen",len(mismatches),"mismatches; strengthened",len(strengthened_mismatches),"mismatches /",len(rows),"cases",flush=True)
    # Exit zero means completed assessment, not acceptance of the frozen gate.
    print("Original evidence integrity: UNCHANGED",flush=True)
    sys.exit(3 if strengthened_mismatches else 0)

if __name__=="__main__":
    main()
