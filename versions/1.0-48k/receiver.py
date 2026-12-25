"""DanSnap Audio Backup receiver. PCM 16-bit WAV, 44.1/48 kHz; 96 kHz recommended for fastest export.
Python 3 standard library only. GUI on Windows, CLI for tests.
"""
import argparse, array, os, sys, threading, wave, zlib
from pathlib import Path

SECTOR=4096
COUNT=128
# Sync duration relative to the unchanged pilot encodes export speed.
# Each mode: short/long decision threshold; plausible pulse range.
TX_TIMING=((.48,.16,.83),(.31,.12,.58),(.25,.09,.48),(.157,.055,.34),(.121,.045,.30))
def export_mode(r):
    if not 1.8<=r<=8.3:return None
    return min(4,max(0,int((r-1.9)/1.25)))

class Receiver:
    def __init__(self, rate, progress=lambda s:None):
        self.rate=rate;self.progress=progress;self.blocks={};self.errors=[]
        self.pilot=[];self.packet=None;self.bits=0;self.byte=0;self.p=0
        self.last_index=-1;self.mode=0;self.modes=set()
    def reset(self):
        self.packet=None;self.bits=0;self.byte=0;self.pilot=[]
    def pulse(self,n):
        if self.packet is None:
            # Pilot roughly 0.76ms; allow substantial clock/sampling variation.
            if .00055*self.rate <= n <= .00099*self.rate:
                self.pilot.append(n)
                if len(self.pilot)>256:self.pilot.pop(0)
            elif len(self.pilot)>=64:
                p=sum(self.pilot)/len(self.pilot)
                mode=export_mode(n/p)
                if mode is not None:
                    self.mode=mode;self.modes.add(mode);self.p=p;self.packet=bytearray();self.bits=0;self.byte=0
                self.pilot=[]
            else:self.pilot=[]
            return
        r=n/self.p
        threshold,lo,hi=TX_TIMING[self.mode]
        if not lo<=r<=hi:
            self.errors.append('Pulso inválido; se perdió un paquete')
            self.reset();return
        self.byte=(self.byte<<1)|int(r>=threshold+(.027 if self.mode>=3 and self.bits==0 else 0));self.bits+=1
        if self.bits!=8:return
        self.packet.append(self.byte);self.bits=0;self.byte=0
        b=self.packet
        if len(b)==2 and b!=b'\xd5A':self.errors.append('Cabecera inválida');self.reset();return
        if len(b)==4 and (b[2]>=COUNT or b[3] not in(0,1)):
            self.errors.append('Índice o tipo inválido');self.reset();return
        if len(b)<4:return
        size=1 if b[3] else SECTOR
        if len(b)==4+size+4:
            i=b[2];payload=bytes(b[4:4+size]);data=payload*SECTOR if b[3] else payload
            crc=int.from_bytes(b[-4:],'little')
            if zlib.crc32(data)!=crc:self.errors.append(f'Sector {i}: CRC32 incorrecto')
            elif i in self.blocks:self.errors.append(f'Sector {i}: duplicado')
            else:
                if i!=self.last_index+1:self.errors.append(f'Sector {i}: secuencia incorrecta')
                self.blocks[i]=data;self.last_index=i
                self.progress(f'Sectores verificados: {len(self.blocks)}/{COUNT}')
            self.reset()
    def result(self):
        missing=sorted(set(range(COUNT))-set(self.blocks))
        if self.errors or missing:
            raise ValueError(f'Copia NO válida: {len(self.blocks)}/{COUNT} sectores. '
                             f'Faltan: {missing}. Errores: '+('; '.join(self.errors[:10]) or 'ninguno'))
        return b''.join(self.blocks[i] for i in range(COUNT))

def samples(w,ch):
    while True:
        raw=w.readframes(65536)
        if not raw:return
        a=array.array('h');a.frombytes(raw)
        if sys.byteorder!='little':a.byteswap()
        yield a[ch::w.getnchannels()]

