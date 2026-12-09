# -*- coding: utf-8 -*-
# RESCATE EN EL ÁREA 51 — un ovni abduce a Brasil y los demás entran en el Área 51 a rescatarlo.
# Gancho (0:00) abducción -> plan -> jeep -> valla y foco -> patio tomado por aliens -> hangar -> conductos ->
# sala de control (el comandante, cuenta atrás) -> se separan -> laboratorio (rescate) -> reencuentro ->
# hangar final contra el comandante -> roban el platillo -> huida -> amanecer en el campamento + giro final.
FLOOR = 900
NOMBRES = dict(es='España', mx='México', ar='Argentina', us='Estados Unidos', fr='Francia', gb='Reino Unido', jp='Japón', br='Brasil',
               jefe='COMANDANTE ZORG', ca='Canadá', zzj1='Comandante Zorg', zzj2='Comandante Zorg', zzc9='Alien', voz='ALTAVOZ')
ALUMNOS = ['es', 'mx', 'ar', 'us', 'fr', 'gb', 'jp', 'br']
EP = 'RESCATE EN EL ÁREA 51'
LOGO = ('RESCATE', 'ÁREA 51')
RELOJTXT = 'DESPEGUE EN'
RELOJVEL = 1.8
OFF = ('jefe', 'voz')
TODOS = ['us', 'mx', 'ar', 'es', 'fr', 'gb', 'jp', 'br']
EQUIPO = ['us', 'mx', 'ar', 'es', 'fr', 'gb', 'jp']
BARRA = TODOS
HUDTXT = ''
SOMBREROS = {'mx': 'sombrero', 'gb': 'bombin', 'fr': 'boina'}
INT = set()
ARMAS = [('jp', 'katana'), ('us', 'bate'), ('es', 'sarten'), ('fr', 'florete'), ('gb', 'paraguas'), ('ar', 'pala'), ('mx', 'llave')]
def armas(ids): return [('arma', c, w) for c, w in ARMAS if c in ids]
def rayos(ids): return [('arma', z, 'rayo') for z in ids]
def salen(ids, lado='R', gap=.14): return [('exit', c, lado, .8 + gap * i) for i, c in enumerate(ids)] + [('wait', .5)]
def pelea(quien, alien, dir_=1, txt=None, x=960, y=420, sfx='thud'):
    b = [('golpe', quien), ('wait', .14)]
    if txt: b.append(('fx', txt, x, y, sfx))
    return b + [('ko', alien, dir_), ('wait', .35)]
def tiro(src, dst, mode='hit'): return [('laser', src, dst, mode), ('wait', .38)]
def fila(ids, x0, x1, y=905, d=1, k=.74):
    n = len(ids); return {c: (int(x0 + (x1 - x0) * i / max(1, n - 1)), y, d, k) for i, c in enumerate(ids)}

S = []

# ===================== 0. GANCHO: LA ABDUCCIÓN (segundo 0) =====================
C0 = {'br': (860, 905, 1, .82), 'es': (420, 905, 1, .8), 'mx': (1440, 905, -1, .8), 'us': (1660, 905, -1, .8),
      'ar': (240, 800, 1, .62), 'jp': (400, 790, 1, .6), 'fr': (1500, 795, -1, .6), 'gb': (1700, 790, -1, .6)}
S.append(dict(bg='camp_noche', music='chill', amb='noche', lugar='DESIERTO DE NEVADA · 23:58', hud=True, cast=C0, beats=[
    ('sfx', 'samba'), ('jump', 'br'), ('wait', .3), ('jump', 'br'),
    ('say', 'br', '¡Uhuuu! ¡Noche perfecta, amigos! ¡Samba bajo las estrellas!', 'feliz', {}),
    ('jump', 'br'), ('jump', 'mx'), ('jump', 'ar'), ('wait', .2),
    ('say', 'mx', 'Oigan... oigan... esa estrella de ahí... ¿se está moviendo?', 'sospecha', {}),
    ('prop', 'ovni', 'ovni', 2250, 120, 160, 0), ('sfx', 'ufo_hum'), ('sfx', 'theremin'), ('mus', 'misterio'),
    ('prop', 'ovni', 'ovni', 860, 300, 600, 1.6), ('emo', 'all', 'sorpresa'), ('temblor', .6), ('sfx', 'golpe_musical'), ('wait', 1.2),
    ('say', 'us', '¡¡Eso NO es una estrella!! ¡¡Al suelo!!', 'nervioso', {}),
    ('rayo', 'ovni', 4.6, 975), ('mus', 'accion'), ('wait', .3),
    ('say', 'br', '¿Qué...? ¡Ay, ay, ay! ¡Me estoy elevando! ¡SOCORROOO!', 'nervioso', {}),
    ('abduce', 'br', 'ovni', 2.6), ('go', 'es', 520, 905, .8, .3),
    ('say', 'es', '¡¡Brasil!! ¡Dame la mano! ¡No llego, no llego!', 'nervioso', {'zoom': True}),
    ('estado', 'br', 'abducido'), ('wait', .5),
    ('prop', 'ovni', 'ovni', 2500, -260, 160, 1.1), ('sfx', 'whoosh'), ('temblor', .4), ('wait', .9),
    ('say', 'es', '¡¡BRAAASIL!!', 'triste', {'zoom': True}),
    ('sfx', 'golpe_musical'), ('title', 'RESCATE', 'EN EL ÁREA 51', 1.9),
]))

# ===================== 1. EL PLAN =====================
C1 = {'es': (700, 905, 1, .82), 'ar': (470, 905, 1, .8), 'mx': (1440, 905, -1, .8), 'us': (1660, 905, -1, .82),
      'fr': (300, 800, 1, .62), 'jp': (900, 790, 1, .6), 'gb': (1580, 790, -1, .6)}
S.append(dict(bg='camp_noche', music='misterio', amb='noche', lugar='EL CAMPAMENTO', hud=True, cast=C1, beats=[
    ('say', 'ar', '¿Qué... qué acaba de pasar? ¡Decime que lo soñé!', 'nervioso', {}),
    ('say', 'fr', 'Non, non, non. Un platillo volante se ha llevado a Brasil. Delante de nuestras narices.', 'nervioso', {}),
    ('say', 'us', 'Ha ido hacia el norte. Hacia... el Área 51.', 'sospecha', {'zoom': True}),
    ('say', 'mx', '¿El Área 51? ¿Eso existe de verdad?', 'sorpresa', {}),
    ('say', 'us', 'Oficialmente... no.', 'sospecha', {}),
    ('say', 'gb', '¿Y extraoficialmente?', 'sospecha', {}),
    ('say', 'us', 'Extraoficialmente, nadie que entra vuelve a salir.', 'nervioso', {}),
    ('wait', .5), ('mus', 'heroica'),
    ('say', 'es', 'Pues nosotros vamos a entrar. Y vamos a salir. ¡Con Brasil!', 'enfadado', {'zoom': True}),
    ('emo', 'all', 'enfadado'), ('sfx', 'golpe_musical'),
    ('say', 'jp', 'Coged cualquier cosa que sirva como arma.', 'normal', {}),
] + [x for c, w in ARMAS for x in [('arma', c, w), ('wait', .2)]] + [
    ('say', 'mx', '¿Una llave inglesa? ¿Contra aliens? ¿En serio?', 'sospecha', {}),
    ('say', 'gb', 'Yo llevo un paraguas, querido. No te quejes.', 'normal', {}),
    ('say', 'us', '¡Mi jeep está detrás de las rocas! ¡En marcha!', 'enfadado', {}),
] + salen(['us', 'mx', 'gb', 'es', 'ar', 'fr', 'jp'], 'R', .1)))

