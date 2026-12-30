# DanSnap Archive MAX

[English](README.md) | [Espanol](README.es.md)

<!-- 128K-RELEASE-1.0 -->
## New: 128K v1.0 MAX

[Download 128K v1.0](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-128k) | [128K README](versions/1.0-128k-en/README.md) | [128K manual](versions/1.0-128k-en/MANUAL.md)

276 KiB of dynamic storage, AY export up to 4x, individual EAR import and full flash backup. Tested on grey +2 with added EAR input. The existing 48K editions remain below.

<!-- END 128K-RELEASE-1.0 -->

# DanSnap Archive 48K — v1.0 MAX

**English** | [Español](README.es.md)

**Downloads:** [English v1.0 MAX (recommended)](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-en) · [Spanish v1.0 MAX](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-es)

A modern take on the Transtape for the ZX Spectrum 48K, using the Dandanator Mini / Multiply as a permanent snapshot archive.

DanSnap Archive extends the original DanSnap workflow: freeze a running game or program, then compress, name, store and restore multiple snapshots in the cartridge's flash memory. Your saved games survive power-off, and you do not need an SD card or a computer to save or restore them once the ROMSET is installed.

![DanSnap Archive menu with example entries](versions/1.0-48k-en/MENU_PREVIEW.png)

## Features

- 356 KiB of dynamically allocated snapshot storage, out of 512 KiB of flash.
- Automatic compression on the Z80 and names of up to 16 characters.
- Save, restore and delete individual snapshots; display used and free space.
- Redundant catalogue and CRC32 integrity checks.
- Export and import individual snapshots through the Spectrum's MIC and EAR sockets.
- Full flash backup via MIC, with data rates of up to approximately 4×.
- Import via EAR at normal speed, 1.43× or 1.78×.
- Standalone, offline HTML tools for any modern browser on Windows, Linux and other systems.

## Download and installation

Download the appropriate edition above and extract the ZIP. You need a ZX Spectrum 48K and a compatible 512 KiB Dandanator with DanSnap. The software has been tested on a real ZX Spectrum + (48K) with a Multiply Plus V2; compatibility with every hardware revision is not guaranteed.

In Dandanator ROM Generator 10.4.3, create a new ROMSET containing exactly these three entries **in this order**:

1. Original DanSnap 48K (Extras).
2. DanSnap Archive 48K 1.0 MAX (the included MLD for your chosen language).
3. Launch Multiply (Extras).

Do not add games or change the order. The MAX edition reserves as much space as possible for snapshots. Transfer the ROMSET to your device using Multiply or another method supported by your hardware.

**Important:** reprogramming the flash erases existing saved games. Make a backup first.

## Quick start

Load a game from tape or via EAR. With the game running, press the red button and capture a snapshot with the original DanSnap. Return to the main menu with RESET, open DanSnap Archive and press S to save the snapshot under a name.

| Key | Action |
|---|---|
| Q / A | Move up / down |
| S | Save the active snapshot as a new entry |
| L | Restore the selected entry |
| D | Delete (press D again to confirm) |
| C | Check whether a capture and archive entry are present |
| B | Export the entire flash via audio |
| E | Export the selected snapshot via audio |
| I | Import a snapshot via audio |

After a successful restore, press the yellow RESET button and select Launch Snapshot in the original DanSnap. Never interrupt a flash write operation.

## PC tools

- **DanSnap_Snapshots_v1.0.html** (v1.0): exported WAV → DSA; DSA → WAV for import; MAX backup ROM → individual DSA files.
- **DanSnap_Audio_Backup_v1.0.html** (v1.0): full backup WAV → verified 524,288-byte ROM file.

All processing takes place locally. See the [complete English manual](MANUAL.md) or [manual in Spanish](MANUAL.es.md) for installation, transfer rates and troubleshooting. Both the Archive menu and the HTML tools use English labels.

## Capacity and limitations

A logical capture contains 64 KiB before compression (48 KiB of RAM plus the 16 KiB ROM window). Each entry occupies a variable number of 4 KiB sectors. There is no fixed number of save slots: the theoretical limit is 89 single-sector entries, although games normally need several sectors. An incompressible capture may require up to 68 KiB. No space is reserved for additional Z80 game entries in MAX.

This release is for **48K only**. Capturing games launched through Multiply did not work in the tested configuration; load them from tape/EAR instead. Capture while a game or program is running rather than while BASIC is idle. Audio levels and reliable speeds depend on the hardware. Keep backups off the Spectrum. A separate 128K edition is available above.

## Source and licence

The original source, HTML tools, MLD builder and tests are included. To rebuild the MLD:

```bash
cd versions/1.0-48k-en
python -m pip install -r requirements.txt
python build_dansnap.py
python test_ui.py
```

The English edition changes the interface and diagnostic text, and translates the accompanying PC tools. The storage layout, compression and audio protocols remain unchanged. Both the Spanish and English editions have been successfully tested on real Spectrum hardware by the project author. The HTML tools are labelled v1.0 to match the release; their processing logic is unchanged.

This is an independent, unofficial project. See the [credits and third-party notices](CREDITS.md), [changelog](CHANGELOG.md) and [full CC BY-SA 4.0 licence](LICENSE.txt). Third-party components retain their own terms. No games, commercial snapshots, ROMSETs or third-party firmware are included.

<!-- 48K-PLUS2-RELEASE-1.0 -->

## 48K MAX for grey ZX Spectrum +2 - v1.0

[Download +2 edition](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-plus2) | [README](versions/1.0-48k-plus2-en/README.md) | [Manual](versions/1.0-48k-plus2-en/MANUAL.md)

356 KiB of dynamic storage (80 KiB more than native 128K MAX), AY audio export up to 4x and individual EAR import. For 48K games in 48 BASIC only. Requires the included ROM Generator 10.4.3 compatibility patcher.

<!-- END 48K-PLUS2-RELEASE-1.0 -->
