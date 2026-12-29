# Quita ruido (OpenImageDenoise via compositor), rellena margenes y codifica raiz(x/M) en webp
import bpy, sys, os, math, numpy as np, json
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); B = f'{H}/bake'; OUT = f'{H}/../web/luz'; os.makedirs(OUT, exist_ok=True); M = 6.0
GAN = 3.6   # adentro solo entra luz de dia (lamparas apagadas): se sube antes de pasar a 8 bits, para que las paredes no salgan con escalones
def fill(a, k, n=14):
    a = a.copy(); k = k.copy()
    for _ in range(n):
        s = np.zeros_like(a); c = np.zeros(k.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): r = np.roll(k, (dy, dx), (0, 1)); s += np.roll(a, (dy, dx), (0, 1))*r[..., None]; c += r
        m = (~k) & (c > 0); a[m] = s[m]/c[m][:, None]; k |= m
    return a, k
def caja(x, r):
    x = np.pad(x.astype(np.float32), ((r+1, r), (r+1, r))).cumsum(0).cumsum(1); n = 2*r+1; return x[n:, n:]-x[:-n, n:]-x[n:, :-n]+x[:-n, :-n]
def surcos(m, k, r=3):
    """rayas oscuras muy finas: donde un panel o una repisa se apoya en la pared, los texeles a medio tapar dejan el borde ondulado"""
    l = caja(m*k, 1)/np.maximum(caja(k, 1), 1); D = l
    for e in (0, 1): D = np.max([np.roll(D, q, e) for q in range(-r, r+1)], 0)
    E = D
    for e in (0, 1): E = np.min([np.roll(E, q, e) for q in range(-r, r+1)], 0)
    return k & (np.minimum(l, m) < .62*E)
def visible(a, casco=False, ropero=None):
    """texeles utiles: descarta lo tapado por otras piezas (negro) y su borde a medio tapar, que si no mancha las juntas con lineas oscuras"""
    v = a[..., 3] > .5; m = a[..., :3].max(2); n = v & (m <= 1e-4); nucleo = n & (caja(v & ~n, 1) < .5); luz = caja(m*v, 2)/np.maximum(caja(v, 2), 1)
    t = n & ((caja(nucleo, 1) > .5) | (luz > (.004 if casco else .05))); u = v & ~t; ref = caja(m*u, 3)/np.maximum(caja(u, 3), 1)
    if ropero is not None: u &= ~(surcos(m, u) & ropero)
    if casco: return u & ~((caja(t, 1) > .5) | (caja(t, 2) > .5) & (m < .8*ref))   # en el casco, lo que toca una zona tapada se rehace entero desde lo visible
    return u & ~((caja(t, 1) > .5) & (m < .62*ref))
def motas(a, k, r=6):
    """dentro de muebles negros casi no llega luz y unos pocos rayos dejan puntos blancos: se topan segun lo oscuro que es el sitio"""
    m = a.max(2); l = np.exp(caja(np.where(k, np.log(np.maximum(m, .02)), 0), r)/np.maximum(caja(k, r), 1)); t = np.clip((.9-l)/.5, 0, 1); f = np.minimum(1, (2.*l+.04)/np.maximum(m, 1e-4)); return a*(1-t*(1-f))[..., None].astype(np.float32)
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
def delgadas(a, k, lado=7, r=18):
    """molduras, cantos y perfiles de pocos texeles de ancho: su luz se promedia a lo largo de la pieza, sin las manchas del ruido"""
    I = islas(k); fino = k & (caja(k, lado//2) < lado*lado-.5) ; n = np.bincount(I.ravel(), k.ravel()); ancho = np.bincount(I.ravel(), (k & ~fino).ravel()); es = (ancho == 0)[I] & k
    m = a.mean(2); S = np.zeros_like(a); W = np.zeros(k.shape, np.float32); med = caja(np.where(es, m, 0), 6)/np.maximum(caja(es, 6), 1)
    p = np.where(es & (m > .55*med), 1, .02).astype(np.float32)   # lo muy oscuro casi no cuenta
    for d in range(-r, r+1):
        for q in ((d, 0), (0, d)) if d else ((0, 0),):
            w = (np.roll(I, q, (0, 1)) == I)*np.roll(p, q, (0, 1))*math.exp(-d*d/(2*(r*.5)**2)); S += np.roll(a, q, (0, 1))*w[..., None]; W += w
    return np.where(es[..., None], S/np.maximum(W, 1e-6)[..., None], a).astype(np.float32)
def bordes(a, k, d=6, r=14, s=.3):
    """junto a los encuentros de paredes, techo y vigas la luz cae rapido y el ruido deja ondas: alli se promedia solo a lo largo del encuentro"""
    I = islas(k)
    for eje in (0, 1):
        cerca = np.zeros(k.shape, bool)
        for q in range(1, d+1):
            for sg in (q, -q): cerca |= np.roll(I, sg, eje) != I
        cerca &= k; o = 1-eje; l = np.log(np.maximum(a.mean(2), 1e-3)); S = np.zeros_like(a); W = np.zeros(k.shape, np.float32)
        for q in range(-r, r+1):
            w = (np.roll(I, q, o) == I)*np.exp(-((np.roll(l, q, o)-l)/s)**2/2).astype(np.float32)*math.exp(-q*q/(2*(r*.5)**2)); S += np.roll(a, q, o)*w[..., None]; W += w
        a = np.where(cerca[..., None], S/np.maximum(W, 1e-6)[..., None], a).astype(np.float32)
    return a
def ruido_azul(n=256, seed=0):
    """trama para el tramado: sin grumos, el filtro del visor la borra"""
    r = np.random.default_rng(seed).random((n, n)); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]); h = np.clip(f/.35, 0, 1)**2
    for _ in range(12): r = np.fft.ifft2(np.fft.fft2(r-r.mean())*h).real; o = np.empty(n*n); o[np.argsort(r.ravel())] = (np.arange(n*n)+.5)/(n*n); r = o.reshape(n, n)
    return r
