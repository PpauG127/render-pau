# -*- coding: utf-8 -*-
"""Prólogo, título, Parte 1 (El caos) y Parte 2 (Operación Abrazo)."""
from common import *

def sc01_hook():
    S = new('01_hook', music='mystery', fade_in=0.8)
    map_layout(S, 0.5)
    S.cam(960, 640, 0.8)
    S.prop('coco', 'coconut', 0, 0, scale=0.9); S.attach('coco', 'SA', 1)
    S.place('SA', *MAP['SA'], expr='happy', arms='holdR')
    S.place('OC', *MAP['OC'], expr='sleepy'); S.place('AN', *MAP['AN'], expr='mystery')
    S.place('AS', *MAP['AS'], expr='sleepy')
    S.hud('integ', 100)
    S.mark('OC', 'zzz', at=0.3, dur=1.6)
    S.sound('waves', at=0, gain=0.6)
    S.wait(1.5)
    # primera grieta
    t = S.t
    S.sound('crack_big', at=t); S.shake(16, 0.9, at=t)
    S.crack('c1', [(1290, 40), (1320, 260), (1265, 500), (1345, 760), NEMO], dur=1.3, width=30)
    S.hud('integ', 91, at=t + 0.3, dur=1.0)
    for k in ALL:
        if k != 'AN': S.expr(k, 'shocked', t + 0.1)
    for k in ('EU', 'NA', 'AS', 'AF'):
        S.mark(k, '!', at=t + 0.15, dur=0.9)
    S.move('SA', dx=170, dy=70, dur=9, at=t + 0.4, e='lin')
    S.wait(0.6)
    S.say('SA', '¡Eh! ¡EH! ¡Que me voy! ¡Que me voy sola!', expr='scared', pose='panic')
    S.n('Esto es la Tierra. O lo que queda de ella, más o menos, a las siete y cuarto de la mañana.')
    S.cam(930, 330, 1.25, dur=1.0)
    S.say('EU', '¡Calma! Que nadie toque nada. Hay una explicación lógica para esto.', expr='worried', pose='present')
    S.say('NA', 'Claro que la hay. Se llama Asia.', expr='angry', pose='pointL', look='AS')
    S.say('AS', '¿Yo? ¡Si estaba durmiendo!', expr='shocked', pose='arms_up')
    S.say('NA', 'Exactamente lo que diría alguien culpable.', expr='smug', pose='hips')
    S.pose('AS', 'idle'); S.expr('AS', 'annoyed')
    # segunda grieta, mucho mayor
    t = S.wait(0.3)
    S.sound('rumble', at=t); S.shake(6, 1.2, at=t)
    S.cam(960, 640, 0.78, dur=0.8, at=t + 0.3)
    t2 = t + 1.1
    S.sound('crack_big', at=t2); S.sound('boom', at=t2 + 0.2, gain=0.8)
    S.shake(28, 1.4, at=t2); S.flash(at=t2, dur=0.25)
    S.crack('c2', [(-80, 470), (200, 480), (600, 525), (930, 565), (1180, 640), (1250, 820), NEMO], dur=1.7, width=44, at=t2)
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
    S.cam(1090, 1100, 1.7, dur=3.0)
    S.look('AN', (0.6, -0.4))
    S.wait(1.6)
    S.expr('AN', 'surprised')
    S.say('AN', 'Eso no debería estar pasando...', gap=0.7)
    S.say('AN', '...otra vez.', gap=0.9)
    S.cam(1000, 760, 0.95, dur=0.7)
    for k in ALL:
        if k != 'AN': S.look(k, 'AN'); S.expr(k, 'surprised')
    S.sound('pop', gain=0.5)
    S.wait(0.8)
    S.say('EU', '¿Cómo que «otra vez»?', expr='surprised')
    S.wait(1.0)
    S.expr('AN', 'mystery'); S.look('AN', (-0.8, 0.2))
    S.say('AN', '...Nada.', gap=0.8)
    S.say('OC', 'Genial. El único que sabe algo es el único que nunca habla.', expr='annoyed', pose='cross')
    S.wait(0.4)
    return S

def sc02_title():
    S = new('02_title', music='title', fade_in=0.0)
    map_layout(S, 0.5)
    S.cam(960, 640, 0.72); S.cam(960, 640, 0.8, dur=5.5, e='lin')
    S.crack('c1', [(1290, 40), (1320, 260), (1265, 500), (1345, 760), NEMO], dur=0.01, width=30, at=0)
    S.crack('c2', [(-80, 470), (200, 480), (600, 525), (930, 565), (1180, 640), (1250, 820), NEMO], dur=0.01, width=44, at=0)
    for k in ALL: S.expr(k, 'worried')
    S.set('scene', 'noui', True)
    S.sound('boom', at=0.15)
    S.fx('title', at=0.1, dur=6.0, crack=True, lines=[('LA TIERRA', 120, '#ffffff'), ('SE ESTÁ ROMPIENDO', 120, '#f7c325'),
                                                   ('y los continentes tienen 24 horas para salvarla', 40, '#ffffff')])
    S.wait(6.2)
    S.tail = 0.0
    return S

