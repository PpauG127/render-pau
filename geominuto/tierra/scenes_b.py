# -*- coding: utf-8 -*-
"""Parte 3 (La desaparición) y Parte 4 (Lo que sabía Antártida)."""
import math, random
from common import *

def web_cracks(S, w=26, at=0, dur=0.01):
    rnd = random.Random(8)
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.3
        pts = [(960, 520)]
        for j in range(1, 5):
            r = j * 230
            pts.append((960 + math.cos(a + rnd.uniform(-0.15, 0.15)) * r, 520 + math.sin(a + rnd.uniform(-0.15, 0.15)) * r))
        S.crack('w%d' % i, pts, dur=dur, at=at, width=w)

CLUSTER = {'EU': (640, 470), 'NA': (1290, 480), 'AS': (960, 250), 'AF': (560, 820), 'OC': (1390, 830), 'SA': (960, 880)}

def cluster(S, sc=0.5, only=None, **ex):
    for w, (x, y) in CLUSTER.items():
        if only and w not in only: continue
        S.place(w, x, y, sc, expr=ex.get(w, 'worried'))

# ------------------------------------------------------------------ PARTE 3
def sc13_culpa():
    S = new('13_culpa', music='funky')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 52)
    S.banner('PARTE 3', '¿DÓNDE ESTÁ ANTÁRTIDA?', color='#7048e8', at=0.2)
    web_cracks(S)
    cluster(S)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100, 0)
    S.cam(960, 560, 0.85)
    S.wait(2.9)
    S.say('NA', 'Muy bien. Que quede claro: esto es culpa de Asia.', expr='angry', pose='pointL')
    S.say('AS', '¡La máquina era para ayudar!', expr='angry', pose='arms_up')
    S.say('EU', 'Técnicamente, la culpa es de quien le dio al cien.', expr='annoyed', pose='hips')
    t = S.t
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'): S.look(w, 'AS', t)
    S.cam(960, 250, 1.8, dur=0.6, at=t)
    S.wait(1.2)
    S.say('AS', '...Que fui yo. Vale. Ya lo sé.', expr='guilty', pose='idle')
    S.say('AS', 'Pero si he sido capaz de construir el problema, también puedo construir la solución.', expr='determined')
    S.cam(960, 560, 0.85, dur=0.6)
    S.wait(0.3)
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
    t = S.t + 0.3
    S.move('AF', -400, 900, dur=3.0, at=t, e='in'); S.move('SA', -300, 1000, dur=3.2, at=t + 0.2, e='in')
    S.n('Así se formó la primera alianza del día: un explorador que no espera a nadie, y una compañera de viaje que no frena nunca.', at=t)
    S.wait(0.4)
    return S

def sc14_desaparicion():
    S = new('14_desaparicion', music='mystery')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 50)
    web_cracks(S)
    cluster(S, only=('EU', 'NA', 'AS', 'OC'))
    S.prop('coco', 'coconut', 0, 0, scale=0.8); S.attach('coco', 'OC', 1)
    S.place('OC', 1390, 830, 0.5, expr='sleepy', arms='holdR')
    S.cam(960, 560, 0.85)
    S.wait(0.4)
    S.say('OC', 'Por cierto... ¿nadie echa de menos a nadie?', look=(0.3, 1))
    t = S.t
    S.prop('puddle', 'puddle', 1700, 1250, layer=0)
    S.cam(1700, 1220, 1.6, dur=1.4, at=t)
    S.sound('sting', at=t + 1.2)
    S.wait(2.2)
    S.cam(960, 560, 0.85, dur=0.6)
    for w in ('EU', 'NA', 'AS'): S.expr(w, 'surprised')
    S.say('EU', '¿Dónde está Antártida?', expr='shocked')
    S.say('NA', 'Se ha ido. Justo después de la explosión. Sin decir ni adiós.', expr='thinking', pose='think')
    S.say('AS', 'Sabía lo de «otra vez». Y ahora desaparece. Muy normal todo.', expr='annoyed')
    S.say('NA', 'Caso cerrado. Antártida es el culpable.', expr='smug', pose='hips')
    S.say('EU', '¡No tenemos ninguna prueba!', expr='angry')
    S.say('NA', 'Por eso es el culpable perfecto. No está aquí para defenderse.', expr='proud')
    S.n('En ausencia de pruebas, América del Norte tomó la decisión más natural del mundo: culpar al único que no estaba.')
    t = S.t
    S.sound('slurp', at=t)
    S.wait(0.6)
    S.say('OC', '...Yo lo vi irse.', expr='sleepy')
    t = S.t
    for w in ('EU', 'NA', 'AS'):
        S.look(w, 'OC', t); S.expr(w, 'furious', t)
    S.say('EU', '¡¿Y NO DIJISTE NADA?!', at=t, pose='arms_up')
    S.say('NA', '¡¿Y NO DIJISTE NADA?!', at=t + 0.08, pose='arms_up', bubble=False)
    S.say('AS', '¡¿Y NO DIJISTE NADA?!', at=t + 0.16, pose='arms_up', bubble=False)
    S.shake(10, 0.5, at=t)
    S.t = t + 1.9
    S.say('OC', 'No me lo preguntasteis.', pose='shrug')
    for w in ('EU', 'NA', 'AS'): S.pose(w, 'idle'); S.expr(w, 'annoyed')
    S.say('EU', '¿Hacia dónde?', expr='thinking')
    S.say('OC', 'Al sur. Muy al sur. Más al sur que el propio sur.', look=(0, 1))
    S.wait(0.4)
    return S

