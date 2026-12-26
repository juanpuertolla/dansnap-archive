"""Render actual menu after catalogue load. Uses synthetic snapshots only."""
from test_dynamic import *
from PIL import Image
from pathlib import Path
import sys
f=setup();entries=[];start=0
for i,name in enumerate(('PARTIDA ALFA','PARTIDA BETA','PARTIDA GAMMA')):
 raw=snapshot(100+i,2+i);table,payload=pack(raw);n=(len(table)+len(payload)+4095)//4096
 entries.append((name,POOL[start:start+n],raw));start+=n
seed_catalog(f,entries)
c=Cpu(f,3,boot=True);c.fast_codec=True;c.actions=[]
try:c.run()
except AssertionError as e:assert str(e)=='unhandled menu input'
else:raise AssertionError('Expected menu key wait')
assert c.border==0 and not c.writes
check_space(c,start);text_at(c,2,29,'003');assert c.mem[0x5800+17*32]==0x41;assert c.mem[0x5800+17*32+16]==0x44;assert c.mem[0x5800+18*32]==0x42;assert c.mem[0x5800+18*32+16]==0x45;assert c.mem[0x5800+19*32]==0x43
assert c.mem[0x5ae0:0x5b00]==bytes([0x60]*(start*32//89)+[8]*(32-start*32//89))
palette=[(0,0,0),(0,0,205),(205,0,0),(205,0,205),(0,205,0),(0,205,205),(205,205,0),(205,205,205)]
bright=[tuple(255 if v else 0 for v in x) for x in palette]
im=Image.new('RGB',(256,192))
for y in range(192):
 for x in range(256):
  col=x//8;at=c.mem[0x5800+(y//8)*32+col];pix=c.mem[0x4000+((y&0xc0)<<5)+((y&7)<<8)+((y&0x38)<<2)+col]
  idx=at&7 if pix&(128>>(x%8)) else (at>>3)&7
  im.putpixel((x,y),(bright if at&64 else palette)[idx])
if len(sys.argv)>1:im.resize((768,576),Image.Resampling.NEAREST).save(sys.argv[1])
print('UI: actual catalogue count, occupancy bar, colour legend verified')
