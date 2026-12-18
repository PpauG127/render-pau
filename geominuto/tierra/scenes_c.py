# -*- coding: utf-8 -*-
"""Parte 5 (La misión), Parte 6 (El último obstáculo) y Parte 7 (El nuevo mapa)."""
import math, random
from common import *

POS = {'EU': (560, 250), 'NA': (1400, 270), 'AS': (720, 1010), 'OC': (1480, 880), 'AF': (290, 560), 'SA': (330, 800), 'AN': (960, 560)}

def mech_surface(S, timer, lit=6, alpha=0.55, glyph=0, spin=1.0):
    S.prop('mech', 'mech', 960, 600, scale=0.9, layer=0, alpha=alpha)
    S.set('mech', 'lit', lit); S.set('mech', 'timer', timer); S.set('mech', 'glyph', glyph); S.set('mech', 'spin', spin)
    S.prop('pool', 'pool', 960, 600, scale=1.0, layer=0)

def run_timer(S, start, at=0, dur=120):
    S.hud('timer', start, at=at)
    S.hud('timer', max(0, start - dur), at=at + dur, dur=dur)

def sc22_plan():
    S = new('22_plan', bg='ocean_dark', music='plan')
    part(S, 5, 'LA MISIÓN')
    S.banner('PARTE 5', 'LA MISIÓN', color='#f08c00', at=0.2)
    run_timer(S, 34500, 0, 200)
    roles = [('ASIA', 'construye la red', '#EF4B4B'), ('ÁFRICA', 'sujeta el mecanismo', '#F5A524'),
             ('ANTÁRTIDA', 'recupera la pieza', '#a9cde6'), ('AM. DEL SUR', 'vigila la superficie', '#4CBF4F'),
             ('OCEANÍA', 'controla el tiempo', '#1FC8C1'), ('AM. DEL NORTE', 'NO HACE NADA', '#8B5CF6')]
    items = []
    for i, (n, r, c) in enumerate(roles):
        y = -95 + i * 46
        items.append(('blob', (-260, y - 10, 14, c)))
        items.append(('text', (-236, y, n + ': ' + r, 26), '#1f2a44' if i < 5 else '#e0333c'))
    S.prop('board', 'board', 1150, 470, scale=1.0, layer=0, title='PLAN DE EUROPA (V2)', items=items, w=660, h=420)
    S.set('board', 'prog', 0.0)
    S.place('EU', 560, 560, 0.72, expr='determined')
    S.cam(900, 500, 0.95)
    S.wait(2.9)
    S.n('Quedaban nueve horas y media para el fin del mundo tal y como lo conocían.')
    S.say('EU', 'Esta vez no voy a hacerlo yo solo.', expr='neutral', look=(1, 0.2))
    S.say('EU', 'Necesito que cada uno haga lo que mejor sabe hacer.', expr='determined', pose='present')
    for k in ('AS', 'AF', 'AN', 'SA', 'OC', 'NA'): pass
    S.place('AS', -300, 300, 0.5, expr='determined')
    t = S.t
    S.move('AS', 250, 320, dur=0.8, at=t, e='out')
    S.cam(700, 470, 0.85, dur=0.6, at=t)
    S.anim('board', 'prog', 2 / 12, 0.6, at=t + 0.5, e='lin'); S.sound('marker', at=t + 0.5, gain=0.6)
    S.wait(0.6)
    S.say('EU', 'Asia: necesitamos algo que sujete el mecanismo sin forzarlo.', look='AS')
    S.say('AS', 'Un imán no. Una red. Que sujete sin apretar.', expr='thinking', pose='think')
    S.say('AS', 'Y esta vez, con botón de apagado.', expr='guilty')
    S.place('AF', -300, 850, 0.55, expr='determined')
    t = S.t
    S.move('AF', 260, 820, dur=0.8, at=t, e='out')
    S.anim('board', 'prog', 4 / 12, 0.6, at=t + 0.3, e='lin'); S.sound('marker', at=t + 0.3, gain=0.6)
    S.wait(0.5)
    S.say('EU', 'África: alguien tiene que bajar al centro del mecanismo y sujetarlo mientras la red se activa.', look='AF')
    S.say('EU', 'Es la parte más peligrosa.', expr='worried')
    S.say('AF', 'Yo ya tengo una grieta enorme en el este. Sé cómo hay que tratar a una grieta.', expr='smug', pose='hips')
    S.place('AN', 1950, 950, 0.5, expr='mystery')
    t = S.t
    S.cam(1100, 620, 0.7, dur=0.6, at=t)
    S.move('AN', 1600, 920, dur=1.0, at=t, e='out')
    S.anim('board', 'prog', 6 / 12, 0.6, at=t + 0.3, e='lin'); S.sound('marker', at=t + 0.3, gain=0.6)
    S.wait(0.6)
    S.say('EU', 'Antártida: la pieza está en el fondo de la grieta. Allí abajo hace un frío imposible.', look='AN')
    S.say('AN', 'Para mí, eso es primavera.', expr='smug')
    S.place('SA', -300, 620, 0.5, expr='excited')
    t = S.t
    S.move('SA', 120, 600, dur=0.6, at=t, e='out')
    S.say('SA', '¿Y yo? ¿Y yo?', at=t + 0.4, pose='wave')
    S.say('EU', 'Tú... no toques nada.', expr='smug', look='SA')
    S.say('SA', '¡Oye!', expr='angry')
    S.say('EU', 'Es broma. Tú vigilas la superficie. Si algo se suelta, lo atas.', expr='happy')
    S.anim('board', 'prog', 8 / 12, 0.6, e='lin'); S.sound('marker', gain=0.6)
    S.say('SA', '¡Atar se me da genial!', expr='excited', pose='arms_up')
    S.place('OC', 1950, 600, 0.48, expr='sleepy')
    t = S.t
    S.move('OC', 1700, 620, dur=0.8, at=t, e='out')
    S.say('OC', 'Yo me quedo aquí mirando.', at=t + 0.3)
    S.say('EU', 'Tú controlas el tiempo.', look='OC')
    S.anim('board', 'prog', 10 / 12, 0.6, e='lin'); S.sound('marker', gain=0.6)
    S.say('OC', 'Mi especialidad.', expr='smug')
    S.place('NA', 1300, -400, 0.5, expr='excited')
    t = S.t
    S.move('NA', 1450, 220, dur=0.6, at=t, e='out'); S.sound('whoosh', at=t)
    S.say('EU', 'Y tú, América del Norte...', at=t + 0.5, look='NA')
    S.say('NA', '¿Dirijo yo la operación?', expr='excited', pose='arms_up')
    S.say('EU', 'No. Tú no haces nada.', expr='neutral')
    S.anim('board', 'prog', 1.0, 0.6, e='lin'); S.sound('marker', gain=0.6)
    S.say('NA', '¿Perdona?', expr='shocked')
    S.say('EU', 'Cuando la red se active, todos tenemos que quedarnos quietos. Sin empujar. Sin tirar. Sin ganar.', expr='determined')
    S.cam(1450, 230, 2.0, dur=0.6)
    S.wait(1.6)
    S.say('NA', '...Eso es lo más difícil que me han pedido nunca.', expr='sad')
    S.cam(960, 540, 0.68, dur=0.8)
    S.n('Era un plan con siete partes. Y, por primera vez en todo el día, cada parte la hacía alguien distinto.')
    S.wait(0.4)
    return S