def sc15_buzotron():
    S = new('15_buzotron', music='build')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 50)
    web_cracks(S)
    cluster(S, only=('EU', 'NA', 'AS', 'OC'))
    S.place('AS', 960, 420, 0.6, expr='determined')
    S.cam(960, 460, 1.05)
    S.n('Asia, por su parte, decidió arreglar su error de la única forma que sabía: construyendo otra cosa.', at=0.3)
    t = S.t
    for i in range(6):
        S.fx('sparkle', at=t + i * 0.3, dur=0.6, x=1180 + (i % 3) * 30, y=560 + (i % 2) * 30)
        S.sound('weld', at=t + i * 0.3, gain=0.5)
    S.pose('AS', 'dig', t)
    S.prop('sub', 'sub', 1220, 600, scale=0.6, layer=1, light=False)
    S.set('sub', 'alpha', 0, 0); S.set('sub', 'alpha', 1, at=t + 1.8); S.set('sub', 'scale', 0.1, at=t + 1.8)
    S.anim('sub', 'scale', 0.6, 0.4, at=t + 1.8, e='back')
    S.sound('pop', at=t + 1.8); S.sound('ding', at=t + 2.0)
    S.t = t + 2.2
    S.say('AS', '¡Os presento al Buzotrón! Submarino teledirigido. Con luces. Y con botón de apagado.', expr='proud', pose='present')
    S.say('OC', 'Progresas.', expr='annoyed')
    t = S.t
    S.pmove('sub', y=700, dur=0.6, at=t, scale=0.3, alpha=0.0)
    S.fx('splash', at=t + 0.4, dur=1.0, x=1220, y=700, size=0.8); S.sound('splash', at=t + 0.4)
    S.t = t + 1.3
    return S

def sc15b_abismo():
    S = new('15b_abismo', bg='abyss', music='mystery', fade_in=0.3)
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 50)
    S.set('scene', 'seabed', 2900)
    S.set('scene', 'riftglow', 1.0)
    S.prop('sub', 'sub', 700, 200, scale=0.7, layer=2)
    S.prop('bub', 'bubbles', 700, 140, layer=2, n=10)
    S.prop('machine', 'machine', 1280, 1500, scale=0.55, layer=0); S.set('machine', 'power', 100, 0); S.set('machine', 'rot', 12, 0)
    S.prop('mech', 'mech', 960, 2620, scale=1.0, layer=0)
    S.set('mech', 'lit', 6, 0); S.set('mech', 'timer', 64800 + 2700, 0); S.anim('mech', 'timer', 64800 + 2700 - 90, 90, at=0, e='lin'); S.set('mech', 'glyph', 1, 0)
    S.cam(700, 260, 1.0)
    S.sound('sonar', at=0.5); S.sound('sonar', at=3.5)
    # descenso
    S.pmove('sub', x=1000, y=1350, dur=6, at=0.4, e='io'); S.pmove('bub', x=1000, y=1290, dur=6, at=0.4, e='io')
    S.cam(1000, 1350, 1.0, dur=6, at=0.4)
    S.say('AS', 'Profundidad: dos mil metros. Todo oscuro. Todo normal.', at=1.0)
    S.t = 6.6
    S.cam(1150, 1450, 1.3, dur=1.0)
    S.say('AS', 'Anda. Ahí estás, Acercador. Luego te apago.')
    S.wait(0.3)
    t = S.t
    S.cam(960, 2350, 0.62, dur=2.4, at=t)
    S.pmove('sub', x=760, y=2000, dur=2.4, at=t); S.pmove('bub', x=760, y=1940, dur=2.4, at=t)
    S.sound('riser', at=t); S.sound('reveal', at=t + 2.4)
    S.cue('reveal', at=t + 2.3)
    S.t = t + 3.0
    S.say('AS', 'Eso... no lo he construido yo.', gap=0.5)
    S.say('AS', 'Chicos. He encontrado algo. Es antiguo. Es enorme.')
    S.cam(960, 2620, 1.0, dur=1.2)
    S.say('AS', 'Tiene siete huecos. Y cada hueco tiene la forma de uno de nosotros.')
    S.say('EU', '¿Cuántos están encendidos?')
    t = S.t
    sx, sy = 960 + 250 * math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7), 2620 + 250 * math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7)
    S.cam(sx, sy, 2.4, dur=1.0, at=t)
    S.say('AS', 'Seis. Falta uno.', gap=0.5)
    S.say('AS', 'El de Antártida.')
    S.say('NA', '¡LO SABÍA!')
    S.cam(960, 2620, 2.2, dur=1.0)
    S.say('AS', 'Y en el centro hay unos símbolos que van cambiando. Cuentan hacia atrás.')
    S.say('AS', 'No sé qué cuentan... pero lo cuentan con muchas ganas.')
    t = S.t + 0.3
    S.sound('deep_boom', at=t); S.shake(12, 0.8, at=t)
    S.fx('shock', at=t, dur=1.0, x=960, y=2620, size=1.2, color=(0.5, 0.9, 1))
    S.sound('static', at=t + 0.3)
    S.set('scene', 'tint', (0, 0, 0, 0.0), at=0)
    for k in range(6):
        S.set('scene', 'tint', (0, 0, 0, 0.85 if k % 2 == 0 else 0.3), at=t + 0.3 + k * 0.12)
    S.set('scene', 'tint', (0, 0, 0, 0.82), at=t + 1.1)
    S.cam(960, 2350, 1.3, dur=0.5, at=t + 0.3)
    S.place('AN', 1280, 2330, 0.55, expr='mystery', alpha=0.0)
    S.anim('AN', 'alpha', 0.9, 0.6, at=t + 1.6); S.anim('AN', 'alpha', 0.0, 0.3, at=t + 3.4)
    S.set('AN', 'layer', 5)
    S.sound('sting', at=t + 1.7)
    S.say('AS', '¿Buzotrón? ¿Me oyes? Se ha ido la luz...', at=t + 1.2)
    S.t = t + 3.6
    S.say('AS', '¿Hola? ¿Hay... alguien ahí abajo?', gain=0.9)
    S.wait(0.8)
    S.fade_out = 0.5
    return S

