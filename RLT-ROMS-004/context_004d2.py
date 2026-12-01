#!/usr/bin/env python3
"""Fresh bounded context replay with a compiler-gated declaration rewrite."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import context_004d as context
import check_correspondence_004c as checker

PIN = "bafed9f727aa2c138d06bad44aaf71ee57ed86b6"
REPAIR = "830458453dd303a686059c4f3222c5604c593eee"
PROBE = """program declaration_probe
  use, intrinsic :: iso_c_binding, only: c_double
  implicit none
  real*8 x
  real(kind=8) y
  real(kind=4) z
  x = 0.1d0
  y = 0.1d0
  z = 0.1
  if (kind(x) /= 8 .or. kind(y) /= 8) stop 1
  if (storage_size(x) /= 64 .or. storage_size(y) /= 64) stop 2
  if (precision(x) /= precision(y) .or. range(x) /= range(y)) stop 3
  if (radix(x) /= radix(y) .or. digits(x) /= digits(y)) stop 4
  if (kind(x) /= c_double .or. kind(y) /= c_double) stop 5
  if (kind(z) == kind(x) .or. storage_size(z) == storage_size(x)) stop 6
  if (transfer(x,0_8) /= transfer(y,0_8)) stop 7
  print '(A,7(1X,I0))', 'LEGACY', kind(x), storage_size(x), precision(x), range(x), radix(x), digits(x), c_double
  print '(A,7(1X,I0))', 'KIND8', kind(y), storage_size(y), precision(y), range(y), radix(y), digits(y), c_double
  print '(A,2(1X,I0))', 'KIND4', kind(z), storage_size(z)
  print '(A)', 'DECLARATION_PROBE_PASS'
end program declaration_probe
"""

def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def declaration_match(region, candidate, tools, stage, compiler_ok):
    actual = checker.fixed_statements(region)
    want = checker.expected(candidate, tools)
    require(stage in ("cpp","mpc"), "Unregistered stage")
    if actual == want:
        return "EXACT"
    # Only the model MPC stage has a registered changed declaration.
    if not tools and stage == "mpc" and compiler_ok:
        index = 3 if candidate else 2
        changed = [list(s) for s in want]
        require(changed[index][:3] == ["real","*","8"], "Unexpected registered declaration")
        changed[index] = ["real","(","kind","=","8",")"] + changed[index][3:]
        if actual == changed:
            return "MPC_DECLARATION_KIND8"
    raise checker.Rejected("Unregistered statement sequence or declaration context")

def locate(data):
    # Do not discard non-LF control characters through splitlines().
    text = data.decode("utf-8")
    lines = text.split("\n")
    starts = [i for i,l in enumerate(lines) if re.match(r"^ {6,}function +csf *\(",l,re.I)]
    if len(starts)!=1:
        return None,len(starts)
    i=starts[0]
    for j in range(i+1,len(lines)):
        if re.fullmatch(r" *end(?: +function(?: +csf)?)? *",lines[j].split("!",1)[0],re.I):
            return "\n".join(lines[i:j+1])+"\n",1
    return None,1

def reject(fn):
    try:
        fn()
    except checker.Rejected:
        return
    raise RuntimeError("Negative declaration probe survived")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--sudo",action="store_true")
    a=p.parse_args()
    repo=Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())
    out=a.out.resolve()
    require(not out.exists(),"Output must be new")
    require(not out.is_relative_to(repo) and not out.is_relative_to(a.roms.resolve()),"Output must be outside repositories")
    # Lock the prior gate and preprocessing recipe, not just their filenames.
    for mod,rev in ((context,PIN),(checker,REPAIR)):
        path=Path(mod.__file__).resolve()
        require(path.read_bytes()==checker.git(repo,"show",rev+":"+str(path.relative_to(repo))),"Prior module changed")
    gate=Path(__file__).resolve().with_name("verify_004c.py")
    require(gate.read_bytes()==checker.git(repo,"show",REPAIR+":RLT-ROMS-004/verify_004c.py"),"Prior regression gate changed")
    out.mkdir(parents=True)
    context.prepare(a.roms,out)
    for path in (Path(__file__),Path(context.__file__),Path(checker.__file__),gate):
        context.put(out/path.name,path.read_bytes())
    context.put(out/"declaration_probe.f90",PROBE.encode())
    run=context.RUN+"""
