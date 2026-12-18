# -*- coding: utf-8 -*-
"""Mapamundi: Parte 3 y Parte 4."""
from map_common import *
from mscenes_a import AFTER, base_after
import scenes_b as OLD

AF_T = (-780, 470)
SA_T = (-1000, 280)
GONE = {'AN': (300, 1600), 'NA': (-760, -1700)}
AT_NEMO = {'AF': (-1560, 40), 'SA': (-560, 170), 'AN': (-420, 760)}

def rescale(S, f):
    for (obj, prop), tr in S.tracks.items():
        if prop == 'scale' and obj in S.chars:
            tr.keys = [(t, v * f if isinstance(v, (int, float)) else v, e) for (t, v, e) in tr.keys]

def base3(S, integ=50, af_sa='home', na='home', an='gone', bg=None):
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); base_after(S, integ)
    if af_sa == 'travel':
        S.place('AF', *AF_T); S.place('SA', *SA_T)
    if na == 'gone': S.place('NA', *GONE['NA'])
    if an == 'gone': S.place('AN', *GONE['AN'])
    if bg: S.bg(bg, at=0)

def sc13_culpa():
    S = new('13_culpa', music='funky')
    base3(S, integ=52, an='home')
    S.banner('PARTE 3', '¿DÓNDE ESTÁ ANTÁRTIDA?', color='#7048e8', at=0.2)
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100, 0)
    S.place('AN', *GONE['AN'])
    for w in ALL: S.expr(w, 'worried')
    S.cam(*WIDE)
    S.wait(2.9)
    S.ac(True)
    S.say('NA', 'Muy bien. Que quede claro: esto es culpa de Asia.', expr='angry', pose='pointR')
    S.say('AS', '¡La máquina era para ayudar!', expr='angry', pose='arms_up')
    S.say('EU', 'Técnicamente, la culpa es de quien le dio al cien.', expr='annoyed', pose='hips')
    S.ac(False)
    t = S.t
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'): S.look(w, 'AS', t)
    S.cam(*WIDE, dur=0.4, at=t)
    S.cam(*face('AS', 1.25), dur=0.6, at=t + 0.6)
    S.wait(1.4)
    S.say('AS', '...Que fui yo. Vale. Ya lo sé.', expr='guilty', pose='idle')
    S.say('AS', 'Pero si he sido capaz de construir el problema, también puedo construir la solución.', expr='determined')
    S.ac(True)
    S.say('AF', '¿Sabéis qué? Mientras vosotros discutís, yo voy a ir a ese punto a ver qué hay.', expr='determined', pose='hips')
    S.say('EU', '¡No puedes ir solo! ¡No tenemos plan!', expr='scared', pose='present')
    S.say('AF', 'Por eso voy.', expr='smug')
    S.sound('knot')
    S.say('SA', '¡Voy contigo!', expr='excited', pose='arms_up')
    S.say('AF', '...Vale. Pero no toques nada.', expr='annoyed')
    t = S.t
    S.say('SA', '¿Yo? ¿Cuándo he tocado yo algo?', expr='happy', pose='shrug')
    S.anim('SA', 'glow', 1.0, 0.3, at=t + 1.2); S.anim('SA', 'glow', 0.0, 0.6, at=t + 2.0)
    S.sound('ding', at=t + 1.3, gain=0.6)
    S.ac(False)
    t = S.t + 0.3
    S.cam(-400, 150, 0.62, dur=1.0, at=t)
    S.move('AF', -150, 250, dur=2.0, at=t, e='io'); S.move('AF', *AF_T, dur=2.6, at=t + 2.0, e='io')
    S.move('SA', *SA_T, dur=3.6, at=t + 0.6, e='io')
    S.n('Así se formó la primera alianza del día: un explorador que no espera a nadie, y una compañera de viaje que no frena nunca.', at=t)
    S.t = max(S.t, t + 4.8)
    S.wait(0.4)
    S.direct()
    return S

