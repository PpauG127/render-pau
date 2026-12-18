# -*- coding: utf-8 -*-
"""Mapamundi: prólogo, título, Parte 1 y Parte 2."""
from map_common import *

def sc01_hook():
    S = new('01_hook', music='mystery', fade_in=0.8)
    home(S)
    S.cam(*WIDE); S.cam(20, 30, 0.56, dur=1.5, e='lin')
    S.prop('coco', 'coconut', 0, 0, scale=1.8); S.attach('coco', 'SA', 1)
    S.place('SA', *HOME['SA'], expr='happy', arms='holdR')
    S.place('OC', *HOME['OC'], expr='sleepy'); S.place('AN', *HOME['AN'], expr='mystery'); S.place('AS', *HOME['AS'], expr='sleepy')
    S.hud('integ', 100)
    S.mark('OC', 'zzz', at=0.3, dur=1.6)
    S.sound('waves', at=0, gain=0.6)
    S.wait(1.5)
    t = S.t
    S.sound('crack_big', at=t); S.shake(18, 0.9, at=t)
    S.crack('c1', C1, dur=1.4, width=34)
    S.hud('integ', 91, at=t + 0.3, dur=1.0)
    for k in ALL:
        if k != 'AN': S.expr(k, 'shocked', t + 0.1)
    for k in ('EU', 'NA', 'AS', 'AF'): S.mark(k, '!', at=t + 0.15, dur=0.9)
    S.move('SA', *SA_DRIFT, dur=9, at=t + 0.4, e='lin')
    S.wait(0.7)
    S.cam(-600, 120, 1.15, dur=0.6)
    S.say('SA', '¡Eh! ¡EH! ¡Que me voy! ¡Que me voy sola!', expr='scared', pose='panic')
    S.cam(*WIDE, dur=0.8)
    S.n('Esto es la Tierra. O lo que queda de ella, más o menos, a las siete y cuarto de la mañana.')
    S.ac(True)
    S.say('EU', '¡Calma! Que nadie toque nada. Hay una explicación lógica para esto.', expr='worried', pose='present')
    S.say('NA', 'Claro que la hay. Se llama Asia.', expr='angry', pose='pointR', look='AS')
    S.say('AS', '¿Yo? ¡Si estaba durmiendo!', expr='shocked', pose='arms_up')
    S.say('NA', 'Exactamente lo que diría alguien culpable.', expr='smug', pose='hips')
    S.ac(False)
    S.pose('AS', 'idle'); S.expr('AS', 'annoyed')
    t = S.wait(0.3)
    S.sound('rumble', at=t); S.shake(6, 1.2, at=t)
    S.cam(*WIDE, dur=0.8, at=t + 0.3)
    t2 = t + 1.1
    S.sound('crack_big', at=t2); S.sound('boom', at=t2 + 0.2, gain=0.8)
    S.shake(30, 1.4, at=t2); S.flash(at=t2, dur=0.25)
    S.crack('c2', C2, dur=1.8, width=50, at=t2)
    S.hud('integ', 74, at=t2 + 0.3, dur=1.5)
    for k in ALL:
        if k != 'AN': S.expr(k, 'scared', t2); S.pose(k, 'panic', t2)
    S.t = t2 + 0.3
    S.say('EU', '¡¿Y ESA?!', at=S.t, expr='scared')
    S.say('AF', '¡Agarraos a algo!', at=S.t + 0.5, expr='scared')
    S.wait(2.2)
    S.cue('silence')
    for k in ALL:
        if k != 'AN': S.pose(k, 'idle')
    S.cam(*face('AN', 1.5), dur=3.0)
    S.look('AN', (-0.9, -0.5))
    S.wait(1.6)
    S.expr('AN', 'surprised')
    S.say('AN', 'Eso no debería estar pasando...', gap=0.7)
    S.say('AN', '...otra vez.', gap=0.9)
    S.cam(*WIDE, dur=0.7)
    for k in ALL:
        if k != 'AN': S.look(k, 'AN'); S.expr(k, 'surprised')
    S.sound('pop', gain=0.5)
    S.wait(0.8)
    S.ac(True)
    S.say('EU', '¿Cómo que «otra vez»?', expr='surprised')
    S.ac(False)
    S.cam(*face('AN', 1.5), dur=0.4)
    S.wait(1.0)
    S.expr('AN', 'mystery'); S.look('AN', (0.9, 0.2))
    S.say('AN', '...Nada.', gap=0.8)
    S.ac(True)
    S.say('OC', 'Genial. El único que sabe algo es el único que nunca habla.', expr='annoyed', pose='cross')
    S.wait(0.4)
    S.direct()
    return S

def sc02_title():
    S = new('02_title', music='title', fade_in=0.0)
    home(S); S.place('SA', *SA_DRIFT)
    S.cam(0, 0, 0.5); S.cam(0, 0, 0.56, dur=6.0, e='lin')
    cracks_base(S, ('c1', 'c2'))
    for k in ALL: S.expr(k, 'worried')
    S.set('scene', 'noui', True)
    S.sound('boom', at=0.15)
    S.fx('title', at=0.1, dur=6.0, crack=True, lines=[('LA TIERRA', 120, '#ffffff'), ('SE ESTÁ ROMPIENDO', 120, '#f7c325'),
                                                   ('y los continentes tienen 24 horas para salvarla', 40, '#ffffff')])
    S.wait(6.2)
    S.tail = 0.0
    return S

# ------------------------------------------------------------------ PARTE 1
def base1(S, integ=74, sa=True, table=True):
    part(S, 1, 'EL CAOS'); S.hud('integ', integ)
    home(S)
    if sa: S.place('SA', *SA_DRIFT)
    cracks_base(S, ('c1', 'c2'))
    if table: S.prop('table', 'table', TABLE[0], TABLE[1], scale=1.3, layer=2)

