# -*- coding: utf-8 -*-
"""Mapamundi: Partes 5, 6 y 7."""
from map_common import *
from mscenes_a import AFTER
from mscenes_b import AT_NEMO, rescale
import scenes_c as OLD
import scenes_extra as X

NET_R = 330

def base5(S, timer, lit=6, spin=1.0, net=None, part_n=5, title='LA MISIÓN', bg='ocean_dark'):
    part(S, part_n, title)
    S.bg(bg, at=0)
    place_set(S, AFTER)
    S.set('EU', 'rot', 4); S.set('NA', 'rot', -4)
    web(S, w=22); S.crack('c2', C2, dur=0.01, at=0, width=40)
    for k, v in AT_NEMO.items(): S.place(k, *v)
    S.set('AF', 'scale', 0.85)
    S.set('SA', 'crystal', False)
    mech(S, timer=timer, glyph=0, lit=lit, spin=spin, scale=0.45)
    if net is not None:
        S.prop('net', 'net', NEMO[0], NEMO[1], scale=1.0, layer=0, r=NET_R); S.set('net', 'prog', net)

def node(w):
    x, y = S_pos(w)
    a = math.atan2(y - NEMO[1], x - NEMO[0])
    return (NEMO[0] + math.cos(a) * NET_R, NEMO[1] + math.sin(a) * NET_R)

def S_pos(w):
    return AT_NEMO.get(w, AFTER.get(w))

def ropes(S, ws=('EU', 'NA', 'AS', 'OC', 'SA'), at=0, prefix='n'):
    for w in ws:
        x, y = S_pos(w)
        S.rope(prefix + w, (w, 1 if x < NEMO[0] else -1), node(w), at=at, sag=30, color='#ffd43b')

def run_timer(S, start, at=0, dur=120):
    S.hud('timer', start, at=at)
    S.hud('timer', max(0, start - dur), at=at + dur, dur=dur)

def sc22_plan():
    S = new('22_plan', bg='ocean_dark', music='plan')
    base5(S, 34500)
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
    S.prop('board', 'board', -300, -260, scale=1.25, layer=2, title='PLAN DE EUROPA (V2)', items=items, w=660, h=420)
    S.set('board', 'prog', 0.0)
    S.cam(-100, -420, 0.8)
    S.wait(2.9)
    S.n('Quedaban nueve horas y media para el fin del mundo tal y como lo conocían.')
    S.cam(*face('EU', 1.4), dur=0.5)
    S.say('EU', 'Esta vez no voy a hacerlo yo solo.', expr='neutral', look=(-1, 0.2))
    S.say('EU', 'Necesito que cada uno haga lo que mejor sabe hacer.', expr='determined', pose='presentL')
    def step(k, t):
        S.anim('board', 'prog', k / 12, 0.6, at=t, e='lin'); S.sound('marker', at=t, gain=0.6)
    S.ac(True)
    step(2, S.t)
    S.say('EU', 'Asia: necesitamos algo que sujete el mecanismo sin forzarlo.', look='AS')
    S.say('AS', 'Un imán no. Una red. Que sujete sin apretar.', expr='thinking', pose='think')
    S.say('AS', 'Y esta vez, con botón de apagado.', expr='guilty')
    step(4, S.t)
    S.say('EU', 'África: alguien tiene que bajar al centro del mecanismo y sujetarlo mientras la red se activa.', look='AF')
    S.say('EU', 'Es la parte más peligrosa.', expr='worried')
    S.say('AF', 'Yo ya tengo una grieta enorme en el este. Sé cómo hay que tratar a una grieta.', expr='smug', pose='hips')
    step(6, S.t)
    S.say('EU', 'Antártida: la pieza está en el fondo de la grieta. Allí abajo hace un frío imposible.', look='AN')
    S.say('AN', 'Para mí, eso es primavera.', expr='smug')
    S.say('SA', '¿Y yo? ¿Y yo?', pose='wave', expr='excited')
    S.say('EU', 'Tú... no toques nada.', expr='smug', look='SA')
    S.say('SA', '¡Oye!', expr='angry')
    S.say('EU', 'Es broma. Tú vigilas la superficie. Si algo se suelta, lo atas.', expr='happy')
    step(8, S.t)
    S.say('SA', '¡Atar se me da genial!', expr='excited', pose='arms_up')
    S.say('OC', 'Yo me quedo aquí mirando.', expr='sleepy')
    S.say('EU', 'Tú controlas el tiempo.', look='OC')
    step(10, S.t)
    S.say('OC', 'Mi especialidad.', expr='smug')
    S.say('EU', 'Y tú, América del Norte...', look='NA')
    S.say('NA', '¿Dirijo yo la operación?', expr='excited', pose='arms_up')
    S.say('EU', 'No. Tú no haces nada.', expr='neutral')
    step(12, S.t)
    S.say('NA', '¿Perdona?', expr='shocked')
    S.say('EU', 'Cuando la red se active, todos tenemos que quedarnos quietos. Sin empujar. Sin tirar. Sin ganar.', expr='determined')
    S.ac(False)
    S.cam(*face('NA', 1.3), dur=0.6)
    S.wait(1.6)
    S.say('NA', '...Eso es lo más difícil que me han pedido nunca.', expr='sad')
    S.cam(*WIDE, dur=0.8)
    S.n('Era un plan con siete partes. Y, por primera vez en todo el día, cada parte la hacía alguien distinto.')
    S.wait(0.4)
    S.direct()
    return S

