# Etapas: uv | barrio | bake <grupo> <px> <spp> [m] | sondas <spp> | fondo <spp> | vista <spp> | oeste <spp>. El grupo 'calle' (vereda, reja, poste) se hornea con su color
# La luz se hornea dos veces: departamento vacio (sin sufijo) y amoblado (sufijo m)
import bpy, bmesh, sys, os, math, json, time
import numpy as np
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); B = f'{H}/bake'; os.makedirs(B, exist_ok=True)
G = ['shell0', 'shell1', 'furn0', 'furn1', 'mueb0', 'mueb1']; MOB = ['mueb0', 'mueb1', 'nolmM']; cmd = sys.argv[1]; t0 = time.time()

def pack(items, W):
    """estantes; items [(w,h)] -> posiciones o None"""
    o = sorted(range(len(items)), key=lambda i: -items[i][1]); sh = []; y = 0; pos = [None]*len(items)
    for i in o:
        w, h = items[i]
        for s in sh:
            if s[2]+w <= W and h <= s[1]: pos[i] = (s[2], s[0]); s[2] += w; break
        else:
            if y+h > W or w > W: return None
            sh.append([y, h, w]); pos[i] = (0, y); y += h
    return pos

def uv_casco(o, W=2048):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); lay = bm.loops.layers.uv.new('lm'); ext = [m.name for m in o.data.materials].index('exterior')
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); L = []
        while st:
            a = st.pop(); L.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in seen and b.normal.dot(a.normal) > .9995 and (a.material_index == ext) == (b.material_index == ext): seen.add(b.index); st.append(b)
        n = L[0].normal; t = Vector((1, 0, 0)) if abs(n.z) > .7 else Vector((-n.y, n.x, 0)).normalized(); s = n.cross(t)
        P = {l: (l.vert.co.dot(t), l.vert.co.dot(s)) for q in L for l in q.loops}; x = [p[0] for p in P.values()]; y = [p[1] for p in P.values()]
        isl.append((P, min(x), min(y), max(x)-min(x), max(y)-min(y), .35 if L[0].material_index == ext else 1))
    lo, hi = 20, 400
    for _ in range(18):
        d = (lo+hi)/2; it = []
        for P, x, y, w, h, k in isl: a, b = w*d*k+6, h*d*k+6; it.append((max(a, b), min(a, b)))
        r = pack(it, W)
        if r: lo = d; best = r
        else: hi = d
    d = lo; print(o.name, 'islas', len(isl), 'px/m', round(d))
    for (P, x, y, w, h, k), (px, py) in zip(isl, best):
        rot = h > w
        for l, (a, b) in P.items():
            a, b = (a-x)*d*k+3, (b-y)*d*k+3
            if rot: a, b = b, a
            l[lay].uv = ((px+a)/W, (py+b)/W)
    bm.to_mesh(o.data); bm.free()

def uv_piezas(o):
    o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = o.data.uv_layers['lm']
    for q in bpy.context.view_layer.objects: q.select_set(q == o)
    bpy.context.view_layer.objects.active = o
    r = np.zeros(len(o.data.polygons), np.int32); o.data.attributes['room'].data.foreach_get('value', r); sel = r != 1 if o.name == 'calle' else r > -9; o.data.polygons.foreach_set('hide', ~sel)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    if (r == 2).any() and o.name == 'calle':   # lo que esta en el parque se ve de lejos: menos textura
        bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); n = np.empty(len(r), np.int32); o.data.polygons.foreach_get('loop_total', n); uv[np.repeat(r == 2, n)] *= .42; o.data.uv_layers['lm'].data.foreach_set('uv', uv.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.001 if o.name == 'calle' else .002, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); o.data.polygons.foreach_set('hide', np.zeros(len(sel), bool))
    if not sel.all():   # cables: todos en un cuadradito de la esquina
        uv = np.empty(len(o.data.loops)*2, np.float32); o.data.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*.994; n = np.empty(len(sel), np.int32); o.data.polygons.foreach_get('loop_total', n); q = np.repeat(~sel, n); i = (np.arange(len(q))-np.repeat(np.cumsum(n)-n, n))[q] % 4; uv[q] = .9955+.0035*np.array([(0, 0), (1, 0), (1, 1), (0, 1)])[i]; o.data.uv_layers['lm'].data.foreach_set('uv', uv.ravel())
    print(o.name, 'uv', round(time.time()-t0), 's')

