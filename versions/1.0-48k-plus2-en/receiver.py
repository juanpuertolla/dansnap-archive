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
            self.errors.append('Invalid pulse; packet lost')
            self.reset();return
        self.byte=(self.byte<<1)|int(r>=threshold+(.027 if self.mode>=3 and self.bits==0 else 0));self.bits+=1
        if self.bits!=8:return
        self.packet.append(self.byte);self.bits=0;self.byte=0
        b=self.packet
        if len(b)==2 and b!=b'\xd5A':self.errors.append('Invalid header');self.reset();return
        if len(b)==4 and (b[2]>=COUNT or b[3] not in(0,1)):
            self.errors.append('Invalid index or type');self.reset();return
        if len(b)<4:return
        size=1 if b[3] else SECTOR
        if len(b)==4+size+4:
            i=b[2];payload=bytes(b[4:4+size]);data=payload*SECTOR if b[3] else payload
            crc=int.from_bytes(b[-4:],'little')
            if zlib.crc32(data)!=crc:self.errors.append(f'Sector {i}: CRC32 mismatch')
            elif i in self.blocks:self.errors.append(f'Sector {i}: duplicate')
            else:
                if i!=self.last_index+1:self.errors.append(f'Sector {i}: incorrect sequence')
                self.blocks[i]=data;self.last_index=i
                self.progress(f'Verified sectors: {len(self.blocks)}/{COUNT}')
            self.reset()
    def result(self):
        missing=sorted(set(range(COUNT))-set(self.blocks))
        if self.errors or missing:
            raise ValueError(f'INVALID copy: {len(self.blocks)}/{COUNT} sectors. '
                             f'Missing: {missing}. Errors: '+('; '.join(self.errors[:10]) or 'none'))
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
            raise ValueError('Use uncompressed 16-bit PCM WAV at 44.1, 48 or 96 kHz.')
        if channel>=w.getnchannels():raise ValueError('Selected channel unavailable.')
        # Global DC centre and level; two passes, bounded memory.
        progress('Measuring audio signal...')
        lo,hi,total,n=32767,-32768,0,0
        for a in samples(w,channel):
            if a:lo=min(lo,min(a));hi=max(hi,max(a));total+=sum(a);n+=len(a)
        if not n or hi-lo<100:raise ValueError('Empty audio or signal level too low.')
        dc=total/n
        h=max(15,(hi-lo)*threshold/200)
        progress(f'Decoding: level {hi-lo}, threshold {int(h)}...')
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
    root=tk.Tk();root.title('DanSnap Audio Backup v1.0');root.geometry('590x305')
    frame=ttk.Frame(root,padding=18);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='DanSnap Audio Backup',font=('Segoe UI',19,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Select a WAV recorded from the Spectrum MIC output.\nROM is saved only if all 128 sectors pass CRC32.').pack(anchor='w',pady=8)
    line=ttk.Frame(frame);line.pack(fill='x');ch=tk.StringVar(value='Left / mono');thr=tk.StringVar(value='8')
    ttk.Label(line,text='Channel:').pack(side='left');ttk.Combobox(line,textvariable=ch,values=['Left / mono','Right'],state='readonly',width=19).pack(side='left',padx=5)
    ttk.Label(line,text='Threshold %:').pack(side='left',padx=4);ttk.Entry(line,textvariable=thr,width=5).pack(side='left')
    status=tk.StringVar(value='Waiting for WAV');ttk.Label(frame,textvariable=status,wraplength=540).pack(anchor='w',pady=14)
    def progress(s):root.after(0,status.set,s)
    def start():
        inp=filedialog.askopenfilename(filetypes=[('WAV audio','*.wav'),('All files','*.*')])
        if not inp:return
        try:
            t=int(thr.get());assert 1<=t<=50
        except Exception:messagebox.showerror('Threshold','Enter a number between 1 and 50.');return
        channel=int(ch.get()=='Right');button.configure(state='disabled')
        def worker():
            try:
                data=decode_wav(inp,channel,t,progress)
            except Exception as e:
                msg=str(e)
                def failed():
                    status.set('No ROMSET was created.');button.configure(state='normal');messagebox.showerror('Error',msg)
                root.after(0,failed);return
            def ready():
                dest=filedialog.asksaveasfilename(defaultextension='.rom',initialfile=Path(inp).stem+'.rom',filetypes=[('ROMSET','*.rom')])
                if dest:
                    try:
                        Path(dest).write_bytes(data);status.set('Valid ROMSET: 524,288 bytes saved.')
                        messagebox.showinfo('Valid backup','128 sectors verified by CRC32.')
                    except OSError as e:messagebox.showerror('Error',str(e))
                else:status.set('ROMSET verified; save cancelled.')
                button.configure(state='normal')
            root.after(0,ready)
        threading.Thread(target=worker,daemon=True).start()
    button=ttk.Button(frame,text='Open WAV and recover ROMSET',command=start);button.pack(anchor='w',pady=6)
    root.mainloop()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('wav',nargs='?');p.add_argument('rom',nargs='?');p.add_argument('--channel',type=int,default=0);p.add_argument('--threshold',type=int,default=8)
    a=p.parse_args()
    if not a.wav:gui();return
    if not a.rom:p.error('Specify the output ROM')
    if not 1<=a.threshold<=50:p.error('threshold 1..50')
    data=decode_wav(a.wav,a.channel,a.threshold,print)
    with open(a.rom,'xb') as f:f.write(data)
    print('OK:',len(data),'bytes')
if __name__=='__main__':main()