def sc03_reunion():
    S = new('03_reunion', music='comedy')
    base1(S)
    S.banner('PARTE 1', 'EL CAOS', color='#e0333c', at=0.2)
    S.prop('clip', 'clipboard', 0, 0, scale=1.4); S.attach('clip', 'EU', -1)
    S.cam(*WIDE)
    S.wait(2.9)
    S.n('Primera regla de cualquier catástrofe: alguien tiene que convocar una reunión.')
    t = S.t
    S.cam(-60, -500, 1.0, dur=1.2, at=t)
    S.move('EU', 160, -560, dur=1.6, at=t, e='out')
    S.n('Y ese alguien, siempre, es Europa.')
    S.sound('knock'); S.pose('EU', 'holdL', dur=0.2)
    S.ac(True)
    S.say('EU', '¡Reunión de emergencia! Orden del día. Uno: no rompernos.', expr='determined')
    S.say('EU', 'Dos: averiguar por qué nos rompemos. Tres: no rompernos más.', expr='proud')
    S.ac(False)
    t = S.t
    S.cam(-300, -520, 0.75, dur=0.5, at=t)
    S.sound('whoosh', at=t); S.move('NA', -680, -530, dur=0.55, at=t, e='out')
    S.fx('dust', at=t + 0.5, dur=0.8, x=-330, y=-330, size=1.4)
    S.wait(0.7)
    S.ac(True)
    S.say('NA', '¡Perfecto! Yo presido.', pose='hips', expr='proud')
    S.say('EU', 'Perdona. La reunión la he convocado yo.', expr='annoyed', look='NA')
    S.say('NA', 'Y yo he llegado primero. Así funciona el liderazgo.', expr='smug')
    S.say('EU', 'Así funciona la cola del supermercado.', expr='annoyed', pose='cross')
    S.ac(False)
    S.expr('NA', 'angry'); S.mark('NA', 'anger', dur=1.2)
    S.wait(0.4)
    t = S.t
    S.cam(*WIDE, dur=1.6, at=t)
    S.n('Mientras discutían, los continentes seguían separándose a unos dos metros por minuto.', at=t + 0.2)
    for k in ALL:
        x, y = S.get(k, 'x', t), S.get(k, 'y', t)
        S.move(k, x + (x - 0) * 0.04, y + (y + 100) * 0.04, dur=7, at=t, e='lin')
    S.n('Que, para un continente, es básicamente ir en moto.')
    S.expr('EU', 'surprised'); S.expr('NA', 'surprised')
    S.wait(0.6)
    S.direct()
    return S

def sc04_asia_oceania():
    S = new('04_asia_oceania', music='comedy')
    base1(S)
    S.place('EU', 160, -560); S.place('NA', -680, -530)
    S.ac(True)
    S.wait(0.3)
    t = S.t
    S.sound('whoosh', at=t); S.anim('AS', 'y', HOME['AS'][1] - 120, 0.3, at=t, e='out'); S.anim('AS', 'y', HOME['AS'][1], 0.3, at=t + 0.3, e='in')
    S.sound('thud', at=t + 0.6); S.shake(8, 0.4, at=t + 0.6)
    S.cam(*face('AS'), dur=0.4, at=t)
    S.wait(0.9)
    S.say('AS', 'No necesitamos una reunión. Necesitamos ingeniería.', pose='present', expr='excited')
    S.say('AS', 'Dadme diez minutos y os lo arreglo.', pose='arms_up', expr='excited')
    S.place('OC', *HOME['OC'], expr='sleepy', rot=-14, arms='cross')
    S.say('OC', 'La última vez que dijiste «diez minutos», inventaste un paraguas que llovía por dentro.')
    S.say('AS', '¡Era un prototipo!', expr='angry', pose='arms_up')
    S.say('EU', 'Oceanía, ¿vienes a la reunión o no?', expr='neutral', look=(1, 0.5))
    S.ac(False)
    t = S.t
    S.cam(700, -100, 0.62, dur=1.4, at=t, e='io')
    S.cam(*face('OC', 1.2), dur=0.9, at=t + 1.4)
    S.n('Oceanía, efectivamente, estaba en la otra punta del mapa.', at=t + 0.1)
    S.t = max(S.t, t + 2.4)
    S.say('OC', 'Yo paso. Estoy en la otra punta del mapa.', look=(-1, -0.4))
    S.say('OC', 'Lo que se rompa por ahí, que se rompa por ahí.', then='sleepy')
    S.wait(0.8)
    t = S.t
    S.sound('crack', at=t); S.shake(10, 0.5, at=t)
    S.crack('c_oc', [(1450, 50), (1520, 250), (1600, 420), (1700, 620)], dur=0.5, width=26, at=t)
    S.expr('OC', 'shocked', t + 0.05); S.anim('OC', 'rot', 0, 0.2, t + 0.05)
    S.mark('OC', '!', at=t + 0.1, dur=0.8); S.fx('sweatfly', at=t + 0.1, dur=0.6, who='OC')
    S.wait(1.6)
    S.say('OC', '...Vale. Lo que se rompa por aquí también me interesa.', expr='annoyed')
    t = S.t
    S.move('OC', HOME['OC'][0] - 60, HOME['OC'][1] - 20, dur=1.2, at=t)
    S.cam(*WIDE, dur=1.6, at=t)
    S.wait(1.8)
    S.direct()
    return S

