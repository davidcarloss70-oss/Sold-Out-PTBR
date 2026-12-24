from pathlib import Path
import json,struct,hashlib,shutil
import sys
r=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
src=r/'ROM/Sold Out (Japan).bin'
sha='867acdf6fbc1db8ac2b1612802d0af74889ab9ce7a19879f16af1fc802d490a1'
if hashlib.file_digest(src.open('rb'),'sha256').hexdigest()!=sha:raise ValueError('Disco diferente de SLPS-00597')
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
b=get('/RC/G/TSR.RC')
def dec(a):
 v=''
 for x,y in zip(a[::2],a[1::2]):
  if y&63<10 and x<=20:v+=unicodedata.normalize('NFC',chars[(y&63)*21+x]+{0:'',128:'\u3099',64:'\u309a'}.get(y&192,''))
  elif y==253:v+='|'
  else:v+='?'
 return v
def records(b):
 for i in range(0,struct.unpack_from('<I',b,2048)[0],4):
  p=2048+struct.unpack_from('<I',b,2048+i)[0]
  n=struct.unpack_from('<H',b,p+4)[0]
  yield i//4,p,n
def banco(b):
 for i,p,n in records(b):
  first=struct.unpack_from('<I',b,p)[0]+2048
  if not p+8<=first<=p+512:continue
  h=b[first:2048+struct.unpack_from('<I',b,p+4)[0]]
  if len(h) not in (10,22):continue
  for j in range(p+4,first,4):
   q=2048+struct.unpack_from('<I',b,j)[0]
   e=next((x for x in range(q,min(q+1500,len(b)),2) if b[x:x+2]==b'\xff\xff'),q)
   if e>q:yield f'{i}.{(j-p)//4-1}',q,(e-q)//2,h,dec(b[q:e])
F={};B={};T={}
for i in range(256):
 j=(i<<1)^(0x11d if i&128 else 0)
 F[i]=j;B[i^j]=i
 x=i
 for _ in range(8):x=(x>>1)^(0xd8018001 if x&1 else 0)
 T[i]=x
def ecc(data,m,n,mult,inc):
 out=bytearray(2*m)
 for k in range(m):
  i=(k>>1)*mult+(k&1)
  a=b=0
  for _ in range(n):
   x=data[i];i=(i+inc)%(m*n)
   a=F[a^x];b^=x
  a=B[F[a]^b]
  out[k]=a;out[k+m]=a^b
 return out
def fix(s):
 assert s[15]==2 and not s[18]&32 and s[16:20]==s[20:24]
 v=0
 for x in s[16:2072]:v=(v>>8)^T[(v^x)&255]
 struct.pack_into('<I',s,2072,v)
 head=s[12:16];s[12:16]=bytes(4)
 s[2076:2248]=ecc(s[12:],86,24,2,86)
 s[2248:]=ecc(s[12:],52,43,86,88)
 s[12:16]=head
 return s