def sc14_desaparicion():
    S = new('14_desaparicion', music='mystery')
    base3(S, af_sa='travel')
    S.prop('coco', 'coconut', 0, 0, scale=1.8); S.attach('coco', 'OC', 1)
    S.place('OC', *AFTER['OC'], expr='sleepy', arms='holdR')
    S.cam(*face('OC', 1.2))
    S.wait(0.4)
    S.say('OC', 'Por cierto... ¿nadie echa de menos a nadie?', look=(-0.6, 1))
    t = S.t
    S.prop('puddle', 'puddle', HOME['AN'][0], HOME['AN'][1] - 40, layer=0, scale=2.2)
    S.cam(*face('AN', 0.9), dur=1.4, at=t)
    S.sound('sting', at=t + 1.2)
    S.wait(2.2)
    S.ac(True)
    for w in ('EU', 'NA', 'AS'): S.expr(w, 'surprised')
    S.say('EU', '¿Dónde está Antártida?', expr='shocked')
    S.say('NA', 'Se ha ido. Justo después de la explosión. Sin decir ni adiós.', expr='thinking', pose='think')
    S.say('AS', 'Sabía lo de «otra vez». Y ahora desaparece. Muy normal todo.', expr='annoyed')
    S.say('NA', 'Caso cerrado. Antártida es el culpable.', expr='smug', pose='hips')
    S.say('EU', '¡No tenemos ninguna prueba!', expr='angry')
    S.say('NA', 'Por eso es el culpable perfecto. No está aquí para defenderse.', expr='proud')
    S.ac(False)
    S.cam(*WIDE, dur=0.8)
    S.n('En ausencia de pruebas, América del Norte tomó la decisión más natural del mundo: culpar al único que no estaba.')
    t = S.t
    S.cam(*face('OC', 1.2), dur=0.5, at=t)
    S.sound('slurp', at=t + 0.3)
    S.wait(0.8)
    S.say('OC', '...Yo lo vi irse.', expr='sleepy')
    t = S.t
    S.cam(*WIDE, dur=0.3, at=t)
    for w in ('EU', 'NA', 'AS'):
        S.look(w, 'OC', t); S.expr(w, 'furious', t)
    S.say('EU', '¡¿Y NO DIJISTE NADA?!', at=t, pose='arms_up')
    S.say('NA', '¡¿Y NO DIJISTE NADA?!', at=t + 0.08, pose='arms_up', bubble=False)
    S.say('AS', '¡¿Y NO DIJISTE NADA?!', at=t + 0.16, pose='arms_up', bubble=False)
    S.shake(12, 0.5, at=t)
    S.t = t + 1.9
    S.ac(True)
    S.say('OC', 'No me lo preguntasteis.', pose='shrug')
    for w in ('EU', 'NA', 'AS'): S.pose(w, 'idle'); S.expr(w, 'annoyed')
    S.say('EU', '¿Hacia dónde?', expr='thinking')
    S.say('OC', 'Al sur. Muy al sur. Más al sur que el propio sur.', look=(0, 1))
    S.wait(0.4)
    S.direct()
    return S

def sc15_buzotron():
    S = new('15_buzotron', music='build')
    base3(S, af_sa='travel')
    S.expr('AS', 'determined')
    ax, ay = AFTER['AS']
    S.cam(ax + 80, ay + 250, 0.9)
    S.n('Asia, por su parte, decidió arreglar su error de la única forma que sabía: construyendo otra cosa.', at=0.3)
    t = S.t
    for i in range(6):
        S.fx('sparkle', at=t + i * 0.3, dur=0.6, x=ax + 250 + (i % 3) * 40, y=ay + 420 + (i % 2) * 40)
        S.sound('weld', at=t + i * 0.3, gain=0.5)
    S.pose('AS', 'dig', t)
    SX, SY = ax + 320, ay + 560
    S.prop('sub', 'sub', SX, SY, scale=1.0, layer=1, light=False)
    S.set('sub', 'alpha', 0, 0); S.set('sub', 'alpha', 1, at=t + 1.8); S.set('sub', 'scale', 0.1, at=t + 1.8)
    S.anim('sub', 'scale', 1.0, 0.4, at=t + 1.8, e='back')
    S.sound('pop', at=t + 1.8); S.sound('ding', at=t + 2.0)
    S.t = t + 2.2
    S.say('AS', '¡Os presento al Buzotrón! Submarino teledirigido. Con luces. Y con botón de apagado.', expr='proud', pose='present')
    S.cam(*face('OC', 1.2), dur=0.4)
    S.say('OC', 'Progresas.', expr='annoyed')
    t = S.t
    S.cam(SX, SY, 1.0, dur=0.4, at=t)
    S.pmove('sub', y=SY + 120, dur=0.6, at=t + 0.3, scale=0.4, alpha=0.0)
    S.fx('splash', at=t + 0.7, dur=1.0, x=SX, y=SY + 120, size=1.4); S.sound('splash', at=t + 0.7)
    S.t = t + 1.6
    return S

def sc15b_abismo():
    S = OLD.sc15b_abismo(); rescale(S, 0.6); return S

