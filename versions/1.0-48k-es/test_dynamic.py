"""Dynamic archive model tests. CPU/PIC abstraction, optional codec acceleration.
No third-party ROM or snapshot data used.
"""
from test_dansnap import *
from reference_codec import pack,unpack
from functools import lru_cache
pack=lru_cache(None)(pack)
POOL=[5,6,7,*range(22,108)]
import struct,zlib

def snapshot(seed,rawblocks=0):
 rng=random.Random(seed)
 raw=bytearray(b''.join(rng.randbytes(4096) if j<rawblocks else bytes([(j+seed)%251+1])*4096 for j in range(16)))
 raw[0x3fea:0x3fec]=bytes([27,0xc3]);raw[0x3ffc:0x3fff]=b'MLD';raw[0x4000]=1
 return bytes(raw)
def catalog(f):
 valid=[]
 for s in (20,21):
  a=s*4096;b=bytearray(f[a:a+4096]);c=int.from_bytes(b[8:12],'little');b[8:12]=b'\xff'*4
  if b[:4]==b'DSA4' and zlib.crc32(b)==c:valid.append((s,b))
 if not valid:return None,[]
 if len(valid)==2 and (valid[1][1][4]-valid[0][1][4])%256==255:valid.reverse()
 s,b=valid[-1]
 entries=[]
 for i in range(b[5]):
  a=16+36*i;n=b[a];name=b[a+1:a+17].decode().strip()
  mp=list(b[a+17:a+17+n])
  entries.append((name,mp))
 return s,entries
def raw_from(f,entry):
 name,mp=entry
 blob=b''.join(f[s*4096:(s+1)*4096] for s in mp)
 size=sum(struct.unpack('<16H',blob[4:36]))
 return unpack(blob[4:36]+blob[:4],blob[36:36+size])
def op(f,key,slot=1,name="PRUEBA",fast=True):
 c=Cpu(f,key,slot,name,boot=True);c.fast_codec=fast;result=c.run()
 print('op',key,slot,name,result,sorted(c.writes),flush=True);return c
def text_at(c,row,col,msg):
 for i,ch in enumerate(msg):
  pos=0x4000+(row//8)*0x800+(row%8)*32+col+i
  font=p.z.labels['font']+(ord(ch)-32)*8
  assert bytes(c.mem[pos+j*256] for j in range(8))==bytes(c.mem[font:font+8]),(row,col,msg,i)
def check_space(c,used):
 text_at(c,1,8,f'{used*4:03}');text_at(c,1,22,f'{(89-used)*4:03}')
def seed_catalog(f,entries,sector=20,generation=1):
 b=bytearray(b'\xff'*4096);b[:4]=b'DSA4';b[4]=generation;b[5]=len(entries)
 for i,(name,mp,raw) in enumerate(entries):
  table,payload=pack(raw);blob=table[32:]+table[:32]+payload;assert (len(blob)+4095)//4096==len(mp)
  a=16+36*i;b[a]=len(mp);b[a+1:a+17]=name.encode().ljust(16);b[a+17:a+17+len(mp)]=bytes(mp)
  data=blob.ljust(len(mp)*4096,b'\xff')
  for j,s in enumerate(mp):f[s*4096:(s+1)*4096]=data[j*4096:(j+1)*4096]
 b[8:12]=zlib.crc32(b).to_bytes(4,'little');f[sector*4096:(sector+1)*4096]=b

if __name__=='__main__':
 # Actual unaccelerated Z80 codec + all directory/flash routines.
 f=setup();raw=snapshot(1);f[27*B:31*B]=raw
 c=op(f,1,name='REAL CODEC',fast=False);assert c.border==4;assert_result(c,'OPERACION OK');check_space(c,1)
 assert raw_from(f,catalog(f)[1][0])==raw
 f[27*B:31*B]=snapshot(2)
 c=op(f,2,fast=False);assert c.border==4 and f[27*B:31*B]==raw
 print('ACTUAL ENCODE/DECODE PASSED',flush=True)
 # Append 6 tiny records with actual directory/pack code, more than old 5 limit.
 for i in range(2,8):
  r=snapshot(i);f[27*B:31*B]=r;c=op(f,1,name=f'JUEGO {i}');assert c.border==4;check_space(c,i)
  assert raw_from(f,catalog(f)[1][-1])==r
 assert len(catalog(f)[1])==7
 c=op(f,2,slot=7);assert c.border==4 and f[27*B:31*B]==snapshot(7)
 # Largest possible incompressible snapshot; 17 sectors, exact 65536 length.
 r=snapshot(33,16);f[27*B:31*B]=r
 c=op(f,1,name='64K RAW');assert c.border==4;check_space(c,24)
 assert raw_from(f,catalog(f)[1][-1])==r
 f[27*B:31*B]=snapshot(12);c=op(f,2,slot=8);assert c.border==4 and f[27*B:31*B]==r
 # Delete two non-adjacent one-sector entries, then save two-sector archive.
 c=op(f,5,slot=2);assert c.border==4;check_space(c,23)
 c=op(f,5,slot=3);assert c.border==4;check_space(c,22)
 r2=snapshot(50,1);f[27*B:31*B]=r2
 c=op(f,1,name='FRAGMENTOS');assert c.border==4;check_space(c,24)
 assert catalog(f)[1][-1][1]==[6,22] and raw_from(f,catalog(f)[1][-1])==r2
 # Full-ish directory fixture: 5 x 17 + 3 x 1 = 88 allocated; 1 sector left.
 g=setup();large=snapshot(70,16);small=snapshot(71)
 entries=[(f'BIG{i}',POOL[i*17:(i+1)*17],large) for i in range(5)]
 entries += [(f'TINY{i}',[POOL[85+i]],small) for i in range(3)]
 seed_catalog(g,entries);g[27*B:31*B]=r2;before=bytes(g)
 c=op(g,1,name='NO CABE');assert c.border==2 and not c.writes and bytes(g)==before;check_space(c,88);assert_text(c,11,'NO CABE EN FLASH')
 # Fill last sector and refuse another before any flash write.
 g[27*B:31*B]=small;c=op(g,1,name='ULTIMA');assert c.border==4;check_space(c,89)
 before=bytes(g);c=op(g,1);assert c.border==2 and not c.writes and bytes(g)==before
 # Corrupted payload: no active writes.
 s,es=catalog(f);bad=es[-1][1][0];f[bad*4096+30]^=1;before=bytes(f)
 c=op(f,2,slot=len(es));assert c.border==2 and not c.writes and bytes(f)==before
 # Interrupted new catalogue: valid old survives. No destructive operation.
 g=setup();seed_catalog(g,[('VIEJA',[5],small)],20,255);seed_catalog(g,[('VIEJA',[5],small),('NUEVA',[6],small)],21,0)
 c=op(g,3);assert c.border==4;check_space(c,2)
 g[21*4096+8]^=1;c=op(g,3);assert c.border==4;check_space(c,1)
 # Corrupt both catalogues -> refuse.
 g[20*4096+8]^=1;c=op(g,1);assert c.border==3 and not c.writes
 print('ALL DYNAMIC TESTS PASSED',flush=True)
