import numpy as np, scipy.signal as sg, scipy.io.wavfile as wf, sys
sys.path.insert(0,'.'); import timeline as T, events as E
sr=48000; DUR=T.OUT_FRAMES/T.FPS+1.6; N=int(DUR*sr); rng=np.random.default_rng(7)
t=np.arange(N)/sr
def mtof(m): return 440*2**((m-69)/12)
def lp(x,fc,o=2): return sg.sosfilt(sg.butter(o,fc,'low',fs=sr,output='sos'),x)
def hp(x,fc,o=2): return sg.sosfilt(sg.butter(o,fc,'high',fs=sr,output='sos'),x)
def bp(x,f1,f2,o=2): return sg.sosfilt(sg.butter(o,[f1,f2],'band',fs=sr,output='sos'),x)
def env_adsr(n,a,r):
    e=np.ones(n); na=min(n//2,int(a*sr)); nr=min(n//2,int(r*sr))
    e[:na]=np.linspace(0,1,na)**2; e[-nr:]*=np.linspace(1,0,nr)**1.5; return e
def saw(f,n,ph=0):
    x=(np.arange(n)/sr*f+ph)%1; return 2*x-1
def reverb_ir(sec=2.8,decay=3.2):
    n=int(sec*sr); tt=np.arange(n)/sr
    L=rng.standard_normal(n)*np.exp(-decay*tt); R=rng.standard_normal(n)*np.exp(-decay*tt)
    L=lp(L,6000); R=lp(R,6000); L[:int(.012*sr)]=0; R[:int(.017*sr)]=0
    return L/np.abs(L).sum()*40, R/np.abs(R).sum()*40
IRL,IRR=reverb_ir()
def verb(x,wet=.35):
    return np.stack([x*(1-wet)+sg.fftconvolve(x,IRL)[:len(x)]*wet, x*(1-wet)+sg.fftconvolve(x,IRR)[:len(x)]*wet],1)

BPM=96; beat=60/BPM; bar=4*beat
# Am9 - Fmaj7 - Cmaj7 - Em7 (2 bars each)
CH=[[57,60,64,71],[53,57,60,64],[48,55,59,64],[52,55,59,62]]
ROOT=[45,41,48,40]
pad=np.zeros(N); bass=np.zeros(N); arp=np.zeros(N)
clen=2*bar; nch=int(np.ceil(DUR/clen))+1
for i in range(nch):
    c=CH[i%4]; s=int(i*clen*sr); n=int((clen+1.2)*sr); e=min(N,s+n); n=e-s
    if n<=0: break
    seg=np.zeros(n)
    for m in c:
        for d in (-0.09,-0.03,0.04,0.1):
            seg+=saw(mtof(m)*2**(d/12),n,rng.random())*0.05
    seg=lp(seg,1100,2)*env_adsr(n,1.4,1.3)
    pad[s:e]+=seg
    # bass: root, 8th-note pulse with sidechain-like pumping
    r=mtof(ROOT[i%4]); tb=np.arange(n)/sr
    b=np.sin(2*np.pi*r*tb)+0.3*np.sin(2*np.pi*2*r*tb)
    pump=1-0.85*np.exp(-((tb%(beat/2))/0.07))
    bass[s:e]+=b*pump*env_adsr(n,0.3,1.2)*0.22
    # arp: 16ths through chord tones up an octave
    step=beat/4; tones=[m+12 for m in c]+[c[1]+24]
    for k in range(int(clen/step)):
        ns=s+int(k*step*sr); nn=int(0.35*sr)
        if ns+nn>N: break
        f=mtof(tones[(k*3)%len(tones)]); tt=np.arange(nn)/sr
        note=(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt))*np.exp(-tt/0.09)
        arp[ns:ns+nn]+=note*(0.11 if k%4==0 else 0.07)
# ping-pong delay on arp
d=int(beat*0.75*sr); arpL=arp.copy(); arpR=np.zeros(N)
arpR[d:]+=arp[:-d]*0.45; arpL[2*d:]+=arp[:-2*d]*0.25
# section envelopes (output time)
def ramp(x0,x1,v0,v1): return np.clip((t-x0)/max(1e-3,x1-x0),0,1)*(v1-v0)+v0
tapi,jadi,end=E.TAPI,E.JADI,T.OUT_FRAMES/T.FPS
padg=np.interp(t,[0,1.5,tapi-.05,tapi+.4,jadi-1,jadi,end-1.0,DUR],[0,1,1,.55,.8,1,1,0])
bassg=np.interp(t,[0,.8,tapi-.05,tapi+.05,jadi-.2,jadi,end-1,DUR],[0,1,1,0,0,1,.9,0])
arpg=np.interp(t,[0,6.5,8.0,tapi-.05,tapi+.05,jadi,jadi+2,end-1.0,DUR],[0,0,1,1,0,0,.8,.8,0])
# tension section: low drone + slow ticking + rising filtered noise
drone=np.zeros(N); m=(t>tapi-.1)&(t<jadi+.6)
tt=t[m]-tapi
drone[m]=(np.sin(2*np.pi*mtof(33)*t[m])*0.35+saw(mtof(45),m.sum())*0.05)*np.clip(tt/1.2,0,1)*np.clip((jadi+.6-t[m])/0.8,0,1)
tick=np.zeros(N)
for k in np.arange(tapi+1.5,jadi-.2,beat/2):
    ns=int(k*sr); nn=int(.03*sr); tick[ns:ns+nn]+=hp(rng.standard_normal(nn),4000)*np.exp(-np.arange(nn)/sr/.006)*0.06*(0.6+0.4*((k-tapi)/(jadi-tapi)))
