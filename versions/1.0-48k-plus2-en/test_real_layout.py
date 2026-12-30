"""Read-only startup check with the actual built ROM and encode sample user data.
No game data is returned or written to disk."""
import sys
from pathlib import Path
from test_dansnap import Cpu,p
from reference_codec import decode
from benchmark import ram48
from struct import unpack
rom=bytearray(Path(sys.argv[1]).read_bytes())
game=Path(sys.argv[2]).read_bytes()
assert len(rom)==524288
c=Cpu(rom,3,1,boot=True)
print('actual ROM startup, empty capture',c.run(),c.writes,flush=True)
assert c.border==5 and not c.writes
raw=rom[27*16384:28*16384]+ram48(game)
n=0
for i in range(0,len(raw),4096):
 c=Cpu(rom,3);data=raw[i:i+4096];c.mem[0x9000:0xa000]=data
 c.pc=p.z.labels['encode'];c.push(p.z.labels['halt']);c.run()
 addr=p.z.labels['enc_len'];size=int.from_bytes(c.mem[addr:addr+2],'little')
 assert decode(c.mem[0xa000:0xa000+size])==data
 print('block',i//4096,size,flush=True);n+=size
print('Z80 Arkanoid approximation',n,'bytes',n/1024,'KiB',flush=True)
assert n<=40960
