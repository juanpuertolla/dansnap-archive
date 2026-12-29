"""Experimental fixed-memory DanSnap block codec, host reference only.
Each 4096-byte block encoded separately; two-entry 1024-bucket dictionary.
No flash writes, ROM patching or copyrighted snapshot data bundled.
"""
import struct, zlib
BLOCK=4096
BLOCKS=36
# Same 4 KiB input/output and bounded 4096-byte hash workspace planned for Z80.
def encode(data):
    if len(data)!=BLOCK: raise ValueError('block length')
    if all(x==data[0] for x in data): return data[:1]
    history=[[-1,-1] for _ in range(1024)]
    out=bytearray(); literals=bytearray()
    def flush():
        if literals:
            out.append(len(literals)-1);out.extend(literals);literals.clear()
    def bucket(i):
        a,b,c=data[i:i+3]
        return (a^((b<<3)|(b>>5))%256^c)|(((a^c)&3)<<8)
    def remember(i):
        if i+2<BLOCK:
            h=history[bucket(i)];h[1],h[0]=h[0],i
    i=0
    while i<BLOCK:
        limit=min(66,BLOCK-i)
        run=1
        while run<limit and data[i+run]==data[i]:run+=1
        longest=0;distance=0
        if limit>=3:
            for prev in history[bucket(i)]:
                if prev<0:continue
                match=0
                while match<limit and data[prev+match]==data[i+match]:match+=1
                if match>longest:longest,distance=match,i-prev
        if run>=3 and run>=longest:
            count=min(run,34);flush();out.extend((0x80+count-3,data[i]))
        elif longest>=3 and distance<=256 and longest<=34:
            count=longest;flush();out.extend((0xa0+count-3,distance-1))
        elif longest>=4:
            flush();out.append(0xc0+longest-3);out.extend(struct.pack('<H',distance));count=longest
        else:
            literals.append(data[i]);count=1
            if len(literals)==128:flush()
        for j in range(i,i+count):remember(j)
        i+=count
        # A Z80 implementation will test output capacity before each token.
        # When compressed stream cannot beat the raw block, use original.
        if len(out)>=BLOCK:return data
    flush()
    return bytes(out) if len(out)<BLOCK else data

def decode(blob):
    size=len(blob)
    if size==BLOCK:return bytes(blob)
    if size==1:return bytes(blob)*BLOCK
    if not 2<=size<BLOCK:raise ValueError('encoded length')
    out=bytearray();p=0
    while p<size:
        t=blob[p];p+=1
        n=(t&63)+3 if t>=192 else (t&31)+3 if t>=128 else t+1
        if len(out)+n>BLOCK:raise ValueError('output overflow')
        if t<128:
            if p+n>size:raise ValueError('truncated literal')
            out.extend(blob[p:p+n]);p+=n
        elif t<160:
            if p>=size:raise ValueError('truncated RLE')
            out.extend(bytes([blob[p]])*n);p+=1
        else:
            if t<192:
                if p>=size:raise ValueError('truncated short offset')
                d=blob[p]+1;p+=1
            else:
                if p+2>size:raise ValueError('truncated offset')
                d=struct.unpack_from('<H',blob,p)[0];p+=2
            if not 1<=d<=len(out):raise ValueError('invalid offset')
            for _ in range(n):out.append(out[-d])
    if len(out)!=BLOCK:raise ValueError('output length')
    return bytes(out)

def pack(snapshot):
    """Return metadata + payload. Metadata goes in existing marker sector.
    36x2 bytes of lengths plus a CRC32 for restored raw bytes.
    """
    if len(snapshot)!=BLOCK*BLOCKS:raise ValueError('snapshot length')
    chunks=[encode(snapshot[i:i+BLOCK]) for i in range(0,len(snapshot),BLOCK)]
    table=struct.pack('<36HI',*(len(x) for x in chunks),zlib.crc32(snapshot))
    return table,b''.join(chunks)

def unpack(table,payload):
    if len(table)!=76:raise ValueError('invalid metadata')
    *lengths,crc=struct.unpack('<36HI',table)
    if any(not 1<=n<=BLOCK for n in lengths) or sum(lengths)!=len(payload):
        raise ValueError('invalid lengths')
    raw=bytearray();p=0
    for n in lengths:
        raw.extend(decode(payload[p:p+n]));p+=n
    if zlib.crc32(raw)!=crc:raise ValueError('checksum')
    return bytes(raw)

def allocate(snapshot,capacity):
    """Preflight. Return bytes only if compressed payload fits fixed range.
    Caller must not erase archive before this succeeds."""
    table,blob=pack(snapshot)
    if len(blob)>capacity:raise ValueError('snapshot exceeds capacity')
    return table,blob