# ===================== 2. EL JEEP POR EL DESIERTO =====================
JP = {'mx': (590, 668, 1, .5), 'es': (700, 668, 1, .5), 'fr': (810, 668, 1, .5), 'us': (905, 668, 1, .5),
      'ar': (645, 620, 1, .5), 'gb': (755, 620, 1, .5), 'jp': (860, 620, 1, .5)}
S.append(dict(bg='desierto_lateral', static=True, escala=1.0, scroll=1100, bache=7, music='accion', amb='jeep', lugar='CARRETERA 375 · RUMBO AL NORTE', hud=True, cast=JP,
              props=[('jeep', 'jeep', 900, 770, 900, 'front')], beats=armas(EQUIPO) + [
    ('sfx', 'arranque'), ('wait', .6),
    ('say', 'fr', '¿Y cuál es el plan para entrar en una base secreta?', 'sospecha', {}),
    ('say', 'us', 'Paso uno: llegar. Paso dos: ¡ya veremos!', 'feliz', {}),
    ('say', 'gb', 'Ah, maravilloso. Me encanta tu planificación.', 'sospecha', {}),
    ('prop', 'ov2', 'ovni', -300, 160, 170, 0), ('prop', 'ov2', 'ovni', 2300, 90, 170, 2.6), ('sfx', 'ufo_hum'),
    ('say', 'mx', '¡Ándale! ¡Miren arriba!', 'sorpresa', {}),
    ('prop', 'ov3', 'ovni', -300, 250, 120, 0), ('prop', 'ov3', 'ovni', 2300, 200, 120, 3.0), ('emo', 'all', 'sorpresa'),
    ('say', 'ar', '¡Hay más naves! ¡Y van todas hacia la base!', 'nervioso', {}),
    ('say', 'jp', 'Entonces Brasil no es el único que se han llevado.', 'sospecha', {}),
    ('say', 'es', 'Aguanta, Brasil... Ya vamos.', 'triste', {}),
    ('wait', .6),
]))

# ===================== 2b. EL OVNI PATRULLA LA CARRETERA (sin rayo: solo pasa por encima) =====================
S.append(dict(bg='desierto_lateral', static=True, escala=1.0, scroll=0, music='misterio', amb='desierto', light=.8, lugar='A 2 KM DE LA BASE', hud=True, cast=dict(JP),
              props=[('jeep', 'jeep', 900, 770, 900, 'front'), ('ovni', 'ovni', 2300, 200, 300, 'back')], beats=armas(EQUIPO) + [
    ('sfx', 'frenazo'), ('temblor', .4), ('wait', .3),
    ('say', 'us', 'Luces fuera. Que nadie se mueva.', 'susurro', {'zoom': True}),
    ('emo', 'all', 'susurro'),
    ('prop', 'ovni', 'ovni', 1600, 210, 300, 1.4), ('sfx', 'ufo_hum'), ('wait', 1.2),
    ('prop', 'ovni', 'ovni', 300, 230, 300, 6.0), ('wait', 1.2),
    ('say', 'mx', 'No respiren... no respiren...', 'susurro', {}),
    ('wait', .8), ('say', 'ar', 'Si me lleva a mí... decile a mi vieja que la quiero.', 'susurro', {}),
    ('wait', 1.0), ('prop', 'ovni', 'ovni', -400, 180, 300, 1.2), ('wait', 1.0),
    ('emo', 'all', 'normal'),
    ('say', 'gb', 'Se ha ido. Por un pelo.', 'normal', {}),
    ('say', 'us', 'Seguimos a pie. El jeep hace demasiado ruido.', 'normal', {}),
] + salen(['us', 'jp', 'gb', 'fr', 'es', 'mx', 'ar'], 'R', .1)))

# ===================== 3. LA VALLA Y EL FOCO (las rocas tapan del foco, no del espectador) =====================
V3 = fila(['es', 'mx', 'ar', 'us', 'fr', 'gb', 'jp'], 300, 1620, 930, 1, .7)
S.append(dict(bg='valla', nolibre=True, music='misterio', amb='desierto', light=.95, lugar='PERÍMETRO DEL ÁREA 51', hud=True, cast=V3,
              props=[('r1', 'roca', 450, 840, 480, 'mid:880'), ('r2', 'roca', 1260, 845, 560, 'mid:880')], beats=armas(EQUIPO) + [
    ('say', 'fr', 'La valla. Y los carteles dicen: "uso de fuerza letal autorizado".', 'nervioso', {}),
    ('say', 'mx', 'Qué bonito. Muy acogedor.', 'sospecha', {}),
    ('sfx', 'foco_on'), ('mus', 'tenso'), ('say', 'gb', '¡El foco! ¡Pegaos a las rocas, ya!', 'nervioso', {'zoom': True}),
    ('go', 'es', 330, 940, .7, .25), ('go', 'mx', 450, 940, .7, .25), ('go', 'ar', 570, 940, .7, .25),
    ('go', 'us', 1080, 945, .7, .3), ('go', 'fr', 1200, 945, .7, .3), ('go', 'gb', 1320, 945, .7, .3), ('go', 'jp', 1440, 945, .7, .3),
    ('emo', 'all', 'susurro'), ('wait', .4),
    ('foco', 1900, 450, 2.6, 1720, 580, 810), ('wait', 2.6), ('foco', 450, 450, 3.6, 1720, 580, 810), ('alerta', 3.4),
    ('say', 'gb', 'México... tu sombrero. Asoma por encima de la roca.', 'susurro', {}),
    ('say', 'mx', 'Mi sombrero no se esconde. Es parte de mi identidad.', 'susurro', {}),
    ('wait', .2), ('foco', 450, -400, 2.2, 1720, 580, 810), ('wait', 2.0),
    ('emo', 'all', 'normal'), ('say', 'us', 'Se ha ido. ¡Ahora!', 'enfadado', {}),
    ('go', 'mx', 880, 930, .7, .4), ('sfx', 'zap'), ('flash',), ('jump', 'mx'), ('fx', '¡BZZZT!', 880, 560, 'thud'), ('emo', 'mx', 'sorpresa'),
    ('say', 'mx', '¡Ayayay! ¡Está electrificada! ¡Siento los colores de mi bandera!', 'nervioso', {}), ('sfx', 'tonto'),
    ('go', 'mx', 700, 930, .7, .3),
    ('say', 'jp', 'Por eso se corta. No se toca.', 'normal', {}),
    ('go', 'jp', 900, 930, .7, .4), ('golpe', 'jp', 1), ('fx', '¡ZAS!', 960, 560, 'espada'), ('sfx', 'reja'), ('wait', .3),
    ('say', 'jp', 'Abierto. Rápido y en silencio.', 'normal', {}),
] + salen(['jp', 'gb', 'fr', 'us', 'ar', 'mx', 'es'], 'R', .1)))

