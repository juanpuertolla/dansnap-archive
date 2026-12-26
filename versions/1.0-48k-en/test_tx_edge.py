"""Execute actual MIC edge code, not the functional mock."""
import build_dansnap as p
for count in (0,8,13,25,26,35,55,60,78,115,200):
 for level in (0,14):
  mem=bytearray(65536);mem[0xa000:0xa000+len(p.backup)]=p.backup
  mem[p.backup_labels['level']]=level
  pc=p.backup_labels['edge'];b=count;a=0;t=0;events=[]
  def fetch():
   global pc
   v=mem[pc];pc+=1;return v
  def word():return fetch()+256*fetch()
  while True:
   op=fetch()
   if op==0x05:b=(b-1)&255;t+=4
   elif op==0x3a:a=mem[word()];t+=13
   elif op==0x32:mem[word()]=a;t+=13
   elif op==0xee:a^=fetch();t+=7
   elif op==0xf6:a|=fetch();t+=7
   elif op==0xd3:
    assert fetch()==0xfe;t+=11;events.append((t,a))
   elif op==0x10:
    d=fetch();b=(b-1)&255;t+=13 if b else 8
    if b:pc+=d-256 if d>=128 else d
   elif op==0xc9:t+=10;break
   else:raise AssertionError(hex(op))
  old=(count or 256)*13-5+13+7+13+11
  assert len(events)==1 and events[0][0]==old and t==old+10
  assert (events[0][1]^level)&24==8
  assert (events[0][1]^level)&7==6
print('22 actual TX edge cases: 1 yellow/black border write, unchanged MIC timing')
