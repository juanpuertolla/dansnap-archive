"""DanSnap Archive 0.9.1 MAX: portable DSA and individual WAV transfer.
Stdlib only; uses the existing receiver and reference codec.
"""
import argparse, array, struct, sys, wave, zlib
from pathlib import Path
from receiver import Receiver, decode_wav, TX_TIMING
from reference_codec import unpack

BLOCK=4096
def checked(name, sectors):
    name=bytes(name)
    if len(name)!=16 or any(not 32<=v<=90 for v in name):raise ValueError('Nombre DSA inválido')
    if not 1<=len(sectors)<=17 or any(len(b)!=BLOCK for b in sectors):raise ValueError('Número de sectores inválido')
    blob=b''.join(sectors)
    lengths=struct.unpack('<16H',blob[4:36])
    n=sum(lengths)
    if (n+36+BLOCK-1)//BLOCK!=len(sectors):raise ValueError('Tamaño DSA inválido')
    raw=unpack(blob[4:36]+blob[:4],blob[36:36+n])
    if raw[0x3fea:0x3fec]!=b'\x1b\xc3' or raw[0x3ffc:0x3fff]!=b'MLD':raise ValueError('No es una captura DanSnap 48K compatible')
    return name,tuple(sectors)

def make_dsa(name,sectors):
    name,sectors=checked(name,sectors)
    data=b'DSA1'+bytes([48,len(sectors)])+name+b''.join(sectors)
    return data+struct.pack('<I',zlib.crc32(data))

def read_dsa(data):
    if len(data)<26 or data[:5]!=b'DSA1\x30':raise ValueError('Formato DSA o modelo no compatible (solo 48K)')
    n=data[5]
    if not 1<=n<=17 or len(data)!=26+n*BLOCK:raise ValueError('Longitud DSA inválida')
    if zlib.crc32(data[:-4])!=int.from_bytes(data[-4:],'little'):raise ValueError('CRC32 DSA incorrecto')
    return checked(data[6:22],[data[22+i*BLOCK:22+(i+1)*BLOCK] for i in range(n)])

def packets(name,sectors):
    name,sectors=checked(name,sectors)
    header=bytes([len(sectors)])+name
    data=[header]+list(sectors)
    for i,b in enumerate(data):
        crc=zlib.crc32(b.ljust(BLOCK,b'\xff'))
        yield b'\xd5B'+bytes([(i-1)&255])+b+struct.pack('<I',crc)

class SaveReceiver(Receiver):
    def __init__(self,rate,progress=lambda s:None):
        super().__init__(rate,progress);self.name=None;self.count=0
    def pulse(self,n):
        if self.packet is None:
            super().pulse(n);return
        r=n/self.p
        threshold,lo,hi=TX_TIMING[self.mode]
        if not lo<=r<=hi:
            self.errors.append('Pulso inválido');self.reset();return
        self.byte=(self.byte<<1)|int(r>=threshold+(.027 if self.mode>=3 and self.bits==0 else 0));self.bits+=1
        if self.bits!=8:return
        self.packet.append(self.byte);self.bits=0;self.byte=0
        b=self.packet
        if len(b)==2 and b!=b'\xd5B':
            self.errors.append('No es un audio de partida individual');self.reset();return
        if len(b)<3:return
        i=b[2];size=17 if i==255 else BLOCK
        if len(b)==3+size+4:
            data=bytes(b[3:3+size]);crc=int.from_bytes(b[-4:],'little')
            if zlib.crc32(data.ljust(BLOCK,b'\xff'))!=crc:self.errors.append('CRC incorrecto')
            elif i==255:
                if self.name is not None or not 1<=data[0]<=17:self.errors.append('Cabecera duplicada o inválida')
                else:self.count=data[0];self.name=data[1:]
            elif self.name is None or i!=len(self.blocks) or i>=self.count:self.errors.append('Índice fuera de secuencia')
            else:
                self.blocks[i]=data;self.progress(f'Sectores verificados: {len(self.blocks)}/{self.count}')
            self.reset()
    def result(self):
        if self.name is None or len(self.blocks)!=self.count or self.errors:
            raise ValueError(f'Exportación incompleta: {len(self.blocks)}/{self.count}; '+('; '.join(self.errors[:10])))
        return make_dsa(self.name,[self.blocks[i] for i in range(self.count)])