# ===================== 4. EL PATIO: LA BASE ES DE LOS ALIENS =====================
# Las cajas tapan a los aliens (que patrullan por detrás) de los países (agachados delante): nadie desaparece.
P4 = fila(['es', 'mx', 'ar', 'fr', 'us', 'gb', 'jp'], 260, 1100, 935, 1, .72)
S.append(dict(bg='patio_base', nolibre=True, music='misterio', amb='base', lugar='ÁREA 51 · PATIO DE HANGARES', hud=True, cast=P4,
              props=[('c1', 'cajas', 530, 790, 400, 'mid:870'), ('c2', 'cajas', 1450, 790, 440, 'mid:870')], beats=armas(EQUIPO) + [
    ('say', 'gb', 'Qué raro. Ni un solo soldado.', 'sospecha', {}),
    ('say', 'ar', 'Mejor, che. Menos trabajo.', 'feliz', {}),
    ('sfx', 'alien_charla'), ('emo', 'all', 'sorpresa'),
    ('say', 'fr', '¡Viene alguien! ¡Agachaos junto a las cajas!', 'nervioso', {}),
    ('go', 'es', 360, 945, .72, .3), ('go', 'mx', 490, 945, .72, .3), ('go', 'ar', 620, 945, .72, .3),
    ('go', 'fr', 1260, 945, .72, .5), ('go', 'us', 1390, 945, .72, .5), ('go', 'gb', 1520, 945, .72, .5), ('go', 'jp', 1650, 945, .72, .5),
    ('emo', 'all', 'susurro'), ('wait', .3),
    ('emerge', 'zz1', 2150, 760, .5, 1450, 760, .5, 2.4), ('emerge', 'zz2', -250, 760, .5, 520, 760, .5, 2.4),
] + rayos(['zz1', 'zz2']) + [('sfx', 'alien_charla'), ('wait', .4),
    ('say', 'mx', '¿Eso... eso es un alien?', 'susurro', {}),
    ('say', 'jp', 'No hay soldados porque la base ya no es de los humanos. Es suya.', 'susurro', {'zoom': True}),
    ('go', 'zz1', 1150, 760, .5, 1.6), ('go', 'zz2', 800, 760, .5, 1.6), ('wait', .8),
    ('say', 'ar', '¡A... a... ACHÍS!', 'sorpresa', {}), ('sfx', 'scratch'), ('wait', .5),
    ('emo', 'all', 'sorpresa'), ('sfx', 'alien_alerta'), ('sfx', 'golpe_musical'), ('mus', 'accion'),
    ('go', 'zz2', 820, 880, .7, .35), ('go', 'zz1', 1120, 880, .7, .35), ('wait', .2),
] + tiro('zz2', 'ar', 'hit') + [
    ('say', 'ar', '¡Ay! ¡Me chamuscó el sol!', 'nervioso', {}),
    ('say', 'us', '¡¡ARGENTINA!! ¡A por ellos!', 'enfadado', {}),
    ('go', 'jp', 1240, 945, .72, .2)] + tiro('zz1', 'jp', 'def') + pelea('jp', 'zz1', 1, '¡ZAS!', 1120, 520, 'espada') + [
    ('go', 'es', 720, 945, .72, .2)] + pelea('es', 'zz2', -1, '¡CLONC!', 820, 520) + [
    ('emerge', 'zz3', 2150, 880, .7, 1560, 880, .7, .5), ('emerge', 'zz4', -250, 880, .7, 300, 880, .7, .5)] + rayos(['zz3', 'zz4']) + tiro('zz3', (1760, 640)) + [
    ('boom', 1760, 760, 1.0)] + tiro('zz4', 'gb', 'def') + [
    ('go', 'us', 1420, 945, .72, .2)] + pelea('us', 'zz3', 1, '¡PLONK!', 1560, 520) + [
    ('go', 'gb', 420, 945, .72, .2)] + pelea('gb', 'zz4', -1, '¡PLAF!', 300, 520) + [
    ('say', 'gb', 'Disculpe usted.', 'normal', {}),
    ('prop', 'ovp', 'ovni', 2300, 120, 300, 0), ('sfx', 'ufo_hum'), ('prop', 'ovp', 'ovni', 1440, 380, 260, 1.6), ('wait', 1.2),
    ('say', 'mx', '¡Miren! ¡La nave de Brasil! ¡Se mete en ese hangar!', 'sorpresa', {}),
    ('prop', 'ovp', 'ovni', 1440, 560, 120, 1.2), ('wait', 1.2), ('propoff', 'ovp'),
    ('say', 'es', '¡Al hangar! ¡El de la luz verde! ¡Corred!', 'enfadado', {'zoom': True}),
] + salen(['es', 'mx', 'ar', 'fr', 'us', 'gb', 'jp'], 'R', .08)))

# ===================== 5. EL HANGAR: SE LLEVAN A BRASIL =====================
H5 = fila(['gb', 'es', 'mx', 'fr', 'ar', 'us', 'jp'], 200, 860, 945, 1, .66)
S.append(dict(bg='hangar_int', music='misterio', amb='hangar', light=.95, lugar='HANGAR 18', hud=True, cast=H5,
              props=[('c3', 'cajas', 1020, 820, 300, 'mid:870')], beats=armas(EQUIPO) + [
    ('emo', 'all', 'susurro'),
    ('say', 'fr', 'Es la nave que se llevó a Brasil.', 'susurro', {}),
    ('emerge', 'br', 1150, 840, .55, 1450, 880, .6, 3.0), ('acc', 'br', 'burbuja'),
    ('emerge', 'zzc1', 1020, 840, .55, 1320, 880, .6, 3.0), ('emerge', 'zzc2', 1280, 840, .55, 1580, 880, .6, 3.0), ('sfx', 'alien_charla'),
    ('say', 'br', '¡Soltadme! ¡Que yo solo había venido a ver las estrellas!', 'nervioso', {}),
    ('emo', 'es', 'nervioso'), ('say', 'es', '¡Brasil! ¡Estamos aquí!', 'nervioso', {}),
    ('say', 'gb', 'Shhh. Si gritas, nos ven a todos.', 'susurro', {'look': 'es'}),
    ('sfx', 'ascensor'), ('go', 'br', 1700, 900, .6, 1.4), ('go', 'zzc1', 1560, 900, .6, 1.4), ('go', 'zzc2', 1760, 900, .6, 1.4),
    ('wait', 1.0), ('exit', 'br', 'R', .9), ('exit', 'zzc1', 'R', .9), ('exit', 'zzc2', 'R', .9), ('wait', .6),
    ('say', 'us', 'Lo bajan al nivel menos cinco. Y ese ascensor está lleno de aliens.', 'susurro', {}),
    ('say', 'ar', '¿Y entonces por dónde bajamos?', 'susurro', {}),
    ('say', 'mx', '¡Por ahí! ¡Por los conductos del aire!', 'feliz', {'zoom': True}),
] + salen(['mx', 'ar', 'us', 'fr', 'es', 'gb', 'jp'], 'R', .08)))

