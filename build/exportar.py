# escena_uv.blend -> web/modelo.json + web/plano.json
import bpy, bmesh, json, os, sys, pickle, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
H = os.path.dirname(os.path.abspath(__file__)); W = f'{H}/../web'; MATS = json.load(open(f'{H}/materiales.json')); base = json.load(open(f'{H}/base.json')); ROOMS = base['rooms']
bpy.ops.wm.open_mainfile(filepath=f'{H}/escena_uv.blend')
subs = []; blob = bytearray(); tot = [0, 0]; FIJO = ('shell0', 'shell1', 'furn0', 'furn1', 'nolm', 'calle'); MUEB = ('mueb0', 'mueb1', 'nolmM')
import base64
def guarda(n): global blob; json.dump({'nota': 'Geometria del departamento: vertices e indices, segun los desplazamientos de plano.json (base64)', 'datos': base64.b64encode(blob).decode()}, open(f'{W}/{n}.json', 'w')); print(n, round(len(blob)/1e6, 2), 'MB'); blob = bytearray()  # .json y no .bin: los .bin no se entregan en enlaces publicos
def put(a):
    while len(blob) % 4: blob.append(0)
    o = len(blob); blob.extend(a.tobytes()); return o
def cose(me):
    """parte los bordes donde otro muro apoya un vertice (union en T): si no, la tarjeta grafica deja rayitas de un pixel"""
    bm = bmesh.new(); bm.from_mesh(me); P = np.array([v.co for v in bm.verts]); n = 0
    for e in list(bm.edges):
        a, b = e.verts; A = np.array(a.co); d = np.array(b.co)-A; l = np.linalg.norm(d)
        if l < .02: continue
        t = (P-A)@d/l**2; q = (t*l > 2e-3) & (t*l < l-2e-3); q[q] = np.linalg.norm(P[q]-A-t[q][:, None]*d, axis=1) < 2e-4; T = sorted({round(float(t[j])*l, 4): j for j in np.flatnonzero(q)}.items()); s0 = 0; v0 = a; ed = e
        for s, j in T: ed2, nv = bmesh.utils.edge_split(ed, v0, (s-s0)/(l-s0)); nv.co = P[j]; ed = next(x for x in nv.link_edges if x.other_vert(nv) is b); v0 = nv; s0 = s; n += 1
    bm.to_mesh(me); bm.free(); return n
def tapadas(g, T):
    """triangulos que quedaron sin nada de luz en el horneado: estan pegados a otra pieza y solo ensucian las esquinas"""
    f = [f'{H}/bake/{x}.npy' for x in ([g, g+'m'] if g.startswith('shell') else [g])]; fuera = np.zeros(len(T), bool)
    if not g.startswith(('shell', 'furn')) or not all(map(os.path.exists, f)): return fuera
    k = 9; B = np.array([(i/k, j/k, 1-(i+j)/k) for i in range(1, k) for j in range(1, k-i)]); Q = np.einsum('kc,tcd->tkd', B, T); fuera[:] = True
    for x in f: a = np.load(x, mmap_mode='r'); h, w = a.shape[:2]; s = a[np.clip((Q[..., 1]*h).astype(int), 0, h-1), np.clip((Q[..., 0]*w).astype(int), 0, w-1)]; fuera &= ((s[..., :3].max(-1) <= 1e-4) & (s[..., 3] > .5)).all(1)
    return fuera
# paredes, techos y pisos comparten la misma cuadricula: asi sus bordes caen exactamente en el mismo punto y no asoma luz en los encuentros
_c = np.concatenate([np.array([v.co for v in bpy.data.objects[g].data.vertices]) for g in ('shell0', 'shell1')]); _c = np.stack([_c[:, 0], _c[:, 2], -_c[:, 1]], 1); cas0 = _c.min(0); casS = float((_c.max(0)-cas0).max()); print('cuadricula', round(casS/65535*1000, 3), 'mm')
for g in FIJO+MUEB:
    if g == MUEB[0]: guarda('modelo')
    if g not in bpy.data.objects: continue
    me = bpy.data.objects[g].data
    if g.startswith('shell'): print(g, 'uniones', cose(me))
    me.calc_loop_triangles(); n = len(me.loop_triangles); L = np.empty(n*3, np.int32); me.loop_triangles.foreach_get('loops', L); P = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', P)
    nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(nl*3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    def uv(k):
        a = np.zeros(nl*2, np.float32)
        if k in me.uv_layers: me.uv_layers[k].data.foreach_get('uv', a)
        return a.reshape(-1, 2)
    u0, u1 = uv('uv0'), uv('lm'); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); rm = np.empty(len(me.polygons), np.int32); me.attributes['room'].data.foreach_get('value', rm)
    names = [m.name for m in me.materials]; groups = {}; fuera = tapadas(g, u1[L.reshape(-1, 3)])
    if fuera.any(): print(g, 'triangulos tapados que se quitan', int(fuera.sum()), 'de', n)
    for t in range(n):
        if fuera[t] and names[mi[P[t]]] in ('porcelanato', 'porc_liso', 'zocalo') and g.startswith('furn'): continue   # solo zocalos: el metal siempre sale negro en el horneado y se queda
        if g == 'calle': groups.setdefault(('afuera', ''), []).append(t); continue
        m = names[mi[P[t]]]
        if m == 'espejo': continue
        r = ROOMS[rm[P[t]]] if MATS[m].get('env') else ''
        groups.setdefault((m, r), []).append(t)
    for (m, r), T in sorted(groups.items()):
        l = L.reshape(-1, 3)[T].ravel(); p = co[vi[l]]; p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); q = no[l]; q = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1); a = u0[l].copy(); s = MATS[m].get('s', 1)
        a -= np.floor(a.min(0)/s)*s if m not in ('cuadro1', 'cuadro2') else 0
        K = np.concatenate([np.round(p*4000), np.round(q*100), np.round(a*4000), np.round(u1[l]*32768)], 1).astype(np.int64); _, f, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        p, q, a, b = p[f], q[f], a[f], u1[l][f]; lo, sc = (cas0, casS) if g.startswith('shell') else (p.min(0), max((p.max(0)-p.min(0)).max(), 1e-3)); us = max(a.max(), 1e-3)
        d = dict(g=g, f=int(g in MUEB), m=m, r=r, n=len(p), k=len(inv), lo=[round(float(v), 5) for v in lo], sc=float(sc), us=float(us))
        pp = np.zeros((len(p), 4), np.uint16); pp[:, :3] = np.round((p-lo)/sc*65535); qq = np.zeros((len(p), 4), np.int8); qq[:, :3] = np.round(q*127)
        d['p'] = put(pp); d['q'] = put(qq); d['a'] = put(np.round(np.clip(a/us, 0, 1)*65535).astype(np.uint16)); d['b'] = put(np.round(np.clip(b, 0, 1)*65535).astype(np.uint16)); d['w'] = 2 if len(p) < 65536 else 4
        d['i'] = put(inv.astype(np.uint16 if d['w'] == 2 else np.uint32)); subs.append(d); tot[0] += len(p); tot[1] += len(inv)//3
