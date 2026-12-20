# Shared edit decision list + timing helpers. All event times are SOURCE seconds.
import json, os
FPS = 30
ROOT = "/tmp/claude-0/s/023192792813/scratchpad"
# kept source frame ranges [a, b)
SEGS = [(0,111),(121,684),(689,800),(808,922),(931,1094),(1100,1327),(1334,1660)]
OUT_FRAMES = sum(b-a for a,b in SEGS)

def out_to_src_frame(k):
    for a,b in SEGS:
        if k < b-a: return a+k
        k -= b-a
    return SEGS[-1][1]-1

def src_to_out(t):
    """source seconds -> output seconds (times inside a cut snap to the cut point)"""
    f = t*FPS; acc = 0
    for a,b in SEGS:
        if f < a: return acc/FPS
        if f < b: return (acc + f - a)/FPS
        acc += b-a
    return acc/FPS

CUTS_OUT = []  # output times of cuts
_acc=0
for a,b in SEGS[:-1]:
    _acc += b-a; CUTS_OUT.append(_acc/FPS)

WORDS = json.load(open(os.path.join(ROOT,"work/words.json")))
WORDS[15]["w"] = "Meh"   # whisper heard "May" — colloquial "Meh aku nak cerita"