def from_wav(path,channel=0,threshold=8,progress=lambda s:None):
    return decode_wav(path,channel,threshold,progress,receiver_factory=SaveReceiver)

def write_wav(path,dsa,rate=44100,gap=5.0,volume=min(1.,.65*10**(4.1/20)),progress=lambda s:None,speed=0):
    # PCM mono; standard Spectrum pulse widths. Each packet starts with a 1.55s pilot,
    # separated by user-adjustable silence to allow sector erase and verify.
    name,sectors=read_dsa(dsa)
    modes=((667,735,855,1710),(667,735,600,1200),(667,735,480,960))
    if speed not in (0,1,2):raise ValueError('Velocidad no válida')
    sync1,sync2,short,long=modes[speed]
    if rate not in (44100,48000) or not 2<=gap<=20 or not .1<=volume<=1.0:raise ValueError('Ajustes WAV inválidos')
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate)
        amp=round(32767*volume);pol=1;buf=array.array('h');clock=0.;last=0
        def flush():
            if sys.byteorder!='little':buf.byteswap()
            w.writeframes(buf.tobytes());buf[:]=array.array('h')
        def pulse(t):
            nonlocal pol,clock,last
            clock+=rate*t;end=round(clock);n=end-last;last=end
            buf.extend([amp*pol]*n);pol=-pol
            if len(buf)>=65536:flush()
        for i,p in enumerate(packets(name,sectors)):
            flush();w.writeframes(bytes(round(rate*(1.0 if i==0 else gap))*2))
            clock=0.;last=0
            for _ in range(2500):pulse(2168/3500000)
            pulse(sync1/3500000);pulse(sync2/3500000)
            if speed:
                for bit in range(7,-1,-1):
                    t=(1710 if (0xa0+speed)&(1<<bit) else 855)/3500000
                    pulse(t);pulse(t)
            for j,x in enumerate(p):
                for bit in range(7,-1,-1):
                    t=(1710 if speed and j==0 and bit==7 else (long if x&(1<<bit) else short))/3500000
                    pulse(t);pulse(t)
            # final transition makes the final bit measurable
            pulse(2168/3500000);flush();progress(f'Bloque WAV {i}/{len(sectors)}')
        w.writeframes(bytes(rate*2))

def extract_rom(rom):
    """Read DSA4 entries from a previously CRC-verified full MAX ROM backup."""
    if len(rom)!=524288 or rom[3584]!=3:raise ValueError('ROMSET MAX no reconocido')
    for i,expected in enumerate(((27,0,1),(4,0,23),(2,0,2))):
        if struct.unpack_from('<BHH',rom,3585+i*131+91)!=expected:raise ValueError('Mapa MAX incorrecto')
    cats=[]
    for sector in (20,21):
        c=rom[sector*BLOCK:(sector+1)*BLOCK]
        if c[:4]==b'DSA4' and c[5]<=89 and zlib.crc32(c[:8]+b'\xff'*4+c[12:])==int.from_bytes(c[8:12],'little'):cats.append(c)
    if not cats:
        if rom[20*BLOCK:22*BLOCK]==b'\xff'*(2*BLOCK):return []
        raise ValueError('Catálogo DSA4 inválido')
    if len(cats)==2:
        delta=(cats[1][4]-cats[0][4])%256
        if delta not in (1,255):raise ValueError('Generación de catálogo inválida')
        if delta==255:cats.reverse()
    cat=cats[-1];used=set();out=[]
    for i in range(cat[5]):
        a=16+36*i;n=cat[a];mp=cat[a+17:a+17+n]
        if not 1<=n<=17 or len(set(mp))!=n or used.intersection(mp) or any(s not in (5,6,7) and not 22<=s<108 for s in mp):raise ValueError('Asignación de sectores inválida')
        used.update(mp);name=cat[a+1:a+17]
        out.append(make_dsa(name,[rom[s*BLOCK:(s+1)*BLOCK] for s in mp]))
    return out

