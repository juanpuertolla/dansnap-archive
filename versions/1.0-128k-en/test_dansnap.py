"""Functional CPU/flash mock: executes emitted opcodes, abstracts PIC pulses/timing.
Not a hardware emulator. All flash contents are synthetic except header structure.
"""
import build_dansnap as p
from pathlib import Path
import random
class Cpu:
 def __init__(self, flash, key, slot=1, name="PARTIDA 1", boot=False, speed=0):
  self.page=0;self.pages=[0]*8;self.paging_locked=False;self.f=flash; self.mem=bytearray(65536);self.mem[p.z.base:p.z.base+len(p.code)]=p.code
  self.mem[p.z.labels['own']]=4; self.pc=p.z.base; self.sp=0xbff0;self.a=self.b=self.c=self.d=self.e=self.h=self.l=0
  self.Z=self.C=False;self.bank=4;self.phase=0;self.op=0;self.sect=0;self.mode=0;self.jedec=[];self.border=0;self.key=key;self.slot=slot;self.phasekey=0;self.digits=[253,255,253,255,255,255^(1<<(slot-1)),255^(1<<(slot-1)),255,255^(1<<(slot-1)),255,255,255^(1<<(slot-1))];self.enter=0;self.writes=set();self.operation_started=False;self.messages=[];self.borders=[];self.checked_write_message=False
  self.tx_speed=speed;self.namekeys=list(name.encode())+[13];self.namepos=0;self.editor=False;self.typed=0
  if boot:self.pc=0;self.mem[:]=bytes(65536)
  self.actions=[ord('A')]*(slot-1)+[ord({1:'S',2:'L',3:'C',4:'B',5:'D',6:'E',7:'I'}[key])]+([ord('D')] if key==5 else []);self.keytable=b'\x00ZXCVASDFGQWERT1234509876POIUY\rLKJH \x08MNB'
  if key in (4,6):self.actions.append(ord('1')+speed)
 def reg(self,n):return (getattr(self,n[0])<<8)|getattr(self,n[1])
 def setreg(self,n,v):setattr(self,n[0],(v>>8)&255);setattr(self,n[1],v&255)
 def read(self,x):
  if x==0xffff:return self.pages[self.page]
  return self.f[self.bank*16384+x] if x<16384 else self.mem[x]
 def write(self,x,v):
  if x==0xffff:self.pages[self.page]=v;return
  if x>=16384:self.mem[x]=v;return
  # abstraction: after PIC command confirmation, JEDEC sequences interpreted
  if self.phase==3 and x==0:
   assert self.border==1, 'Flash write outside blue operation'
   if not self.checked_write_message:
    assert_text(self,16,'SAVING...' if self.key in (1,5,7) else 'LOADING...')
    self.checked_write_message=True
   self.phase=0;self.mode=self.op;self.jedec=[];return
  if self.mode==16:
   self.jedec.append((x,v))
   if len(self.jedec)==6:
    assert self.jedec[:5]==[(0x1555,0xaa),(0x2aaa,0x55),(0x1555,0x80),(0x1555,0xaa),(0x2aaa,0x55)]
    assert (x,v)==((self.sect%4)*4096,0x30)
    a=self.sect*4096;self.f[a:a+4096]=b'\xff'*4096;self.writes.add(self.sect);self.mode=0;self.bank=self.sect//4
  elif self.mode==32:
   self.jedec.append((x,v))
   if len(self.jedec)==4:
    assert self.jedec[:3]==[(0x1555,0xaa),(0x2aaa,0x55),(0x1555,0xa0)]
    assert x//4096==self.sect%4
    a=self.sect*4096+x%4096; self.f[a]&=v;self.writes.add(self.sect);self.jedec=[]
  else:raise AssertionError(('unexpected write',hex(x),v))
 def fetch(self):v=self.read(self.pc);self.pc+=1;return v
 def word(self):l=self.fetch();return l|(self.fetch()<<8)
 def push(self,v):self.sp-=2;self.mem[self.sp:self.sp+2]=v.to_bytes(2,'little')
 def pop(self):v=int.from_bytes(self.mem[self.sp:self.sp+2],'little');self.sp+=2;return v
 def flags(self,v,c=False):self.Z=(v&255)==0;self.C=c
 def run(self):
  for step in range(50000000):
   if self.pc==p.z.labels['halt']:return self.border,step
   if hasattr(self,'input_edges') and self.pc==p.backup_labels['fast_edge']:
    self.a=next(self.input_edges,255);assert self.a!=255,'unexpected turbo end';self.c=((self.c+1)&0x47)^0x48;self.flags(self.a);self.pc=self.pop();continue
   if hasattr(self,'input_edges') and self.pc==p.backup_labels['rx_edge']:
    self.a=next(self.input_edges,255);self.flags(self.a);self.pc=self.pop();continue
   if hasattr(self,'backup_edges'):
    if getattr(self,'timed_tx',False):
     if self.pc==p.backup_labels['pilot']:
      self.tx_clock=0;self.tx_last=0
     if self.pc==p.backup_labels['wait_sync']:
      self.tx_clock+=13*(self.b or 256)-5;self.b=0;self.pc+=2;continue
    # Accelerate only the timing wait and CRC32; all emitted packet/data
    # selection, RAM copies, bank selection, bit rotation run as Z80 ops.
    if self.pc==p.z.labels['crcblock']:
     import zlib
     a=p.z.labels['crc0'];self.mem[a:a+4]=(zlib.crc32(self.mem[0x9000:0xa000])^0xffffffff).to_bytes(4,'little')
     self.pc=self.pop();continue
    if self.pc==p.backup_labels['edge']:
     kind=self.b
     assert kind in (252,51,111,196,31,74,22,56,9,4,21)
     # Nominal inter-edge durations including overhead, jitter added by test.
     if getattr(self,'timed_tx',False):
      self.tx_clock+=13*kind-5+13+7+13+11+10+12
      self.backup_edges.append(self.tx_clock-self.tx_last);self.tx_last=self.tx_clock;self.tx_clock+=38
     else:self.backup_edges.append((6800+3340*self.tx_speed) if kind==252 else 2690 if kind==196 else 13*(kind+4)+115)
     addr=p.backup_labels['level'];self.mem[addr]^=14
     self.a=self.mem[addr]&7;self.b=0;self.flags(self.a);self.pc=self.pop();continue

   if self.pc==p.z.labels['keyscan'] and not self.editor:
    assert self.actions, 'unhandled menu input'
    self.a=self.actions.pop(0);self.flags(self.a);self.pc=self.pop();continue
   if getattr(self,'fast_codec',False):
    import zlib
    from reference_codec import encode,decode
    if self.pc==p.z.labels['crcblock']:
     a=p.z.labels['crc0'];prev=int.from_bytes(self.mem[a:a+4],'little')^0xffffffff
     self.mem[a:a+4]=(zlib.crc32(self.mem[0x9000:0xa000],prev)^0xffffffff).to_bytes(4,'little')
     self.pc=self.pop();continue
    if self.pc==p.z.labels['encode']:
     blob=encode(bytes(self.mem[0x9000:0xa000]));self.mem[0xa000:0xa000+len(blob)]=blob
     a=p.z.labels['enc_len'];self.mem[a:a+2]=len(blob).to_bytes(2,'little')
     self.pc=self.pop();continue
    if self.pc==p.z.labels['decode']:
     a=p.z.labels['enc_len'];n=int.from_bytes(self.mem[a:a+2],'little')
     try:self.mem[0xa000:0xb000]=decode(bytes(self.mem[0x9000:0x9000+n]))
     except ValueError:self.pc=p.z.labels['error'];continue
     self.pc=self.pop();continue
   if self.pc==p.z.labels['editname']:self.editor=True
   if self.pc==p.z.labels['name_exit']:self.editor=False;self.enter=0
   if self.pc in [p.z.labels[n] for n in ('compressing','checking','loading','saving')]:
    self.operation_started=True
    self.messages.append(next(n for n in ('compressing','checking','loading','saving') if self.pc==p.z.labels[n]))
   if self.pc==p.z.labels['select']:
    x=self.a
    if self.phase==1:self.op=x;self.phase=2
    elif self.phase==2:self.sect=x;self.phase=3
    elif x==48:self.phase=1
    else:self.bank=x-1;self.mode=0
    self.b=0;self.pc=self.pop();continue
   op=self.fetch()
   if getattr(self,'timed_tx',False) and hasattr(self,'tx_clock'):
    # Instruction T states relevant between MIC transitions. DJNZ timing is
    # conditional; the delay loop in edge is counted in bulk above.
    if op==0x10:t=13 if self.b!=1 else 8
    elif op in (0x21,0x11,1,0xc3,0xca,0xc2,0xda,0xd2,0xc9,0xc1,0xd1,0xe1,0xf1):t=10
    elif op in (0x3a,0x32):t=13
    elif op==0xcd:t=17
    elif op in (0xc5,0xd5,0xe5,0xf5):t=11
    elif op in (0x3e,0x0e,0x06,0x26,0x2e,0x1e,0x16,0xfe,0xee,0x7e,0xe6,0xc6,0xd6):t=7
    elif op in (0x23,0x2b,0x13,0x0b):t=6
    elif op==0xcb:t=8
    elif op==0xd3:t=11
    else:t=4
    self.tx_clock+=t
   if op in [0x21,0x11,1]:self.setreg({0x21:'hl',0x11:'de',1:'bc'}[op],self.word())
   elif op==0xf3:pass
   elif op==0x31:self.sp=self.word()
   elif op in [0x3e,0x0e,0x06,0x26,0x2e,0x1e,0x16,0x36]:
    v=self.fetch()
    if op==0x36:self.write(self.reg('hl'),v)
    else:setattr(self,{0x3e:'a',0x0e:'c',0x06:'b',0x26:'h',0x2e:'l',0x1e:'e',0x16:'d'}[op],v)
   elif op==0x3a:self.a=self.read(self.word())
   elif op==0x32:self.write(self.word(),self.a)
   elif op==0x22:
    x=self.word();self.write(x,self.l);self.write(x+1,self.h)
   elif op==0x2a:
    x=self.word();self.l=self.read(x);self.h=self.read(x+1)
   elif op==0xcd:
    a=self.word();self.push(self.pc);self.pc=a
   elif op in [0xc3,0xca,0xc2,0xda,0xd2]:
    a=self.word()
    if {0xc3:True,0xca:self.Z,0xc2:not self.Z,0xda:self.C,0xd2:not self.C}[op]:self.pc=a
   elif op==0xc9:self.pc=self.pop()
   elif op in [0xc5,0xd5,0xe5]:self.push(self.reg({0xc5:'bc',0xd5:'de',0xe5:'hl'}[op]))
   elif op in [0xc1,0xd1,0xe1]:self.setreg({0xc1:'bc',0xd1:'de',0xe1:'hl'}[op],self.pop())
   elif op==0xf5:self.push((self.a<<8)|(self.Z<<6)|self.C)
   elif op==0xf1:
    v=self.pop();self.a=v>>8;self.Z=bool(v&64);self.C=bool(v&1)
   elif op==0xfe:
    v=self.fetch();self.flags(self.a-v,self.a<v)
   elif op==0xdb:
    assert self.fetch()==0xfe;self.a=0
   elif op==0x3f:self.C=not self.C
   elif op==0xd3:
    assert self.fetch()==0xfe;self.border=self.a&7;self.borders.append(self.border)
   elif op==0xdd:
    sub=self.fetch()
    if sub==0x67:self.ixh=self.a
    elif sub==0x84:v=self.a+self.ixh;self.flags(v,v>255);self.a=v&255
    else:raise AssertionError(('dd',sub))
   elif op==0xed:
    pc=self.fetch()
    if pc==0x79:
     port=self.reg('bc')
     if port==0xfffd:self.ayreg=self.a
     elif port==0xbffd:
      if not hasattr(self,'ay'):self.ay=[0]*16
      self.ay[self.ayreg]=self.a
     else:
      assert port==0x7ffd
      if not self.paging_locked:self.page=self.a&7
    elif pc==0x78:
     port=self.reg('bc')
     if port==0xfffd:self.a=getattr(self,'ay',[0]*16)[self.ayreg];continue
     assert not self.operation_started, 'Unexpected confirmation/key read after start'
     if self.editor:
      if port==0x00fe:
       self.a=255
      else:
       row=[0xfefe,0xfdfe,0xfbfe,0xf7fe,0xeffe,0xdffe,0xbffe,0x7ffe].index(port)
       key=self.namekeys[self.namepos]
       idx=self.keytable.index(key)
       self.a=255
       if row==idx//5:
        self.a^=1<<(idx%5);self.namepos+=1
     elif port==0x00fe:self.a=255
     elif port==0x7ffe:self.a=239 if self.key==4 else 255
     elif port==0xf7fe:
      self.a=self.digits[min(self.phasekey,len(self.digits)-1)];self.phasekey+=1
     elif port==0xfdfe:self.a=253 if self.key==1 else 255
     elif port==0xfbfe:self.a=255
     elif port==0xfefe:self.a=247 if self.key==3 else 255
     elif port==0xbffe:
      self.a=253 if self.key==2 else 255
     else:raise AssertionError(port)
     self.Z=not self.a
    elif pc==0xb0:
     n=self.reg('bc');s=self.reg('hl');d=self.reg('de')
     for i in range(n):self.write(d+i,self.read(s+i))
     self.setreg('hl',(s+n)&65535);self.setreg('de',(d+n)&65535);self.setreg('bc',0)
    elif pc in [0x5b,0x4b]:
     x=self.word();self.setreg({0x5b:'de',0x4b:'bc'}[pc],self.read(x)|(self.read(x+1)<<8))
    elif pc in [0x53,0x43]:
     x=self.word();v=self.reg({0x53:'de',0x43:'bc'}[pc]);self.write(x,v&255);self.write(x+1,v>>8)
    elif pc==0x52:
     v=self.reg('hl')-self.reg('de')-self.C;self.setreg('hl',v&65535);self.Z=(v&65535)==0;self.C=v<0
    else:raise AssertionError(('ed',pc))
   elif op==0xcb:
    v=self.fetch()
    if v in [0x47,0x4f,0x57,0x5f,0x67]:self.Z=not (self.a&(1<<((v-0x47)//8)))
    elif v in (0x03,0x13):
     carry=self.C if v==0x13 else bool(self.e&128);self.C=bool(self.e&128);self.e=((self.e<<1)|carry)&255;self.Z=not self.e
    elif v==0x3f:self.C=bool(self.a&1);self.a>>=1;self.Z=not self.a
    else:raise AssertionError(v)
   elif 0x40<=op<=0x7f and op!=0x76:
    regs=['b','c','d','e','h','l',None,'a'];dst=regs[(op>>3)&7];src=regs[op&7]
    v=self.read(self.reg('hl')) if src is None else getattr(self,src)
    if dst is None:self.write(self.reg('hl'),v)
    else:setattr(self,dst,v)
   elif 0x80<=op<=0xbf:
    regs=['b','c','d','e','h','l',None,'a'];r=regs[op&7]
    v=self.read(self.reg('hl')) if r is None else getattr(self,r)
    typ=(op>>3)&7;a=self.a
    x=[a+v,a+v+int(self.C),a-v,a-v-int(self.C),a&v,a^v,a|v,a-v][typ]
    self.flags(x,x<0 or x>255)
    if typ!=7:self.a=x&255
   elif op&0xc7 in [4,5]:
    r=['b','c','d','e','h','l',None,'a'][(op>>3)&7];v=self.read(self.reg('hl')) if r is None else getattr(self,r)
    v=(v+(1 if op&7==4 else -1))&255;self.Z=v==0
    if r is None:self.write(self.reg('hl'),v)
    else:setattr(self,r,v)
   elif op==0xc6:
    v=self.a+self.fetch();self.flags(v,v>255);self.a=v&255
   elif op==0x2f:self.a^=255
   elif op in [0x7e,0x1a]:self.a=self.read(self.reg('hl' if op==0x7e else 'de'))
   elif op==0x12:self.write(self.reg('de'),self.a)
   elif op==0x77:self.write(self.reg('hl'),self.a)
   elif op==0x1f:
    c=self.C;self.C=bool(self.a&1);self.a=(self.a>>1)|(int(c)<<7)
   elif op==0xaf:self.a=0;self.flags(0)
   elif op==0xee:self.a^=self.fetch();self.flags(self.a)
   elif op==0xeb:self.d,self.h=self.h,self.d;self.e,self.l=self.l,self.e
   elif op==0xd6:
    v=self.fetch();self.flags(self.a-v,self.a<v);self.a=(self.a-v)&255
   elif op in [0x23,0x2b,0x13,0x0b]:
    reg,delta={0x23:('hl',1),0x2b:('hl',-1),0x13:('de',1),0x0b:('bc',-1)}[op];self.setreg(reg,(self.reg(reg)+delta)&65535)
   elif op in [0x3c,0x3d,0x24,0x14,0x15,0x1c]:
    r={0x24:'h',0x14:'d',0x15:'d',0x1c:'e'}.get(op,'a');v=(getattr(self,r)+(1 if op not in [0x3d,0x15] else -1))&255;setattr(self,r,v);self.Z=v==0
   elif op in [0x47,0x6f,0x67,0x57,0x79,0x78,0x7a,0x7c,0x5f,0x43,0x7b]:
    a,b={0x47:('b','a'),0x6f:('l','a'),0x67:('h','a'),0x57:('d','a'),0x79:('a','c'),0x78:('a','b'),0x7a:('a','d'),0x7c:('a','h'),0x5f:('e','a'),0x43:('b','e'),0x7b:('a','e')}[op];setattr(self,a,getattr(self,b))
   elif op in [0xb1,0xb3,0xb7,0xb5]:
    self.a|={0xb1:self.c,0xb3:self.e,0xb7:self.a,0xb5:self.l}[op];self.flags(self.a)
   elif op in [0xbc,0xbe]:
    v=self.h if op==0xbc else self.read(self.reg('hl'));self.flags(self.a-v,self.a<v)
   elif op in [0x90,0x85]:
    v=self.a-self.b if op==0x90 else self.a+self.l;self.flags(v,v<0 or v>255);self.a=v&255
   elif op==0xf6:self.a|=self.fetch();self.flags(self.a)
   elif op==0xe6:self.a&=self.fetch();self.flags(self.a)
   elif op==0x07:self.C=bool(self.a&128);self.a=((self.a<<1)|self.C)&255
   elif op in [0x19,0x29,0x09]:
    v=self.reg('hl')+self.reg({0x19:'de',0x29:'hl',0x09:'bc'}[op]);self.setreg('hl',v&65535);self.C=v>65535
   elif op==0x10:
    d=self.fetch();self.b=(self.b-1)&255
    if self.b:self.pc+=d-256 if d>=128 else d
   else:raise AssertionError((hex(self.pc-1),hex(op)))
  raise RuntimeError('step limit')
B=16384
def assert_text(cpu,row,message):
 for i, char in enumerate(message):
  offset=(row//8)*0x800+(row%8)*32+i+0x4000
  font=p.z.labels['font']+(ord(char)-32)*8
  assert bytes(cpu.mem[offset+y*256] for y in range(8))==bytes(cpu.mem[font:font+8]), (row,i,char)
def assert_result(cpu,message):
 assert 6 not in cpu.borders
 assert_text(cpu,16,message)
 assert_text(cpu,21,'PRESS RESET TO CONTINUE')
def setup():
 f=bytearray(b'\xff'*(32*B)); f[0x3ffe:0x4000]=bytes([0xc8,23])
 f[4*B:22*B]=(Path(__file__).parent/'DanSnap_Archive_128K_1.0_MAX_EN.mld').read_bytes()
 f[4*B+0x3fea]=4
 f[3584]=3
 import struct
 for i,(bank,slots) in enumerate([(22,1),(4,18),(2,2)]):struct.pack_into('<BHH',f,3585+i*131+91,bank,0,slots)
 f[22*B:31*B]=random.Random(42).randbytes(9*B)
 f[22*B+0x3fea:22*B+0x3fec]=bytes([22,0xc8]);f[22*B+0x3ffc:22*B+0x3fff]=b'MLD';f[23*B]=1
 return f