def sc23_preparativos():
    S = new('23_preparativos', bg='ocean_dark', music='build')
    part(S, 5, 'LA MISIÓN')
    S.hud('timer', 34200); S.hud('timer', 600 + 120, at=34, dur=30)
    mech_surface(S, 34200)
    S.anim('mech', 'timer', 720, 34, at=0, e='lin')
    S.place('AS', 1450, 650, 0.55, expr='determined', arms='dig')
    S.place('NA', 520, 420, 0.55, expr='worried', tremble=2.0)
    S.place('AF', 380, 820, 0.5, expr='thinking', arms='think')
    S.place('AN', 1250, 950, 0.5, expr='mystery')
    S.prop('net', 'net', 960, 600, scale=0.9, layer=0, r=520); S.set('net', 'prog', 0.0); S.anim('net', 'prog', 0.85, 30, at=0.5, e='lin')
    S.cam(960, 560, 0.78)
    for i in range(60):
        S.fx('sparkle', at=0.4 + i * 0.45, dur=0.5, x=1350 + (i % 4) * 30, y=600 + (i % 3) * 30)
        if i % 2 == 0: S.sound('weld', at=0.4 + i * 0.45, gain=0.4)
        S.pose('AS', 'dig' if i % 2 else 'holdR', at=0.4 + i * 0.45, dur=0.15)
    S.say('AS', 'Red, versión uno.', at=0.5, expr='proud', pose='present')
    t = S.t
    S.prop('proto', 'machine', 1650, 420, scale=0.45, layer=1, at=t); S.set('proto', 'alpha', 0, 0); S.set('proto', 'alpha', 1, at=t)
    S.set('proto', 'power', 100, 0)
    S.sound('machine_loud', at=t + 0.3, gain=0.6)
    S.move('NA', 900, 480, dur=0.6, at=t + 0.4, e='in'); S.expr('NA', 'scared', t + 0.4)
    S.say('EU', '¡Eso es un imán!', at=t + 0.6, expr='furious')
    S.t = t + 2.2
    S.say('AS', '¡Perdón! ¡La costumbre!', expr='guilty')
    t = S.t
    S.set('proto', 'alpha', 0, at=t); S.move('NA', 520, 420, dur=0.6, at=t)
    S.say('AS', 'Versión dos.', at=t + 0.3, expr='determined')
    T = S.t + 0.4
    S.sound('boom', at=T); S.flash(at=T, dur=0.2); S.shake(14, 0.6, at=T)
    S.fx('dust', at=T, dur=1.0, x=1450, y=600, size=1.0)
    S.expr('AS', 'dizzy', T); S.fx('stars', at=T, dur=2.0, who='AS')
    S.t = T + 1.3
    S.say('AS', 'Versión tres. Con botón de apagado.', expr='determined')
    S.n('Asia trabajó seis horas sin parar.')
    S.n('África estudió cada símbolo del mecanismo. Antártida calculó la profundidad de la grieta.')
    S.n('Y América del Norte practicó, durante seis horas seguidas, no hacer nada.')
    t = S.t
    S.cam(520, 400, 1.9, dur=0.6, at=t)
    S.fx('sweatfly', at=t + 0.6, dur=0.8, who='NA')
    S.say('NA', 'No dirijo. No dirijo. No dirijo.', at=t + 0.6, expr='worried')
    S.say('NA', 'Me encantaría dirigir... pero no dirijo.', expr='sad')
    S.cam(960, 560, 0.78, dur=0.6)
    S.wait(0.8)
    return S

def sc24_red():
    S = new('24_red', bg='ocean_dark', music='action')
    part(S, 5, 'LA MISIÓN')
    run_timer(S, 718, 0, 300)
    mech_surface(S, 718, spin=2.5)
    S.anim('mech', 'timer', 718 - 300, 300, at=0, e='lin')
    S.prop('net', 'net', 960, 600, scale=0.9, layer=0, r=520); S.set('net', 'prog', 0.85)
    for w, (x, y) in POS.items():
        if w in ('AF', 'AN'): continue
        S.place(w, x, y, 0.5, expr='determined')
    S.place('SA', 330, 800, 0.5, expr='determined')
    S.place('AF', 820, 700, 0.42, expr='determined'); S.place('AN', 1100, 760, 0.45, expr='determined')
    S.prop('remote2', 'remote', 0, 0); S.attach('remote2', 'AS', 1)
    S.cam(960, 560, 0.72)
    S.wait(0.3)
    S.say('EU', 'Antes de empezar... ¿alguien quiere decir algo?', expr='neutral')
    S.say('SA', '¡Que vamos a hacerlo genial!', expr='excited', pose='arms_up')
    S.say('OC', 'Que si esto sale mal, quiero que conste que yo estaba tumbada.', expr='sleepy')
    S.say('AS', 'Que esta vez he leído las instrucciones. Las he escrito yo, pero las he leído.', expr='proud')
    S.say('NA', 'Que... no voy a hacer nada. Y que lo voy a hacer muy bien.', expr='determined')
    S.say('AF', 'Yo bajo primero. Antártida, detrás de mí.', expr='determined')
    S.say('AN', 'Como en los viejos tiempos.', expr='smug')
    S.say('EU', 'Posiciones. Asia, cuando quieras.', expr='determined')
    S.say('AS', 'Red, activación en tres... dos... uno...', expr='determined', pose='holdR')
    t = S.t
    S.anim('net', 'prog', 1.0, 0.8, at=t); S.sound('power_up', at=t); S.flash(at=t, dur=0.25, color=(1, 0.9, 0.5))
    nodes = {}
    for w in ('EU', 'NA', 'AS', 'OC', 'SA'):
        x, y = POS[w]
        a = math.atan2(y - 600, x - 960)
        nodes[w] = (960 + math.cos(a) * 470, 600 + math.sin(a) * 470)
        S.rope('n' + w, (w, 1 if x < 960 else -1), nodes[w], at=t + 0.2, sag=10, color='#ffd43b')
    S.t = t + 1.2
    S.say('AS', '¡Red activada!', expr='excited', pose='arms_up')
    t = S.t
    S.move('AF', 960, 640, dur=0.8, at=t, e='in', scale=0.05); S.move('AN', 960, 640, dur=0.8, at=t + 0.6, e='in', scale=0.05)
    S.fx('splash', at=t + 0.8, dur=1.0, x=960, y=660, size=0.9); S.fx('splash', at=t + 1.4, dur=1.0, x=960, y=660, size=0.9)
    S.sound('splash', at=t + 0.8); S.sound('splash', at=t + 1.4)
    S.hide('AF', t + 0.85); S.hide('AN', t + 1.45)
    S.t = t + 1.8
    S.n('En la superficie, todo iba según el plan. Ahora le tocaba a África.')
    S.wait(0.2)
    return S

