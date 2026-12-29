"""Timed export through the real emitted packet code; noise, PCM, both decoders.
Requires Node.js. Full ROM counterpart: TX_SPEED=0..4 python test_backup.py.
"""
from test_dynamic import *
from transfer import *
import array, random, tempfile, subprocess
from pathlib import Path
raw=snapshot(31,2);f=setup();f[22*B:31*B]=raw
assert op(f,1,name='TURBO TEST').border==4
expected=extract_rom(bytes(f))[0]
with tempfile.TemporaryDirectory() as d:
 d=Path(d);(d/'expected.dsa').write_bytes(expected)
 (d/'app.js').write_text(Path('DanSnap_128K_Snapshots_v1.0.html').read_text().split('<script>')[1].split('</script>')[0])
 (d/'test.js').write_text("""const fs=require('fs'),m=require('./app.js'),assert=require('assert');(async()=>{let w=fs.readFileSync(process.argv[2]),expected=fs.readFileSync('expected.dsa');assert(Buffer.from(await m.decodeWav(w.buffer.slice(w.byteOffset,w.byteOffset+w.length),0,8)).equals(expected));})().catch(e=>{console.error(e);process.exit(1)})""")
 for mode in range(5):
  c=Cpu(f,6,boot=True,speed=mode);c.backup_edges=[];c.timed_tx=True
  before=bytes(f);assert c.run()[0]==4 and not c.writes and bytes(f)==before
  rate=96000 if mode>=3 else 44100
  rng=random.Random(44+mode);clock=0.;last=0;pol=-1;buf=array.array('h');path=d/'capture.wav'
  with wave.open(str(path),'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
   w.writeframes(array.array('h',[100]*rate).tobytes())
   for t in c.backup_edges:
    clock+=t*rate/3500000+rng.uniform(-.15,.15);end=round(clock);n=end-last;last=end
    buf.extend([100+pol*10000+rng.randint(-250,250)]*n);pol=-pol
    if len(buf)>65536:w.writeframes(buf.tobytes());buf=array.array('h')
   buf.extend([100+pol*10000]*100);w.writeframes(buf.tobytes())
  assert from_wav(path)==expected
  subprocess.run(['node','test.js','capture.wav'],cwd=d,check=True)
  r=SaveReceiver(rate)
  for t in c.backup_edges[:-1]:r.pulse(t*rate/3500000)
  try:r.result()
  except ValueError:pass
  else:raise AssertionError('truncated transfer accepted')
  print('TX',mode,'rate',rate,'DSA exact, Python + HTML, truncation refused',flush=True)
