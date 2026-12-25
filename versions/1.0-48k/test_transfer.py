"""Model Z80/PIC including real framing/CRC/sector logic; pulse timing mocked."""
from test_dynamic import *
from transfer import *
import tempfile, random
def pulse_counts(packets):
 for packet in packets:
  yield from [42]*48;yield 12;yield 13
  for x in packet:
   for b in range(7,-1,-1):
    n=33 if x&(1<<b) else 15;yield n;yield n

def imported(f,pk):
 c=Cpu(f,7,boot=True);c.fast_codec=True;c.input_edges=iter(pulse_counts(pk))
 print('import',c.run(),sorted(c.writes),flush=True);return c

def data_for(raw,name=b'PARTIDA NUEVA   '):
 table,payload=pack(raw);blob=table[32:]+table[:32]+payload
 return name,[blob[i:i+4096].ljust(4096,b'\xff') for i in range(0,len(blob),4096)]

raw=snapshot(31,2);name,sectors=data_for(raw)
# Real save, then export selected entry using emitted Z80.
f=setup();f[27*B:31*B]=raw;c=op(f,1,name='PARTIDA NUEVA');assert c.border==4
c=Cpu(f,6,boot=True);c.backup_edges=[];before=bytes(f);assert c.run()[0]==4 and not c.writes and bytes(f)==before
r=SaveReceiver(44100)
for t in c.backup_edges:r.pulse(t*44100/3500000)
dsa=r.result();assert read_dsa(dsa)==(name,tuple(sectors))
print('export Z80 exact DSA',len(dsa),flush=True)
# WAV export captured, noisy quantized samples, and decoded with PC tool.
with tempfile.TemporaryDirectory() as d:
 pth=Path(d)/'capture.wav';rng=random.Random(44)
 with wave.open(str(pth),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100)
  pol=-1;buf=array.array('h');clock=0.;last=0
  for t in c.backup_edges:
   clock+=t*44100/3500000+rng.uniform(-.6,.6);end=round(clock);n=end-last;last=end
   buf.extend([100+pol*10000+rng.randint(-250,250)]*n);pol=-pol
   if len(buf)>65536:w.writeframes(buf.tobytes());buf=array.array('h')
  buf.extend([100+pol*10000]*100);w.writeframes(buf.tobytes())
 assert from_wav(pth)==dsa
 pth=Path(d)/'send.wav';write_wav(pth,dsa,gap=2)
 # Derive edge timings from generated WAV, not ideal packet values.
 with wave.open(str(pth),'rb') as w:
  a=array.array('h');a.frombytes(w.readframes(w.getnframes()));rate=w.getframerate()
  assert max(a)==32767 and min(a)==-32767
 counts=[];last=None;state=0
 for i,v in enumerate(a):
  if v==0:continue
  new=1 if v>0 else -1
  if new!=state:
   if last is not None:counts.append(min(255,round((i-last)*3500000/rate/49)-2))
   last=i;state=new
 g=setup();old=snapshot(32);g[27*B:31*B]=old
 c=Cpu(g,7,boot=True);c.fast_codec=True;c.input_edges=iter(counts)
 assert c.run()[0]==4 and g[27*B:31*B]==old
 assert raw_from(g,catalog(g)[1][0])==raw
 print('PC actual PCM -> modeled pulse receiver -> imported snapshot OK',flush=True)
 # Existing entry remains, and imported entry can restore.
 c=imported(f,list(packets(name,sectors)));assert c.border==4
 assert len(catalog(f)[1])==2 and raw_from(f,catalog(f)[1][1])==raw
 f[27*B:31*B]=old;c=op(f,2,slot=2);assert c.border==4 and f[27*B:31*B]==raw
 # Corrupt packet must never publish; previous entries and capture intact.
 pk=list(packets(name,sectors));bad=bytearray(pk[1]);bad[30]^=1;pk[1]=bad
 before=bytes(f);c=imported(f,pk);assert c.border==2 and not c.writes and bytes(f)==before
 # Truncation after first good sector leaves only unreferenced data.
 pk=list(packets(name,sectors))[:2];before=bytes(f);c=imported(f,pk)
 assert c.border==2 and len(catalog(f)[1])==2 and not c.writes.intersection({20,21,*range(108,124)})
 # Header valid, raw CRC wrong inside valid packet: verify before commit.
 bad=list(sectors);b=bytearray(bad[0]);b[0]^=1;bad[0]=bytes(b)
 # construct manually because PC refuses malformed DSA
 pk=list(packets(name,sectors));pk[1]=b'\xd5B\x00'+bad[0]+struct.pack('<I',zlib.crc32(bad[0]))
 c=imported(f,pk);assert c.border==2 and len(catalog(f)[1])==2 and not c.writes.intersection({20,21,*range(108,124)})
 # Full archive rejects preflight without writes.
 g=setup();small=snapshot(5);seed_catalog(g,[(f'S{i}',[POOL[i]],small) for i in range(89)])
 before=bytes(g);c=imported(g,list(packets(name,sectors)));assert c.border==2 and not c.writes and bytes(g)==before
 print('ALL TRANSFER TESTS PASSED',flush=True)