def sc16_viaje():
    S = new('16_viaje', music='comedy')
    base3(S, integ=48)
    S.place('AF', 120, 200, expr='determined'); S.place('SA', -480, 230, expr='happy')
    S.cam(-200, 260, 0.7)
    D = 30.0
    S.move('AF', -620, 420, dur=D, at=0, e='lin'); S.move('SA', -1000, 330, dur=D, at=0, e='lin')
    S.cam(-760, 380, 0.7, dur=D, at=0, e='lin')
    S.wait(0.6)
    S.say('SA', 'Oye... ¿tú nunca tienes miedo?', look='AF')
    S.say('AF', 'Siempre.')
    S.say('SA', '¿Y entonces por qué vas tan decidido?', expr='thinking')
    S.say('AF', 'Porque si espero a no tener miedo, no llego a ningún sitio.', expr='neutral')
    S.say('SA', 'Qué bonito. ¿Me lo puedo apuntar?', expr='excited')
    S.say('AF', 'Apúntatelo.', expr='happy')
    S.wait(0.6)
    t = S.t
    S.anim('SA', 'glow', 0.9, 1.5, at=t)
    S.sound('hum', at=t, gain=0.5)
    S.say('SA', 'Anda. Mi cubito brilla.', expr='surprised', look=(0, -1))
    S.say('AF', '¿Tu qué?', expr='thinking')
    S.say('SA', 'Mi cubito de la suerte. Me lo encontré esta mañana.', expr='happy')
    S.say('AF', '¿Dónde?', expr='thinking')
    S.say('SA', 'Por ahí abajo, haciendo surf. Me choqué con no sé qué, y de repente...', expr='happy', gap=0.0)
    t = S.t
    S.cue('chase', at=t)
    S.sound('crack_big', at=t); S.shake(20, 0.8, at=t)
    afx, afy = S.get('AF', 'x', t), S.get('AF', 'y', t); sax, say_ = S.get('SA', 'x', t), S.get('SA', 'y', t)
    for i in range(4):
        cx = afx - 250 - i * 220
        S.crack('k%d' % i, [(cx, -100), (cx - 40, 300), (cx + 30, 700), (cx - 20, 1000)], dur=0.5, at=t + 0.2 + i * 0.9, width=50)
        S.sound('crack', at=t + 0.2 + i * 0.9, gain=0.8)
    S.expr('AF', 'scared', t); S.expr('SA', 'scared', t)
    S.say('AF', '¡Corre!', at=t + 0.3, pose='run')
    S.pose('SA', 'panic', t + 0.3)
    S.move('AF', afx - 900, afy + 60, dur=5.0, at=t + 0.6, e='lin'); S.move('SA', sax - 650, say_ - 40, dur=5.0, at=t + 0.6, e='lin')
    S.cam(afx - 600, 380, 0.65, dur=5.2, at=t + 0.6, e='lin')
    for i in range(4):
        tj = t + 0.9 + i * 1.15
        for w, base in (('AF', afy), ('SA', say_)):
            S.anim(w, 'scale', 1.12, 0.28, at=tj, e='out'); S.anim(w, 'scale', 1.0, 0.28, at=tj + 0.28, e='in')
        S.sound('jump', at=tj, gain=0.6)
    S.say('SA', '¡Salta!', at=t + 1.4)
    S.say('AF', '¡Estoy saltando!', at=t + 2.6)
    S.say('SA', '¡Pues salta más!', at=t + 3.8)
    S.t = t + 5.8
    S.sound('running', at=t + 0.6, gain=0.5)
    S.expr('AF', 'tired'); S.expr('SA', 'tired'); S.pose('AF', 'tired'); S.pose('SA', 'tired')
    S.cue('comedy', at=S.t)
    S.wait(0.6)
    S.say('AF', 'Uf... ¿Qué me estabas diciendo?', look='SA')
    S.say('SA', '¡No me acuerdo! ¡Casi me muero!', expr='shocked', pose='arms_up')
    S.n('Y así, entre salto y salto, la conversación se quedó a medias.')
    S.wait(0.3)
    return S

def sc16b_brujula():
    S = new('16b_brujula', music='mystery')
    base3(S, integ=47)
    cx, cy = -1250, 420
    for i, (a, L) in enumerate(((-0.5, 900), (0.3, 1000), (1.2, 800), (2.4, 900), (3.6, 950))):
        S.crack('x%d' % i, [(cx, cy), (cx + math.cos(a) * L * 0.5, cy + math.sin(a) * L * 0.5 + 40), (cx + math.cos(a) * L, cy + math.sin(a) * L)], dur=0.01, at=0, width=34)
    S.place('AF', -1560, 330, expr='thinking', arms='think'); S.place('SA', -820, 330, expr='worried')
    S.set('SA', 'glow', 0.3)
    S.cam(-1200, 330, 0.62)
    S.n('Un rato después, llegaron a un cruce. Cinco grietas, cinco direcciones.', at=0.3)
    S.ac(True, wide=(-1200, 330, 0.62))
    S.say('AF', 'Por aquí... no. Por aquí... tampoco.', look=(-1, 0.3))
    S.say('SA', 'Espera. Mira esto.', expr='surprised')
    S.ac(False)
    t = S.t
    S.cam(-820, 200, 1.1, dur=0.5, at=t)
    S.set('SA', 'flip', True, at=t); S.anim('SA', 'glow', 0.1, 0.4, at=t)
    S.set('SA', 'flip', False, at=t + 1.2); S.anim('SA', 'glow', 1.0, 0.4, at=t + 1.2)
    S.sound('hum', at=t + 1.2, gain=0.6)
    S.t = t + 2.0
    S.say('SA', 'Si miro hacia allí, brilla más. ¡Mi cubito es una brújula!', expr='excited', pose='pointL')
    S.ac(True)
    S.say('AF', '¿Y por qué brilla más cuando miras hacia el punto de las grietas?', expr='thinking')
    S.say('SA', 'Porque le gusta el sitio, supongo.', expr='happy', pose='shrug')
    S.ac(False)
    S.cam(*face('AF'), dur=0.6)
    S.cam(-1560, 330 + 90, 1.0, dur=0.6)
    S.wait(1.2)
    S.expr('AF', 'annoyed')
    S.wait(0.6)
    S.cam(-1200, 330, 0.62, dur=0.6)
    S.n('Era la segunda vez aquel día que alguien se hacía la pregunta correcta.')
    S.n('Y la segunda vez que nadie la contestaba.')
    t = S.t
    S.move('AF', *AT_NEMO['AF'], dur=2.4, at=t, e='io'); S.move('SA', -700, 300, dur=2.4, at=t + 0.2, e='io')
    S.cam(-1100, 420, 0.62, dur=2.4, at=t)
    S.wait(2.0)
    S.direct()
    return S

