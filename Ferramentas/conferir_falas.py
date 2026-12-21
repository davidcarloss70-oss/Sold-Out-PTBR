from pathlib import Path
import json, struct, re
import sys
r=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
src=r/'ROM/Sold Out (Japan).bin'
f=src.open('rb')
def read(l,n):
 f.seek(l*2352)
 return b''.join(f.read(2352)[24:2072] for _ in range((n+2047)//2048))[:n]
files={}
def rec(b,path=''):
 l,n=struct.unpack_from('<I4xI',b,2)
 if not b[25]&2:files[path]=(l,n);return
 data=read(l,n);i=0
 while i<n:
  if not data[i]:i+=2048-i%2048;continue
  a=data[i:i+data[i]];i+=len(a)
  if a[33]>1:rec(a,path+'/'+a[33:33+a[32]].decode().split(';')[0])
rec(read(16,2048)[156:])
def get(k):return read(*files[k])
exe=get('/SLPS_005.97')
import unicodedata
chars=unicodedata.normalize('NFKC',exe[0x7c4a4:0x7c648].decode('cp932').replace('”','"').replace('…','…').replace('…','~'))
enc={ch:bytes([i%21,i//21]) for i,ch in enumerate(chars) if ch.isascii() and ch.isalnum()}
enc.update({' ':bytes(2),'|':b'\x02\xfd','ã':b'\x14\x08','?':b'\x12\x02','!':b'\x11\x02','.':b'\x13\x03'})
enc.update({'@':bytes([0,252]),'#':bytes([1,252]),'$':bytes([2,252])})
enc[',']=bytes([20,2])

for ch,(x,y) in zip('áéíóúçêôâàõ',[(20,12)]+[(i,15) for i in range(16,21)]+[(i,14) for i in range(16,21)]):
 enc[ch]=bytes([x,y])
def frase(v):
 partes=re.split(r'(\{[0-9a-fA-F]{4}\})',v)
 return b''.join(bytes.fromhex(x[1:-1]) if x.startswith('{') else b''.join(enc[c] for c in x) for x in partes)

original=f
traduzido=(r/'Edicoes/Sold-Out-PTBR.bin').open('rb')
d=json.loads((r/'Textos/dialogos.json').read_text('utf8'))
soma=0
for k in ['TALK']+['TW/B%02d'%i for i in range(1,21)]:
 path='/RC/G/'+k+'.RC'
 f=original
 c=get(path)
 f=traduzido
 novo=get(path)
 fim=2048+int.from_bytes(c[4:8],'little')
 i=2048
 total=0
 while i<fim:
  p=c.find(b'\x11\x06',i,fim)
  if p<0:break
  i=p+2
  if p%2:continue
  q=next((j for j in range(p,fim,2) if c[j:j+2]==b'\xff\xff'),None)
  if not q or q-p>=4000:continue
  i=q+2
  v=frase(d[k][f'{p:x}'])
  a=novo[p:q]
  ok=a==v.ljust(q-p,b'\xff') or v.endswith(b'\x02\xfd') and a==v[:-2]+bytes(q-p-len(v))+v[-2:]
  if not ok:raise ValueError((k,hex(p)))
  total+=1
 if k=='TALK' and total!=610:raise ValueError(total)
 print(k,total)
 soma+=total
print('Falas conferidas',soma)