def sc05_sudamerica():
    S = new('05_sudamerica', music='funky')
    base1(S, table=True)
    sx, sy = SA_DRIFT
    S.cam(sx + 100, sy + 60, 0.95)
    S.expr('SA', 'worried')
    S.wait(0.3)
    S.n('Mientras tanto, América del Sur llevaba un buen rato a la deriva.')
    S.n('Y había decidido que, si el océano iba a arrastrarla, al menos lo haría con estilo.')
    S.say('SA', '¡Modo barca! ¡Remo, remo, remo!', expr='determined', pose='swim')
    t = S.t
    for i in range(6):
        S.pose('SA', 'pullL' if i % 2 == 0 else 'pullR', at=t + i * 0.35, dur=0.15)
        S.fx('splash', at=t + i * 0.35, dur=0.8, x=sx + (-260 if i % 2 == 0 else 260), y=sy + 150, size=0.9)
        S.sound('splash', at=t + i * 0.35, gain=0.5)
    S.move('SA', sx - 160, sy, dur=2.1, at=t, e='lin')
    S.wait(0.4)
    S.n('Primer intento: remar. Resultado: marcha atrás.')
    S.expr('SA', 'annoyed'); S.pose('SA', 'idle')
    S.say('SA', '¿Y si giro muy rápido?', expr='excited')
    t = S.t
    S.sound('whoosh', at=t); S.sound('whoosh', at=t + 0.5)
    S.anim('SA', 'rot', 720, 1.4, at=t, e='io'); S.pose('SA', 'arms_up', at=t)
    S.set('SA', 'rot', 0, at=t + 1.45)
    S.expr('SA', 'dizzy', at=t + 1.4); S.fx('stars', at=t + 1.4, dur=2.4, who='SA')
    S.wait(1.6)
    S.n('Segundo intento: girar. Resultado: mareo.')
    S.wait(0.4)
    t = S.t
    S.prop('surf', 'surf', 0, 0, scale=2.4, layer=0, at=t)
    S.set('surf', 'alpha', 0, at=0); S.set('surf', 'alpha', 1, at=t)
    S.set('surf', 'attach', ('SA', 0, -40, 560), at=t)
    S.sound('pop', at=t)
    S.expr('SA', 'excited', t); S.pose('SA', 'wave', t)
    S.wait(0.3)
    S.say('SA', '¡Mirad! ¡Navego de lado!', expr='excited')
    t = S.t
    S.cam(-250, 40, 0.75, dur=1.8, at=t)
    S.move('SA', -320, 40, dur=1.8, at=t, e='in', rot=-10)
    for i in range(5):
        S.fx('splash', at=t + i * 0.35, dur=0.7, x=sx - 160 + i * 110, y=sy + 520, size=1.0)
    S.say('SA', '¡NAVEGO DE LADO!', at=t + 0.3, pose='arms_up')
    S.t = t + 1.8
    S.sound('hit', at=S.t); S.shake(18, 0.5); S.fx('stars', dur=1.5, who='AF')
    S.move('SA', -470, 70, dur=0.5, e='out', rot=0); S.move('AF', HOME['AF'][0] + 50, HOME['AF'][1], dur=0.4, e='out')
    S.anim('AF', 'x', HOME['AF'][0], 0.6, at=S.t + 0.6)
    S.expr('AF', 'annoyed', S.t); S.expr('SA', 'guilty', S.t)
    S.wait(0.8)
    S.ac(True)
    S.say('AF', '¿Puedes navegar de lado... lejos de mí?', pose='hips')
    S.say('SA', '¡Lo intento, pero no tengo frenos!', pose='shrug')
    S.ac(False)
    t = S.t + 0.3
    S.cam(-470 + 20, 70 - 210, 2.4, dur=0.9, at=t)
    S.set('SA', 'glow', 0.0, at=t); S.anim('SA', 'glow', 1.0, 0.5, at=t + 0.8); S.anim('SA', 'glow', 0.0, 0.6, at=t + 2.2)
    S.sound('ding', at=t + 0.9, gain=0.7)
    S.cam(*face('AN', 1.7), dur=0.5, at=t + 2.4)
    S.expr('AN', 'annoyed', t + 3.0); S.look('AN', (-0.9, -0.6), t + 2.4)
    S.sound('riser', at=t + 2.5, gain=0.35)
    S.t = t + 4.4
    S.direct()
    return S

def sc05b_teorias():
    S = new('05b_teorias', music='comedy')
    base1(S, integ=73)
    S.place('SA', -470, 70); S.place('EU', 160, -560); S.place('NA', -680, -530)
    S.prop('clip', 'clipboard', 0, 0, scale=1.4); S.attach('clip', 'EU', -1)
    S.cam(*WIDE)
    S.n('Mientras tanto, en la mesa de crisis, cada uno tenía su propia teoría.', at=0.3)
    S.ac(True)
    S.stamp('TEORÍA 1', 960, 160, at=S.t, dur=1.4, size=70, color='#ffffff', rot=-4)
    S.say('NA', 'Teoría número uno: Asia.', pose='pointR', look='AS')
    S.say('AS', '¡Deja de decir Asia!', expr='furious', pose='arms_up')
    S.stamp('TEORÍA 2', 960, 160, at=S.t, dur=1.4, size=70, color='#ffffff', rot=4)
    S.say('AS', 'Teoría número dos: fallo estructural del planeta. Material antiguo. Garantía caducada.', expr='thinking', pose='think')
    S.stamp('TEORÍA 3', 960, 160, at=S.t, dur=1.4, size=70, color='#ffffff', rot=-4)
    S.say('EU', 'Teoría número tres: falta de organización. Si cada placa tuviera un horario, esto no pasaría.', expr='proud', pose='holdL')
    S.stamp('TEORÍA 4', 960, 160, at=S.t, dur=1.4, size=70, color='#ffffff', rot=4)
    S.say('OC', 'Teoría número cuatro: la Tierra se ha cansado de nosotros.', expr='sleepy')
    S.say('EU', 'Eso no es una teoría.', expr='annoyed')
    S.say('OC', 'Es una sensación muy fuerte.', expr='smug')
    S.stamp('TEORÍA 5', 960, 160, at=S.t, dur=1.4, size=70, color='#ffffff', rot=-4)
    S.say('NA', 'Teoría número cinco: Asia otra vez, pero con más pruebas.', expr='proud', pose='hips')
    S.say('AS', '¡¿Qué pruebas?!', expr='furious', pose='arms_up')
    S.say('NA', 'Las estoy buscando.', expr='smug')
    S.ac(False)
    t = S.t + 0.2
    S.cam(*WIDE, dur=0.5, at=t)
    S.sound('crack', at=t + 0.4); S.shake(8, 0.4, at=t + 0.4)
    S.crack('ct', [(500, 50), (560, 300), (520, 520)], dur=0.6, at=t + 0.4, width=22)
    S.hud('integ', 72, at=t + 0.4, dur=0.5)
    S.n('Cinco teorías. Cero pruebas. Y una grieta nueva cada pocos minutos.', at=t + 0.8)
    S.wait(0.4)
    S.direct()
    return S

