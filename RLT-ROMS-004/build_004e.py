#!/usr/bin/env python3
"""Run pinned CI Makefile preprocessing targets in isolated trees."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

import check_correspondence_004c as checker
import context_004d as context
import context_004d2 as declaration

PIN = "c4f7e97781e44ba3c22c289d35c3d19d3613230d"
CONFIG = dict(context.CONFIG, **{
    "ci/ci_makefiles/src/Makefile":"9c3eead7b7f377e332b9b86dc8db6bff9a31747c",
    "ci/ci_makefiles/Tools-Roms/Make.depend":"03dd66f66ac45682c7e043c7aeb74b879b45caf3",
    "ci/ci_makefiles/Examples/Makefile":"ac52f22c3687c592322844bb113c58fb98b5df11",
    "src/Make.depend":"879f1faa9b1c9ab9f20acc72ca895f3c17c0752b",
    "Examples/code_check/diag.opt":"f233843e94b5f64d76dfa31edd35e400ecca4026",
    ".github/workflows/automated_testing_workflow_containerized_gfortran.yml":"30aca22b0794408448cf98ea30e0338de73751fd",
})
RUN = """#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
unset MAKEFLAGS MFLAGS MAKEOVERRIDES
cd /evidence
mkdir -p outputs
gfortran --version > outputs/gfortran-version.txt
mpifort --version > outputs/mpifort-version.txt
/usr/bin/cpp --version > outputs/cpp-version.txt
make --version > outputs/make-version.txt
sha256sum /usr/bin/cpp "$(command -v gfortran)" "$(command -v mpifort)" "$(command -v make)" > outputs/tools.sha256
mpifort -O3 -fallow-argument-mismatch -ffree-form declaration_probe.f90 -o outputs/declaration_probe
outputs/declaration_probe > outputs/declaration_probe.txt
for label in baseline candidate; do
  export ROMS_ROOT="/evidence/trees/$label"
  export PATH="$ROMS_ROOT/Tools-Roms:$PATH"
  dst="/evidence/outputs/$label"
  mkdir -p "$dst"
  cd "$ROMS_ROOT"
  rsync -av ci/ci_makefiles/ ./ > "$dst/overlay.log"
  # Invoke the genuine CI rules, with pipeline failure propagation enabled.
  args=(COMPILER=gnu BUILD_MODE=regular MPI_WRAPPER=mpifort KEEP_PPSRC=true SHELL=/bin/bash '.SHELLFLAGS=-eu -o pipefail -c')
  cd Tools-Roms
  rm -f mpc mpc.f set_depth.f
  make --trace "${args[@]}" mpc > "$dst/mpc-build.log" 2>&1
  make --trace "${args[@]}" set_depth.f > "$dst/tools-make.log" 2>&1
  cp mpc mpc.f set_depth.f "$dst/"
  sha256sum mpc > "$dst/mpc.sha256"
  # Replicate only the example's source staging, not the full simulation.
  cd "$ROMS_ROOT/Examples/Rivers_ana/code_check"
  mkdir -p Compile
  for header in ../*.h; do
    if [ -f "$header" ]; then cp -p "$header" .; fi
  done
  cp -p ../cppdefs.opt ../param.opt .
  cp -p "$ROMS_ROOT/Examples/code_check/diag.opt" .
  cp -p "$ROMS_ROOT/Examples/Makefile" .
  rsync -a "$ROMS_ROOT"/src/*.F "$ROMS_ROOT"/src/*.h "$ROMS_ROOT"/src/*.opt Compile/
  rsync -a "$ROMS_ROOT"/src/Makefile "$ROMS_ROOT"/src/Makedefs.inc "$ROMS_ROOT"/src/Make.depend Compile/
  for input in ./*.h ./*.opt; do
    if [ -f "$input" ]; then cp -p "$input" Compile/; fi
  done
  cd Compile
  rm -f set_scoord.f
  make --trace "${args[@]}" set_scoord.f > "$dst/model-make.log" 2>&1
  cp set_scoord.f set_scoord.F cppdefs.opt set_global_definitions.h Makefile Makedefs.inc Make.depend "$dst/"
  # Capture the exact staged tool inputs separately.
  cp "$ROMS_ROOT/Tools-Roms/set_depth.F" "$dst/"
  cp "$ROMS_ROOT/Tools-Roms/Makefile" "$dst/tools.Makefile"
  cp "$ROMS_ROOT/Tools-Roms/Make.depend" "$dst/tools.Make.depend"
  printf 'ROMS_ROOT=%s\\nMPIHOME=%s\\nNETCDFHOME=%s\\nMPC=%s\\n' "$ROMS_ROOT" "${MPIHOME-}" "${NETCDFHOME-}" "$(command -v mpc)" > "$dst/environment.txt"
  test "$(command -v mpc)" = "$ROMS_ROOT/Tools-Roms/mpc"
done
""".replace(chr(92)+"$","$")

def require(ok,msg):
    if not ok:
        raise RuntimeError(msg)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--sudo",action="store_true")
    a=p.parse_args()
    out=a.out.resolve()
    repo=Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())
    require(not out.exists(),"Output must be new")
    require(not out.is_relative_to(repo) and not out.is_relative_to(a.roms.resolve()),"Output must be outside source repositories")
    for module in (checker,context,declaration):
        path=Path(module.__file__).resolve()
        require(path.read_bytes()==checker.git(repo,"show",PIN+":"+str(path.relative_to(repo))),"Prior module changed")
    out.mkdir(parents=True)
    records=[]
    for label,commit in (("baseline",checker.BASE),("candidate",checker.CAND)):
        tree=out/"trees"/label
        tree.mkdir(parents=True)
        # Archive committed objects, never copy the mutable checkout.
        archive=out/(label+".tar")
        with archive.open("wb") as f:
            subprocess.run(["git","-C",str(a.roms.resolve()),"archive","--format=tar",commit],stdout=f,check=True)
        with tarfile.open(archive) as t:
            # Omit symlinks outside the leaf experiment rather than dereference them.
            # None is needed by the registered source staging.
            members = t.getmembers()
            regular = []
            omitted = []
            for member in members:
                require((tree/member.name).resolve().is_relative_to(tree),"Unsafe archive path")
                if member.issym():
                    require(not Path(member.linkname).is_absolute(),"Absolute symlink target")
                    require((tree/member.name).parent.joinpath(member.linkname).resolve().is_relative_to(tree),
                            "Escaping symlink target")
                    require(not member.name.startswith(("src/","Tools-Roms/","ci/")),
                            "Unexpected symlink in build input: "+member.name)
                    require(checker.git(a.roms,"show",commit+":"+member.name)==member.linkname.encode(),
                            "Symlink identity mismatch")
                    omitted.append({"path":member.name,"target":member.linkname})
                else:
                    require(member.isfile() or member.isdir(),"Unsupported archive member: "+member.name)
                    regular.append(member)
            t.extractall(tree,members=regular)
            (out/(label+"-omitted-links.json")).write_text(json.dumps(omitted,indent=2)+"\n")
            print(label,"omitted registered-tree symlinks:",len(omitted),flush=True)
        archive.unlink()
        for path,blob in CONFIG.items():
            data=(tree/path).read_bytes()
            require(checker.blob_id(data)==blob,"Config identity mismatch: "+path)
            records.append({"revision":commit,"path":path,"blob":blob,"sha256":checker.sha(data)})
        for rev,path,blob,start,end,candidate in checker.SOURCES:
            if rev==commit:
                data=(tree/path).read_bytes()
                require(checker.blob_id(data)==blob,"Source identity mismatch: "+path)
                checker.check_region(checker.extract(data,start,end),candidate,path.startswith("Tools"))
                records.append({"revision":commit,"path":path,"blob":blob,"sha256":checker.sha(data)})
    (out/"identities.json").write_text(json.dumps(records,indent=2)+"\n")
    for path in (Path(__file__),Path(checker.__file__),Path(context.__file__),Path(declaration.__file__)):
        context.put(out/path.name,path.read_bytes())
    context.put(out/"declaration_probe.f90",declaration.PROBE.encode())
    context.put(out/"run_make.sh",RUN.encode())
    cmd=(["sudo"] if a.sudo else [])+["docker","run","--rm","--user",str(os.getuid())+":"+str(os.getgid()),"-v",str(out)+":/evidence",context.IMAGE,"micromamba","run","-n","roms-ci","bash","/evidence/run_make.sh"]
    (out/"command.json").write_text(json.dumps(cmd,indent=2)+"\n")
    with (out/"container.log").open("wb") as log:
        rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
    require(rc==0,"Make experiment failed; inspect container.log and outputs/*/*log")
    probe=(out/"outputs/declaration_probe.txt").read_text().splitlines()
    require(probe==["LEGACY 8 64 15 307 2 53 8","KIND8 8 64 15 307 2 53 8","KIND4 4 32","DECLARATION_PROBE_PASS"],"Compiler gate failed")
    rows=[]
    for label,commit in (("baseline",checker.BASE),("candidate",checker.CAND)):
        dst=out/"outputs"/label
        for name,original in (("set_scoord.F","src/set_scoord.F"),("set_depth.F","Tools-Roms/set_depth.F"),("cppdefs.opt","Examples/Rivers_ana/cppdefs.opt"),("set_global_definitions.h","src/set_global_definitions.h"),("Makefile","ci/ci_makefiles/src/Makefile"),("Makedefs.inc","ci/ci_makefiles/src/Makedefs.inc"),("Make.depend","src/Make.depend"),("tools.Makefile","ci/ci_makefiles/Tools-Roms/Makefile"),("tools.Make.depend","ci/ci_makefiles/Tools-Roms/Make.depend")):
            require((dst/name).read_bytes()==checker.git(a.roms,"show",commit+":"+original),"Staged identity mismatch: "+label+"/"+name)
        for name,tools in (("set_scoord",False),("set_depth",True)):
            generated=(dst/(name+".f")).read_bytes()
            region,count=declaration.locate(generated)
            accepted=False
            reason="No unique complete CSF"
            if region is not None:
                context.put(dst/(name+".region.f"),region.encode())
                try:
                    reason=declaration.declaration_match(region,label=="candidate",tools,"mpc",True)
                    accepted=True
                except checker.Rejected as e:
                    reason=str(e)
            rows.append({"revision":label,"target":name+".f","count":count,"accepted":accepted,"reason":reason,"sha256":checker.sha(generated)})
            print(label,name,"ACCEPT" if accepted else "REJECT",reason,flush=True)
    report={"schema":"RLT-ROMS-004e-1a","status":"PASS_REGISTERED_MAKE_TARGETS" if all(r["accepted"] for r in rows) and len(rows)==4 else "HOLD","rows":rows,"compiler_evidence":probe,"image":context.IMAGE,"full_make_replay":False,"full_compilation":False,"scope":"Actual CI leaf Makefile preprocessing targets; explicitly staged Rivers_ana context; no simulation"}
    (out/"assessment.json").write_text(json.dumps(report,indent=2)+"\n")
    # Preserve the staged regular-file tree as well as selected evidence.
    files=sorted(f for f in out.rglob("*") if f.is_file())
    (out/"SHA256SUMS").write_text("".join(checker.sha(f.read_bytes())+"  "+str(f.relative_to(out))+"\n" for f in files))
    print("RLT-ROMS-004e-1a:",report["status"],"—",sum(r["accepted"] for r in rows),"/ 4 Makefile targets",flush=True)
    sys.exit(0 if report["status"]=="PASS_REGISTERED_MAKE_TARGETS" else 3)

if __name__=="__main__":
    main()
