# DanSnap Archive 48K for the grey ZX Spectrum +2 — v1.0 MAX

**English** | [Castellano](README.es.md)

A modern Transtape for 48K games on the grey ZX Spectrum +2. This independent edition combines the 48K archive's larger storage pool with a compatibility patch for the Dandanator menu and AY audio output on the +2.

**This is NOT a native 128K snapshot manager.** Launch the original DanSnap 48K entry from the Dandanator menu to enter 48 BASIC, then load a 48K game from cassette/EAR. The 128K memory paging is locked in that session. For 128K games, use the separate [128K MAX edition](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-128k) instead.

![Archive menu (illustrative preview)](MENU_PREVIEW.png)

## Features and advantages

- 356 KiB of dynamic snapshot space in a 512 KiB cartridge (89 × 4 KiB sectors).
- 80 KiB more available than native 128K MAX (276 KiB), approximately 29% more storage.
- Automatic lossless compression, named snapshots, variable-size entries, used/free counters and deletion.
- Persistent saves, redundant catalogue and CRC32 integrity checks; no computer or SD card needed during ordinary saving/restoring.
- Individual snapshot export and full flash backup through AY audio, via the original SOUND output next to TV.
- Five export rates, up to approximately 4×; individual import at normal, 1.43× or 1.78× through EAR.
- Offline HTML tools to convert recordings to DSA/ROM, generate import WAVs and extract individual saves from ROM backups.

| Edition | Intended machine / mode | Available archive space | Export |
|---|---|---:|---|
| 48K MAX | Spectrum 48K | 356 KiB | MIC / beeper |
| 48K MAX for +2 | Grey +2 in 48 BASIC | 356 KiB | AY / SOUND |
| 128K MAX | Grey +2, 128K games | 276 KiB | AY / SOUND |

A 48K game may compress to almost the same size in both editions: unused 128K banks compress well. The benefit is mainly the additional **80 KiB of archive capacity**, not necessarily smaller files. A logical 48K capture is 64 KiB before compression (48 KiB RAM plus its 16 KiB control/ROM window).

## Installation

Use ROM Generator **10.4.3** to create a fresh 512 KiB ROMSET with exactly these entries, in order:

1. Original DanSnap **48K** (Extras).
2. Included `DanSnap_Archive_48K_PLUS2_1.0_MAX_EN.mld`.
3. Launch Multiply (Extras).

If desired, rename entry 2 to `DanSnap 48K +2 MAX 1.0` in the generator. Generate the unpatched ROMSET. Then run the included patcher (Python 3, no dependencies):

```powershell
python .\patch_plus2.py .\MyROM.rom
```

Flash **MyROM_PLUS2.rom**, not the input ROM. The patch checks firmware signatures, the exact supplied MLD and blank archive sectors. It never writes the input or overwrites an existing output. Do not patch a backup or add games. Flashing a new ROMSET erases existing saves: export them first.

See the [full manual](MANUAL.md) for all operations. The internal Archive title remains `DANSNAP ARCHIVE 1.0 48K` because the binary is identical to the tested AY edition.

## Limitations and validation

- Tested on the author's real grey +2 with CTX Multiply Plus V2: 48 BASIC entry, capture, archive save/restore, and a full flash export at 4× verified across all 128 sectors. Comparison against the clean ROM confirmed that only the active capture and archive sectors changed.
- No native 128K games, no additional games in the ROMSET, no capture of games launched through Multiply in the tested workflow.
- Export uses SOUND, which is **output only**. Import requires a working EAR input (the author has an EAR modification); a cassette adapter is an unverified alternative. Stock SOUND is not an input.
- Individual import/export routines share the established 48K DSA/audio protocol. AY export and import paths have software tests; individual audio round-trip on this precise +2 edition has not been separately confirmed in the reported hardware tests.
- A 48K DSA stays a 48K DSA; it is not a native 128K snapshot. Cross-machine restoration can depend on the captured ROM state.
- +2A/+2B/+3, original 128K and clones have not been independently validated.
- Never interrupt flash writes. Maintain external backups.

## Source and credits

The original Archive code, builder, audio tools, patcher and tests are included. No third-party ROMSET, DanSnap firmware or game is distributed. Users supply their own ROM Generator and components. The patcher contains narrowly scoped compatibility code and checks for the known generator version; it does not redistribute the menu firmware or original DanSnap.

See [credits](CREDITS.md), [licence](LICENSE.txt), [changelog](CHANGELOG.md) and [technical notes](TECHNICAL.md).