def sc22b_noche():
    S = new('22b_noche', bg='ocean_dark', music='musicbox', fade_in=0.6)
    base5(S, 34300)
    S.hud('timer', 34300); S.hud('timer', 34240, at=60, dur=60)
    S.expr('AN', 'mystery'); S.expr('SA', 'guilty')
    S.place('SA', -560, 170)
    S.cam(-560, 450, 0.9)
    S.n('Mientras Asia empezaba a construir, América del Sur fue a buscar a alguien.', at=0.4)
    t = S.t
    S.move('SA', -650, 330, dur=2.0, at=t, e='io')
    S.wait(2.2)
    S.ac(True, wide=(-560, 480, 0.9))
    S.say('SA', 'Oye... Antártida.', expr='guilty')
    S.say('AN', 'Mm.', expr='mystery')
    S.say('SA', 'Siento lo del cubito. Lo de la pieza. Lo de todo.', expr='sad')
    S.say('AN', 'No sabías lo que era.', expr='neutral')
    S.say('SA', 'Ya, pero... ¿por qué no nos lo contaste desde el principio?', expr='thinking')
    S.ac(False)
    S.cam(AT_NEMO['AN'][0], AT_NEMO['AN'][1] + 20, 1.6, dur=1.2)
    S.wait(1.4)
    S.say('AN', 'Porque cuando Pangea se rompió, todos os fuisteis lejos. Y yo me quedé abajo.', expr='sad')
    S.say('AN', 'Solo. Al fondo del mapa.', gap=0.6)
    S.say('AN', 'Pensé que si guardaba el secreto, al menos nadie volvería a romper nada.')
    S.ac(True)
    S.say('SA', '¿Y no te aburrías?', expr='thinking')
    S.say('AN', 'Doscientos millones de años. Contaba pingüinos.', expr='mystery')
    S.say('SA', '¿Cuántos?', expr='surprised')
    S.say('AN', 'Muchos. Todos se llamaban igual.')
    S.wait(0.4)
    S.say('SA', 'Pues cuando esto termine, ya no vas a estar solo al fondo. Te lo prometo.', expr='determined')
    S.say('AN', 'No prometas cosas que dependen de los demás.', expr='sad')
    S.say('SA', 'Entonces lo prometo yo. Y luego convenzo a los demás. Se me da genial convencer.', expr='happy', pose='hips')
    S.ac(False)
    t = S.t
    S.set('AN', 'scarf_up', False, at=t + 0.8); S.expr('AN', 'happy', t + 0.8)
    S.cam(AT_NEMO['AN'][0], AT_NEMO['AN'][1] + 20, 1.6, dur=1.0, at=t)
    S.wait(1.6)
    S.say('AN', '...Ya lo he visto.')
    S.wait(1.2)
    S.fade_out = 0.6
    S.direct()
    return S

def sc23_preparativos():
    S = new('23_preparativos', bg='ocean_dark', music='build')
    base5(S, 34200, net=0.0)
    S.hud('timer', 34200); S.hud('timer', 720, at=34, dur=30)
    S.anim('net', 'prog', 0.85, 30, at=0.5, e='lin')
    S.expr('AS', 'determined'); S.place('AS', *AFTER['AS'], arms='dig')
    S.expr('NA', 'worried'); S.set('NA', 'tremble', 3.0)
    S.expr('AF', 'thinking'); S.place('AF', *AT_NEMO['AF'], arms='think')
    S.cam(*face('AS', 1.0))
    S.say('AS', 'Red, versión uno.', at=0.5, expr='proud', pose='present')
    t = S.t
    ax, ay = AFTER['AS']
    S.prop('proto', 'machine', ax + 330, ay + 480, scale=1.0, layer=1, at=t); S.set('proto', 'alpha', 0, 0); S.set('proto', 'alpha', 1, at=t)
    S.set('proto', 'power', 100, 0)
    S.sound('machine_loud', at=t + 0.3, gain=0.6)
    S.cam(300, -400, 0.62, dur=0.4, at=t + 0.3)
    S.move('EU', AFTER['EU'][0] + 120, AFTER['EU'][1] + 40, dur=0.6, at=t + 0.4, e='in'); S.expr('EU', 'scared', t + 0.4)
    S.say('EU', '¡Eso es un imán!', at=t + 0.6, expr='furious')
    S.t = t + 2.2
    S.cam(*face('AS', 1.0), dur=0.3)
    S.say('AS', '¡Perdón! ¡La costumbre!', expr='guilty')
    t = S.t
    S.set('proto', 'alpha', 0, at=t); S.move('EU', *AFTER['EU'], dur=0.6, at=t)
    S.say('AS', 'Versión dos.', at=t + 0.3, expr='determined')
    T = S.t + 0.4
    S.sound('boom', at=T); S.flash(at=T, dur=0.2); S.shake(16, 0.6, at=T)
    S.fx('dust', at=T, dur=1.0, x=ax + 330, y=ay + 480, size=1.8)
    S.expr('AS', 'dizzy', T); S.fx('stars', at=T, dur=2.0, who='AS')
    S.t = T + 1.3
    S.say('AS', 'Versión tres. Con botón de apagado.', expr='determined')
    t = S.t
    S.cam(-900, 400, 0.65, dur=0.8, at=t)
    for i in range(40):
        S.fx('sparkle', at=t + 0.4 + i * 0.45, dur=0.5, x=NEMO[0] + math.cos(i) * NET_R, y=NEMO[1] + math.sin(i) * NET_R)
        if i % 2 == 0: S.sound('weld', at=t + 0.4 + i * 0.45, gain=0.4)
    S.n('Asia trabajó seis horas sin parar.')
    S.n('África estudió cada símbolo del mecanismo. Antártida calculó la profundidad de la grieta.')
    S.cam(*WIDE, dur=0.6)
    S.n('Y América del Norte practicó, durante seis horas seguidas, no hacer nada.')
    t = S.t
    S.cam(*face('NA', 1.3), dur=0.6, at=t)
    S.fx('sweatfly', at=t + 0.6, dur=0.8, who='NA')
    S.say('NA', 'No dirijo. No dirijo. No dirijo.', at=t + 0.6, expr='worried')
    S.say('NA', 'Me encantaría dirigir... pero no dirijo.', expr='sad')
    S.cam(*WIDE, dur=0.6)
    S.wait(0.8)
    return S