def sc16_viaje():
    S = new('16_viaje', music='comedy')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 48)
    S.place('AF', 700, 520, 0.62, expr='determined'); S.place('SA', 1180, 610, 0.55, expr='happy')
    S.cam(940, 560, 1.0)
    # caminan: la cámara les sigue (se desplaza todo hacia la derecha)
    D = 34.0
    S.move('AF', 700 + 2600, 520, dur=D, at=0, e='lin'); S.move('SA', 1180 + 2600, 610, dur=D, at=0, e='lin')
    S.cam(940 + 2600, 560, dur=D, at=0, e='lin')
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
    # ¡grietas! persecución
    t = S.t
    S.cue('chase', at=t)
    S.sound('crack_big', at=t); S.shake(18, 0.8, at=t)
    x0 = S.get('AF', 'x', t)
    for i in range(4):
        cx = x0 + 500 + i * 420
        S.crack('k%d' % i, [(cx, -200), (cx + 40, 300), (cx - 30, 700), (cx + 20, 1300)], dur=0.5, at=t + 0.2 + i * 0.9, width=46)
        S.sound('crack', at=t + 0.2 + i * 0.9, gain=0.8)
    S.expr('AF', 'scared', t); S.expr('SA', 'scared', t)
    S.say('AF', '¡Corre!', at=t + 0.3, pose='run')
    S.pose('SA', 'panic', t + 0.3)
    # saltos
    S.move('AF', x0 + 2200, None, dur=5.0, at=t + 0.6, e='lin'); S.move('SA', x0 + 2300, None, dur=5.0, at=t + 0.6, e='lin')
    S.cam(x0 + 1500, 560, 0.85, dur=5.2, at=t + 0.6, e='lin')
    for i in range(4):
        tj = t + 0.9 + i * 1.15
        for w, y0 in (('AF', 520), ('SA', 610)):
            S.anim(w, 'y', y0 - 120, 0.28, at=tj, e='out'); S.anim(w, 'y', y0, 0.28, at=tj + 0.28, e='in')
        S.sound('jump', at=tj, gain=0.6)
    S.say('SA', '¡Salta!', at=t + 1.4)
    S.say('AF', '¡Estoy saltando!', at=t + 2.6)
    S.say('SA', '¡Pues salta más!', at=t + 3.8)
    S.t = t + 5.8
    S.sound('running', at=t + 0.6, gain=0.5)
    S.expr('AF', 'tired'); S.expr('SA', 'tired')
    S.expr('AF', 'worried'); S.expr('SA', 'worried'); S.pose('AF', 'tired'); S.pose('SA', 'tired')
    S.cue('comedy', at=S.t)
    S.wait(0.6)
    S.say('AF', 'Uf... ¿Qué me estabas diciendo?', look='SA')
    S.say('SA', '¡No me acuerdo! ¡Casi me muero!', expr='shocked', pose='arms_up')
    S.n('Y así, entre salto y salto, la conversación se quedó a medias.')
    S.wait(0.3)
    return S

def sc17_artico():
    S = new('17_artico', music='funky')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 47)
    web_cracks(S)
    S.place('EU', 700, 520, 0.6, expr='annoyed'); S.place('NA', 1250, 520, 0.55, expr='determined')
    S.cam(970, 480, 1.05)
    S.wait(0.3)
    S.say('NA', 'Si falta una pieza, alguien tiene que encontrarla. Y ese alguien soy yo.', pose='hips', expr='proud')
    S.say('EU', 'Tenemos que hacerlo juntos. Con un plan.', pose='present')
    S.say('NA', 'Tu último plan nos estrelló.', expr='smug')
    S.say('EU', '¡Me estrellé contra ti!', expr='furious', pose='arms_up')
    S.say('NA', 'Detalles.', expr='smug')
    t = S.t
    S.move('NA', 1250, -600, dur=1.6, at=t, e='in'); S.sound('whoosh', at=t + 0.3)
    S.wait(1.3)
    S.mark('EU', 'anger', dur=1.4)
    S.wait(0.8)
    return S

