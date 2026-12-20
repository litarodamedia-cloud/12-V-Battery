import numpy as np, scipy.io.wavfile as wf, subprocess, sys
sys.path.insert(0,'.'); import timeline as T
sr,a = wf.read(T.ROOT+"/work/audio48k.wav"); a=a.astype(np.float32)/32768
if a.ndim>1: a=a.mean(1)
xf=int(0.012*sr); parts=[]
for a0,b0 in T.SEGS:
    s=int(a0/T.FPS*sr); e=int(b0/T.FPS*sr)
    seg=a[max(0,s-xf//2):e+xf//2].copy()
    parts.append(seg)
out=parts[0]
for p in parts[1:]:
    r=np.linspace(0,1,xf); fo=np.cos(r*np.pi/2); fi=np.sin(r*np.pi/2)
    out=np.concatenate([out[:-xf], out[-xf:]*fo+p[:xf]*fi, p[xf:]])
n=int(T.OUT_FRAMES/T.FPS*sr); out=np.pad(out,(0,max(0,n-len(out))))[:n]
f=int(0.25*sr); out[-f:]*=np.linspace(1,0,f)
wf.write(T.ROOT+"/work/voice_raw.wav",sr,(out*32767).astype(np.int16))
af=("highpass=f=75,afftdn=nr=10:nf=-40:tn=1,"
    "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3800:t=q:w=1.5:g=2.5,equalizer=f=9000:t=h:w=1:g=1.5,"
    "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=2,"
    "loudnorm=I=-16:LRA=7:TP=-2:linear=true")
# two-pass loudnorm for accuracy
import json,re
r=subprocess.run(["ffmpeg","-hide_banner","-i",T.ROOT+"/work/voice_raw.wav","-af",af[:af.rfind("loudnorm")]+"loudnorm=I=-16:LRA=7:TP=-2:print_format=json","-f","null","-"],capture_output=True,text=True)
m=json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",r.stderr).group(0))
af2=af.replace("loudnorm=I=-16:LRA=7:TP=-2:linear=true",
  f"loudnorm=I=-16:LRA=7:TP=-2:measured_I={m['input_i']}:measured_LRA={m['input_lra']}:measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(["ffmpeg","-v","error","-y","-i",T.ROOT+"/work/voice_raw.wav","-af",af2,"-ar","48000","-ac","1",T.ROOT+"/work/voice.wav"],check=True)
print("voice ok", m["input_i"])