def sc17_artico():
    S = new('17_artico', music='funky')
    base3(S, integ=47, af_sa='travel')
    S.ac(True)
    S.wait(0.3)
    S.say('NA', 'Si falta una pieza, alguien tiene que encontrarla. Y ese alguien soy yo.', pose='hips', expr='proud')
    S.say('EU', 'Tenemos que hacerlo juntos. Con un plan.', pose='present')
    S.say('NA', 'Tu último plan nos estrelló.', expr='smug')
    S.say('EU', '¡Me estrellé contra ti!', expr='furious', pose='arms_up')
    S.say('NA', 'Detalles.', expr='smug')
    S.ac(False)
    t = S.t
    S.cam(-500, -700, 0.6, dur=0.5, at=t)
    S.move('NA', *GONE['NA'], dur=1.6, at=t + 0.3, e='in'); S.sound('whoosh', at=t + 0.5)
    S.wait(1.6)
    S.cam(*face('EU', 1.5), dur=0.4)
    S.mark('EU', 'anger', dur=1.4)
    S.wait(1.2)
    S.direct()
    return S

def sc17b_hielo():
    S = OLD.sc17b_hielo(); rescale(S, 0.62)
    S.props['ice']['params']; return S

def sc18_alianza():
    S = new('18_alianza', bg='ocean_dark', music='mystery')
    base3(S, integ=46, af_sa='travel')
    S.place('OC', 620, -260, hidden=True)
    S.prop('coco', 'coconut', 0, 0, scale=1.8); S.attach('coco', 'OC', 1)
    S.set('coco', 'alpha', 0, 0)
    S.expr('EU', 'thinking')
    S.cam(560, -560, 1.05)
    S.wait(0.4)
    S.say('EU', 'Asia. Entre tú y yo.', look='AS', gain=0.8)
    S.say('AS', '¿Sí?', look='EU')
    S.say('EU', 'Si recuperamos la pieza, ¿podrías controlar el mecanismo?', gain=0.8)
    S.say('AS', 'Podría... intentarlo.', expr='thinking')
    S.say('EU', 'Entonces, cuando la tengamos, lo hacemos nosotros. Sin votaciones. Sin América del Norte.', expr='smug', gain=0.8)
    S.say('AS', '¿Y los demás?', expr='worried')
    S.say('EU', 'Ya se lo explicaremos. Con un esquema.', expr='proud')
    t = S.t
    S.show('OC', t); S.set('coco', 'alpha', 1, at=t)
    S.cam(560, -420, 0.8, dur=0.5, at=t)
    S.sound('slurp', at=t + 0.3)
    S.wait(0.9)
    S.say('OC', 'Me encantan los esquemas.', expr='smug')
    t = S.t
    S.expr('EU', 'shocked', t); S.expr('AS', 'shocked', t)
    S.mark('EU', '!', at=t, dur=0.9); S.mark('AS', '!', at=t, dur=0.9)
    S.sound('boing', at=t)
    S.wait(0.8)
    S.say('OC', 'Tranquilos. No se lo diré a nadie. De momento.', expr='smug')
    S.cam(*WIDE, dur=1.0)
    S.n('A esas alturas había dos alianzas, un secreto, un sospechoso desaparecido y un continente cargando con un iceberg.')
    S.n('Y el día no había hecho más que empezar.')
    S.wait(0.3)
    S.fade_out = 0.5
    return S

def sc18b_escondite():
    import scenes_extra as X
    S = X.sc18b_escondite(); rescale(S, 0.45); return S

# ------------------------------------------------------------------ PARTE 4
def base4(S, integ=44, nemo=True, timer=36000, glyph=1):
    part(S, 4, 'LO QUE SABÍA ANTÁRTIDA'); S.hud('integ', integ)
    S.bg('ocean_dark', at=0)
    place_set(S, AFTER)
    S.set('EU', 'rot', 4); S.set('NA', 'rot', -4)
    web(S); S.crack('c2', C2, dur=0.01, at=0, width=48)
    for k, v in AT_NEMO.items(): S.place(k, *v)
    S.set('AF', 'scale', 0.85)
    mech(S, timer=timer, glyph=glyph, scale=0.45)

