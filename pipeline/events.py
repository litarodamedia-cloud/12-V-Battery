# Creative timeline (SOURCE seconds). Used by both audio and video.
import timeline as T
S = T.src_to_out
# zoom keyframes: (src_time, zoom, ease) ; ease: 'cut' = instant, else seconds of easing into this value
# between keyframes with ease=None value interpolates linearly-smooth (slow push)
ZOOM = [
 (0.00, 1.00,'cut'), (3.70,1.065,None),          # hook: slow push
 (4.034,1.14,'cut'), (6.70,1.155,None),           # punch-in on "Kenapa?" (hides jump cut)
 (6.74,1.03,0.45), (8.50,1.06,None),              # zoom out: "Meh aku nak cerita"
 (15.0,1.02,'cut'), (20.06,1.09,None),            # back from B-roll, slow push
 (26.40,1.12,'cut'), (26.667,1.11,None),
 (26.934,1.12,'cut'), (30.73,1.07,None),          # drift out
 (31.034,1.10,'cut'), (36.46,1.14,None),          # push
 (36.667,1.00,'cut'), (44.23,1.11,None),          # "Tapi..." reset wide, long tension push
 (44.467,1.12,'cut'), (44.95,1.125,None),
 (45.05,1.21,0.22), (47.0,1.22,None),             # punch-in "langsung tak boleh dihidupkan"
 (47.30,1.02,0.6), (55.34,1.10,None),             # "Jadi" zoom out, final slow push
]
# full-screen B-roll windows (src)
BROLL = [("ev_arch", 8.45, 15.0), ("sys12v", 20.0, 26.40)]
# panels over the speaker (src start, src end)
PANELS = [("p12v", 1.55, 3.70), ("phv", 5.20, 6.72), ("compare", 27.62, 36.40), ("fail", 38.75, 46.95)]
# sound effects in SOURCE time: (time, kind, gain_db)
SFX = [
 (1.55,'blip',-20),
 (4.034,'impact_soft',-21),
 (5.20,'blip2',-21),
 (6.66,'whoosh',-21),
 (8.40,'whoosh',-19), (9.0,'ticks',-27), (12.45,'blip',-24), (13.70,'blip2',-24),
 (14.92,'whoosh_soft',-24),
 (19.94,'whoosh',-19), (20.3,'blip2',-24), (21.50,'blip',-23), (22.62,'blip',-23), (23.46,'blip',-23), (25.30,'blip',-23),
 (26.36,'whoosh_soft',-24),
 (27.62,'blip2',-21), (31.46,'blip2',-22),
 (36.68,'impact',-17),
 (38.75,'blip',-22), (40.25,'drain',-22), (41.84,'blip2',-22),
 (45.02,'impact',-16),
 (47.22,'whoosh',-21),
]
# music sections in OUTPUT seconds
TAPI = S(36.70); JADI = S(47.25)
