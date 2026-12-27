import bpy, sys, math, time
from mathutils import Vector
import os
H=os.path.dirname(os.path.abspath(__file__)); out=sys.argv[1]; spp=int(sys.argv[2]); W=int(sys.argv[3]); want=sys.argv[4:]
bpy.ops.wm.open_mainfile(filepath=f'{H}/escena.blend'); s=bpy.context.scene
V={ # ojo xyz plano, mira xyz, lente
'planta1':((4.9,9.5,9),(4.9,3.2,0),30),'planta2':((5.2,10.5,13.5),(5.2,3.4,2.8),32),
'sala':((9.3,2.95,.86),(5.6,4.4,.1),17),'sala2':((5.3,3.3,1.05),(9.6,3.6,.2),17),'comedor':((8.3,4.4,.86),(6.2,1.2,.1),18),'cocina':((3.4,1.9+1.2,1.2),(1.2,4.6,.3),16),'cocina2':((3.3,3.9,1.2),(.6,1.4,.4),16),'entrada':((9.3,3.8,.86),(3.0,3.0,.2),17),
'bano1':((3.75,2.5,1.2),(3.0,1.2,.3),15),'dorm1':((4.8,2.4,4.35),(.8,3.6,3.5),17),'dorm1b':((.6,5.0,4.35),(3.4,2.4,3.6),17),'dorm2':((5.6,3.3,4.35),(7.9,5.8,3.4),17),'dorm3':((8.4,6.8,4.35),(9.6,1.5,3.3),18),'bano2':((5.0,.4,4.35),(3.0,1.6,3.4),15),'bano3':((4.8,4.1,4.35),(4.4,6.2,3.4),15),'hall':((5.6,2.7,4.35),(6.8,.4,3.0),17),'patio':((2.3,2.4,1.2),(.6,.4,.6),17)}
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); s.camera=o
s.render.resolution_x=W; s.render.resolution_y=int(W*.66); s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=8; s.cycles.diffuse_bounces=6; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=float(os.environ.get('EXP','0'))
for n in want or V:
    e,t,l=V[n]; a=Vector((e[0],-e[1],e[2])); b=Vector((t[0],-t[1],t[2])); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); c.lens=l
    c.clip_start=.05
    if n.startswith('planta'): c.clip_start = 5.2
    s.render.filepath=f'{out}/{n}.png'; t0=time.time(); bpy.ops.render.render(write_still=True); print('VISTA',n,round(time.time()-t0,1),flush=True)
