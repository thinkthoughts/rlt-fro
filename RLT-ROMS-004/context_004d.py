#!/usr/bin/env python3
"""Prepare and execute a bounded CPP/MPC context experiment in the pinned GNU image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import check_correspondence_004c as checker

IMAGE = "ghcr.io/dafyddstephenson/roms_gfortran_build_env@sha256:461bc586f351f1b6f8121f910f0e35571f22fcdbfd2d6104b3c66d52684a6eea"
CONFIG = {
    "Examples/Rivers_ana/cppdefs.opt": "5d53f3ab0c425eebe46b20c577c4459f5e359d66",
    "src/set_global_definitions.h": "0bcaa5457b2685d75334ca33ef5b742157509b61",
    "Tools-Roms/mpc.F": "95bae4e83decc5aaff33af81fe156c5cd0ce4872",
    "ci/ci_makefiles/src/Makedefs.inc": "9453564dc6fb2e2a9558d16dc4ab6c4643d59939",
    "ci/ci_makefiles/Tools-Roms/Makefile": "a3a91cddc15d8f5bbc119bc71558aa4d0883a807",
}
def require(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

def prepare(roms, out):
    records = []
    for label, commit in (("baseline",checker.BASE),("candidate",checker.CAND)):
        dest = out/"inputs"/label
        for path, blob in CONFIG.items():
            data = checker.git(roms,"show",commit+":"+path)
            require(checker.blob_id(data)==blob,"Configuration identity mismatch: "+path)
            put(dest/Path(path).name if path.endswith((".h",".opt")) else dest/path,data)
            records.append({"commit":commit,"path":path,"blob":blob,"sha256":checker.sha(data)})
        for rev,path,blob,start,end,candidate in checker.SOURCES:
            if rev != commit:
                continue
            data = checker.git(roms,"show",rev+":"+path)
            require(checker.blob_id(data)==blob,"Source identity mismatch")
            name = "tools" if path.startswith("Tools") else "model"
            put(dest/(name+".F"),data)
            source = checker.extract(data,start,end)
            checker.check_region(source,candidate,name=="tools")
            put(dest/(name+"_raw.f"),source.encode())
            records.append({"commit":commit,"path":path,"blob":blob,"sha256":checker.sha(data)})
    (out/"identities.json").write_text(json.dumps(records,indent=2)+"\n")
    put(out/"run_context.sh",RUN.encode())

RUN = """#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
cd /evidence
mkdir -p outputs
gfortran --version > outputs/gfortran-version.txt
/usr/bin/cpp --version > outputs/cpp-version.txt
command -v mpifort > outputs/mpi-wrapper.txt
mpifort --version >> outputs/mpi-wrapper.txt
sha256sum /usr/bin/cpp "$(command -v gfortran)" "$(command -v mpifort)" > outputs/tool-sha256.txt
printf 'MPIHOME=%s\\nNETCDFHOME=%s\\n' "${MPIHOME-}" "${NETCDFHOME-}" > outputs/environment.txt
flags=(-traditional -D__IFC -I"${MPIHOME-}/include" -I"${NETCDFHOME-}/include")
for label in baseline candidate; do
  src="/evidence/inputs/$label"
  dst="/evidence/outputs/$label"
  mkdir -p "$dst"
  cd "$src"
  /usr/bin/cpp "${flags[@]}" -P Tools-Roms/mpc.F > "$dst/mpc.f"
  mpifort -O3 -fallow-argument-mismatch -o "$dst/mpc" "$dst/mpc.f"
  sha256sum "$dst/mpc" > "$dst/mpc.sha256"
  for kind in model tools; do
    /usr/bin/cpp -P "${flags[@]}" "$kind.F" > "$dst/$kind.cpp.f"
    "$dst/mpc" < "$dst/$kind.cpp.f" > "$dst/$kind.mpc.f"
  done
  # Negative controls use copies, never modify the pinned inputs.
  cp model.F "$dst/model_disabled.F"
  sed -i '/^#include "cppdefs.opt"/a #undef SOLVE3D' "$dst/model_disabled.F"
  /usr/bin/cpp -P "${flags[@]}" -I"$src" "$dst/model_disabled.F" > "$dst/model_disabled.cpp.f"
  "$dst/mpc" < "$dst/model_disabled.cpp.f" > "$dst/model_disabled.mpc.f"
  sed 's/^#define VERT_COORD_TYPE_SM09$/#undef VERT_COORD_TYPE_SM09/' tools.F > "$dst/tools_disabled.F"
  /usr/bin/cpp -P "${flags[@]}" "$dst/tools_disabled.F" > "$dst/tools_disabled.cpp.f"
  "$dst/mpc" < "$dst/tools_disabled.cpp.f" > "$dst/tools_disabled.mpc.f"