if cmd == 'uv':
    bpy.ops.wm.open_mainfile(filepath=f'{H}/escena.blend')
    for g in G+['calle']:
        o = bpy.data.objects[g]
        if g.startswith('shell'): uv_casco(o); continue
        uv_piezas(o)
    bpy.ops.wm.save_as_mainfile(filepath=f'{H}/escena_uv.blend'); sys.exit()
if cmd == 'uvcalle':
    bpy.ops.wm.open_mainfile(filepath=f'{H}/escena_uv.blend'); o = bpy.data.objects['calle']; o.data.uv_layers.remove(o.data.uv_layers['lm']); uv_piezas(o); bpy.ops.wm.save_as_mainfile(filepath=f'{H}/escena_uv.blend'); sys.exit()
if cmd == 'barrio':   # cambia solo lo de afuera (barrio.py) y deja el departamento y su luz como estan; despues: bake calle, vista, oeste, fondo
    bpy.ops.wm.open_mainfile(filepath=f'{H}/escena_uv.blend')
    for g in ('barrio', 'fino', 'bulto', 'calle', 'calle_o'):
        if g in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[g], do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True); sys.path.insert(0, H); import barrio; from casco import objs; objs.clear(); barrio.barrio()
    for g, l in objs.items():
        with bpy.context.temp_override(active_object=l[0], selected_editable_objects=l, selected_objects=l): bpy.ops.object.join()
        l[0].name = g; l[0].data.name = g; print(g, 'tris', sum(len(p.vertices)-2 for p in l[0].data.polygons))
    uv_piezas(bpy.data.objects['calle']); bpy.ops.wm.save_as_mainfile(filepath=f'{H}/escena_uv.blend'); print('BARRIO', round(time.time()-t0), 's'); sys.exit()

bpy.ops.wm.open_mainfile(filepath=f'{H}/escena_uv.blend'); s = bpy.context.scene; c = s.cycles; s.render.engine = 'CYCLES'
c.max_bounces = 9; c.diffuse_bounces = 8; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 2.5
AMO = cmd == 'bake' and (sys.argv[-1] == 'm' or sys.argv[2] in MOB)
for g in MOB:
    if g in bpy.data.objects: bpy.data.objects[g].hide_render = not AMO
def afuera():
    """cielo con nubes y sol alto, sin lo de adentro"""
    sys.path.insert(0, H); from barrio import cielo_vista, C_CALLE, C_OESTE; cielo_vista(s)
    for l in bpy.data.objects:
        if l.type == 'LIGHT' and l.data.type == 'AREA' or l.name in ('nolm', 'nolmM'): l.hide_render = True
    return C_CALLE, C_OESTE
def nodos(t, tipo):
    """emision segun la direccion: de arriba llega cielo, de abajo suelo y casas"""
    t.use_nodes = True; nt = t.node_tree; N = nt.nodes; N.clear(); g = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeSeparateXYZ'); m = N.new('ShaderNodeMapRange'); m.inputs[1].default_value = -1; e = N.new('ShaderNodeEmission'); o = N.new('ShaderNodeOutputLight' if tipo == 'luz' else 'ShaderNodeOutputMaterial')
    k = N.new('ShaderNodeValToRGB'); q = k.color_ramp.elements; q[0].position = 0; q[0].color = (.80, .88, 1, 1); q[1].position = 1; q[1].color = (.36, .34, .31, 1)
    for p, c_ in ((.36, (.95, .97, 1, 1)), (.44, (.84, .83, .82, 1)), (.50, (.46, .44, .41, 1))): w = q.new(p); w.color = c_
    for a, b in ((g.outputs['Incoming'], x.inputs[0]), (x.outputs[2], m.inputs[0]), (m.outputs[0], k.inputs[0]), (k.outputs[0], e.inputs[0]), (e.outputs[0], o.inputs[0])): nt.links.new(a, b)
    return e