def sc17b_hielo():
    S = new('17b_hielo', bg='arctic', music='funky')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 47)
    S.place('NA', 960, 1500, 0.7, expr='determined')
    S.cam(960, 560, 1.0)
    S.sound('wind', at=0, gain=0.8)
    S.move('NA', 960, 600, dur=1.6, at=0.2, e='out')
    S.n('América del Norte razonó así: la pieza es de Antártida. Antártida es de hielo.', at=0.4)
    S.n('Por lo tanto, la pieza estará donde haya hielo. Y él tenía muchísimo hielo cerca.')
    t = S.t
    S.pose('NA', 'dig', t)
    for i in range(8):
        S.fx('debris', at=t + i * 0.35, dur=0.8, x=1000 + (i % 2) * 40, y=780, n=6)
        S.sound('dig', at=t + i * 0.35, gain=0.6)
        S.pose('NA', 'dig' if i % 2 == 0 else 'idle', at=t + i * 0.35, dur=0.15)
    S.n('Era un razonamiento impecable.', at=t + 0.2)
    S.t = max(S.t, t + 3.0)
    S.n('Salvo por todo.')
    t = S.t
    S.prop('ice', 'iceberg', 960, 200, scale=0.8, layer=2, at=t); S.attach('ice', 'NA', 1, at=t, dx=-90, dy=-70)
    S.set('ice', 'alpha', 0, 0); S.set('ice', 'alpha', 1, at=t)
    S.pose('NA', 'hold', t); S.expr('NA', 'excited', t)
    S.sound('ding', at=t); S.fx('sparkle', at=t, dur=1.0, x=960, y=200)
    S.wait(0.4)
    S.say('NA', '¡Ajá! ¡Te encontré! ¡Lo sabía!', pose='hold')
    S.stamp('¡MISIÓN CUMPLIDA!', 960, 900, at=S.t, dur=1.6, size=80, color='#ffffff')
    S.n('Se lo llevó, por supuesto.', at=S.t + 0.3)
    S.wait(0.4)
    return S

def sc18_alianza():
    S = new('18_alianza', bg='ocean_dark', music='mystery')
    part(S, 3, '¿DÓNDE ESTÁ ANTÁRTIDA?'); S.hud('integ', 46)
    web_cracks(S)
    S.place('EU', 860, 560, 0.62, expr='thinking'); S.place('AS', 1120, 520, 0.55, expr='neutral')
    S.place('OC', 1500, 640, 0.5, expr='sleepy', hidden=True)
    S.prop('coco', 'coconut', 0, 0, scale=0.8); S.attach('coco', 'OC', 1)
    S.set('coco', 'alpha', 0, 0)
    S.cam(990, 470, 1.55)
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
    S.cam(1180, 520, 1.05, dur=0.5, at=t)
    S.sound('slurp', at=t + 0.3)
    S.wait(0.9)
    S.say('OC', 'Me encantan los esquemas.', expr='smug')
    t = S.t
    S.expr('EU', 'shocked', t); S.expr('AS', 'shocked', t)
    S.mark('EU', '!', at=t, dur=0.9); S.mark('AS', '!', at=t, dur=0.9)
    S.move('EU', dy=-60, dur=0.15, at=t, e='out'); S.move('EU', dy=60, dur=0.25, at=t + 0.15, e='in')
    S.move('AS', dy=-60, dur=0.15, at=t, e='out'); S.move('AS', dy=60, dur=0.25, at=t + 0.15, e='in')
    S.sound('boing', at=t)
    S.wait(0.8)
    S.say('OC', 'Tranquilos. No se lo diré a nadie. De momento.', expr='smug')
    S.n('A esas alturas había dos alianzas, un secreto, un sospechoso desaparecido y un continente cargando con un iceberg.')
    S.n('Y el día no había hecho más que empezar.')
    S.wait(0.3)
    S.fade_out = 0.5
    return S