def sc24b_africa():
    S = new('24b_africa', bg='abyss', music='action', fade_in=0.2)
    part(S, 5, 'LA MISIÓN')
    run_timer(S, 690, 0, 300)
    S.set('scene', 'seabed', 1500); S.set('scene', 'riftglow', 0.6)
    S.prop('mech', 'mech', 960, 820, scale=1.15, layer=0)
    S.set('mech', 'lit', 6); S.set('mech', 'timer', 690); S.anim('mech', 'timer', 390, 300, at=0, e='lin'); S.set('mech', 'glyph', 0)
    S.set('mech', 'spin', 6.0)
    S.place('AF', 960, -300, 0.42, expr='determined', arms='swim')
    S.prop('bub', 'bubbles', 960, -360, layer=2, n=10)
    S.cam(960, 560, 0.8)
    S.move('AF', 960, 430, dur=2.4, at=0.2, e='out'); S.pmove('bub', y=370, dur=2.4, at=0.2, e='out')
    S.sound('dive', at=0.2); S.sound('hum', at=0.5, gain=0.8)
    S.t = 2.6
    S.say('AF', 'Muy bien, mecanismo. Tú y yo. Con calma.', expr='determined')
    t = S.t
    S.pose('AF', 'grab', t); S.set('AF', 'tremble', 5.0, at=t)
    S.move('AF', 960, 640, dur=0.6, at=t, e='out')
    S.sound('grind', at=t)
    S.shake(10, 2.0, at=t)
    S.say('AF', '¡Lo tengo!', at=t + 0.6, expr='happy')
    T = t + 1.8
    S.fx('shock', at=T, dur=0.7, x=960, y=820, size=0.8, color=(0.5, 0.9, 1)); S.sound('zap', at=T)
    S.move('AF', 820, 560, dur=0.4, at=T, e='out', rot=-25); S.expr('AF', 'scared', T)
    S.say('AF', '¡No lo tengo!', at=T + 0.2)
    # roca que cae
    S.prop('rock', 'rock', 820, -200, scale=1.4, layer=2, at=T + 0.8)
    S.set('rock', 'alpha', 0, 0); S.set('rock', 'alpha', 1, at=T + 0.8)
    S.pmove('rock', y=1300, dur=1.4, at=T + 0.8, e='in', rot=200)
    S.sound('rumble', at=T + 0.8, gain=0.7)
    S.move('AF', 980, 650, dur=0.35, at=T + 1.3, e='out', rot=0)
    S.say('AF', '¡Ojo!', at=T + 1.2, expr='shocked')
    S.anim('mech', 'spin', 2.0, 1.5, at=T + 2.4)
    S.pose('AF', 'grab', T + 2.0); S.set('AF', 'tremble', 3.0, at=T + 2.0)
    S.t = T + 2.4
    S.say('AF', '¡Ahora sí lo tengo!', expr='determined')
    S.say('AF', 'Antártida, ¡te toca!', expr='determined')
    S.wait(0.3)
    return S

def sc24c_antartida():
    S = new('24c_antartida', bg='abyss', music='tension', fade_in=0.2)
    part(S, 5, 'LA MISIÓN')
    run_timer(S, 660, 0, 300)
    S.set('scene', 'seabed', 700); S.set('scene', 'riftglow', 1.0)
    S.set('scene', 'tint', (0.0, 0.02, 0.06, 0.35))
    S.place('AN', 960, -300, 0.45, expr='determined')
    S.prop('cr', 'crystal', 960, 1500, scale=0.8, layer=0)
    S.cam(960, 560, 0.9)
    S.move('AN', 960, 600, dur=3.0, at=0.2, e='io')
    S.cam(960, 1100, 0.9, dur=4.0, at=1.0)
    S.move('AN', 960, 1250, dur=3.0, at=3.2, e='io')
    for i in range(8): S.sound('heartbeat', at=0.5 + i * 1.1, gain=0.7)
    S.say('AN', 'Cuatro mil metros...', at=1.5)
    S.say('AN', 'Nunca había bajado tan hondo.', at=4.0, expr='worried')
    S.t = 6.5
    S.cam(960, 1420, 1.6, dur=1.0)
    S.anim('cr', 'glow', 1.0, 1.0, at=S.t)
    S.sound('ding', at=S.t + 0.5, gain=0.7)
    S.say('AN', 'Ahí estás.', expr='happy')
    S.pose('AN', 'grab')
    S.say('AN', 'Vamos... vuelve a casa.', expr='determined')
    t = S.t
    S.prop('rock2', 'rock', 1300, 900, scale=1.8, layer=2, at=t); S.set('rock2', 'alpha', 0, 0); S.set('rock2', 'alpha', 1, at=t)
    S.pmove('rock2', x=1000, y=1700, dur=1.2, at=t, e='in', rot=-160)
    S.sound('rumble', at=t, gain=0.8); S.expr('AN', 'scared', t + 0.3)
    S.move('AN', 820, 1400, dur=0.35, at=t + 0.4, e='out')
    S.say('AN', '¡Uy!', at=t + 0.5)
    S.move('AN', 960, 1250, dur=0.5, at=t + 1.6)
    S.t = t + 2.2
    S.say('AN', 'Doscientos millones de años sin hacer ejercicio. Se nota.', expr='tired')
    S.pose('AN', 'grab')
    t = S.t
    S.set('AN', 'tremble', 4.0, at=t); S.sound('grind', at=t); S.shake(8, 1.2, at=t)
    S.attach('cr', 'AN', 1, at=t + 1.2)
    S.set('AN', 'tremble', 0, at=t + 1.2); S.sound('pop', at=t + 1.2)
    S.fx('sparkle', at=t + 1.2, dur=1.0, x=1000, y=1450)
    S.move('AN', 960, -400, dur=2.8, at=t + 1.6, e='in')
    S.cam(960, 400, 0.9, dur=2.8, at=t + 1.6, e='in')
    S.sound('whoosh', at=t + 2.0)
    S.t = t + 4.5
    return S