# ------------------------------------------------------------------ PARTE 1
def sc03_reunion():
    S = new('03_reunion', music='comedy')
    part(S, 1, 'EL CAOS'); S.hud('integ', 74)
    S.banner('PARTE 1', 'EL CAOS', color='#e0333c', at=0.2)
    S.prop('table', 'table', 960, 640, scale=1.0, layer=0)
    S.cam(960, 520, 1.0)
    S.place('EU', -300, 520, 0.72)
    S.prop('clip', 'clipboard', 0, 0); S.attach('clip', 'EU', 1)
    S.wait(2.9)
    S.n('Primera regla de cualquier catástrofe: alguien tiene que convocar una reunión.', at=S.t)
    S.move('EU', 700, 540, dur=2.2, e='out')
    S.wait(4.6)
    S.n('Y ese alguien, siempre, es Europa.')
    S.sound('knock'); S.pose('EU', 'holdR', dur=0.2)
    S.say('EU', '¡Reunión de emergencia! Orden del día. Uno: no rompernos.', expr='determined')
    S.say('EU', 'Dos: averiguar por qué nos rompemos. Tres: no rompernos más.', expr='proud')
    t = S.t
    S.place('NA', 2300, 540, 0.62, expr='proud')
    S.sound('whoosh', at=t); S.move('NA', 1230, 540, dur=0.55, at=t, e='out')
    S.fx('dust', at=t + 0.5, dur=0.8, x=1290, y=640, size=0.8)
    S.wait(0.7)
    S.say('NA', '¡Perfecto! Yo presido.', pose='hips')
    S.say('EU', 'Perdona. La reunión la he convocado yo.', expr='annoyed', look='NA')
    S.say('NA', 'Y yo he llegado primero. Así funciona el liderazgo.', expr='smug')
    S.say('EU', 'Así funciona la cola del supermercado.', expr='annoyed', pose='cross')
    S.expr('NA', 'angry'); S.mark('NA', 'anger', dur=1.2)
    S.wait(0.4)
    # mientras tanto se separan
    t = S.t
    S.cam(960, 600, 0.62, dur=1.6, at=t)
    S.n('Mientras discutían, los continentes seguían separándose a unos dos metros por minuto.', at=t + 0.2)
    S.move('EU', dx=-160, dur=7, at=t, e='lin'); S.move('NA', dx=180, dur=7, at=t, e='lin')
    S.pmove('table', x=960, dur=0.1, at=t)
    S.n('Que, para un continente, es básicamente ir en moto.')
    S.expr('EU', 'surprised'); S.expr('NA', 'surprised')
    S.wait(0.6)
    return S

def sc04_asia_oceania():
    S = new('04_asia_oceania', music='comedy')
    part(S, 1, 'EL CAOS'); S.hud('integ', 74)
    S.prop('table', 'table', 960, 640, scale=1.0, layer=0)
    S.place('EU', 700, 540, 0.72, expr='annoyed'); S.place('NA', 1230, 540, 0.62, expr='annoyed')
    S.prop('clip', 'clipboard', 0, 0); S.attach('clip', 'EU', 1)
    S.cam(960, 560, 0.85)
    S.place('AS', 960, -500, 0.55, expr='excited')
    t = S.wait(0.3)
    S.sound('whoosh', at=t); S.move('AS', 960, 330, dur=0.6, at=t, e='back')
    S.sound('thud', at=t + 0.6); S.shake(8, 0.4, at=t + 0.6)
    S.wait(0.9)
    S.say('AS', 'No necesitamos una reunión. Necesitamos ingeniería.', pose='present')
    S.say('AS', 'Dadme diez minutos y os lo arreglo.', pose='arms_up', expr='excited')
    # Oceanía, lejos y tumbada
    S.place('OC', 2050, 900, 0.5, expr='sleepy', rot=-12, arms='cross')
    t = S.t
    S.cam(1500, 700, 0.75, dur=1.0, at=t)
    S.wait(1.1)
    S.say('OC', 'La última vez que dijiste «diez minutos», inventaste un paraguas que llovía por dentro.')
    S.cam(960, 560, 0.85, dur=0.7)
    S.say('AS', '¡Era un prototipo!', expr='angry', pose='arms_up')
    S.say('EU', 'Oceanía, ¿vienes a la reunión o no?', expr='neutral', look=(1, 0.3))
    S.cam(1700, 760, 0.85, dur=0.8)
    S.wait(0.6)
    S.say('OC', 'Yo paso. Estoy en la otra punta del mapa.', look=(-1, -0.2))
    S.say('OC', 'Lo que se rompa por ahí, que se rompa por ahí.', then='sleepy')
    S.wait(0.8)
    t = S.t
    S.sound('crack', at=t); S.shake(10, 0.5, at=t)
    S.crack('c_oc', [(1700, 500), (1780, 640), (1830, 800), (1900, 960)], dur=0.5, width=20, at=t)
    S.expr('OC', 'shocked', t + 0.05); S.anim('OC', 'rot', 0, 0.2, t + 0.05)
    S.mark('OC', '!', at=t + 0.1, dur=0.8); S.fx('sweatfly', at=t + 0.1, dur=0.6, who='OC')
    S.wait(1.6)
    S.say('OC', '...Vale. Lo que se rompa por aquí también me interesa.', expr='annoyed')
    t = S.t
    S.move('OC', 1500, 700, dur=1.6, at=t)
    S.cam(1200, 640, 0.7, dur=1.6, at=t)
    S.wait(1.8)
    return S