# ------------------------------------------------------------------ PARTE 4
def sc19_encuentro():
    S = new('19_encuentro', bg='ocean_dark', music='mystery', fade_in=0.4)
    part(S, 4, 'LO QUE SABÍA ANTÁRTIDA'); S.hud('integ', 44)
    S.banner('PARTE 4', 'LO QUE SABÍA ANTÁRTIDA', color='#0ca678', at=0.2)
    S.prop('mech', 'mech', 960, 560, scale=0.9, layer=0, alpha=0.55)
    S.set('mech', 'lit', 6); S.set('mech', 'timer', 36000); S.set('mech', 'glyph', 1)
    S.prop('pool', 'pool', 960, 560, scale=1.0, layer=0)
    S.place('AF', 330, 480, 0.55, expr='determined'); S.place('SA', 360, 820, 0.5, expr='worried')
    S.anim('SA', 'glow', 0.7, 0.1, at=0)
    S.place('AN', 960, 560, 0.05, expr='mystery', alpha=0.0)
    S.cam(960, 560, 0.85)
    S.wait(3.0)
    S.say('SA', 'Es aquí. El punto. Se nota frío...', expr='worried')
    t = S.t
    S.sound('ice_rise', at=t); S.sound('riser', at=t, gain=0.5)
    S.anim('AN', 'scale', 0.62, 2.4, at=t, e='out'); S.anim('AN', 'alpha', 1.0, 1.4, at=t)
    S.fx('splash', at=t, dur=2.0, x=960, y=600, size=1.4)
    S.t = t + 2.4
    S.say('AF', '¡Antártida!', expr='surprised', pose='point')
    S.say('AN', 'No deberíais estar aquí.', expr='mystery')
    # llega Norteamérica con su iceberg
    t = S.t
    S.place('NA', 2400, 300, 0.55, expr='excited', arms='hold')
    S.prop('ice', 'iceberg', 0, 0, scale=0.55, layer=2); S.attach('ice', 'NA', 1, dx=-60, dy=-40)
    S.move('NA', 1500, 330, dur=1.0, at=t, e='out'); S.sound('whoosh', at=t)
    S.cam(1150, 500, 0.8, dur=1.0, at=t)
    S.t = t + 1.1
    S.say('NA', '¡Tengo la pieza!', pose='hold')
    t = S.t
    S.detach('ice', at=t)
    S.set('ice', 'x', S.get('NA', 'x', t) + 40, at=t); S.set('ice', 'y', S.get('NA', 'y', t) - 160, at=t)
    S.pmove('ice', y=S.get('NA', 'y', t) + 160, dur=0.4, at=t, e='in')
    S.fx('splash', at=t + 0.4, dur=1.0, x=S.get('NA', 'x', t) + 40, y=S.get('NA', 'y', t) + 200, size=0.8); S.sound('splash', at=t + 0.4)
    S.anim('ice', 'melt', 1.0, 2.5, at=t + 0.6, e='lin')
    S.pose('NA', 'present', t)
    S.sound('fizz', at=t + 0.6)
    S.t = t + 2.2
    S.say('AF', 'Eso es un iceberg.', expr='annoyed')
    S.say('NA', 'Es un iceberg... muy especial.', expr='guilty')
    t = S.t
    S.place('EU', -400, 300, 0.55, expr='determined'); S.place('AS', -400, 820, 0.5, expr='determined'); S.place('OC', 2400, 860, 0.5, expr='annoyed')
    S.move('EU', 560, 260, dur=1.0, at=t, e='out'); S.move('AS', 620, 900, dur=1.2, at=t, e='out'); S.move('OC', 1480, 880, dur=1.2, at=t, e='out')
    S.move('AF', 300, 520, dur=0.8, at=t); S.move('SA', 330, 760, dur=0.8, at=t)
    S.cam(960, 580, 0.72, dur=1.0, at=t)
    S.sound('whoosh', at=t); S.sound('whoosh', at=t + 0.3)
    S.t = t + 1.4
    S.n('Por primera vez en todo el día, los siete continentes estaban en el mismo sitio.')
    S.say('NA', '¡Ajá! ¡Pillado! ¡En la escena del crimen!', expr='angry', pose='pointL')
    S.say('AN', 'Estaba vigilándolo. Como llevo haciendo doscientos millones de años.', expr='mystery')
    S.cue('silence')
    S.wait(1.4)
    S.say('EU', '...¿Cuánto?', expr='shocked')
    S.wait(0.5)
    S.fade_out = 0.5
    return S

PANGEA = {'NA': (800, 400), 'EU': (1010, 380), 'AS': (1250, 390), 'SA': (850, 680), 'AF': (1010, 630), 'AN': (1030, 860), 'OC': (1220, 800)}

