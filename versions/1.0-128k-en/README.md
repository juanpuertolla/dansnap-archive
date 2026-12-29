# DanSnap Archive 128K — v1.0 MAX

**English** | [Español](README.es.md)

A modern take on the Transtape for the ZX Spectrum 128K. Capture a running game or program with the original DanSnap, then compress, name, store and restore multiple snapshots in the Dandanator's flash. Saves survive power-off.

![Archive menu with example saves](MENU_PREVIEW.png)

- 276 KiB of dynamic storage (69 × 4 KiB sectors) in a 512 KiB cartridge.
- Automatic Z80 compression; names up to 16 characters, variable-size entries, delete and reclaim space.
- Redundant catalogue, snapshot and transfer CRC32 verification.
- Individual snapshot export and full flash backup through the AY sound chip, up to 4×.
- Individual import via EAR at normal, 1.43× or 1.78×.
- Offline HTML tools to convert recordings to DSA/ROM, create import WAVs and extract saves from a full backup.

## Hardware and installation

Validated on an actual grey ZX Spectrum +2 with Dandanator Multiply Plus V2 and a modified EAR input. The original 128K is a target, but has not been separately validated; +2A/+2B/+3 compatibility is unverified. The English firmware and PC tools are supplied with bilingual documentation.

Create a new ROMSET in Dandanator ROM Generator 10.4.3 with exactly these entries, in order:

1. Original DanSnap **128K** from Extras (8 reserved RAM slots).
2. `DanSnap_Archive_128K_1.0_MAX_EN.mld`.
3. Launch Multiply from Extras.

Do not add games or change the order. The ROMSET must be 524,288 bytes. Back up existing saves before reflashing; changing the ROMSET can erase them. The program checks the flash layout before permitting writes. Load games from tape/EAR, and capture a running program; Multiply-launched games were not supported in the tested workflow. Do not select 48 BASIC or lock paging before launching Archive.

## Quick start

See the [complete manual](MANUAL.md) or [manual in Spanish](MANUAL.es.md).

| Key | Action |
|---|---|
| Q / A | Select entry |
| S | Save active DanSnap capture with a name |
| L | Restore selected entry to DanSnap |
| D | Delete selected entry (D again confirms) |
| C | Check capture/archive |
| E | Export selected entry to audio |
| I | Import an individual snapshot |
| B | Export entire flash to audio |

After L, wait for green, press RESET and launch the original DanSnap snapshot. Do not reset while working. Export from the stock SOUND jack on the grey +2, which is an output only. Import needs an EAR input (validated with a modified +2); a cassette audio adapter is an untested alternative for this project.

## PC tools

- `DanSnap_128K_Snapshots_v1.0.html` — WAV → DSA, DSA → WAV, ROMSET → DSA.
- `DanSnap_Audio_Backup_v1.0.html` — full backup WAV → ROM; shared with 48K.
- Record PCM mono, 16-bit, 96 kHz for all speeds. 44.1 kHz is also suitable for normal and lower export speeds.
- 128K DSA files are incompatible with 48K DSA files. The full ROM backup protocol is shared.
- All processing is local. The decoder only produces files when the required integrity checks pass.

## Validation

The project author confirmed saving, restoring (including AY audio), persistence, deleting entries, exporting an individual save at 4×, full ROM export at 4× (128 sectors verified) and individual import on a real grey +2 with EAR modification. Import speed in that hardware test was not specified. Timing simulations cover the five export modes and three import modes.

The 1.0 release changes only the displayed version from validated 0.1.2 in the MLD; executable bytes and address layout are unchanged.

## Source and licence

Build with `python -m pip install -r requirements.txt`, then `python build_dansnap.py`. Tests use synthetic data and a CPU/PIC model. See [credits](CREDITS.md), [changelog](CHANGELOG.md) and [CC BY-SA 4.0 licence](LICENSE.txt). This independent project does not redistribute original ROMSETs, games, third-party firmware or commercial snapshots.