def sc25_fallo():
    S = new('25_fallo', bg='ocean_dark', music='chase')
    part(S, 5, 'LA MISIÓN')
    run_timer(S, 610, 0, 300)
    mech_surface(S, 610, spin=2.0)
    S.anim('mech', 'timer', 310, 300, at=0, e='lin')
    S.prop('net', 'net', 960, 600, scale=0.9, layer=0, r=520); S.set('net', 'prog', 1.0)
    for w, (x, y) in POS.items():
        if w in ('AF', 'AN'): continue
        S.place(w, x, y, 0.5, expr='determined')
    nodes = {}
    for w in ('EU', 'NA', 'AS', 'OC', 'SA'):
        x, y = POS[w]
        a = math.atan2(y - 600, x - 960)
        nodes[w] = (960 + math.cos(a) * 470, 600 + math.sin(a) * 470)
        S.rope('n' + w, (w, 1 if x < 960 else -1), nodes[w], at=0, sag=10, color='#ffd43b')
    S.cam(960, 560, 0.72)
    S.wait(0.8)
    T = S.t
    S.sound('snap', at=T); S.end_rope('nSA', at=T); S.shake(14, 0.5, at=T)
    S.expr('SA', 'shocked', T); S.mark('SA', '!', at=T, dur=0.8)
    S.anim('net', 'rot', 14, 1.5, at=T)
    S.move('SA', 520, 650, dur=2.5, at=T + 0.3, e='in', rot=40)
    S.sound('alarm', at=T + 0.3, gain=0.5)
    for w in ('EU', 'NA', 'AS', 'OC'): S.expr(w, 'scared', T + 0.2)
    S.t = T + 0.6
    S.say('EU', '¡Se ha soltado un cable! ¡Esto no estaba en el plan!', pose='panic')
    S.say('SA', '¡Me arrastra el remolino!', expr='scared', pose='panic')
    t = S.t
    S.cam(520, 620, 1.4, dur=0.6, at=t)
    S.expr('SA', 'determined', t + 0.4)
    S.wait(0.8)
    S.say('SA', 'Un momento... ¿remolino? ¿Olas? ¿Corriente?', expr='thinking')
    S.say('SA', '¡Esto lo sé hacer!', expr='excited', pose='arms_up')
    t = S.t
    S.prop('surf', 'surf', 0, 0, scale=1.5, layer=0, at=t); S.set('surf', 'alpha', 0, 0); S.set('surf', 'alpha', 1, at=t)
    S.set('surf', 'attach', ('SA', 0, -30, 300), at=t)
    S.sound('pop', at=t); S.anim('SA', 'rot', 0, 0.3, at=t)
    S.cam(960, 600, 0.72, dur=0.6, at=t)
    S.say('SA', '¡Hora de navegar de lado!', at=t + 0.3, pose='wave')
    t2 = t + 2.0
    # vuelta completa alrededor del mecanismo surfeando
    R = 380
    a0 = math.atan2(650 - 600, 520 - 960)
    steps = 16
    for i in range(1, steps + 1):
        a = a0 + i * 2 * math.pi / steps * 0.95
        S.move('SA', 960 + math.cos(a) * R, 600 + math.sin(a) * R * 0.8, dur=0.22, at=t2 + (i - 1) * 0.22, e='lin')
        S.fx('splash', at=t2 + (i - 1) * 0.22, dur=0.6, x=960 + math.cos(a) * R, y=660 + math.sin(a) * R * 0.8, size=0.4)
    S.sound('whoosh', at=t2); S.sound('whoosh', at=t2 + 1.4); S.sound('splash', at=t2 + 0.8)
    S.say('SA', '¡Yujuuu!', at=t2 + 0.6, expr='excited')
    t3 = t2 + steps * 0.22
    S.move('SA', 330, 800, dur=0.5, at=t3, e='out', rot=0)
    S.rope('nSA2', ('SA', 1), nodes['SA'], at=t3 + 0.5, sag=10, color='#ffd43b')
    S.anim('net', 'rot', 0, 1.0, at=t3 + 0.5)
    S.sound('knot', at=t3 + 0.5); S.fx('sparkle', at=t3 + 0.5, dur=0.8, x=nodes['SA'][0], y=nodes['SA'][1])
    S.t = t3 + 1.0
    S.say('SA', '¡Atado! ¡Os dije que navegar de lado servía para algo!', expr='proud', pose='arms_up')
    for w in ('EU', 'AS', 'OC'): S.expr(w, 'happy')
    S.say('EU', '¡Increíble! ¡Nadie se mueva!', expr='happy')
    t = S.t
    S.cam(1400, 300, 1.8, dur=0.5, at=t)
    S.set('NA', 'tremble', 3.0, at=t); S.expr('NA', 'worried', t)
    S.say('NA', '¡No me muevo! ¡Estoy quietísimo! ¡Nunca he estado tan quieto!', at=t + 0.5)
    S.cam(960, 560, 0.72, dur=0.6)
    S.wait(0.3)
    return S