CIELO = 4.5   # cuanto brilla el cielo por una ventana
def luces(modo):
    """la luz de dia se hornea por partes, que asi sale limpia: 'cielo' (cada ventana es una fuente de luz, mas las lamparas), 'sol' y 'fuera' (el cielo abierto, solo para lo de afuera). 'sonda': todo junto, para los reflejos"""
    global VT
    if 'VT' not in globals():
        VT = []
        for l in [l for l in bpy.data.objects if l.type == 'LIGHT' and l.data.type == 'AREA' and l.data.cycles.is_portal]:
            d = l.data = l.data.copy(); d.cycles.is_portal = False; w, h = d.size, d.size_y; d.color = (1, 1, 1); d.energy = CIELO*math.pi*w*h; nodos(d, 'luz'); l.visible_camera = False
            me = bpy.data.meshes.new('tapa'); a, b = w/2+.35, h/2+.35; me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)]); t = bpy.data.objects.new('tapa', me); t.matrix_world = l.matrix_world @ __import__('mathutils').Matrix.Translation((0, 0, .02)); bpy.context.collection.objects.link(t); VT.append((l, t))
        VT = VT, bpy.data.materials.new('tapa'); nodos(VT[1], 'mat').inputs[1].default_value = CIELO; [t.data.materials.append(VT[1]) for _, t in VT[0]]
    son = modo == 'sonda'; s.render.use_persistent_data = True
    for g in ('fino', 'bulto'):   # hojas y rejas de la calle: pesan mucho y adentro no cambian nada
        if g in bpy.data.objects: bpy.data.objects[g].hide_render = not son or g == 'bulto'
    bg = s.world.node_tree.nodes['Background']; bg.inputs[1].default_value = 5 if modo in ('fuera', 'sonda') else 0; v = s.world.cycles_visibility; v.diffuse = v.glossy = v.transmission = v.scatter = not son
    for l in bpy.data.objects:
        if l.type == 'LIGHT': l.hide_render = not (son or (l.data.type == 'SUN') == (modo == 'sol') and modo != 'fuera')
    for _, t in VT[0]: t.hide_render = modo not in ('fuera', 'sonda'); t.visible_camera = son; t.visible_diffuse = t.visible_glossy = t.visible_transmission = t.visible_shadow = not son
    for m in bpy.data.materials:
        if m.name.startswith(('esmerilado', 'foco')):
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION': k = n.get('k') or n.inputs[1].default_value; n['k'] = k; n.inputs[1].default_value = k if modo in ('cielo', 'sonda') else 0
def tapado(o, W):
    """texeles del casco que quedan dentro de otro muro: nunca se ven, y si se dejan manchan la esquina con una raya"""
    import pickle; sys.path.insert(0, H); from casco import FU, VF, T1; xs, ys, zs, V = pickle.load(open(f'{H}/sol.pkl', 'rb')); xs, ys, zs = map(np.asarray, (xs, ys, zs)); me = o.data; me.calc_loop_triangles(); uv = me.uv_layers['lm'].data; T = np.zeros((W, W), bool)
    for t in me.loop_triangles:
        a, b, c_ = [np.array(uv[l].uv)*W-.5 for l in t.loops]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c_)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c_)).astype(int); D = (b[0]-a[0])*(c_[1]-a[1])-(c_[0]-a[0])*(b[1]-a[1])
        if abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, W-1)+1), np.arange(max(y0, 0), min(y1, W-1)+1)); u = ((X-a[0])*(c_[1]-a[1])-(c_[0]-a[0])*(Y-a[1]))/D; v = ((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D; q = (u > -.02) & (v > -.02) & (u+v < 1.02)
        P = [np.array(me.vertices[i].co) for i in t.vertices]; Q = P[0]+u[q][:, None]*(P[1]-P[0])+v[q][:, None]*(P[2]-P[0])+np.array(t.normal)*.012; I = [np.searchsorted(k, w)-1 for k, w in ((xs, Q[:, 0]), (ys, -Q[:, 1]), (zs, Q[:, 2]))]
        ok = np.logical_and.reduce([(i >= 0) & (i < n) for i, n in zip(I, V.shape)]); d = np.zeros(len(Q), bool); d[ok] = V[I[0][ok], I[1][ok], I[2][ok]]
        U, D_ = FU(Q[:, 0], -Q[:, 1]); d |= (D_ < -.002) & (D_ > -.247) & (Q[:, 2] < T1) & ~np.logical_or.reduce([(U > a_) & (U < b_) & (Q[:, 2] > c0) & (Q[:, 2] < c1) for a_, b_, c0, c1 in VF]) if o.name == 'shell0' else False   # dentro de la fachada inclinada
        T[Y[q], X[q]] = d
    return T
def plafones(o, W, a):
    """el techo dentro de cada plafon recibe la luz del foco: se cambia por la del techo de alrededor, para que no asome un aro blanco"""
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers['lm'].data; F = [(q.location.copy(), q.data.size/2) for q in bpy.data.objects if q.type == 'LIGHT' and q.data.type == 'AREA' and q.data.shape == 'DISK']; D = [([], []) for _ in F]
    for t in me.loop_triangles:
        if t.normal.z > -.9: continue
        a_, b, c_ = [np.array(uv[l].uv)*W-.5 for l in t.loops]; d = (b[0]-a_[0])*(c_[1]-a_[1])-(c_[0]-a_[0])*(b[1]-a_[1]); P = [np.array(me.vertices[i].co) for i in t.vertices]
        if abs(d) < 1e-9: continue
        for (l, r), (den, ari) in zip(F, D):
            if not 0 < P[0][2]-l.z < .2: continue
            x0, y0 = np.floor(np.minimum(np.minimum(a_, b), c_)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a_, b), c_)).astype(int); X, Y = np.meshgrid(np.arange(max(x0, 0), min(x1, W-1)+1), np.arange(max(y0, 0), min(y1, W-1)+1))
            u = ((X-a_[0])*(c_[1]-a_[1])-(c_[0]-a_[0])*(Y-a_[1]))/d; v = ((b[0]-a_[0])*(Y-a_[1])-(X-a_[0])*(b[1]-a_[1]))/d; q = (u > -.02) & (v > -.02) & (u+v < 1.02); Q = P[0]+u[..., None]*(P[1]-P[0])+v[..., None]*(P[2]-P[0]); e = np.hypot(Q[..., 0]-l.x, Q[..., 1]-l.y)-r
            den.append((Y[q & (e < .025)], X[q & (e < .025)])); m = q & (e > .035) & (e < .11); ari.append((Y[m], X[m]))
    n = 0
    for den, ari in D:
        if not ari: continue
        i, j = [tuple(np.concatenate(z) for z in zip(*k)) for k in (den, ari)]
        if len(i[0]) and len(j[0]): z = a[j]; a[i] = np.append(z[z[:, 3] > .5][:, :3].mean(0), 1); n += 1
    print('plafones', o.name, n, flush=True)
