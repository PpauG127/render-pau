# Uso: python render_gh.py <parte> <nº partes> <carpeta salida>
# Renderiza en paralelo las escenas asignadas a esta máquina (reparto equilibrado por duración).
import sys, os, subprocess, time
import cairocffi as cairo
from engine import W, H, FPS
import world, mbuild

def nframes(sc):
    return int(round(sc.duration * FPS))

def render_scene(sc, path):
    n = nframes(sc)
    tmp = path + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', '%dx%d' % (W, H), '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp],
                         stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    for i in range(n):
        ctx.save(); world.render(sc, i / FPS, ctx); ctx.restore(); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp, path)
    return n

if __name__ == '__main__':
    part, nparts, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    os.makedirs(out, exist_ok=True)
    scs, T = mbuild.build(dry=True)
    order = sorted(range(len(scs)), key=lambda i: -scs[i].duration)
    loads = [0.0] * nparts; assign = {}
    for i in order:
        k = loads.index(min(loads)); assign[i] = k; loads[k] += scs[i].duration
    for i, sc in enumerate(scs):
        if assign[i] != part: continue
        t0 = time.time()
        n = render_scene(sc, os.path.join(out, '%02d_%s.mp4' % (i, sc.name)))
        print('%s %d frames %.0fs' % (sc.name, n, time.time() - t0), flush=True)
