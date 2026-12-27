# Quita ruido (OpenImageDenoise via compositor), rellena margenes y codifica raiz(x/M) en webp
import bpy, sys, os, math, numpy as np, json
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); B = f'{H}/bake'; OUT = f'{H}/../web/luz'; os.makedirs(OUT, exist_ok=True); M = 6.0
def fill(a, k, n=14):
    a = a.copy(); k = k.copy()
    for _ in range(n):
        s = np.zeros_like(a); c = np.zeros(k.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): r = np.roll(k, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1))*r[..., None]; c += r
        m = (~k) & (c > 0); a[m] = s[m]/c[m][:, None]; k |= m
    return a, k
def caja(x, r):
    x = np.pad(x.astype(np.float32), ((r+1, r), (r+1, r))).cumsum(0).cumsum(1); n = 2*r+1; return x[n:, n:]-x[:-n, n:]-x[n:, :-n]+x[:-n, :-n]
def visible(a):
    """texeles utiles: descarta solo lo tapado del todo (negro en 7x7), no la penumbra con ruido"""
    v = a[..., 3] > .5; n = v & (a[..., :3].max(2) <= 1e-4); nucleo = n & (caja(v & ~n, 3) < .5); luz = caja(a[..., :3].max(2)*v, 2)/np.maximum(caja(v, 2), 1)
    return v & ~(n & ((caja(nucleo, 3) > .5) | (luz > .12)))  # y los texeles negros sueltos en zonas claras (borde a medio tapar)
def denoise(a):
    h, w = a.shape[:2]; s = bpy.data.scenes.new('d'); im = bpy.data.images.new('i', w, h, float_buffer=True, alpha=True); im.colorspace_settings.name = 'Linear Rec.709'
    im.pixels.foreach_set(np.dstack([a, np.ones((h, w), np.float32)]).astype(np.float32).ravel()); im.update()
    ng = bpy.data.node_groups.new('g', 'CompositorNodeTree'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); s.compositing_node_group = ng
    i = ng.nodes.new('CompositorNodeImage'); i.image = im; d = ng.nodes.new('CompositorNodeDenoise'); o = ng.nodes.new('NodeGroupOutput'); ng.links.new(i.outputs[0], d.inputs[0]); ng.links.new(d.outputs[0], o.inputs[0])
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; s.render.engine = 'CYCLES'; s.cycles.samples = 1; s.cycles.use_denoising = False
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.view_settings.view_transform = 'Raw'; s.render.use_compositing = True; s.render.compositor_device = 'CPU'
    s.render.filepath = f'/tmp/den{os.getpid()}.exr'; bpy.context.window.scene = s if bpy.context.window else s; bpy.ops.render.render(write_still=True, scene=s.name)
    r = bpy.data.images.load(f'/tmp/den{os.getpid()}.exr'); b = np.empty(w*h*4, np.float32); r.pixels.foreach_get(b); bpy.data.images.remove(r); return b.reshape(h, w, 4)[..., :3]
def islas(k):
    """numera las islas (zonas conectadas) de la mascara k"""
    p = [0]
    def raiz(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    L = np.zeros(k.shape, np.int32); ant = []
    for y in range(k.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], k[y].astype(np.int8), [0]]))); act = []; j = 0
        for a, b in zip(d[::2], d[1::2]):
            n = len(p); p.append(n)
            while j < len(ant) and ant[j][1] <= a: j += 1
            q = j
            while q < len(ant) and ant[q][0] < b: p[raiz(ant[q][2])] = raiz(n); q += 1
            act.append((a, b, n)); L[y, a:b] = n
        ant = act
    return np.array([raiz(i) for i in range(len(p))], np.int32)[L]
def alisa(a, k, r=8, s=.10):
    """quita las manchas que deja el ruido en paredes angostas: promedia vecinos parecidos de la misma isla y respeta las sombras"""
    I = islas(k); l = np.log(np.maximum(a.mean(2), 1e-3)); m = caja(np.where(k, l, 0), 1)/np.maximum(caja(k, 1), 1); S = np.zeros_like(a); W = np.zeros(k.shape, np.float32)
    for dy in range(-r, r+1, 2):
        for dx in range(-r, r+1, 2):
            g = math.exp(-(dx*dx+dy*dy)/(2*(r*.55)**2)); q = (dy, dx); w = (np.roll(I, q, (0, 1)) == I)*np.exp(-((np.roll(m, q, (0, 1))-m)/s)**2/2).astype(np.float32)*g; S += np.roll(a, q, (0, 1))*w[..., None]; W += w
    return np.where(k[..., None], S/np.maximum(W, 1e-6)[..., None], a).astype(np.float32)
def cod(a, f, q, M=M):
    e = np.sqrt(np.clip(a/M, 0, 1)); e = e[::-1]; rng = np.random.default_rng(0); e = e*255+rng.random(e.shape)*.6+.2
    Image.fromarray(np.clip(e, 0, 255).astype('uint8')).save(f, quality=q, method=6)
for g in sys.argv[1:]:
    if g.startswith('env_') or g in ('fondo', 'vista'):
        def exr(g): r = bpy.data.images.load(f'{B}/{g}.exr'); w, h = r.size; b = np.empty(w*h*4, np.float32); r.pixels.foreach_get(b); return b.reshape(h, w, 4)[..., :3]
        a = exr(g)
        if g == 'vista':  # calle (-80 a 80 grados) y costado oeste (70 a 160), empalmados entre 72 y 79
            o = exr('oeste'); v = np.zeros((a.shape[0], 240*16, 3), np.float32); v[:, :2560] = a; k = np.zeros(3840, np.float32); x = (np.arange(3840)+.5)/16-80; k = np.clip((x-72)/7, 0, 1); k = k*k*(3-2*k); w = np.zeros_like(v); w[:, 2400:] = o; a = v*(1-k)[None, :, None]+w*k[None, :, None]
        cod(a, f'{OUT}/{g}.webp', 88, 16.0 if g.startswith('env_') else 8.0); print(g, a.max(), a.mean()); continue
    a = np.load(f'{B}/{g}.npy'); k = visible(a); a, _ = fill(a[..., :3], k, 8); b = denoise(a); assert abs(b.mean()-a.mean()) < .1*a.mean()+.01, (b.mean(), a.mean())
    if g.startswith('shell'): b = alisa(b, k)
    b, _ = fill(b*k[..., None], k, 24); cod(b, f'{OUT}/{g}.webp', 86); print(g, 'ok', b[k].mean(0).round(3), os.path.getsize(f'{OUT}/{g}.webp')//1024, 'KB')
if os.path.exists(f'/tmp/den{os.getpid()}.exr'): os.remove(f'/tmp/den{os.getpid()}.exr')