done
""".replace(chr(92)+"$","$")

def locate(text):
    lines = text.splitlines()
    starts = [i for i,l in enumerate(lines)
              if re.match(r"^\s*function\s+csf\s*\(",l,re.I)]
    if len(starts)!=1:
        return None,len(starts)
    i = starts[0]
    for j in range(i+1,len(lines)):
        if re.fullmatch(r"\s*end(?:\s+function(?:\s+csf)?)?\s*",lines[j].split("!",1)[0],re.I):
            return "\n".join(lines[i:j+1])+"\n",1
    return None,1

def assess(out):
    rows = []
    for label in ("baseline","candidate"):
        for kind in ("model","tools"):
            for stage in ("cpp","mpc"):
                for disabled in (False,True):
                    name = kind+("_disabled" if disabled else "")
                    path = out/"outputs"/label/(name+"."+stage+".f")
                    region,count = locate(path.read_text())
                    accepted,reason = False,"No unique complete CSF region"
                    if region is not None:
                        put(out/"outputs"/label/(name+"."+stage+".region.f"),region.encode())
                        try:
                            checker.check_region(region,label=="candidate",kind=="tools")
                            accepted,reason = True,"Exact restricted matcher accepted"
                        except checker.Rejected as e:
                            reason = str(e)
                    rows.append({"fixture":label+"_"+name,"stage":stage,"count":count,
                        "accepted":accepted,"expected":not disabled,"reason":reason})
                    print(label,name,stage,"ACCEPT" if accepted else "REJECT",reason,flush=True)
    mismatches = sum(r["accepted"]!=r["expected"] for r in rows)
    report = {"schema":"RLT-ROMS-004d-1","status":"HOLD" if mismatches else "PASS_REGISTERED_CONTEXTS",
        "image":IMAGE,"observations":rows,"mismatches":mismatches,
        "scope":"Full pinned translation units; reconstructed Rivers_ana header context and CI CPP/MPC flags",
        "full_make_replay":False,"general_preprocessing_proof":False}
    (out/"assessment.json").write_text(json.dumps(report,indent=2)+"\n")
    print("RLT-ROMS-004d-1:",report["status"],"—",mismatches,"mismatches /",len(rows),"observations")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--roms",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--sudo",action="store_true")
    a=p.parse_args()
    out=a.out.resolve()
    repo=Path(checker.git(Path(__file__).resolve().parent,"rev-parse","--show-toplevel").decode().strip())
    require(not out.exists(),"Output must be new")
    require(not out.is_relative_to(repo) and not out.is_relative_to(a.roms.resolve()),"Output must be outside repositories")
    out.mkdir(parents=True)
    prepare(a.roms,out)
    for file in (Path(__file__),Path(checker.__file__)):
        put(out/file.name,file.read_bytes())
    cmd=(["sudo"] if a.sudo else [])+["docker","run","--rm","--user",str(__import__("os").getuid())+":"+str(__import__("os").getgid()),"-v",str(out)+":/evidence",IMAGE,"micromamba","run","-n","roms-ci","bash","/evidence/run_context.sh"]
    with (out/"container.log").open("wb") as log:
        result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
    require(result.returncode==0,"Container failed; inspect "+str(out/"container.log"))
    report=assess(out)
    files=sorted(f for f in out.rglob("*") if f.is_file())
    (out/"SHA256SUMS").write_text("".join(checker.sha(f.read_bytes())+"  "+str(f.relative_to(out))+"\n" for f in files))
    # A completed assessment is distinct from successful context acceptance.
    sys.exit(0 if report["status"]=="PASS_REGISTERED_CONTEXTS" else 3)

if __name__=="__main__":
    main()