if cmd == 'plafones': g = sys.argv[2]; a = np.load(f'{B}/{g}.npy'); plafones(bpy.data.objects[g], a.shape[0], a); np.save(f'{B}/{g}.npy', a); sys.exit()
if cmd == 'bake':
    g, W, spp = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); o = bpy.data.objects[g]; im = bpy.data.images.new('lm', W, W, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
    for m in o.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    o.data.uv_layers.active = o.data.uv_layers['lm']
    for q in bpy.context.view_layer.objects: q.select_set(q == o)
    bpy.context.view_layer.objects.active = o; c.samples = spp; c.use_adaptive_sampling = False
    a = np.empty(W*W*4, np.float32)
    if g == 'calle': afuera(); c.max_bounces = 4; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT', 'COLOR'}, margin=0, use_clear=True, uv_layer='lm'); im.pixels.foreach_get(a)
    else:
        b = 0
        for modo, k in (('cielo', 1), ('sol', .5), ('fuera', .25)): luces(modo); c.samples = max(4, int(spp*k)); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, uv_layer='lm'); im.pixels.foreach_get(a); print(g, modo, round(time.time()-t0), 's', flush=True); b = b+a.reshape(-1, 4)*(1, 1, 1, modo == 'cielo')
        a = b.astype(np.float32).ravel()
    if g.startswith('shell'): h_ = tapado(o, W); a.reshape(W, W, 4)[h_] = (0, 0, 0, 1); plafones(o, W, a.reshape(W, W, 4)); print('tapado', round(h_.mean(), 3))
    np.save(f'{B}/{g}{"m" if AMO and g not in MOB else ""}.npy', a.reshape(W, W, 4)); a = a.reshape(-1, 4); k = a[:, 3] > .5
    print('BAKE', g, round(time.time()-t0), 's cubierto', round(k.mean(), 2), 'p50/99/99.9', np.percentile(a[k, :3].max(1), (50, 99, 99.9)).round(2))