guarda('modelo_m')
from types import SimpleNamespace
sol = pickle.load(open(f'{H}/sol.pkl', 'rb')); xs, ys, zs, V = sol
def corte(z):
    k = np.searchsorted(zs, z)-1; M = V[:, :, k]; out = []
    for j in range(M.shape[1]):
        i = 0
        while i < M.shape[0]:
            if M[i, j]:
                a = i
                while i < M.shape[0] and M[i, j]: i += 1
                out.append((float(xs[a]), float(ys[j]), float(xs[i]), float(ys[j+1])))
            else: i += 1
    out.sort(key=lambda r: (r[0], r[2], r[1])); R = []
    for r in out:
        if R and R[-1][0] == r[0] and R[-1][2] == r[2] and abs(R[-1][3]-r[1]) < 1e-6: R[-1] = (R[-1][0], R[-1][1], R[-1][2], r[3])
        else: R.append(r)
    return R
r3 = lambda L: [[round(v, 3) for v in r] for r in L]
C = base['col']; CM = base['colM']
for z, a, b in ((.1, -1, 2.6), (3.3, 2.62, 5.4)):
    for x0, y0, x1, y1 in corte(z): C.append([round((x0+x1)/2, 3), round((y0+y1)/2, 3), round((x1-x0)/2, 3), round((y1-y0)/2, 3), 0, a, b])
SL = .1979; A = math.degrees(math.atan(SL)); fx = 4.9; C.append([fx, round(4.446+SL*(fx-.208)+.13, 3), 5.2, .125, round(A, 2), -1, 2.6])
C += [[9.78, 3.40, .06, .46, 0, -1, 2]]
# areas utiles
def en(R, x, y): return any(a <= x <= c and b <= y <= d for a, b, c, d in R)
G = {'Patio': [(.159,-.003,2.609,1.492)], 'Cocina y lavandería': [(.159,1.644,2.609,5.4),(2.609,2.844,5.17,5.6),(4.046,1.242,4.74,2.9)], 'Sala comedor': [(5.17,1.242,9.7,6.4),(4.74,1.242,5.2,3.69),(5.255,.144,8.602,1.242)], 'Baño de visita': [(2.756,.894,3.555,2.692),(3.5,1.242,3.894,2.692)],
 'Dormitorio 1': [(.065,1.648,2.48,5.50),(2.4,1.996,5.112,3.848),(2.4,3.8,3.863,5.50)], 'Baño del dormitorio 1': [(4.015,3.995,5.112,6.293)], 'Dormitorio 2': [(5.372,3.045,7.985,4.5),(5.41,4.5,7.985,6.04),(6.443,2.41,7.985,3.045)], 'Dormitorio 3': [(6.509,1.398,8.15,2.3),(8.13,1.398,10.565,4.432),(10.5,2.654,10.846,4.432),(8.13,4.4,9.562,6.95),(9.5,4.764,10.457,5.88),(9.5,4.4,9.748,5.88)], 'Baño del pasillo': [(2.801,.898,4.01,1.849),(4.0,.149,5.112,1.849)]}
st = .02; areas = {}
for n, R in G.items():
    c = 0
    for x in np.arange(0, 11.2, st):
        for y in np.arange(0, 7.4, st):
            if en(R, x, y) and (n not in ('Cocina y lavandería', 'Sala comedor') or y < 4.446+SL*(x-.208)): c += 1
    areas[n] = round(c*st*st, 1)
print(areas)
json.dump(dict(subs=subs, mats=MATS, cuartos=base['cuartos'], sonda=base['sonda'], col=C, colM=CM, muros={k: r3(v) for k, v in base['muros'].items()}, capas={k: r3(v) for k, v in base['capas'].items()}, areas=areas), open(f'{W}/plano.json', 'w'), separators=(',', ':'))
print('subs', len(subs), 'vert', tot[0], 'tris', tot[1], 'col', len(C))

import subprocess
if os.path.exists(f'{W}/luz/mueb1.webp'): [subprocess.run(['python3', os.path.join(H, q)], check=True) for q in ('ligero.py',)]; subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pesos.py')], check=True)  # la pagina necesita la tabla de tamanos
