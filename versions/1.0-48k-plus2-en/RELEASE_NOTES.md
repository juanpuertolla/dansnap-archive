# DanSnap Archive 48K for grey +2 — v1.0 MAX

A modern Transtape for **48K games on the grey ZX Spectrum +2**.

- 356 KiB dynamic snapshot space — 80 KiB more than native 128K MAX.
- Named, compressed, persistent snapshots; free-space indicator and deletion.
- AY audio exports of individual snapshots and the entire flash, up to 4×.
- EAR individual import, up to 1.78×, using the existing 48K protocol.
- Standalone offline HTML utilities and English/Spanish instructions.

**Installation:** generate a clean ROMSET in ROM Generator 10.4.3 with the original DanSnap 48K, supplied +2 MLD and Launch Multiply, in this order; apply the included `patch_plus2.py` before flashing. The MLD alone does not enable compatibility. Use 48 BASIC for games; this variant cannot capture native 128K games. SOUND is output only; importing requires a working EAR input.

Real grey +2: capture, save/restore and 4× full backup verified; protected sectors unchanged. Individual audio round-trip in this exact edition remains to be separately confirmed on hardware. See the included manuals and technical notes.

Existing native 48K and 128K releases are unchanged. No third-party ROMSET or game included.
