"""Full 128-sector backup through emitted Z80 control/bit code, synthetic WAV.
The PIC timing, edge delay and CRC computation are accelerated; the actual
hardware signal timing and quality remain to be verified on a real Spectrum.
"""
from test_dansnap import *
from receiver import Receiver,decode_wav
import tempfile,random,wave,array,zlib,os
f=setup()
# Keep basic layout valid; replace most active data by uniform sectors to keep
# runtime manageable. Include random raw sectors and non-FF uniform sectors.
f[22*B:31*B]=bytes([0xff])*9*B
f[22*B+0x3fea:22*B+0x3fec]=bytes([22,0xc8]);f[22*B+0x3ffc:22*B+0x3fff]=b'MLD'
f[23*B]=1
f[28*B:28*B+4096]=bytes([0x42])*4096
f[1*B:1*B+4096]=random.Random(42).randbytes(4096)
expected=bytes(f)
speed=int(os.environ.get("TX_SPEED",0));c=Cpu(f,4,boot=True,speed=speed);c.backup_edges=[];c.timed_tx=True
print('Z80 export',c.run(),flush=True)
assert c.border==4 and not c.writes and f==expected
assert_result(c,'OPERATION OK')
edges=c.backup_edges
print('edge count',len(edges),flush=True)
# Decode timings without WAV, then with quantization, polarity reversal,
# DC offset, jitter, noise, and leading/trailing silence.
rate=96000 if speed>=3 else 44100
r=Receiver(rate)
for t in edges:r.pulse(t*rate/3500000)
assert r.result()==expected
with tempfile.TemporaryDirectory() as d:
 pth=Path(d)/'backup.wav';rng=random.Random(44)
 with wave.open(str(pth),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
  w.writeframes(array.array('h',[100]*rate).tobytes())
  pol=-1;buf=array.array('h')
  clock=0.0;last=0
  for t in edges:
   clock+=t*rate/3500000+rng.uniform(-.15,.15)
   end=round(clock);n=end-last;last=end
   buf.extend([100+pol*10000+rng.randint(-250,250)]*n);pol=-pol
   if len(buf)>65536:w.writeframes(buf.tobytes());buf=array.array('h')
  buf.extend([100+pol*10000]*100)
  w.writeframes(buf.tobytes())
 # Optional fixture for independent HTML receiver test (only synthetic data).
 import os,shutil
 if os.environ.get('DANSNAP_TEST_WAV'):
  shutil.copyfile(pth,os.environ['DANSNAP_TEST_WAV'])
  Path(os.environ['DANSNAP_TEST_WAV']+'.expected').write_bytes(expected)
 data=decode_wav(pth)
 assert data==expected
 print('WAV verified',len(data),'CRC32',hex(zlib.crc32(data)),flush=True)
 # Damage last CRC bit; receiver must refuse.
 r=Receiver(rate)
 for t in edges[:-1]:r.pulse(t*rate/3500000)
 try:r.result()
 except ValueError:pass
 else:raise AssertionError('truncated transfer accepted')
 print('TRUNCATION REFUSED; ALL PASSED',flush=True)
