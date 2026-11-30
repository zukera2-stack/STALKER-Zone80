"""Assemble the measured first-sector inputs, not a new generator.
Keep native node registration, exact pair identity and GM master.
No TB import, P: writes, real placement or WRP/PBO in this mode.
"""
import argparse,collections,hashlib,json,math,os,shutil,struct,sys
from pathlib import Path
from v04_migration import need,sha,load,pinned,identity,OLD,REVIEW,LEGACY_PINS,H_SHA,S_SHA,PROFILE_SHA,native_input
from v04_pair_checkpoint import ROOT as PAIR,MANIFEST,MANIFEST_SHA,verify,plain
from v04_natural_qc import png_rgba
OUT=OLD.parent/"S04_03_v04_handoff"
PROFILE=REVIEW.parent/"native-ice-bind-review/ice-bound-export/Zone80_v04_OWNED_ICE_REVIEW.grma3a"
def copy(source,target,digest):
    pinned(source,digest)
    with target.open("xb") as f,source.open("rb") as s:shutil.copyfileobj(s,f)
    pinned(target,digest)
def asc_values(path):
    lines=path.read_text(encoding="ascii").splitlines()
    need(len(lines)==518,"ASC rows")
    vals=[]
    for line in reversed(lines[6:]):
        row=line.split();need(len(row)==512,"ASC columns")
        vals.extend(float(x) for x in row)
    need(all(math.isfinite(v) for v in vals),"finite ASC")
    return lines[:6],struct.pack("<262144f",*vals)
def game_asc(master,raw,target):
    header,base=asc_values(master)
    need(hashlib.sha256(base).hexdigest()==H_SHA,"native node registration")
    values=struct.unpack("<262144f",raw)
    need(all(math.isfinite(v) for v in values),"finite game heights")
    with target.open("x",encoding="ascii",newline="\n") as f:
        f.write("\n".join(header)+"\n")
        for y in range(511,-1,-1):f.write(" ".join(format(v,".9g") for v in values[y*512:(y+1)*512])+"\n")
    h,b=asc_values(target);need(h==header and b==raw,"lossless ASC roundtrip")
def bmp(raw,target):
    need(len(raw)==1024*1024*4,"RGBA dimensions")
    need(all(a==255 for a in raw[3::4]),"opaque pixels")
    size=1024*1024*3
    with target.open("xb") as f:
        f.write(struct.pack("<2sIHHI",b"BM",54+size,0,0,54))
        f.write(struct.pack("<IiiHHIIiiII",40,1024,1024,1,24,0,size,0,0,0,0))
        for y in range(1023,-1,-1):
            row=raw[y*4096:(y+1)*4096];b=bytearray(3072)
            b[0::3]=row[2::4];b[1::3]=row[1::4];b[2::3]=row[0::4];f.write(b)
    data=target.read_bytes();need(len(data)==54+size,"BMP size")
    for y in range(1024):
        row=data[54+(1023-y)*3072:54+(1024-y)*3072];src=raw[y*4096:(y+1)*4096]
        need(row[0::3]==src[2::4] and row[1::3]==src[1::4] and row[2::3]==src[0::4],"BMP pixel parity")