def sc19_encuentro():
    S = new('19_encuentro', bg='ocean_dark', music='mystery', fade_in=0.4)
    base4(S)
    S.banner('PARTE 4', 'LO QUE SABÍA ANTÁRTIDA', color='#0ca678', at=0.2)
    S.place('NA', *GONE['NA']); S.place('AN', -420, 1400, expr='mystery')
    S.expr('AF', 'determined'); S.expr('SA', 'worried'); S.set('SA', 'glow', 0.7)
    S.cam(-1000, 420, 0.75)
    S.wait(3.0)
    S.say('SA', 'Es aquí. El punto. Se nota frío...', expr='worried')
    t = S.t
    S.sound('ice_rise', at=t); S.sound('riser', at=t, gain=0.5)
    S.move('AN', *AT_NEMO['AN'], dur=2.4, at=t, e='out')
    S.fx('splash', at=t, dur=2.0, x=NEMO[0], y=NEMO[1] + 80, size=2.2)
    S.cam(-900, 520, 0.7, dur=2.0, at=t)
    S.t = t + 2.4
    S.ac(True, wide=(-900, 520, 0.7))
    S.say('AF', '¡Antártida!', expr='surprised', pose='pointR')
    S.say('AN', 'No deberíais estar aquí.', expr='mystery')
    S.ac(False)
    t = S.t
    S.place('NA', -760, -1500, expr='excited', arms='hold')
    S.prop('ice', 'iceberg', 0, 0, scale=1.4, layer=2); S.attach('ice', 'NA', 1, dx=-60, dy=-80)
    S.move('NA', *AFTER['NA'], dur=1.0, at=t, e='out'); S.sound('whoosh', at=t)
    S.cam(-600, -500, 0.75, dur=0.8, at=t)
    S.t = t + 1.1
    S.say('NA', '¡Tengo la pieza!', pose='hold')
    t = S.t
    nx, ny = AFTER['NA']
    S.detach('ice', at=t)
    S.set('ice', 'x', nx + 200, at=t); S.set('ice', 'y', ny + 60, at=t)
    S.pmove('ice', y=ny + 260, dur=0.4, at=t, e='in')
    S.fx('splash', at=t + 0.4, dur=1.0, x=nx + 200, y=ny + 300, size=1.4); S.sound('splash', at=t + 0.4)
    S.anim('ice', 'melt', 1.0, 2.5, at=t + 0.6, e='lin')
    S.pose('NA', 'present', t)
    S.sound('fizz', at=t + 0.6)
    S.t = t + 2.2
    S.ac(True)
    S.say('AF', 'Eso es un iceberg.', expr='annoyed')
    S.say('NA', 'Es un iceberg... muy especial.', expr='guilty')
    S.ac(False)
    S.cam(*WIDE, dur=1.0)
    for w in ('EU', 'AS', 'OC', 'NA'): S.look(w, (-0.8, 0.6))
    S.n('Por primera vez en todo el día, los siete continentes miraban al mismo sitio.')
    S.ac(True)
    S.say('NA', '¡Ajá! ¡Pillado! ¡En la escena del crimen!', expr='angry', pose='pointL')
    S.say('AN', 'Estaba vigilándolo. Como llevo haciendo doscientos millones de años.', expr='mystery')
    S.ac(False)
    S.cue('silence')
    S.wait(1.4)
    S.cam(*face('EU', 1.6), dur=0.3)
    S.say('EU', '...¿Cuánto?', expr='shocked')
    S.wait(0.5)
    S.fade_out = 0.5
    S.direct()
    return S

def sc20_pangea():
    S = new('20_pangea', bg='pangea', music='musicbox', fade_in=0.6)
    S.prop('label', 'label', 0, -820, layer=3, text='HACE 200 MILLONES DE AÑOS', scale=1.8)
    for w, (x, y) in PANGEA.items():
        S.place(w, x, y, 1.0, expr='angry', tremble=3)
    S.place('AN', *PANGEA['AN'], expr='worried')
    S.prop('mech', 'mech', 150, -100, scale=0.9, layer=0, alpha=0.0)
    S.set('mech', 'lit', 7); S.set('mech', 'timer', None)
    S.set('scene', 'ghosts', False)
    S.cam(150, -150, 0.6)
    S.say('AN', 'Hace muchísimo tiempo, estábamos todos juntos. Un único continente.', bubble=False, at=0.6)
    S.say('AN', 'Pangea.', bubble=False, gap=0.4)
    S.say('SA', '¡Me estás pisando!', at=S.t, gain=0.7)
    S.say('EU', '¡Quita tu península de mi cara!', at=S.t + 0.9, gain=0.7)
    S.say('NA', '¡Yo estaba aquí primero!', at=S.t + 1.8, gain=0.7)
    S.t += 3.2
    S.say('AN', 'América del Sur y África estaban tan pegadas que terminaban las frases la una de la otra.', bubble=False)
    S.cam(-60, -40, 1.0, dur=0.6)
    S.say('SA', '¡Oye, África, me pica la...', at=S.t, gain=0.7)
    S.say('AF', '...costa. Ya lo sé.', at=S.t + 1.6, gain=0.7)
    S.t += 3.2
    S.cam(150, -150, 0.6, dur=0.6)
    S.say('AN', 'Y no era bonito. Todos queríais el centro. Nadie tenía sitio.', bubble=False)
    t = S.t
    for w, (x, y) in PANGEA.items():
        if w == 'AN': continue
        S.move(w, x + (150 - x) * 0.08, y + (-150 - y) * 0.08, dur=2.0, at=t, e='in')
        S.set(w, 'tremble', 7.0, at=t); S.expr(w, 'furious', t)
    S.say('AN', 'Así que empujasteis. Mucho.', bubble=False)
    S.wait(0.6)
    t = S.t
    S.anim('mech', 'alpha', 0.85, 1.2, at=t)
    S.sound('hum', at=t, gain=0.7)
    S.say('AN', 'Debajo de nosotros estaba el mecanismo. El que mantiene el equilibrio de la Tierra.', bubble=False)
    S.say('AN', 'Si nos apretamos a la fuerza, lo interpreta como un peligro...', bubble=False)
    S.say('AN', '...y nos separa.', bubble=False, gap=0.3)
    t = S.t
    S.sound('crack_big', at=t); S.sound('boom', at=t + 0.2); S.shake(26, 1.6, at=t); S.flash(at=t, dur=0.3)
    S.anim('mech', 'alpha', 0.0, 1.5, at=t + 0.5)
    for w in ALL:
        S.move(w, *HOME[w], dur=2.6, at=t + 0.2, e='out')
        S.set(w, 'tremble', 0, at=t); S.expr(w, 'shocked', t)
    S.cam(*WIDE, dur=2.6, at=t + 0.2)
    for i in range(6):
        a = i * math.pi / 3 + 0.4
        S.crack('pg%d' % i, [(150, -150), (150 + math.cos(a) * 500, -150 + math.sin(a) * 350), (150 + math.cos(a + 0.2) * 1400, -150 + math.sin(a + 0.2) * 900)], dur=1.2, at=t + 0.1, width=34)
    S.t = t + 2.8
    S.say('AN', 'Yo estaba en el centro. Fui el único que lo vio todo.', bubble=False)
    S.say('AN', 'Cuando terminó, saqué mi pieza del mecanismo y la escondí bajo el hielo.', bubble=False)
    S.say('AN', 'Sin las siete piezas, nadie podría volver a activarlo.', bubble=False)
    S.wait(0.6)
    S.fade_out = 0.6
    return S