def sc20_pangea():
    S = new('20_pangea', bg='pangea', music='musicbox', fade_in=0.6)
    S.set('scene', 'noui', False)
    S.prop('label', 'label', 960, 120, layer=3, text='HACE 200 MILLONES DE AÑOS')
    S.prop('mech', 'mech', 1010, 620, scale=0.7, layer=0, alpha=0.0)
    S.set('mech', 'lit', 7); S.set('mech', 'timer', None)
    for w, (x, y) in PANGEA.items():
        S.place(w, x, y, 0.46, expr='angry', tremble=1.5)
    S.place('AN', *PANGEA['AN'], expr='worried')
    S.cam(1010, 620, 0.82)
    S.say('AN', 'Hace muchísimo tiempo, estábamos todos juntos. Un único continente.', bubble=False, at=0.6)
    S.say('AN', 'Pangea.', bubble=False, gap=0.4)
    S.say('SA', '¡Me estás pisando!', at=S.t, gain=0.7)
    S.say('EU', '¡Quita tu península de mi cara!', at=S.t + 0.9, gain=0.7)
    S.say('NA', '¡Yo estaba aquí primero!', at=S.t + 1.8, gain=0.7)
    S.t += 3.2
    S.say('AN', 'América del Sur y África estaban tan pegadas que terminaban las frases la una de la otra.', bubble=False)
    S.say('SA', '¡Oye, África, me pica la...', at=S.t, gain=0.7)
    S.say('AF', '...costa. Ya lo sé.', at=S.t + 1.6, gain=0.7)
    S.t += 3.2
    S.say('AN', 'Y no era bonito. Todos queríais el centro. Nadie tenía sitio.', bubble=False)
    t = S.t
    for w, (x, y) in PANGEA.items():
        if w == 'AN': continue
        S.move(w, x + (1010 - x) * 0.08, y + (620 - y) * 0.08, dur=2.0, at=t, e='in')
        S.set(w, 'tremble', 4.0, at=t)
        S.expr(w, 'furious', t)
    S.say('AN', 'Así que empujasteis. Mucho.', bubble=False)
    S.wait(0.6)
    t = S.t
    S.anim('mech', 'alpha', 0.85, 1.2, at=t)
    S.sound('hum', at=t, gain=0.7)
    S.say('AN', 'Debajo de nosotros estaba el mecanismo. El que mantiene el equilibrio de la Tierra.', bubble=False)
    S.say('AN', 'Si nos apretamos a la fuerza, lo interpreta como un peligro...', bubble=False)
    S.say('AN', '...y nos separa.', bubble=False, gap=0.3)
    t = S.t
    S.sound('crack_big', at=t); S.sound('boom', at=t + 0.2); S.shake(24, 1.6, at=t); S.flash(at=t, dur=0.3)
    S.anim('mech', 'alpha', 0.0, 1.5, at=t + 0.5)
    for w, (x, y) in PANGEA.items():
        dx, dy = x - 1010, y - 620
        L = math.hypot(dx, dy) + 1
        S.move(w, x + dx / L * 620, y + dy / L * 420, dur=2.5, at=t + 0.2, e='out')
        S.set(w, 'tremble', 0, at=t); S.expr(w, 'shocked', t)
    S.cam(1010, 620, 0.5, dur=2.5, at=t + 0.2)
    rnd = random.Random(3)
    for i in range(6):
        a = i * math.pi / 3 + 0.4
        S.crack('pg%d' % i, [(1010, 620), (1010 + math.cos(a) * 400, 620 + math.sin(a) * 300), (1010 + math.cos(a + 0.2) * 1100, 620 + math.sin(a + 0.2) * 800)], dur=1.2, at=t + 0.1, width=30)
    S.t = t + 2.8
    S.say('AN', 'Yo estaba en el centro. Fui el único que lo vio todo.', bubble=False)
    S.say('AN', 'Cuando terminó, saqué mi pieza del mecanismo y la escondí bajo el hielo.', bubble=False)
    S.say('AN', 'Sin las siete piezas, nadie podría volver a activarlo.', bubble=False)
    S.wait(0.6)
    S.fade_out = 0.6
    return S

def sc21_revelacion():
    S = new('21_revelacion', bg='ocean_dark', music='mystery', fade_in=0.5)
    part(S, 4, 'LO QUE SABÍA ANTÁRTIDA'); S.hud('integ', 44)
    S.prop('mech', 'mech', 960, 600, scale=0.9, layer=0, alpha=0.55)
    S.set('mech', 'lit', 6); S.set('mech', 'timer', 35232); S.set('mech', 'glyph', 1)
    S.prop('pool', 'pool', 960, 600, scale=1.0, layer=0)
    pos = {'EU': (560, 260), 'NA': (1400, 280), 'AS': (620, 900), 'OC': (1480, 880), 'AF': (300, 540), 'SA': (330, 780), 'AN': (960, 560)}
    for w, (x, y) in pos.items():
        S.place(w, x, y, 0.5 if w != 'AN' else 0.62, expr='surprised')
    S.set('SA', 'glow', 0.6)
    S.expr('AN', 'mystery')
    S.cam(960, 560, 0.72)
    S.say('NA', '¿Y cómo sabemos que no te lo estás inventando?', expr='angry', at=0.4, pose='pointL')
    S.say('AN', 'Mira el hueco que falta.', expr='mystery')
    t = S.t
    sx, sy = 960 + 0.9 * 250 * math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7), 600 + 0.9 * 250 * math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7)
    S.cam(sx, sy, 2.2, dur=0.8, at=t)
    S.sound('ding', at=t + 0.8, gain=0.5)
    S.wait(1.6)
    S.cam(960, 560, 0.72, dur=0.6)
    S.say('AF', 'Tiene su forma exacta. No miente.', expr='neutral')
    S.say('NA', '...Vale. Pero sigo vigilándote.', expr='annoyed')
    S.say('AF', 'Entonces... tú no has roto la Tierra.', expr='thinking')
    S.say('AN', 'Yo he intentado que no se rompiera. Durante doscientos millones de años.')
    S.say('AN', 'Sin que nadie me diera las gracias.', expr='sad')
    S.wait(0.6)
    S.say('OC', 'Gracias.', expr='neutral')
    t = S.t
    S.set('AN', 'scarf_up', False, t + 0.6); S.expr('AN', 'happy', t + 0.6)
    S.cam(960, 520, 1.6, dur=0.8, at=t)
    S.wait(1.4)
    S.say('AN', '...De nada.', gap=0.6)
    S.set('AN', 'scarf_up', True, S.t); S.expr('AN', 'mystery', S.t)
    S.cam(960, 560, 0.72, dur=0.6)
    S.say('AN', 'Pero esta mañana, alguien sacó la pieza de su escondite.', expr='determined')
    S.say('AN', 'Al tocar el agua, el mecanismo despertó y empezó a buscarla.')
    S.say('AN', 'Por eso las grietas venían hacia aquí. Por eso os arrastraba.')
    S.say('EU', '¿Y quién la sacó?', expr='thinking')
    t = S.t
    S.cue('silence', at=t)
    S.anim('SA', 'glow', 1.0, 1.5, at=t)
    S.sound('hum', at=t, gain=0.8)
    S.cam(330, 700, 1.9, dur=2.5, at=t)
    for w in ('EU', 'NA', 'AS', 'OC', 'AF', 'AN'):
        S.look(w, 'SA', t + 1.0 + random.random() * 0.8)
    S.wait(2.8)
    S.say('SA', '...¿Mi cubito?', expr='guilty')
    S.say('AN', 'Tu cubito.')
    S.say('SA', '¡Pero si me lo encontré! ¡Estaba haciendo surf, me choqué contigo, salió volando y era muy bonito!', expr='guilty', pose='shrug')
    S.wait(0.2)
    return S