def sc26_oceania():
    S = new('26_oceania', bg='ocean_dark', music='tension')
    part(S, 5, 'LA MISIÓN')
    run_timer(S, 540, 0, 400)
    mech_surface(S, 540, spin=2.0)
    S.anim('mech', 'timer', 140, 400, at=0, e='lin')
    S.prop('net', 'net', 960, 600, scale=0.9, layer=0, r=520); S.set('net', 'prog', 1.0)
    for w, (x, y) in POS.items():
        if w in ('AF', 'AN'): continue
        S.place(w, x, y, 0.5, expr='worried')
    S.place('AF', 820, 700, 0.42, expr='tired', tremble=2.0, arms='grab')
    S.place('AN', 960, 1400, 0.55, expr='determined', arms='holdR')
    S.prop('cr', 'crystal', 0, 0, scale=0.8, layer=2); S.attach('cr', 'AN', 1); S.set('cr', 'glow', 1.0)
    nodes = {}
    for w in ('EU', 'NA', 'AS', 'OC', 'SA'):
        x, y = POS[w]
        a = math.atan2(y - 600, x - 960)
        nodes[w] = (960 + math.cos(a) * 470, 600 + math.sin(a) * 470)
        S.rope('n' + w, (w, 1 if x < 960 else -1), nodes[w], at=0, sag=10, color='#ffd43b')
    S.cam(960, 600, 0.72)
    S.move('AN', 960, 760, dur=1.4, at=0.2, e='out'); S.fx('splash', at=0.6, dur=1.0, x=960, y=800, size=1.0); S.sound('splash_big', at=0.6)
    S.t = 1.6
    for w in ('EU', 'NA', 'AS', 'OC', 'SA'): S.expr(w, 'excited')
    S.say('SA', '¡La tiene!', expr='excited', pose='arms_up')
    S.say('AN', 'Colocando la pieza.', expr='determined')
    t = S.t
    sx, sy = 960 + 0.9 * 250 * math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7), 600 + 0.9 * 250 * math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7)
    S.move('AN', sx + 60, sy + 120, dur=0.8, at=t)
    T = t + 1.0
    S.fx('shock', at=T, dur=0.7, x=sx, y=sy, size=0.6, color=(0.5, 0.9, 1)); S.sound('zap', at=T); S.shake(12, 0.5, at=T)
    S.move('AN', dx=60, dy=80, dur=0.3, at=T, e='out'); S.expr('AN', 'shocked', T)
    S.t = T + 0.6
    S.say('AN', '¡No encaja! ¡El reinicio no se detiene!', expr='scared')
    S.say('EU', '¡Pero si lo hemos hecho todo según el plan!', expr='scared', pose='panic')
    S.wait(0.4)
    S.say('OC', 'Ese es el problema.', expr='thinking')
    t = S.t
    for w in ('EU', 'NA', 'AS', 'SA', 'AN'): S.look(w, 'OC', t)
    S.cam(1480, 860, 1.6, dur=0.6, at=t)
    S.cue('reveal', at=t)
    S.wait(0.8)
    S.say('OC', 'El plan es volver a ponernos donde estábamos.', expr='neutral')
    S.say('OC', 'Pero el mecanismo no quiere que estemos donde estábamos.', expr='thinking')
    S.say('OC', 'Quiere que estemos bien.', expr='happy')
    S.cam(960, 600, 0.72, dur=0.6)
    S.say('EU', '¿Y eso qué significa?', expr='thinking')
    S.say('OC', 'Que dejemos de intentar volver al mapa de antes. Que cada uno busque un sitio donde esté a gusto.', expr='neutral')
    S.say('OC', 'Cerca... pero no encima.', expr='smug')
    S.n('Oceanía, que había pasado el día entero intentando no participar, acababa de tener la mejor idea del día.')
    S.say('AS', 'Aflojo la red.', expr='determined')
    t = S.t
    S.cue('calm', at=t)
    newpos = {'EU': (600, 210), 'NA': (1330, 220), 'AS': (1560, 560), 'OC': (1330, 960), 'SA': (590, 980)}
    for w, (x, y) in newpos.items():
        S.move(w, x, y, dur=3.5, at=t + 0.3, e='io')
        S.expr(w, 'happy', t + 1.0)
        S.end_rope('n' + w, at=t + 0.2)
    S.anim('net', 'alpha', 0.35, 2.0, at=t)
    S.anim('mech', 'spin', 0.6, 3.0, at=t); S.anim('mech', 'glow', 1.4, 3.0, at=t)
    S.sound('harmony', at=t + 0.5)
    S.t = t + 4.0
    S.say('AN', 'Se está calmando... Ahora sí.', expr='happy')
    t = S.t
    S.move('AN', sx + 40, sy + 70, dur=0.8, at=t)
    T = t + 1.0
    S.detach('cr', at=T); S.set('cr', 'x', sx, at=T); S.set('cr', 'y', sy, at=T); S.anim('cr', 'scale', 0.4, 0.3, at=T)
    S.set('cr', 'alpha', 0.0, at=T + 0.35)
    S.set('mech', 'lit', 7, at=T + 0.3)
    S.sound('click', at=T + 0.3); S.sound('chime', at=T + 0.4); S.flash(at=T + 0.3, dur=0.4, color=(0.6, 0.9, 1))
    S.fx('shock', at=T + 0.3, dur=1.2, x=960, y=600, size=1.2, color=(0.6, 0.95, 1))
    S.hud('timer', 140 - (T + 0.3) * 1.0, at=T + 0.3)   # se detiene
    S.set('mech', 'timer', 140 - (T + 0.3), at=T + 0.3)
    S.move('AN', 960, 1150, dur=1.0, at=T + 0.5)
    S.t = T + 1.6
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'): S.expr(w, 'excited'); S.pose(w, 'arms_up')
    S.say('SA', '¡Lo hemos conseguido!', expr='excited')
    S.say('EU', '¡Siete de siete!', expr='happy', at=S.t - 0.2)
    S.wait(1.2)
    return S

def sc27_obstaculo():
    S = new('27_obstaculo', bg='ocean_dark', music='silence', fade_in=0.0)
    part(S, 6, 'EL ÚLTIMO OBSTÁCULO')
    T0 = 112
    S.hud('timer', T0)
    mech_surface(S, T0, lit=7, spin=0.6)
    newpos = {'EU': (600, 210), 'NA': (1330, 220), 'AS': (1560, 560), 'OC': (1330, 960), 'SA': (590, 980), 'AN': (960, 1150)}
    for w, (x, y) in newpos.items():
        S.place(w, x, y, 0.5, expr='happy', arms='arms_up')
    S.place('AF', 960, 1600, 0.42, expr='happy', hidden=True)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100)
    S.cam(960, 600, 0.72)
    S.wait(0.8)
    t = S.t
    S.sound('beep', at=t); S.sound('beep', at=t + 0.6); S.sound('beep', at=t + 1.2)
    S.prop('redlight', 'glowpoint', 1240, 1220, layer=0)
    S.banner('PARTE 6', 'EL ÚLTIMO OBSTÁCULO', color='#c92a2a', at=t + 0.2, dur=2.4)
    S.t = t + 2.8
    S.cue('tension', at=S.t)
    S.hud('timer', T0, at=S.t); S.hud('timer', T0 - 100, at=S.t + 100, dur=100)
    S.anim('mech', 'spin', 3.0, 1.0, at=S.t); S.set('mech', 'timer', T0, at=S.t); S.anim('mech', 'timer', T0 - 100, 100, at=S.t, e='lin')
    S.sound('clock', at=S.t)
    for w in newpos: S.expr(w, 'shocked', S.t); S.pose(w, 'idle', S.t)
    S.say('AN', '¿Por qué sigue contando?', expr='scared')
    t = S.t
    for w, (x, y) in newpos.items():
        S.move(w, x + (960 - x) * 0.25, y + (600 - y) * 0.25, dur=12, at=t, e='in')
        S.set(w, 'tremble', 2.0, at=t)
    S.sound('rumble', at=t)
    S.say('EU', '¡Nos estamos juntando otra vez! ¡Y nadie está tirando!', expr='scared', pose='panic')
    t = S.t
    S.cam(1560, 560, 1.8, dur=0.5, at=t)
    S.say('AS', 'Un momento...', at=t + 0.4, expr='thinking', look=(0, 1))
    S.t += 0.3
    return S

