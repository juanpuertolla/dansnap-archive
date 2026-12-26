"""Instruction-timed execution of emitted EAR polling + sync + bytes.
Nominal 3.5MHz, no bus contention, optional per-IN delay. Synthetic edges.
"""
import bisect
from test_dansnap import p
class RX:
 def __init__(self,widths,penalty=0):
  self.mem=bytearray(65536);self.mem[0xa000:0xa000+len(p.backup)]=p.backup
  self.t=0;self.a=self.b=self.c=self.d=self.e=self.h=self.l=0;self.z=self.carry=False
  self.stack=[];self.edges=[];q=0
  for x in widths:q+=x;self.edges.append(q)
  self.ix=0;self.penalty=penalty;self.out=0;self.colours=[]
 def f(self):x=self.mem[self.pc];self.pc+=1;return x
 def w(self):return self.f()+256*self.f()
 def cmp(self,x):self.z=self.a==x;self.carry=self.a<x
 def flag(self,x):self.z=x==0;self.carry=False
 def run(self,label):
  self.pc=p.backup_labels[label];self.stack.append(0)
  for _ in range(8000000):
   op=self.f();t=0
   if op in (0x3e,0x06,0x16,0x1e):setattr(self,{0x3e:'a',6:'b',0x16:'d',0x1e:'e'}[op],self.f());t=7
   elif op==0xdd:
    sub=self.f()
    if sub==0x21:self.ix=self.w();t=14
    elif sub==0x73:self.mem[(self.ix+self.f())&65535]=self.e;t=19
    elif sub==0x23:self.ix=(self.ix+1)&65535;t=10
    elif sub==0x67:self.ix=(self.a<<8)|(self.ix&255);t=8
    elif sub==0x84:self.a+=(self.ix>>8);self.carry=self.a>255;self.a&=255;self.z=self.a==0;t=8
    else:raise AssertionError(('IX',sub))
   elif op==0x22:addr=self.w();self.mem[addr]=self.l;self.mem[addr+1]=self.h;t=16
   elif op==0x11:self.e=self.f();self.d=self.f();t=10
   elif op==0x19:q=((self.h<<8)+self.l+(self.d<<8)+self.e);self.h=(q>>8)&255;self.l=q&255;self.carry=q>65535;t=11
   elif op==0x23:q=((self.h<<8)+self.l+1)&65535;self.h=q>>8;self.l=q&255;t=6
   elif op==0x73:self.mem[(self.h<<8)+self.l]=self.e;t=7
   elif op==0x21:self.l=self.f();self.h=self.f();t=10
   elif op==0x3a:self.a=self.mem[self.w()];t=13
   elif op==0x32:self.mem[self.w()]=self.a;t=13
   elif op in (0x4f,0x79,0x78,0x7a,0x7c,0x7d,0x7b,0x5f,0x67):
    a,b={0x4f:('c','a'),0x79:('a','c'),0x78:('a','b'),0x7a:('a','d'),0x7c:('a','h'),0x7d:('a','l'),0x7b:('a','e'),0x5f:('e','a'),0x67:('h','a')}[op];setattr(self,a,getattr(self,b));t=4
   elif op==0x3c:self.a=(self.a+1)&255;self.z=self.a==0;t=4
   elif op==0xaf:self.a=0;self.flag(0);t=4
   elif op==0xdb:assert self.f()==0xfe;assert self.out&24==8;self.a=64*(bisect.bisect_right(self.edges,self.t+7)&1);t=11+self.penalty
   elif op==0xa9:self.a^=self.c;self.flag(self.a);t=4
   elif op==0xee:self.a^=self.f();self.flag(self.a);t=7
   elif op==0xf6:self.a|=self.f();self.flag(self.a);t=7
   elif op==0xe6:self.a&=self.f();self.flag(self.a);t=7
   elif op==0x77:self.mem[(self.h<<8)+self.l]=self.a;t=7
   elif op in (0x83,0x84):self.a+=self.e if op==0x83 else self.h;self.carry=self.a>255;self.a&=255;self.z=self.a==0;t=4
   elif op==0x86:self.a+=self.mem[(self.h<<8)+self.l];self.carry=self.a>255;self.a&=255;self.z=self.a==0;t=7
   elif op==0xbe:self.cmp(self.mem[(self.h<<8)+self.l]);t=7
   elif op==0xd3:assert self.f()==0xfe;self.out=self.a;self.colours.append(self.a&7);assert self.out&24==8,(hex(self.pc-2),self.t,self.mem[p.backup_labels['last_pulse']]);t=11+self.penalty
   elif op==0x1f:old=self.carry;self.carry=bool(self.a&1);self.a=(self.a>>1)|(128 if old else 0);t=4
   elif op==0xfe:self.cmp(self.f());t=7
   elif op in (0xc3,0xca,0xc2,0xda,0xd2):
    addr=self.w()
    if {0xc3:True,0xca:self.z,0xc2:not self.z,0xda:self.carry,0xd2:not self.carry}[op]:self.pc=addr
    t=10
   elif op==0x10:
    o=self.f();self.b=(self.b-1)&255
    if self.b:self.pc+=o-256 if o>=128 else o;t=13
    else:t=8
   elif op==0x2f:self.a^=255;t=4
   elif op==0x14:self.d=(self.d+1)&255;self.z=self.d==0;t=4
   elif op==0x15:self.d=(self.d-1)&255;self.z=self.d==0;t=4
   elif op==0x2b:
    x=((self.h<<8)+self.l-1)&65535;self.h=x>>8;self.l=x&255;t=6
   elif op==0xb5:self.a|=self.l;self.flag(self.a);t=4
   elif op==0xcd:addr=self.w();self.stack.append(self.pc);self.pc=addr;t=17
   elif op==0xc9:
    self.pc=self.stack.pop();t=10
    if self.pc==0:self.t+=t;return self.a
   elif op in (0xc5,0xd5,0xe5):self.stack.append({0xc5:(self.b,self.c),0xd5:(self.d,self.e),0xe5:(self.h,self.l)}[op]);t=11
   elif op in (0xc1,0xd1,0xe1):
    if op==0xc1:self.b,self.c=self.stack.pop()
    elif op==0xd1:self.d,self.e=self.stack.pop()
    else:self.h,self.l=self.stack.pop()
    t=10
   elif op==0x3f:self.carry=not self.carry;t=4
   elif op==0xcb:
    assert self.f()==0x13;old=self.carry;self.carry=bool(self.e&128);self.e=((self.e<<1)|old)&255;self.z=self.e==0;t=8
   else:raise AssertionError((hex(self.pc-1),hex(op),self.t,self.mem[p.backup_labels['last_pulse']], [(k,hex(v)) for k,v in p.backup_labels.items() if abs(v-self.pc)<30]))
   self.t+=t
  raise AssertionError('timeout')
