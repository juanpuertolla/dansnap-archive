"""Execute emitted AY edge code and independently count Z80 timings."""
import build_dansnap as p
for count in (252,51,111,196,31,74,22,56,9,4,21):
 for level in (0,14):
  mem=bytearray(65536);mem[0xa000:0xa000+len(p.backup)]=p.backup
  mem[p.backup_labels['level']]=level
  pc=p.backup_labels['edge'];b=count;c=0x5a;a=0;t=0;events=[];stack=[]
  def fetch():
   global pc
   v=mem[pc];pc+=1;return v
  def word():return fetch()+256*fetch()
  while True:
   op=fetch()
   if op==0x3a:a=mem[word()];t+=13
   elif op==0x32:mem[word()]=a;t+=13
   elif op==0xee:a^=fetch();t+=7
   elif op==0xe6:a&=fetch();t+=7
   elif op==0xc5:stack.append((b,c));t+=11
   elif op==0xc1:b,c=stack.pop();t+=10
   elif op==1:c=fetch();b=fetch();t+=10
   elif op==0xed:
    assert fetch()==0x79;t+=12;events.append((t,b*256+c,a))
   elif op==0xd3:
    low=fetch();t+=11;events.append((t,a*256+low,a))
   elif op==0x10:
    d=fetch();b=(b-1)&255;t+=13 if b else 8
    if b:pc+=d-256 if d>=128 else d
   elif op==0xc9:t+=10;break
   else:raise AssertionError(hex(op))
  assert len(events)==2 and events[0]==(13*count-5+66,0xbffd,level^14)
  assert events[1][1]&255==0xfe and events[1][2]==(level^14)&7
  assert t==13*count-5+104 and (b,c)==(0,0x5a)
print('22 actual AY edge cases: volume 0/14, border 0/6, BC restored; 2 T faster per edge')