def sc05_sudamerica():
    S = new('05_sudamerica', music='funky')
    part(S, 1, 'EL CAOS'); S.hud('integ', 74)
    S.place('SA', 960, 560, 0.8, expr='worried')
    S.cam(960, 560, 1.0)
    S.wait(0.3)
    S.n('Mientras tanto, América del Sur llevaba un buen rato a la deriva.')
    S.n('Y había decidido que, si el océano iba a arrastrarla, al menos lo haría con estilo.')
    # intento 1: remar
    S.say('SA', '¡Modo barca! ¡Remo, remo, remo!', expr='determined', pose='swim')
    t = S.t
    for i in range(6):
        S.pose('SA', 'pullL' if i % 2 == 0 else 'pullR', at=t + i * 0.35, dur=0.15)
        S.fx('splash', at=t + i * 0.35, dur=0.8, x=960 + (-200 if i % 2 == 0 else 200), y=640, size=0.5)
        S.sound('splash', at=t + i * 0.35, gain=0.5)
    S.move('SA', dx=-180, dur=2.1, at=t, e='lin')
    S.wait(0.4)
    S.n('Primer intento: remar. Resultado: marcha atrás.')
    S.expr('SA', 'annoyed'); S.pose('SA', 'idle')
    # intento 2: girar
    S.say('SA', '¿Y si giro muy rápido?', expr='excited')
    t = S.t
    S.sound('whoosh', at=t); S.sound('whoosh', at=t + 0.5)
    S.anim('SA', 'rot', 720, 1.4, at=t, e='io'); S.pose('SA', 'arms_up', at=t)
    S.set('SA', 'rot', 0, at=t + 1.45)
    S.expr('SA', 'dizzy', at=t + 1.4); S.fx('stars', at=t + 1.4, dur=2.4, who='SA')
    S.wait(1.6)
    S.n('Segundo intento: girar. Resultado: mareo.')
    S.wait(0.4)
    # intento 3: surf
    t = S.t
    S.prop('surf', 'surf', 960, 0, scale=1.6, layer=0, at=t)
    S.set('surf', 'alpha', 0, at=0)
    S.set('surf', 'alpha', 1, at=t)
    S.set('surf', 'attach', ('SA', 0, -30, 300), at=t)
    S.sound('pop', at=t)
    S.expr('SA', 'excited', t); S.pose('SA', 'wave', t)
    S.wait(0.3)
    S.say('SA', '¡Mirad! ¡Navego de lado!', expr='excited')
    t = S.t
    S.cam(1250, 560, 0.85, dur=2.0, at=t)
    S.move('SA', 1500, 560, dur=1.8, at=t, e='in', rot=-10)
    for i in range(5):
        S.fx('splash', at=t + i * 0.35, dur=0.7, x=900 + i * 150, y=700, size=0.6)
    S.say('SA', '¡NAVEGO DE LADO!', at=t + 0.3, pose='arms_up')
    S.place('AF', 1850, 520, 0.7, expr='neutral')
    S.t = t + 1.8
    S.sound('hit', at=S.t); S.shake(16, 0.5); S.fx('stars', dur=1.5, who='AF')
    S.move('SA', dx=-160, dur=0.5, e='out', rot=0); S.move('AF', dx=60, dur=0.4, e='out')
    S.expr('AF', 'annoyed', S.t); S.expr('SA', 'guilty', S.t)
    S.wait(0.8)
    S.say('AF', '¿Puedes navegar de lado... lejos de mí?', pose='hips')
    S.say('SA', '¡Lo intento, pero no tengo frenos!', pose='shrug')
    # pista: el cristal brilla
    t = S.t + 0.3
    S.cam(1340, 330, 2.6, dur=0.9, at=t)
    S.set('SA', 'glow', 0.0, at=t); S.anim('SA', 'glow', 1.0, 0.5, at=t + 0.8); S.anim('SA', 'glow', 0.0, 0.6, at=t + 2.2)
    S.sound('ding', at=t + 0.9, gain=0.7)
    S.fx('sparkle', at=t + 0.9, dur=1.0, x=1365, y=170)
    S.place('AN', 1900, 1180, 0.45, expr='mystery')
    S.cam(1820, 1060, 2.2, dur=0.5, at=t + 2.4)
    S.expr('AN', 'annoyed', t + 3.0); S.look('AN', (-0.9, -0.5), t + 2.4)
    S.sound('riser', at=t + 2.5, gain=0.35)
    S.t = t + 4.4
    return S

def sc06_patron():
    S = new('06_patron', music='comedy')
    part(S, 1, 'EL CAOS'); S.hud('integ', 72)
    S.prop('table', 'table', 960, 640, scale=1.0, layer=0)
    S.place('EU', 700, 540, 0.72, expr='angry', arms='pointL'); S.place('NA', 1230, 540, 0.62, expr='angry', arms='pointL')
    S.place('AS', 960, 330, 0.55, expr='angry', arms='arms_up'); S.place('OC', 1260, 820, 0.5, expr='annoyed')
    S.place('SA', 620, 860, 0.5, expr='dizzy')
    S.place('AF', 1750, 640, 0.6, expr='thinking', arms='think')
    S.cam(1000, 600, 0.82)
    S.n('Y mientras todos hablaban a la vez...', at=0.2)
    S.say('EU', '¡Primero el plan y luego la acción!', at=0.4, pose='point')
    S.say('NA', '¡Primero el líder y luego el plan!', at=1.4, pose='pointL')
    S.say('AS', '¡Primero mi máquina y luego lo demás!', at=2.4)
    S.t = 4.6
    S.cam(1650, 600, 1.1, dur=1.2)
    S.n('...África hizo algo que nadie había hecho en toda la mañana: mirar.')
    S.say('AF', 'Eh. ¡EH! ¡Callaos un momento!', expr='determined', pose='arms_up')
    S.cue('silence'); S.sound('scratch')
    for k in ('EU', 'NA', 'AS', 'OC', 'SA'):
        S.expr(k, 'surprised'); S.look(k, 'AF')
    S.cam(1100, 600, 0.82, dur=0.4)
    S.wait(1.0)
    S.say('AF', 'Las grietas no van al azar. Mirad.', pose='point', expr='determined')
    S.cue('mystery')
    S.t += 0.2
    S.set('scene', 'black', 1.0); S.set('scene', 'black', 0.0, at=S.t + 0.25)
    S.wait(0.25)
    return S