def sc27b_maquina():
    S = new('27b_maquina', bg='abyss', music='tension', fade_in=0.0)
    part(S, 6, 'EL ÚLTIMO OBSTÁCULO')
    S.hud('timer', 100); S.hud('timer', 60, at=40, dur=40)
    S.set('scene', 'seabed', 1300); S.set('scene', 'riftglow', 0.4)
    S.prop('machine', 'machine', 960, 1050, scale=0.85, layer=0, rot=12); S.set('machine', 'power', 100)
    S.cam(960, 200, 0.9)
    S.cam(960, 950, 1.1, dur=1.4, at=0, e='in')
    S.sound('whoosh_down', at=0); S.sound('machine_loud', at=1.0, gain=0.8)
    S.t = 1.6
    S.say('AS', '...El Acercador.', gap=0.5)
    S.say('AS', 'Sigue encendido. Al cien por cien.')
    S.say('AS', 'Nadie lo apagó.')
    S.wait(0.3)
    return S

def sc27c_soltar():
    S = new('27c_soltar', bg='ocean_dark', music='tension', fade_in=0.0)
    part(S, 6, 'EL ÚLTIMO OBSTÁCULO')
    T0 = 92
    S.hud('timer', T0); S.hud('timer', T0 - 120, at=120, dur=120)
    mech_surface(S, T0, lit=7, spin=3.0)
    S.anim('mech', 'timer', T0 - 120, 120, at=0, e='lin')
    pos = {'EU': (690, 300), 'NA': (1240, 310), 'AS': (1410, 570), 'OC': (1240, 870), 'SA': (680, 880), 'AN': (960, 1000)}
    for w, (x, y) in pos.items():
        S.place(w, x, y, 0.5, expr='scared', tremble=2.0)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100)
    S.cam(960, 600, 0.75)
    S.say('SA', '¡TE LO DIJE! ¡Pregunté si alguien la había apagado!', expr='angry', pose='arms_up', at=0.2)
    S.say('AS', '¡Estaba hundida! ¡Era difícil de ver!', expr='guilty', pose='shrug')
    S.say('EU', '¡Pues apágala!', expr='furious')
    S.say('AS', '¡Está a cuatro mil metros! ¡El Buzotrón no llegaría a tiempo!', expr='scared')
    t = S.t
    S.rope('main', ('NA', -1), (960, 600), at=t, sag=0, color='#ffd43b')
    S.pose('NA', 'pullR', t); S.expr('NA', 'determined', t)
    S.move('NA', 1330, 250, dur=1.5, at=t, e='out')
    S.sound('rope', at=t)
    S.say('NA', '¡Yo lo sujeto! ¡Tranquilos, yo controlo esto!', at=t + 0.2, pose='pull')
    t = S.t
    S.crack('m1', [(960, 600), (1100, 450), (1180, 330)], dur=1.0, at=t, width=22, style='ice')
    S.crack('m2', [(960, 600), (820, 520), (700, 420)], dur=1.0, at=t + 0.3, width=18, style='ice')
    S.sound('crack', at=t); S.shake(10, 0.8, at=t)
    S.say('AN', '¡Para! ¡Estás tirando del mecanismo! ¡Lo empeoras!', expr='scared', at=t + 0.3)
    S.wait(0.2)
    S.say('AS', '¡Esperad! ¡Todavía tengo el mando!', expr='excited', pose='holdR')
    S.say('AS', 'La rueda va de menos cien a más cien. Si la pongo al revés, en vez de juntarnos... nos separará un poco.', expr='thinking')
    S.say('AS', 'Pero si alguien tira del cable principal mientras lo invierto, la red se rompe.', expr='worried')
    t = S.t
    for w in ('EU', 'AS', 'OC', 'SA', 'AN'): S.look(w, 'NA', t)
    S.cam(1300, 280, 1.7, dur=1.0, at=t)
    S.cue('silence', at=t)
    S.sound('heartbeat', at=t + 0.4); S.sound('heartbeat', at=t + 1.4)
    S.wait(1.6)
    S.say('EU', 'Suéltalo.', expr='neutral')
    S.say('NA', 'Si lo suelto... ya no controlo nada.', expr='sad')
    S.say('EU', 'Exacto.', expr='happy')
    S.wait(1.0)
    t = S.t
    S.expr('NA', 'sad', t); S.wait(0.6)
    t = S.t
    S.end_rope('main', at=t); S.pose('NA', 'idle', t); S.set('NA', 'tremble', 0.0, at=t)
    S.sound('release', at=t)
    S.expr('NA', 'neutral', t + 0.4)
    S.wait(1.0)
    S.say('NA', 'Todo tuyo, Asia.', expr='proud')
    S.cam(1410, 520, 1.8, dur=0.6)
    S.say('AS', '¿Y si lo vuelvo a estropear?', expr='worried', look=(0, 0.6))
    S.say('EU', 'Entonces lo arreglamos juntos.', expr='neutral')
    S.wait(0.6)
    S.cue('finale')
    S.say('AS', 'Menos cien.', expr='determined', pose='holdR')
    t = S.t
    S.anim('remote', 'power', -100, 0.8, at=t)
    S.sound('power_down', at=t)
    S.t = t + 0.9
    S.fade_out = 0.0
    return S

def sc27d_inversion():
    S = new('27d_inversion', bg='abyss', music='finale', fade_in=0.0)
    part(S, 6, 'EL ÚLTIMO OBSTÁCULO')
    S.hud('timer', 18); S.hud('timer', 11, at=7, dur=7)
    S.set('scene', 'seabed', 1300); S.set('scene', 'riftglow', 0.4)
    S.prop('machine', 'machine', 960, 1050, scale=0.85, layer=0, rot=12); S.set('machine', 'power', 100)
    S.anim('machine', 'power', -100, 1.2, at=0.3)
    S.cam(960, 950, 1.1)
    S.sound('reverse', at=0.3); S.flash(at=1.4, dur=0.3, color=(0.5, 0.8, 1))
    S.t = 2.6
    return S

