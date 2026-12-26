"""89-entry boundary and final-sector reuse. Reuses reference fixtures."""
from test_dynamic import *
f=setup();small=snapshot(71)
seed_catalog(f,[(f'RECORD {i+1}',[POOL[i]],small) for i in range(89)])
f[27*B:31*B]=snapshot(99)
c=op(f,2,slot=89);assert c.border==4 and f[27*B:31*B]==small;check_space(c,89)
assert c.writes==set(range(108,124))
c=op(f,5,slot=89);assert c.border==4;check_space(c,88);assert len(catalog(f)[1])==88
c=op(f,1,name='NUEVO 89');assert c.border==4;check_space(c,89);assert len(catalog(f)[1])==89
assert catalog(f)[1][-1][1]==[107]
print('MAX 89 RECORDS PASSED',flush=True)
