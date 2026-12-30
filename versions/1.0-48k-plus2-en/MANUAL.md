# User manual — DanSnap Archive 48K for grey +2 — 1.0 MAX

**English edition | [README](README.md)**

## 1. Before you start

The original DanSnap captures the Spectrum's state. DanSnap Archive stores multiple captures in the Dandanator's flash memory and retains them after power-off. A microSD card is not required for saving snapshots once the ROMSET has been installed.

You need a grey ZX Spectrum +2, a compatible 512 KiB Dandanator with DanSnap, Dandanator ROM Generator 10.4.3 and a way to transfer the ROMSET. Audio transfers also require a computer, a suitable audio cable and recording/playback software such as Audacity.

If you already have saved games, export the flash and extract their DSA files before installing. Do not redistribute ROM images or snapshots containing third-party material without the necessary rights.

## 2. Installation

1. Open ROM Generator and create a new ROMSET.
2. In Extras, add the original DanSnap 48K.
3. Add the included `DanSnap_Archive_48K_PLUS2_1.0_MAX_EN.mld`.
4. In Extras, add Launch Multiply.
5. Check that the ROMSET contains only those three entries, in that exact order, then generate it.

   **Mandatory:** run `python patch_plus2.py MyROM.rom` from the extracted package folder. Flash the resulting `MyROM_PLUS2.rom`, not the original. Python 3 is required. The patcher checks the original firmware, MLD and empty sectors; it does not modify the source.
6. If using Multiply, copy the ROMSET to a compatible FAT32 microSD card and transfer it from the Multiply menu. For other methods, follow the hardware manufacturer's instructions.
7. Wait until the transfer is complete. Open Archive: the initial list should be empty, with 356 KiB free.

Installation overwrites previous flash contents. Do not switch off or reset the Spectrum during the write.

## 3. Saving and restoring

First select the original DanSnap 48K entry in the Dandanator menu to enter 48 BASIC. Load a 48K game from tape or via EAR (or run a program of your own). Do not use 128 BASIC or load games through Multiply. Press the red button to enter the original DanSnap and capture the running program. Wait until it finishes, press the yellow RESET button and open Archive from the main menu.

- **S — Save:** enter a name of up to 16 characters (SYMBOL SHIFT deletes a character) and press ENTER. The manager measures, compresses and saves the capture automatically.
- **Q/A — Select:** move through the list. The yellow row is selected. Up to seven entries are displayed starting from the selection.
- **L — Load:** restore the selected entry to the original DanSnap capture area. When the border turns green, press the yellow RESET button, enter original DanSnap and select Launch Snapshot.
- **D — Delete:** delete the selected entry. Press D again to confirm; any other key cancels.
- **C — Check:** check whether a capture and archive entry are present. L performs full snapshot verification.

After a completed operation, follow `PRESS RESET TO CONTINUE` (press RESET to continue).

| Border colour | Meaning |
|---|---|
| Blue | Working or waiting for audio |
| Green | Operation successful |
| Red | Error |
| Cyan | No active capture |
| Magenta | Invalid archive or memory map |

Yellow/black stripes indicate audio activity. Do not press RESET during flash writes, restores or imports.

## 4. Storage and compression

The cartridge has 512 KiB of flash. The archive uses 356 KiB (89 sectors of 4 KiB) for saved snapshots. The remainder is reserved for the menu, tools, catalogue, active capture and diagnostics. No additional game entries can be added in MAX.

A logical capture contains 64 KiB (48 KiB RAM plus the ROM window). It is automatically compressed and occupies a variable number of sectors. For example, a 35 KiB compressed stream normally uses 36 KiB allocated; 41 KiB uses 44 KiB. An incompressible capture can require 68 KiB because of metadata and sector rounding. The list and counters report allocated space rather than just compressed stream length.

There is no fixed five-slot limit. If there is not enough free space, the manager reports an error without replacing existing entries. Deleting an entry frees its sectors without requiring compaction.

The catalogue alternates between two sectors and uses CRC32. Data is verified before an entry is committed. This helps protect existing entries but cannot guarantee recovery after power loss or hardware failure. Make regular backups.

## 5. Exporting an individual snapshot to the PC

1. Connect the +2's original SOUND output (next to TV) to the computer's audio input.
2. In Audacity, record mono PCM without effects: 44.1 or 48 kHz for modes 1–3, or 96 kHz for modes 4–5.
3. Select an entry, press E and choose a transfer rate:

| Key | Approximate data rate |
|---|---|
| 1 | Normal |
| 2 | 1.4× |
| 3 | 1.8× |
| 4 | 3× |
| 5 | 4× |

SPACE cancels. Rate multipliers apply to data pulses, not to pauses, pilot tones or verification.

4. Wait for the green border. Stop recording and export a 16-bit PCM WAV.
5. Open `DanSnap_Snapshots_v1.0.html`, select the WAV and click **Process file**. The decoder detects the speed.
6. If CRC32 verification succeeds, save the offered DSA file.

A CRC error or incomplete packet means a valid copy has not been recovered. Avoid clipping and check the selected audio channel. Use adaptive detection (initial threshold 0.5%); try a lower speed if errors persist.

## 6. Importing an individual snapshot to the Spectrum

1. In `DanSnap_Snapshots_v1.0.html`, select a DSA file.
2. Choose normal speed, 1.43× turbo or 1.78× fast turbo. Start with a five-second pause between blocks.
3. Click **Process file**. Save the generated WAV; the manual save button remains available to create other copies.
4. Connect the computer's audio output to a working EAR input on the +2. The stock SOUND jack is output only; the author's +2 has a modified EAR input. A cassette adapter is an untested alternative.
5. In Archive, press I. When **WAITING AUDIO** appears, play the complete WAV from the beginning. Do not alter playback speed or trim the silences. Initially try without extra amplification or DSP.
6. Wait for the green border. Press RESET, return to Archive and check that the imported name appears. Press L to restore it, then RESET and Launch Snapshot in original DanSnap.

The imported file retains its name and creates a new entry, even if an entry with the same name already exists. Sufficient free space is required. If errors occur between blocks, try pauses of 10–15 seconds. If reception fails from the start, check the cable, volume and channel. Levels vary between computers and Spectrums. Turn down monitoring speakers if the sound is uncomfortable.

## 7. Full flash backup and restoration

1. Connect SOUND to the computer's audio input and begin recording.
2. In Archive, press B and choose the transfer speed (see section 5).
3. Wait until the border turns green and export the recording as 16-bit PCM WAV.
4. Open `DanSnap_Audio_Backup_v1.0.html`, choose the WAV and click **Recover ROMSET**. A ROM file is created only if all 128 sectors are received in order and pass CRC32 checks.
5. Save the 524,288-byte ROM file and keep the original safe. Backup duration varies with flash contents and transfer speed.
6. To restore, transfer that exact ROM file as a full ROMSET. Do not import it into ROM Generator and regenerate it, as that would lose the archived snapshots.

B is a read-only operation and can be interrupted with RESET. A partial recording cannot serve as a full backup. This exception does not apply to write operations.

## 8. Extracting snapshots from a backup without the Spectrum

Open `DanSnap_Snapshots_v1.0.html` and select a compatible MAX backup ROM. Click **Process file**. A list of archived snapshots appears with buttons to download their individual DSA files. Keep the original ROM intact. Import DSA files into the Spectrum as described in section 6.

Both HTML tools work locally. In supported browsers, a Save As dialog opens after generating a WAV for import or recovering a valid ROM. Otherwise the browser uses its normal download mechanism; enable its option to ask where to save files if you want to choose a destination each time. Manual save buttons remain available.

## 9. Compatibility and troubleshooting

- **INVALID MAP:** check that the three required entries were installed in order, without additional games. If the error persists, preserve your backups and do not force writes.
- **No active capture:** first capture a running game or program using original DanSnap.
- **Red button does not respond in a game launched through Multiply:** this configuration does not support capturing such games; load from tape/EAR instead.
- **Not enough space:** delete an entry only after verifying its backup, or free space by other means.
- **Audio error:** note the displayed block, phase, pulse and position. Try a slower speed, unprocessed PCM recording, the correct channel and 96 kHz sampling for 3×/4× exports.
- The 48K edition rejects DSA files for other models. Archive backups from before 0.5 MAX are not supported for extraction; migrate using a compatible version.
- For 128K games, use the separate native 128K MAX release. The +2A/+2B/+3, original 128K and clones have not been independently tested. The 48K edition for +2 uses AY rather than beeper output.

## 10. Credits

DanSnap Archive is an independent utility requiring original DanSnap and compatible Dandanator hardware. See [CREDITS.md](CREDITS.md) and [LICENSE.txt](LICENSE.txt). Respect the original components' licences. Only the manager's source, MLD and compatibility patcher are distributed; third-party ROMSETs and games are not included.