def sc06_patron():
    S = new('06_patron', music='comedy')
    base1(S, integ=72)
    S.crack('ct', [(500, 50), (560, 300), (520, 520)], dur=0.01, at=0, width=22)
    S.place('SA', -470, 70, expr='dizzy'); S.place('EU', 160, -560, expr='angry', arms='pointL'); S.place('NA', -680, -530, expr='angry', arms='pointR')
    S.place('AS', *HOME['AS'], expr='angry', arms='arms_up'); S.place('OC', *HOME['OC'], expr='annoyed')
    S.place('AF', *HOME['AF'], expr='thinking', arms='think')
    S.cam(-100, -420, 0.6)
    S.n('Y mientras todos hablaban a la vez...', at=0.2)
    S.say('EU', '¡Primero el plan y luego la acción!', at=0.4, pose='pointL')
    S.say('NA', '¡Primero el líder y luego el plan!', at=1.4, pose='pointR')
    S.say('AS', '¡Primero mi máquina y luego lo demás!', at=2.4)
    S.t = 4.6
    S.cam(*face('AF', 1.0), dur=1.2)
    S.n('...África hizo algo que nadie había hecho en toda la mañana: mirar.')
    S.say('AF', 'Eh. ¡EH! ¡Callaos un momento!', expr='determined', pose='arms_up')
    S.cue('silence'); S.sound('scratch')
    for k in ('EU', 'NA', 'AS', 'OC', 'SA'):
        S.expr(k, 'surprised'); S.look(k, 'AF')
    S.cam(*WIDE, dur=0.4)
    S.wait(1.0)
    S.cam(*face('AF', 1.0), dur=0.4)
    S.say('AF', 'Las grietas no van al azar. Mirad.', pose='pointL', expr='determined')
    S.cue('mystery')
    S.t += 0.2
    return S

def sc06b_mapa():
    S = new('06b_mapa', music='mystery', fade_in=0.2)
    base1(S, integ=72, table=False)
    S.place('SA', -470, 70)
    for k in ALL: S.expr(k, 'surprised')
    S.crack('ct', [(500, 50), (560, 300), (520, 520)], dur=0.01, at=0, width=22)
    S.crack('c3', C3, dur=0.01, at=0, width=30)
    S.cam(*WIDE)
    S.prop('dots', 'dots', 0, 0, layer=0, paths=[(C1[0], NEMO), (C2[0], NEMO), (C3[0], NEMO)])
    S.set('dots', 'prog', 0.0, 0); S.anim('dots', 'prog', 1.0, 2.0, at=0.4, e='lin')
    S.prop('nemo', 'glowpoint', NEMO[0], NEMO[1], layer=0, scale=1.6, label='¿?')
    S.set('nemo', 'alpha', 0, 0); S.anim('nemo', 'alpha', 1, 0.5, at=2.2)
    S.sound('riser', at=0.4, gain=0.7); S.sound('ding', at=2.3)
    S.cam(-750, 300, 0.8, dur=3.0, at=0.4)
    S.t = 2.6
    S.ac(True, wide=(-750, 300, 0.8))
    S.say('EU', 'Convergen. Todas apuntan al mismo sitio.', expr='thinking')
    S.say('AS', 'Al sur del Pacífico. Pero ahí no hay nada.', expr='thinking')
    S.say('AS', 'Es el punto del océano más alejado de cualquier tierra.')
    S.ac(False)
    t = S.t
    S.cam(-750, 300, 0.8, dur=0.6, at=t)
    for k in ALL:
        x, y = S.get(k, 'x', t), S.get(k, 'y', t)
        S.move(k, x + (NEMO[0] - x) * 0.04, y + (NEMO[1] - y) * 0.04, dur=6, at=t, e='lin')
    S.say('NA', 'Pues algo hay. Y nos está llamando.', expr='worried')
    S.say('OC', 'Y me pilla a mí más cerca que a nadie. Qué suerte la mía.', expr='annoyed')
    S.n('Oceanía tenía razón: el mapa da la vuelta, y aquel punto quedaba justo al otro lado de su orilla.')
    S.cam(*face('AN', 1.6), dur=1.2)
    S.expr('AN', 'mystery'); S.look('AN', (-0.9, -0.3))
    S.wait(1.8)
    S.direct()
    return S

