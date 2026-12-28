# Arma la escena, luces y guarda .blend + layout.json
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from muebles import *
sol = todo(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'
# cielo + sol
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; N.clear()
o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); mr = N.new('ShaderNodeMapRange')
mr.inputs[1].default_value = -1; nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = 5.0
e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.42, .40, .37, 1); e[1].position = 1; e[1].color = (.36, .55, .88, 1)
for p, c in ((.49, (.55, .54, .52, 1)), (.505, (.95, .96, .97, 1)), (.62, (.66, .79, .97, 1))): k = e.new(p); k.color = c
# nubes: el cielo de las fotos esta casi cubierto
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .55; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0])
nr = N.new('ShaderNodeMapRange'); nr.inputs[1].default_value = .36; nr.inputs[2].default_value = .62; nr.inputs[3].default_value = .25; nr.inputs[4].default_value = 1; nt.links.new(nz.outputs[0], nr.inputs[0]); gz = N.new('ShaderNodeMath'); gz.operation = 'GREATER_THAN'; gz.inputs[1].default_value = -.02; nt.links.new(sx.outputs[2], gz.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(nr.outputs[0], mu.inputs[0]); nt.links.new(gz.outputs[0], mu.inputs[1])
mxr = N.new('ShaderNodeMix'); mxr.data_type = 'RGBA'; nt.links.new(mu.outputs[0], mxr.inputs[0]); nt.links.new(cr.outputs[0], mxr.inputs[6]); mxr.inputs[7].default_value = (.86, .88, .91, 1); nt.links.new(mxr.outputs[2], bg.inputs[0])
L = bpy.data.lights.new('sol', 'SUN'); L.energy = 14; L.angle = .035; L.color = (1, .93, .82); ob = bpy.data.objects.new('sol', L); bpy.context.collection.objects.link(ob)
d = Vector((.714, .380, -.588)); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()  # sol de tarde, desde el costado: entra al Dormitorio 1 como en las fotos
def portal(c, n, w, h):
    """guia para que la luz del cielo se muestree por la ventana (menos ruido)"""
    A = bpy.data.lights.new('p', 'AREA'); A.shape = 'RECTANGLE'; A.size = w; A.size_y = h; A.cycles.is_portal = True; q = bpy.data.objects.new('p', A); q.location = (c[0], -c[1], c[2]); q.rotation_euler = Vector((n[0], -n[1], n[2])).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(q)
for u0, u1, z0, z1 in VF[1:]: p = FP((u0+u1)/2, -.36); portal((*p, (z0+z1)/2), (NV[0], NV[1], 0), u1-u0, z1-z0)
for x0, x1, y in ((.905, 3.10, 5.72), (5.62, 7.76, 6.52), (8.182, 9.40, 7.17)): portal(((x0+x1)/2, y, 4.6), (0, -1, 0), x1-x0, 1.6)
for y in (2.47, 3.735): portal((-.16, y, 4.6), (1, 0, 0), .7, 1.6)
portal((1.36, .75, 5.6), (0, 0, -1), 2.6, 1.5)
for x, y, z, W, r in LUZ:
    A = bpy.data.lights.new('l', 'AREA'); A.shape = 'DISK'; A.size = r; A.energy = W*.55; A.color = (1, .96, .89); q = bpy.data.objects.new('l', A); q.location = (x, -y, z); bpy.context.collection.objects.link(q); q.visible_camera = False
CUARTOS = {'patio': ((.159,-.10,2.609,1.60), Z['patio'], 5.4), 'cocina': ((.159,1.60,5.2,5.4), Z['cocina'], T1), 'sala': ((4.05,.144,9.7,6.3), Z['sala'], T1), 'bano1': ((2.756,.894,3.894,2.692), Z['cocina'], T1),
 'hall': ((5.26,.149,6.36,2.97), P2, 5.4), 'dorm1': ((.065,1.648,5.112,5.50), P2, 5.4), 'bano2': ((2.801,.149,5.112,1.849), P2, 5.4), 'bano3': ((4.015,3.995,5.112,6.293), P2, 5.4), 'dorm2': ((5.38,3.045,7.985,6.04), P2, 5.4), 'dorm3': ((8.13,1.398,10.565,6.95), P2, 5.4)}
SONDA = {'patio': (1.5,.8), 'cocina': (2.3,3.1), 'sala': (7.6,3.0), 'bano1': (3.35,1.75), 'hall': (5.8,1.9), 'dorm1': (2.9,3.4), 'bano2': (4.2,1.0), 'bano3': (4.75,4.75), 'dorm2': (6.6,3.7), 'dorm3': (8.9,3.6)}
muros = {'0': corte(sol, .3, 0), '1': corte(sol, 4.0, 1)}
capas = {'0': corte(sol, 2.18, 0), '1': corte(sol, 5.35, 1)}
muros_col = []
xs, ys, zs, V = sol
json.dump(dict(colM=COLM, cuartos=CUARTOS, sonda=SONDA, rooms=ROOMS, col=COL, muros=muros, capas=capas, solZ=[float(v) for v in zs]), open(f'{HERE}/base.json', 'w'))
import pickle; pickle.dump(sol, open(f'{HERE}/sol.pkl', 'wb'))
for g, l in objs.items():
    print(g, len(l), 'tris', sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in l))
    with bpy.context.temp_override(active_object=l[0], selected_editable_objects=l, selected_objects=l): bpy.ops.object.join()
    l[0].name = g; l[0].data.name = g
bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/escena.blend')
