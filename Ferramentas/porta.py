import re,math,struct
from array import array
def swap(raw):
 a=array('H',raw);a.byteswap()
 return a.tobytes()
def bits(raw):
 return format(int.from_bytes(swap(raw),'big'),f'0{len(raw)*8}b')
def octets(s):
 return swap(int(s.ljust((len(s)+31)//32*32,'0'),2).to_bytes((len(s)+31)//32*4,'big'))

# VLC MPEG-1: sequência de zeros e magnitude de cada coeficiente.
VLC = {tuple(map(int,p.split(','))):v for p,v in (s.split(':') for s in
    "0,1:11 1,1:011 0,2:0100 2,1:0101 0,3:00101 4,1:00110 3,1:00111 7,1:000100 6,1:000101 1,2:000110 5,1:000111 2,2:0000100 9,1:0000101 0,4:0000110 8,1:0000111 13,1:00100000 0,6:00100001 12,1:00100010 11,1:00100011 3,2:00100100 1,3:00100101 0,5:00100110 10,1:00100111 16,1:0000001000 5,2:0000001001 0,7:0000001010 2,3:0000001011 1,4:0000001100 15,1:0000001101 14,1:0000001110 4,2:0000001111 0,11:000000010000 8,2:000000010001 4,3:000000010010 0,10:000000010011 2,4:000000010100 7,2:000000010101 21,1:000000010110 20,1:000000010111 0,9:000000011000 19,1:000000011001 18,1:000000011010 1,5:000000011011 3,3:000000011100 0,8:000000011101 6,2:000000011110 17,1:000000011111 10,2:0000000010000 9,2:0000000010001 5,3:0000000010010 3,4:0000000010011 2,5:0000000010100 1,7:0000000010101 1,6:0000000010110 0,15:0000000010111 0,14:0000000011000 0,13:0000000011001 0,12:0000000011010 26,1:0000000011011 25,1:0000000011100 24,1:0000000011101 23,1:0000000011110 22,1:0000000011111 0,31:00000000010000 0,30:00000000010001 0,29:00000000010010 0,28:00000000010011 0,27:00000000010100 0,26:00000000010101 0,25:00000000010110 0,24:00000000010111 0,23:00000000011000 0,22:00000000011001 0,21:00000000011010 0,20:00000000011011 0,19:00000000011100 0,18:00000000011101 0,17:00000000011110 0,16:00000000011111 0,40:000000000010000 0,39:000000000010001 0,38:000000000010010 0,37:000000000010011 0,36:000000000010100 0,35:000000000010101 0,34:000000000010110 0,33:000000000010111 0,32:000000000011000 1,14:000000000011001 1,13:000000000011010 1,12:000000000011011 1,11:000000000011100 1,10:000000000011101 1,9:000000000011110 1,8:000000000011111 1,18:0000000000010000 1,17:0000000000010001 1,16:0000000000010010 1,15:0000000000010011 6,3:0000000000010100 16,2:0000000000010101 15,2:0000000000010110 14,2:0000000000010111 13,2:0000000000011000 12,2:0000000000011001 11,2:0000000000011010 31,1:0000000000011011 30,1:0000000000011100 29,1:0000000000011101 28,1:0000000000011110 27,1:0000000000011111".split())}
AC = re.compile('000001[01]{16}|(?:'+'|'.join(VLC.values())+')[01]')
DC = [('00','01','10','110','1110','11110','111110','1111110','11111110'),
      ('100','00','01','101','110','1110','11110','111110','1111110')]
Q = [2,16,19,22,26,27,29,34,16,16,22,24,27,29,34,37,
     19,22,26,27,29,34,34,38,22,22,26,27,29,34,37,40,
     22,26,27,29,32,35,40,48,26,27,29,32,35,40,48,58,
     26,27,29,34,38,46,56,69,27,29,35,38,46,56,69,83]
Z = sorted(range(64),key=lambda i:(i//8+i%8,i if (i//8+i%8)%2 else -i))
C = [[math.cos((2*x+1)*u*math.pi/16)*(.5 if u else .5/math.sqrt(2))
      for x in range(8)] for u in range(8)]

def delta(d):
    n=abs(d).bit_length()
    return DC[1][n]+(format(d if d>0 else (1<<n)-1+d,'0%db'%n) if n else '')

def codificar(coef,q,corte):
    partes=[]
    anterior=0
    for i in range(1,64):
        valor=max(-511,min(511,round(coef[i]*8/(Q[Z[i]]*q))))
        if valor and abs(coef[i])>=corte:
            zeros=i-anterior-1
            codigo=VLC.get((zeros,abs(valor)))
            partes.append(codigo+str(int(valor<0)) if codigo else '000001'+format(zeros,'06b')+format(valor&1023,'010b'))
            anterior=i
    return ''.join(partes)+'10',len(partes)


def bloco(x,y,n,abc):
 # A placa se desloca até a porta fechar.
 left,right={54:(27,32),55:(22,31),56:(19,30),57:(16,30),58:(14,29),59:(13,29)}.get(n,(13,29))
 if left<=x<right and 12<=y<16:
  msg='VENDA' if n==54 else 'VENDE-SE';base=172;ink=18;cx=(left+right)*4;cy=112
 elif n>=85 and 3<=x<36 and 15<=y<20:
  msg='FIM DE JOGO';base=38;ink=38+min(n-84,12)*15;cx=156;cy=142
 else:return
 scale=1 if n<=56 else 2 if len(msg)==8 and n>=57 else 1 if len(msg)==8 else 3
 pix=[]
 for j in range(8):
  for i in range(8):
   u=(x*8+i-cx)//scale+3*len(msg)
   v=(y*8+j-cy+7)//2 if len(msg)==8 else (y*8+j-cy+10)//3
   on=0<=u<len(msg)*6 and 0<=v<7 and u%6<5 and abc[msg[u//6]][v]&(16>>(u%6))
   pix.append((ink if on else base)-128)
 linha=[[sum(pix[8*j+i]*v[i] for i in range(8)) for v in C] for j in range(8)]
 return [sum(linha[j][i%8]*C[i//8][j] for j in range(8)) for i in Z]

def frame(raw,n,abc,cap):
 s=bits(raw[8:]);pos=0;ref=[0]*3;out=[];prev=0;chrom=[0,0];count=0
 for i in range(1800):
  ch=min(i%6,2)
  dc=DC[int(ch==2)]
  start=pos
  m=next(j for j,p in enumerate(dc) if s.startswith(p,pos));pos+=len(dc[m])
  if m:
   v=int(s[pos:pos+m],2);ref[ch]+=v if v>=1<<(m-1) else v+1-(1<<m)
  pos+=m;ac=pos;num=0
  while not s.startswith('10',pos):
   pos=AC.match(s,pos).end();num+=1
  pos+=2
  if ch==2:
   x=i//90*2+i%2;y=i//6%15*2+(i%6-2)//2
   co=bloco(x,y,n,abc)
   val=ref[2];code=s[ac:pos]
   if co:
    val=round(co[0]/8);code,num=codificar(co,raw[4],15)
   out.extend((delta(val-prev),code));prev=val
  else:
   val=0 if n>=85 and 1<=i//90<=18 and 7<=i//6%15<=9 else ref[ch]
   d=val-chrom[ch];chrom[ch]=val
   m=abs(d).bit_length()
   out.append(DC[0][m]+(format(d if d>0 else (1<<m)-1+d,'0%db'%m) if m else ''))
   if n>=85 and 1<=i//90<=18 and 7<=i//6%15<=9:
    out.append('10');num=0
   else:out.append(s[ac:pos])
  count+=2+num
 data=struct.pack('<H',(count+63)//64*32)+raw[2:8]+octets(''.join(out)+s[pos:pos+10])
 assert len(data)<=cap,(n,len(data),cap)
 return data

def porta(f,l,n,abc,fix):
 abc['-']=[0,0,0,31,0,0,0]
 groups={}
 for i in range(l,l+n//2048):
  f.seek(i*2352);s=f.read(2352)
  if s[24:28]!=bytes.fromhex('60010180'):continue
  j,num,k,size=struct.unpack_from('<HHII',s,28)
  if k>=55:groups.setdefault(k,[]).append((i*2352,s))
 for k,secs in groups.items():
  size=struct.unpack_from('<I',secs[0][1],36)[0]
  raw=b''.join(s[56:2072] for _,s in secs)[:size]
  data=frame(raw,k-1,abc,len(secs)*2016)
  for j,(pos,old) in enumerate(secs):
   s=bytearray(old);struct.pack_into('<I',s,36,len(data));s[44:52]=data[:8]
   part=data[2016*j:2016*j+2016];s[56:56+len(part)]=part
   yield pos,old,fix(s)