# ===================== 5b. CRUZAR EL HANGAR SIN QUE TE VEAN =====================
# El guardia patrulla POR DETRÁS de las cajas; los países cruzan por delante, agachados.
H5b = fila(['jp', 'es', 'mx', 'gb', 'fr', 'ar', 'us'], 200, 800, 945, 1, .64)
S.append(dict(bg='hangar_int', music='misterio', amb='hangar', light=.85, nolibre=True, lugar='HANGAR 18 · A OSCURAS', hud=True, cast=H5b,
              props=[('c4', 'cajas', 980, 800, 340, 'mid:870'), ('c5', 'cajas', 1480, 800, 340, 'mid:870')], beats=armas(EQUIPO) + [
    ('emerge', 'zz7', 2150, 760, .5, 1700, 760, .5, 1.4), ('arma', 'zz7', 'rayo'), ('sfx', 'alien_charla'), ('emo', 'all', 'susurro'),
    ('say', 'fr', 'La rejilla del conducto está al fondo. Hay que pasar sin que nos vea.', 'susurro', {}),
    ('go', 'zz7', 1220, 760, .5, 1.6), ('foco', 1500, 700, 3.0, 1220, 700, 860), ('wait', .8),
    ('go', 'jp', 940, 945, .64, .5), ('go', 'es', 1060, 945, .64, .55), ('go', 'mx', 1180, 945, .64, .6), ('wait', .9),
    ('go', 'zz7', 1600, 760, .5, 1.2), ('wait', .5),
    ('go', 'gb', 820, 945, .64, .5), ('go', 'fr', 700, 945, .64, .55), ('go', 'ar', 580, 945, .64, .55), ('go', 'us', 460, 945, .64, .55),
    ('sfx', 'clonc'), ('emo', 'all', 'sorpresa'), ('wait', .3),
    ('say', 'us', 'Perdón... una lata.', 'susurro', {}),
    ('go', 'zz7', 1300, 760, .5, .7), ('sfx', 'alien_charla'), ('wait', .3),
    ('go', 'zz7', 1300, 900, .62, .45), ('foco', 1300, 1000, 1.2, 1300, 700, 940),
    ('say', 'gb', 'Quietos. Ni un parpadeo.', 'susurro', {}),
    ('wait', .5), ('go', 'jp', 1190, 945, .64, .15)] + pelea('jp', 'zz7', 1, '¡ZAS!', 1300, 560, 'espada') + [
    ('emo', 'all', 'normal'), ('say', 'jp', 'Despejado.', 'normal', {}),
    ('say', 'mx', 'Japón... a veces me das un poquito de miedo.', 'nervioso', {}),
] + salen(['jp', 'es', 'mx', 'gb', 'fr', 'ar', 'us'], 'R', .08)))

# ===================== 6. LOS CONDUCTOS (perspectiva: vienen hacia cámara) =====================
VP = (960, 560)
def gatea(c, x, k, dur=1.6): return [('emerge', c, VP[0], VP[1], .18, x, int(560 + (930 - 560) * ((k - .3) / .42) ** 1.2), k, dur), ('wait', .25)]
S.append(dict(bg='conducto', static=True, escala=1.0, music='tenso', amb='conducto', light=.9, motas=(200, 220, 230), lugar='CONDUCTOS DE VENTILACIÓN', hud=True, cast={}, beats=
    gatea('mx', 760, .62) + gatea('ar', 1160, .62) + gatea('us', 600, .5) + gatea('gb', 1320, .5) + gatea('es', 960, .72) + [('sfx', 'conducto')] +
    gatea('fr', 860, .42) + gatea('jp', 1060, .42) + [
    ('say', 'gb', 'Nunca pensé que diría esto, pero echo de menos el jeep.', 'susurro', {}),
    ('say', 'fr', 'Según los planos, la sala de control está justo debajo.', 'susurro', {}),
    ('say', 'ar', 'Esperen... me atasqué. ¡Me atasqué!', 'nervioso', {}),
    ('say', 'us', 'Demasiado asado, Argentina.', 'sospecha', {}),
    ('go', 'us', 1080, 930, .5, .3), ('fx', '¡POP!', 1160, 600, 'pop'), ('go', 'ar', 1260, 930, .62, .2), ('wait', .3),
    ('sfx', 'conducto'), ('wait', .5),
    ('say', 'mx', 'Oigan... ¿alguien más oye eso?', 'susurro', {}),
    ('emerge', 'zz4', VP[0], VP[1], .15, 960, 760, .5, 1.0), ('sfx', 'alien_charla'), ('emo', 'all', 'sorpresa'),
    ('say', 'ar', '¡Atrás, bicho!', 'enfadado', {}),
    ('go', 'ar', 1040, 930, .62, .2)] + pelea('ar', 'zz4', -1, '¡PUMBA!', 960, 520) + [
    ('emerge', 'zz5', VP[0], VP[1], .15, 960, 660, .3, .8), ('arma', 'zz5', 'rayo'), ('sfx', 'alien_charla'),
    ('laser', 'zz5', (700, 820)), ('wait', .35), ('laser', 'zz5', (1250, 820)), ('wait', .35),
    ('say', 'mx', '¡Nos dispara por el tubo! ¡Agáchense!', 'nervioso', {}),
    ('laser', 'zz5', (960, 760), 'hit'), ('wait', .3),
    ('sfx', 'golpe_metal'), ('temblor', .5), ('wait', .3),
    ('say', 'us', 'Eso ha sonado a... rejilla rota.', 'nervioso', {}),
    ('sfx', 'crash'), ('temblor', 1.0), ('flash',), ('dark', .6), ('wait', .5),
]))

# ===================== 7. SALA DE CONTROL: EL COMANDANTE ZORG =====================
def cae(c, x, k=.74): return [('emerge', c, x, -250, k, x, 915, k, .35), ('fx', '¡PUMBA!', x, 520, 'thud'), ('wait', .12)]
S.append(dict(bg='sala_control', music='misterio', amb='base', lugar='NIVEL -5 · SALA DE CONTROL', hud=True, cast={}, beats=
    cae('us', 520) + cae('mx', 760) + cae('gb', 1000) + cae('ar', 1240) + cae('fr', 1460) + cae('es', 300) + cae('jp', 1680) + armas(EQUIPO) + [
    ('say', 'mx', 'Auch... Aterrizaje... perfecto.', 'triste', {}),
    ('go', 'fr', 1000, 915, .74, .6), ('sfx', 'teclado'),
    ('say', 'fr', 'Dadme diez segundos. No hay sistema que se le resista a Francia.', 'coqueto', {}),
    ('sfx', 'hacker'), ('wait', .5),
    ('prop', 'pant', 'alien_jefe', 960, 245, 250, 0), ('sfx', 'estatica'), ('flash',), ('emo', 'all', 'sorpresa'), ('sfx', 'golpe_musical'), ('mus', 'tenso'),
    ('say', 'jefe', 'Terrícolas. Os estaba esperando.', 'normal', {}),
    ('say', 'jefe', 'Vuestro amigo es el espécimen más fascinante de vuestro planeta. Una bola que no deja de bailar.', 'normal', {}),
    ('say', 'jefe', 'En cinco minutos, mi nave despega. Y él viene con nosotros.', 'normal', {}),
    ('reloj', 5), ('sfx', 'zumbador'),
    ('say', 'es', '¡Escúchame bien, cabezón! ¡Brasil no se va a ningún sitio!', 'enfadado', {'zoom': True}),
    ('say', 'jefe', 'Eso ya lo veremos. Guardias.', 'normal', {}),
    ('propoff', 'pant'), ('sfx', 'estatica'), ('alerta', 3.5), ('mus', 'accion'),
    ('sfx', 'puerta'), ('emerge', 'zz8', 2150, 900, .74, 1500, 900, .74, .5), ('emerge', 'zz9', -250, 900, .74, 420, 900, .74, .5), ('arma', 'zz8', 'rayo'), ('arma', 'zz9', 'rayo'),
] + tiro('zz8', (1000, 300)) + [('boom', 1000, 300, .9)] + tiro('zz9', 'es', 'def') + [
    ('go', 'gb', 1380, 915, .74, .2)] + pelea('gb', 'zz8', 1, '¡PLAF!', 1500, 520) + [
    ('go', 'es', 540, 915, .74, .2)] + pelea('es', 'zz9', -1, '¡CLONC!', 420, 520) + [
    ('say', 'fr', 'El laboratorio está al final del pasillo B. ¡Corred!', 'nervioso', {}),
] + salen(['es', 'mx', 'gb', 'fr', 'ar', 'us', 'jp'], 'R', .08)))

