#!/usr/bin/env python3
"""Strengthened local evidence gate. Reference registration is a separate trust step."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import types

import certificate_004f as frozen
import check_correspondence_004c as checker

PIN="cf86b0537665054d8521c4224a567d9a67644f09"
COUNTS={"numerical":16,"lean":8,"region":8,"regression":79,"context_hold":67,"context_pass":153,"make":2267}
FIXTURES={"baseline_model","baseline_tools","candidate_model","candidate_tools"}
PROBES={"omp_bang","omp_c","omp_star","cpp_splice","cpp_directive","label","tab","semicolon","ordinary_comment","case"}
MAKE_FILES={"outputs/"+a+"/"+b+".f" for a in ("baseline","candidate") for b in ("set_scoord","set_depth")}

def require(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def load(path):
    def unique(pairs):
        result={}
        for key,value in pairs:
            require(key not in result,"Duplicate JSON key: "+key)
            result[key]=value
        return result
    return json.loads(path.read_text(),object_pairs_hook=unique)

def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")

def repo_root():
    return Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())

def pinned_module(repo,path):
    raw=checker.git(repo,"show",PIN+":"+path)
    m=types.ModuleType("pinned_"+Path(path).stem)
    exec(compile(raw,path,"exec"),m.__dict__)
    return m

def snapshot(base):
    result={}
    for key,name in frozen.DIRS.items():
        d=base/name
        require(d.resolve()==d and d.is_dir(),"Evidence directory alias or missing: "+name)
        entries,digest=frozen.manifest(d)
        require(len(entries)==COUNTS[key],"Registered manifest count mismatch: "+key)
        require(all(Path(p).as_posix()==p for p in entries),"Noncanonical manifest entry")
        # The Lean proof working tree was deliberately outside its top-level
        # manifest. Coverage here is the registered artifact set, not that cache.
        result[key]={"directory":name,"entries":entries,"manifest_sha256":digest}
    return result

def reference_record(records):
    return {"schema":"RLT-ROMS-004g-reference-v1","scope":"Operator-registered local historical manifest identities; not authenticated provenance","groups":records}

def semantic_checks(base,records,repo):
    def path(key,name):
        require(name in records[key]["entries"],"Unmanifested required artifact: "+key+"/"+name)
        return base/frozen.DIRS[key]/name
    def report(key,name):
        return load(path(key,name))
    leanmod=pinned_module(repo,"RLT-ROMS-003/lean/verify.py")
    num=pinned_module(repo,"RLT-ROMS-002/test_ur002.py")
    require(set(records["numerical"]["entries"])==set(num.INPUTS+num.RESULTS+["INPUT-SHA256SUMS","RESULT-SHA256SUMS","numerical-comparison.txt","boundary-comparison.txt"]),"Numerical artifact coverage")
    require(set(records["lean"]["entries"])=={"verify.py","source-sha256.json","lean-version.log","lake-version.log","cache.log","build.log","audit.log","certificate.json"},"Lean artifact coverage")
    l=report("lean","certificate.json")
    expected_sources={name:checker.sha(checker.git(repo,"show",leanmod.PROOF+":"+leanmod.ROOT+name)) for name in leanmod.SOURCES}
    expected_sources["Audit.lean"]=checker.sha(checker.git(repo,"show",PIN+":"+leanmod.ROOT+"Audit.lean"))
    require(l["sources"]==expected_sources==report("lean","source-sha256.json"),"Pinned Lean source digests mismatch")
    require(path("region","Definitions.lean").read_bytes()==checker.git(repo,"show",leanmod.PROOF+":"+leanmod.ROOT+"SM09/Definitions.lean"),"Pinned Lean definition bytes mismatch")
    require(path("lean","verify.py").read_bytes()==checker.git(repo,"show",PIN+":"+leanmod.ROOT+"verify.py"),"Pinned Lean verifier mismatch")
    require(l["axiom_inspections"]==leanmod.axiom_check(path("lean","audit.log").read_text()),"Lean axiom log mismatch")
    dep=json.loads(checker.git(repo,"show",leanmod.PROOF+":"+leanmod.ROOT+"lake-manifest.json"))
    require(l["dependencies"]=={p["name"]:p["rev"] for p in dep["packages"]},"Lean dependency identities mismatch")
    require(l["registration_commit"]==leanmod.REGISTRATION and l["scope"]=="Pinned real-valued SM09 claims; trusted Lean, Lake, Git and mathlib cache" and l["scientific_benchmark"]=="UR-2 integration exact equality FAIL" and l["independent_reproduction"]=="not established by this script","Lean provenance boundary mismatch")
    require(set(l)=={"schema","status","proof_commit","registration_commit","primary_obligations","axiom_inspections","dependencies","sources","scope","scientific_benchmark","independent_reproduction"},"Unexpected Lean certificate fields")
    g=report("regression","assessment.json")
    probes=g["probes"]
    require(len(probes)==40 and {(x["fixture"],x["probe"]) for x in probes}=={(a,b) for a in FIXTURES for b in PROBES},"Regression probe identity mismatch")
    for row in probes:
        name=row["fixture"]+"_"+row["probe"]+".f"
        expect="ACCEPT" if row["probe"] in {"ordinary_comment","case"} else "REJECT"
        require(row["expected"]==expect and row["actual"]==expect and row["matched"] is True,"Regression outcome mismatch")
        data=path("regression",name).read_bytes()
        require(checker.sha(data)==row["mutant_sha256"],"Regression mutant digest mismatch")
        accepted=True
        try:
            checker.check_region(data.decode(),row["fixture"].startswith("candidate"),row["fixture"].endswith("tools"))
        except checker.Rejected:
            accepted=False
        require(accepted==(expect=="ACCEPT"),"Regression matcher replay mismatch")
    # Recompute the original 39 mutations from the preserved fixtures, and
    # compare their exact registered identities to the two reports.
    regions=[]
    for name in sorted(FIXTURES):
        data=path("region",name+".f").read_bytes()
        require(data==path("regression",name+".f").read_bytes(),"Region fixture mismatch")
        checker.check_region(data.decode(),name.startswith("candidate"),name.endswith("tools"))
        regions.append((name,data.decode(),name.startswith("candidate"),name.endswith("tools")))
    original=checker.mutation_tests(regions,path("region","Definitions.lean").read_bytes())
    def ids(rows):
        return {(x["fixture"],x["mutation"]) for x in rows if x["status"]=="REJECTED"}
    for group,name in (("region","mutations.json"),("regression","original_regressions.json")):
        rows=report(group,name)
        require(len(rows)==39 and len(original)==39 and len(ids(rows))==39 and ids(rows)==ids(original),"Original mutation identities mismatch")
    extra=report("regression","extra_probes.json")
    extra_names={"uppercase_sentinel","indented_sentinel","vendor_directive","inline_splice","vertical_tab","unicode_space","carriage_return"}
    require(len(extra)==28 and {(x["fixture"],x["probe"]) for x in extra}=={(a,b) for a in FIXTURES for b in extra_names},"Extra probe identity mismatch")
    for row in extra:
        require(row["status"]=="REJECTED","Extra probe status mismatch")
        data=path("regression",row["fixture"]+"_extra_"+row["probe"]+".f").read_bytes()
        try:
            checker.check_region(data.decode(),row["fixture"].startswith("candidate"),row["fixture"].endswith("tools"))
        except checker.Rejected:
            continue
        raise RuntimeError("Extra probe survived")
    # Numeric replay uses the registered grid and actual recorded numbers,
    # not the summary or a regenerated checksum.
    import mpmath as mp
    d=base/frozen.DIRS["numerical"]
    num.check_manifest(d,"INPUT-SHA256SUMS",num.INPUTS)
    num.check_manifest(d,"RESULT-SHA256SUMS",num.RESULTS)
    require((d/"driver.f90").read_text()==num.DRIVER,"Numerical driver mismatch")
    require((d/"source-identities.txt").read_text()==f"baseline {num.BASE}\ncandidate {num.CAND}\nimage {num.IMAGE}\n","Numerical source identity mismatch")
    for name in FIXTURES:
        require((d/(name+".f")).read_bytes()==path("region",name+".f").read_bytes(),"Numerical region cross-link mismatch: "+name)
    grid=[tuple(map(float,line.split())) for line in (d/"inputs.txt").read_text().splitlines()]
    require(grid==num.cases() and len(grid)==29189,"Numerical grid mismatch")
    summary=path("numerical","numerical-comparison.txt").read_text()
    blocks=re.findall(r"(baseline_model|baseline_tools|candidate_model|candidate_tools)\nEvaluations: (\d+)\nNonfinite: (\d+)\nMaximum finite absolute error: ([^\n]+)",summary)
    require(len(blocks)==4 and {b[0] for b in blocks}==FIXTURES,"Numeric summary population mismatch")
    metrics={}
    values={}
    with mp.workdps(80):
        refs=[]
        for s,a,b in grid:
            s,a,b=map(mp.mpf,(s,a,b))
            u=(1-mp.cosh(a*s))/(mp.cosh(a)-1) if a>0 else -s**2
            refs.append((mp.exp(b*u)-1)/(1-mp.exp(-b)) if b>0 else u)
        for name,count,bad,error in blocks:
            vals=[float(line) for line in (d/(name+".results")).read_text().splitlines()]
            require(len(vals)==len(grid)==int(count),"Numerical result count mismatch")
            errors=[abs(mp.mpf(v)-ref) for v,ref in zip(vals,refs) if math.isfinite(v)]
            nonfinite=len(vals)-len(errors)
            require(errors and nonfinite==int(bad)==(6868 if name.startswith("baseline") else 0),"Numerical nonfinite count mismatch")
            maximum=max(errors)
            require(mp.nstr(maximum,18)==error,"Numerical summary error mismatch: "+name)
            if name.startswith("candidate"):
                require(maximum<=mp.mpf("2e-15"),"Numerical tolerance exceeded")
            values[name]=vals
            metrics[name]={"evaluations":len(vals),"nonfinite":nonfinite,"maximum_error":mp.nstr(maximum,18)}
    require(values["candidate_model"]==values["candidate_tools"],"Candidate results differ")
    print("SEMANTIC RECHECK PASS: pinned Lean metadata; 107 region expectations; 116756 recorded numerical values",flush=True)
    return metrics

def frozen_replay(base,out):
    cmd=[sys.executable,str(Path(frozen.__file__).resolve()),"--evidence-root",str(base),"--out",str(out)]
    require(subprocess.run(cmd).returncode==0,"Frozen gate failed")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("register","verify"))
    p.add_argument("--evidence-root",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--out",type=Path)
    p.add_argument("--reference-sha256")
    a=p.parse_args()
    base=a.evidence_root.resolve()
    reference=a.reference.resolve()
    repo=repo_root()
    for name in ("certificate_004f.py","check_correspondence_004c.py","context_004d.py","context_004d2.py"):
        require(Path(__file__).resolve().with_name(name).read_bytes()==checker.git(repo,"show",PIN+":RLT-ROMS-004/"+name),"Frozen dependency changed: "+name)
    for name in frozen.DIRS.values():
        require(not reference.is_relative_to(base/name),"Reference inside source evidence")
    records=snapshot(base)
    registered=reference_record(records)
    if a.stage=="register":
        require(not reference.exists(),"Reference already exists")
        require(a.out is not None,"Registration requires fresh output")
        require(a.reference_sha256 is None,"Unexpected reference digest during registration")
    else:
        require(a.out is not None and a.reference_sha256 is not None,"Verification requires reference digest and output")
        require(frozen.sha(reference)==a.reference_sha256,"Reference digest mismatch")
        require(load(reference)==registered,"Registered evidence identity or manifest coverage mismatch")
    out=a.out.resolve()
    require(not out.exists() and not out.is_relative_to(repo),"Output must be new outside repo")
    require(not reference.is_relative_to(out),"Reference must be outside output")
    for name in frozen.DIRS.values():
        require(not out.is_relative_to(base/name),"Output inside evidence")
    metrics=semantic_checks(base,records,repo)
    out.mkdir(parents=True)
    frozen_replay(base,out/"frozen")
    require(snapshot(base)==records,"Evidence changed during verification")
    if a.stage=="register":
        reference.parent.mkdir(parents=True,exist_ok=True)
        with reference.open("x") as f:
            json.dump(registered,f,indent=2,sort_keys=True)
            f.write("\n")
    digest=frozen.sha(reference)
    require(load(reference)==registered,"Reference changed during verification")
    cert={"schema":"RLT-ROMS-004g-2","status":"PASS_REGISTERED_EVIDENCE_IDENTITY","reference_sha256":digest,"reference_origin":"Operator registration of previously replayed local evidence; not authenticated","manifest_entries":sum(COUNTS.values()),"numerical_recomputed":metrics,"region_regressions_rechecked":107,"make_full_file_identities":{name:records["make"]["entries"][name] for name in sorted(MAKE_FILES)},"scientific_benchmark":"FAIL exact equality (historical; not rerun)","independent_reproduction":False,"authenticated_provenance":False,"full_build_verified":False}
    write(out/"certificate.json",cert)
    (out/"certificate_004g.py").write_bytes(Path(__file__).read_bytes())
    files=sorted(p for p in out.rglob("*") if p.is_file())
    (out/"SHA256SUMS").write_text("".join(frozen.sha(p)+"  "+str(p.relative_to(out))+"\n" for p in files))
    print("REFERENCE SHA256:",digest,flush=True)
    print("RLT-ROMS-004g-2: PASS_REGISTERED_EVIDENCE_IDENTITY",flush=True)
if __name__=="__main__":
    main()