payload=bytes([0xd5,0x42,0xff,0x00,0x80,0x01,0x55,0xaa])
n=0
for mode,sync,short,long in [(0,[667,735],855,1710),(1,[667,735],600,1200),(2,[667,735],480,960)]:
 for penalty in (0,1,2,3):
  for scale in (.94,1,1.06):
   for asym in (0,.12,-.12,.22,-.22):
    widths=[2168]*64+sync+([1710 if (0xa0+mode)&(1<<i) else 855 for i in range(7,-1,-1) for _ in range(2)] if mode else [])+[1710 if mode and j==0 and i==7 else (long if x&(1<<i) else short) for j,x in enumerate(payload) for i in range(7,-1,-1) for _ in range(2)]+[2168]
    ts=0;last=0;quantized=[]
    for i,w in enumerate(widths):
     ts+=w*scale*(1+asym*(-1 if i%2 else 1))
     edge=round(round(ts*44100/3500000)*3500000/44100)
     quantized.append(edge-last);last=edge
    print(mode,scale,penalty,asym,flush=True)
    c=RX(quantized,penalty);c.run('rx_sync');pilot_colours=c.colours[:];c.colours.clear()
    out=[]
    if mode:
     c.t+=100;assert c.run('rx_byte')==0xa0+mode;c.mem[p.backup_labels['fast_threshold_value']]=31 if mode==1 else 19;c.h=0;c.l=len(payload);c.t+=300;c.run('rx_fast_stream');out=c.mem[0xc000:0xc000+len(payload)]
    else:
     for _ in payload:c.t+=100;out.append(c.run('rx_byte'))
    assert bytes(out)==payload,(mode,scale,penalty,asym,out)
    assert set(pilot_colours).issuperset({0,6}) and set(c.colours)=={0,6}
    assert all((a^b)==6 for a,b in zip(c.colours,c.colours[1:]))
    n+=1
print('Actual RX timing:',n,'clock/port/duty/PCM scenarios passed')
# Whole-size packet, random data at the slow-clock / distorted duty corner.
import random
rng=random.Random(107);payload=b'\xd5\x42\x00'+rng.randbytes(4100)
for mode,sync,short,long in [(1,[667,735],600,1200),(2,[667,735],480,960)]:
 widths=[2168]*64+sync+([1710 if (0xa0+mode)&(1<<i) else 855 for i in range(7,-1,-1) for _ in range(2)] if mode else [])+[1710 if mode and j==0 and i==7 else (long if x&(1<<i) else short) for j,x in enumerate(payload) for i in range(7,-1,-1) for _ in range(2)]+[2168]
 ts=0;last=0;quantized=[]
 for i,w in enumerate(widths):
  ts+=w*.94*(1-.22*(-1 if i%2 else 1));edge=round(round(ts*44100/3500000)*3500000/44100);quantized.append(edge-last);last=edge
 c=RX(quantized,3);c.run('rx_sync');c.t+=100;assert c.run('rx_byte')==0xa0+mode;c.mem[p.backup_labels['fast_threshold_value']]=31 if mode==1 else 19;c.h=len(payload)>>8;c.l=len(payload)&255;c.t+=300;c.run('rx_fast_stream')
 assert c.mem[0xc000:0xc000+len(payload)]==payload,mode
 print('Full 4103-byte timed packet OK mode',mode,flush=True)