def sc27e_final():
    S = new('27e_final', bg='ocean_dark', music='finale', fade_in=0.0)
    part(S, 6, 'EL ÚLTIMO OBSTÁCULO')
    S.hud('timer', 11);
    mech_surface(S, 11, lit=7, spin=3.0)
    pos = {'EU': (690, 300), 'NA': (1240, 310), 'AS': (1410, 570), 'OC': (1240, 870), 'SA': (680, 880), 'AN': (960, 1000)}
    for w, (x, y) in pos.items():
        S.place(w, x, y, 0.5, expr='worried', tremble=1.0)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', -100)
    S.crack('m1', [(960, 600), (1100, 450), (1180, 330)], dur=0.01, at=0, width=22, style='ice')
    S.crack('m2', [(960, 600), (820, 520), (700, 420)], dur=0.01, at=0, width=18, style='ice')
    S.cam(960, 600, 0.75)
    final = {'EU': (600, 210), 'NA': (1330, 210), 'AS': (1560, 560), 'OC': (1330, 960), 'SA': (590, 980), 'AN': (960, 1130)}
    for w, (x, y) in final.items():
        S.move(w, x, y, dur=6.0, at=0.3, e='out'); S.set(w, 'tremble', 0.0, at=3.0)
    S.anim('m1', 'open', 0.0, 4.0, at=0.5); S.anim('m2', 'open', 0.0, 4.0, at=0.5)
    # el contador se frena hasta 00:00:01
    for i in range(10):
        tt = 0.4 + i * (0.45 + i * 0.07)
        S.hud('timer', max(1, 11 - i - 1), at=tt)
        S.set('mech', 'timer', max(1, 11 - i - 1), at=tt)
        S.sound('tick', at=tt, gain=0.8)
    S.anim('mech', 'spin', 0.0, 6.0, at=0.5)
    S.cam(960, 600, 0.68, dur=6.0, at=0.3)
    S.t = 8.4
    S.cue('silence', at=S.t - 0.4)
    S.stamp('00:00:01', 960, 540, at=S.t, dur=2.4, size=130, color='#ffffff', rot=0)
    S.wait(2.6)
    S.sound('harmony', at=S.t)
    for w in final: S.expr(w, 'surprised', S.t)
    S.wait(0.6)
    S.say('AN', 'Se ha parado.', expr='happy')
    S.wait(0.5)
    S.say('AS', 'Y ahora...', expr='smug', pose='holdR')
    t = S.t
    S.sound('click', at=t + 0.2)
    S.say('AS', '...apagado.', at=t + 0.4, expr='proud')
    S.t = t + 1.6
    t = S.t
    S.show('AF', t); S.move('AF', 960, 700, dur=0.6, at=t, e='out'); S.fx('splash', at=t + 0.4, dur=1.0, x=960, y=760, size=0.8)
    S.sound('splash', at=t + 0.4)
    S.set('AF', 'tremble', 2.0, at=t); S.pose('AF', 'grab', t); S.expr('AF', 'tired', t)
    S.t = t + 0.9
    S.say('AF', '¿Ya... puedo soltarlo?', expr='tired')
    S.say('EU', 'Ya puedes soltarlo.', expr='happy')
    S.set('AF', 'tremble', 0.0, at=S.t); S.pose('AF', 'tired', S.t); S.move('AF', 960, 820, dur=0.6)
    S.say('SA', '¡Y por fin alguien apaga esa máquina!', expr='excited', pose='arms_up')
    t = S.t
    for w in final: S.expr(w, 'laugh', t); S.pose(w, 'arms_up', t + random.random() * 0.3)
    S.sound('cheer', at=t)
    S.cue('ending', at=t)
    S.fx('sparkle', at=t, dur=1.5, x=960, y=500)
    S.wait(2.2)
    S.fade_out = 0.8
    return S

# ------------------------------------------------------------------ PARTE 7
FINAL = {'EU': (640, 260), 'NA': (1300, 250), 'AS': (1560, 570), 'OC': (1330, 920), 'SA': (640, 940), 'AF': (380, 600), 'AN': (960, 600)}

def sc28_amanecer():
    S = new('28_amanecer', bg='ocean_dawn', music='ending', fade_in=1.0)
    part(S, 7, 'EL NUEVO MAPA')
    S.set('scene', 'tint', (1.0, 0.62, 0.3, 0.2))
    for w, (x, y) in FINAL.items():
        S.place(w, x, y, 0.42, expr='happy')
    S.expr('AF', 'tired')
    S.prop('mech', 'mech', 960, 600, scale=0.5, layer=0, alpha=0.25); S.set('mech', 'lit', 7); S.set('mech', 'spin', 0.2); S.set('mech', 'timer', None)
    S.cam(960, 600, 0.55); S.cam(960, 600, 0.66, dur=12, e='io')
    S.banner('PARTE 7', 'EL NUEVO MAPA', color='#f59f00', at=0.4)
    S.wait(3.2)
    S.n('Y así terminó el día en que la Tierra se rompió.')
    S.n('La pieza volvió a su sitio. El mecanismo volvió a dormir.')
    S.n('Y la máquina que nadie había apagado, por fin, estaba apagada.')
    S.n('El mundo no quedó como antes. Quedó... distinto.')
    S.cam(700, 600, 0.95, dur=1.0)
    S.say('AF', '¿Y ahora qué? ¿Nos quedamos así?', expr='neutral')
    S.say('AN', 'El mecanismo está tranquilo. Mientras nadie empuje a nadie.', expr='happy')
    S.cam(970, 260, 1.1, dur=0.8)
    S.say('NA', 'Nadie va a empujar a nadie.', expr='neutral', look='EU')
    S.say('EU', '¿Eso es una promesa?', expr='thinking', look='NA')
    S.say('NA', 'Es un plan.', expr='smug')
    S.wait(0.4)
    S.say('EU', '...Me gusta tu plan.', expr='happy')
    t = S.t
    S.move('EU', 820, 260, dur=0.8, at=t); S.move('NA', 1110, 250, dur=0.8, at=t)
    S.pose('EU', (115, 25, -5, -5), t + 0.6); S.pose('NA', (185, 5, 65, -25), t + 0.6)
    S.sound('pop', at=t + 0.9, gain=0.5)
    S.wait(1.4)
    t = S.t
    S.cam(1450, 620, 1.0, dur=0.8, at=t)
    S.prop('plaque', 'plaque', 1560, 330, scale=0.7, layer=2, text='AQUÍ NO SE\nTOCA NADA', w=360, at=t + 0.8)
    S.set('plaque', 'alpha', 0, 0); S.set('plaque', 'alpha', 1, at=t + 0.8)
    S.sound('pop', at=t + 0.8)
    S.wait(1.0)
    S.say('AS', 'He hecho una placa conmemorativa.', expr='proud', pose='present')
    S.say('OC', 'Por fin un invento tuyo que me gusta.', expr='smug')
    S.say('AS', 'No es un invento. Es una placa.', expr='annoyed')
    S.say('OC', 'Por eso.', expr='smug')
    t = S.t
    S.cam(800, 780, 1.1, dur=0.8, at=t)
    S.wait(0.9)
    S.say('AN', 'Gracias por devolver la pieza.', look='SA', expr='happy')
    S.say('SA', 'Gracias por no decir que fue todo culpa mía.', expr='happy')
    S.say('AN', 'Fue todo culpa tuya.', expr='mystery')
    S.wait(0.4)
    S.say('SA', '...Vale. Justo.', expr='guilty')
    t = S.t
    S.set('AN', 'scarf_up', False, at=t); S.expr('AN', 'laugh', t); S.expr('SA', 'laugh', t)
    S.sound('laugh', at=t, gain=0.4)
    S.wait(1.2)
    S.cam(960, 600, 0.9, dur=1.0)
    S.say('AN', 'Por cierto... ya no estoy al fondo del mapa.', expr='surprised', look=(0, -1))
    S.say('AN', 'Se está bien aquí en medio.', expr='happy')
    S.n('Siete continentes. Un mapa nuevo. Y, por una vez, ninguno tenía prisa por irse a ninguna parte.')
    S.wait(1.0)
    return S

