"""First save crosses the reserved bank gap without touching protected data."""
from test_dynamic import *
f=setup();raw=snapshot(42,16);f[27*B:31*B]=raw
before=bytes(f);c=op(f,1,name='FULL RAW');assert c.border==4
s,entries=catalog(f);assert entries[0][1]==POOL[:17] and raw_from(f,entries[0])==raw
assert c.writes==set(POOL[:17]+[20])
assert all(f[i*4096:(i+1)*4096]==before[i*4096:(i+1)*4096] for i in range(128) if i not in c.writes)
f[27*B:31*B]=snapshot(1)
c=op(f,2);assert c.border==4 and f[27*B:31*B]==raw
f[3584]=4
c=op(f,1);assert c.border==3 and not c.writes
print('FIRST SAVE ACROSS BANK GAP AND EXTRA GAME GUARD PASSED',flush=True)
