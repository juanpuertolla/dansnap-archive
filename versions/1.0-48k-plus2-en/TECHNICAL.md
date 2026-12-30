# Technical notes — 48K MAX for grey +2

The Archive MLD is byte-identical to the AY Experimental 04 tested on real hardware. Its embedded title deliberately remains the 48K v1.0 title. The 48K archive pool occupies sectors 5–7 and 22–107 (89 sectors); catalogue 20–21; capture banks 27–30. AY export reuses the 2 KiB audio stage at manager-bank offset 0x2800 (no reduction to pool capacity). The 48K compression, DSA1 container and individual audio framing remain unchanged.

The ROM Generator's 48K menu entry is normally disabled on detected 128K hardware. The compatibility patch adjusts the menu's gating for the 48K DanSnap entry on machine type 8 and routes the snapshot command to the proper active capture bank. The existing DanSnap 48K startup selects ROM 48 and locks paging through port 0x7FFD. The patch does not change the original DanSnap bank. The patched menu is external to the MLD, so merely installing the MLD is not sufficient. Only a clean ROMSET made with the verified 10.4.3 firmware is supported.

The patcher validates the exact firmware prefix, original snapshot bank, layout descriptors, MLD digest (with relocation normalised), blank requisite sectors and original patch bytes. It refuses already patched or incompatible ROMs. It produces a separate file and never overwrites an existing one.

## Build and tests

Python 3 required. To reproduce the MLD, use the supplied Pillow version and run:
```sh
python -m pip install -r requirements.txt
python build_dansnap.py
python test_ui.py
python test_tx_edge.py
python test_dynamic.py
python test_html.py
```
HTML tests use Node.js. The full backup simulation is `TX_SPEED=4 python test_backup.py` (shell syntax on Linux; PowerShell: `$env:TX_SPEED='4'; python test_backup.py`). Timing simulation is not an analog circuit model. The real-hardware full export was independently validated by 128 CRC32 checks. The patcher was also tested against the privately supplied reference ROM: injecting the released MLD and applying the patch reproduces the tested Experimental 04 ROM byte for byte. The reference ROM is not redistributed.

The native 48K and native 128K releases remain independent. Existing individual 48K DSA files use the same format as this variant, but restoring across hardware requires a separate compatibility test.
