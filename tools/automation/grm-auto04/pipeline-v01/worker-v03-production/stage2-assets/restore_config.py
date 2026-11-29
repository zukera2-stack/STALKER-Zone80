from pathlib import Path
import json, hashlib, sys
root=Path(sys.argv[1])
src=Path(r"D:\Zagruzka\Zone80_v02.grma3a")
inv=Path(r"D:\Zagruzka\Zone80_inventory.json")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=="84e0cdee7501b7e9f01cc92b6635c70e8d6503f591e0b1a0ffffef2a2d6bf41a"
assert sha(inv)=="bced5f4e610ef0c3667f1f91f6dd2016e5f0223fb147f5986664c17d9493668e"
data=src.read_bytes()
a=json.loads(data.decode("utf-16" if data.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig"))
d=next(x for x in a["Materials"]["Definitions"] if set(x["Usages"])=={"RiverGround","LakeGround"})
assert d["Material"]["ColorTexture"].lower()==r"a3\map_enoch\data\gdt_enmud_co.paa"
assert d["Material"]["NormalTexture"].lower()==r"a3\map_enoch\data\gdt_enmud_nopx.paa"
d["Material"]["ColorTexture"]=r"a3\map_data\gdt_mud_co.paa"
d["Material"]["NormalTexture"]=r"a3\map_data\gdt_mud_nopx.paa"
d["Material"].pop("FakeSatPngImage",None);d.pop("Surface",None);d.pop("Data",None)
out=(json.dumps(a,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8")
assert hashlib.sha256(out).hexdigest()=="418a6b1db5493c8b9f89f288024a769522f568483a5e614383d934506e7a941e"
with (root/"Zone80_v03_EDITOR_ONLY.grma3a").open("xb") as f:f.write(out)
print("EXACT V03 reconstructed")
