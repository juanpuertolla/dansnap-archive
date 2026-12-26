"""Fault injection: diagnostics and no flash writes on invalid EAR pulses."""
from test_dynamic import *
f=setup();before=bytes(f)
lead=[42]*48+[12,13]
for pulses,msg in [([0],'PULSO CORTO'),([60,60],'PAREJA INVALIDA'),([255],'SIN FLANCO')]:
 c=Cpu(f,7,boot=True);c.fast_codec=True;c.input_edges=iter(lead+pulses);result=c.run()
 assert result[0]==2 and bytes(f)==before and not c.writes
 assert_result(c,msg)
 text_at(c,20,0,'FASE 1 PUL ')
 print(msg,'OK')
