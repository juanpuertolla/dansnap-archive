"""Patch a user-generated, empty 48K MAX ROMSET for grey +2 compatibility.

Requires Python 3; no dependencies. Never modifies the input ROM.
Only the known ROM Generator 10.4.3 firmware/layout is accepted.
"""
import argparse
import hashlib
from pathlib import Path

BANK = 16384
SECTOR = 4096
MENU_SHA = "c4b140e4367bc38184e392c624215233e8db5324226cc645b15be2972e0f532a"
SNAP_SHA = "8e708a0546f79df38e63d28cd97d1e32e9f5f7819591eadf33fd20f960cf29e8"
MLD_SHA = "bc941ce8760307f12638672c094530b82f3d98f4641b17b9a6a7106102ecd08e"
PATCHES = (
    (0x0b66, bytes.fromhex("3045183d"), bytes.fromhex("c3803f00")),
    (0x01ba, bytes.fromhex("16021804"), bytes.fromhex("c3a03f00")),
    (0x3f80, bytes(19), bytes.fromhex("d2ad0bfe03c2a70b3a537ffe08c2a70bc3ad0b")),
    (0x3fa0, bytes(29), bytes.fromhex("3a537ffe08c2b83f3afe3ffec3c2b83fdd7e42fec3cabe011602c3c201")),
)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def patch(data):
    require(len(data) == 32 * BANK, "Expected a 512 KiB ROMSET.")
    require(data[3584] == 3, "Exactly three ROMSET entries required.")
    for i, (bank, count, kind) in enumerate(((27, 1, 0xc3), (4, 23, 0x83), (2, 2, 0x83))):
        off = 3585 + i * 131
        require(data[off+91:off+96] == bytes((bank, 0, 0, count, 0))
                and data[off+66] == kind,
                "Invalid entry order or type. Use DanSnap 48K, Archive +2, Multiply.")
    require(data[0x3ffe:0x4000] == bytes((0xc3, 28)), "Not a 48K DanSnap configuration.")
    for at, old, new in PATCHES:
        require(data[at:at+len(old)] == old, f"Unexpected bytes at 0x{at:04X}; wrong or already patched firmware.")
    require(digest(data[:3584]) == MENU_SHA, "Unsupported menu firmware; use ROM Generator 10.4.3.")
    require(digest(data[27*BANK:28*BANK]) == SNAP_SHA, "Unsupported original DanSnap 48K bank.")
    mld = bytearray(data[4*BANK:27*BANK])
    require(mld[0x3fea] == 4, "Archive relocation is invalid.")
    mld[0x3fea] = 0
    require(digest(mld) == MLD_SHA, "Wrong Archive MLD or nonempty archive. Use the supplied +2 edition.")
    for s in (5, 6, 7, *range(20, 108), *range(112, 124)):
        require(data[s*SECTOR:(s+1)*SECTOR] == b"\xff"*SECTOR,
                f"Sector {s} is not empty. Patch only a newly generated ROMSET.")
    result = bytearray(data)
    for at, old, new in PATCHES:
        result[at:at+len(old)] = new
    return bytes(result)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    output = args.output or args.input.with_name(args.input.stem + "_PLUS2.rom")
    try:
        require(output.resolve() != args.input.resolve(), "Input and output must be different.")
        result = patch(args.input.read_bytes())
        with output.open("xb") as f:
            f.write(result)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(f"OK: {output}\nSHA256: {digest(result)}\nFlash this new file, not the unpatched input.")

if __name__ == "__main__":
    main()