def sc24_red():
    S = new('24_red', bg='ocean_dark', music='action')
    base5(S, 718, net=0.85, spin=2.5)
    run_timer(S, 718, 0, 300)
    for w in ALL: S.expr(w, 'determined')
    S.prop('remote2', 'remote', 0, 0, scale=2.0); S.attach('remote2', 'AS', 1)
    S.cam(*WIDE)
    S.wait(0.3)
    S.ac(True)
    S.say('EU', 'Antes de empezar... ¿alguien quiere decir algo?', expr='neutral')
    S.say('SA', '¡Que vamos a hacerlo genial!', expr='excited', pose='arms_up')
    S.say('OC', 'Que si esto sale mal, quiero que conste que yo estaba tumbada.', expr='sleepy')
    S.say('AS', 'Que esta vez he leído las instrucciones. Las he escrito yo, pero las he leído.', expr='proud')
    S.say('NA', 'Que... no voy a hacer nada. Y que lo voy a hacer muy bien.', expr='determined')
    S.say('AF', 'Yo bajo primero. Antártida, detrás de mí.', expr='determined')
    S.say('AN', 'Como en los viejos tiempos.', expr='smug')
    S.say('EU', 'Posiciones. Asia, cuando quieras.', expr='determined')
    S.say('AS', 'Red, activación en tres... dos... uno...', expr='determined', pose='holdR')
    S.ac(False)
    t = S.t
    S.cam(*WIDE, dur=0.4, at=t)
    S.anim('net', 'prog', 1.0, 0.8, at=t); S.sound('power_up', at=t); S.flash(at=t, dur=0.25, color=(1, 0.9, 0.5))
    ropes(S, at=t + 0.2)
    S.t = t + 1.4
    S.cam(*face('AS', 1.2), dur=0.3)
    S.say('AS', '¡Red activada!', expr='excited', pose='arms_up')
    t = S.t
    S.cam(NEMO[0], NEMO[1] - 50, 0.9, dur=0.5, at=t)
    S.move('AF', NEMO[0], NEMO[1], dur=0.8, at=t + 0.4, e='in', scale=0.05)
    S.move('AN', NEMO[0], NEMO[1], dur=0.8, at=t + 1.0, e='in', scale=0.05)
    S.fx('splash', at=t + 1.2, dur=1.0, x=NEMO[0], y=NEMO[1], size=1.6); S.fx('splash', at=t + 1.8, dur=1.0, x=NEMO[0], y=NEMO[1], size=1.6)
    S.sound('splash', at=t + 1.2); S.sound('splash', at=t + 1.8)
    S.hide('AF', t + 1.25); S.hide('AN', t + 1.85)
    S.t = t + 2.2
    S.n('En la superficie, todo iba según el plan. Ahora le tocaba a África.')
    S.wait(0.2)
    S.direct()
    return S

def sc24b_africa():
    S = OLD.sc24b_africa(); rescale(S, 0.55); return S

def sc24c_antartida():
    S = OLD.sc24c_antartida(); rescale(S, 0.4); return S

def surface(S, timer, net=1.0, spin=2.0, part_n=5, title='LA MISIÓN'):
    base5(S, timer, net=net, spin=spin, part_n=part_n, title=title)
    S.place('AF', NEMO[0], NEMO[1] + 2000, hidden=True); S.place('AN', NEMO[0], NEMO[1] + 2000, hidden=True)

def sc25_fallo():
    S = new('25_fallo', bg='ocean_dark', music='chase')
    surface(S, 610)
    run_timer(S, 610, 0, 300)
    for w in ALL: S.expr(w, 'determined')
    ropes(S)
    S.cam(-900, 350, 0.62)
    S.wait(0.8)
    T = S.t
    sx, sy = AT_NEMO['SA']
    S.sound('snap', at=T); S.end_rope('nSA', at=T); S.shake(16, 0.5, at=T)
    S.expr('SA', 'shocked', T); S.mark('SA', '!', at=T, dur=0.8)
    S.anim('net', 'rot', 14, 1.5, at=T)
    S.move('SA', sx - 280, sy + 200, dur=2.5, at=T + 0.3, e='in', rot=40)
    S.sound('alarm', at=T + 0.3, gain=0.5)
    for w in ('EU', 'NA', 'AS', 'OC'): S.expr(w, 'scared', T + 0.2)
    S.t = T + 0.6
    S.cam(*face('EU', 1.3), dur=0.3)
    S.say('EU', '¡Se ha soltado un cable! ¡Esto no estaba en el plan!', pose='panic')
    S.cam(sx - 280, sy + 60, 1.0, dur=0.3)
    S.say('SA', '¡Me arrastra el remolino!', expr='scared', pose='panic')
    S.expr('SA', 'determined', S.t + 0.4)
    S.wait(0.8)
    S.say('SA', 'Un momento... ¿remolino? ¿Olas? ¿Corriente?', expr='thinking')
    S.say('SA', '¡Esto lo sé hacer!', expr='excited', pose='arms_up')
    t = S.t
    S.prop('surf', 'surf', 0, 0, scale=2.4, layer=0, at=t); S.set('surf', 'alpha', 0, 0); S.set('surf', 'alpha', 1, at=t)
    S.set('surf', 'attach', ('SA', 0, -40, 560), at=t)
    S.sound('pop', at=t); S.anim('SA', 'rot', 0, 0.3, at=t)
    S.cam(-900, 400, 0.6, dur=0.6, at=t)
    S.say('SA', '¡Hora de navegar de lado!', at=t + 0.3, pose='wave')
    t2 = t + 2.0
    R = 620
    steps = 16
    for i in range(1, steps + 1):
        a = math.pi * 0.25 + i * 2 * math.pi / steps * 0.95
        S.move('SA', NEMO[0] + math.cos(a) * R, NEMO[1] - 250 + math.sin(a) * R * 0.75, dur=0.22, at=t2 + (i - 1) * 0.22, e='lin')
        S.fx('splash', at=t2 + (i - 1) * 0.22, dur=0.6, x=NEMO[0] + math.cos(a) * R, y=NEMO[1] + 250 + math.sin(a) * R * 0.75, size=0.8)
    S.sound('whoosh', at=t2); S.sound('whoosh', at=t2 + 1.4); S.sound('splash', at=t2 + 0.8)
    S.say('SA', '¡Yujuuu!', at=t2 + 0.6, expr='excited')
    t3 = t2 + steps * 0.22
    S.move('SA', sx, sy, dur=0.5, at=t3, e='out', rot=0)
    S.rope('nSA2', ('SA', -1), node('SA'), at=t3 + 0.5, sag=30, color='#ffd43b')
    S.anim('net', 'rot', 0, 1.0, at=t3 + 0.5)
    S.sound('knot', at=t3 + 0.5); S.fx('sparkle', at=t3 + 0.5, dur=0.8, x=node('SA')[0], y=node('SA')[1])
    S.t = t3 + 1.0
    S.cam(sx, sy - 40, 0.95, dur=0.4)
    S.say('SA', '¡Atado! ¡Os dije que navegar de lado servía para algo!', expr='proud', pose='arms_up')
    for w in ('EU', 'AS', 'OC'): S.expr(w, 'happy')
    S.cam(*face('EU', 1.3), dur=0.3)
    S.say('EU', '¡Increíble! ¡Nadie se mueva!', expr='happy')
    t = S.t
    S.cam(*face('NA', 1.3), dur=0.4, at=t)
    S.set('NA', 'tremble', 4.0, at=t); S.expr('NA', 'worried', t)
    S.say('NA', '¡No me muevo! ¡Estoy quietísimo! ¡Nunca he estado tan quieto!', at=t + 0.5)
    S.cam(*WIDE, dur=0.6)
    S.wait(0.3)
    return S

