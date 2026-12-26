"""Run locally with supplied ROMs, or simply with no arguments for synthetic tests.
No game data is extracted to disk or bundled.
"""
from pathlib import Path
import argparse,random,struct,zipfile,zlib,math
from reference_codec import *

def zx7(data,expected):
    # Reader for the existing ZX7 container of the user's ROMSET.
    p=mask=bits=0;out=bytearray()
    def byte():
        nonlocal p
        if p>=len(data):raise ValueError('truncated ZX7')
        v=data[p];p+=1;return v
    def bit():
        nonlocal mask,bits
        mask>>=1
        if not mask:mask=128;bits=byte()
        return int(bool(bits&mask))
    out.append(byte())
    while True:
        if not bit():
            out.append(byte())
        else:
            n=0
            while not bit():
                n+=1
                if n>16:raise ValueError('bad ZX7 gamma')
            if n==16:break
            length=1
            for _ in range(n):length=(length<<1)|bit()
            length+=1;d=byte()
            if d>=128:
                top=0
                for _ in range(4):top=top*2+bit()
                d=(d&127)+(top<<7)+128
            d+=1
            if d>len(out) or len(out)+length>expected:raise ValueError('invalid ZX7 match')
            for _ in range(length):out.append(out[-d])
        if len(out)>expected:raise ValueError('ZX7 output overflow')
    if len(out)!=expected:raise ValueError(('ZX7 length',len(out),expected))
    return bytes(out)

def ram48(rom):
    # Exact first game in supplied 10.4.3 ROMSET must be compressed RAM48.
    if len(rom)!=524288 or rom[3584]<1:raise ValueError('not recognized ROMSET')
    h=rom[3585:3716]
    if h[65:67]!=bytes((1,3)):raise ValueError('not compressed 48K')
    pages=[]
    for i in range(3):
        bank,offset,n=struct.unpack_from('<BHH',h,91+5*i)
        expected=16384-(256 if i==2 else 0)
        if bank==0:page=bytes(expected)
        else:
            pos=bank*16384+offset
            data=rom[pos:pos+n]
            page=data if n==expected else zx7(data,expected)
        pages.append(page)
    pos,n=struct.unpack_from('<HH',h,87)
    pages[2]+=rom[pos:pos+n] if n==256 else zx7(rom[pos:pos+n],256)
    assert all(len(p)==16384 for p in pages)
    return b''.join(pages)

def test():
    rng=random.Random(310)
    tests=[bytes(BLOCK),bytes([255])*BLOCK,bytes(range(256))*16,
           rng.randbytes(BLOCK),bytes([1,1,1,2])*1024]
    for _ in range(40):
        b=rng.randbytes(BLOCK);mutable=bytearray(b)
        for i in range(5):start=rng.randrange(3800);mutable[start:start+200]=bytes([i])*200
        tests.append(bytes(mutable))
    for b in tests:
        c=encode(b);assert len(c)<=BLOCK and decode(c)==b
    for bad in [b'',b'\xc0\x00\x00',b'\xc0\x01\x00',b'\x7f\x12',b'\x00\x80']:
        try:decode(bad)
        except ValueError:pass
        else:raise AssertionError(bad)
    raw=rng.randbytes(65536);t,d=pack(raw);assert len(d)==65536 and unpack(t,d)==raw
    try:allocate(raw,32768)
    except ValueError:pass
    else:raise AssertionError('oversize accepted')
    try:unpack(t,d[:-1]+bytes([d[-1]^1]))
    except ValueError:pass
    else:raise AssertionError('corruption accepted')
    print('TESTS OK: 45 block roundtrips, fallback, malformed streams, overflow, CRC, capacity refusal')

def report(name,raw):
    t,p=pack(raw);assert unpack(t,p)==raw
    n=len(p); sectors=math.ceil(n/4096)
    print(f'{name:30} {n:6} bytes  {n/1024:6.2f} KiB  {100*(1-n/65536):5.1f}% ahorro  {sectors:2} sectores  ',end='')
    print(' '.join(f'{k}K:{"SI" if n<=k*1024 else "NO"}' for k in (32,40,48,56,64)))
    return n

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--base-rom',type=Path,help='clean DanSnap 0.2.1/0.3 ROMSET')
    ap.add_argument('--game-rom',type=Path,help='user ROMSET first game = compressed RAM48')
    ap.add_argument('--source-zip',type=Path,help='Dandanator source archive with test 48K loader snapshot')
    args=ap.parse_args();test()
    rng=random.Random(5)
    template=args.base_rom.read_bytes()[27*16384:28*16384] if args.base_rom else bytes([255])*16384
    assert len(template)==16384
    # Clean original manager bank, NOT a saved DanSnap capture header: approximation.
    report('BASIC sintetico',template+bytes(49152))
    report('RAM 48K aleatoria',template+rng.randbytes(49152))
    report('64K aleatorios',rng.randbytes(65536))
    if args.game_rom:report('Arkanoid (aproximacion)',template+ram48(args.game_rom.read_bytes()))
    if args.source_zip:
        with zipfile.ZipFile(args.source_zip) as z:
            path=next(n for n in z.namelist() if n.endswith('/loader.48.sna'))
            raw=z.read(path);assert len(raw)==49179
            report('Loader 48K (aproximacion)',template+raw[27:])