def sc07_plan():
    S = new('07_plan', music='plan')
    base1(S, integ=70, table=False)
    S.place('SA', -470, 70)
    items = []
    cols = ['#3D6FE3', '#EF4B4B', '#F5A524', '#8B5CF6', '#4CBF4F', '#1FC8C1', '#a9cde6']
    for i, cc in enumerate(cols):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        items.append(('blob', (math.cos(a) * 125, 25 + math.sin(a) * 105, 22, cc)))
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        items.append(('arrow', (math.cos(a) * 95, 25 + math.sin(a) * 80, math.cos(a) * 35, 25 + math.sin(a) * 30)))
    items.append(('text', (-130, 175, 'OPERACIÓN ABRAZO', 34), '#e0333c'))
    S.prop('board', 'board', -330, -330, scale=1.15, layer=2, title='PLAN DE EUROPA', items=items)
    S.set('board', 'prog', 0.0)
    S.place('EU', 120, -560, expr='proud')
    S.prop('clip', 'clipboard', 0, 0, scale=1.4); S.attach('clip', 'EU', 1)
    S.cam(-120, -420, 0.82)
    S.n('Europa, que llevaba toda la mañana esperando este momento, sacó una pizarra.', at=0.3)
    S.sound('pop', at=0.4)
    S.say('EU', 'Si las grietas nos separan, la solución es obvia.', pose='presentL', look=(-1, 0.3))
    t = S.t
    S.anim('board', 'prog', 1.0, 6.0, at=t, e='lin')
    for i in range(10): S.sound('marker', at=t + i * 0.6, gain=0.6)
    S.say('EU', 'Volver a juntarnos. Todos. En un solo bloque.', pose='pointL')
    S.say('EU', 'Bien apretaditos.', expr='happy', pose='hold')
    S.t = max(S.t, t + 6.1)
    S.cam(*WIDE, dur=0.8)
    S.wait(0.6)
    S.ac(True)
    S.say('SA', '¿Un abrazo de siete continentes? ¡Me encanta!', pose='arms_up', expr='excited')
    S.say('OC', 'A mí me da claustrofobia solo de verlo.', expr='annoyed')
    S.ac(False)
    t = S.t
    S.cam(*WIDE, dur=0.5, at=t)
    S.say('NA', '¡Votación! ¿Quién está a favor?', at=t, expr='proud', pose='arms_up')
    S.say('AN', 'No lo hagáis.', at=t + 0.5, gain=0.55)
    S.t = t + 2.3
    for i, k in enumerate(('EU', 'SA', 'AS', 'AF', 'NA')):
        S.pose(k, 'wave', at=S.t + i * 0.15)
    S.sound('pop', at=S.t); S.sound('pop', at=S.t + 0.3)
    S.wait(1.0)
    S.ac(True)
    S.say('NA', 'Aprobado. El plan es bueno... pero lo dirijo yo.', pose='hips', expr='smug')
    S.say('EU', 'El plan es mío.', expr='annoyed', pose='idle')
    S.say('NA', 'Y el liderazgo, mío. Nos lo repartimos.', expr='proud')
    S.ac(False)
    S.cam(*WIDE, dur=0.8)
    S.n('Y así, con un plan a medio terminar y dos jefes para un solo puesto, comenzó la Operación Abrazo.')
    S.wait(0.4)
    S.direct()
    return S

# ------------------------------------------------------------------ PARTE 2
def base2(S, integ=70):
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', integ)
    home(S); S.place('SA', -470, 70)
    cracks_base(S, ('c1', 'c2'))

def sc08a_votacion():
    S = new('08a_votacion', music='comedy')
    base2(S)
    S.banner('PARTE 2', 'OPERACIÓN ABRAZO', color='#2f6fe0', at=0.2)
    S.prop('clip', 'clipboard', 0, 0, scale=1.6); S.attach('clip', 'EU', 1)
    S.cam(-240, -520, 0.62)
    S.wait(2.9)
    S.n('Antes de empezar, había que resolver un pequeño detalle: quién mandaba.')
    S.ac(True, wide=(-240, -520, 0.62))
    t = S.t
    S.fx('sparkle', at=t + 0.2, dur=1.2, x=HOME['NA'][0], y=HOME['NA'][1] - 150); S.sound('fanfare', at=t, gain=0.5)
    S.say('NA', '¡Votadme a mí! Soy grande, soy rápido y tengo una medalla.', pose='arms_up', expr='excited')
    S.say('EU', 'Votadme a mí. Tengo un plan de cuarenta páginas.', pose='hold', expr='proud')
    S.sound('paper')
    S.say('OC', 'Yo me voto a mí misma.', pose='wave', expr='smug')
    S.say('EU', '¡Tú no te presentas!', expr='angry')
    S.say('OC', 'Ahora sí.')
    S.say('SA', '¡Yo voto a África!', pose='arms_up', expr='excited')
    S.say('AF', 'Yo no me presento.', expr='surprised')
    S.say('SA', '¡Por eso! ¡Es el único que no lo ha pedido!', expr='happy')
    S.say('AS', 'Yo voto a mi máquina.', expr='smug', pose='present')
    S.say('EU', '¿Qué máquina?', expr='thinking')
    S.say('AS', 'Ninguna. Todavía.', expr='excited')
    S.ac(False)
    S.cam(*WIDE, dur=0.8)
    S.n('Resultado: un voto para América del Norte, uno para Europa, uno para Oceanía, uno para África y uno para una máquina que no existía.')
    S.cam(*face('AN', 1.6), dur=0.6)
    S.n('Antártida no votó.')
    S.mark('AN', '...', at=S.t, dur=1.4)
    S.wait(1.6)
    S.cam(-240, -560, 0.75, dur=0.6)
    t = S.t + 0.6
    S.say('NA', '¡Empate!', at=t, expr='shocked'); S.say('EU', '¡Empate!', at=t + 0.1, expr='shocked', bubble=False)
    S.t = t + 1.2
    S.ac(True, wide=(-240, -560, 0.75))
    S.say('EU', 'Muy bien. Dirección compartida.', expr='annoyed')
    S.say('NA', 'Yo dirijo los lunes, miércoles y viernes.', expr='smug', pose='hips')
    S.say('EU', 'Hoy es martes.')
    S.wait(0.6)
    S.say('NA', '...Pues hoy dirijo por la mañana.', expr='proud')
    S.wait(0.3)
    S.direct()
    return S

PAIRS = [('NA', 1, 'EU', -1), ('EU', 1, 'AS', -1), ('AS', 1, 'OC', 1), ('OC', -1, 'AN', 1), ('AN', -1, 'SA', 1), ('SA', -1, 'NA', -1), ('SA', 1, 'AF', -1), ('AF', 1, 'AS', -1)]

def sc08_cuerdas():
    S = new('08_cuerdas', music='plan')
    base2(S)
    S.cam(*WIDE)
    for w in ALL: S.expr(w, 'determined')
    S.wait(0.5)
    S.n('Paso uno: lanzar cuerdas.')
    t = S.t
    for i, (a, sa, b, sb) in enumerate(PAIRS):
        S.rope('r%d' % i, (a, sa), (b, sb), at=t + i * 0.22, sag=80)
        S.sound('whoosh', at=t + i * 0.22, gain=0.4)
    S.wait(1.8)
    S.n('Paso dos: tirar.')
    t = S.t
    for w in ALL:
        S.pose(w, 'pull', at=t); S.set(w, 'tremble', 3.0, at=t)
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (0 - x) * 0.1, y + (-100 - y) * 0.1, dur=9, at=t, e='lin')
    S.anim('c1', 'open', 0.45, 8, at=t); S.anim('c2', 'open', 0.45, 8, at=t)
    S.hud('integ', 79, at=t, dur=8)
    S.sound('rope', at=t)
    S.cam(0, -60, 0.58, dur=9, at=t)
    S.n('Paso tres, según la pizarra de Europa: «tirar con cariño».')
    S.wait(0.6)
    S.say('AF', '¡Funciona! ¡Las grietas se están cerrando!', expr='happy')
    S.say('SA', '¡Somos un equipo! ¡Un equipo precioso!', expr='excited')
    S.say('AS', 'Un equipo lento. A este ritmo llegamos el año que viene.', expr='annoyed')
    S.wait(0.3)
    return S