def sc06b_mapa():
    S = new('06b_mapa', music='mystery', fade_in=0.2)
    part(S, 1, 'EL CAOS'); S.hud('integ', 72)
    map_layout(S, 0.5)
    S.place('SA', MAP['SA'][0] + 170, MAP['SA'][1] + 70)
    for k in ALL: S.expr(k, 'surprised')
    S.cam(960, 640, 0.78)
    S.crack('c1', [(1290, 40), (1320, 260), (1265, 500), (1345, 760), NEMO], dur=0.01, width=30, at=0)
    S.crack('c2', [(-80, 470), (200, 480), (600, 525), (930, 565), (1180, 640), (1250, 820), NEMO], dur=0.01, width=44, at=0)
    S.crack('c3', [(1900, 520), (1760, 620), (1600, 900), NEMO], dur=0.01, width=18, at=0)
    S.prop('dots', 'dots', 0, 0, layer=0, paths=[((1290, 40), NEMO), ((-80, 470), NEMO), ((1900, 520), NEMO)])
    S.set('dots', 'prog', 0.0, 0); S.anim('dots', 'prog', 1.0, 2.0, at=0.4, e='lin')
    S.prop('nemo', 'glowpoint', NEMO[0], NEMO[1], layer=0, label='¿?')
    S.set('nemo', 'alpha', 0, 0); S.anim('nemo', 'alpha', 1, 0.5, at=2.2)
    S.sound('riser', at=0.4, gain=0.7); S.sound('ding', at=2.3)
    S.cam(1200, 800, 1.0, dur=3.0, at=0.4)
    S.t = 2.6
    S.say('EU', 'Convergen. Todas apuntan al mismo sitio.', expr='thinking')
    S.say('AS', 'Al sur del Pacífico. Pero ahí no hay nada.', expr='thinking')
    S.say('AS', 'Es el punto del océano más alejado de cualquier tierra.')
    t = S.t
    for k in ALL:
        x, y = MAP[k]
        if k == 'SA': x, y = x + 170, y + 70
        S.move(k, x + (NEMO[0] - x) * 0.06, y + (NEMO[1] - y) * 0.06, dur=6, at=t, e='lin')
    S.say('NA', 'Pues algo hay. Y nos está llamando.', expr='worried')
    S.say('OC', 'Y me pilla a mí más cerca que a nadie. Qué suerte la mía.', expr='annoyed')
    S.cam(1150, 1080, 1.8, dur=1.2)
    S.expr('AN', 'mystery'); S.look('AN', (-0.9, 0.3))
    S.wait(1.8)
    return S

def sc07_plan():
    S = new('07_plan', music='plan')
    part(S, 1, 'EL CAOS'); S.hud('integ', 70)
    items = []
    cols = ['#3D6FE3', '#EF4B4B', '#F5A524', '#8B5CF6', '#4CBF4F', '#1FC8C1', '#a9cde6']
    import math
    for i, cc in enumerate(cols):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        items.append(('blob', (math.cos(a) * 125, 25 + math.sin(a) * 105, 22, cc)))
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        items.append(('arrow', (math.cos(a) * 95, 25 + math.sin(a) * 80, math.cos(a) * 35, 25 + math.sin(a) * 30)))
    items.append(('text', (-130, 175, 'OPERACIÓN ABRAZO', 34), '#e0333c'))
    S.prop('board', 'board', 1060, 470, scale=1.0, layer=0, title='PLAN DE EUROPA', items=items)
    S.set('board', 'prog', 0.0)
    S.place('EU', 610, 560, 0.75, expr='proud')
    S.prop('clip', 'clipboard', 0, 0); S.attach('clip', 'EU', -1)
    S.cam(900, 520, 0.95)
    S.n('Europa, que llevaba toda la mañana esperando este momento, sacó una pizarra.', at=0.3)
    S.sound('pop', at=0.4)
    S.say('EU', 'Si las grietas nos separan, la solución es obvia.', pose='present', look=(1, -0.2))
    t = S.t
    S.anim('board', 'prog', 1.0, 6.0, at=t, e='lin')
    for i in range(10): S.sound('marker', at=t + i * 0.6, gain=0.6)
    S.say('EU', 'Volver a juntarnos. Todos. En un solo bloque.', pose='point')
    S.say('EU', 'Bien apretaditos.', expr='happy', pose='hold')
    S.t = max(S.t, t + 6.1)
    S.place('SA', 300, 900, 0.5, expr='excited'); S.place('OC', 1550, 900, 0.48, expr='annoyed', arms='cross')
    S.place('NA', 1700, 560, 0.55, expr='thinking'); S.place('AS', 300, 330, 0.48, expr='thinking')
    S.place('AF', 1600, 260, 0.5, expr='thinking'); S.place('AN', 2100, 1050, 0.45, expr='mystery')
    S.cam(960, 600, 0.72, dur=0.8)
    S.wait(0.6)
    S.say('SA', '¿Un abrazo de siete continentes? ¡Me encanta!', pose='arms_up')
    S.say('OC', 'A mí me da claustrofobia solo de verlo.')
    t = S.t
    S.say('NA', '¡Votación! ¿Quién está a favor?', at=t, expr='proud', pose='arms_up')
    S.say('AN', 'No lo hagáis.', at=t + 0.5, gain=0.55)
    S.t = t + 2.3
    for i, k in enumerate(('EU', 'SA', 'AS', 'AF', 'NA')):
        S.pose(k, 'wave', at=S.t + i * 0.15)
    S.sound('pop', at=S.t); S.sound('pop', at=S.t + 0.3)
    S.wait(1.0)
    S.say('NA', 'Aprobado. El plan es bueno... pero lo dirijo yo.', pose='hips', expr='smug')
    S.say('EU', 'El plan es mío.', expr='annoyed', pose='idle')
    S.say('NA', 'Y el liderazgo, mío. Nos lo repartimos.', expr='proud')
    S.n('Y así, con un plan a medio terminar y dos jefes para un solo puesto, comenzó la Operación Abrazo.')
    S.wait(0.4)
    return S

