import numpy as np, wave
SR=44100; DUR=27.0; n=int(SR*DUR); t=np.arange(n)/SR; out=np.zeros(n)
hz=lambda m:440*2**((m-69)/12)
chords=[(45,52,57,60),(41,48,53,57),(43,50,55,59),(40,47,52,55)]  # Am F G Em
L=4.0
for k in range(int(DUR/L)+1):
    s=int(k*L*SR); e=min(n,int((k+1)*L*SR)+SR//2)
    if s>=n: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/1.2)*np.minimum(1,(e-s)/SR-tt+0.01)
    for m in chords[k%4]:
        f=hz(m); out[s:e]+=0.05*env*(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*f*1.003*tt)+0.2*np.sin(4*np.pi*f*tt))
    out[s:e]+=0.12*env*np.sin(2*np.pi*hz(chords[k%4][0]-12)*tt)
# soft pulse 8th notes
b=60/90/2
for i in range(int(DUR/b)):
    s=int(i*b*SR); tt=np.arange(int(0.18*SR))/SR; e=min(n,s+len(tt))
    k=int(i*b/L)%4; f=hz(chords[k][(i%4)]+12)
    out[s:e]+=0.035*np.sin(2*np.pi*f*tt[:e-s])*np.exp(-tt[:e-s]*18)
# heartbeat kick every beat after 3s
for i in range(int(DUR/(2*b))):
    s=int(i*2*b*SR); tt=np.arange(int(0.3*SR))/SR; e=min(n,s+len(tt))
    out[s:e]+=0.25*np.sin(2*np.pi*(45+50*np.exp(-tt[:e-s]*25))*tt[:e-s])*np.exp(-tt[:e-s]*10)
out[:SR]*=np.linspace(0,1,SR); out[-2*SR:]*=np.linspace(1,0,2*SR); out/=np.max(np.abs(out)); out*=0.8
with wave.open('cmusic.wav','w') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out*32767).astype(np.int16).tobytes())