def near(S, k=0.1):
    for w in ALL:
        x, y = HOME[w]
        if w == 'SA': x, y = -470, 70
        S.place(w, x + (0 - x) * k, y + (-100 - y) * k, 1.0)

def sc09_jefes():
    S = new('09_jefes', music='funky')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 79)
    near(S, 0.1)
    S.crack('c1', C1, dur=0.01, at=0, width=34 * 0.45); S.crack('c2', C2, dur=0.01, at=0, width=48 * 0.45)
    for i, (a, sa, b, sb) in enumerate(PAIRS):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=60)
    for w in ALL: S.place(w, S.get(w, 'x', 0), S.get(w, 'y', 0), arms='pull', expr='determined', tremble=2.0)
    S.prop('whistle', 'whistle', 0, 0, scale=2.2); S.attach('whistle', 'NA', -1)
    S.cam(-300, -520, 0.7)
    S.wait(0.3)
    S.cam(*face('NA'), dur=0.4)
    S.say('NA', '¡A mi ritmo! ¡Uno, dos! ¡Uno, dos!', expr='proud', pose='arms_up')
    t0 = S.t - 1.2
    S.sound('whistle', at=t0); S.sound('whistle', at=t0 + 0.6)
    S.cam(*face('EU', 1.4), dur=0.4)
    S.say('EU', '¡No! ¡Al ritmo de la pizarra! ¡Página cuatro!', expr='angry', pose='pull')
    t = S.t
    S.cam(-300, -400, 0.6, dur=0.4, at=t)
    nx, ny = S.get('NA', 'x', t), S.get('NA', 'y', t); ex, ey = S.get('EU', 'x', t), S.get('EU', 'y', t)
    ax, ay = S.get('AF', 'x', t), S.get('AF', 'y', t)
    for i in range(6):
        tt = t + i * 0.45
        if i % 2 == 0:
            S.anim('NA', 'x', nx - 50, 0.2, tt, 'out'); S.anim('EU', 'x', ex - 25, 0.2, tt, 'out')
            S.sound('whistle', at=tt, gain=0.6)
        else:
            S.anim('EU', 'x', ex + 50, 0.2, tt, 'out'); S.anim('NA', 'x', nx + 25, 0.2, tt, 'out')
        S.anim('AF', 'x', ax + (40 if i % 2 == 0 else -40), 0.2, tt, 'out'); S.anim('AF', 'y', ay + (-25 if i % 2 == 0 else 25), 0.2, tt, 'out')
    S.expr('AF', 'dizzy', t + 0.5)
    S.cam(*face('AF', 0.95), dur=0.8, at=t + 1.4)
    S.t = t + 2.8
    S.expr('AF', 'angry')
    S.say('AF', '¿Podéis decidir quién manda DESPUÉS de salvar el planeta?', pose='hips')
    S.cam(-240, -540, 0.75, dur=0.5)
    t = S.t + 0.4
    S.say('NA', '¡NO!', at=t, expr='furious', look='AF')
    S.say('EU', '¡NO!', at=t + 0.05, expr='furious', look='AF')
    S.t = t + 1.4
    return S

def sc10_maquina():
    S = new('10_maquina', music='funky')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 79)
    near(S, 0.1)
    S.crack('c1', C1, dur=0.01, at=0, width=15); S.crack('c2', C2, dur=0.01, at=0, width=22)
    for i, (a, sa, b, sb) in enumerate(PAIRS):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=60)
    for w in ALL: S.place(w, S.get(w, 'x', 0), S.get(w, 'y', 0), arms='pull', expr='annoyed')
    S.cam(*face('AS'))
    S.say('AS', 'Basta. Esto va demasiado lento.', expr='determined', pose='idle', at=0.3)
    S.say('AS', 'Para eso existe la tecnología.', expr='excited', pose='arms_up')
    t = S.t
    MX, MY = ATL
    S.prop('machine', 'machine', MX, MY, scale=1.5, layer=2)
    S.set('machine', 'alpha', 0, 0); S.set('machine', 'alpha', 1, at=t); S.set('machine', 'scale', 0.1, at=t); S.anim('machine', 'scale', 1.5, 0.4, at=t, e='back')
    S.set('machine', 'power', 0, 0)
    S.prop('remote', 'remote', 0, 0, scale=2.0, at=t); S.set('remote', 'alpha', 0, 0); S.set('remote', 'alpha', 1, at=t)
    S.attach('remote', 'AS', 1, at=t); S.set('remote', 'power', 0, 0)
    S.sound('pop', at=t); S.sound('ding', at=t + 0.2); S.fx('sparkle', at=t, dur=1.0, x=MX, y=MY - 100)
    S.cam(MX + 100, MY - 50, 0.75, dur=0.8, at=t)
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'): S.expr(w, 'surprised', t); S.look(w, (0, 0), t)
    S.wait(1.0)
    S.n('Asia había construido el Acercador 3000 en once minutos.')
    S.n('Las instrucciones de seguridad pensaba escribirlas después.')
    S.cam(*face('AS'), dur=0.5)
    S.say('AS', 'Potencia al diez por ciento...', pose='holdR')
    t = S.t
    S.cam(*WIDE, dur=0.8, at=t)
    S.anim('machine', 'power', 10, 0.5, at=t); S.anim('remote', 'power', 10, 0.5, at=t)
    S.sound('machine', at=t, gain=0.5)
    for w in ALL:
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (MX - x) * 0.05, y + (MY - y) * 0.05, dur=3, at=t, e='lin')
    S.wait(1.6)
    S.say('AS', 'Al cincuenta...', expr='excited')
    t = S.t
    S.anim('machine', 'power', 50, 0.5, at=t); S.anim('remote', 'power', 50, 0.5, at=t)
    for w in ALL:
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (MX - x) * 0.07, y + (MY - y) * 0.07, dur=3, at=t, e='lin')
        if w != 'AN': S.expr(w, 'happy', t)
    S.ac(True)
    S.say('SA', '¡Uuuh! ¡Esto va rapidísimo!', expr='excited')
    S.say('NA', '¡Dale al cien!', expr='excited', pose='arms_up')
    S.say('EU', '¡Ni se te ocurra darle al cien!', expr='scared', pose='panic')
    S.ac(False)
    t = S.t
    S.cam(S.get('AS', 'x', t), S.get('AS', 'y', t) + 20, 1.9, dur=0.5, at=t)
    S.expr('AS', 'excited', t); S.fx('sparkle', at=t + 0.5, dur=1.0, x=S.get('AS', 'x', t), y=S.get('AS', 'y', t) - 60)
    S.cue('silence', at=t)
    S.wait(0.8)
    S.say('AS', '...¿Y si le doy al cien?', expr='smug', gap=0.4)
    S.cam(*face('EU', 1.6), dur=0.2)
    S.say('EU', '¡NO!', bubble=True, expr='scared')
    S.cam(S.get('AS', 'x', S.t), S.get('AS', 'y', S.t) + 20, 1.9, dur=0.2)
    S.say('AS', 'Le doy al cien.', expr='excited')
    S.direct()
    return S