ROPEROS = [(3.15, 3.92, 3.98, 5.58), (6.38, 2.34, 8.07, 3.12), (9.68, 4.50, 10.52, 5.96)]   # x0 y0 x1 y1, segundo piso
if os.environ.get('ROPERO'): ROPEROS = [ROPEROS[int(os.environ['ROPERO'])]]
def ruido(a):
    """diferencia entre texeles vecinos dividida por la luz del lugar: alta donde entra poca luz y faltan muestras"""
    def caja(x, r): x = np.pad(x.astype(np.float64), ((r+1, r), (r+1, r))).cumsum(0).cumsum(1); n = 2*r+1; return x[n:, n:]-x[:-n, n:]-x[n:, :-n]+x[:-n, :-n]
    k = (a[..., 3] > .5) & (a[..., :3].max(2) > 1e-4); m = a[..., :3].mean(2); d = np.zeros(m.shape); n = np.zeros(m.shape)
    for q in ((0, 1), (1, 0)): o = np.roll(k, q, (0, 1)) & k; d += np.where(o, (m-np.roll(m, q, (0, 1)))**2, 0); n += o
    return np.where(k, np.sqrt(np.maximum(caja(d, 3), 0)/np.maximum(caja(n, 3), 1)/2)/np.maximum(caja(m*k, 3)/np.maximum(caja(k, 3), 1), 1e-3), 0)
if cmd == 'repaso':   # vuelve a hornear con muchas mas muestras los roperos y, en el casco, los demas rincones con ruido
    g, s1, s2 = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); AMO = sys.argv[-1] == 'm'; f = f'{B}/{g}{"m" if AMO else ""}.npy'; a = np.load(f); W = a.shape[0]; R = ruido(a); o = bpy.data.objects[g]
    for q in MOB:
        if q in bpy.data.objects: bpy.data.objects[q].hide_render = not AMO
    if not os.path.exists(f+'.orig'): np.save(open(f+'.orig', 'wb'), a)
    casco = g.startswith('shell'); T = tapado(o, W) if casco else None; bm = bmesh.new(); bm.from_mesh(o.data)
    if casco:   # se corta en cubos de 40 cm para repasar solo lo necesario
        P = np.array([v.co for v in bm.verts])
        for e in range(3):
            for v in np.arange(P[:, e].min()+.21, P[:, e].max(), .4): n = [0, 0, 0]; n[e] = 1; p = [0, 0, 0]; p[e] = v; bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], dist=1e-5, plane_co=p, plane_no=n)
    lay = bm.loops.layers.uv['lm']; cual = np.zeros(len(bm.faces), int)
    for i, q in enumerate(bm.faces):
        c0 = q.calc_center_median(); uv = np.array([l[lay].uv for l in q.loops])*W; m = uv.mean(0); t = np.concatenate([m+(uv-m)*k for k in (0, .3, .6, .85)]).astype(int).clip(0, W-1)
        if c0.z > 2.75 and any(x0 < c0.x < x1 and y0 < -c0.y < y1 for x0, y0, x1, y1 in ROPEROS): cual[i] = 1
        elif casco and np.median(R[t[:, 1], t[:, 0]]) > .5 and not T[t[:, 1], t[:, 0]].all(): cual[i] = 2
    print('REPASO', g, 'caras', len(cual), 'roperos', (cual == 1).sum(), 'rincones', (cual == 2).sum(), flush=True); bm.faces.ensure_lookup_table(); L = []
    for v in (0, 1, 2):
        b = bm.copy(); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(cual != v)], context='FACES'); me = o.data.copy(); b.to_mesh(me); b.free(); p = bpy.data.objects.new(f'{g}_{v}', me); p.matrix_world = o.matrix_world; bpy.context.collection.objects.link(p); L.append(p)
    o.hide_render = True; o.hide_set(True); c.use_adaptive_sampling = False; c.sample_clamp_indirect = 2.5
    for p, spp in ((L[1], s1), (L[2], s2)):
        if not len(p.data.polygons): continue
        im = bpy.data.images.new('lm', W, W, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
        for m in p.data.materials:
            n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        p.data.uv_layers.active = p.data.uv_layers['lm']
        for q in bpy.context.view_layer.objects: q.select_set(q == p)
        bpy.context.view_layer.objects.active = p; b = 0
        for modo, f_ in (('cielo', 1), ('sol', .5), ('fuera', .25)): luces(modo); c.samples = max(4, int(spp*f_)); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, uv_layer='lm'); e = np.empty(W*W*4, np.float32); im.pixels.foreach_get(e); b = b+e.reshape(W, W, 4)*np.array((1, 1, 1, modo == 'cielo'), np.float32)
        k = b[..., 3] > .5
        if casco: b[T] = (0, 0, 0, 1)
        r0 = np.median(R[k]); a[k] = b[k]; np.save(f, a)
        if casco and p is L[1]: q = f'{B}/{g}_rop.npy'; np.save(q, k | (np.load(q) if os.path.exists(q) else False))   # limpiar.py cuida los bordes de los paneles
        print('REPASO', g, p.name, spp, 'muestras', round(k.mean(), 3), 'ruido', round(float(r0), 2), '->', round(float(np.median(ruido(a)[k])), 2), round(time.time()-t0), 's', flush=True)