def sc29_gag():
    S = new('29_gag', bg='ocean_dawn', music='ending', fade_in=0.0)
    part(S, 7, 'EL NUEVO MAPA')
    S.set('scene', 'tint', (1.0, 0.62, 0.3, 0.2))
    for w, (x, y) in FINAL.items():
        S.place(w, x, y, 0.42, expr='sleepy' if w in ('OC', 'AF') else 'happy')
    S.move('EU', 820, 260, dur=0.01); S.move('NA', 1110, 250, dur=0.01)
    S.prop('coco', 'coconut', 0, 0, scale=0.9, ice=False); S.attach('coco', 'SA', 1)
    S.place('SA', 640, 940, arms='holdR')
    S.prop('mech', 'mech', 960, 600, scale=0.5, layer=0, alpha=0.25); S.set('mech', 'lit', 7); S.set('mech', 'spin', 0.2); S.set('mech', 'timer', None)
    S.set('AN', 'scarf_up', False)
    S.cam(960, 600, 0.9)
    S.wait(1.8)
    t = S.t
    S.cue('silence', at=t)
    S.sound('crack', at=t)
    for w in FINAL: S.expr(w, 'shocked', t + 0.1); S.mark(w, '!', at=t + 0.1, dur=0.8)
    S.wait(1.0)
    S.say('NA', '¡HA SIDO ASIA!', expr='furious', pose='point', look='AS')
    S.say('AS', '¡¿OTRA VEZ?!', expr='furious', pose='arms_up')
    t = S.t
    S.cam(640, 860, 2.0, dur=0.6, at=t)
    S.prop('coco', 'coconut', 0, 0, scale=0.9, ice=True, at=t)
    S.sound('ice_clink', at=t + 0.6)
    S.wait(1.0)
    S.say('SA', '¿Alguien quiere hielo?', expr='happy')
    t = S.t
    for w in FINAL:
        if w != 'SA': S.look(w, 'SA', t)
    S.sound('hum', at=t, gain=0.6)
    S.fx('sparkle', at=t, dur=1.0, x=760, y=820)
    S.wait(1.6)
    S.cam(820, 760, 1.3, dur=0.5)
    S.set('AN', 'scarf_up', True, at=S.t)
    S.say('AN', '...¿De dónde has sacado eso?', expr='mystery')
    S.wait(0.5)
    S.cam(640, 860, 2.0, dur=0.3)
    S.say('SA', '...Por ahí abajo.', expr='guilty')
    S.wait(0.3)
    S.set('scene', 'black', 1.0, at=S.t)
    S.sound('hit', at=S.t)
    S.wait(0.6)
    return S

def sc29b_resumen():
    S = new('29b_resumen', bg='ocean', music='ending', fade_in=0.5)
    S.set('scene', 'noui', True)
    map_layout(S, 0.4)
    S.prop('summary', 'summary', 960, 600, scale=1.0 / 0.6, layer=3, rows=[
        ('Grietas abiertas', 'muchísimas'), ('Planes de Europa', '3 (el bueno, el tercero)'), ('Veces que culparon a Asia', '6'),
        ('Iceberg confundido con la pieza', '1'), ('Piezas perdidas', '1 (dos veces)'), ('Máquinas apagadas', '1 (por fin)'),
        ('Tiempo restante al final', '00:00:01')], title='EL DÍA QUE LA TIERRA SE ROMPIÓ')
    S.set('summary', 'prog', 0.0); S.anim('summary', 'prog', 1.0, 6.0, at=0.4, e='lin')
    for i in range(7): S.sound('pop', at=0.4 + i * 0.85, gain=0.5)
    S.cam(960, 600, 0.6)
    S.wait(9.5)
    return S

def sc30_fin():
    S = new('30_fin', bg='ocean', music='ending', fade_in=0.4)
    S.set('scene', 'noui', True)
    roll = [('EU', 'Ahora hace los planes en equipo'), ('NA', 'Campeón mundial de no hacer nada'), ('AS', 'Inventos con botón de apagado'),
            ('AF', 'Sujeta grietas (un rato)'), ('SA', 'Navega de lado. Con frenos, casi'), ('OC', 'Tuvo la mejor idea del día'), ('AN', 'Ya no vive al fondo del mapa')]
    for i, (w, txt) in enumerate(roll):
        t = 0.3 + i * 2.6
        S.place(w, 960, 1500, 0.75, expr='happy', at=0)
        S.move(w, 960, 470, dur=0.45, at=t, e='back'); S.move(w, 960, -700, dur=0.45, at=t + 2.15, e='in')
        S.pose(w, 'wave', t + 0.4); S.sound('whoosh', at=t, gain=0.4)
        S.stamp(CH_NAMES[w], 960, 860, at=t + 0.3, dur=2.0, size=80, color='#ffffff', rot=0, sub=txt)
    S.t = 0.3 + 7 * 2.6 + 0.3
    S.bg('black', at=S.t)
    S.cue('silence', at=S.t)
    t0 = S.t
    S.fx('title', at=t0 + 0.4, dur=6.0, crack=False, lines=[('LA TIERRA SE ESTÁ ROMPIENDO', 64, '#ffffff'), ('FIN DEL EPISODIO 1', 96, '#f7c325'), ('GEOMINUTO', 44, '#23bab1')])
    S.sound('boom', at=t0 + 0.4, gain=0.6)
    S.wait(6.8)
    S.fade_out = 0.8
    return S

CH_NAMES = {'EU': 'EUROPA', 'NA': 'AMÉRICA DEL NORTE', 'AS': 'ASIA', 'AF': 'ÁFRICA', 'SA': 'AMÉRICA DEL SUR', 'OC': 'OCEANÍA', 'AN': 'ANTÁRTIDA'}

def _old_fin():
    S = new('30_fin', bg='black', music='silence', fade_in=0.0)
    S.set('scene', 'noui', True)
    S.fx('title', at=0.4, dur=6.0, crack=False, lines=[('LA TIERRA SE ESTÁ ROMPIENDO', 64, '#ffffff'), ('FIN DEL EPISODIO 1', 96, '#f7c325'), ('GEOMINUTO', 44, '#23bab1')])
    S.sound('boom', at=0.4, gain=0.6)
    S.wait(6.8)
    S.fade_out = 0.8
    return S

SCENES_C = [sc22_plan, sc23_preparativos, sc24_red, sc24b_africa, sc24c_antartida, sc25_fallo, sc26_oceania,
            sc27_obstaculo, sc27b_maquina, sc27c_soltar, sc27d_inversion, sc27e_final, sc28_amanecer, sc29_gag, sc30_fin]
