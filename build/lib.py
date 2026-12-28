# Utilidades de modelado. Plano: x a la derecha, y hacia la calle, z altura (metros).
import bpy, bmesh, math, random, json, os
import numpy as np
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__))
MATS = json.load(open(f'{HERE}/materiales.json'))
TEX = f'{HERE}/../web/tex'
ROOMS = ['exterior', 'patio', 'cocina', 'sala', 'bano1', 'hall', 'dorm1', 'bano2', 'bano3', 'dorm2', 'dorm3']
objs = {}; COL = []; COLM = []; CTX = dict(mob=False)  # mob: lo que se agrega es mueble (version amoblada)
rnd = random.Random(4)

def lin(h):
    v = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return [c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v]+[1]

mats = {}
def mat(name):
    if name in mats: return mats[name]
    d = MATS[name]; m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); col = None
    if 'map' in d:
        uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv0'
        mp = N.new('ShaderNodeMapping'); s = 1/d['s']; mp.inputs['Scale'].default_value = (s, s, 1)
        im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'{TEX}/{d["map"]}.jpg', check_existing=True)
        mul = N.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = lin(d.get('cb', d['c']))[:3]   # cb: color con que rebota la luz
        nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], mul.inputs[0]); col = mul.outputs[0]
    def shader(t, key='Color'):
        s = N.new(t)
        if col: nt.links.new(col, s.inputs[key])
        else: s.inputs[key].default_value = lin(d.get('cb', d['c']))
        return s
    if name == 'vidrio': s = N.new('ShaderNodeBsdfTransparent'); s.inputs[0].default_value = (.93, .95, .95, 1)
    elif name in ('esmerilado', 'esmerilado_r'): s = N.new('ShaderNodeEmission'); s.inputs[0].default_value = (1, .98, .95, 1); s.inputs[1].default_value = 2.6; m.cycles.emission_sampling = 'FRONT_BACK'  # ventana que da afuera: se comporta como un panel de luz
    elif name == 'esmerilado2': s = N.new('ShaderNodeEmission'); s.inputs[0].default_value = lin(d['c']); s.inputs[1].default_value = 1.9; m.cycles.emission_sampling = 'FRONT_BACK'
    elif name.startswith('esm_'): s = N.new('ShaderNodeBsdfTranslucent'); s.inputs[0].default_value = (.9, .93, .93, 1)
    elif name == 'foco': s = N.new('ShaderNodeEmission'); s.inputs[0].default_value = (1, .9, .75, 1); s.inputs[1].default_value = 3
    elif d.get('m'): s = shader('ShaderNodeBsdfAnisotropic' if False else 'ShaderNodeBsdfGlossy'); s.inputs['Roughness'].default_value = d['r']
    elif d.get('trans'):  # telas y laminas que dejan pasar luz
        a = shader('ShaderNodeBsdfDiffuse'); b = shader('ShaderNodeBsdfTranslucent'); s = N.new('ShaderNodeMixShader'); s.inputs[0].default_value = d['trans']; nt.links.new(a.outputs[0], s.inputs[1]); nt.links.new(b.outputs[0], s.inputs[2])
    elif name in ('cortina', 'persiana'):
        a = shader('ShaderNodeBsdfDiffuse'); b = shader('ShaderNodeBsdfTranslucent'); c = N.new('ShaderNodeMixShader'); c.inputs[0].default_value = .55
        nt.links.new(a.outputs[0], c.inputs[1]); nt.links.new(b.outputs[0], c.inputs[2])
        t = N.new('ShaderNodeBsdfTransparent'); s = N.new('ShaderNodeMixShader'); s.inputs[0].default_value = .25
        nt.links.new(c.outputs[0], s.inputs[1]); nt.links.new(t.outputs[0], s.inputs[2])
    else: s = shader('ShaderNodeBsdfDiffuse')
    nt.links.new(s.outputs[0], out.inputs[0]); mats[name] = m; return m

def group_of(z, m):
    if MATS[m].get('nolm'): return 'nolmM' if CTX['mob'] else 'nolm'
    return ('mueb' if CTX['mob'] else 'furn')+('1' if z >= 2.75 else '0')

