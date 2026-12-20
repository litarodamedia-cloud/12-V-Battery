import json, sys
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
import scipy.io.wavfile as wf, numpy as np
sr,a=wf.read(sys.argv[1]); a=a.astype(np.float32)/32768
segs, info = m.transcribe(a, word_timestamps=True, beam_size=5, language="ms", vad_filter=False)
out=[]
for s in segs:
    for w in s.words:
        out.append({"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3),"p":round(w.probability,2)})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}")
json.dump(out, open(sys.argv[2],"w"), indent=0)
