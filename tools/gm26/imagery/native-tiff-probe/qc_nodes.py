import hashlib, struct, json, pathlib, sys
p=pathlib.Path(sys.argv[1]); o=pathlib.Path(sys.argv[2])
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="7992049dcc8ee919f1e01bcb15595679ab0c9ac31df10068183b7d43938ae7a4"
endian="<" if raw[:2]==b"II" else ">"
def u(fmt,offset): return struct.unpack_from(endian+fmt,raw,offset)
magic,ifd=u("HI",2); assert magic==42
count,=u("H",ifd); tags={}
for i in range(count):
    at=ifd+2+12*i
    key,typ,n,ptr=u("HHII",at)
    fmt={3:"H",4:"I"}.get(typ)
    if fmt:
        f=str(n)+fmt
        tags[key]=u(f,at+8 if struct.calcsize(endian+f)<=4 else ptr)
assert tags[256]==tags[257]==(480,) and tags[258]==(8,8,8,8)
pix=b"".join(raw[a:a+b] for a,b in zip(tags[273],tags[279]))
assert len(pix)==480*480*4 and set(pix[3::4])=={255}
expected=bytearray()
for row in range(64):
    top=80+5*row
    for col in range(64):
        left=80+5*col
        for c in range(3):
            s=sum(pix[(y*480+x)*4+c] for y in range(top,top+5) for x in range(left,left+5))
            expected.append((s+12)//25)
        expected.append(255)
# Actual top row of crop: south offset 330+63*20=1590; north edge support 1600; (1920-1600)/4=80.
actual=o.read_bytes()
assert len(actual)==len(expected)==16384
diff=sum(a!=b for a,b in zip(actual,expected))
assert diff==0, f"byte differences {diff}"
print(json.dumps({"status":"PASS","independent_raw_tiff_bytes_equal":len(actual),"pixel_nodes":len(actual)//4,"different_bytes":diff,"unique_colors":len(set(tuple(actual[i:i+4]) for i in range(0,len(actual),4))),"output_sha256":hashlib.sha256(actual).hexdigest(),"source_sha256":hashlib.sha256(raw).hexdigest()}))
