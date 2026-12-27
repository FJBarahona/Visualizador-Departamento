# Etapas: uv | bake <grupo> <px> <spp> [m] | sondas <spp> | fondo <spp> | vista <spp>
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
    for g in G:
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
if cmd == 'bake':
    g, W, spp = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); o = bpy.data.objects[g]; im = bpy.data.images.new('lm', W, W, float_buffer=True, alpha=True); im.generated_color = (0, 0, 0, 0)
    for m in o.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    o.data.uv_layers.active = o.data.uv_layers['lm']
    for q in bpy.context.view_layer.objects: q.select_set(q == o)
    bpy.context.view_layer.objects.active = o; c.samples = spp; c.use_adaptive_sampling = False
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, uv_layer='lm')
    a = np.empty(W*W*4, np.float32); im.pixels.foreach_get(a); np.save(f'{B}/{g}{"m" if AMO and g not in MOB else ""}.npy', a.reshape(W, W, 4)); a = a.reshape(-1, 4); k = a[:, 3] > .5
    print('BAKE', g, round(time.time()-t0), 's cubierto', round(k.mean(), 2), 'p50/99/99.9', np.percentile(a[k, :3].max(1), (50, 99, 99.9)).round(2))
if cmd in ('sondas', 'fondo', 'vista', 'oeste'):
    base = json.load(open(f'{H}/base.json')); cam = bpy.data.cameras.new('p'); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; q = bpy.data.objects.new('p', cam); bpy.context.collection.objects.link(q); s.camera = q; q.rotation_euler = (math.pi/2, 0, 0)
    s.render.image_settings.file_format = 'OPEN_EXR'; s.view_settings.view_transform = 'Raw'; c.samples = int(sys.argv[2]); c.use_denoising = True; cam.clip_start = .02
    if cmd != 'sondas':
        s.render.resolution_x, s.render.resolution_y = dict(fondo=(1024, 512), vista=(2560, 1024), oeste=(1440, 1024))[cmd]
        for g in G+['nolm', 'nolmM', 'fuera']:
            if g in bpy.data.objects: bpy.data.objects[g].hide_render = True
        if cmd == 'vista': cam.longitude_min, cam.longitude_max, cam.latitude_min, cam.latitude_max = [math.radians(v) for v in (-80, 80, -30, 34)]; q.rotation_euler = (math.pi/2, 0, math.pi)
        if cmd == 'oeste': cam.longitude_min, cam.longitude_max, cam.latitude_min, cam.latitude_max = [math.radians(v) for v in (70, 160, -30, 34)]; q.rotation_euler = (math.pi/2, 0, math.pi)
        q.location = (1.9, -3.4, 4.4) if cmd == 'oeste' else (6.5, -7.0, 1.6); L = [(cmd, None)]
        for l in bpy.data.objects:
            if l.type == 'LIGHT' and l.data.type == 'AREA': l.hide_render = True
    else: s.render.resolution_x, s.render.resolution_y = 512, 256; L = list(base['sonda'].items())
    for n, p in L:
        if p: q.location = (p[0], -p[1], base['cuartos'][n][1]+1.35)
        s.render.filepath = f'{B}/env_{n}.exr' if p else f'{B}/{cmd}.exr'; bpy.ops.render.render(write_still=True); print('SONDA', n, round(time.time()-t0), 's', flush=True)
