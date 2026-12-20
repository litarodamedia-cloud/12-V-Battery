import numpy as np, scipy.io.wavfile as wf, scipy.signal as sg, subprocess, sys, json, re
sys.path.insert(0,'.'); import timeline as T
R=T.ROOT+"/work/"
def rd(p):
    sr,x=wf.read(p); x=x.astype(np.float32)/32768
    return x if x.ndim==2 else np.stack([x,x],1)
def lufs(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af","ebur128","-f","null","-"],capture_output=True,text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r.stderr)[-1])
v=rd(R+"voice.wav"); m=rd(R+"music.wav"); fx=rd(R+"sfx.wav")
N=len(m); v=np.pad(v,((0,N-len(v)),(0,0)))
ml=lufs(R+"music.wav"); MUS_TARGET=-29.0
m*=10**((MUS_TARGET-ml)/20)
# ducking from voice envelope
sr=48000; e=np.abs(v[:,0]); w=int(.05*sr)
env=np.convolve(e,np.ones(w)/w,'same'); env=env/ (np.percentile(env,95)+1e-9)
active=np.clip((env-0.08)/0.25,0,1)
# smooth: attack 80ms, release 400ms
g=np.zeros_like(active); a1=np.exp(-1/(0.08*sr)); r1=np.exp(-1/(0.4*sr)); y=0
ds=active[::48]; gd=np.zeros_like(ds); a1=np.exp(-1/(0.08*1000)); r1=np.exp(-1/(0.4*1000))
for i,x in enumerate(ds):
    y = a1*y+(1-a1)*x if x>y else r1*y+(1-r1)*x; gd[i]=y
g=np.interp(np.arange(N),np.arange(len(gd))*48,gd)
duck=10**((-5.0*g)/20)
mix=v*1.0+m*duck[:,None]+fx
wf.write(R+"mix_pre.wav",sr,np.clip(mix,-1,1).astype(np.float32))
pre="alimiter=limit=0.89:attack=3:release=60:level=false,"
r=subprocess.run(["ffmpeg","-hide_banner","-i",R+"mix_pre.wav","-af",pre+"loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True)
mm=json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",r.stderr).group(0))
ln=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_LRA={mm['input_lra']}:measured_TP={mm['input_tp']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true"
subprocess.run(["ffmpeg","-v","error","-y","-i",R+"mix_pre.wav","-af",pre+ln,"-ar","48000","-c:a","pcm_s16le",R+"mix.wav"],check=True)
print("music lufs raw",ml,"final",lufs(R+"mix.wav"))