# ------------------------------------------------------------------ PARTE 2
RING = {'EU': (430, 330), 'AS': (960, 220), 'NA': (1500, 330), 'AF': (380, 790), 'OC': (1540, 800), 'SA': (960, 920), 'AN': (1900, 1100)}

def ring_layout(S, sc=0.5, k=1.0):
    for w, (x, y) in RING.items():
        S.place(w, 960 + (x - 960) * k, 560 + (y - 560) * k, sc)

def sc08_cuerdas():
    S = new('08_cuerdas', music='plan')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 70)
    S.crack('cA', [(600, -100), (700, 250), (640, 560), (760, 900), (700, 1300)], dur=0.01, width=36, at=0)
    S.crack('cB', [(1300, -100), (1250, 300), (1330, 600), (1240, 1300)], dur=0.01, width=30, at=0)
    ring_layout(S, 0.5)
    S.place('AN', 2200, 1150)
    S.cam(960, 560, 0.85)
    for w in ('EU', 'AS', 'NA', 'AF', 'OC', 'SA'): S.expr(w, 'determined')
    S.wait(0.5)
    S.n('Paso uno: lanzar cuerdas.')
    t = S.t
    pairs = [('EU', 1, 'AS', -1), ('AS', 1, 'NA', -1), ('NA', 1, 'OC', 1), ('OC', -1, 'SA', 1), ('SA', -1, 'AF', 1), ('AF', -1, 'EU', -1)]
    for i, (a, sa, b, sb) in enumerate(pairs):
        S.rope('r%d' % i, (a, sa), (b, sb), at=t + i * 0.25, sag=60)
        S.sound('whoosh', at=t + i * 0.25, gain=0.4)
    S.wait(1.6)
    S.n('Paso dos: tirar.')
    t = S.t
    for w in ('EU', 'AS', 'NA', 'AF', 'OC', 'SA'):
        S.pose(w, 'pull', at=t); S.set(w, 'tremble', 1.5, at=t)
        x, y = RING[w]
        S.move(w, 960 + (x - 960) * 0.8, 560 + (y - 560) * 0.8, dur=9, at=t, e='lin')
    S.anim('cA', 'open', 0.45, 8, at=t); S.anim('cB', 'open', 0.45, 8, at=t)
    S.hud('integ', 79, at=t, dur=8)
    S.sound('rope', at=t)
    S.n('Paso tres, según la pizarra de Europa: «tirar con cariño».')
    S.wait(0.6)
    S.say('AF', '¡Funciona! ¡Las grietas se están cerrando!', expr='happy')
    S.say('SA', '¡Somos un equipo! ¡Un equipo precioso!', expr='excited')
    S.say('AS', 'Un equipo lento. A este ritmo llegamos el año que viene.', expr='annoyed')
    S.wait(0.3)
    return S

def sc09_jefes():
    S = new('09_jefes', music='funky')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 79)
    ring_layout(S, 0.5, 0.8)
    S.place('AN', 2200, 1150)
    S.crack('cA', [(600, -100), (700, 250), (640, 560), (760, 900), (700, 1300)], dur=0.01, width=36 * 0.45, at=0)
    S.crack('cB', [(1300, -100), (1250, 300), (1330, 600), (1240, 1300)], dur=0.01, width=30 * 0.45, at=0)
    pairs = [('EU', 1, 'AS', -1), ('AS', 1, 'NA', -1), ('NA', 1, 'OC', 1), ('OC', -1, 'SA', 1), ('SA', -1, 'AF', 1), ('AF', -1, 'EU', -1)]
    for i, (a, sa, b, sb) in enumerate(pairs):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=40)
    for w in ('EU', 'AS', 'NA', 'AF', 'OC', 'SA'): S.place(w, S.get(w, 'x', 0), S.get(w, 'y', 0), arms='pull', expr='determined')
    S.prop('whistle', 'whistle', 0, 0, scale=1.2); S.attach('whistle', 'NA', -1)
    S.cam(960, 420, 1.05)
    S.wait(0.3)
    S.say('NA', '¡A mi ritmo! ¡Uno, dos! ¡Uno, dos!', expr='proud', pose='arms_up')
    t0 = S.t - 1.2
    S.sound('whistle', at=t0); S.sound('whistle', at=t0 + 0.6)
    S.say('EU', '¡No! ¡Al ritmo de la pizarra! ¡Página cuatro!', expr='angry', pose='pull')
    t = S.t
    for i in range(6):
        tt = t + i * 0.45
        if i % 2 == 0:
            S.move('NA', dx=40, dur=0.2, at=tt, e='out'); S.move('EU', dx=-12, dur=0.2, at=tt, e='out')
            S.sound('whistle', at=tt, gain=0.6)
        else:
            S.move('EU', dx=-40, dur=0.2, at=tt, e='out'); S.move('NA', dx=12, dur=0.2, at=tt, e='out')
        S.move('AF', dx=(30 if i % 2 == 0 else -30), dy=(-18 if i % 2 == 0 else 18), dur=0.2, at=tt, e='out')
    S.expr('AF', 'dizzy', t + 0.5)
    S.cam(600, 650, 1.0, dur=1.0, at=t + 1.2)
    S.t = t + 2.8
    S.expr('AF', 'angry')
    S.say('AF', '¿Podéis decidir quién manda DESPUÉS de salvar el planeta?', pose='hips')
    S.cam(960, 420, 1.0, dur=0.5)
    t = S.t + 0.4
    S.say('NA', '¡NO!', at=t, expr='furious', look='AF')
    S.say('EU', '¡NO!', at=t + 0.05, expr='furious', look='AF')
    S.t = t + 1.4
    return S

