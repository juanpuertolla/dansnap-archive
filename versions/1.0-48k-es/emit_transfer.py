"""One-save audio stage. Same send timing as full backup, standard tape timings on input.
Header packet D5 42 FF, count+16 name, CRC of FF-padded 4K header.
Data D5 42 index, 4096 bytes, CRC32. Sector indexes are logical, never physical.
"""
def emit_transfer(z,m):
 E,L,J,C,A,R,W,H,D,B,CP=z.emit,z.label,z.jp,z.call,z.ld_a,z.lda,z.sta,z.hl,z.de,z.bc,z.cmp
 M=lambda n:z.opw(0xcd,m[n])
 G=lambda n,cond=None:z.opw({None:0xc3,'z':0xca,'nz':0xc2,'c':0xda,'nc':0xd2}[cond],m[n])
 # Export logical sequence. get_record already populated name and map.
 L('single_export');z.border(1);H('export_one_msg');M('statusline')
 C('tx_setup');A(0);W('level');M('clearbuf');R(m['declared']);W(0x9000);W(m['needed'])
 H(m['namebuf']);D(0x9001);B(16);E(0xed,0xb0)
 A(255);W('packet_index');B(17);C('send_packet')
 M('map_reset');A(0);W('packet_index')
 L('single_send_loop');M('map_next');M('read_sector');B(4096);C('send_packet')
 R('packet_index');E(0x3c);W('packet_index');H(m['needed']);E(0xbe);J('single_send_loop','nz');G('success')
 L('send_packet');E(0xc5);M('crcinit');M('crcblock');C('pilot')
 for x in (0xd5,0x42):A(x);C('byte')
 R('packet_index');C('byte');E(0xc1);H(0x9000)
 L('send_packet_data');E(0x7e);C('byte');E(0x23,0x0b,0x78,0xb1);J('send_packet_data','nz')
 for i in range(4):R(m['crc'+str(i)]);E(0x2f);C('byte')
 E(0xc9)
 # Input header: check name, CRC, number of sectors before any erase.
 L('single_import');z.border(1);H('wait_msg');M('statusline')
 M('clearbuf');A(255);W('packet_index');B(17);C('read_packet')
 R(0x9000);E(0xb7);G('error','z');CP(18);G('error','nc');W(m['needed']);W(m['declared'])
 H(0x9001);D(m['namebuf']);B(16)
 L('import_name');E(0x7e);CP(32);G('error','c');CP(91);G('error','nc');E(0x12,0x23,0x13,0x0b,0x78,0xb1);J('import_name','nz')
 M('allocate');A(0);W(m['mode']);M('map_reset');A(0);W('packet_index')
 L('single_receive_loop');H('wait_msg');M('statusline');B(4096);C('read_packet')
 M('saving');M('map_next');W(m['dst']);M('erase');R(m['dst']);M('program');R(m['dst']);M('verify')
 R('packet_index');E(0x3c);W('packet_index');H(m['needed']);E(0xbe);J('single_receive_loop','nz')
 M('checking');G('import_validate')
 # Receive one packet, exact index and payload length. CRC on padded buffer.
 L('read_packet');E(0xc5);A(0);W('phase');H(0);z.opw(0x22,'data_pos')
 C('show_packet');C('rx_sync');A(1);W('phase')
 # The first byte is always at the proven normal tape speed. D5 means
 # a legacy normal packet; A1/A2 select the two turbo data timings.
 C('rx_byte');CP(0xd5);J('normal_header','z');CP(0xa1);J('turbo_slow','z');CP(0xa2);J('bad_header','nz')
 A(2);W('rx_mode');A(19);J('turbo_set')
 L('turbo_slow');A(1);W('rx_mode');A(31)
 L('turbo_set');W('fast_threshold_value');J('read_fast_packet')
 L('normal_header');C('rx_byte');CP(0x42);J('bad_header','nz')
 C('rx_byte');H('packet_index');E(0xbe);J('bad_header','nz')
 E(0xc1);A(2);W('phase');H(0x9000)
 L('recv_data');C('rx_byte');E(0x77,0x23,0x0b,0x78,0xb1);J('recv_data','nz')
 A(3);W('phase');H('packet_crc');B(4)
 L('recv_crc');C('rx_byte');E(0x77,0x23,0x0b,0x78,0xb1);J('recv_crc','nz')
 L('verify_packet');z.border(1);M('crcinit');M('crcblock');H('packet_crc')
 for i in range(4):R(m['crc'+str(i)]);E(0x2f,0xbe);J('bad_crc','nz');E(0x23)
 E(0xc9)
 # EAR bit 6. Poll in uncontended upper RAM, fixed high port byte=0.
 # 49 T per poll. Standard pulse timing on import; export unchanged.
 # Data still valid with substantial clock/interrupt/level variation.
 L('rx_edge');R('rx_level');E(0x4f,0x06,0)
 L('rx_poll');E(0xaf,0xdb,0xfe,0xa9,0xe6,64);J('rx_edge_found','nz')
 E(0x10,0);z.b[-1]=(z.labels['rx_poll']-(z.base+len(z.b)))&255
 A(255);E(0xc9)
 # rx_level contains input polarity (bit 6), fixed ULA bias (bit 3),
 # and border colour (bits 0-2). Toggle polarity and yellow/black;
 # mask out bit 6 for an uncontended high port byte. Same instruction timing.
 L('rx_edge_found');E(0x79,0x79,0xe6,0x46,0xee,0x4e);W('rx_level');E(0xe6,15,0xd3,0xfe,0x78,0x2f,0xc9)
 # Standard Spectrum pilot 2168T, sync 667T + 735T, data pairs 855T / 1710T.
 # Timing window is for loop counts, measured after per-call overhead.
 # The 48K ULA input bias depends on output bits 3/4. Keep MIC-off
 # (bit 3 = 1, bit 4 = 0), as during conventional ROM tape loading.
 L('rx_sync');z.border(9);A(0);W('pilot_peak');W('last_pulse');W('rx_mode')
 E(0xaf,0xdb,0xfe,0xe6,64,0xf6,8);W('rx_level');H(22000);E(0x16,0)
 L('rx_sync_loop');C('rx_edge');W('last_pulse');CP(22);J('rx_sync_short','c');CP(76);J('rx_sync_pilot','c');J('rx_sync_clear')
 L('rx_sync_short');CP(3);J('rx_sync_clear','c');E(0x7a);CP(12);J('rx_sync_clear','c')
 C('rx_edge');W('last_pulse');CP(3);J('rx_sync_clear','c');CP(22);J('rx_sync_clear','nc');J('rx_sync_done')
 L('rx_sync_clear');E(0x16,0);J('rx_sync_wait')
 L('rx_sync_pilot');E(0x7a);CP(32);J('rx_sync_wait','nc');E(0x14,0xe5);H('pilot_peak');E(0x7a,0xbe);J('rx_no_peak','c');E(0x77);L('rx_no_peak');E(0xe1)
 L('rx_sync_wait');E(0x2b,0x7c,0xb5);J('rx_sync_loop','nz');H('sync_error_msg');J('rx_fail')
 L('rx_sync_done');E(0xc9)
 L('rx_byte');E(0xc5,0xd5,0x16,8,0x1e,0)
 L('rx_bit');C('rx_class');W('first_bit');C('rx_class');E(0xe5);H('first_bit');E(0x86,0xe1)
 # Use the sum of both half-wave durations, so asymmetric shapes do not
 # misclassify the bit. CRC32 still validates every packet.
 CP(7);J('bad_pair','c');CP(90);J('bad_pair','nc');CP(36);E(0x3f,0xcb,0x13,0x15);J('rx_bit','nz')
 E(0x7b,0xd1,0xc1,0xc9)
 L('rx_class');C('rx_edge');W('last_pulse');CP(255);J('bad_timeout','z');CP(1);J('bad_short','c');CP(64);J('bad_long','nc');E(0xc9)
 # Receive the entire turbo packet continuously at C000..D006.
 # No call/return, memory phase loads or header checks between bytes.
 # 4K payload + 3 header + 4 CRC; C000..D006 is free until decompression.
 L('read_fast_packet');E(0xc1,0xc5,0x60,0x69);D(7);E(0x19);A(2);W('phase');C('rx_fast_stream');A(1);W('phase')
 for i,x in enumerate((0xd5,0x42)):
  R(0xc000+i);CP(x);J('bad_header','nz')
 R(0xc002);H('packet_index');E(0xbe);J('bad_header','nz')
 E(0xc1);A(2);W('phase');H(0xc003);D(0x9000);E(0xed,0xb0)
 D('packet_crc');B(4);E(0xed,0xb0);J('verify_packet')
 L('rx_fast_stream');D(0xc000);E(0x19,0x7d);W('fast_end_lo');E(0x7c);W('fast_end_hi');H(0xc000);R('rx_level');E(0x4f)
 L('fast_byte');E(0x16,8,0x1e,0)
 # IXH is a Z80 temporary register, HL stays the buffer pointer.
 L('fast_bit');C('fast_edge');E(0xdd,0x67);C('fast_edge');E(0xdd,0x84);J('fast_bad_pair','c')
 E(0xfe);L('fast_threshold_value');E(31)
 E(0x3f,0xcb,0x13,0x15);J('fast_bit','nz')
 E(0x73,0x23,0x7d,0xfe);L('fast_end_lo');E(0);J('fast_byte','nz')
 E(0x7c,0xfe);L('fast_end_hi');E(0);J('fast_byte','nz')
 E(0x79);W('rx_level');E(0xc9)
 L('fast_edge');E(0x06,0,0xaf)
 L('fast_poll');E(0xdb,0xfe,0xa9,0xe6,64);J('fast_found','nz')
 E(0x10,0);z.b[-1]=(z.labels['fast_poll']-(z.base+len(z.b)))&255
 A(255);W('last_pulse');J('bad_timeout')
 L('fast_found');E(0x79,0x79,0xe6,0x46,0xee,0x4e,0x4f,0xe6,15,0xd3,0xfe,0x78,0x2f,0xc9)
 L('fast_bad_pair');W('last_pulse');J('bad_pair')
 # Status updates must never run between data pulses. Render before sync or after failure.
 L('show_packet');H('packet_msg');D(0x4860);M('draw16')
 R('packet_index');E(0x3c);D(0x4867);M('draw3');R(m['needed']);D(0x486b);M('draw3');E(0xc9)
 for label,msg in [('bad_header','CABECERA ERROR'),('bad_crc','CRC BLOQUE ERROR'),('bad_short','PULSO CORTO'),('bad_long','PULSO LARGO'),('bad_timeout','SIN FLANCO'),('bad_pair','PAREJA INVALIDA')]:
  L(label);z.opw(0x22,'data_pos');H(label+'_msg');J('rx_fail')
  L(label+'_msg');E(*msg.ljust(16).encode())
 L('rx_fail');E(0xe5);z.border(2)
 H('diag_msg');D(0x5080);M('draw16')
 R('phase');E(0xc6,48);D(0x5085);M('drawchar')
 R('last_pulse');D(0x508b);M('draw3')
 H('pos_msg');D(0x5090);M('draw16')
 R('data_pos_hi');D(0x5094);C('hexbyte')
 R('data_pos');D(0x5096);C('hexbyte')
 H('pilot_diag');D(0x50e0);M('draw16');R('pilot_peak');D(0x50eb);M('draw3');E(0xe1);G('finish')
 L('hexbyte');E(0xf5,0x07,0x07,0x07,0x07,0xe6,15);C('hexnibble');E(0xf1,0xe6,15)
 L('hexnibble');CP(10);J('hex_digit','c');E(0xc6,7)
 L('hex_digit');E(0xc6,48);M('drawchar');E(0xc9)
 L('data_pos');E(0);L('data_pos_hi');E(0)
 for n,t in [('sync_error_msg','SIN SINCRONISMO'),('packet_msg','BLOQUE 000/000  '),('diag_msg','FASE 0 PUL 000  '),('pos_msg','POS 0000        '),('pilot_diag','PILOTO MAX 000  ')]:L(n);E(*t.ljust(16).encode())
 for n,size in [('packet_index',1),('packet_crc',4),('rx_level',1),('phase',1),('last_pulse',1),('first_bit',1),('pilot_peak',1),('rx_mode',1)]:L(n);E(*([0]*size))
 for n,msg in [('export_one_msg','EXPORTANDO...'),('wait_msg','ESPERANDO AUDIO')]:L(n);E(*msg.ljust(16).encode())