# ===================== 8. PASILLO B: SE SEPARAN =====================
P8 = {'us': (620, 930, 1, .74), 'jp': (800, 935, 1, .74), 'ar': (980, 935, -1, .74), 'es': (1150, 930, -1, .74),
      'mx': (1320, 935, -1, .74), 'fr': (1490, 930, -1, .74), 'gb': (1660, 935, -1, .74)}
def llega(z, x, k=.55, dur=1.0): return [('emerge', z, 960, 540, .2, x, 810, k, dur), ('arma', z, 'rayo')]
S.append(dict(bg='pasillo', music='accion', amb='base', light=.95, lugar='PASILLO B', hud=True, humo=(150, 170, 160), cast=P8, beats=armas(EQUIPO) + [
    ('sfx', 'alarma'), ('sfx', 'puerta'),
] + llega('zz1', 820) + llega('zz2', 1100) + [('sfx', 'alien_charla'), ('wait', .3)] + tiro('zz1', 'jp', 'def') + tiro('zz2', (1300, 620)) + [
    ('say', 'us', '¡Son demasiados! ¡Así no llegamos nunca! ¡Hay que separarse!', 'enfadado', {}),
    ('say', 'jp', 'Nosotros tres los entretenemos. ¡Id a por Brasil!', 'enfadado', {'zoom': True}),
    ('say', 'ar', '¡Dale, andá! ¡Esto lo arreglamos nosotros!', 'enfadado', {}),
    ('say', 'es', '¡Os debemos una! ¡Y no os hagáis los héroes!', 'feliz', {}),
] + salen(['es', 'mx', 'fr', 'gb'], 'R', .1) + llega('zz3', 960, .6, .8) + tiro('zz3', 'us') + [
    ('estado', 'us', 'herido'), ('say', 'us', '¡Ay! ¡Me ha chamuscado la bandera!', 'nervioso', {}),
    ('go', 'jp', 860, 935, .74, .2)] + pelea('jp', 'zz1', -1, '¡ZAS!', 820, 520, 'espada') + [
    ('go', 'us', 1060, 930, .74, .2)] + pelea('us', 'zz2', 1, '¡PLONK!', 1100, 520) + tiro('zz3', (980, 560), 'def') + [
    ('boom', 700, 560, .8), ('go', 'ar', 960, 935, .74, .2)] + pelea('ar', 'zz3', 1, '¡CLONC!', 960, 520) + [
    ('say', 'jp', 'Vienen más. Respirad hondo... y aguantad.', 'enfadado', {}),
] + llega('zz4', 860, .6, .8) + llega('zz5', 1060, .6, .8) + [('sfx', 'alien_charla')] + tiro('zz4', 'ar', 'def') + [
    ('say', 'ar', '¡La pala también sirve de escudo, vieja!', 'feliz', {}),
    ('go', 'us', 1000, 930, .74, .2), ('golpe', 'us', 1), ('wait', .14), ('fx', '¡JONRÓN!', 1250, 330, 'batazo'), ('ko', 'zz5', 1), ('wait', .3),
    ('go', 'jp', 900, 935, .74, .2)] + pelea('jp', 'zz4', -1, '¡ZAS!', 860, 520, 'espada') + llega('zz6', 960, .6, .7) + tiro('zz6', (700, 500)) + [
    ('boom', 640, 520, .7), ('say', 'us', '¡No se acaban nunca!', 'nervioso', {}),
    ('go', 'ar', 900, 935, .74, .2)] + pelea('ar', 'zz6', 1, '¡CLONC!', 960, 520) + [
]))

# ===================== 8b. LAS CELDAS: CANADÁ =====================
C8b = {'es': (330, 930, 1, .74), 'mx': (510, 935, 1, .74), 'fr': (690, 930, 1, .74), 'gb': (870, 935, 1, .74), 'ca': (1420, 760, -1, .6)}
S.append(dict(bg='pasillo', music='misterio', amb='base', light=.62, lugar='NIVEL -5 · CELDAS', hud=True, cast=C8b, beats=armas(['es', 'mx', 'fr', 'gb']) + [
    ('acc', 'ca', 'burbuja'),
    ('say', 'ca', '¡Eh! ¡Eh, vosotros! ¡Por aquí!', 'nervioso', {}),
    ('emo', 'all', 'sorpresa'),
    ('say', 'gb', '¿Canadá? ¿Qué haces tú aquí?', 'sorpresa', {}),
    ('say', 'ca', 'Me abdujeron en 2019, eh. Nadie se dio cuenta de que faltaba.', 'triste', {}),
    ('say', 'mx', 'Ahora que lo dices... no, nadie.', 'sospecha', {}), ('sfx', 'tonto'),
    ('say', 'ca', 'Vuestro amigo brasileño está en el laboratorio. ¡Daos prisa! Y cuidado con Zorg: es más duro de lo que parece.', 'nervioso', {}),
    ('say', 'es', 'Volvemos a por ti, Canadá. Te lo prometo.', 'normal', {'look': 'ca'}),
] + salen(['es', 'mx', 'fr', 'gb'], 'R', .1)))

# ===================== 9. EL LABORATORIO: RESCATE =====================
L9 = {'es': (260, 920, 1, .74), 'mx': (430, 925, 1, .74), 'fr': (600, 920, 1, .74), 'gb': (770, 925, 1, .74),
      'zzc1': (1180, 880, -1, .6), 'zzc2': (1380, 885, -1, .6), 'zzc3': (1560, 880, -1, .6), 'br': (1722, 470, -1, .5)}