def finish(bm, name, m, room, loc=(0, 0, 0), rot=0, smooth='w', grain=None, group=None, mx=None, uvfit=False):
    """bm en ejes locales de Blender; loc en ejes del plano; rot en grados (0 mira a la calle, 90 este, 180 fondo, -90 oeste)"""
    bm.normal_update()
    uv = bm.loops.layers.uv.new('uv0')
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    dim = [hi[i]-lo[i] for i in range(3)]; g = dim.index(max(dim)) if grain is None else grain
    ox, oy = rnd.random()*3, rnd.random()*3
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != a]
        if g in r: v = g; u = [i for i in r if i != g][0]
        else: u, v = r
        for l in f.loops:
            if uvfit: l[uv].uv = ((l.vert.co[u]-lo[u])/max(dim[u], 1e-6), (l.vert.co[v]-lo[v])/max(dim[v], 1e-6))
            else: l[uv].uv = (l.vert.co[u]+ox, l.vert.co[v]+oy)
    if mx: bm.transform(mx)
    M = Matrix.Translation((loc[0], -loc[1], loc[2])) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
    bm.transform(M); bm.normal_update(); z = min(v.co.z for v in bm.verts)
    nr = None
    if smooth == 'w':
        nr = []
        for v in bm.verts:
            s = Vector()
            for f in v.link_faces: s += f.normal*(f.calc_area()**1.5)
            nr.append(s.normalized() if s.length > 0 else Vector((0, 0, 1)))
    me = bpy.data.meshes.new(name)
    for f in bm.faces: f.smooth = smooth != False
    bm.to_mesh(me); bm.free()
    if nr: me.normals_split_custom_set_from_vertices(nr)
    me.materials.append(mat(m))
    at = me.attributes.new('room', 'INT', 'FACE'); at.data.foreach_set('value', [ROOMS.index(room)]*len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    objs.setdefault(group or group_of(z, m), []).append(o); return o

# ---------- primitivas ----------
def rbox(w, d, h, r=.004, seg=2, c=(0, 0, 0)):
    """caja con cantos redondeados; centro en xy, base en z"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x*w+c[0], v.co.y*d+c[1], (v.co.z+.5)*h+c[2]))
    r = min(r, w*.45, d*.45, h*.45)
    if r > 0: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=.5, affect='EDGES')
    return bm

def soft(w, d, h, r=.05, crown=.02, wr=.0, n=9, seed=0, c=(0, 0, 0), arc=4, belly=0):
    """volumen blando (cojin, colchon)"""
    H = [w/2, d/2, h/2]; r = min(r, *[x*.98 for x in H]); ax = []
    for a in H:
        t = [a-r+r*math.sin(i/arc*math.pi/2) for i in range(arc+1)]
        m = max(2, int(n*(a/max(H)))+1); inner = [-(a-r)+2*(a-r)*i/m for i in range(1, m)]
        ax.append([-x for x in reversed(t)]+inner+t)
    bm = bmesh.new(); cache = {}
    def vert(p):
        k = tuple(round(x, 5) for x in p)
        if k in cache: return cache[k]
        q = [max(-(H[i]-r), min(H[i]-r, p[i])) for i in range(3)]; e = Vector([p[i]-q[i] for i in range(3)])
        e = e.normalized()*r if e.length > 1e-9 else e; s = Vector(q)+e
        fx = 1-(s.x/H[0])**2; fy = 1-(s.y/H[1])**2; fz = 1-(s.z/H[2])**2
        s.z += crown*max(fx, 0)*max(fy, 0)*(1 if s.z > 0 else -.15)
        if belly: s.x *= 1+belly*fz; s.y *= 1+belly*fz
        if wr:
            nn = Vector(q)+e; k3 = noise.noise(Vector((s.x*5+seed, s.y*5, s.z*5)))+.6*noise.noise(Vector((s.x*2+seed, s.y*14, s.z*9)))
            s += e.normalized()*wr*k3 if e.length > 1e-9 else Vector()
        v = bm.verts.new(s+Vector((c[0], c[1], c[2]+h/2))); cache[k] = v; return v
    for a in range(3):
        u, v = [i for i in range(3) if i != a]
        for sgn in (-1, 1):
            for i in range(len(ax[u])-1):
                for j in range(len(ax[v])-1):
                    q = []
                    for (ii, jj) in ((i, j), (i+1, j), (i+1, j+1), (i, j+1)):
                        p = [0]*3; p[a] = sgn*H[a]; p[u] = ax[u][ii]; p[v] = ax[v][jj]; q.append(vert(p))
                    if len(set(q)) == 4:
                        try: bm.faces.new(q)
                        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def pillow(w, d, h, seed=0, n=12):
    bm = bmesh.new(); g = {}
    for s in (1, -1):
        for i in range(n+1):
            for j in range(n+1):
                u = -1+2*i/n; v = -1+2*j/n; edge = i in (0, n) or j in (0, n)
                if s < 0 and edge: g[s, i, j] = g[1, i, j]; continue
                t = max(0, (1-abs(u)**3.2)*(1-abs(v)**3.2))**.42
                pinch = 1-.07*(1-abs(v)**2)*abs(u)**3; pi2 = 1-.07*(1-abs(u)**2)*abs(v)**3
                z = s*h/2*t+(noise.noise(Vector((u*2+seed, v*2, s)))*h*.10*t)
                g[s, i, j] = bm.verts.new((u*w/2*pinch, v*d/2*pi2, z+h/2))
        for i in range(n):
            for j in range(n):
                q = [g[s, i, j], g[s, i+1, j], g[s, i+1, j+1], g[s, i, j+1]]; bm.faces.new(q if s > 0 else q[::-1])
    return bm

def lathe(prof, n=32, sx=1, sy=1, cap=True):
    bm = bmesh.new(); R = []
    for r, z in prof: R.append([bm.verts.new((math.cos(2*math.pi*i/n)*r*sx, math.sin(2*math.pi*i/n)*r*sy, z)) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if cap:
        bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def loft(rings, n=36, cap0=True, cap1=True):
    """anillos (z, cx, cy, rx, ryFrente, ryFondo, exponente)"""
    bm = bmesh.new(); R = []
    for z, cx, cy, rx, rf, rb, e in rings:
        L = []
        for i in range(n):
            a = 2*math.pi*i/n; c, s = math.cos(a), math.sin(a)
            x = math.copysign(abs(c)**(2/e), c)*rx; y = math.copysign(abs(s)**(2/e), s)*(rb if s > 0 else rf); L.append(bm.verts.new((cx+x, cy+y, z)))
        R.append(L)
    for a, b in zip(R, R[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if cap0: bm.faces.new(R[0][::-1])
    if cap1: bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def tube(pts, r, n=10, closed=False):
    bm = bmesh.new(); P = [Vector(p) for p in pts]; R = []; up = None
    for i, p in enumerate(P):
        a = P[i-1] if i or closed else P[i]; b = P[(i+1) % len(P)] if i < len(P)-1 or closed else P[i]; t = (b-a).normalized()
        if up is None: up = t.orthogonal().normalized()
        up = (up-t*up.dot(t)).normalized(); s = t.cross(up)
        R.append([bm.verts.new(p+(up*math.cos(2*math.pi*k/n)+s*math.sin(2*math.pi*k/n))*r) for k in range(n)])
    pr = list(zip(R, R[1:]))+([(R[-1], R[0])] if closed else [])
    for a, b in pr:
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if not closed: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def bend(pts, r=.05, k=6):
    """redondea las esquinas de una poligonal"""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        d1 = (a-b); d2 = (c-b); q = min(r, d1.length*.49, d2.length*.49); s = b+d1.normalized()*q; e = b+d2.normalized()*q
        out += [s*(1-t)**2+b*2*t*(1-t)+e*t*t for t in [i/k for i in range(k+1)]]
    return out+[P[-1]]

def prism(poly, z0, z1, r=0):
    """poligono en ejes del plano -> malla absoluta (usar loc=(0,0,0))"""
    bm = bmesh.new(); A = [bm.verts.new((x, -y, z0)) for x, y in poly]; B = [bm.verts.new((x, -y, z1)) for x, y in poly]; n = len(poly)
    bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i+1) % n], B[(i+1) % n], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if r: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=2, profile=.5, affect='EDGES')
    return bm

def boxp(x0, y0, z0, x1, y1, z1, m, room, r=.002, **k):
    """caja dada por esquinas del plano"""
    return finish(rbox(x1-x0, y1-y0, z1-z0, r), 'b', m, room, ((x0+x1)/2, (y0+y1)/2, z0), **k)

def quad(w, h, m, room, loc, rot, **k):
    bm = bmesh.new(); v = [bm.verts.new(p) for p in ((-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h))]; bm.faces.new(v)
    return finish(bm, 'q', m, room, loc, rot, smooth=False, **k)

def col(x0, y0, x1, y1, z0, z1, a=0):
    """colision: caja centrada girada a grados (ejes del plano)"""
    (COLM if CTX['mob'] else COL).append([round(v, 3) for v in ((x0+x1)/2, (y0+y1)/2, abs(x1-x0)/2, abs(y1-y0)/2, a, z0, z1)])


def caras(F, m, room, group='shell0', uvf=None):
    """caras planas sueltas: F = [(puntos del plano (x,y,z), normal del plano)]; se orientan segun la normal"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv0'); vc = {}
    for P, n in F:
        q = []
        for p in P:
            k = tuple(round(c, 4) for c in p)
            if k not in vc: vc[k] = bm.verts.new((k[0], -k[1], k[2]))
            if vc[k] not in q: q.append(vc[k])
        f = bm.faces.new(q); f.normal_update()
        if f.normal.dot(Vector((n[0], -n[1], n[2]))) < 0: f.normal_flip()
        f.smooth = False; N = f.normal
        for l in f.loops:
            c = l.vert.co; l[uv].uv = uvf((c.x, -c.y, c.z)) if uvf else ((c.x, c.y) if abs(N.z) > .7 else (-c.x*N.y+c.y*N.x, c.z))
    me = bpy.data.meshes.new('caras'); nf = len(bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mat(m))
    me.attributes.new('room', 'INT', 'FACE').data.foreach_set('value', [ROOMS.index(room)]*nf); o = bpy.data.objects.new('caras', me); bpy.context.collection.objects.link(o); objs.setdefault(group, []).append(o); return o

def extr(poly, eje, c0, c1):
    """contorno en un plano vertical, con espesor. eje 'x': puntos (y,z); eje 'y': puntos (x,z)"""
    bm = bmesh.new(); f = (lambda a, z, c: (c, -a, z)) if eje == 'x' else (lambda a, z, c: (a, -c, z))
    A = [bm.verts.new(f(a, z, c0)) for a, z in poly]; B = [bm.verts.new(f(a, z, c1)) for a, z in poly]; n = len(poly); bm.faces.new(A); bm.faces.new(B)
    for i in range(n): bm.faces.new((A[i], A[(i+1) % n], B[(i+1) % n], B[i]))
    bm.normal_update(); bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