def sc21_revelacion():
    S = new('21_revelacion', bg='ocean_dark', music='mystery', fade_in=0.5)
    base4(S, timer=35232)
    for w in ALL: S.expr(w, 'surprised')
    S.set('SA', 'glow', 0.6); S.expr('AN', 'mystery')
    S.cam(*WIDE)
    S.ac(True)
    S.say('NA', '¿Y cómo sabemos que no te lo estás inventando?', expr='angry', at=0.4, pose='pointL')
    S.say('AN', 'Mira el hueco que falta.', expr='mystery')
    S.ac(False)
    t = S.t
    sx = NEMO[0] + 0.45 * 250 * math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7); sy = NEMO[1] + 0.45 * 250 * math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7)
    S.cam(sx, sy, 2.6, dur=0.8, at=t)
    S.sound('ding', at=t + 0.8, gain=0.5)
    S.wait(1.6)
    S.ac(True, wide=(-900, 450, 0.7))
    S.say('AF', 'Tiene su forma exacta. No miente.', expr='neutral')
    S.say('NA', '...Vale. Pero sigo vigilándote.', expr='annoyed')
    S.say('AF', 'Entonces... tú no has roto la Tierra.', expr='thinking')
    S.say('AN', 'Yo he intentado que no se rompiera. Durante doscientos millones de años.')
    S.say('AN', 'Sin que nadie me diera las gracias.', expr='sad')
    S.wait(0.6)
    S.say('OC', 'Gracias.', expr='neutral')
    S.ac(False)
    t = S.t
    S.set('AN', 'scarf_up', False, t + 0.6); S.expr('AN', 'happy', t + 0.6)
    S.cam(*(AT_NEMO['AN'][0], AT_NEMO['AN'][1] + 20, 1.6), dur=0.8, at=t)
    S.wait(1.4)
    S.say('AN', '...De nada.', gap=0.6)
    S.set('AN', 'scarf_up', True, S.t); S.expr('AN', 'mystery', S.t)
    S.ac(True)
    S.say('AN', 'Pero esta mañana, alguien sacó la pieza de su escondite.', expr='determined')
    S.say('AN', 'Al tocar el agua, el mecanismo despertó y empezó a buscarla.')
    S.ac(False)
    S.cam(-900, 450, 0.62, dur=0.6)
    S.say('AN', 'Por eso las grietas venían hacia aquí. Por eso os arrastraba.')
    S.cam(*face('EU', 1.5), dur=0.4)
    S.say('EU', '¿Y quién la sacó?', expr='thinking')
    t = S.t
    S.cue('silence', at=t)
    S.anim('SA', 'glow', 1.0, 1.5, at=t)
    S.sound('hum', at=t, gain=0.8)
    sx, sy = AT_NEMO['SA']
    S.cam(sx, sy - 120, 1.6, dur=2.5, at=t)
    for w in ('EU', 'NA', 'AS', 'OC', 'AF', 'AN'):
        S.look(w, 'SA', t + 1.0 + random.random() * 0.8)
    S.wait(2.8)
    S.say('SA', '...¿Mi cubito?', expr='guilty')
    S.cam(*(AT_NEMO['AN'][0], AT_NEMO['AN'][1] + 20, 1.6), dur=0.3)
    S.say('AN', 'Tu cubito.')
    S.cam(sx, sy - 80, 1.4, dur=0.3)
    S.say('SA', '¡Pero si me lo encontré! ¡Estaba haciendo surf, me choqué contigo, salió volando y era muy bonito!', expr='guilty', pose='shrug')
    S.wait(0.2)
    S.direct()
    return S

def sc21b_flash():
    S = new('21b_flash', bg='pangea', music='comedy', fade_in=0.3)
    S.prop('label', 'label', 0, -820, layer=3, text='ESTA MAÑANA', scale=1.8)
    home(S)
    S.set('scene', 'ghosts', False)
    S.place('AN', *HOME['AN'], expr='sleepy'); S.place('SA', -700, 200, expr='excited', arms='arms_up')
    S.prop('surf', 'surf', 0, 0, scale=2.4, layer=0); S.set('surf', 'attach', ('SA', 0, -40, 560))
    S.set('SA', 'crystal', False)
    S.prop('cr', 'crystal', 0, 840, scale=1.6, layer=2, alpha=0.0)
    S.cam(-200, 500, 0.75)
    S.n('Resultó que el primer gran misterio del día tenía una explicación muy sencilla.', at=0.3)
    S.move('SA', -350, 350, dur=1.6, at=0.6, e='in')
    T = 2.2
    S.sound('hit', at=T); S.shake(14, 0.4, at=T)
    S.move('SA', -560, 240, dur=0.4, at=T, e='out'); S.expr('AN', 'shocked', T); S.expr('SA', 'surprised', T)
    S.set('cr', 'alpha', 1.0, at=T)
    S.pmove('cr', x=-250, y=200, dur=0.5, at=T, e='out'); S.pmove('cr', x=-540, y=-30, dur=0.5, at=T + 0.5, e='in')
    S.set('cr', 'alpha', 0.0, at=T + 1.0); S.set('SA', 'crystal', True, at=T + 1.0)
    S.sound('ding', at=T + 1.0); S.fx('sparkle', at=T + 1.0, dur=0.8, x=-540, y=-30)
    S.expr('SA', 'excited', T + 1.1)
    S.t = max(S.t, T + 1.3)
    S.n('América del Sur había encontrado algo brillante. Y se lo había quedado.')
    S.wait(0.4)
    return S

