"""Experimental 128K archive tests using synthetic snapshots (no games or firmware)."""
from test_dynamic import *
from transfer import extract_rom,read_dsa,make_dsa
import hashlib
f=setup();r=snapshot(1); f[22*B:31*B]=r
before=bytes(f);c=op(f,1,name='128K ALPHA');assert c.border==4
assert raw_from(f,catalog(f)[1][0])==r
assert c.writes=={5,20}
check_space(c,1)
# 36 raw sectors plus header, 37 allocated sectors. This stresses 24-bit totals.
r2=snapshot(123,36);f[22*B:31*B]=r2
before=bytes(f);c=op(f,1,name='FULL 144K');assert c.border==4
assert catalog(f)[1][-1][1]==POOL[1:38]
assert raw_from(f,catalog(f)[1][-1])==r2
assert c.writes==set(POOL[1:38]+[21])
check_space(c,38)
# Reject another raw capture without writes, leaving previous data untouched.
f[22*B:31*B]=snapshot(124,36);before=bytes(f)
c=op(f,1,name='TOO LARGE');assert c.border==2 and not c.writes and bytes(f)==before
# Restore both entries byte-for-byte, including all 8 RAM pages and control.
c=op(f,2,slot=1);assert c.border==4 and f[22*B:31*B]==r
c=op(f,2,slot=2);assert c.border==4 and f[22*B:31*B]==r2
assert c.writes==set(range(88,124))
ds=extract_rom(bytes(f));assert len(ds)==2
assert ds[0][4]==128 and len(read_dsa(ds[1])[1])==37
dsa=bytearray(ds[0]);dsa[4]=48;dsa[-4:]=zlib.crc32(dsa[:-4]).to_bytes(4,'little')
try:read_dsa(dsa)
except ValueError:pass
else:raise AssertionError('48K accepted')
# Wrong layout and locked paging refuse any flash writes.
bad=bytearray(f);bad[0x3ffe]=0xc3;c=op(bad,1);assert c.border==3 and not c.writes
print('ALL 128K CORE TESTS PASSED',flush=True)
f=setup();before=bytes(f);c=Cpu(f,1,boot=True);c.paging_locked=True
assert c.run()[0]==3 and not c.writes and bytes(f)==before
print('Locked paging refused')
