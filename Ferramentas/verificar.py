import hashlib,struct
from pathlib import Path
import sys
r=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
b=(r/'Patches/Sold-Out-PTBR.ppf').read_bytes()
assert b.startswith(b'PPF30') and not any(b[56:60])
i=60
h=hashlib.sha256()
with (r/'ROM/Sold Out (Japan).bin').open('rb') as f:
 while i<len(b):
  pos,n=struct.unpack_from('<QB',b,i);i+=9
  assert pos>=f.tell() and n and i+n<=len(b)
  while f.tell()<pos:
   chunk=f.read(min(1048576,pos-f.tell()))
   assert chunk
   h.update(chunk)
  h.update(b[i:i+n]);f.seek(n,1);i+=n
 while chunk:=f.read(1048576):h.update(chunk)
assert h.digest()==hashlib.file_digest((r/'Edicoes/Sold-Out-PTBR.bin').open('rb'),'sha256').digest()
print('PPF OK',len(b),h.hexdigest())