def sc26_oceania():
    S = new('26_oceania', bg='ocean_dark', music='tension')
    surface(S, 540)
    run_timer(S, 540, 0, 400)
    for w in ALL: S.expr(w, 'worried')
    ropes(S)
    S.show('AN', 0); S.place('AN', NEMO[0], NEMO[1] + 60, 0.2, expr='determined', arms='holdR')
    S.prop('cr', 'crystal', 0, 0, scale=1.6, layer=2); S.attach('cr', 'AN', 1); S.set('cr', 'glow', 1.0)
    S.cam(-900, 420, 0.7)
    S.move('AN', *AT_NEMO['AN'], dur=1.4, at=0.2, e='out', scale=1.0); S.fx('splash', at=0.4, dur=1.0, x=NEMO[0], y=NEMO[1], size=1.8); S.sound('splash_big', at=0.4)
    S.t = 1.6
    for w in ('EU', 'NA', 'AS', 'OC', 'SA'): S.expr(w, 'excited')
    S.say('SA', '¡La tiene!', expr='excited', pose='arms_up')
    S.say('AN', 'Colocando la pieza.', expr='determined')
    t = S.t
    sx = NEMO[0] + 0.45 * 250 * math.cos(-math.pi / 2 + 6 * 2 * math.pi / 7); sy = NEMO[1] + 0.45 * 250 * math.sin(-math.pi / 2 + 6 * 2 * math.pi / 7)
    ax0, ay0 = AT_NEMO['AN']
    S.move('AN', ax0 - 150, ay0 - 60, dur=0.8, at=t)
    T = t + 1.0
    S.fx('shock', at=T, dur=0.7, x=sx, y=sy, size=0.8, color=(0.5, 0.9, 1)); S.sound('zap', at=T); S.shake(14, 0.5, at=T)
    S.move('AN', ax0, ay0, dur=0.3, at=T, e='out'); S.expr('AN', 'shocked', T)
    S.t = T + 0.6
    S.cam(-700, 650, 1.0, dur=0.3)
    S.say('AN', '¡No encaja! ¡El reinicio no se detiene!', expr='scared')
    S.cam(*face('EU', 1.3), dur=0.3)
    S.say('EU', '¡Pero si lo hemos hecho todo según el plan!', expr='scared', pose='panic')
    S.wait(0.4)
    S.cam(*face('OC', 1.3), dur=0.4)
    S.say('OC', 'Ese es el problema.', expr='thinking')
    t = S.t
    for w in ('EU', 'NA', 'AS', 'SA', 'AN'): S.look(w, 'OC', t)
    S.cue('reveal', at=t)
    S.wait(0.8)
    S.say('OC', 'El plan es volver a ponernos donde estábamos.', expr='neutral')
    S.say('OC', 'Pero el mecanismo no quiere que estemos donde estábamos.', expr='thinking')
    S.say('OC', 'Quiere que estemos bien.', expr='happy')
    S.cam(*face('EU', 1.3), dur=0.3)
    S.say('EU', '¿Y eso qué significa?', expr='thinking')
    S.cam(*face('OC', 1.2), dur=0.3)
    S.say('OC', 'Que dejemos de intentar volver al mapa de antes. Que cada uno busque un sitio donde esté a gusto.', expr='neutral')
    S.say('OC', 'Cerca... pero no encima.', expr='smug')
    S.cam(*WIDE, dur=0.8)
    S.n('Oceanía, que había pasado el día entero intentando no participar, acababa de tener la mejor idea del día.')
    S.cam(*face('AS', 1.2), dur=0.3)
    S.say('AS', 'Aflojo la red.', expr='determined')
    t = S.t
    S.cam(*WIDE, dur=0.6, at=t)
    S.cue('calm', at=t)
    for w in ('EU', 'NA', 'AS', 'OC'):
        S.move(w, *FINAL[w], dur=3.5, at=t + 0.3, e='io'); S.anim(w, 'rot', 0, 2.0, at=t + 0.3)
        S.expr(w, 'happy', t + 1.0)
        S.end_rope('n' + w, at=t + 0.2)
    S.end_rope('nSA', at=t + 0.2); S.expr('SA', 'happy', t + 1.0)
    S.anim('net', 'alpha', 0.35, 2.0, at=t)
    S.anim('mech', 'spin', 0.6, 3.0, at=t); S.anim('mech', 'glow', 1.4, 3.0, at=t)
    S.sound('harmony', at=t + 0.5)
    S.t = t + 4.0
    S.cam(-900, 500, 0.9, dur=0.5)
    S.say('AN', 'Se está calmando... Ahora sí.', expr='happy')
    t = S.t
    S.move('AN', ax0 - 150, ay0 - 60, dur=0.8, at=t)
    T = t + 1.0
    S.detach('cr', at=T); S.set('cr', 'x', sx, at=T); S.set('cr', 'y', sy, at=T); S.anim('cr', 'scale', 0.6, 0.3, at=T)
    S.set('cr', 'alpha', 0.0, at=T + 0.35)
    S.set('mech', 'lit', 7, at=T + 0.3)
    S.sound('click', at=T + 0.3); S.sound('chime', at=T + 0.4); S.flash(at=T + 0.3, dur=0.4, color=(0.6, 0.9, 1))
    S.fx('shock', at=T + 0.3, dur=1.2, x=NEMO[0], y=NEMO[1], size=1.6, color=(0.6, 0.95, 1))
    S.hud('timer', 140 - (T + 0.3), at=T + 0.3)
    S.set('mech', 'timer', 140 - (T + 0.3), at=T + 0.3)
    S.move('AN', ax0, ay0, dur=1.0, at=T + 0.5)
    S.t = T + 1.6
    S.cam(*WIDE, dur=0.6)
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'): S.expr(w, 'excited'); S.pose(w, 'arms_up')
    S.say('SA', '¡Lo hemos conseguido!', expr='excited')
    S.say('EU', '¡Siete de siete!', expr='happy', at=S.t - 0.2)
    S.wait(1.2)
    return S

