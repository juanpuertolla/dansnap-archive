from test_dynamic import *
f=setup();raw=snapshot(1)
seed_catalog(f,[(f'TEST {i+1}',[sector],raw) for i,sector in enumerate(POOL)])
c=op(f,3);assert c.border==4 and not c.writes;check_space(c,69)
c=op(f,5,slot=3);assert c.border==4;check_space(c,68)
assert len(catalog(f)[1])==68 and catalog(f)[1][2][0]=='TEST 4'
f[22*B:31*B]=snapshot(2)
c=op(f,1,name='REUSED');assert c.border==4;check_space(c,69)
assert catalog(f)[1][-1]==('REUSED',[POOL[2]])
print('69 RECORDS, DELETE AND REUSE PASSED')