TRAMA = ruido_azul()
def cod(a, f, q, M=M):
    """raiz(x/M) en 8 bits. q=0: sin perdida y tramado (la compresion con perdida deja cuadros visibles en las paredes lisas)"""
    e = np.sqrt(np.clip(a/M, 0, 1))[::-1]; h, w = e.shape[:2]
    if q: Image.fromarray(np.clip(e*255+np.random.default_rng(0).random(e.shape)*.6+.2, 0, 255).astype('uint8')).save(f, quality=q, method=6); return
    t = np.tile(TRAMA, (h//256+1, w//256+1))[:h, :w, None]; Image.fromarray(np.clip(e*255+t, 0, 255).astype('uint8')).save(f, lossless=True, quality=100, method=6)
for g in sys.argv[1:]:
    if g.startswith('env_') or g in ('fondo', 'vista', 'oeste'):
        r = bpy.data.images.load(f'{B}/{g}.exr'); w, h = r.size; a = np.empty(w*h*4, np.float32); r.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3]*(GAN if g.startswith('env_') else 1); cod(a, f'{OUT}/{g}.webp', 88 if g.startswith('env_') else 84, 16.0 if g.startswith('env_') else 8.0); print(g, a.max(), a.mean())
        if os.path.exists(f'{B}/{g}_d.exr'):
            r = bpy.data.images.load(f'{B}/{g}_d.exr'); w, h = r.size; a = np.empty(w*h*4, np.float32); r.pixels.foreach_get(a); d = a.reshape(h, w, 4)[..., 0]
            for _ in range(2): e = np.pad(d, 1, 'edge'); d = (e[1:-1, 1:-1]*2+e[:-2, 1:-1]+e[2:, 1:-1]+e[1:-1, :-2]+e[1:-1, 2:])/6
            v = np.round(np.sqrt(np.clip(4*d, 0, 1))*255).astype(np.uint8); Image.fromarray(np.repeat(v[::-1, :, None], 3, 2)).save(f'{OUT}/{g}_d.webp', lossless=True, method=6); print(g, 'cerca', round(1/d.max(), 1), 'm')
        continue
    a = np.load(f'{B}/{g}.npy'); a[..., :3] *= 1 if g == 'calle' else GAN; q = f'{B}/{g[:6]}_rop.npy'; k = visible(a, g.startswith('shell'), np.load(q) if g.startswith('shell') and os.path.exists(q) else None); a = a[..., :3]*k[..., None]; a = motas(a, k) if g.startswith('furn') else a; n = caja(k, 3); a = np.where(k[..., None] | (n < 1)[..., None], a, np.dstack([caja(a[..., c], 3)/np.maximum(n, 1) for c in range(3)])).astype(np.float32); a, _ = fill(a, k | (n > 0), 5); b = denoise(a); assert abs(b.mean()-a.mean()) < .1*a.mean()+.01, (b.mean(), a.mean())
    if g == 'calle': b, _ = fill(b*k[..., None], k, 12); cod(b, f'{OUT}/calle.webp', 84, 8.0); print(g, 'ok', b[k].mean(0).round(3), os.path.getsize(f'{OUT}/calle.webp')//1024, 'KB'); continue
    b = alisa(alisa(b, k, 8, .15), k, 6, .28) if g.startswith('shell') else alisa(b, k, 4, .08)   # la segunda pasada borra las motas que inventa el filtro de ruido
    if g.startswith('shell'): b = bordes(b, k)
    else: w = np.clip((1.3-b.mean(2))/.6, 0, 1)[..., None]; b = b*(1-w)+alisa(alisa(b, k, 10, 1.), k, 8, .8)*w   # en lo oscuro (repisas negras) el ruido se nota mucho mas
    b = delgadas(b, k)
    b, z = fill(b*k[..., None], k, 6); b *= z[..., None]; cod(b, f'{OUT}/{g}.webp', 0 if g.startswith('shell') else 95); print(g, 'ok', b[k].mean(0).round(3), os.path.getsize(f'{OUT}/{g}.webp')//1024, 'KB')
if os.path.exists(f'/tmp/den{os.getpid()}.exr'): os.remove(f'/tmp/den{os.getpid()}.exr')