def mid_final(S, timer, part_n=6, title='EL ÚLTIMO OBSTÁCULO'):
    part(S, part_n, title)
    S.bg('ocean_dark', at=0)
    web(S, w=22); S.crack('c2', C2, dur=0.01, at=0, width=40)
    for w in ('EU', 'NA', 'AS', 'OC'): S.place(w, *FINAL[w])
    S.place('SA', *AT_NEMO['SA']); S.place('AN', *AT_NEMO['AN']); S.place('AF', NEMO[0], NEMO[1] + 2000, hidden=True)
    S.set('SA', 'crystal', False)
    mech(S, timer=timer, glyph=0, lit=7, spin=0.6, scale=0.45)

def sc27_obstaculo():
    S = new('27_obstaculo', bg='ocean_dark', music='silence', fade_in=0.0)
    T0 = 112
    mid_final(S, T0)
    S.hud('timer', T0)
    for w in ALL: S.expr(w, 'happy'); S.pose(w, 'arms_up')
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100)
    S.cam(*WIDE)
    S.wait(0.8)
    t = S.t
    S.sound('beep', at=t); S.sound('beep', at=t + 0.6); S.sound('beep', at=t + 1.2)
    S.prop('redlight', 'glowpoint', ATL[0], ATL[1], layer=0, scale=1.4)
    S.banner('PARTE 6', 'EL ÚLTIMO OBSTÁCULO', color='#c92a2a', at=t + 0.2, dur=2.4)
    S.t = t + 2.8
    S.cue('tension', at=S.t)
    S.hud('timer', T0, at=S.t); S.hud('timer', T0 - 100, at=S.t + 100, dur=100)
    S.anim('mech', 'spin', 3.0, 1.0, at=S.t)
    S.sound('clock', at=S.t)
    for w in ALL: S.expr(w, 'shocked', S.t); S.pose(w, 'idle', S.t)
    S.cam(-700, 650, 1.0, dur=0.3)
    S.say('AN', '¿Por qué sigue contando?', expr='scared')
    t = S.t
    S.cam(*WIDE, dur=0.5, at=t)
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'):
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (ATL[0] - x) * 0.12, y + (ATL[1] - y) * 0.12, dur=12, at=t, e='in')
        S.set(w, 'tremble', 3.0, at=t)
    S.sound('rumble', at=t)
    S.say('EU', '¡Nos estamos juntando otra vez! ¡Y nadie está tirando!', expr='scared', pose='panic')
    t = S.t
    S.cam(S.get('AS', 'x', t), S.get('AS', 'y', t), 1.0, dur=0.5, at=t)
    S.say('AS', 'Un momento...', at=t + 0.4, expr='thinking', look=(-1, 0.6))
    S.t += 0.3
    return S

def sc27b_maquina():
    S = OLD.sc27b_maquina(); return S

