"""Execute emitted Z80 codec (without codec acceleration) in the CPU/flash mock."""
from test_dynamic import *
f=setup();r=snapshot(7);f[22*B:31*B]=r
c=op(f,1,name='REAL CODEC',fast=False)
assert c.border==4 and raw_from(f,catalog(f)[1][0])==r
f[22*B:31*B]=snapshot(8)
c=op(f,2,fast=False)
assert c.border==4 and f[22*B:31*B]==r
print('UNACCELERATED Z80 CODEC PASSED')
