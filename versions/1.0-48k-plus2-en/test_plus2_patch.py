"""Integration test using privately supplied clean and proven ROMSETs."""
import sys
from pathlib import Path
from patch_plus2 import patch, BANK, PATCHES, digest

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python test_plus2_patch.py original_48k.rom proven_plus2.rom")
    base = bytearray(Path(sys.argv[1]).read_bytes())
    mld = bytearray(Path(__file__).with_name("DanSnap_Archive_48K_PLUS2_1.0_MAX_EN.mld").read_bytes())
    mld[0x3fea] = 4
    base[4*BANK:27*BANK] = mld
    actual = patch(base)
    assert actual == Path(sys.argv[2]).read_bytes()
    allowed = {i for at, old, new in PATCHES for i in range(at, at+len(new))}
    assert {i for i,(a,b) in enumerate(zip(base,actual)) if a!=b} <= allowed
    for pos in (3584, 3585+91, 0x3ffe, 0x1ba, 0x3f80, 4*BANK+1, 5*4096, 112*4096, 27*BANK):
        broken = bytearray(base);broken[pos] ^= 1
        try: patch(broken)
        except ValueError: pass
        else: raise AssertionError(f"Corruption accepted: {pos:X}")
    try: patch(actual)
    except ValueError: pass
    else: raise AssertionError("Already patched ROM accepted")
    print("Exact proven ROM reproduced, unsafe inputs rejected:", digest(actual))