def sc27c_soltar():
    S = new('27c_soltar', bg='ocean_dark', music='tension', fade_in=0.0)
    T0 = 92
    mid_final(S, T0)
    S.hud('timer', T0); S.hud('timer', T0 - 120, at=120, dur=120)
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'):
        x, y = S.get(w, 'x', 0), S.get(w, 'y', 0)
        S.place(w, x + (ATL[0] - x) * 0.12, y + (ATL[1] - y) * 0.12, expr='scared', tremble=3.0)
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100)
    S.prop('redlight', 'glowpoint', ATL[0], ATL[1], layer=0, scale=1.4)
    S.cam(*WIDE)
    S.ac(True)
    S.say('SA', '¡TE LO DIJE! ¡Pregunté si alguien la había apagado!', expr='angry', pose='arms_up', at=0.2)
    S.say('AS', '¡Estaba hundida! ¡Era difícil de ver!', expr='guilty', pose='shrug')
    S.say('EU', '¡Pues apágala!', expr='furious')
    S.say('AS', '¡Está a cuatro mil metros! ¡El Buzotrón no llegaría a tiempo!', expr='scared')
    S.ac(False)
    t = S.t
    S.cam(-700, -150, 0.6, dur=0.5, at=t)
    S.rope('main', ('NA', -1), NEMO, at=t, sag=0, color='#ffd43b')
    S.pose('NA', 'pullR', t); S.expr('NA', 'determined', t)
    nx, ny = S.get('NA', 'x', t), S.get('NA', 'y', t)
    S.move('NA', nx - 60, ny - 40, dur=1.5, at=t, e='out')
    S.sound('rope', at=t)
    S.say('NA', '¡Yo lo sujeto! ¡Tranquilos, yo controlo esto!', at=t + 0.2, pose='pull')
    t = S.t
    S.crack('m1', [NEMO, (NEMO[0] + 250, NEMO[1] - 300), (NEMO[0] + 400, NEMO[1] - 650)], dur=1.0, at=t, width=26, style='ice')
    S.crack('m2', [NEMO, (NEMO[0] - 200, NEMO[1] - 250), (NEMO[0] - 350, NEMO[1] - 500)], dur=1.0, at=t + 0.3, width=22, style='ice')
    S.sound('crack', at=t); S.shake(12, 0.8, at=t)
    S.cam(-900, 300, 0.7, dur=0.4, at=t)
    S.say('AN', '¡Para! ¡Estás tirando del mecanismo! ¡Lo empeoras!', expr='scared', at=t + 0.3)
    S.wait(0.2)
    S.ac(True)
    S.say('AS', '¡Esperad! ¡Todavía tengo el mando!', expr='excited', pose='holdR')
    S.say('AS', 'La rueda va de menos cien a más cien. Si la pongo al revés, en vez de juntarnos... nos separará un poco.', expr='thinking')
    S.say('AS', 'Pero si alguien tira del cable principal mientras lo invierto, la red se rompe.', expr='worried')
    S.ac(False)
    t = S.t
    for w in ('EU', 'AS', 'OC', 'SA', 'AN'): S.look(w, 'NA', t)
    S.cam(S.get('NA', 'x', t), S.get('NA', 'y', t) + 30, 1.25, dur=1.0, at=t)
    S.cue('silence', at=t)
    S.sound('heartbeat', at=t + 0.4); S.sound('heartbeat', at=t + 1.4)
    S.wait(1.6)
    S.ac(True)
    S.say('EU', 'Suéltalo.', expr='neutral')
    S.say('NA', 'Si lo suelto... ya no controlo nada.', expr='sad')
    S.say('EU', 'Exacto.', expr='happy')
    S.ac(False)
    t = S.t
    S.cam(S.get('NA', 'x', t), S.get('NA', 'y', t) + 30, 1.3, dur=0.4, at=t)
    S.wait(1.0)
    S.expr('NA', 'sad'); S.wait(0.6)
    t = S.t
    S.end_rope('main', at=t); S.pose('NA', 'idle', t); S.set('NA', 'tremble', 0.0, at=t)
    S.sound('release', at=t)
    S.expr('NA', 'neutral', t + 0.4)
    S.wait(1.0)
    S.say('NA', 'Todo tuyo, Asia.', expr='proud')
    S.cam(S.get('AS', 'x', S.t), S.get('AS', 'y', S.t) + 30, 1.3, dur=0.6)
    S.say('AS', '¿Y si lo vuelvo a estropear?', expr='worried', look=(0, 0.6))
    S.cam(S.get('EU', 'x', S.t), S.get('EU', 'y', S.t) + 30, 1.6, dur=0.4)
    S.say('EU', 'Entonces lo arreglamos juntos.', expr='neutral')
    S.wait(0.6)
    S.cue('finale')
    S.cam(S.get('AS', 'x', S.t), S.get('AS', 'y', S.t) + 30, 1.4, dur=0.4)
    S.say('AS', 'Menos cien.', expr='determined', pose='holdR')
    t = S.t
    S.anim('remote', 'power', -100, 0.8, at=t)
    S.sound('power_down', at=t)
    S.t = t + 0.9
    S.direct()
    return S

def sc27d_inversion():
    S = OLD.sc27d_inversion(); return S

def sc27e_final():
    S = new('27e_final', bg='ocean_dark', music='finale', fade_in=0.0)
    mid_final(S, 11)
    S.hud('timer', 11)
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'):
        x, y = S.get(w, 'x', 0), S.get(w, 'y', 0)
        S.place(w, x + (ATL[0] - x) * 0.12, y + (ATL[1] - y) * 0.12, expr='worried', tremble=2.0)
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', -100)
    S.crack('m1', [NEMO, (NEMO[0] + 250, NEMO[1] - 300), (NEMO[0] + 400, NEMO[1] - 650)], dur=0.01, at=0, width=26, style='ice')
    S.crack('m2', [NEMO, (NEMO[0] - 200, NEMO[1] - 250), (NEMO[0] - 350, NEMO[1] - 500)], dur=0.01, at=0, width=22, style='ice')
    S.cam(*WIDE)
    fin = dict(FINAL); fin['SA'] = AT_NEMO['SA']; fin['AN'] = AT_NEMO['AN']
    for w in ('EU', 'NA', 'AS', 'OC', 'SA', 'AN'):
        S.move(w, *fin[w], dur=6.0, at=0.3, e='out'); S.set(w, 'tremble', 0.0, at=3.0)
    S.anim('m1', 'open', 0.0, 4.0, at=0.5); S.anim('m2', 'open', 0.0, 4.0, at=0.5)
    for i in range(10):
        tt = 0.4 + i * (0.45 + i * 0.07)
        S.hud('timer', max(1, 11 - i - 1), at=tt)
        S.sound('tick', at=tt, gain=0.8)
    S.anim('mech', 'spin', 0.0, 6.0, at=0.5)
    S.cam(-200, 100, 0.56, dur=6.0, at=0.3)
    S.t = 8.4
    S.cue('silence', at=S.t - 0.4)
    S.stamp('00:00:01', 960, 540, at=S.t, dur=2.4, size=130, color='#ffffff', rot=0)
    S.wait(2.6)
    S.sound('harmony', at=S.t)
    for w in ALL: S.expr(w, 'surprised', S.t)
    S.wait(0.6)
    S.cam(-700, 650, 1.0, dur=0.4)
    S.say('AN', 'Se ha parado.', expr='happy')
    S.wait(0.5)
    S.cam(*face('AS', 1.3), dur=0.4)
    S.say('AS', 'Y ahora...', expr='smug', pose='holdR')
    t = S.t
    S.sound('click', at=t + 0.2)
    S.say('AS', '...apagado.', at=t + 0.4, expr='proud')
    S.t = t + 1.6
    t = S.t
    S.cam(NEMO[0], NEMO[1] - 100, 0.9, dur=0.4, at=t)
    S.show('AF', t); S.place('AF', NEMO[0], NEMO[1], 0.2, expr='tired')
    S.move('AF', *AT_NEMO['AF'], dur=0.8, at=t, e='out', scale=0.85); S.fx('splash', at=t + 0.4, dur=1.0, x=NEMO[0], y=NEMO[1], size=1.6)
    S.sound('splash', at=t + 0.4)
    S.set('AF', 'tremble', 3.0, at=t); S.pose('AF', 'grab', t)
    S.t = t + 1.1
    S.say('AF', '¿Ya... puedo soltarlo?', expr='tired')
    S.cam(*face('EU', 1.4), dur=0.3)
    S.say('EU', 'Ya puedes soltarlo.', expr='happy')
    S.set('AF', 'tremble', 0.0, at=S.t); S.pose('AF', 'tired', S.t)
    S.cam(*face('SA', 1.1), dur=0.3)
    S.say('SA', '¡Y por fin alguien apaga esa máquina!', expr='excited', pose='arms_up')
    t = S.t
    S.cam(*WIDE, dur=0.6, at=t)
    for w in ALL: S.expr(w, 'laugh', t); S.pose(w, 'arms_up', t + random.random() * 0.3)
    S.sound('cheer', at=t)
    S.cue('ending', at=t)
    S.wait(2.2)
    S.fade_out = 0.8
    return S