def sc10_maquina():
    S = new('10_maquina', music='funky')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 79)
    ring_layout(S, 0.5, 0.8)
    S.place('AN', 2200, 1150)
    for w in ('EU', 'AS', 'NA', 'AF', 'OC', 'SA'):
        S.place(w, S.get(w, 'x', 0), S.get(w, 'y', 0), arms='pull', expr='annoyed')
    pairs = [('EU', 1, 'AS', -1), ('AS', 1, 'NA', -1), ('NA', 1, 'OC', 1), ('OC', -1, 'SA', 1), ('SA', -1, 'AF', 1), ('AF', -1, 'EU', -1)]
    for i, (a, sa, b, sb) in enumerate(pairs):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=40)
    S.crack('cA', [(600, -100), (700, 250), (640, 560), (760, 900), (700, 1300)], dur=0.01, width=16, at=0)
    S.crack('cB', [(1300, -100), (1250, 300), (1330, 600), (1240, 1300)], dur=0.01, width=14, at=0)
    S.cam(960, 300, 1.4)
    S.say('AS', 'Basta. Esto va demasiado lento.', expr='determined', pose='idle', at=0.3)
    S.say('AS', 'Para eso existe la tecnología.', expr='excited', pose='arms_up')
    t = S.t
    S.prop('machine', 'machine', 960, 600, scale=0.85, layer=0)
    S.set('machine', 'alpha', 0, 0); S.set('machine', 'alpha', 1, at=t); S.set('machine', 'scale', 0.1, at=t); S.anim('machine', 'scale', 0.85, 0.4, at=t, e='back')
    S.set('machine', 'power', 0, 0)
    S.prop('remote', 'remote', 0, 0, scale=1.0, at=t); S.set('remote', 'alpha', 0, 0); S.set('remote', 'alpha', 1, at=t)
    S.attach('remote', 'AS', 1, at=t); S.set('remote', 'power', 0, 0)
    S.sound('pop', at=t); S.sound('ding', at=t + 0.2); S.fx('sparkle', at=t, dur=1.0, x=960, y=560)
    S.cam(960, 560, 0.85, dur=0.8, at=t)
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'): S.expr(w, 'surprised', t); S.look(w, (0, 0), t)
    S.wait(1.0)
    S.n('Asia había construido el Acercador 3000 en once minutos.')
    S.n('Las instrucciones de seguridad pensaba escribirlas después.')
    S.say('AS', 'Potencia al diez por ciento...', pose='holdR')
    t = S.t
    S.anim('machine', 'power', 10, 0.5, at=t); S.anim('remote', 'power', 10, 0.5, at=t)
    S.sound('machine', at=t, gain=0.5)
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'):
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (960 - x) * 0.12, y + (560 - y) * 0.12, dur=3, at=t, e='lin')
    S.wait(1.6)
    S.say('AS', 'Al cincuenta...', expr='excited')
    t = S.t
    S.anim('machine', 'power', 50, 0.5, at=t); S.anim('remote', 'power', 50, 0.5, at=t)
    for w in ('EU', 'NA', 'AF', 'OC', 'SA'):
        x, y = S.get(w, 'x', t), S.get(w, 'y', t)
        S.move(w, x + (960 - x) * 0.15, y + (560 - y) * 0.15, dur=3, at=t, e='lin')
        S.expr(w, 'happy', t)
    S.say('SA', '¡Uuuh! ¡Esto va rapidísimo!', expr='excited')
    S.say('NA', '¡Dale al cien!', expr='excited', pose='arms_up')
    S.say('EU', '¡Ni se te ocurra darle al cien!', expr='scared', pose='panic')
    t = S.t
    S.cam(S.get('AS', 'x', t), S.get('AS', 'y', t) - 40, 2.3, dur=0.5, at=t)
    S.expr('AS', 'excited', t); S.fx('sparkle', at=t + 0.5, dur=1.0, x=S.get('AS', 'x', t), y=S.get('AS', 'y', t) - 50)
    S.cue('silence', at=t)
    S.wait(0.8)
    S.say('AS', '...¿Y si le doy al cien?', expr='smug', gap=0.4)
    S.say('EU', '¡NO!', bubble=True)
    S.say('AS', 'Le doy al cien.', expr='excited')
    return S

