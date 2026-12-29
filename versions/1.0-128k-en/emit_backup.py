"""Read-only audio backup stage in manager bank 4, relocated to A000.
Packet: D5 41, sector 0..127, mode 0 raw / 1 uniform, 4096 or 1 data bytes,
IEEE CRC32 of reconstructed 4096-byte sector, little endian.
One AY DAC edge per data bit (MSB first). Slow pilot + long sync.
"""
def build_backup(Z,manager):
    z=Z(0xa000)
    E,L,J,C,A,R,W,H,D,B,CP=z.emit,z.label,z.jp,z.call,z.ld_a,z.lda,z.sta,z.hl,z.de,z.bc,z.cmp
    M=lambda n:z.opw(0xcd,manager[n])
    J('entry');J('single_export');J('single_import')
    L('entry');z.border(1);H('export_msg');D(0x5000);M('draw16')
    C('tx_setup');A(0);W('level');A(0);W('sector')
    L('sector_loop');R('sector');M('read_sector');M('crcinit');M('crcblock')
    # Detect uniform sector. Save its first byte, mode 1 if all bytes match.
    R(0x9000);W('fill');E(0x57);H(0x9000);B(4096)
    L('uniform_loop');E(0x7a,0xbe);J('raw','nz');E(0x23,0x0b,0x78,0xb1);J('uniform_loop','nz')
    A(1);J('mode_set')
    L('raw');A(0)
    L('mode_set');W('kind')
    # Header and data after pilot. Start/stop interval handled by receiver.
    C('pilot')
    for b in [0xd5,0x41]:A(b);C('byte')
    R('sector');C('byte');R('kind');C('byte')
    R('kind');E(0xb7);J('send_raw','z');R('fill');C('byte');J('send_crc')
    L('send_raw');H(0x9000);B(4096)
    L('raw_loop');E(0x7e);C('byte');E(0x23,0x0b,0x78,0xb1);J('raw_loop','nz')
    L('send_crc')
    for i in range(4):R(manager['crc'+str(i)]);E(0x2f);C('byte')
    # Progress: 32 attributes on last row, 4 sectors per cell.
    R('sector');E(0xcb,0x3f,0xcb,0x3f,0x6f,0x26,0);D(0x5ae0);E(0x19,0x36,0x67)
    R('sector');E(0x3c);W('sector');CP(128);J('sector_loop','nz')
    J('tx_done')
    # Send 128 pilot edges; each about 2.7k T states.
    L('pilot');E(0x16,128)
    L('pilot_loop');E(0x06,196);C('edge');E(0x15);J('pilot_loop','nz')
    # Normal = two 256-iteration delays; modes 1..4 add one each.
    R(manager['tx_mode']);E(0x3c,0x57)
    L('sync_outer');E(0x06,0);L('wait_sync');E(0x10,0xfe);E(0x15);J('sync_outer','nz');E(0x06,252);C('edge');E(0xc9)
    # Patch only delay operands in relocated RAM. Flash is read-only.
    L('tx_setup');C('ay_init');R(manager['tx_mode']);E(0x87,0x5f,0x16,0);H('tx_delays');E(0x19,0x7e);W('short_delay');E(0x23,0x7e);W('long_delay');E(0xc9)
    L('tx_delays');E(51,111,31,74,22,56,9,31,4,21)
    # A byte, preserves BC DE HL. E rotate, D = remaining bits.
    L('byte');E(0xc5,0xd5,0x5f,0x16,8)
    L('bit_loop');E(0xcb,0x03);J('long_bit','c')
    E(0x06);L('short_delay');E(55);J('emit_bit')
    L('long_bit');E(0x06);L('long_delay');E(115)
    L('emit_bit');C('edge');E(0x15);J('bit_loop','nz')
    E(0xd1,0xc1,0xc9)
    # AY volume DAC, register 8 selected throughout transmission.
    # Mixer gates tone/noise off; channels B/C muted. No MIC/beeper signal.
    # Extra 50 T per edge; delay shortened by four DJNZ iterations (52 T).
    L('edge');L('delay');E(0x10,0xfe);R('level');E(0xee,14);W('level')
    E(0xc5);B(0xbffd);E(0xed,0x79,0xe6,7,0xd3,0xfe,0xc1,0xc9)
    L('ay_init')
    # Preserve mixer I/O direction bits; mute all three channels first.
    for register in (8,9,10):
        B(0xfffd);A(register);E(0xed,0x79);B(0xbffd);A(0);E(0xed,0x79)
    B(0xfffd);A(7);E(0xed,0x79,0xed,0x78,0xe6,0xc0,0xf6,0x3f)
    B(0xbffd);E(0xed,0x79)
    B(0xfffd);A(8);E(0xed,0x79,0xc9)
    L('tx_done');B(0xbffd);A(0);E(0xed,0x79);z.opw(0xc3,manager['success'])
    for n in ('level','sector','kind','fill'):L(n);E(0)
    L('export_msg');E(*b'EXPORTING ROM   ')
    from emit_transfer import emit_transfer
    emit_transfer(z,manager)
    return z.resolve(),z.labels