def sc21c_reinicio():
    S = new('21c_reinicio', bg='ocean_dark', music='tension', fade_in=0.3)
    base4(S, timer=35232)
    for w in ALL: S.expr(w, 'worried')
    S.set('SA', 'glow', 0.8); S.expr('SA', 'guilty')
    S.cam(*WIDE)
    S.ac(True, wide=(-900, 450, 0.62))
    S.say('NA', '¡Entonces la culpable es ella!', expr='angry', pose='pointL', at=0.3)
    S.say('SA', '¡Fue sin querer!', expr='guilty', pose='panic')
    S.say('AN', 'No. Sacar la pieza no fue lo peor.', expr='determined')
    S.say('AN', 'Lo peor fue lo que hicisteis después.', gap=0.5)
    S.ac(False)
    t = S.t
    for i, w in enumerate(('EU', 'NA', 'AS')):
        S.cam(*face(w, 1.4), at=t + i * 0.7)
        S.expr(w, 'guilty', t + i * 0.7)
        S.sound('hit_soft', at=t + i * 0.7, gain=0.5)
    S.cam(*WIDE, at=t + 2.1)
    S.t = t + 2.2
    S.ac(True)
    S.say('AN', 'Al juntaros a la fuerza, con esa máquina, el mecanismo ha hecho lo mismo que en Pangea.')
    S.say('AN', 'Ha empezado el reinicio.')
    S.say('AS', '¿Y los símbolos que cuentan hacia atrás?', expr='worried')
    S.say('AN', 'Son horas.')
    S.ac(False)
    t = S.t
    S.set('mech', 'glyph', 0, at=t); S.sound('ding', at=t, gain=0.6)
    S.cam(NEMO[0], NEMO[1], 2.2, dur=0.6, at=t)
    S.say('AN', 'Cuando lleguen a cero, cada continente quedará aislado. Sin vecinos. Sin puentes.')
    S.say('AN', 'Solo. Para siempre.', gap=0.6)
    t = S.t
    S.cam(*WIDE, dur=0.8, at=t)
    S.set('hud', 'integ', None, at=t)
    S.hud('timer', 35232, at=t)
    S.hud('timer', 35232 - 25, at=t + 25, dur=25)
    S.sound('clock', at=t, gain=0.6)
    S.n('Habían pasado catorce horas desde el choque. Les quedaban menos de diez.')
    S.cam(-850, 350, 0.9, dur=0.5)
    S.say('SA', '¡Vale! ¡Pues la pongo en su sitio y ya está!', expr='determined', pose='arms_up')
    t = S.t
    sx, sy = AT_NEMO['SA']
    S.move('SA', sx - 220, sy + 140, dur=0.6, at=t, e='in')
    S.say('AN', '¡No! ¡Así no!', at=t + 0.2, expr='scared', pose='arms_up')
    T = t + 0.7
    S.fx('shock', at=T, dur=0.8, x=NEMO[0], y=NEMO[1], size=1.4, color=(0.5, 0.9, 1)); S.sound('zap', at=T); S.shake(18, 0.6, at=T)
    S.move('SA', sx + 60, sy - 40, dur=0.5, at=T, e='out', rot=-25); S.anim('SA', 'rot', 0, 0.5, at=T + 0.6)
    S.expr('SA', 'shocked', T)
    S.set('SA', 'crystal', False, at=T)
    S.prop('cr', 'crystal', sx - 220, sy - 200, scale=1.6, layer=2, at=T)
    S.set('cr', 'alpha', 0.0, at=0); S.set('cr', 'alpha', 1.0, at=T)
    S.pmove('cr', x=NEMO[0] + 150, y=NEMO[1] - 350, dur=0.45, at=T, e='out'); S.pmove('cr', x=NEMO[0], y=NEMO[1], dur=0.5, at=T + 0.45, e='in')
    S.pmove('cr', dur=1.4, at=T + 0.95, scale=0.05, alpha=0.0, e='in')
    S.fx('splash', at=T + 0.95, dur=1.0, x=NEMO[0], y=NEMO[1], size=1.2); S.sound('splash', at=T + 0.95); S.sound('sink', at=T + 1.1)
    for w in ALL:
        if w != 'SA': S.expr(w, 'shocked', T + 0.95)
    S.cam(NEMO[0], NEMO[1], 1.5, dur=1.2, at=T + 0.9)
    S.t = T + 2.8
    S.cue('silence', at=T + 0.9)
    S.cam(*face('NA', 1.2), dur=0.3)
    S.say('NA', '...Genial.', expr='annoyed')
    S.cam(-900, 450, 0.62, dur=0.6)
    S.say('AN', 'Mientras el reinicio esté en marcha, la pieza no encaja. Hay que detenerlo primero.', expr='worried')
    S.say('AN', 'Y ahora, además, hay que sacarla del fondo de la grieta.')
    S.wait(0.4)
    S.direct()
    return S