t=json.loads((r/'Textos/pt-BR.json').read_text('utf8'))
enc={ch:bytes([i%21,i//21]) for i,ch in enumerate(chars) if ch.isascii() and ch.isalnum()}
enc.update({' ':bytes(2),'|':b'\x02\xfd','ã':b'\x14\x08','?':b'\x12\x02','!':b'\x11\x02','.':b'\x13\x03'})
enc.update({'@':bytes([0,252]),'#':bytes([1,252]),'$':bytes([2,252])})
enc[',']=bytes([20,2])
novo=bytearray(b)
# Fonte de 4 bits, 12 x 16. Copiar o a e acrescentar o til.
for y in range(16):
 dest=0xa220+(128+y)*128+120
 orig=0xa220+(112+y)*128
 novo[dest:dest+6]=b[orig:orig+6]
for y,row in enumerate(['   11  1    ','  1  11     ']):
 for x,c in enumerate(row):
  if c=='1':novo[0xa220+(130+y)*128+120+x//2]|=1<<((x%2)*4)
# Células livres na página de fonte TIM, 12 x 16 pixels por letra.
import unicodedata as ud
def pixel(x,y):
 p=0xa220+y*128+x//2
 return (novo[p]>>((x%2)*4))&15
def tinta(x,y,v):
 p=0xa220+y*128+x//2
 shift=(x%2)*4
 novo[p]=(novo[p]&~(15<<shift))|(v<<shift)
def acento(ch,u,v):
 base,sinal=ud.normalize('NFD',ch)
 sx,sy=enc[base]
 assert not any(pixel(u*12+x,v*16+y) for x in range(12) for y in range(16))
 for y in range(16):
  for x in range(12):
   if base=='i' and y<6:continue
   tinta(u*12+x,v*16+y,pixel(sx*12+x,sy*16+y))
 marcas={'́':[(6,2),(7,2),(5,3),(6,3),(4,4),(5,4)],'̀':[(4,2),(5,3),(6,4)],'̂':[(4,4),(5,3),(6,2),(7,3),(8,4)],'̃':[(3,4),(4,3),(5,3),(6,4),(7,4),(8,3)],'̧':[(5,13),(6,14),(5,15),(4,15)]}
 for x,y in marcas[sinal]:tinta(u*12+x,v*16+y,1)
 enc[ch]=bytes([u,v])
for ch,(x,y) in zip('áéíóúçêôâàõ',[(20,12)]+[(i,15) for i in range(16,21)]+[(i,14) for i in range(16,21)]):
 acento(ch,x,y)
# Letras do menu de gestão. A primeira palavra é compartilhada por duas opções.
abc={'A':[14,17,17,31,17,17,17],'B':[30,17,17,30,17,17,30],'C':[15,16,16,16,16,16,15],'D':[30,17,17,17,17,17,30],'E':[31,16,16,30,16,16,31],'F':[31,16,16,30,16,16,16],'G':[15,16,16,23,17,17,15],'I':[14,4,4,4,4,4,14],'L':[16,16,16,16,16,16,31],'M':[17,27,21,21,17,17,17],'N':[17,25,25,21,19,19,17],'O':[14,17,17,17,17,17,14],'P':[30,17,17,30,16,16,16],'R':[30,17,17,30,20,18,17],'S':[15,16,16,14,1,1,30],'T':[31,4,4,4,4,4,4],'U':[17,17,17,17,17,17,14],'V':[17,17,17,17,17,10,4],'X':[17,17,10,4,10,17,17],'0':[14,17,19,21,25,17,14],'1':[4,12,4,4,4,4,14],' ':[0]*7}
def rotulo(x,y,w,s):
 for i in range(w):
  for j in range(16):tinta(x+i,y+j,0)
 for i,ch in enumerate(s):
  for j,k in enumerate([0,1,1,2,3,4,4,5,5,6]):
   for col in range(5):
    if abc[ch][k]&(16>>col):
     u=x+2+i*(7 if len(s)*7<=w else 6)+col
     tinta(u+1,y+4+j,11)
     tinta(u,y+3+j,1)
rotulo(72,160,48,'OPCOES')
for i,j in [(18,13),(19,14),(18,15),(17,15),(24,1),(25,0),(26,1),(27,1),(28,0)]:tinta(72+i,160+j,1)
rotulo(120,160,58,'DIVULGAR')
rotulo(96,208,124,'NOVA SEMANA')
rotulo(0,224,106,'VISITAR A CIDADE')
rotulo(0,240,36,'VER')
rotulo(36,240,46,'TOP 10')
rotulo(84,240,56,'BANDA')
reg={k:(p,n,h) for k,p,n,h,s in banco(b)}
for k,v in t.items():
 p,n,h=reg[k]
 assert len(v)<=n and max(map(len,v.split('|'))) < h[6],(k,v,n)
 novo[p:p+2*n]=b''.join(enc[ch] for ch in v).ljust(2*n,b'\xff')
for k in ('6.0','6.1','6.2'):
 p,n,h=reg[k]
 novo[p+2*n-16:p+2*n-2]=b''.join(enc[ch] for ch in 'Tipo OK')
ptr=list(records(b))[6][1]+4
novo[ptr:ptr+8]=b[ptr+4:ptr+8]+b[ptr:ptr+4]
assert len(novo)==len(b)
ed=r/'Edicoes';ed.mkdir(exist_ok=True)
dest=ed/'Sold-Out-PTBR.bin'
tmp=dest.with_suffix('.tmp')
if not tmp.exists() or hashlib.file_digest(tmp.open("rb"),"sha256").hexdigest()!=sha:shutil.copyfile(src,tmp)
patch=bytearray(b'PPF30\x02'+b'Sold Out PT-BR SLPS-00597'.ljust(50)+bytes(4))
intro=json.loads((r/'Textos/jennifer.json').read_text('utf8'))
assert len(intro)==12 and all(len(v.split('|'))<=3 and max(map(len,v.split('|')))<=22 for v in intro)
bloco=bytes.fromhex('030a02fd').join(b''.join(enc[x] for x in v) for v in intro)
assert len(bloco)<=0x182a-0x128e
edits=[('/RC/G/TSR.RC',b,novo)]
for z in range(5):
 k=f'/RC/G/RM/R0{z}.RC'
 antes=get(k)
 depois=bytearray(antes)
 depois[0x128e:0x182a]=bloco.ljust(0x182a-0x128e,b'\xff')
 for p,end,v in [(0x2fae,0x2fcc,' Repetir tudo?|'),(0x2fce,0x2fe0,' OK| Não|'),(0x2fe2,0x2ff6,' Entendi!|')]:
  raw=b''.join(enc[x] for x in v)
  assert len(raw)<=end-p
  depois[p:end]=raw.ljust(end-p,b'\xff')
 edits.append((k,antes,depois))
import re
def frase(v):
 partes=re.split(r'(\{[0-9a-fA-F]{4}\})',v)
 return b''.join(bytes.fromhex(x[1:-1]) if x.startswith('{') else b''.join(enc[c] for c in x) for x in partes)
def controles(buf):
 return [buf[i:i+2] for i in range(0,len(buf),2) if buf[i+1]>=252 and buf[i:i+2]!=b'\x02\xfd' or buf[i:i+2]==b'\x03\x0a']
def aplicar(data,p,v):
 q=next(i for i in range(p,len(data),2) if data[i:i+2]==b'\xff\xff')
 raw=frase(v)
 assert len(raw)<=q-p,(hex(p),v,len(raw)//2,(q-p)//2)
 assert controles(raw)==controles(data[p:q]),(hex(p),v)
 if raw.endswith(b'\x02\xfd') and (p in (0xdc0,0xd0a,0x2cd8,0x2f70) or (q+2 in (0x2faa,0x30ce,0x31ba,0x3904,0x3950,0x3b06,0x3f5e,0x3fee,0x41f4,0x2d78,0x4c8e,0x4f54,0x23dc,0x2868,0x29b8,0x2a0e,0x1ab0,0x1c8e,0x182a,0x2028,0x1d8e,0x1e84,0x15b6)) or data[q+2:q+10]==bytes.fromhex('00000505010402fd') or q-p-len(raw)<=20 or b'\x00\xff' in raw):
  raw=raw[:-2]+bytes(q-p-len(raw))+raw[-2:]
 data[p:q]=raw.ljust(q-p,b'\xff')

# Textos de lançamento e bilheteria com variáveis do jogo.
for j in range(3):
 logo='{0%d' % (6+j)+'fd}'
 banda='{0%d' % (2+j)+'fc}'
 aplicar(novo,reg[f'43.{j}'][0],'  '+logo+'|      '+banda+'|  NOVO CD!{030a}')
 cab=logo+'|    '+banda+'|Show {09fc}'
 aplicar(novo,reg[f'45.{j}'][0],cab+'{030a}')
 aplicar(novo,reg[f'45.{j+4}'][0],cab+'|Púb {0afc}|Y {0bfc}0000{030a}')
for k in ('45.3','45.7','43.3'):
 aplicar(novo,reg[k][0],'Banda mudou|'+('CD' if k=='43.3' else 'Show')+' cancelado{030a}')
aplicar(novo,reg['44.0'][0],' Selo   {0cfc}| Banda  {05fc}| Faixa {09fc}| Vendas {0afc}| Ienes {0bfc}0000')
for p,v in {0x17d8:'Holding On',0x17ee:'Last Tear',0x1818:'Sit Back',0x1840:'Give Me',0x1858:'If We Ever Meet',0x187e:'Living for...',0x18a0:'Love That...',0x18ce:'Brown Eyed Rose',0x610a:'Sharira',0x611e:'Boo Town',0x6134:'Bonny',0x60d2:'Air S.',0x60f2:'Domo'}.items():
 aplicar(novo,p,v)
for p,v in json.loads((r/'Textos/repertorio.json').read_text('utf8')).items():
 aplicar(novo,int(p,16),v)
aplicar(novo,0x18f4,'|{04ff}Faixa atual{00ff}')
for i in range(2):
 aplicar(novo,reg[f'56.{i}'][0],' Voz   {09fc}| Guit  {0afc}| Baixo {0bfc}| Bateria {0cfc}| Faixa {0dfc}| '+('Local' if i==0 else 'Selo')+' {0efc}')
aplicar(novo,reg['56.2'][0],' Show {09fc}| Faixa {0afc}| Falta {0bfc}| Selo {0cfc}| Faixa {0dfc}| Falta {0efc}')
falas=json.loads((r/'Textos/dialogos.json').read_text('utf8'))
escolha=bytes.fromhex('0505010402fd000001040104030402fdffff')
total=0
for i in range(1,21):
 k=f'TW/B{i:02}'
 falas.setdefault(k,{})
# Tutorial de shows. Preserva pausas, ícones, páginas e ponteiros.
def instrumento(nome,lado):
 return [nome+'|Segure '+lado+' e use %%%.~','Uma ação por botão.~',
         '% Andar~|% Especial 1~|% Especial 2~',
         'São três movimentos.|Anime a plateia!']
aulas=[
 ['Controle os músicos!~',
  'Você controla~|voz, ~guitarra ~e baixo.~|A bateria toca sozinha.~',
  'Segure a direção e use| % % % %.~',
  'Voz  Cima %%%%~|Guitarra  Direita %%%~|Baixo  Esquerda %%%~',
  'A ação depende do botão|e do músico.~',
  'Teste vários músicos!~','Você também controla|os efeitos do palco.~',
  'Use L1, L2, R1 e R2|para ativar os efeitos.~',
  'Siga o ritmo e anime|a plateia!'],
 ['Voz|Segure cima e use %%%%.~','Uma ação por botão.~',
  '% Animar~|% Andar~','% Especial 1~|% Especial 2~',
  'São quatro movimentos.|Anime a plateia!'],
 instrumento('Guitarra','direita'),instrumento('Baixo','esquerda'),
 ['Cada palco tem efeitos|diferentes.~','Use os botões|L1, L2, R1 e R2.~',
  'Teste em várias casas!']]
sep=bytes.fromhex('00fd01fd')
for inicio,fim,paginas in zip([0x70c8,0x74b8,0x768e,0x7824,0x79ba],[0x74b6,0x768c,0x7822,0x79b8,0x7ab4],aulas):
 partes=b[inicio:fim].split(sep)
 assert len(partes)==len(paginas)+1
 saida=[partes[0]]
 for orig,pt in zip(partes[1:],paginas):
  pausas=re.findall(rb'(?:.\xfe\x00\xfe)+',orig,re.S)
  icones=re.findall(rb'\x03\xff.\x09\x00\xff',orig,re.S)
  linha=bytearray()
  for ch in pt:
   linha.extend(pausas.pop(0) if ch=='~' else icones.pop(0) if ch=='%' else enc[ch])
  assert not pausas and not icones
  saida.append(bytes(linha))
 raw=sep.join(saida)+bytes.fromhex('030a')
 assert len(raw)<=fim-inicio,(inicio,len(raw),fim-inicio)
 novo[inicio:fim]=raw.ljust(fim-inicio,b'\xff')

# TSR 53. Campos de nomes e valores, cor e fim de linha ficam intactos.
for inicio,fim,legenda in [(0x69c0,0x69f0,'  Agência  Jogador Y 10k'),
                           (0x6a00,0x6a10,'  Livre '),
                           (0x6a1a,0x6a26,'Lotado'),
                           (0x6a30,0x6a42,'Erro Mem.')]:
 raw=frase(legenda)
 assert len(raw)==fim-inicio
 novo[inicio:fim]=raw
for p,v in [(0x6d76,'   Sem shows ainda'),(0x6d9c,'   Sem CDs ainda'),(0x6dc2,'   Nenhuma banda'),(0x6dec,'Sem planos')]:
 aplicar(novo,p,v)
# Os bancos 11 e 71 repetem a mesma lista. Reaproveite as duas áreas
# e redirecione as duas séries de ponteiros para cada nome latino.
for base in (0xecc,0x7e5c):novo[base:base+8]=frase('MIKE')
artistas=['FLASH','JUDI','CRYSTAL','KENJI','ROBINSON','STEVE','EDGE','BOBBY','NAOMI','B.BRUCE','SHERRY','C.JORDAN','JACKSON','HIRO','AXEL','STEWART','JULIA','MARSHALL','TANAKA']
for i in (11,71):
 inicio=reg[f'{i}.0'][0]
 ultimo,n,_=reg[f'{i}.18']
 cursor=inicio
 for j in (range(10) if i==11 else range(10,19)):
  raw=frase(artistas[j])+b'\xff\xff'
  assert cursor+len(raw)<=ultimo+2*n+2
  novo[cursor:cursor+len(raw)]=raw
  for idx in (11,71):
   base=list(records(b))[idx][1]
   struct.pack_into('<I',novo,base+4+4*j,cursor-2048)
  cursor+=len(raw)
for k in ('38.8','38.16','38.21'):
 p,n,h=reg[k]
 aplicar(novo,p,'       {01fc} Ltda')
for z in range(3):
 p,n,h=reg[f'28.{z}']
 aplicar(novo,p,'Banda {'+'0'+str(2+z)+'fc}|Logo |{0'+str(6+z)+'fd}{00ff}|          | Confirmar?|   Sim Não')
for _,_,buf in edits[1:6]:
 assert buf[0xdd8:0xddc]==bytes.fromhex('f2050100')
 assert 0x128e+len(bloco)+2<=0x17ec
 struct.pack_into('<I',buf,0xdd8,0x10000+0x17ec-2048)
 struct.pack_into('<h',buf,0xdde,44)
 struct.pack_into('<H',buf,0xde2,9)
 opcoes=frase(' Falar   Demitir')+b'\xff\xff'
 buf[0x17ec:0x17ec+len(opcoes)]=opcoes
for p,v in falas.get('TSR',{}).items():aplicar(novo,int(p,16),v)
for k,lista in falas.items():
 if k=='TSR':continue
 if k.startswith('RM/'):
  for _,_,buf in edits[1:6]:
   for p,v in lista.items():aplicar(buf,int(p,16),v)
  continue
 path='/RC/G/'+k+'.RC'
 ori=get(path)
 assert ori[0]==7
 buf=bytearray(ori)
 for p,v in lista.items():aplicar(buf,int(p,16),v)
 contrato=bytes.fromhex('0000041705170c04000602fd0000041705170b040005010402fdffff')
 total+=buf.count(contrato)
 buf=buf.replace(contrato,frase(' Aceito| Não|')+b'\xff\xff')
 assert len(buf)==len(ori)
 total+=buf.count(escolha)
 buf=buf.replace(escolha,frase('OK| Não|')+b'\xff\xff')
 if buf!=ori:edits.append((path,ori,buf))
print('Opções:',total)
# Botão inicial na textura de 8 bits.
k='/RC/G/TITLE.RC'
ori=get(k)
buf=bytearray(ori)
for j in range(16):
 linha=0x13220+j*256+80
 buf[linha:linha+84]=bytes(84)
for i,ch in enumerate('APERTE START'):
 for j,mask in enumerate([0,0,1,1,2,3,3,4,5,5,6,6]):
  for col in range(5):
   if abc[ch][mask]&(16>>col):
    pos=0x13220+(j+2)*256+80+i*7+(11-j)//6+col
    buf[pos+256]=1
    buf[pos]=2
edits.append((k,ori,buf))
# Rótulos em texturas TIM. O desenho usa índices das paletas do jogo.
abc.update({'W':[17,17,17,21,21,21,10],'H':[17,17,17,31,17,17,17],'J':[7,2,2,2,2,18,12],'Q':[14,17,17,17,21,18,13],'Y':[17,17,10,4,4,4,4],'Z':[31,1,2,4,8,16,31],'?':[14,17,1,2,4,0,4]})
# Cabeçalhos compactos da interface, com o fundo original da faixa.
mini=dict(zip('ABCDEGIJLMNORSTUVX',[
 '25755','65656','34443','65556','74647','34553','72227','11152','44447',
 '57755','57775','25552','65655','34216','72222','55557','55552','55255']))
for x,y,w,label in [(63,176,29,'SISTEMA'),(123,176,50,'AVISO'),(181,176,36,'RECORDES'),
                    (1,192,36,'LISTA'),(63,192,27,'CAIXA'),(123,192,26,'DATA'),(3,208,27,'AJUDA')]:
 for j in range(6 if y==208 else 5):
  for i in range(w):
   k=i-(w-len(label)*4+1)//2
   on=0<=k<4*len(label) and k%4<3 and int(mini[label[k//4]][min(j,4)])&(4>>(k%4))
   tinta(x+i,y+j,1 if on else 5)
def textura(nome):
 global buf
 k='/RC/G/'+nome+'.RC'
 ori=get(k)
 buf=bytearray(ori)
 edits.append((k,ori,buf))
def texto(o,x,y,w,h,s,cor,fundo=None,alinha=False):
 import unicodedata as ud
 bits=4 if buf[o+4]==8 else 8
 a=o+20+struct.unpack_from('<I',buf,o+8)[0]
 stride=struct.unpack_from('<H',buf,a-4)[0]*2
 def put(u,v,c):
  assert 0<=u<w and 0<=v<h,(s,u,v)
  off=a+(y+v)*stride+(x+u)*bits//8
  if bits==8:buf[off]=c
  else:
   n=((x+u)%2)*4
   buf[off]=(buf[off]&~(15<<n))|(c<<n)
 for j in range(h):
  base=fundo if fundo is not None else buf[a+stride*(y+j)+x+w]
  for i in range(w):put(i,j,base)
 dx=min(8,(w+1)//len(s))
 assert dx>=6,s
 x0=0 if alinha else (w-dx*len(s)+1)//2
 top=(h-7)//2
 for i,ch in enumerate(s):
  letra=ud.normalize('NFD',ch)
  x1=x0+dx*i
  for j,mask in enumerate(abc[letra[0]]):
   for col in range(5):
    if mask&(16>>col):put(x1+col,top+j,cor)
  if len(letra)>1:
   for u,v in {'́':[(2,-1),(3,-2)],'̃':[(1,-1),(2,-2),(3,-1),(4,-2)],'̧':[(2,7),(1,8)],'Ê':[],'̂':[(1,-1),(2,-2),(3,-1)]}[letra[1]]:put(x1+u,top+v,cor)
textura('SYUSHI')
texto(0x2000,54,32,127,14,'BALANÇO',195,alinha=True)
for x,y,w,h,s in [(55,48,26,31,'ENT'),(55,97,27,30,'SAI'),(82,48,64,15,'SHOWS'),(82,64,64,15,'CDS'),(56,80,89,14,'RECEITA'),(83,97,62,14,'SALÁRIOS'),(83,112,62,15,'DESPESAS'),(56,128,89,14,'GASTOS'),(56,145,89,14,'RESULTADO'),(56,160,89,15,'SALDO ANT'),(56,177,89,15,'TOTAL')]:
 texto(0x2000,x,y,w,h,s,195,buf[0x2220+(y+1)*256+150])
textura('PSEL')
texto(0x15000,22,19,123,28,'QUEM É VOCÊ?',219)
for x,y,w,s in [(121,17,65,'PAÍS'),(124,43,30,'IDADE'),(207,43,28,'SEXO'),(126,63,66,'NASCIMENTO'),(126,81,78,'SANGUE'),(126,99,77,'ALTURA PESO'),(30,120,81,'VOZ')]:
 texto(0x25000,x,y,w,16,s,13,5,True)
for y,s in [(106,'SEU NOME'),(146,'EMPRESA')]:texto(0x49800,5,y,98,14,s,13,1,True)
abc['K']=[17,18,20,24,20,18,17]
for y,s in [(136,'SOUL COM VOZ POTENTE'),(152,'POP COM VOZ CRISTALINA'),(176,'ROCK COM VOZ FORTE'),(200,'ROCK COM VOZ ROUCA'),(224,'POP ROCK COM VOZ AGUDA')]:
 texto(0x2d800,8,y,240,16,s,14,15,True)
for x,y,w,s in [(8,40,47,'EUA'),(70,40,38,'MASC'),(146,72,52,'FEM'),(96,72,31,'RU'),(104,104,45,'JAPÃO'),(96,56,39,'ITÁLIA')]:
 texto(0x2d800,x,y,w,16,s,14,15,True)
textura('BANDNAME')
for x,y,w,h,s in [(36,5,88,15,'INTEGRANTES'),(5,50,72,15,'VOZ'),(5,66,72,15,'GUITARRA'),(5,82,72,15,'BAIXO'),(5,98,72,15,'BATERIA'),(8,132,83,15,'EMPRESA'),(8,161,83,14,'BANDA')]:
 texto(0x21800,x,y,w,h,' ' if x==5 else s,12,1)
 if x==5: texto(0x21800,x,y,52,h,{'GUITARRA':'GUIT','BATERIA':'BATER'}.get(s,s),12,1)
# Cartazes de publicidade, versões completas e reduzidas.
abc['K']=[17,18,20,24,20,18,17]
shows=['VENDA ANTECIPADA','PANFLETOS','CARTAZES NA RUA','GUIA DA CIDADE','REVISTA MUSICAL','DIVULGAÇÃO NA RUA','JORNAIS E REVISTAS','ANÚNCIO NO RÁDIO','ANÚNCIO NA TV']
cds=['CRÍTICA EM REVISTA','CARTAZES E BRINDES','ENTREVISTA','GUIA DA CIDADE','REVISTA MUSICAL','JORNAIS E REVISTAS','ANÚNCIO NO RÁDIO','VIDEOCLIPE','ANÚNCIO NA TV','PARCERIA COM TV']
buf=next(data for path,orig,data in edits if path=='/RC/G/TW/B19.RC')
for o,labels,lim,cor in [(0x3c000,shows,9,62),(0x4a800,shows,3,62),(0x59000,cds,10,64),(0x65800,cds,5,64)]:
 texto(o,14,10,143,14,'DIVULGAR '+('SHOW' if labels is shows else 'CD'),cor,1,True)
 for i,s in enumerate(labels):
  y=25+i*16
  texto(o,17,y,141,15,s,cor,1,True)
  if i>=lim:
   a=o+20+struct.unpack_from('<I',buf,o+8)[0]
   pos=a+(y+7)*224+17
   buf[pos:pos+141]=bytes([4 if labels is shows else 2])*141
 texto(o,17,25+len(labels)*16,110,15,'CONCLUIR',cor,1,True)
# Legendas dos eventos de divulgação no quadro e na lista.
legendas=['VENDA ANTECIPADA','PANFLETAGEM','CARTAZES NA RUA','GUIA DA CIDADE','REVISTA MUSICAL','DIVULGAÇÃO NA RUA','AGENDA DO JORNAL','COMERCIAL DE RÁDIO','ANÚNCIO NA TV','CRÍTICA NA REVISTA','CARTAZES NAS LOJAS','ENTREVISTA','GUIA DA CIDADE','REVISTA MUSICAL','AGENDA DO JORNAL','COMERCIAL DE RÁDIO','GRAVANDO O CLIPE','COMERCIAL DE TV','PARCERIA NA TV']
for i,legenda in enumerate(legendas):
 textura(f'PR/PR{i:02}')
 o=0x12800
 a=o+20+struct.unpack_from('<I',buf,o+8)[0]
 pontos=[(j%256,j//256) for j,v in enumerate(buf[a:a+65536]) if not v]
 for centro in (True,False):
  grupo=[(x,y) for x,y in pontos if (137<=y<=152)==centro]
  if not grupo:continue
  xs,ys=zip(*grupo)
  texto(o,min(xs)-1,min(ys)-1,max(xs)-min(xs)+3,12,legenda,0,150)
# Bilhetes do mural, com a inclinação de cada papel.
for path,ori,buf in edits[1:6]:
 # Bilhete inclinado do escritório.
 tile=0x8d000 if path.endswith('R01.RC') else 0x8c800
 assert buf[tile+4]==9
 inicio=tile+20+struct.unpack_from('<I',buf,tile+8)[0]
 for i in range(61):
  for j in range(15):
   u=i-4
   ink=0<=u<54 and u%8<5 and 2<=j<13 and abc['REUNIAO'[u//8]][(j-2)*7//11]&(16>>(u%8))
   if (u-40,j) in [(0,1),(1,0),(2,0),(3,1),(4,0)]:ink=True
   buf[inicio+256*(24+j-round((i-30)*.12))+15+i]=234 if ink else 1
 o=0x9d800 if path.endswith('R01.RC') else 0x9d000
 assert buf[o:o+8]==bytes.fromhex('1000000008000000')
 a=o+20+struct.unpack_from('<I',buf,o+8)[0]
 def ponto(x,y,cor=None):
  p=a+128*y+x//2
  b=4*(x%2)
  if cor is None:return (buf[p]>>b)&15
  buf[p]=buf[p]&~(15<<b)|cor<<b
 for x,y,m,label in [(34,30,.14,'FALAR'),(88,29,-.05,'ENSAIO'),(145,29,.10,'SHOWS'),(203,32,-.13,'LANÇAR CD'),(34,89,.05,'FITAS'),(90,88,.14,'DESFAZER'),(146,88,.11,'TROCAR')]:
  for v in range(-10,19):
   for u in range(-25,26):
    i=x+u;j=y+v+round(m*u)
    if ponto(i,j) and all(ponto(i+dx,j+dy) for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)]):ponto(i,j,1)
  lines=['FIM DA','BANDA'] if label=='DESFAZER' else label.split()
  for j,line in enumerate(lines):
   for k,ch in enumerate(line):
    for row,mask in enumerate(abc['C' if ch=='Ç' else ch]):
     for col in range(5):
      if mask&(16>>col):
       u=6*k-3*len(line)+col
       v=row+(0 if len(lines)==1 else -6+j*11)
       ponto(x+u,y+v+round(m*u),15)
    if ch=='Ç':ponto(x+6*k-3*len(line)+2,y+2,15)
# Notícias e legendas do encerramento de uma banda.
textura('KAISAN_S')
for o,x,y,ink,bg in [(0x5000,21,167,11,0),(0x14800,16,167,11,0),(0x24000,24,179,3,188),(0x34800,7,160,234,224)]:
 texto(o,x,y,174,11,'A BANDA ACABOU EM SILÊNCIO',ink,bg)
textura('KAISAN_M')
for o,bg in [(0x32000,235),(0x42800,207),(0x53000,235)]:
 texto(o,0,180,186,11,'FIM DA BANDA VIRA NOTÍCIA',0,bg)
textura('KAISAN_L')
# Manchete ampliada na capa da revista.
for y in range(30):
 for x in range(120):
  col=(x-7)//3
  j=(y-5)//3
  aceso=0<=col<36 and col%6<5 and 0<=j<7 and abc['ACABOU'[col//6]][j]&(16>>(col%6))
  buf[0x3220+(y+89)*256+18+x]=79 if aceso else 160
with tmp.open('r+b') as g:
 for arquivo,b,novo in sorted(edits,key=lambda item: files[item[0]][0]):
  for i in range(0,len(b),2048):
   part=novo[i:i+2048]
   if part==b[i:i+2048]:continue
   off=(files[arquivo][0]+i//2048)*2352
   g.seek(off);s=bytearray(g.read(2352))
   assert fix(s[:])==s and s[24:2072]==b[i:i+2048]
   old=bytes(s);s[24:2072]=part
   g.seek(off);g.write(fix(s))
   j=24
   while j<2352:
    if s[j]==old[j]:j+=1;continue
    end=j+1
    while end<min(j+255,2352) and s[end:end+5]!=old[end:end+5]:end+=1
    chunk=s[j:end]
    patch+=struct.pack('<QB',off+j,len(chunk))+chunk
    j=end
 from porta import porta
 for off,old,s in porta(f,*files['/RC/STR/GAMEOVER.STR'],abc,fix):
  g.seek(off);g.write(s)
  for j in range(24,2352,255):
   chunk=s[j:j+255]
   if chunk!=old[j:j+255]:patch+=struct.pack('<QB',off+j,len(chunk))+chunk
f.close()
tmp.replace(dest)
dest.with_suffix('.cue').write_text('FILE "Sold-Out-PTBR.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n','ascii')
(r/'Patches').mkdir(exist_ok=True)
(r/'Patches/Sold-Out-PTBR.ppf').write_bytes(patch)
print(len(t),hashlib.file_digest(dest.open('rb'),'sha256').hexdigest())