S.append(dict(bg='laboratorio', music='misterio', amb='lab', lugar='NIVEL -5 · LABORATORIO', hud=True, cast=L9, beats=armas(['es', 'mx', 'fr', 'gb']) + [
    ('acc', 'br', 'burbuja'),
    ('say', 'fr', 'Ahí está. ¡Mon Dieu! Le están haciendo... experimentos.', 'nervioso', {}),
    ('laser', 'zzc1', 'br'), ('wait', .5),
    ('say', 'br', '¡Jajaja! ¡Eso hace cosquillas!', 'feliz', {}),
    ('sfx', 'samba'),
    ('jump', 'zzc1'), ('jump', 'zzc2'), ('wait', .25), ('jump', 'zzc3'), ('jump', 'br'), ('wait', .25), ('jump', 'zzc1'), ('jump', 'zzc2'),
    ('say', 'mx', '¿Están... bailando?', 'sospecha', {}),
    ('say', 'br', '¡Chicos! ¡Les he enseñado a bailar samba! ¡Llevan una hora así!', 'feliz', {}),
    ('jump', 'zzc3'), ('jump', 'zzc1'),
    ('say', 'es', 'Brasil, ¿estás bien?', 'nervioso', {}),
    ('say', 'br', 'Estoy dentro de una burbuja, España. He estado mejor.', 'triste', {}),
    ('sfx', 'alien_alerta'), ('emo', 'all', 'sorpresa'), ('sfx', 'golpe_musical'), ('mus', 'accion'),
    ('go', 'zzc1', 1000, 905, .62, .3), ('go', 'gb', 880, 935, .74, .2)] + pelea('gb', 'zzc1', 1, '¡PLAF!', 1000, 520) + [
    ('go', 'zzc2', 1100, 910, .62, .3), ('go', 'mx', 980, 935, .74, .2)] + pelea('mx', 'zzc2', 1, '¡CLANC!', 1100, 520) + [
    ('go', 'zzc3', 1250, 905, .62, .3), ('go', 'es', 1130, 930, .74, .25)] + pelea('es', 'zzc3', 1, '¡CLONC!', 1250, 520) + [
    ('go', 'fr', 1480, 920, .74, .6), ('sfx', 'teclado'),
    ('say', 'fr', 'El código para abrir la cápsula es... ¿"samba"? En serio...', 'sospecha', {}),
    ('sfx', 'puerta'), ('flash',), ('acc', 'br', None), ('go', 'br', 1660, 925, .76, .5), ('estado', 'br', 'ok'), ('emo', 'all', 'feliz'),
    ('jump', 'br'), ('jump', 'es'), ('sfx', 'vitores'), ('mus', 'emotiva'),
    ('say', 'br', '¡Sabía que vendríais! ¡Lo sabía, lo sabía!', 'feliz', {}),
    ('say', 'es', 'Siempre. Aquí no se deja a nadie atrás.', 'feliz', {'look': 'br'}),
    ('sfx', 'estatica'),
    ('mus', 'tenso'), ('say', 'jefe', 'Muy conmovedor. Pero nadie sale de mi base.', 'normal', {}),
    ('say', 'gb', 'Los demás siguen en el pasillo. ¡Vamos!', 'nervioso', {}),
] + salen(['es', 'br', 'mx', 'fr', 'gb'], 'L', .1)))

# ===================== 9b. EL LABORATORIO SE LLENA DE GAS =====================
L9b = {'es': (520, 930, 1, .74), 'br': (700, 930, 1, .74), 'mx': (880, 935, 1, .74), 'gb': (1060, 935, 1, .74), 'fr': (1600, 930, -1, .74)}
S.append(dict(bg='laboratorio', music='tenso', amb='lab', light=.9, lugar='NIVEL -5 · LABORATORIO', hud=True, humo=(120, 230, 120), cast=L9b, beats=armas(['es', 'mx', 'fr', 'gb']) + [
    ('sfx', 'portazo'), ('temblor', .5), ('sfx', 'gas'), ('alerta', 2.5), ('emo', 'all', 'sorpresa'),
    ('say', 'voz', 'Protocolo de contención activado. Liberando gas somnífero.', 'normal', {}),
    ('say', 'mx', '¿Gas somnífero? ¡Pero si ya es casi la una de la madrugada!', 'nervioso', {}),
    ('say', 'gb', 'Tapaos la boca. Francia, la puerta.', 'nervioso', {}),
    ('sfx', 'teclado'), ('say', 'fr', '¡Lo intento! ¡Este teclado tiene treinta y siete letras!', 'nervioso', {}),
    ('emo', 'br', 'triste'), ('say', 'br', 'Chicos... qué sueño... me está entrando...', 'triste', {}),
    ('say', 'es', '¡Brasil, no te duermas! ¡Canta algo!', 'nervioso', {'look': 'br'}),
    ('sfx', 'samba'), ('jump', 'br'), ('wait', .3), ('jump', 'br'),
    ('sfx', 'hacker'), ('sfx', 'puerta'), ('flash',),
    ('say', 'fr', '¡Abierta! ¡Fuera, fuera!', 'feliz', {}),
] + salen(['fr', 'gb', 'mx', 'br', 'es'], 'R', .1)))

# ===================== 10. PASILLO B: ACORRALADOS + LA SAMBA =====================
P10 = {'us': (760, 935, 1, .76), 'jp': (960, 935, 1, .76), 'ar': (1160, 935, -1, .76),
       'zz1': (560, 820, 1, .58), 'zz2': (1360, 820, -1, .58), 'zz3': (820, 760, 1, .48), 'zz4': (1100, 760, -1, .48)}
S.append(dict(bg='pasillo', music='accion', amb='base', light=.9, lugar='PASILLO B', hud=True, humo=(150, 170, 160), cast=P10, beats=armas(['us', 'jp', 'ar']) + rayos(['zz1', 'zz2', 'zz3', 'zz4']) + [
    ('say', 'ar', '¡Nos tienen rodeados, che! ¡No hay salida!', 'nervioso', {}),
] + tiro('zz1', 'jp', 'def') + tiro('zz2', (1250, 600)) + [
    ('say', 'us', 'Chicos... ha sido un honor.', 'triste', {}),
    ('enter', 'br', 'L', 300, .5, 935, .76), ('enter', 'es', 'L', 460, .5, 935, .76), ('enter', 'mx', 'L', 160, .5, 935, .7),
    ('mus', 'chill'), ('say', 'br', '¡Música, maestro!', 'feliz', {'zoom': True}),
    ('sfx', 'samba'), ('jump', 'zz1'), ('jump', 'zz2'), ('wait', .25), ('jump', 'zz3'), ('jump', 'zz4'), ('wait', .25), ('jump', 'zz1'), ('jump', 'zz2'),
    ('say', 'mx', '¡Los aliens no pueden resistirse a la samba!', 'feliz', {}),
    ('jump', 'zz3'), ('jump', 'zz4'), ('jump', 'br'),
    ('say', 'jp', 'Es lo más raro que he visto nunca. ¡Corred!', 'sorpresa', {}), ('mus', 'accion'),
    ('say', 'us', '¡Al hangar! ¡Si despega la nave sin nosotros, nos quedamos aquí para siempre!', 'enfadado', {}),
] + salen(['us', 'jp', 'ar', 'br', 'es', 'mx'], 'R', .08)))

# ===================== 11. HANGAR: EL COMANDANTE =====================
H11 = {'es': (260, 935, 1, .76), 'br': (420, 935, 1, .76), 'mx': (580, 935, 1, .74), 'us': (1360, 935, -1, .76), 'jp': (1520, 935, -1, .76),
       'ar': (1680, 935, -1, .74), 'fr': (180, 830, 1, .58), 'gb': (1760, 830, -1, .58)}
