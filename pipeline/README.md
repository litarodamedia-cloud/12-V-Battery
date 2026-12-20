# EV 12V battery video: edit pipeline

Scripted edit of the talking-head clip into a premium automotive-documentary cut.

| Step | Script | What it does |
|---|---|---|
| 1 | `transcribe.py` | faster-whisper large-v3 (Malay) word timestamps -> `words.json` |
| 2 | `matte.py` | RobustVideoMatting (ResNet50, ONNX) alpha + foreground per frame |
| 3 | `timeline.py` / `events.py` | Cut list (pause removal), zoom keyframes, B-roll/panel windows, SFX cues |
| 4 | `voice.py` | Cut + crossfade voice, HPF/denoise/EQ/compression, loudnorm -16 LUFS |
| 5 | `music.py` | Synthesised cinematic score + whooshes, blips, impacts (royalty-free) |
| 6 | `mix.py` | Voice-keyed music ducking, limiter, two-pass loudnorm -14 LUFS |
| 7 | `gfx.py` / `scenes.py` | Cairo vector motion graphics, cards and captions (Inter) |
| 8 | `render.py` | Relight + composite onto the LITARODA set, camera moves with parallax, grade, grain |

Render: `python3 render.py mp4 <start_frame> <end_frame> out.mp4` (run in parallel chunks, then concat + mux `mix.wav`).
Paths assume the session scratchpad layout in `timeline.py` (`ROOT`); adjust before re-running elsewhere.
