# -*- coding: utf-8 -*-
from timeline import Scene
from engine import POSE

# Disposición "mapa del mundo" (centrado en el Pacífico) en coordenadas de mundo
MAP = {
 'EU': (330, 250), 'AF': (420, 700), 'AS': (800, 300), 'OC': (1060, 770),
 'NA': (1480, 290), 'SA': (1610, 760), 'AN': (1090, 1140),
}
NEMO = (1335, 985)
ALL = ['EU', 'AS', 'AF', 'NA', 'SA', 'OC', 'AN']

def map_layout(S, scale=0.5, only=None, **over):
    for k, (x, y) in MAP.items():
        if only and k not in only: continue
        S.place(k, x, y, scale)
    for k, v in over.items():
        S.place(k, *v)

def part(S, n, title):
    S.hud('part', 'PARTE %d|%s' % (n, title))

TTS = None
def new(name, **kw):
    return Scene(name, tts=TTS, **kw)