S.append(dict(bg='hangar_bajo', music='epica', amb='hangar', lugar='HANGAR 18 · EL DESPEGUE', hud=True, humo=(120, 200, 140), cast=H11, beats=armas(EQUIPO) + [
    ('emerge', 'zzj1', 960, 600, .5, 960, 920, 1.2, .9), ('sfx', 'golpe'), ('sfx', 'golpe_musical'), ('temblor', .6), ('fx', '¡BOOM!', 960, 420, 'boom'),
    ('emerge', 'zz5', 2150, 880, .7, 1180, 880, .7, .6), ('emerge', 'zz6', -250, 880, .7, 740, 880, .7, .6),
] + rayos(['zz5', 'zz6', 'zzj1']) + [
    ('say', 'zzj1', '¡BASTA! Nadie... toca... mi nave.', 'enfadado', {}),
    ('say', 'us', '¿Tu nave? ¡Esto es territorio de los Estados Unidos!', 'enfadado', {}),
    ('say', 'zzj1', 'Ya no.', 'enfadado', {}),
] + tiro('zzj1', 'jp', 'def') + tiro('zz5', (1500, 640)) + [
    ('go', 'mx', 640, 935, .74, .2)] + pelea('mx', 'zz6', -1, '¡CLANC!', 740, 520) + [
    ('go', 'jp', 1290, 935, .76, .2)] + pelea('jp', 'zz5', 1, '¡ZAS!', 1180, 520, 'espada') + tiro('zzj1', (1760, 700)) + [
    ('boom', 1760, 760, 1.3), ('say', 'ar', '¡Casi! ¡Que me despeinás!', 'nervioso', {}),
    ('say', 'es', '¡Todos a la vez! ¡Ahora!', 'enfadado', {'zoom': True}),
    ('go', 'us', 1120, 935, .76, .25), ('go', 'es', 800, 935, .76, .25), ('go', 'jp', 1180, 935, .76, .25),
    ('golpe', 'es', 1), ('golpe', 'us', -1), ('golpe', 'jp', -1), ('wait', .15), ('fx', '¡KA-BOOM!', 960, 420, 'boom'), ('ko', 'zzj1', 1), ('wait', .8),
    ('emo', 'all', 'feliz'), ('go', 'us', 980, 935, .76, .4), ('go', 'jp', 1120, 935, .76, .4), ('go', 'ar', 1250, 935, .74, .4), ('go', 'es', 640, 935, .76, .4),
    ('say', 'mx', '¡Toma! ¡Fuera de aquí, cabezón!', 'feliz', {}),
    ('emerge', 'zzj2', 2200, 900, 1.2, 1560, 920, 1.2, .5), ('arma', 'zzj2', 'rayo'), ('temblor', .8), ('sfx', 'golpe'), ('emo', 'all', 'sorpresa'), ('mus', 'epica'),
    ('say', 'zzj2', '¿Creíais que sería tan fácil, terrícolas?', 'enfadado', {}),
    ('say', 'br', '¡Pero si tiene la corona torcida!', 'nervioso', {}),
    ('say', 'zzj2', '¡Silencio, espécimen!', 'enfadado', {}),
    ('go', 'gb', 1400, 935, .66, .3)] + tiro('zzj2', 'gb', 'def') + [('boom', 1560, 760, 1.1), ('wait', .2)] + [
    ('say', 'gb', 'Un paraguas inglés. Nunca salgas de casa sin él.', 'normal', {'zoom': True}),
    ('ko', 'zzj2', 1), ('fx', '¡ZAS!', 1560, 460, 'boom'), ('wait', .6),
    ('sfx', 'despegue'), ('temblor', 1.0),
    ('say', 'fr', '¡La nave se está encendiendo sola! ¡Va a despegar!', 'nervioso', {}),
    ('say', 'us', 'Pues que despegue... ¡con nosotros dentro!', 'enfadado', {'zoom': True}),
    ('say', 'gb', '¿Perdón?', 'sorpresa', {}),
    ('sfx', 'rayo_tractor'), ('flash',),
    ('abduce', 'es', (900, 380), 1.4), ('wait', .15), ('abduce', 'br', (960, 380), 1.4), ('wait', .15), ('abduce', 'mx', (1000, 380), 1.4),
    ('wait', .15), ('abduce', 'us', (940, 380), 1.4), ('abduce', 'jp', (980, 380), 1.4), ('wait', .15), ('abduce', 'ar', (960, 380), 1.4),
    ('abduce', 'fr', (920, 380), 1.4), ('abduce', 'gb', (1010, 380), 1.4),
    ('say', 'gb', '¡Odio los ascensores alienígenas!', 'nervioso', {}),
    ('wait', .8),
]))

# ===================== 12. CABINA DEL PLATILLO =====================
U12 = {'jp': (960, 960, 1, .8), 'us': (620, 960, 1, .76), 'es': (1300, 960, -1, .76), 'br': (1490, 960, -1, .74),
       'mx': (430, 960, 1, .74), 'ar': (1680, 960, -1, .72), 'fr': (260, 960, 1, .7), 'gb': (790, 960, 1, .7)}
S.append(dict(bg='ufo_cabina', music='aventura', amb='nave', lugar='DENTRO DEL PLATILLO', hud=True, cast=U12, beats=[
    ('say', 'mx', 'Bueno... ¿alguien sabe pilotar esto?', 'nervioso', {}),
    ('say', 'jp', 'He jugado a muchos videojuegos.', 'normal', {}),
    ('say', 'gb', 'Eso no me tranquiliza en absoluto.', 'sospecha', {}),
    ('reloj', None),
    ('sfx', 'despegue'), ('temblor', 1.6), ('emo', 'all', 'sorpresa'), ('wait', .6),
    ('say', 'br', 'Oye, ¿y este botón rojo qué hace?', 'feliz', {}),
    ('say', 'es', '¡¡NO TOQUES NADA!!', 'nervioso', {'zoom': True}),
    ('sfx', 'boton'), ('flash',), ('temblor', 1.4), ('sfx', 'crash'),
    ('say', 'jp', '¡Agarraos! ¡Vamos a salir por el techo!', 'enfadado', {}),
    ('wait', .6),
]))

# ===================== 13. LA HUIDA: EL PLATILLO REVIENTA EL TECHO =====================
S.append(dict(bg='base_lejos', static=True, music='heroica', amb='desierto', lugar='ÁREA 51 · 00:51', hud=True, cast={}, beats=[
    ('wait', .5), ('sfx', 'alarma'), ('wait', .4),
    ('prop', 'ovni', 'ovni', 1150, 690, 90, 0), ('boom', 1150, 700, 1.6), ('sfx', 'crash'), ('wait', .5), ('boom', 1020, 720, 1.0), ('wait', .3),
    ('prop', 'ovni', 'ovni', 900, 420, 260, .9), ('sfx', 'ufo_hum'), ('wait', .9),
    ('prop', 'ovni', 'ovni', 1350, 330, 330, .6), ('fx', '¡FIUUUM!', 960, 200, 'swish'), ('wait', .6),
    ('prop', 'ovni', 'ovni', 700, 240, 420, .6), ('wait', .6),
    ('prop', 'ovni', 'ovni', 2400, -150, 500, 1.1), ('sfx', 'whoosh'), ('wait', 1.3),
]))