def gui():
    import tkinter as tk
    from tkinter import ttk,filedialog,messagebox
    import threading
    root=tk.Tk();root.title('DanSnap Archive 0.9.1 MAX — Partidas');root.geometry('610x300')
    f=ttk.Frame(root,padding=18);f.pack(fill='both',expand=True)
    ttk.Label(f,text='DanSnap Archive — Partidas',font=('Segoe UI',18,'bold')).pack(anchor='w')
    ttk.Label(f,text='Exportar desde MIC: WAV → DSA. Importar por EAR: DSA → WAV.').pack(anchor='w',pady=8)
    settings=ttk.Frame(f);settings.pack(fill='x',pady=6)
    gap=tk.StringVar(value='5');channel=tk.StringVar(value='Mono / izquierdo')
    ttk.Label(settings,text='Pausa entre bloques (s):').pack(side='left');ttk.Entry(settings,textvariable=gap,width=5).pack(side='left',padx=5)
    ttk.Combobox(settings,textvariable=channel,values=['Mono / izquierdo','Derecho'],state='readonly',width=19).pack(side='right')
    status=tk.StringVar(value='Esperando archivo');ttk.Label(f,textvariable=status,wraplength=550).pack(anchor='w',pady=10)
    def progress(s):root.after(0,status.set,s)
    def task(mode):
        inp=filedialog.askopenfilename(filetypes=[('Audio WAV','*.wav')] if mode==0 else [('Partida DSA','*.dsa')])
        if not inp:return
        out=filedialog.asksaveasfilename(defaultextension='.dsa' if mode==0 else '.wav',initialfile=Path(inp).stem+('.dsa' if mode==0 else '.wav'))
        if not out:return
        pause=gap.get();ch=int(channel.get()=='Derecho')
        for b in buttons:b.configure(state='disabled')
        def work():
            try:
                if mode==0:Path(out).write_bytes(from_wav(inp,ch,progress=progress))
                else:write_wav(out,Path(inp).read_bytes(),gap=float(pause),progress=progress)
                progress('OK: '+out)
            except Exception as e:progress('ERROR: '+str(e))
            finally:
                for b in buttons:root.after(0,lambda b=b:b.configure(state='normal'))
        threading.Thread(target=work,daemon=True).start()
    buttons=[ttk.Button(f,text='Recibir partida (WAV → DSA)',command=lambda:task(0)),ttk.Button(f,text='Preparar importación (DSA → WAV)',command=lambda:task(1))]
    for b in buttons:b.pack(fill='x',pady=4)
    ttk.Label(f,text='Reproduce el WAV con un reproductor sin EQ ni efectos, después de pulsar I.').pack(anchor='w',pady=8)
    root.mainloop()

if __name__=='__main__':
    if len(sys.argv)==1:gui()
    else:
        p=argparse.ArgumentParser();p.add_argument('mode',choices=['receive','send','extract']);p.add_argument('input');p.add_argument('output');p.add_argument('--gap',type=float,default=5);p.add_argument('--speed',type=int,choices=(0,1,2),default=0);a=p.parse_args()
        if a.mode=='receive':Path(a.output).write_bytes(from_wav(a.input,progress=print))
        elif a.mode=='send':write_wav(a.output,Path(a.input).read_bytes(),gap=a.gap,progress=print,speed=a.speed)
        else:
            folder=Path(a.output);folder.mkdir(parents=True,exist_ok=True)
            for i,data in enumerate(extract_rom(Path(a.input).read_bytes()),1):
                name=data[6:22].decode().strip()
                safe=''.join(c if c.isalnum() or c in ' -_' else '_' for c in name)
                with (folder/f'{i:02d}_{safe}.dsa').open('xb') as f:f.write(data)
                print('Extraída',i,name)
