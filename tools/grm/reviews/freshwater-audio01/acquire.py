from pathlib import Path
import urllib.request,hashlib,struct,json
p=Path(__file__).parent
sources=[
 ('river','https://upload.wikimedia.org/wikipedia/commons/2/26/Flowing-water-100019.ogg','9257b9c6596ac22e2ad792191b57fc6e629c9455','Fg2','https://commons.wikimedia.org/wiki/File:Flowing-water-100019.ogg'),
 ('frogs','https://upload.wikimedia.org/wikipedia/commons/2/24/Frosch.ogv','82f2e88b2a3747eabab7061e6d396b395c74cd4c','Ammoniumnitrat','https://commons.wikimedia.org/wiki/File:Frosch.ogv')]
def extract_vorbis(blob):
 pages=[];i=0;streams={}
 while i<len(blob):
  assert blob[i:i+4]==b'OggS' and blob[i+4]==0
  n=blob[i+26];l=27+n+sum(blob[i+27:i+27+n])
  page=blob[i:i+l];assert len(page)==l
  serial=struct.unpack_from('<I',page,14)[0]
  if page[5]&2:streams[serial]=page[27+n:27+n+7]
  pages.append((serial,page));i+=l
 ids=[k for k,v in streams.items() if v==b'\x01vorbis'];assert len(ids)==1
 selected=[v for k,v in pages if k==ids[0]]
 first=selected[0];head=first[27+first[26]:];ch=head[11];rate=struct.unpack_from('<I',head,12)[0]
 assert ch in (1,2) and 8000<=rate<=48000 and selected[-1][5]&4
 samples=struct.unpack_from('<Q',selected[-1],6)[0]
 return b''.join(selected),dict(channels=ch,sample_rate=rate,duration_s=samples/rate)
manifest=[]
for name,url,hash1,author,page in sources:
 print('FETCH',name,flush=True)
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Zone80 audio asset review/1.0 (Wikimedia public domain source)'}),timeout=15) as f:
  raw=f.read(2000000)
 assert hashlib.sha1(raw).hexdigest()==hash1,'source digest mismatch'
 audio,info=extract_vorbis(raw)
 (p/(name+'.ogg')).write_bytes(audio)
 manifest.append(dict(name=name,author=author,source=page,url=url,license='Public domain (PD-self)',original_sha1=hash1,sha256=hashlib.sha256(audio).hexdigest(),bytes=len(audio),**info))
 print(json.dumps(manifest[-1]),flush=True)
(p/'audio-manifest.json').write_text(json.dumps(manifest,indent=2))