def sc11_choque():
    S = new('11_choque', music='action', fade_in=0.0)
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 81)
    near(S, 0.22)
    MX, MY = ATL
    S.prop('machine', 'machine', MX, MY, scale=1.5, layer=2); S.set('machine', 'power', 50, 0)
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 50, 0)
    S.anim('machine', 'power', 100, 0.4, at=0.1); S.anim('remote', 'power', 100, 0.4, at=0.1)
    S.sound('machine_loud', at=0.1)
    for i, (a, sa, b, sb) in enumerate(PAIRS):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=40, until=1.6)
    for w in ALL: S.expr(w, 'scared', 0.3); S.pose(w, 'panic', 0.3)
    S.cam(*WIDE)
    S.fx('speed', at=0.4, dur=1.4)
    ex0, ey0 = S.get('EU', 'x', 0), S.get('EU', 'y', 0); nx0, ny0 = S.get('NA', 'x', 0), S.get('NA', 'y', 0)
    S.move('EU', ex0 - 330, ey0 + 20, dur=1.5, at=0.3, e='in'); S.move('NA', nx0 + 330, ny0 - 20, dur=1.5, at=0.3, e='in')
    for w in ('AS', 'AF', 'OC', 'SA', 'AN'):
        x, y = S.get(w, 'x', 0.3), S.get(w, 'y', 0.3)
        S.move(w, x + (MX - x) * 0.12, y + (MY - y) * 0.12, dur=1.5, at=0.3, e='in')
    S.cam(-300, -520, 0.75, dur=1.5, at=0.3, e='in')
    S.say('NA', '¡Que vamos de frente!', at=0.5, expr='scared')
    S.say('EU', '¡Frena tú!', at=1.0, expr='scared')
    T = 1.8
    S.sound('crash', at=T); S.sound('boom', at=T + 0.05); S.flash(at=T, dur=0.3); S.shake(36, 1.6, at=T)
    S.stamp('¡PATAPAM!', 960, 300, at=T, dur=1.5, size=120)
    S.move('EU', ex0 - 200, ey0 + 40, dur=0.5, at=T, e='out', rot=18); S.move('NA', nx0 + 200, ny0 + 20, dur=0.5, at=T, e='out', rot=-18)
    S.anim('EU', 'rot', 4, 0.6, at=T + 0.6); S.anim('NA', 'rot', -4, 0.6, at=T + 0.6)
    S.expr('EU', 'dizzy', T); S.expr('NA', 'dizzy', T)
    S.fx('stars', at=T, dur=4.5, who='EU'); S.fx('stars', at=T, dur=4.5, who='NA')
    S.fx('dust', at=T, dur=1.2, x=CRASH[0], y=CRASH[1], size=2.4); S.fx('shock', at=T, dur=0.8, x=CRASH[0], y=CRASH[1], size=2.0)
    web(S, at=T + 0.1, dur=1.0)
    S.sound('crack_big', at=T + 0.2)
    S.hud('integ', 52, at=T + 0.2, dur=1.2)
    S.cam(*WIDE, dur=1.0, at=T + 0.4)
    S.fx('debris', at=T + 0.3, dur=1.0, x=MX, y=MY, n=14)
    S.pmove('machine', y=MY + 60, dur=1.8, at=T + 0.5, e='in', scale=0.4, alpha=0.0)
    S.fx('splash', at=T + 1.2, dur=1.2, x=MX, y=MY + 70, size=2.0); S.sound('splash_big', at=T + 1.2)
    S.sound('bubbles', at=T + 1.3, gain=0.6)
    S.t = T + 2.6
    S.cue('silence', at=S.t - 0.3)
    S.sound('deep_boom', at=S.t)
    S.shake(8, 1.6, at=S.t)
    S.fx('shock', at=S.t, dur=1.4, x=NEMO[0], y=NEMO[1], size=1.2, color=(0.5, 0.9, 1))
    S.n('Y en el fondo del océano, algo respondió.')
    S.wait(0.5)
    return S

AFTER = {'EU': (110, -540), 'NA': (-580, -520), 'AS': (870, -530), 'AF': (40, -160), 'SA': (-480, 50), 'OC': (1240, 280), 'AN': (300, 780)}

def base_after(S, integ=52):
    S.hud('integ', integ)
    place_set(S, AFTER)
    S.set('EU', 'rot', 4); S.set('NA', 'rot', -4)
    web(S)
    S.crack('c2', C2, dur=0.01, at=0, width=48)