def sc11_choque():
    S = new('11_choque', music='action', fade_in=0.0)
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 81)
    ring_layout(S, 0.5, 0.62)
    S.place('AN', 2200, 1150)
    S.prop('machine', 'machine', 960, 600, scale=0.85, layer=0); S.set('machine', 'power', 50, 0)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 50, 0)
    S.anim('machine', 'power', 100, 0.4, at=0.1); S.anim('remote', 'power', 100, 0.4, at=0.1)
    S.sound('machine_loud', at=0.1)
    pairs = [('EU', 1, 'AS', -1), ('AS', 1, 'NA', -1), ('NA', 1, 'OC', 1), ('OC', -1, 'SA', 1), ('SA', -1, 'AF', 1), ('AF', -1, 'EU', -1)]
    for i, (a, sa, b, sb) in enumerate(pairs):
        S.rope('r%d' % i, (a, sa), (b, sb), at=0, sag=30, until=1.6)
    for w in ('EU', 'AS', 'NA', 'AF', 'OC', 'SA'):
        S.expr(w, 'scared', 0.3); S.pose(w, 'panic', 0.3)
    S.cam(960, 560, 0.85)
    S.fx('speed', at=0.4, dur=1.4)
    # todos aceleran al centro; Europa y Norteamérica de frente
    S.move('EU', 790, 470, dur=1.5, at=0.3, e='in'); S.move('NA', 1130, 470, dur=1.5, at=0.3, e='in')
    for w in ('AS', 'AF', 'OC', 'SA'):
        x, y = S.get(w, 'x', 0.3), S.get(w, 'y', 0.3)
        S.move(w, x + (960 - x) * 0.35, y + (560 - y) * 0.35, dur=1.5, at=0.3, e='in')
    S.cam(960, 470, 1.5, dur=1.5, at=0.3, e='in')
    S.say('NA', '¡Que vamos de frente!', at=0.5, expr='scared')
    S.say('EU', '¡Frena tú!', at=1.0, expr='scared')
    T = 1.8
    S.sound('crash', at=T); S.sound('boom', at=T + 0.05); S.flash(at=T, dur=0.3); S.shake(34, 1.6, at=T)
    S.stamp('¡PATAPAM!', 960, 300, at=T, dur=1.5, size=120)
    S.move('EU', 700, 500, dur=0.5, at=T, e='out', rot=-25); S.move('NA', 1230, 500, dur=0.5, at=T, e='out', rot=25)
    S.anim('EU', 'rot', 0, 0.6, at=T + 0.6); S.anim('NA', 'rot', 0, 0.6, at=T + 0.6)
    S.expr('EU', 'dizzy', T); S.expr('NA', 'dizzy', T)
    S.fx('stars', at=T, dur=4.5, who='EU'); S.fx('stars', at=T, dur=4.5, who='NA')
    S.fx('dust', at=T, dur=1.2, x=960, y=500, size=1.6); S.fx('shock', at=T, dur=0.8, x=960, y=480, size=1.4)
    import math, random
    rnd = random.Random(8)
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.3
        pts = [(960, 520)]
        for j in range(1, 5):
            r = j * 230
            pts.append((960 + math.cos(a + rnd.uniform(-0.15, 0.15)) * r, 520 + math.sin(a + rnd.uniform(-0.15, 0.15)) * r))
        S.crack('w%d' % i, pts, dur=1.0, at=T + 0.1 + i * 0.06, width=26)
    S.sound('crack_big', at=T + 0.2)
    S.hud('integ', 52, at=T + 0.2, dur=1.2)
    S.cam(960, 560, 0.8, dur=1.0, at=T + 0.4)
    # la máquina se hunde con la luz parpadeando
    S.fx('debris', at=T + 0.3, dur=1.0, x=960, y=600, n=14)
    S.pmove('machine', y=650, dur=1.8, at=T + 0.5, e='in', scale=0.3, alpha=0.0)
    S.fx('splash', at=T + 1.2, dur=1.2, x=960, y=660, size=1.3); S.sound('splash_big', at=T + 1.2)
    S.sound('bubbles', at=T + 1.3, gain=0.6)
    S.t = T + 2.6
    S.cue('silence', at=S.t - 0.3)
    S.sound('deep_boom', at=S.t)
    S.shake(8, 1.6, at=S.t)
    S.n('Y en el fondo del océano, algo respondió.')
    S.wait(0.5)
    return S

