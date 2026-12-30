import numpy as np, wave, sys
SR=44100; DUR=float(sys.argv[1]); n=int(SR*DUR); out=np.zeros(n+SR)
bpm=112; b=60/bpm
def add(sig,t0,v):
    i=int(t0*SR)
    if i>=len(out): return
    m=min(len(sig),len(out)-i); out[i:i+m]+=v*sig[:m]
t=np.arange(int(SR*0.4))/SR
kick=np.sin(2*np.pi*(55+90*np.exp(-t*30))*t)*np.exp(-t*9)
hat=np.random.uniform(-1,1,int(SR*0.05))*np.exp(-np.arange(int(SR*0.05))/SR*80); hat=np.diff(np.r_[0,hat])*4
def tone(f,d,dec=4,kind='saw'):
    tt=np.arange(int(SR*d))/SR
    w=sum(np.sin(2*np.pi*f*k*tt)/k for k in range(1,6)) if kind=='saw' else np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt)
    return w*np.exp(-tt*dec)*np.minimum(1,tt/0.005)
prog=[45,41,48,43]  # A F C G (midi -12)
hz=lambda m:440*2**((m-69)/12)
tt=0; bar=0
while tt<DUR:
    r=prog[bar%4]
    for k in range(4):
        add(kick,tt+k*b,0.5)
        for h in (0.5,): add(hat,tt+k*b+h*b,0.18)
        add(tone(hz(r),b*0.9,6),tt+k*b,0.12); add(tone(hz(r),b*0.4,8),tt+k*b+0.5*b,0.08)
    for k,iv in enumerate([12,19,24,19,12,16,19,24]):
        add(tone(hz(r+iv+12),b*0.45,7,'sine'),tt+k*b/2,0.05)
    tt+=4*b; bar+=1
out=out[:n]; out[:SR]*=np.linspace(0,1,SR); out[-2*SR:]*=np.linspace(1,0,2*SR); out/=np.max(np.abs(out)); out*=0.8
with wave.open('music.wav','w') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype(np.int16).tobytes())