def sc11b_despues():
    S = new('11b_despues', music='mystery', fade_in=0.2)
    part(S, 2, 'OPERACIÓN ABRAZO'); base_after(S)
    S.expr('EU', 'dizzy'); S.expr('NA', 'dizzy')
    S.fx('stars', at=0, dur=3.0, who='EU'); S.fx('stars', at=0, dur=3.0, who='NA')
    for w in ('AS', 'AF', 'SA'): S.expr(w, 'worried')
    S.expr('OC', 'annoyed')
    S.prop('remote', 'remote', 0, 0, scale=2.0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100, 0)
    S.cam(-240, -520, 0.8)
    S.wait(0.6)
    S.say('EU', 'Esto... no estaba en la pizarra.')
    S.say('NA', '¿Quién... iba ganando?')
    S.ac(True)
    S.say('AS', 'Vale. Dato positivo: la máquina funciona.', expr='guilty', pose='shrug')
    S.say('OC', 'Sí. Funciona fatal.', expr='annoyed', pose='cross')
    S.expr('EU', 'worried'); S.expr('NA', 'worried')
    S.say('AF', 'No... Mirad las grietas.', expr='thinking', pose='point', look=(-0.6, -0.6))
    S.say('AF', 'Cuanto más nos juntamos, más rápido se abren.', expr='worried')
    S.ac(False)
    t = S.t
    ax, ay = AFTER['AF']
    S.sound('crack', at=t); S.crack('wx', [(ax - 300, ay + 600), (ax - 250, ay + 350), (ax - 300, ay + 150)], dur=0.8, at=t, width=28)
    S.expr('AF', 'determined', t + 0.3)
    S.pose('AF', 'grab', t + 0.9); S.set('AF', 'tremble', 4.0, at=t + 0.9)
    S.anim('wx', 'open', 0.3, 1.2, at=t + 1.0)
    S.cam(ax - 150, ay + 200, 1.0, dur=0.6, at=t + 0.4)
    S.t = t + 1.4
    S.say('AF', '¡Esta la sujeto yo!', expr='determined')
    S.say('SA', '¿Puedes sujetar grietas con las manos?', expr='surprised')
    S.say('AF', 'Un rato. No muchos. ¡Pensad algo rápido!', expr='scared')
    t = S.t
    S.anim('wx', 'open', 1.0, 0.5, at=t + 0.3); S.set('AF', 'tremble', 0, at=t + 0.3)
    S.pose('AF', 'idle', t + 0.3); S.sound('crack', at=t + 0.3, gain=0.6); S.expr('AF', 'tired', t + 0.4)
    S.t = t + 1.4
    S.say('AF', 'Vale. No era tan rato.', expr='tired')
    S.cam(*WIDE, dur=0.6)
    S.n('Era la primera lección del día: si juntas continentes a la fuerza, no se unen. Se rompen.')
    S.ac(True)
    S.say('SA', 'Oye... ¿y la máquina?', expr='thinking')
    S.say('AS', '¿Qué máquina?', expr='neutral')
    S.say('SA', 'La que se acaba de hundir. ¿Alguien la ha apagado?', pose='shrug')
    S.ac(False)
    t = S.t
    S.cam(*WIDE, dur=0.5, at=t)
    for i, w in enumerate(('EU', 'NA', 'AF', 'OC')):
        S.look(w, (-1 if i % 2 else 1, 0), t + i * 0.2)
        S.look(w, (1 if i % 2 else -1, 0), t + 0.8 + i * 0.2)
    S.sound('crickets', at=t, gain=0.6)
    S.wait(2.2)
    S.cam(*face('AS', 1.3), dur=0.4)
    S.say('AS', '...Seguro que alguien sí.', expr='guilty')
    S.wait(0.6)
    S.direct()
    return S

def sc12_latido():
    S = new('12_latido', music='mystery')
    part(S, 2, 'OPERACIÓN ABRAZO'); base_after(S)
    for w in ALL: S.expr(w, 'worried')
    S.expr('AN', 'mystery')
    S.prop('coco2', 'coconut', 0, 0, scale=1.8); S.attach('coco2', 'OC', 1)
    S.prop('nemo', 'glowpoint', NEMO[0], NEMO[1], layer=0, scale=1.6)
    S.cam(*WIDE)
    for i in range(14):
        S.sound('heartbeat', at=0.5 + i * 1.35, gain=0.8)
        S.fx('shock', at=0.5 + i * 1.35, dur=1.0, x=NEMO[0], y=NEMO[1], size=0.8, color=(0.5, 0.9, 1))
    S.wait(0.4)
    S.n('Ahora tenían un problema más grande. Y, además, un problema que hacía ruido.')
    S.say('NA', '¡Esto es culpa de Asia!', at=S.t, gain=0.5, expr='angry')
    S.say('AS', '¡La máquina era para ayudar!', at=S.t + 1.4, gain=0.5, expr='angry')
    S.cam(*face('AN', 1.5), dur=1.6, at=S.t + 0.6)
    S.t += 3.2
    S.expr('AN', 'worried')
    S.say('AN', 'Ya ha empezado.', gap=0.6)
    t = S.t
    S.expr('AN', 'determined', t)
    S.move('AN', AFTER['AN'][0], 1500, dur=3.5, at=t, e='in')
    S.sound('ice_slide', at=t)
    S.cam(700, 500, 0.8, dur=1.4, at=t + 1.2)
    S.look('OC', (-0.7, 0.9), t + 1.0)
    S.expr('OC', 'sleepy', t + 1.0)
    S.mark('OC', '...', at=t + 2.6, dur=1.6)
    S.t = t + 4.4
    S.fade_out = 0.6
    return S

SCENES = [sc01_hook, sc02_title, sc03_reunion, sc04_asia_oceania, sc05_sudamerica, sc05b_teorias, sc06_patron, sc06b_mapa, sc07_plan,
          sc08a_votacion, sc08_cuerdas, sc09_jefes, sc10_maquina, sc11_choque, sc11b_despues, sc12_latido]