def sc11b_despues():
    S = new('11b_despues', music='mystery', fade_in=0.2)
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 52)
    import math, random
    rnd = random.Random(8)
    for i in range(7):
        a = i * 2 * math.pi / 7 + 0.3
        pts = [(960, 520)]
        for j in range(1, 5):
            r = j * 230
            pts.append((960 + math.cos(a + rnd.uniform(-0.15, 0.15)) * r, 520 + math.sin(a + rnd.uniform(-0.15, 0.15)) * r))
        S.crack('w%d' % i, pts, dur=0.01, at=0, width=26)
    S.place('EU', 700, 500, 0.5, expr='dizzy'); S.place('NA', 1230, 500, 0.5, expr='dizzy')
    S.fx('stars', at=0, dur=3.0, who='EU'); S.fx('stars', at=0, dur=3.0, who='NA')
    S.place('AS', 1000, 250, 0.5, expr='worried'); S.place('AF', 560, 800, 0.5, expr='worried')
    S.place('OC', 1380, 820, 0.48, expr='annoyed'); S.place('SA', 980, 900, 0.48, expr='worried')
    S.place('AN', 2200, 1150)
    S.prop('remote', 'remote', 0, 0); S.attach('remote', 'AS', 1); S.set('remote', 'power', 100, 0)
    S.cam(960, 520, 1.25)
    S.wait(0.6)
    S.say('EU', 'Esto... no estaba en la pizarra.')
    S.say('NA', '¿Quién... iba ganando?')
    S.cam(960, 560, 0.85, dur=0.8)
    S.say('AS', 'Vale. Dato positivo: la máquina funciona.', expr='guilty', pose='shrug')
    S.say('OC', 'Sí. Funciona fatal.', expr='annoyed', pose='cross')
    S.expr('EU', 'worried'); S.expr('NA', 'worried')
    S.say('AF', 'No... Mirad las grietas.', expr='thinking', pose='point', look=(0.5, -0.5))
    S.say('AF', 'Cuanto más nos juntamos, más rápido se abren.', expr='worried')
    t = S.t
    S.sound('crack', at=t); S.crack('wx', [(560, 1200), (600, 960), (540, 860)], dur=0.8, at=t, width=24)
    S.expr('AF', 'determined', t + 0.3)
    S.move('AF', 560, 860, dur=0.5, at=t + 0.5, e='out'); S.pose('AF', 'grab', t + 0.9); S.set('AF', 'tremble', 3.0, at=t + 0.9)
    S.anim('wx', 'open', 0.3, 1.2, at=t + 1.0)
    S.cam(600, 820, 1.4, dur=0.6, at=t + 0.4)
    S.t = t + 1.4
    S.say('AF', '¡Esta la sujeto yo!', expr='determined')
    S.say('SA', '¿Puedes sujetar grietas con las manos?', expr='surprised')
    S.say('AF', 'Un rato. No muchos. ¡Pensad algo rápido!', expr='scared')
    t = S.t
    S.anim('wx', 'open', 1.0, 0.5, at=t + 0.3); S.set('AF', 'tremble', 0, at=t + 0.3); S.move('AF', 560, 800, dur=0.4, at=t + 0.3, e='out')
    S.pose('AF', 'idle', t + 0.3); S.sound('crack', at=t + 0.3, gain=0.6); S.expr('AF', 'tired', t + 0.4)
    S.cam(960, 560, 0.85, dur=0.6, at=t + 0.6)
    S.t = t + 1.4
    S.say('AF', 'Vale. No era tan rato.', expr='tired')
    S.n('Era la primera lección del día: si juntas continentes a la fuerza, no se unen. Se rompen.')
    S.say('SA', 'Oye... ¿y la máquina?', expr='thinking')
    S.say('AS', '¿Qué máquina?', expr='neutral')
    S.say('SA', 'La que se acaba de hundir. ¿Alguien la ha apagado?', pose='shrug')
    t = S.t
    for i, w in enumerate(('EU', 'NA', 'AF', 'OC')):
        S.look(w, (-1 if i % 2 else 1, 0), t + i * 0.2)
        S.look(w, (1 if i % 2 else -1, 0), t + 0.8 + i * 0.2)
    S.sound('crickets', at=t, gain=0.6)
    S.wait(2.2)
    S.say('AS', '...Seguro que alguien sí.', expr='guilty')
    S.wait(0.6)
    return S

def sc12_latido():
    S = new('12_latido', music='mystery')
    part(S, 2, 'OPERACIÓN ABRAZO'); S.hud('integ', 52)
    map_layout(S, 0.5)
    for w, (x, y) in {'EU': (620, 520), 'NA': (1120, 520), 'AS': (880, 320), 'AF': (560, 760), 'OC': (1180, 760), 'SA': (900, 860)}.items():
        S.place(w, x, y, 0.42, expr='worried')
    S.place('AN', 1500, 1060, 0.45, expr='mystery')
    S.prop('coco2', 'coconut', 0, 0, scale=0.8); S.attach('coco2', 'OC', 1)
    S.prop('nemo', 'glowpoint', 1700, 1200, layer=0)
    S.cam(1050, 700, 0.8)
    for i in range(14):
        S.sound('heartbeat', at=0.5 + i * 1.35, gain=0.8)
        S.fx('shock', at=0.5 + i * 1.35, dur=1.0, x=1700, y=1200, size=0.5, color=(0.5, 0.9, 1))
    S.wait(0.4)
    S.n('Ahora tenían un problema más grande. Y, además, un problema que hacía ruido.')
    S.say('NA', '¡Esto es culpa de Asia!', at=S.t, gain=0.5, expr='angry')
    S.say('AS', '¡La máquina era para ayudar!', at=S.t + 1.4, gain=0.5, expr='angry')
    S.cam(1500, 1060, 2.0, dur=1.6, at=S.t + 0.6)
    S.t += 3.2
    S.expr('AN', 'worried')
    S.say('AN', 'Ya ha empezado.', gap=0.6)
    t = S.t
    S.expr('AN', 'determined', t)
    S.move('AN', 1650, 1500, dur=3.5, at=t, e='in')
    S.sound('ice_slide', at=t)
    S.cam(1400, 960, 1.7, dur=1.4, at=t + 1.2)
    S.place('OC', 1180, 760, 0.42, expr='sleepy')
    S.look('OC', (0.7, 0.8), t + 1.0)
    S.mark('OC', '...', at=t + 2.6, dur=1.6)
    S.t = t + 4.4
    S.fade_out = 0.6
    return S

SCENES_A = [sc01_hook, sc02_title, sc03_reunion, sc04_asia_oceania, sc05_sudamerica, sc06_patron, sc06b_mapa, sc07_plan,
            sc08_cuerdas, sc09_jefes, sc10_maquina, sc11_choque, sc11b_despues, sc12_latido]
