# DanSnap Archive 128K MAX — user manual v1.0

## 1. Install

Use Dandanator ROM Generator 10.4.3 and a compatible 512 KiB Dandanator with Multiply. Back up existing flash before replacing its ROMSET. Insert Original DanSnap **128K**, Archive 128K MAX MLD, then Launch Multiply, in this order. Generate a 524,288-byte ROMSET and transfer using the supported method. No additional games. If INVALID MAP appears, check the selected DanSnap model and entry ordering.

## 2. Capture and archive

Load your own program or game using tape/EAR in 128K mode. With the program running, press the red button and let the original DanSnap capture finish. Use RESET to launch Archive. Press S, type up to 16 characters and press ENTER. Wait for OPERATION OK (green), then RESET. Q/A selects entries; L copies a selected archive to the active DanSnap area. After a successful L, RESET and launch the original DanSnap snapshot. D twice deletes an entry; C checks availability. A failed operation does not mean success; keep external backups.

## 3. Export audio

Connect SOUND out (on the grey +2) to the PC's audio input. Record uncompressed mono PCM 16-bit WAV at 96 kHz. Choose E for one selected entry, or B for the entire flash. Select a speed:
| Key | Rate (approx.) |
|---|---|
| 1 | Normal |
| 2 | 1.4× |
| 3 | 1.8× |
| 4 | 3× |
| 5 | 4× |

Start recording before selecting the speed; stop only after green OPERATION OK. Avoid clipping. The AY generates data pulses, and the border alternates yellow/black. No extra amplification is required universally; match the interface to your equipment. Try normal speed if fast modes fail.

Open the 128K Snapshots HTML, select the recorded WAV and Process. Keep the saved DSA. For a full backup use Audio Backup HTML and Recover ROMSET; all 128 sectors must pass CRC32. Keep the resulting 524,288-byte ROM. Opening that ROM with the 128K Snapshots HTML extracts individual saves. A verified full backup can be written back using your cartridge's normal ROMSET programming workflow (this replaces current contents).

## 4. Import audio

The original grey +2 SOUND connector is output-only. An external EAR input is required for direct audio injection; tested with a modified +2. A cassette adapter may work but has not been tested with this version.

Open the 128K Snapshots HTML, select a 128K DSA, set Normal, Turbo 1.43× or Fast turbo 1.78×, and Process. Save the WAV. Connect the PC output to EAR, press I and play the WAV. Keep block gaps at the default unless testing independently. Start at normal speed and use a clean, unclipped playback signal. Wait for OPERATION OK and verify the imported entry by restoring it. Do not erase the original backup until verified. A 48K DSA is incompatible.

## 5. Capacity and layout

512 KiB flash, 144 KiB active capture (16 KiB control + 128 KiB RAM), 276 KiB payload pool (69 sectors), two 4 KiB catalogue sectors. Payload sectors 5–7 and 22–87; catalogue 20–21; active snapshot 88–123. Zero-based 16 KiB banks: menu 0, loader 1, Multiply 2–3, Archive 4–21, DanSnap 22–30, diagnostics 31. Up to 37 sectors can be needed for one incompressible capture. Maximum theoretical entries: 69 one-sector saves; actual capacity depends on compression. No additional game slots. Archive catalogue DSA5, model byte 128 in DSA1, individual audio packet kind 0x43; full backup kind 0x41.

## 6. Troubleshooting

- INVALID MAP: check DanSnap 128K, exact order, no games, paging unlocked.
- NO SNAPSHOT: capture with original DanSnap first.
- Not enough space: delete unwanted saves only after making backups.
- Audio CRC errors: try a lower speed, confirm PCM 16-bit, 96 kHz and clean recording. Use the HTML automatic threshold retries.
- Import errors: verify EAR connection, 128K DSA and appropriate playback level. Try normal speed.
- Do not reset during compression, flash programming, restore or import.

Confirmed on real grey +2 with added EAR, including 4× individual and full flash export. Other models require validation. See [credits](CREDITS.md).