def sc21b_flash():
    S = new('21b_flash', bg='pangea', music='comedy', fade_in=0.3)
    S.prop('label', 'label', 960, 120, layer=3, text='ESTA MAÑANA')
    S.place('AN', 1250, 620, 0.62, expr='sleepy'); S.place('SA', 200, 560, 0.55, expr='excited', arms='arms_up')
    S.prop('surf', 'surf', 0, 0, scale=1.5, layer=0); S.set('surf', 'attach', ('SA', 0, -30, 300))
    S.set('SA', 'crystal', False)
    S.prop('cr', 'crystal', 1180, 520, scale=0.7, layer=2, alpha=0.0)
    S.cam(900, 560, 0.85)
    S.n('Resultó que el primer gran misterio del día tenía una explicación muy sencilla.', at=0.3)
    S.move('SA', 980, 560, dur=1.6, at=0.6, e='in')
    T = 2.2
    S.sound('hit', at=T); S.shake(12, 0.4, at=T)
    S.move('SA', 820, 560, dur=0.4, at=T, e='out'); S.expr('AN', 'shocked', T); S.expr('SA', 'surprised', T)
    S.set('cr', 'alpha', 1.0, at=T)
    S.pmove('cr', x=1000, y=150, dur=0.5, at=T, e='out'); S.pmove('cr', x=830, y=330, dur=0.5, at=T + 0.5, e='in')
    S.set('cr', 'alpha', 0.0, at=T + 1.0); S.set('SA', 'crystal', True, at=T + 1.0)
    S.sound('ding', at=T + 1.0); S.fx('sparkle', at=T + 1.0, dur=0.8, x=830, y=330)
    S.expr('SA', 'excited', T + 1.1)
    S.t = max(S.t, T + 1.3)
    S.n('América del Sur había encontrado algo brillante. Y se lo había quedado.')
    S.wait(0.4)
    return S

