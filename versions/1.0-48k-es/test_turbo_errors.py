"""Turbo frame corruption is rejected before flash writes."""
from test_dynamic import *
from transfer import *
def counts(pk,mode):
 for packet in pk:
  yield from [42]*48
  yield 12;yield 13
  for i in range(7,-1,-1):
   n=33 if (0xa0+mode)&(1<<i) else 15;yield n;yield n
  for j,x in enumerate(packet):
   for b in range(7,-1,-1):
    n=(24 if x&(1<<b) else 10) if mode==1 else (18 if x&(1<<b) else 8)
    if j==0 and b==7:n=33
    yield n;yield n
raw=snapshot(31,2);table,payload=pack(raw);blob=table[32:]+table[:32]+payload
sectors=[blob[i:i+4096].ljust(4096,b'\xff') for i in range(0,len(blob),4096)]
name=b'TURBO TEST      '
for mode in (1,2):
 pk=list(packets(name,sectors));bad=bytearray(pk[1]);bad[30]^=1;pk[1]=bad
 f=setup();before=bytes(f);c=Cpu(f,7,boot=True);c.fast_codec=True;c.input_edges=iter(counts(pk,mode))
 assert c.run()[0]==2 and not c.writes and bytes(f)==before
 assert_result(c,'CRC BLOQUE ERROR')
 print('Turbo mode',mode,'corrupt packet rejected before write',flush=True)
