"""Dynamic archive model tests. CPU/PIC abstraction, optional codec acceleration.
No third-party ROM or snapshot data used.
"""
from test_dansnap import *
from reference_codec import pack,unpack
from functools import lru_cache
pack=lru_cache(None)(pack)
POOL=[5,6,7,*range(22,88)]
import struct,zlib

def snapshot(seed,rawblocks=0):
 rng=random.Random(seed)
 raw=bytearray(b''.join(rng.randbytes(4096) if j<rawblocks else bytes([(j+seed)%251+1])*4096 for j in range(36)))
 raw[0x3fea:0x3fec]=bytes([22,0xc8]);raw[0x3ffc:0x3fff]=b'MLD';raw[0x4000]=1
 return bytes(raw)
def catalog(f):
 valid=[]
 for s in (20,21):
  a=s*4096;b=bytearray(f[a:a+4096]);c=int.from_bytes(b[8:12],'little');b[8:12]=b'\xff'*4
  if b[:4]==b'DSA5' and zlib.crc32(b)==c:valid.append((s,b))
 if not valid:return None,[]
 if len(valid)==2 and (valid[1][1][4]-valid[0][1][4])%256==255:valid.reverse()
 s,b=valid[-1]
 entries=[]
 for i in range(b[5]):
  a=16+56*i;n=b[a];name=b[a+1:a+17].decode().strip()
  mp=list(b[a+17:a+17+n])
  entries.append((name,mp))
 return s,entries
def raw_from(f,entry):
 name,mp=entry
 blob=b''.join(f[s*4096:(s+1)*4096] for s in mp)
 size=sum(struct.unpack('<36H',blob[4:76]))
 return unpack(blob[4:76]+blob[:4],blob[76:76+size])
def op(f,key,slot=1,name="PRUEBA",fast=True):
 c=Cpu(f,key,slot,name,boot=True);c.fast_codec=fast;result=c.run()
 print('op',key,slot,name,result,sorted(c.writes),flush=True);return c
def text_at(c,row,col,msg):
 for i,ch in enumerate(msg):
  pos=0x4000+(row//8)*0x800+(row%8)*32+col+i
  font=p.z.labels['font']+(ord(ch)-32)*8
  assert bytes(c.mem[pos+j*256] for j in range(8))==bytes(c.mem[font:font+8]),(row,col,msg,i)
def check_space(c,used):
 text_at(c,1,8,f'{used*4:03}');text_at(c,1,22,f'{(69-used)*4:03}')
def seed_catalog(f,entries,sector=20,generation=1):
 b=bytearray(b'\xff'*4096);b[:4]=b'DSA5';b[4]=generation;b[5]=len(entries)
 for i,(name,mp,raw) in enumerate(entries):
  table,payload=pack(raw);blob=table[72:]+table[:72]+payload;assert (len(blob)+4095)//4096==len(mp)
  a=16+56*i;b[a]=len(mp);b[a+1:a+17]=name.encode().ljust(16);b[a+17:a+17+len(mp)]=bytes(mp)
  data=blob.ljust(len(mp)*4096,b'\xff')
  for j,s in enumerate(mp):f[s*4096:(s+1)*4096]=data[j*4096:(j+1)*4096]
 b[8:12]=zlib.crc32(b).to_bytes(4,'little');f[sector*4096:(sector+1)*4096]=b

