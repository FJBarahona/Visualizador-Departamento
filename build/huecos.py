# Busca huecos: rayos desde dentro de cada ambiente que golpean una cara del casco por detras, o que se escapan
import bpy, json, os, sys, numpy as np
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f'{H}/escena.blend'); s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); base = json.load(open(f'{H}/base.json')); rng = np.random.default_rng(3); mal = 0
for n, p in base['sonda'].items():
    b = {}
    for dz in (.4, 1.35, 2.2):
        for _ in range(12000):
            P = Vector((p[0]+rng.uniform(-.08, .08), -p[1]+rng.uniform(-.08, .08), base['cuartos'][n][1]+dz)); d = Vector(rng.normal(size=3)); d.normalize(); vid = 0
            for _k in range(12):
                h, q, nn, i, o, _m = s.ray_cast(dg, P, d)
                if not h:   # se escapa sin pasar por una ventana
                    if not vid and not (n == 'patio' and d.z > 0): k = ('se escapa', tuple(round(c, 1) for c in P+d*1.5)); b[k] = b.get(k, 0)+1
                    break
                m = o.data.materials[o.data.polygons[i].material_index].name
                if o.name == 'nolm': P = q+d*.001; vid |= 'vidrio' in m or 'esm' in m; continue
                if o.name.startswith('shell') and nn.dot(d) > 1e-4: k = (o.name, m, tuple(round(c, 1) for c in q)); b[k] = b.get(k, 0)+1
                break
    c = sum(b.values()); mal += c; print('HUECOS', n, c, sorted(b.items(), key=lambda t: -t[1])[:3])
print('TOTAL', mal)
