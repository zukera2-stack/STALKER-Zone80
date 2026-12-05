from pathlib import Path
import json,hashlib,urllib.request,struct,shutil,re,subprocess,sys
p=Path(__file__).parent;a=p.parent;old=a/'Zone80FreshwaterAudioReview01'
assets=p/'data'/'sound';assets.mkdir(parents=True,exist_ok=True)
for name,hashval in [('river','6cab6c85a0b9159aa9e98f30bef16e5f8976a3154d8cec4e00925aac21289f0b'),('frogs','69842a89924ac6422d4107f9f856b6e13bfca55b84e61582fe125df1af373041')]:
 b=(old/(name+'.ogg')).read_bytes();assert hashlib.sha256(b).hexdigest()==hashval
 (assets/((name if name=='river' else 'frog_solo')+'.ogg')).write_bytes(b)
url='https://upload.wikimedia.org/wikipedia/commons/8/8b/Pelophylax_ridibundus_at_Mali_lag%2C_Botevgrad%2C_Bulgaria.ogg'
if len(sys.argv)>1:
 b=Path(sys.argv[1]).read_bytes()
else:
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Zone80 audio review (CC BY-SA attribution recorded)'}),timeout=30) as f:
  b=f.read(2500000)
assert b[:4]==b'OggS' and 1500000<len(b)<2000000
i=0;last=0;serial=None
while i<len(b):
 assert b[i:i+4]==b'OggS' and b[i+4]==0
 n=b[i+26];l=27+n+sum(b[i+27:i+27+n]);page=b[i:i+l];assert len(page)==l
 s=struct.unpack_from('<I',page,14)[0]
 if i==0:
  serial=s;head=page[27+n:];assert head[:7]==b'\x01vorbis';ch=head[11];rate=struct.unpack_from('<I',head,12)[0]
 assert s==serial;last=struct.unpack_from('<Q',page,6)[0];i+=l
assert page[5]&4 and ch in (1,2) and 8000<=rate<=48000 and 101<=last/rate<=103
(assets/'frog_chorus.ogg').write_bytes(b)
manifest=json.loads((old/'audio-manifest.json').read_text())
manifest[1]['local_filename']='frog_solo.ogg'
manifest.append(dict(name='frog_chorus',local_filename='frog_chorus.ogg',author='Dimitǎr Boevski',title='Pelophylax ridibundus at Mali lag, Botevgrad, Bulgaria.ogg',source='https://commons.wikimedia.org/wiki/File:Pelophylax_ridibundus_at_Mali_lag,_Botevgrad,_Bulgaria.ogg',url=url,license='CC BY-SA 4.0',license_url='https://creativecommons.org/licenses/by-sa/4.0/',changes='None; original file',sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),duration_s=last/rate,channels=ch,sample_rate=rate))
(p/'audio-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
(assets/'CREDITS.txt').write_text('River: Fg2, Wikimedia Commons, public domain: https://commons.wikimedia.org/wiki/File:Flowing-water-100019.ogg\nSolo frog: Ammoniumnitrat, public domain, audio extracted from https://commons.wikimedia.org/wiki/File:Frosch.ogv\nChorus: Dimitǎr Boevski, Pelophylax ridibundus at Mali lag, Botevgrad, Bulgaria.ogg (2017), CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ ; original audio unchanged. Source: https://commons.wikimedia.org/wiki/File:Pelophylax_ridibundus_at_Mali_lag,_Botevgrad,_Bulgaria.ogg\n',encoding='utf-8')
print(json.dumps(manifest[-1]),flush=True)
