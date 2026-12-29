"""DanSnap Archive 1.0 128K MAX: original Z80 machine-code emitter (no external assembler).
Build in this folder: python build_dansnap.py
Requires Pillow for generating the original screen.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import struct
class Z:
    def __init__(self, base): self.base=base;self.b=bytearray();self.labels={};self.fix=[]
    def label(self,n): assert n not in self.labels;n0=self.base+len(self.b); self.labels[n]=n0
    def emit(self,*v): self.b.extend(v)
    def word(self,v):
        if isinstance(v,str): self.fix.append((len(self.b),v));v=0
        self.b.extend(struct.pack('<H',v))
    def opw(self,op,v): self.emit(op);self.word(v)
    def call(self,n):self.opw(0xcd,n)
    def jp(self,n,cond=None):self.opw({None:0xc3,'z':0xca,'nz':0xc2,'c':0xda,'nc':0xd2}[cond],n)
    def ld_a(self,n):self.emit(0x3e,n)
    def lda(self,n):self.opw(0x3a,n)
    def sta(self,n):self.opw(0x32,n)
    def hl(self,n):self.opw(0x21,n)
    def de(self,n):self.opw(0x11,n)
    def bc(self,n):self.opw(0x01,n)
    def cmp(self,n):self.emit(0xfe,n)
    def border(self,n):self.ld_a(n);self.emit(0xd3,0xfe)
    def resolve(self):
        for i,n in self.fix:struct.pack_into('<H',self.b,i,self.labels[n])
        return bytes(self.b)
z=Z(0x6400); E=z.emit; L=z.label; J=z.jp; C=z.call; A=z.ld_a; R=z.lda; W=z.sta; H=z.hl; D=z.de; B=z.bc; CP=z.cmp
# Fixed layout: bank 4 manager, sectors 20..21 catalogues, 5..7 and 22..87 archives, banks 22..30 active.
# Source and dest sectors are constants / loop counters, never supplied by user.
L('entry')
# 128K: choose uncontended RAM page 0 at C000, normal screen. Verify
# paging is not locked and pages 0/1 are genuinely distinct before writes.
B(0x7ffd);A(0);E(0xed,0x79);A(0x55);W(0xffff)
A(1);E(0xed,0x79);A(0xaa);W(0xffff);A(0);E(0xed,0x79)
R(0xffff);CP(0x55);J('badlayout','nz')

# Initial ROM still maps manager bank. Decode RLE screen to screen RAM.
H(0x3000);D(0x4000)
L('screenrun');E(0x7e,0xb7);J('screenend','z');E(0x47,0x23,0x7e,0x23)
L('screenbyte');E(0x12,0x13,0x10,0xfc);J('screenrun')
L('screenend');R('own');CP(4);J('badlayout','nz')
A(1);C('select'); R(3584);CP(3);J('badlayout','nz')
for i,(bank,slots) in enumerate([(22,1),(4,18),(2,2)]):
    for j,value in enumerate([bank,0,0,slots,0]):
        R(3585+i*131+91+j);CP(value);J('badlayout','nz')
R(0x3ffe);CP(0xc8);J('badlayout','nz');R(0x3fff);CP(23);J('badlayout','nz')
A(23);C('select');R(0x3fea);CP(22);J('badlayout','nz');R(0x3feb);CP(0xc8);J('badlayout','nz')
for addr,v in [(0x3ffc,77),(0x3ffd,76),(0x3ffe,68)]:
    R(addr);CP(v);J('badlayout','nz')
# Dynamic menu: S creates new entry, Q/A move selected index.
C('catalogue_load');C('usage');A(0);W('selected')
L('menu_redraw');z.border(0);C('space_display');C('render_list');C('release_all')
L('menu');C('keyscan');E(0xb7);J('menu','z')
for key,target in [('S','archive_prompt'),('L','restore_prompt'),('D','delete_prompt'),('B','export_rom'),('E','export_one'),('I','import_one'),('Q','move_up'),('A','move_down'),('C','status')]:
    CP(ord(key));J(target,'z')
C('release_all');J('menu')
L('move_up');R('selected');E(0xb7);J('menu_redraw','z');E(0x3d);W('selected');J('menu_redraw')
L('move_down');R(0xe005);E(0xb7);J('menu_redraw','z');R('selected');E(0x3c);H(0xe005);E(0xbe);J('menu_redraw','nc');W('selected');J('menu_redraw')
L('audio_stage');A(5);C('select');H(0x2800);D(0xa000);B(2048);E(0xed,0xb0,0xc9)
L('export_rom');C('choose_speed');CP(255);J('cancel_audio','z');C('audio_stage');J('backup_entry')
L('export_one');C('get_record');C('choose_speed');CP(255);J('cancel_audio','z');C('audio_stage');J('export_entry')
L('choose_speed');H('speed_prompt');C('operation_status')
# Clear legend colour attributes temporarily while drawing the speed menu.
H(0x5800+17*32);D(0x5800+17*32+1);B(63);E(0x36,0x47,0xed,0xb0)
for addr,label in [(0x5020,'speed_1'),(0x5030,'speed_2'),(0x5040,'speed_3'),(0x5050,'speed_4')]:
    H(label);D(addr);C('draw16')
C('release_all')
L('speed_key');C('keyscan');CP(32);J('speed_cancel','z');CP(49);J('speed_key','c');CP(54);J('speed_key','nc')
E(0xd6,49);W('tx_mode');C('release_all');R('tx_mode');E(0xc9)
L('speed_cancel');C('release_all');A(255);E(0xc9)
L('cancel_audio');A(5);C('select');J('entry')
for n,t in [('speed_prompt','AUDIO SPEED'),('speed_1','1 NORMAL 2 1.4X'),('speed_2','3 1.8X 4 3X'),('speed_3','5 4X (96 KHZ)'),('speed_4','SPACE TO CANCEL')]:L(n);E(*t.ljust(16).encode())
L('tx_mode');E(0)
L('import_one');C('clearbar');C('audio_stage');J('import_entry')
z.labels.update(backup_entry=0xa000,export_entry=0xa003,import_entry=0xa006)
# After receiving data, validate decoded snapshot before publishing new record.
# Stage is no longer needed (decoder uses A000).
L('import_validate');R('allocmap');C('read_sector');C('read_archive_header')
A(0);W('restoring');C('restore_pass');J('append_record')
L('status');A(24);C('select');R(0);CP(255);J('empty','z');R(0xe005);E(0xb7);J('noarchive','z');J('success')
from emit_archive import emit_archive
emit_archive(z)
from emit_directory import emit_directory
emit_directory(z)
# Text renderer: 16 characters, sanitizes invalid bytes from flash.
L('draw16');E(0x06,16)
L('drawnext');E(0x7e);CP(32);J('fallback','c');CP(91);J('printchar','c')
L('fallback');A(63)
L('printchar');C('drawchar');E(0x23,0x10,0);z.b[-1]=(z.labels['drawnext']-(z.base+len(z.b)))&255;E(0xc9)
# A=ASCII 32..90, DE=screen byte in first pixel row of character.
L('drawchar');E(0xc5,0xe5,0xd5,0xd6,32,0x6f,0x26,0,0x29,0x29,0x29)
B('font');E(0x09,0x06,8)
L('glyphrow');E(0x7e,0x12,0x23,0x14,0x10,0xfa)
E(0xd1,0xe1,0xc1,0x1c,0xc9)
# Release all keys before accepting a new one. Port 00FE selects all rows.
L('release_all');B(0x00fe)
L('allup');E(0xed,0x78,0xe6,31);CP(31);J('allup','nz')
H(0x1000)
L('alldelay');E(0x2b,0x7c,0xb5);J('alldelay','nz')
E(0xed,0x78,0xe6,31);CP(31);J('allup','nz');E(0xc9)
# Read one physical key via standard ZX matrix; zero = no accepted key.
L('keyscan');H('keytable');E(0x1e,0xfe,0x0e,0xfe)
L('keyrow');E(0x43,0xed,0x78,0x16,5)
L('keybit');E(0x1f);J('keyfound','nc');E(0x23,0x15);J('keybit','nz')
E(0xcb,0x03,0x7b);CP(0xfe);J('keyrow','nz');E(0xaf,0xc9)
L('keyfound');E(0x7e,0xc9)
# Editor: 16 uppercase alphanumeric/space characters, SYMBOL SHIFT = backspace.
L('editname');H('namebuf');D('namebuf1');B(15);E(0x36,32,0xed,0xb0)
A(0);W('namelen');C('showname')
# Highlight input area while accepting input.
H(0x5800+13*32+8);E(0x06,16)
L('editattrs');E(0x36,0x70,0x23,0x10,0xfb)
C('release_all')
L('namekey');C('keyscan');E(0xb7);J('namekey','z')
CP(13);J('name_done','z');CP(8);J('backspace','z')
W('typed');R('namelen');CP(16);J('name_wait','nc')
E(0x5f,0x16,0);H('namebuf');E(0x19);R('typed');E(0x77)
R('namelen');E(0x3c);W('namelen');J('name_refresh')
L('backspace');R('namelen');E(0xb7);J('name_wait','z');E(0x3d);W('namelen')
E(0x5f,0x16,0);H('namebuf');E(0x19,0x36,32)
L('name_refresh');C('showname')
L('name_wait');C('release_all');J('namekey')
L('name_done');R('namelen');E(0xb7);J('name_nonempty','nz')
H('unnamed_label');D('namebuf');B(16);E(0xed,0xb0);C('showname')
L('name_nonempty');C('release_all');L('name_exit');E(0xc9)
L('showname');H('namebuf');D(0x4800+5*32+8);C('draw16');E(0xc9)
from emit_codec import emit_codec
emit_codec(z)
if z.base+len(z.b)<0x8000:E(*([0]*(0x8000-z.base-len(z.b))))
# B = pulses. Command timing same semantics as public Multiply hardware protocol.
L('select');E(0x47);L('pulses');E(0x23,0x2b,0x32,0,0,0x10,0xf9,0x06,64,0x10,0xfe,0xc9)
# A=sector -> map 1-based bank; HL=offset within bank.
L('mapsector');E(0xf5,0xe6,3,0x07,0x07,0x07,0x07,0x67,0x2e,0,0xf1,0xcb,0x3f,0xcb,0x3f,0x3c);C('select');E(0xc9)
L('read_sector');C('mapsector');D(0x9000);B(4096);E(0xed,0xb0,0xc9)
L('verify');C('mapsector');D(0x9000);B(4096)
L('verifyloop');E(0x1a,0xbe);J('error','nz');E(0x23,0x13,0x0b,0x78,0xb1);J('verifyloop','nz');E(0xc9)
L('clearbuf');H(0x9000);D(0x9001);B(4095);E(0x36,255,0xed,0xb0,0xc9)
# Guard: only allocated payload sectors, alternate catalogue, or active 88..123.
L('guard');W('target');R('mode');E(0xb7);J('guard_restore','nz')
R('target');H('cat_target');E(0xbe);J('guard_cat','z')
E(0xf5);C('sector_index');E(0xf1)
H('allocmap');E(0x06,37)
L('guard_map');E(0xbe);J('guard_ok','z');E(0x23,0x10,0);z.b[-1]=(z.labels['guard_map']-(z.base+len(z.b)))&255;J('error')
L('guard_cat');CP(20);J('guard_ok','z');CP(21);J('guard_ok','z');J('error')
L('guard_restore');CP(1);J('error','nz');R('target');CP(88);J('error','c');CP(124);J('error','nc')
L('guard_ok');E(0xc9)
# Compute target offset and send PIC command 48, operation (C), sector.
L('write_setup');C('guard');A(1);C('select');R('target');E(0xe6,3,0x07,0x07,0x07,0x07,0x57,0x1e,0)
A(48);C('select');E(0x79);C('select');R('target');C('select');E(0x32,0,0,0x06,64,0x10,0xfe,0xc9)
# flash chip command sequence (JEDEC addresses as mapped by Dandanator).
L('unlock');A(0xaa);W(0x1555);A(0x55);W(0x2aaa);E(0xc9)
L('erase');E(0x0e,16);C('write_setup');C('unlock');A(0x80);W(0x1555);C('unlock');A(0x30);E(0x12)
# bounded polling of toggle bit, then verify all erased bytes
B(65535)
L('poll');E(0x1a,0x67,0x1a,0xbc);J('erased','z');E(0x0b,0x78,0xb1);J('poll','nz');J('error')
L('erased');A(1);C('select');R('target');C('mapsector');B(4096)
L('erasecheck');E(0x7e);CP(255);J('error','nz');E(0x23,0x0b,0x78,0xb1);J('erasecheck','nz');E(0xc9)
L('program');E(0x0e,32);C('write_setup');H(0x9000)
L('progloop');C('unlock');A(0xa0);W(0x1555);E(0x7e,0x12,0x23,0x13,0x7a,0xe6,15,0xb3);J('progloop','nz');A(1);C('select');E(0xc9)
# Status row 16; reset instruction only appears at a terminal result.
for label,msg in [('compressing','COMPRESSING...'),('saving','SAVING...'),
                  ('checking','CHECKING...'),('loading','LOADING...')]:
    L(label);H(label+'_text');J('operation_status')
L('operation_status');E(0xe5);C('clearbar');E(0xe1)
L('statusline');D(0x5000);J('draw16')
for label,color,msg in [('success',4,'OPERATION OK'),('empty',5,'NO SNAPSHOT'),
                        ('noarchive',3,'INVALID ARCHIVE'),('badlayout',3,'INVALID MAP'),
                        ('error',2,'ERROR')]:
    L(label);z.border(color);H(label+'_text');J('finish')
L('finish');C('statusline');H('reset_text');D(0x50a0);E(0x06,len('PRESS RESET TO CONTINUE   '));C('drawnext');J('halt')
for label,msg in [('compressing','COMPRESSING...'),('saving','SAVING...'),
                  ('checking','CHECKING...'),('loading','LOADING...'),
                  ('success','OPERATION OK'),('empty','NO SNAPSHOT'),('noarchive','INVALID ARCHIVE'),
                  ('badlayout','INVALID MAP'),('error','ERROR')]:
    L(label+'_text');E(*msg.ljust(16).encode('ascii'))
L('reset_text');E(*b'PRESS RESET TO CONTINUE   ')
L('halt');J('halt')
for n in ['own','mode','src','dst','remaining','target','meta','archivebase','archiveend']:L(n);E(0)
for n in ['namelen','typed']:L(n);E(0)
L('namebuf');E(32);L('namebuf1');E(*([32]*15))
L('free_label');E(*b'FREE            ')
L('unnamed_label');E(*b'UNNAMED         ')
L('keytable');E(*b'\x00ZXCVASDFGQWERT1234509876POIUY\rLKJH \x08MNB')
# Original bitmap font, adapted from Pillow's embedded default font.
L('font');glyphfont=ImageFont.load_default(size=9)
for c in range(32,91):
    glyph=Image.new('1',(8,8),0);gd=ImageDraw.Draw(glyph)
    gd.text((0,-2),chr(c),fill=1,font=glyphfont)
    E(*(sum(1<<(7-x) for x in range(8) if glyph.getpixel((x,y))) for y in range(8)))
code=z.resolve()
assert z.base+len(code)<=0x9000
assert z.labels["select"]>=0x8000
assert len(code)<0x2800-24
# Static screen: RLE in fourth 4K sector; never touches metadata sector 19.
im=Image.new('1',(256,192),0);draw=ImageDraw.Draw(im);font=ImageFont.load_default(size=9)
# 32x24 attribute-aligned text, black background, bright ink.
rows={0:'DANSNAP ARCHIVE 1.0 128K',10:'Q/A LIST   S SAVE    L LOAD',12:'D DELETE   C CHECK   B BACKUP',13:'NAME:',14:'ENTER ACCEPT / SYMBOL DELETE',15:'E EXPORT    I IMPORT',22:'DO NOT RESET WHILE WORKING'}
def txt(col,row,t):
 for i,c in enumerate(t):
  draw.text(((col+i)*8,8*row-2),c,fill=1,font=font)
for row,line in rows.items():txt(0,row,line)
# Coloured 6x6 squares, white labels; one attribute cell each.
legend=[(17,0,1,'WORKING'),(17,16,4,'OK'),(18,0,2,'ERROR'),(18,16,5,'NO SNAPSHOT'),(19,0,3,'INVALID MAP/ARCHIVE')]
for row,col,color,label in legend:
 draw.rectangle((8*col+1,8*row+1,8*col+6,8*row+6),fill=1)
 txt(col+2,row,label)
for x,t in [(0,'USED:'),(12,'KIB'),(16,'FREE:'),(26,'KIB')]:txt(x,1,t)
for x,t in [(0,'N'),(4,'NAME'),(22,'KIB'),(27,'N:')]:txt(x,2,t)
bitmap=bytearray(6144)
for y in range(192):
 for x in range(32):
  idx=((y&0xc0)<<5)|((y&7)<<8)|((y&0x38)<<2)|x
  bitmap[idx]=sum((1<< (7-i)) for i in range(8) if im.getpixel((8*x+i,y)))
attrs=bytearray([0x47])*768
def attr(row,start,end,value):attrs[row*32+start:row*32+end]=bytes([value])*(end-start)
attr(0,0,32,0x4e)
for i,c in enumerate((2,6,4,5)):attr(0,28+i,29+i,0x40+c*8)
attr(1,0,16,0x45);attr(1,16,32,0x44)
attr(2,0,32,0x45);attr(3,0,26,0x70)
for row in range(4,10):attr(row,0,3,0x45);attr(row,22,25,0x44)
for row in (10,12,15):attr(row,0,32,0x45)
attr(14,0,32,0x46)
for row,col,color,label in legend:attr(row,col,col+1,0x40+color)
attr(21,0,32,0x46);attr(22,0,32,0x46);attr(23,0,32,0x08)
screen=bytes(bitmap)+attrs
from itertools import groupby
packed=bytearray()
for value,group in groupby(screen):
    n=len(list(group))
    while n: k=min(n,255);packed.extend((k,value));n-=k
packed.append(0)
# DI; private stack; relocate code; record own bank; jump.
boot=bytearray([0xf3,0x31,0xf0,0xbf,0x21,0,0,0x11,0,0x7c,0x01,0,0,0xed,0xb0,0x3a,0xea,0x3f,0x32,0,0,0xc3,0,0x7c])
struct.pack_into('<H',boot,5,len(boot))
struct.pack_into('<H',boot,8,z.base)
struct.pack_into('<H',boot,22,z.base)
struct.pack_into('<H',boot,11,len(code))
struct.pack_into('<H',boot,19,z.labels['own'])
assert len(boot)+len(code)<=0x2800
assert len(packed)<=0x0fea
slot=(bytes(boot)+code).ljust(0x3000,b'\xff')+packed
assert len(slot)<0x3fea
slot=slot.ljust(0x3fea,b'\xff')
header=bytes([0,0x88,0,0,0,0,0])+struct.pack('<HHHBHH',0,1,0,0,0,0)+b'MLD\0'
assert len(header)==22
out=slot+header+b'\xff'*(17*16384)
assert len(out)==18*16384
from emit_backup import build_backup
backup,backup_labels=build_backup(Z,z.labels)
assert len(backup)<=2048
at=0x2800
assert out[at:at+2048]==b'\xff'*2048
out=out[:at]+backup.ljust(2048,b'\xff')+out[at+2048:]
dest=Path(__file__).parent / 'DanSnap_Archive_128K_1.0_MAX_EN.mld';dest.write_bytes(out)
print('audio stage',len(backup));print('code',len(code),'boot',len(boot),'image',len(out),'own',hex(z.labels['own']), 'RLE',len(packed),'directory blank',set(out[4*4096:6*4096]))
print('boot',boot.hex(' '))
