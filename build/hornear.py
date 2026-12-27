# Etapas: uv | bake <grupo> <px> <spp> [m] | sondas <spp> | fondo <spp> | vista <spp> | oeste <spp>. El grupo 'calle' (vereda, reja, poste) se hornea con su color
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

if cmd == 'uv':
    bpy.ops.wm.open_mainfile(filepath=f'{H}/escena.blend')
    for g in G+['calle']:
        o = bpy.data.objects[g]
        if g.startswith('shell'): uv_casco(o); continue
        o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = o.data.uv_layers['lm']
        for q in bpy.context.view_layer.objects: q.select_set(q == o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=.002, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print(g, 'uv', round(time.time()-t0), 's')
    bpy.ops.wm.save_as_mainfile(filepath=f'{H}/escena_uv.blend'); sys.exit()

bpy.ops.wm.open_mainfile(filepath=f'{H}/escena_uv.blend'); s = bpy.context.scene; c = s.cycles; s.render.engine = 'CYCLES'
c.max_bounces = 9; c.diffuse_bounces = 8; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
AMO = cmd == 'bake' and (sys.argv[-1] == 'm' or sys.argv[2] in MOB)
for g in MOB:
    if g in bpy.data.objects: bpy.data.objects[g].hide_render = not AMO
def afuera():
    """cielo despejado y sol alto, sin lo de adentro"""
    sys.path.insert(0, H); from barrio import cielo_vista, C_CALLE, C_OESTE; cielo_vista(s)
    for l in bpy.data.objects:
        if l.type == 'LIGHT' and l.data.type == 'AREA' or l.name in ('nolm', 'nolmM'): l.hide_render = True
    return C_CALLE, C_OESTE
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
if cmd == 'bake':
    g, W, spp = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); o = bpy.data.objects[g]; im = bpy.data.images.new('lm', W, W, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
    for m in o.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    o.data.uv_layers.active = o.data.uv_layers['lm']
    for q in bpy.context.view_layer.objects: q.select_set(q == o)
    bpy.context.view_layer.objects.active = o; c.samples = spp; c.use_adaptive_sampling = False
    if g == 'calle': afuera(); c.max_bounces = 4
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}|({'COLOR'} if g == 'calle' else set()), margin=0, use_clear=True, uv_layer='lm')
    a = np.empty(W*W*4, np.float32); im.pixels.foreach_get(a)
    if g.startswith('shell'): h_ = tapado(o, W); a.reshape(W, W, 4)[h_] = (0, 0, 0, 1); print('tapado', round(h_.mean(), 3))
    np.save(f'{B}/{g}{"m" if AMO and g not in MOB else ""}.npy', a.reshape(W, W, 4)); a = a.reshape(-1, 4); k = a[:, 3] > .5
    print('BAKE', g, round(time.time()-t0), 's cubierto', round(k.mean(), 2), 'p50/99/99.9', np.percentile(a[k, :3].max(1), (50, 99, 99.9)).round(2))
if cmd in ('sondas', 'fondo', 'vista', 'oeste'):
    base = json.load(open(f'{H}/base.json')); cam = bpy.data.cameras.new('p'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; q = bpy.data.objects.new('p', cam); bpy.context.collection.objects.link(q); s.camera = q; q.rotation_euler = (math.pi/2, 0, 0)
    s.render.image_settings.file_format = 'OPEN_EXR'; s.view_settings.view_transform = 'Raw'; c.samples = int(sys.argv[2]); c.use_denoising = True; cam.clip_start = .02
    if cmd != 'sondas':
        CC, CO = afuera(); c.max_bounces = 4; s.render.resolution_x, s.render.resolution_y = [int(v*float(os.environ.get('ESC', 1))) for v in dict(fondo=(1024, 512), vista=(3840, 1296), oeste=(2700, 1476))[cmd]]
        for g in G+['calle']:
            if g in bpy.data.objects: bpy.data.objects[g].hide_render = True
        if cmd != 'fondo':   # los mismos rangos que lee el visor: calle -80 a 80 y -36 a 18 grados; oeste 15 a 165 y -52 a 30
            cam.longitude_min, cam.longitude_max, cam.latitude_min, cam.latitude_max = [math.radians(v) for v in ((-80, 80, -36, 18) if cmd == 'vista' else (15, 165, -52, 30))]; q.rotation_euler = (math.pi/2, 0, math.pi)
        p = CO if cmd == 'oeste' else CC; q.location = (p[0], -p[1], p[2]); L = [(cmd, None)]
    else: s.render.resolution_x, s.render.resolution_y = 512, 256; L = list(base['sonda'].items())
    for n, p in L:
        if p: q.location = (p[0], -p[1], base['cuartos'][n][1]+1.35)
        s.render.filepath = f'{B}/env_{n}.exr' if p else f'{B}/{cmd}.exr'; bpy.ops.render.render(write_still=True); print('SONDA', n, round(time.time()-t0), 's', flush=True)
    if cmd in ('vista', 'oeste'):   # a que distancia esta cada cosa (inverso), para que la vista se mueva bien al caminar
        m = bpy.data.materials.new('prof'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); cd = N.new('ShaderNodeCameraData'); dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[0].default_value = 1; L.new(cd.outputs['View Distance'], dv.inputs[1]); em = N.new('ShaderNodeEmission'); L.new(dv.outputs[0], em.inputs[1]); sa = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], sa.inputs[0])
        s.view_layers[0].material_override = m; w = bpy.data.worlds.new('nada'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; s.world = w; c.samples = 8; c.use_denoising = False; s.render.resolution_x //= 4; s.render.resolution_y //= 4
        s.render.filepath = f'{B}/{cmd}_d.exr'; bpy.ops.render.render(write_still=True); print('PROFUNDIDAD', cmd, round(time.time()-t0), 's', flush=True)