def sc21c_reinicio():
    S = new('21c_reinicio', bg='ocean_dark', music='tension', fade_in=0.3)
    part(S, 4, 'LO QUE SABÍA ANTÁRTIDA'); S.hud('integ', 44)
    S.prop('mech', 'mech', 960, 600, scale=0.9, layer=0, alpha=0.55)
    S.set('mech', 'lit', 6); S.set('mech', 'timer', 35232); S.set('mech', 'glyph', 1)
    S.prop('pool', 'pool', 960, 600, scale=1.0, layer=0)
    pos = {'EU': (560, 260), 'NA': (1400, 280), 'AS': (620, 900), 'OC': (1480, 880), 'AF': (300, 540), 'SA': (330, 780), 'AN': (960, 560)}
    for w, (x, y) in pos.items():
        S.place(w, x, y, 0.5 if w != 'AN' else 0.62, expr='worried')
    S.set('SA', 'glow', 0.8); S.expr('SA', 'guilty')
    S.cam(960, 560, 0.72)
    S.say('NA', '¡Entonces la culpable es ella!', expr='angry', pose='pointL', at=0.3)
    S.say('SA', '¡Fue sin querer!', expr='guilty', pose='panic')
    S.say('AN', 'No. Sacar la pieza no fue lo peor.', expr='determined')
    S.say('AN', 'Lo peor fue lo que hicisteis después.', gap=0.5)
    t = S.t
    for i, w in enumerate(('EU', 'NA', 'AS')):
        x, y = pos[w]
        S.cam(x, y, 2.2, at=t + i * 0.7)
        S.expr(w, 'guilty', t + i * 0.7)
        S.sound('hit_soft', at=t + i * 0.7, gain=0.5)
    S.cam(960, 560, 0.85, at=t + 2.1)
    S.t = t + 2.2
    S.say('AN', 'Al juntaros a la fuerza, con esa máquina, el mecanismo ha hecho lo mismo que en Pangea.')
    S.say('AN', 'Ha empezado el reinicio.')
    S.say('AS', '¿Y los símbolos que cuentan hacia atrás?', expr='worried')
    S.say('AN', 'Son horas.')
    t = S.t
    S.set('mech', 'glyph', 0, at=t); S.sound('ding', at=t, gain=0.6)
    S.cam(960, 600, 1.9, dur=0.6, at=t)
    S.say('AN', 'Cuando lleguen a cero, cada continente quedará aislado. Sin vecinos. Sin puentes.')
    S.say('AN', 'Solo. Para siempre.', gap=0.6)
    t = S.t
    S.cam(960, 560, 0.72, dur=0.8, at=t)
    S.set('hud', 'integ', None, at=t)
    S.hud('timer', 35232 - 0, at=t)
    S.hud('timer', 35232 - 25, at=t + 25, dur=25)
    S.sound('clock', at=t, gain=0.6)
    S.n('Habían pasado catorce horas desde el choque. Les quedaban menos de diez.')
    S.say('SA', '¡Vale! ¡Pues la pongo en su sitio y ya está!', expr='determined', pose='arms_up')
    t = S.t
    S.move('SA', 760, 680, dur=0.6, at=t, e='in')
    S.say('AN', '¡No! ¡Así no!', at=t + 0.2, expr='scared', pose='arms_up')
    T = t + 0.7
    S.fx('shock', at=T, dur=0.8, x=960, y=600, size=1.0, color=(0.5, 0.9, 1)); S.sound('zap', at=T); S.shake(16, 0.6, at=T)
    S.move('SA', 380, 800, dur=0.5, at=T, e='out', rot=-30); S.anim('SA', 'rot', 0, 0.5, at=T + 0.6)
    S.expr('SA', 'shocked', T)
    S.set('SA', 'crystal', False, at=T)
    S.prop('cr', 'crystal', 760, 560, scale=0.7, layer=2, at=T)
    S.set('cr', 'alpha', 0.0, at=0); S.set('cr', 'alpha', 1.0, at=T)
    S.pmove('cr', x=900, y=300, dur=0.45, at=T, e='out'); S.pmove('cr', x=960, y=640, dur=0.5, at=T + 0.45, e='in')
    S.pmove('cr', dur=1.4, at=T + 0.95, scale=0.05, alpha=0.0, e='in')
    S.fx('splash', at=T + 0.95, dur=1.0, x=960, y=640, size=0.7); S.sound('splash', at=T + 0.95); S.sound('sink', at=T + 1.1)
    for w in pos:
        if w != 'SA': S.expr(w, 'shocked', T + 0.95)
    S.cam(960, 620, 1.6, dur=1.2, at=T + 0.9)
    S.t = T + 2.8
    S.cue('silence', at=T + 0.9)
    S.say('NA', '...Genial.', expr='annoyed')
    S.cam(960, 560, 0.72, dur=0.6)
    S.say('AN', 'Mientras el reinicio esté en marcha, la pieza no encaja. Hay que detenerlo primero.', expr='worried')
    S.say('AN', 'Y ahora, además, hay que sacarla del fondo de la grieta.')
    S.wait(0.4)
    return S

def sc21e_tengoplan():
    S = new('21e_tengoplan', bg='ocean_dark', music='comedy', fade_in=0.0)
    part(S, 4, 'LO QUE SABÍA ANTÁRTIDA')
    S.hud('timer', 35000); S.hud('timer', 34970, at=30, dur=30)
    S.prop('mech', 'mech', 960, 600, scale=0.9, layer=0, alpha=0.55)
    S.set('mech', 'lit', 6); S.set('mech', 'timer', 35000); S.set('mech', 'glyph', 0)
    S.prop('pool', 'pool', 960, 600, scale=1.0, layer=0)
    pos = {'EU': (560, 260), 'NA': (1400, 280), 'AS': (620, 900), 'OC': (1480, 880), 'AF': (300, 540), 'SA': (330, 780), 'AN': (960, 560)}
    for w, (x, y) in pos.items():
        S.place(w, x, y, 0.5 if w != 'AN' else 0.62, expr='worried')
    S.cam(560, 300, 1.4)
    S.wait(0.3)
    S.say('EU', 'Vale. Tengo un plan.', expr='determined', look=(0.5, 0.6))
    S.say('SA', '¿Como el último?', expr='annoyed')
    S.say('EU', 'Este es diferente.', expr='proud')
    S.say('OC', 'Eso también lo dijiste la última vez.', expr='annoyed')
    t = S.t + 0.2
    S.sound('crack', at=t); S.shake(10, 0.4, at=t)
    cr = [(-60, -80), (-30, -20), (-50, 30), (-10, 90), (-30, 150)]
    S.set('EU', 'cracks', [], at=0)
    for k in range(1, 6):
        S.set('EU', 'cracks', [(cr, k / 5)], at=t + k * 0.06)
    S.expr('EU', 'shocked', t); S.look('EU', (0, 1), t)
    S.mark('EU', '!', at=t, dur=0.9)
    S.t = t + 1.4
    S.say('EU', '...Este es MUY diferente.', expr='worried', look=(0, 0))
    S.wait(0.5)
    return S

SCENES_B = [sc13_culpa, sc14_desaparicion, sc15_buzotron, sc15b_abismo, sc16_viaje, sc17_artico, sc17b_hielo, sc18_alianza,
            sc19_encuentro, sc20_pangea, sc21_revelacion, sc21b_flash, sc21c_reinicio, sc21e_tengoplan]