# ===================== 13b. CABINA: NOS PERSIGUEN =====================
S.append(dict(bg='ufo_cabina', music='accion', amb='nave', lugar='PERSECUCIÓN', hud=True, cast=dict(U12), beats=[
    ('sfx', 'laser'), ('temblor', .7), ('flash',), ('boom', 1650, 560, .45),
    ('say', 'fr', '¡Nos persiguen dos naves! ¡Y nos están disparando!', 'nervioso', {}),
    ('sfx', 'laser'), ('temblor', .6), ('boom', 300, 600, .45), ('emo', 'all', 'sorpresa'),
    ('say', 'jp', 'Sujetaos. Voy a probar una cosa que vi en una película.', 'normal', {}),
    ('sfx', 'whoosh'), ('temblor', 1.2), ('emo', 'all', 'nervioso'),
    ('say', 'gb', '¡Estamos boca abajo! ¡Mi té se va a caer!', 'nervioso', {}),
    ('say', 'mx', '¿Qué té? ¡Si no traías té!', 'sospecha', {}),
]))
S.append(dict(bg='base_lejos', static=True, music='accion', amb='desierto', light=.95, lugar='CIELO DE NEVADA', hud=True, cast={}, beats=[
    ('prop', 'ovni', 'ovni', -300, 300, 300, 0), ('prop', 'ovA', 'ovni', -700, 380, 260, 0), ('prop', 'ovB', 'ovni', -800, 200, 240, 0),
    ('prop', 'ovni', 'ovni', 900, 260, 300, 1.4), ('prop', 'ovA', 'ovni', 400, 340, 260, 1.4), ('prop', 'ovB', 'ovni', 300, 170, 240, 1.4), ('sfx', 'ufo_hum'), ('wait', 1.2),
    ('laser', (480, 340), (880, 280)), ('wait', .3), ('laser', (380, 180), (900, 240)), ('wait', .4),
    ('prop', 'ovni', 'ovni', 960, 120, 300, .5), ('wait', .2), ('prop', 'ovA', 'ovni', 900, 180, 260, .6), ('prop', 'ovB', 'ovni', 980, 120, 240, .6), ('wait', .6),
    ('boom', 940, 150, 1.6), ('propoff', 'ovA'), ('propoff', 'ovB'), ('prop', 'ovni', 'ovni', 1500, 330, 300, .7), ('fx', '¡CRASH!', 960, 300, 'crash'), ('wait', 1.0),
    ('prop', 'ovni', 'ovni', 2400, 150, 300, .9), ('wait', 1.0),
]))

# ===================== 13c. SIN ENERGÍA =====================
S.append(dict(bg='ufo_cabina', music='misterio', amb='nave', light=.7, lugar='SOBRE EL DESIERTO', hud=True, cast=dict(U12), beats=[
    ('sfx', 'apagon'), ('dark', 1.6), ('emo', 'all', 'sorpresa'), ('wait', .6),
    ('say', 'jp', 'Mala noticia. Nos hemos quedado sin energía.', 'nervioso', {}),
    ('say', 'us', '¿Y la buena noticia?', 'nervioso', {}),
    ('say', 'jp', 'Que caeremos muy rápido. No dolerá mucho.', 'normal', {}),
    ('temblor', 1.5), ('sfx', 'whoosh'),
    ('say', 'es', '¡Brasil! ¡El botón rojo! ¡Púlsalo otra vez!', 'nervioso', {'zoom': True}),
    ('say', 'br', '¿Ahora sí puedo tocar cosas?', 'sospecha', {}),
    ('say', 'gb', '¡¡SÍ!! ¡¡PÚLSALO!!', 'enfadado', {}),
    ('sfx', 'boton'), ('flash',), ('sfx', 'despegue'), ('temblor', .8), ('emo', 'all', 'feliz'), ('mus', 'heroica'), ('sfx', 'golpe_musical'), ('wait', .8),
]))

# ===================== 14. CABINA: LIBRES =====================
U14 = dict(U12)
S.append(dict(bg='ufo_cabina', music='emotiva', amb='nave', lugar='RUMBO AL CAMPAMENTO', hud=True, cast=U14, beats=[
    ('emo', 'all', 'feliz'), ('sfx', 'vitores'),
    ('say', 'ar', '¡Lo logramos! ¡Estamos fuera!', 'feliz', {}),
    ('say', 'br', 'Chicos... gracias por venir a buscarme. De verdad.', 'feliz', {}),
    ('say', 'es', 'Para eso están los amigos. Aunque haya que entrar en el Área 51.', 'feliz', {'look': 'br'}),
    ('say', 'us', 'Y robar un platillo volante.', 'feliz', {}),
    ('say', 'jp', 'Prestar. Lo hemos tomado prestado.', 'normal', {}),
    ('say', 'mx', 'Lo que pasa en el Área 51, se queda en el Área 51.', 'feliz', {}),
    ('wait', .5),
]))

# ===================== 15. AMANECER EN EL CAMPAMENTO + GIRO FINAL (~8:00) =====================
F15 = {'es': (330, 935, 1, .8), 'br': (520, 935, 1, .8), 'mx': (710, 935, 1, .78), 'us': (1450, 935, -1, .8), 'jp': (1630, 935, -1, .78),
       'ar': (240, 830, 1, .6), 'fr': (1500, 830, -1, .6), 'gb': (1700, 830, -1, .6)}
S.append(dict(bg='camp_amanecer', music='heroica', amb='amanecer', lugar='EL CAMPAMENTO · AMANECER', hud=True, cast={}, beats=[
    ('prop', 'ovni', 'ovni', 1050, -250, 520, 0, 'back'), ('sfx', 'ufo_hum'), ('prop', 'ovni', 'ovni', 1050, 600, 520, 2.2), ('wait', 2.2),
    ('temblor', .5), ('sfx', 'golpe'), ('rayo', 'ovni', 3.4, 975), ('wait', .3),
] + [x for c, (xx, yy, d, k) in F15.items() for x in [('emerge', c, 1050, 700, .3, xx, yy, k, .7), ('wait', .1)]] + [
    ('wait', .6), ('emo', 'all', 'feliz'),
    ('say', 'us', 'Bueno... ¿y ahora qué hacemos con un platillo volante?', 'sospecha', {}),
    ('say', 'gb', 'Oficialmente... no existe.', 'normal', {}),
    ('emo', 'all', 'feliz'), ('sfx', 'risas'),
    ('say', 'fr', 'Yo me lo quedo. Quedará precioso en París.', 'coqueto', {}),
    ('say', 'ar', 'Ni loco. Ese platillo se viene a Buenos Aires, che.', 'enfadado', {}),
    ('say', 'mx', 'Lo justo es echarlo a suertes. Con un partido de fútbol.', 'feliz', {}),
    ('say', 'br', '¡Esto hay que celebrarlo! ¡Samba para todos!', 'feliz', {'zoom': True}),
    ('mus', 'chill'), ('sfx', 'samba'), ('jump', 'br'), ('jump', 'mx'), ('jump', 'es'), ('wait', .25), ('jump', 'ar'), ('jump', 'us'), ('jump', 'fr'), ('jump', 'jp'), ('jump', 'gb'),
    ('confeti', 2.0), ('wait', .8),
    ('emerge', 'zzc9', 1050, 700, .2, 1050, 900, .5, .8), ('sfx', 'alien_charla'),
    ('mus', 'misterio'), ('say', 'zzc9', '¿...Samba?', 'feliz', {}), ('sfx', 'golpe_musical'),
    ('emo', 'all', 'sorpresa'), ('sfx', 'trueno'), ('wait', .8),
    ('say', 'us', 'Oye... ¿no nos estamos olvidando de alguien?', 'sospecha', {}),
    ('wait', .6), ('say', 'es', '...Canadá.', 'triste', {}), ('sfx', 'trombon'), ('wait', 1.2),
    ('title', '¿CONTINUARÁ?', 'Suscríbete para la parte 2', 2.4),
]))