cd /evidence
mpifort -O3 -fallow-argument-mismatch -ffree-form declaration_probe.f90 -o outputs/declaration_probe
outputs/declaration_probe > outputs/declaration_probe.txt
"""
    context.put(out/"run_context.sh",run.encode())
    cmd=(["sudo"] if a.sudo else [])+["docker","run","--rm","--user",str(os.getuid())+":"+str(os.getgid()),"-v",str(out)+":/evidence",context.IMAGE,"micromamba","run","-n","roms-ci","bash","/evidence/run_context.sh"]
    with (out/"container.log").open("wb") as log:
        result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
    require(result.returncode==0,"Container failed: "+str(out/"container.log"))
    probe=(out/"outputs/declaration_probe.txt").read_text().splitlines()
    require(probe==["LEGACY 8 64 15 307 2 53 8","KIND8 8 64 15 307 2 53 8","KIND4 4 32","DECLARATION_PROBE_PASS"],"Unexpected compiler declaration evidence: "+repr(probe))
    print("\n".join(probe),flush=True)
    rows,negatives=[],[]
    for label in ("baseline","candidate"):
        for kind in ("model","tools"):
            for stage in ("cpp","mpc"):
                for disabled in (False,True):
                    name=kind+("_disabled" if disabled else "")
                    path=out/"outputs"/label/(name+"."+stage+".f")
                    region,count=locate(path.read_bytes())
                    accepted,reason=False,"No unique complete CSF region"
                    if region is not None:
                        context.put(path.with_suffix(".region.f"),region.encode())
                        try:
                            reason=declaration_match(region,label=="candidate",kind=="tools",stage,True)
                            accepted=True
                        except checker.Rejected as e:
                            reason=str(e)
                    rows.append({"fixture":label+"_"+name,"stage":stage,"count":count,"accepted":accepted,"expected":not disabled,"reason":reason})
                    print(label,name,stage,"ACCEPT" if accepted else "REJECT",reason,flush=True)
                    if not disabled and kind=="model" and stage=="mpc" and accepted:
                        require(reason=="MPC_DECLARATION_KIND8","Expected exact observed MPC rewrite")
                        # Match the entire sequence, not a global alias replacement.
                        for tag,altered in (
                            ("kind4",re.sub(r"real\s*\(\s*kind\s*=\s*8\s*\)", "real(kind=4)",region,count=1,flags=re.I)),
                            ("kind16",re.sub(r"real\s*\(\s*kind\s*=\s*8\s*\)", "real(kind=16)",region,count=1,flags=re.I)),
                            ("guard",re.sub(r"theta_s\s*>\s*0\.d0","theta_s>1.D0",region,count=1,flags=re.I)),
                        ):
                            require(altered!=region,"No-op mutation "+tag)
                            reject(lambda:declaration_match(altered,label=="candidate",False,"mpc",True))
                            negatives.append({"fixture":label,"test":tag,"status":"REJECTED"})
                        reject(lambda:declaration_match(region,label=="candidate",False,"cpp",True))
                        negatives.append({"fixture":label,"test":"wrong_stage","status":"REJECTED"})
                        reject(lambda:declaration_match(region,label=="candidate",False,"mpc",False))
                        negatives.append({"fixture":label,"test":"missing_compiler_gate","status":"REJECTED"})
    mismatches=sum(r["accepted"]!=r["expected"] for r in rows)
    with (out/"regression.log").open("wb") as log:
        rc=subprocess.run([sys.executable,str(gate),"--roms",str(a.roms.resolve()),"--out",str(out/"regression")],stdout=log,stderr=subprocess.STDOUT).returncode
    require(rc==0,"004c regression failed; see regression.log")
    regression=json.loads((out/"regression/assessment.json").read_text())
    require(regression["assessment"]=="PASS_REGISTERED_REGION_TESTS" and regression["original_regressions_rejected"]==39 and regression["probe_count"]==40 and regression["extra_rejections"]==28,"Regression population mismatch")
    require(len(rows)==16,"Context observation population mismatch")
    report={"schema":"RLT-ROMS-004d-2","status":"PASS_REGISTERED_CONTEXTS" if mismatches==0 and len(negatives)==10 else "HOLD","observations":rows,"mismatches":mismatches,"declaration_probes":negatives,"compiler_evidence":probe,"region_regressions":107,"image":context.IMAGE,"full_make_replay":False,"general_preprocessing_proof":False}
    (out/"assessment.json").write_text(json.dumps(report,indent=2)+"\n")
    files=sorted(f for f in out.rglob("*") if f.is_file())
    (out/"SHA256SUMS").write_text("".join(checker.sha(f.read_bytes())+"  "+str(f.relative_to(out))+"\n" for f in files))
    print("RLT-ROMS-004d-2:",report["status"],"—",mismatches,"mismatches / 16 observations;",len(negatives),"declaration negatives; 107 region regressions",flush=True)
    sys.exit(0 if report["status"]=="PASS_REGISTERED_CONTEXTS" else 3)

if __name__=="__main__":
    main()