# ------------------------------------------------------------------ PARTE 7
def base7(S):
    part(S, 7, 'EL NUEVO MAPA')
    S.bg('ocean_dawn', at=0)
    S.set('scene', 'tint', (1.0, 0.62, 0.3, 0.16))
    S.set('scene', 'ghosts', False)
    place_set(S, FINAL)
    for w in ALL: S.expr(w, 'happy')
    mech(S, timer=None, lit=7, spin=0.2, scale=0.3, alpha=0.35, glyph=0)

def sc28_amanecer():
    S = new('28_amanecer', bg='ocean_dawn', music='ending', fade_in=1.0)
    base7(S)
    S.expr('AF', 'tired')
    S.cam(0, 0, 0.5); S.cam(0, 0, 0.56, dur=12, e='io')
    S.banner('PARTE 7', 'EL NUEVO MAPA', color='#f59f00', at=0.4)
    S.wait(3.2)
    S.n('Y así terminó el día en que la Tierra se rompió.')
    S.n('La pieza volvió a su sitio. El mecanismo volvió a dormir.')
    S.n('Y la máquina que nadie había apagado, por fin, estaba apagada.')
    S.n('El mundo no quedó como antes. Quedó... distinto.')
    S.ac(True)
    S.say('AF', '¿Y ahora qué? ¿Nos quedamos así?', expr='neutral')
    S.say('AN', 'El mecanismo está tranquilo. Mientras nadie empuje a nadie.', expr='happy')
    S.say('NA', 'Nadie va a empujar a nadie.', expr='neutral', look='EU')
    S.say('EU', '¿Eso es una promesa?', expr='thinking', look='NA')
    S.say('NA', 'Es un plan.', expr='smug')
    S.wait(0.4)
    S.say('EU', '...Me gusta tu plan.', expr='happy')
    S.ac(False)
    t = S.t
    S.cam(-250, -560, 0.75, dur=0.6, at=t)
    S.move('EU', FINAL['EU'][0] - 60, FINAL['EU'][1], dur=0.8, at=t); S.move('NA', FINAL['NA'][0] + 60, FINAL['NA'][1], dur=0.8, at=t)
    S.pose('EU', (180, 5, 65, -25), t + 0.6); S.pose('NA', (115, 25, -5, -5), t + 0.6)
    S.sound('pop', at=t + 0.9, gain=0.5)
    S.wait(1.4)
    t = S.t
    S.cam(*face('AS', 1.0), dur=0.8, at=t)
    S.prop('plaque', 'plaque', FINAL['AS'][0] + 380, FINAL['AS'][1] + 380, scale=1.4, layer=2, text='AQUÍ NO SE\nTOCA NADA', w=360, at=t + 0.8)
    S.set('plaque', 'alpha', 0, 0); S.set('plaque', 'alpha', 1, at=t + 0.8)
    S.sound('pop', at=t + 0.8)
    S.wait(1.0)
    S.ac(True)
    S.say('AS', 'He hecho una placa conmemorativa.', expr='proud', pose='present')
    S.say('OC', 'Por fin un invento tuyo que me gusta.', expr='smug')
    S.say('AS', 'No es un invento. Es una placa.', expr='annoyed')
    S.say('OC', 'Por eso.', expr='smug')
    S.wait(0.6)
    S.say('AN', 'Gracias por devolver la pieza.', look='SA', expr='happy')
    S.say('SA', 'Gracias por no decir que fue todo culpa mía.', expr='happy')
    S.say('AN', 'Fue todo culpa tuya.', expr='mystery')
    S.wait(0.4)
    S.say('SA', '...Vale. Justo.', expr='guilty')
    S.ac(False)
    t = S.t
    S.cam(-100, 400, 0.75, dur=0.4, at=t)
    S.set('AN', 'scarf_up', False, at=t); S.expr('AN', 'laugh', t); S.expr('SA', 'laugh', t)
    S.wait(1.2)
    S.cam(*(FINAL['AN'][0], FINAL['AN'][1] + 10, 1.3), dur=0.8)
    S.say('AN', 'Por cierto... ya no estoy al fondo del mapa.', expr='surprised', look=(0, -1))
    S.say('AN', 'Se está bien aquí en medio.', expr='happy')
    S.cam(0, 0, 0.53, dur=1.2)
    S.n('Siete continentes. Un mapa nuevo. Y, por una vez, ninguno tenía prisa por irse a ninguna parte.')
    S.wait(1.0)
    S.direct()
    return S