def sc21d_traicion():
    S = new('21d_traicion', bg='ocean_dark', music='tension', fade_in=0.0)
    base4(S, timer=35100, glyph=0)
    S.set('hud', 'integ', None, at=0)
    S.hud('timer', 35100); S.hud('timer', 35000, at=100, dur=100)
    for w in ALL: S.expr(w, 'worried')
    S.set('SA', 'crystal', False)
    S.cam(*face('EU', 1.3))
    S.say('EU', 'Bien. Cuando recuperemos la pieza, Asia y yo podemos encargarnos del mecanismo...', expr='thinking', at=0.3)
    t = S.t
    S.cam(*face('NA', 1.3), dur=0.3, at=t)
    S.wait(0.4)
    S.say('NA', '¿Asia y tú?', expr='thinking')
    S.cam(*face('EU', 1.3), dur=0.3)
    S.say('EU', '...He dicho «todos». Asia y todos.', expr='guilty')
    S.cam(*face('OC', 1.3), dur=0.3)
    S.say('OC', 'Ha dicho «Asia y yo». Tenían un plan secreto para hacerlo sin ti. Con esquema.', expr='smug')
    t = S.t
    S.cue('silence', at=t)
    S.cam(*face('NA', 1.3), dur=0.3, at=t)
    S.expr('NA', 'furious', t); S.mark('NA', 'anger', at=t, dur=1.5)
    S.sound('hit_soft', at=t)
    S.wait(0.4)
    S.ac(True)
    S.say('NA', '¿Un plan secreto? ¿Sin mí?', expr='furious', pose='arms_up')
    S.say('AS', '¡Era solo un esquema!', expr='guilty', pose='shrug')
    S.say('NA', '¡Llevo todo el día intentando salvar el planeta y vosotros me dejáis fuera!', expr='furious', pose='pointR')
    S.say('EU', 'Llevas todo el día intentando mandar.', expr='angry')
    S.say('NA', '...¡Es lo mismo!', expr='furious')
    S.wait(0.4)
    S.say('AF', 'No. No es lo mismo.', expr='neutral')
    S.ac(False)
    t = S.t
    S.expr('NA', 'sad', t); S.set('NA', 'flip', True, at=t + 0.6)
    S.cam(*face('NA', 1.1), dur=1.2, at=t)
    S.wait(1.6)
    S.n('Por primera vez en todo el día, nadie supo qué decir.')
    S.wait(0.8)
    S.cam(*face('EU', 1.4), dur=0.8)
    S.say('EU', 'Tienes razón. No estuvo bien. Lo siento.', expr='sad')
    S.say('EU', 'A todos.', expr='sad', look=(0.6, 0.6))
    t = S.t
    S.set('NA', 'flip', False, at=t + 0.4); S.expr('NA', 'neutral', t + 0.4)
    S.cam(*face('NA', 1.2), dur=0.6, at=t)
    S.wait(1.0)
    S.say('NA', '...Disculpas aceptadas. A medias.', expr='annoyed')
    S.wait(0.3)
    S.direct()
    return S

def sc21e_tengoplan():
    S = new('21e_tengoplan', bg='ocean_dark', music='comedy', fade_in=0.0)
    base4(S, timer=35000, glyph=0)
    S.set('hud', 'integ', None, at=0)
    S.hud('timer', 35000); S.hud('timer', 34970, at=30, dur=30)
    for w in ALL: S.expr(w, 'worried')
    S.set('SA', 'crystal', False)
    S.cam(*face('EU', 1.4))
    S.wait(0.3)
    S.ac(True)
    S.say('EU', 'Vale. Tengo un plan.', expr='determined', look=(0.5, 0.6))
    S.say('SA', '¿Como el último?', expr='annoyed')
    S.say('EU', 'Este es diferente.', expr='proud')
    S.say('OC', 'Eso también lo dijiste la última vez.', expr='annoyed')
    S.ac(False)
    t = S.t + 0.2
    S.cam(*face('EU', 1.4), dur=0.3, at=t - 0.2)
    S.sound('crack', at=t); S.shake(12, 0.4, at=t)
    cr = [(-60, -50), (-30, 10), (-50, 60), (-10, 120), (-30, 170)]
    for k in range(1, 6):
        S.set('EU', 'cracks', [(cr, k / 5)], at=t + k * 0.06)
    S.expr('EU', 'shocked', t); S.look('EU', (0, 1), t)
    S.mark('EU', '!', at=t, dur=0.9)
    S.t = t + 1.4
    S.say('EU', '...Este es MUY diferente.', expr='worried', look=(0, 0))
    S.wait(0.5)
    S.direct()
    return S

SCENES = [sc13_culpa, sc14_desaparicion, sc15_buzotron, sc15b_abismo, sc16_viaje, sc16b_brujula, sc17_artico, sc17b_hielo, sc18_alianza,
          sc18b_escondite, sc19_encuentro, sc20_pangea, sc21_revelacion, sc21b_flash, sc21c_reinicio, sc21d_traicion, sc21e_tengoplan]
