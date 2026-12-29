"""Cross-check standalone browser tool against Python and actual Z80 export."""
from test_dynamic import *
from transfer import *
import subprocess,tempfile,array,wave
raw=snapshot(8,1);f=setup();f[22*B:31*B]=raw
c=op(f,1,name='HTML TEST');assert c.border==4
ds=extract_rom(bytes(f));assert len(ds)==1
c=Cpu(f,6,boot=True);c.backup_edges=[];assert c.run()[0]==4
with tempfile.TemporaryDirectory() as d:
 d=Path(d);(d/'test.dsa').write_bytes(ds[0]);(d/'test.rom').write_bytes(f)
 with wave.open(str(d/'capture.wav'),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100)
  pol=-1;buf=array.array('h');clock=0.;last=0
  for t in c.backup_edges:
   clock+=t*44100/3500000;end=round(clock);n=end-last;last=end
   buf.extend([pol*12000]*n);pol=-pol
   if len(buf)>65536:w.writeframes(buf.tobytes());buf=array.array('h')
  buf.extend([pol*12000]*100);w.writeframes(buf.tobytes())
 script=Path('DanSnap_128K_Snapshots_v1.0.html').read_text().split('<script>')[1].split('</script>')[0]
 (d/'app.js').write_text(script)
 (d/'test.js').write_text("""
 const fs=require('fs'),assert=require('assert'),m=require('./app.js');
 (async()=>{let data=fs.readFileSync('test.dsa'),rom=fs.readFileSync('test.rom'),w=fs.readFileSync('capture.wav');
 const a=b=>new Uint8Array(b),eq=(x,y)=>assert(Buffer.from(x).equals(y));
 eq(m.extractRom(a(rom))[0],data);
 eq(await m.decodeWav(w.buffer.slice(w.byteOffset,w.byteOffset+w.length),0,8),data);
 let bad=a(data);bad[30]^=1;assert.throws(()=>m.readDSA(bad));
 for(let speed=0;speed<3;speed++)fs.writeFileSync('send'+speed+'.wav',m.makeWav(a(data),2,44100,speed));console.log('HTML decode, ROM extract, CRC and WAV generation passed')})().catch(e=>{console.error(e);process.exit(1)});
 """)
 subprocess.run(['node','test.js'],cwd=d,check=True)
 # Feed HTML-generated WAV to Z80 pulse-level receiver.
 for speed in range(3):
  with wave.open(str(d/f'send{speed}.wav'),'rb') as w:
   a=array.array('h');a.frombytes(w.readframes(w.getnframes()));rate=w.getframerate()
   assert max(a)==32767 and min(a)==-32767
  counts=[];last=None;state=0
  for i,v in enumerate(a):
   if not v:continue
   new=1 if v>0 else -1
   if new!=state:
    if last is not None:counts.append(min(255,round((i-last)*3500000/rate/49)-2))
    last=i;state=new
  g=setup();c=Cpu(g,7,boot=True);c.fast_codec=True;c.input_edges=iter(counts)
  assert c.run()[0]==4 and raw_from(g,catalog(g)[1][0])==raw
  print(speed,'HTML PCM -> Z80 receiver -> verified snapshot passed',flush=True)