def sc28b_epilogo():
    S = new('28b_epilogo', bg='ocean_dawn', music='ending', fade_in=0.0)
    base7(S)
    S.place('EU', FINAL['EU'][0] - 60, FINAL['EU'][1]); S.place('NA', FINAL['NA'][0] + 60, FINAL['NA'][1])
    S.set('AN', 'scarf_up', False)
    S.cam(1050, -150, 0.7)
    S.n('El nuevo mapa tenía sus cosas buenas.', at=0.3)
    S.say('AS', 'Hola, vecina. ¿Quieres ver mi nuevo invento?', expr='excited', look='OC')
    S.say('OC', 'No.', expr='sleepy')
    S.say('AS', 'Es una máquina que...', expr='excited')
    S.say('OC', 'No.')
    S.cam(-200, 0, 0.7, dur=0.8)
    S.n('Y algunas cosas muy, muy buenas.')
    t = S.t
    S.move('AF', FINAL['AF'][0] - 40, FINAL['AF'][1], dur=0.5, at=t); S.move('SA', FINAL['SA'][0] + 40, FINAL['SA'][1], dur=0.5, at=t)
    S.pose('AF', 'wave', t + 0.4); S.pose('SA', 'wave', t + 0.4)
    S.sound('clap', at=t + 0.55); S.fx('sparkle', at=t + 0.55, dur=0.8, x=-200, y=-20)
    S.t = t + 0.8
    S.say('SA', '¡Vecinos otra vez!', expr='excited')
    S.say('AF', 'Como hace doscientos millones de años.', expr='happy')
    S.cam(-250, -560, 0.75, dur=0.8)
    S.say('EU', '¿Qué haces?', look='NA', expr='thinking')
    S.say('NA', 'Nada. Estoy practicando.', expr='proud', look=(0, -0.3))
    S.say('EU', '¿Practicando qué?', expr='thinking')
    S.say('NA', 'No hacer nada. Se me da cada vez mejor.', expr='smug')
    S.cam(0, 0, 0.53, dur=0.8)
    S.wait(1.0)
    return S

def sc29_gag():
    S = new('29_gag', bg='ocean_dawn', music='ending', fade_in=0.0)
    base7(S)
    S.place('EU', FINAL['EU'][0] - 60, FINAL['EU'][1]); S.place('NA', FINAL['NA'][0] + 60, FINAL['NA'][1])
    for w in ('OC', 'AF'): S.expr(w, 'sleepy')
    S.prop('coco', 'coconut', 0, 0, scale=1.8, ice=False); S.attach('coco', 'SA', 1)
    S.place('SA', *FINAL['SA'], arms='holdR')
    S.set('AN', 'scarf_up', False)
    S.cam(0, 0, 0.53)
    S.wait(1.8)
    t = S.t
    S.cue('silence', at=t)
    S.sound('crack', at=t)
    for w in ALL: S.expr(w, 'shocked', t + 0.1); S.mark(w, '!', at=t + 0.1, dur=0.8)
    S.wait(1.0)
    S.cam(*face('NA', 1.1), dur=0.3)
    S.say('NA', '¡HA SIDO ASIA!', expr='furious', pose='pointR', look='AS')
    S.cam(*face('AS', 1.1), dur=0.3)
    S.say('AS', '¡¿OTRA VEZ?!', expr='furious', pose='arms_up')
    t = S.t
    sx, sy = FINAL['SA']
    S.cam(sx + 150, sy - 20, 1.5, dur=0.6, at=t)
    S.prop('coco', 'coconut', 0, 0, scale=1.8, ice=True, at=t)
    S.sound('ice_clink', at=t + 0.6)
    S.wait(1.0)
    S.say('SA', '¿Alguien quiere hielo?', expr='happy')
    t = S.t
    for w in ALL:
        if w != 'SA': S.look(w, 'SA', t)
    S.sound('hum', at=t, gain=0.6)
    S.wait(1.6)
    S.cam(*(FINAL['AN'][0], FINAL['AN'][1] + 10, 1.3), dur=0.5)
    S.set('AN', 'scarf_up', True, at=S.t)
    S.say('AN', '...¿De dónde has sacado eso?', expr='mystery')
    S.wait(0.5)
    S.cam(sx + 150, sy - 20, 1.5, dur=0.3)
    S.say('SA', '...Por ahí abajo.', expr='guilty')
    S.wait(0.3)
    S.set('scene', 'black', 1.0, at=S.t)
    S.sound('hit', at=S.t)
    S.wait(0.6)
    return S

def sc29b_resumen():
    S = new('29b_resumen', bg='ocean', music='ending', fade_in=0.5)
    S.set('scene', 'noui', True); S.set('scene', 'ghosts', False)
    place_set(S, FINAL)
    for w in ALL: S.expr(w, 'happy')
    S.prop('summary', 'summary', 0, 0, scale=1.0 / 0.53, layer=3, rows=[
        ('Grietas abiertas', 'muchísimas'), ('Planes de Europa', '3 (el bueno, el tercero)'), ('Veces que culparon a Asia', '6'),
        ('Iceberg confundido con la pieza', '1'), ('Piezas perdidas', '1 (dos veces)'), ('Máquinas apagadas', '1 (por fin)'),
        ('Tiempo restante al final', '00:00:01')], title='EL DÍA QUE LA TIERRA SE ROMPIÓ')
    S.set('summary', 'prog', 0.0); S.anim('summary', 'prog', 1.0, 6.0, at=0.4, e='lin')
    for i in range(7): S.sound('pop', at=0.4 + i * 0.85, gain=0.5)
    S.cam(0, 0, 0.53)
    S.wait(9.5)
    return S

def sc30_fin():
    S = OLD.sc30_fin()
    from engine import body_bbox
    for w in ALL:
        b = body_bbox(w); k = min(760.0 / (b[2] - b[0]), 460.0 / (b[3] - b[1]))
        tr = S.tracks[(w, 'scale')]
        tr.keys = [(t, k, e) for (t, v, e) in tr.keys]
        for kk in ('x', 'y'):
            pass
    return S

SCENES = [sc22_plan, sc22b_noche, sc23_preparativos, sc24_red, sc24b_africa, sc24c_antartida, sc25_fallo, sc26_oceania,
          sc27_obstaculo, sc27b_maquina, sc27c_soltar, sc27d_inversion, sc27e_final, sc28_amanecer, sc28b_epilogo, sc29_gag, sc29b_resumen, sc30_fin]