def decode_wav(path,channel=0,threshold=8,progress=lambda s:None, receiver_factory=Receiver):
    with wave.open(str(path),'rb') as w:
        if w.getsampwidth()!=2 or w.getcomptype()!='NONE' or w.getframerate()<32000:
            raise ValueError('Usa WAV PCM de 16 bits, 44.1, 48 o 96 kHz, sin compresión.')
        if channel>=w.getnchannels():raise ValueError('El canal elegido no está presente.')
        # Global DC centre and level; two passes, bounded memory.
        progress('Midiendo señal de audio...')
        lo,hi,total,n=32767,-32768,0,0
        for a in samples(w,channel):
            if a:lo=min(lo,min(a));hi=max(hi,max(a));total+=sum(a);n+=len(a)
        if not n or hi-lo<100:raise ValueError('Audio vacío o nivel insuficiente.')
        dc=total/n
        h=max(15,(hi-lo)*threshold/200)
        progress(f'Decodificando: nivel {hi-lo}, umbral {int(h)}...')
        w.rewind();r=receiver_factory(w.getframerate(),progress)
        pos=0;last=None;state=0;upper=dc+h;lower=dc-h
        for a in samples(w,channel):
            for x in a:
                new=1 if x>=upper else -1 if x<=lower else state
                if new!=state:
                    if last is not None:r.pulse(pos-last)
                    last=pos;state=new
                pos+=1
        return r.result()

def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root=tk.Tk();root.title('DanSnap Audio Backup 0.8');root.geometry('590x305')
    frame=ttk.Frame(root,padding=18);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='DanSnap Audio Backup',font=('Segoe UI',19,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Selecciona un WAV grabado desde MIC del Spectrum.\nSolo se guarda la ROM si los 128 sectores pasan CRC32.').pack(anchor='w',pady=8)
    line=ttk.Frame(frame);line.pack(fill='x');ch=tk.StringVar(value='Izquierdo / mono');thr=tk.StringVar(value='8')
    ttk.Label(line,text='Canal:').pack(side='left');ttk.Combobox(line,textvariable=ch,values=['Izquierdo / mono','Derecho'],state='readonly',width=19).pack(side='left',padx=5)
    ttk.Label(line,text='Umbral %:').pack(side='left',padx=4);ttk.Entry(line,textvariable=thr,width=5).pack(side='left')
    status=tk.StringVar(value='Esperando WAV');ttk.Label(frame,textvariable=status,wraplength=540).pack(anchor='w',pady=14)
    def progress(s):root.after(0,status.set,s)
    def start():
        inp=filedialog.askopenfilename(filetypes=[('Audio WAV','*.wav'),('Todos','*.*')])
        if not inp:return
        try:
            t=int(thr.get());assert 1<=t<=50
        except Exception:messagebox.showerror('Umbral','Usa un número entre 1 y 50.');return
        channel=int(ch.get()=='Derecho');button.configure(state='disabled')
        def worker():
            try:
                data=decode_wav(inp,channel,t,progress)
            except Exception as e:
                msg=str(e)
                def failed():
                    status.set('No se creó ningún ROMSET.');button.configure(state='normal');messagebox.showerror('Error',msg)
                root.after(0,failed);return
            def ready():
                dest=filedialog.asksaveasfilename(defaultextension='.rom',initialfile=Path(inp).stem+'.rom',filetypes=[('ROMSET','*.rom')])
                if dest:
                    try:
                        Path(dest).write_bytes(data);status.set('ROMSET válido: 524.288 bytes guardados.')
                        messagebox.showinfo('Copia válida','128 sectores verificados con CRC32.')
                    except OSError as e:messagebox.showerror('Error',str(e))
                else:status.set('ROMSET verificado; guardado cancelado.')
                button.configure(state='normal')
            root.after(0,ready)
        threading.Thread(target=worker,daemon=True).start()
    button=ttk.Button(frame,text='Abrir WAV y recuperar ROMSET',command=start);button.pack(anchor='w',pady=6)
    root.mainloop()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav',nargs='?');p.add_argument('rom',nargs='?');p.add_argument('--channel',type=int,default=0);p.add_argument('--threshold',type=int,default=8)
    a=p.parse_args()
    if not a.wav:gui();return
    if not a.rom:p.error('Indica la ROM de salida')
    if not 1<=a.threshold<=50:p.error('umbral 1..50')
    data=decode_wav(a.wav,a.channel,a.threshold,print)
    with open(a.rom,'xb') as f:f.write(data)
    print('OK:',len(data),'bytes')
if __name__=='__main__':main()