def run():
    need(sys.platform=="win32","local Windows only")
    for n,h in LEGACY_PINS.items():pinned(OLD/n,h)
    sys.dont_write_bytecode=True;sys.path.insert(0,str(OLD))
    try:import production_resume as worker
    finally:sys.path.pop(0)
    need(Path(worker.__file__).resolve()==OLD/"production_resume.py","existing Worker origin")
    with worker.lock():
        worker.stopped();worker.environment();worker.inputs()
        m=load(pinned(MANIFEST,MANIFEST_SHA));pointer=verify(PAIR,m)
        need(load(PAIR/"pair-current.json")==load(PAIR/"pair-completed.json")==pointer and not(PAIR/"pair-intent.json").exists(),"verified pair checkpoint")
        h=native_input(worker.g,"grm-height","height_grm_native.f32",H_SHA)
        sat=native_input(worker.g,"grm-satellite","satellite_grm.rgba",S_SHA)
        master,master_pin=worker.INPUTS["height/height_grm.asc"]
        prj,prj_pin=worker.INPUTS["height/height_grm.prj"]
        profile=load(pinned(PROFILE,PROFILE_SHA))
        for p in (OUT.parent,*OUT.parent.parents):plain(p)
        src=PAIR/m["attempt"]/"output"
        mask=(src/"idmap.rgba").read_bytes()
        need(png_rgba(src/"idmap.png")==mask,"native mask")
        materials={}
        for d in profile["Materials"]["Definitions"]:
            x=d["Material"];color=",".join(map(str,bytes.fromhex(x["Id"])[:3]))
            if color not in m["colors"]:continue
            co=x["ColorTexture"];normal=x["NormalTexture"];rv=co.replace("_co.paa",".rvmat")
            need(co.startswith("a3\\") and normal.startswith("a3\\") and co.endswith("_co.paa"),"stock material path")
            refs={k:Path("P:/"+v).is_file() for k,v in (("color",co),("normal",normal),("rvmat",rv))}
            materials[color]={"pixels":m["colors"][color],"co":co,"normal":normal,"rvmat":rv,"available":refs,"usages":d["Usages"]}
        need(set(materials)==set(m["colors"]) and all(v["available"]["color"] and v["available"]["normal"] for v in materials.values()),"six exact profile textures")
        ident=identity({"pair":pointer["pair_identity"],"profile":PROFILE_SHA,"master":H_SHA,"satellite":S_SHA,"entry":sha(Path(__file__)),"materials":materials})
        if OUT.exists():
            plain(OUT);r=load(plain(OUT/"manifest.json"))
            need(r["identity"]==ident and r["pair_identity"]==pointer["pair_identity"],"handoff identity")
            need(set(x.name for x in OUT.iterdir())==set(r["files"])|{"manifest.json"},"handoff exact set")
            for n,d in r["files"].items():pinned(plain(OUT/n),d)
            return {"status":"SKIP_VERIFIED_HANDOFF","identity":ident,"manifest_sha256":sha(OUT/"manifest.json"),"files":len(r["files"])}
        tmp=OUT.with_name(OUT.name+".inflight")
        need(not tmp.exists(),"unresolved handoff")
        tmp.mkdir()
        # Copy exact GRM input pair, no new sampling or geographic elevation generation.
        for n in ("game-height.f32","idmap.rgba","idmap.png"):
            copy(src/n,tmp/n,m["files"][n])
        copy(h,tmp/"gm-master.f32",H_SHA)
        copy(sat,tmp/"satellite_grm.rgba",S_SHA)
        sat_receipt=load(OLD/"grm-satellite/current.json")
        spng=sat.parent/"satellite_grm.png"
        copy(spng,tmp/"satellite_grm.png",sat_receipt["files"]["satellite_grm.png"])
        need(png_rgba(spng)==sat.read_bytes(),"satellite PNG parity")
        copy(PROFILE,tmp/"Zone80_v04.grma3a",PROFILE_SHA)
        copy(prj,tmp/"game-height.prj",prj_pin)
        game_asc(pinned(master,master_pin),(tmp/"game-height.f32").read_bytes(),tmp/"game-height.asc")
        bmp(mask,tmp/"mask.bmp")
        bmp(sat.read_bytes(),tmp/"satellite.bmp")
        # These are GRM node rasters, not the previously imported cell-centered TB TIFF.
        # Do not generate fake worldfiles or broken layers.cfg; native registration/materials are next.
        missing=[c for c,v in materials.items() if not v["available"]["rvmat"]]
        r={"status":"ASSEMBLED_S04_03_NATIVE_HANDOFF","identity":ident,"pair_identity":pointer["pair_identity"],"sector":"S04_03","approved_for_generation":False,"production_release":False,"placement":False,"native_tb_import":"NOT_RUN","native_tb_mapframe":"NOT_RUN","grid":{"height":512,"cell_m":20,"image":1024,"pixel_m":10,"size_m":10240,"registration":"GRM nodes; native ASC original node-center header, north-first BMP; TB registration not accepted"},"source_master_sha256":H_SHA,"game_height_sha256":m["game_sha256"],"mask_sha256":m["idmap_sha256"],"satellite_sha256":S_SHA,"profile_sha256":PROFILE_SHA,"materials":materials,"missing_base_rvmat_colors":missing,"layers_cfg":"BLOCKED_MISSING_BASE_RVMAT","final_solver":"DEFERRED; preserve existing same-attempt pair; separate final-grid state not attached","tb_template_reference":{"core_hashes":worker.TB_PINS,"note":"existing height+RGB24 import; no copied/modified native project"},"remaining":["TB mapframe registration","native layer material binding","road source","small waters","vegetation/building placement","game acceptance"],"files":{f.name:sha(f) for f in tmp.iterdir()}}
        for n,d in LEGACY_PINS.items():pinned(OLD/n,d)
        need(verify(PAIR,m)==pointer,"pair unchanged")
        worker.stopped()
        worker.g.atomic(tmp/"manifest.json",r)
        os.rename(tmp,OUT)
        return {"status":r["status"],"identity":ident,"manifest_sha256":sha(OUT/"manifest.json"),"files":len(r["files"]),"missing_base_rvmat":missing}
def main(argv=None):
    argparse.ArgumentParser(description=__doc__).parse_args(argv)
    try:print(json.dumps(run(),sort_keys=True));return 0
    except (OSError,ValueError,TypeError,KeyError,RuntimeError) as e:
        print("BLOCKED:",e,file=sys.stderr);return 2