riser=np.zeros(N); m2=(t>jadi-3.2)&(t<jadi)
riser[m2]=bp(rng.standard_normal(N),800,6000)[m2]*((t[m2]-(jadi-3.2))/3.2)**2.5*0.05
mono_pad=pad*padg; 
mus=verb(mono_pad,0.45)*np.array([1,1])
mus+=np.stack([bass*bassg]*2,1)
mus+=verb(arpL*arpg,0.35)*np.array([1,0.6])+verb(arpR*arpg,0.35)*np.array([0.6,1])
mus+=verb(drone+tick,0.3)+np.stack([riser,riser],1)
mus=hp(mus.T,35).T
mus/=np.abs(mus).max()
wf.write(T.ROOT+"/work/music.wav",sr,(mus*0.9*32767).astype(np.int16))

# ---------- SFX ----------
def whoosh(dur=0.7,soft=False):
    n=int(dur*sr); tt=np.arange(n)/sr; x=rng.standard_normal(n)
    out=np.zeros(n); fc=np.interp(tt,[0,dur*.6,dur],[400,3500 if not soft else 2200,1200])
    # time-varying bandpass via short blocks
    blk=512
    for i in range(0,n,blk):
        f=fc[i]; out[i:i+blk]=bp(x[max(0,i-2048):i+blk],f*0.6,min(f*1.6,20000))[-len(out[i:i+blk]):]
    e=np.sin(np.pi*np.clip(tt/dur,0,1))**2.2
    pan=np.interp(tt,[0,dur],[-.6,.6])
    s=out*e; return np.stack([s*(1-pan)/2+s/2, s*(1+pan)/2+s/2],1)
def blip(f=1760,f2=2637):
    n=int(.25*sr); tt=np.arange(n)/sr
    s=(np.sin(2*np.pi*f*tt)*np.exp(-tt/.035)+0.6*np.sin(2*np.pi*f2*tt)*np.exp(-(tt-.045).clip(0)/.03)*(tt>.045))
    s+=hp(rng.standard_normal(n),5000)*np.exp(-tt/.003)*.3
    return verb(s,.4)
def impact(soft=False):
    n=int(1.6*sr); tt=np.arange(n)/sr
    f=np.interp(tt,[0,.25,1.6],[95,48,40]); ph=2*np.pi*np.cumsum(f)/sr
    s=np.sin(ph)*np.exp(-tt/(.45 if not soft else .2))
    s+=lp(rng.standard_normal(n),1800)*np.exp(-tt/.05)*.5
    s=np.tanh(s*1.5)
    return verb(s*(0.6 if soft else 1),.3)
def drain():
    n=int(.9*sr); tt=np.arange(n)/sr; f=np.interp(tt,[0,.9],[1100,180])
    s=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-tt/.5)*(1-np.exp(-tt/.01))
    return verb(lp(s,3000)*.8,.4)
def ticks():
    n=int(1.4*sr); s=np.zeros(n)
    for k in range(14):
        ns=int(k*.08*sr); nn=int(.02*sr); s[ns:ns+nn]+=np.sin(2*np.pi*(2000+k*90)*np.arange(nn)/sr)*np.exp(-np.arange(nn)/sr/.004)
    return verb(s,.4)
GEN={'whoosh':lambda:whoosh(),'whoosh_soft':lambda:whoosh(.6,True),'blip':lambda:blip(),'blip2':lambda:blip(1318,1976),
     'impact':lambda:impact(),'impact_soft':lambda:impact(True),'drain':drain,'ticks':ticks}
fx=np.zeros((N,2))
for ts,k,g in E.SFX:
    x=GEN[k](); x=x/np.abs(x).max()*10**(g/20)
    off=-int((0.45 if 'whoosh' in k else 0)*sr)   # whoosh peaks at the event
    s=int(T.src_to_out(ts)*sr)+off; s=max(0,s); e=min(N,s+len(x)); fx[s:e]+=x[:e-s]
wf.write(T.ROOT+"/work/sfx.wav",sr,(np.clip(fx,-1,1)*32767).astype(np.int16))
print("music+sfx ok", DUR)