if cmd in ('sondas', 'fondo', 'vista', 'oeste'):
    base = json.load(open(f'{H}/base.json')); cam = bpy.data.cameras.new('p'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; q = bpy.data.objects.new('p', cam); bpy.context.collection.objects.link(q); s.camera = q; q.rotation_euler = (math.pi/2, 0, 0)
    s.render.image_settings.file_format = 'OPEN_EXR'; s.view_settings.view_transform = 'Raw'; c.samples = int(sys.argv[2]); c.use_denoising = True; cam.clip_start = .02
    if cmd != 'sondas':
        CC, CO = afuera(); c.max_bounces = 4; s.render.resolution_x, s.render.resolution_y = [int(v*float(os.environ.get('ESC', 1))) for v in dict(fondo=(1024, 512), vista=(5120, 1728), oeste=(3600, 1968))[cmd]]
        for g in G+['calle']:
            if g in bpy.data.objects: bpy.data.objects[g].hide_render = True
        if cmd != 'fondo':   # los mismos rangos que lee el visor: calle -80 a 80 y -36 a 18 grados; oeste 15 a 165 y -52 a 30
            cam.longitude_min, cam.longitude_max, cam.latitude_min, cam.latitude_max = [math.radians(v) for v in ((-80, 80, -36, 18) if cmd == 'vista' else (15, 165, -52, 30))]; q.rotation_euler = (math.pi/2, 0, math.pi)
        p = CO if cmd == 'oeste' else CC; q.location = (p[0], -p[1], p[2]); L = [(cmd, None)]
    else: luces('sonda'); s.render.resolution_x, s.render.resolution_y = 1024, 512; L = list(base['sonda'].items())
    for n, p in L:
        if p: q.location = (p[0], -p[1], base['cuartos'][n][1]+1.35)
        s.render.filepath = f'{B}/env_{n}.exr' if p else f'{B}/{cmd}.exr'; bpy.ops.render.render(write_still=True); print('SONDA', n, round(time.time()-t0), 's', flush=True)
    if cmd in ('vista', 'oeste'):   # a que distancia esta cada cosa (inverso), para que la vista se mueva bien al caminar
        m = bpy.data.materials.new('prof'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); cd = N.new('ShaderNodeCameraData'); dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[0].default_value = 1; L.new(cd.outputs['View Distance'], dv.inputs[1]); em = N.new('ShaderNodeEmission'); L.new(dv.outputs[0], em.inputs[1]); sa = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], sa.inputs[0])
        for g, v in (('fino', True), ('bulto', False)):     # las hojas y rejas no cuentan; en su lugar, el volumen de cada copa
            if g in bpy.data.objects: bpy.data.objects[g].hide_render = v
        s.view_layers[0].material_override = m; w = bpy.data.worlds.new('nada'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; s.world = w; c.samples = 8; c.use_denoising = False; s.render.resolution_x //= 4; s.render.resolution_y //= 4
        s.render.filepath = f'{B}/{cmd}_d.exr'; bpy.ops.render.render(write_still=True); print('PROFUNDIDAD', cmd, round(time.time()-t0), 's', flush=True)
