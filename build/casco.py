# Casco del duplex 1 (frente-izquierda): muros, vanos, losas, escalera. Medidas tomadas de los planos.
from lib import *
T1 = 2.50; Z = dict(patio=-.47, cocina=-.37, sala=-.74, p2=2.80, t1=T1, t2=5.40); ZI = -.535  # techo del primer piso y grada intermedia, medidos en las fotos
B = -1.0
m1 = [(-.091,-.155,.159,4.75),(.159,-.155,2.609,-.003),(2.609,-.155,2.756,2.844),
 (2.609,-.155,3.707,.894),(3.555,-.155,5.255,1.242),  # el baño vecino va macizo: no es parte de este duplex
 (3.894,1.095,4.046,2.844),(2.609,2.692,4.046,2.844),(5.255,-.155,9.851,.144),(9.7,-.003,9.851,6.45),
 (-.091,4.40,.38,4.80),(5.108,4.52,5.407,4.82),(9.7,-.155,10.003,.144),(9.7,4.343,10.003,4.642),(9.7,6.28,10.003,6.55),
 (.159,1.492,2.609,1.644)]
m2 = [(-.086,-.199,.217,.149),(-.086,.0,.065,5.648),(-.086,1.501,2.801,1.648),(-.086,5.50,4.015,5.648),(-.086,4.36,.205,4.69),(2.48,1.501,2.801,1.996),(-.086,-.15,2.801,.001),
 (2.649,-.15,2.801,1.996),(2.649,.751,4.01,.898),(3.858,.001,4.01,.898),(2.649,-.15,9.86,.149),(2.649,1.849,5.26,1.996),(5.112,.849,5.26,1.996),(5.112,-.15,5.411,.149),
 (5.112,2.898,5.46,3.045),(5.112,2.898,5.372,4.5),(5.112,4.5,5.41,6.445),(5.112,4.36,5.445,4.69),(7.985,2.30,8.130,6.445),(5.112,6.04,8.130,6.445),(3.216,3.848,5.26,3.995),(3.863,3.848,4.015,6.445),(3.863,6.293,8.130,6.445),
 (6.32,1.251,10.81,1.398),(9.704,.0,9.86,1.398),(6.362,2.30,8.130,2.41),(6.32,1.251,6.509,2.41),(6.32,2.30,6.443,3.045),(5.112,1.90,5.26,3.045),(5.112,2.898,6.443,3.045),
 # dormitorio 3, medido en sus fotos: entrada angosta, ancho mayor al fondo del closet y tramo angosto hacia la ventana
 (8.008,2.30,8.130,7.10),(8.130,6.27,8.182,6.96),(8.008,6.95,10.607,7.10),(9.562,5.88,10.607,7.10),(10.457,4.432,10.607,7.10),(9.748,4.432,11.06,4.586),(9.748,4.432,10.079,4.764),(10.846,2.50,11.06,4.586),(10.565,2.50,11.06,2.654),(10.565,1.251,10.81,2.654),
 (5.112,.0,5.26,1.0)]
losa = [(-.086,1.501,5.3,5.648),(2.649,.751,5.3,1.6),(3.858,-.15,6.357,1.6),(3.863,1.5,9.856,6.445),(8.008,1.251,11.06,4.495),(8.008,4.4,10.607,7.10),(6.357,1.251,9.856,1.6)]
S = [(*r, B, 2.80) for r in m1]+[(*r, T1, 5.52) for r in m2]+[(*r, T1, 2.80) for r in losa]+[(.1, 4.52, 9.8, 4.82, 2.21, 2.6)]  # y la viga
S += [(.0, 4.36, 3.9, 4.69, 5.11, 5.45), (5.2, 4.36, 8.05, 4.69, 5.15, 5.45), (9.752, 1.30, 9.976, 6.0, 5.165, 5.45), (8.05, 4.432, 9.80, 4.714, 5.05, 5.45)]  # vigas del segundo piso
S += [(*r, 5.40, 5.52) for r in losa+[(6.2,-.15,9.86,1.4)]]
P2 = 2.80
vanos = [ # x0,y0,x1,y1,z0,z1
 (.159,1.4,1.81,1.7,.40,T1),(1.81,1.4,2.609,1.7,-.37,T1),(2.5,.89,2.8,1.45,1.165,1.97),(3.8,1.992,4.1,2.692,-.37,1.87),(9.6,2.95,9.9,3.85,-.74,1.45),
 (2.55,.11,2.70,.71,1.165,1.97),(.27,-.10,2.609,.05,-.47,1.97),(.12,-.3,2.10,.05,2.525,4.1),  # ventana vecina (nicho), nicho y panel amarillo del patio
 (-.2,.149,.1,1.501,3.8,5.4),(-.2,2.12,.1,2.82,3.78,5.4),(-.2,3.385,.1,4.085,3.78,5.4),(.905,5.4,3.10,5.75,3.79,5.4),(4.015,6.2,5.112,6.5,3.865,5.4),(5.62,6.0,7.76,6.5,3.77,5.4),(8.182,6.9,9.40,7.2,3.78,5.4),
 (2.6,.898,2.85,1.468,4.28,5.4),(5.05,.149,5.3,.849,P2,4.95),(5.05,1.996,5.3,2.898,P2,4.95),(4.412,3.8,5.112,4.05,P2,4.95),(5.38,2.85,6.30,3.09,P2,4.95),(6.25,1.398,6.55,2.30,P2,4.95)]
pisos = [(.1,-.155,2.65,1.55,Z['patio']),(.1,1.55,4.30,5.6,Z['cocina']),(2.7,.85,4.0,2.75,Z['cocina']),(4.30,1.2,9.9,6.6,Z['sala']),(5.2,.1,9.9,1.3,Z['sala'])]
S += [(a,b,c,d,B,z) for a,b,c,d,z in pisos]+[(3.72,3.705,4.03,5.4,B,.42)]  # muro de la barra

R1 = [('patio',.159,-.105,2.609,1.50),('bano1',2.756,.894,3.97,2.692),('cocina',-.1,1.4,4.0,5.8),('cocina',4.0,3.70,5.17,5.8),('sala',4.0,1.24,9.78,6.7),('sala',5.25,.1,9.75,1.3)]
R2 = [('patio',.065,.001,2.649,1.501),('bano3',4.015,3.92,5.112,6.37),('dorm1',3.216,3.995,3.863,5.50),('bano2',2.72,.898,4.01,1.849),('bano2',4.01,.149,5.186,1.849),('hall',5.186,.149,6.357,2.97),('hall',6.3,1.398,6.43,2.30),
 ('dorm2',6.443,2.41,8.008,3.1),('dorm2',5.26,2.97,8.008,6.13),('sala',6.357,.149,9.704,1.251),('dorm3',6.43,1.398,10.65,2.3),('dorm3',8.11,2.2,10.6,7.04),('dorm3',10.0,2.6,10.90,4.5),('dorm1',-.02,1.648,5.186,5.58)]
def room_at(x, y, z):
    if z < B+.01: return None
    for n, a, b, c, d in (R1 if z < 2.70 else R2):
        if a <= x <= c and b <= y <= d: return n
    return None
PISO = dict(patio='porcelanato', cocina='porcelanato', sala='laminado', bano1='bano_n', bano2='bano_n45', bano3='bano_n45', hall='porcelanato', dorm1='laminado', dorm2='laminado', dorm3='laminado')
UVO = {('pared60','cocina'): (.10, .01), ('pared60','patio'): (.28, -.31), ('bano_b','bano1'): (.24, -.02)}
UVP = {'bano_b45': dict(S=(3.087,.251), W=(1.379,.251), E=(.143,.251), N=(.41,.251)), 'bano_n45': dict(S=(3.087,.251), W=(1.379,.251), E=(.143,.251), N=(.41,.251), F=(-3.087, 1.379)), 'bano_c': dict(S=(4.665,.063), W=(5.76,.063), E=(.004,.063), N=(.025,.063))}  # segundo piso: por pared  # para que las juntas caigan donde en la foto

def malla(S, vanos, xs, ys, zs, matfn, T=None, name='casco'):
    """union de cajas por celdas -> malla limpia con caras coplanares fusionadas"""
    xs, ys, zs = [np.unique(np.round(v, 4)) for v in (xs, ys, zs)]
    c = [(v[1:]+v[:-1])/2 for v in (xs, ys, zs)]; V = np.zeros([len(v) for v in c], bool)
    def sel(b): return np.ix_(*[(c[i] > b[i]) & (c[i] < b[i+3]) for i in range(3)])
    for x0, y0, x1, y1, z0, z1 in S[0]: V[sel((x0, y0, z0, x1, y1, z1))] = True
    for x0, y0, x1, y1, z0, z1 in vanos: V[sel((x0, y0, z0, x1, y1, z1))] = False
    for x0, y0, x1, y1, z0, z1 in S[1]: V[sel((x0, y0, z0, x1, y1, z1))] = True
    A = np.pad(V, 1); faces = {}
    bm = bmesh.new(); vc = {}; names = []; rl = bm.faces.layers.int.new('room')
    def vx(i, j, k):
        q = (i, j, k)
        if q not in vc: vc[q] = bm.verts.new((xs[i], ys[j], zs[k]))
        return vc[q]
    for ax in range(3):
        for s in (1, -1):
            nb = np.roll(A, -s, ax); F = np.argwhere(A & ~nb)-1
            for i, j, k in F:
                q = [i, j, k]; q[ax] += s; n = [0, 0, 0]; n[ax] = s
                p = [c[t][q[t]] if 0 <= q[t] < len(c[t]) else (-99 if q[t] < 0 else 99) for t in range(3)]
                r = matfn(p, n, (xs, ys, zs)[ax][(i, j, k)[ax]+(s > 0)])
                if r is None: continue
                e = [i, j, k]; e[ax] += (s > 0); u, v = [t for t in range(3) if t != ax]; L = []
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    w = e[:]; w[u] += du; w[v] += dv; L.append(vx(*w))
                f = bm.faces.new(L); m, room = r
                if m not in names: names.append(m)
                f.material_index = names.index(m); f[rl] = ROOMS.index(room); f.normal_update()
                if f.normal[ax]*s < 0: f.normal_flip()
    solid = (xs, ys, zs, V)
    bmesh.ops.dissolve_limit(bm, angle_limit=.002, verts=bm.verts, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0].material_index == e.link_faces[1].material_index and e.link_faces[0][rl] == e.link_faces[1][rl]], use_dissolve_boundaries=False, delimit={'MATERIAL'})
    # al espacio del plano y luego a Blender (y invertida)
    for v in bm.verts:
        p = T(v.co) if T else v.co; v.co = (p[0], -p[1], p[2])
    for f in bm.faces: f.normal_flip()
    bm.normal_update(); uv = bm.loops.layers.uv.new('uv0')
    for f in bm.faces:
        n = f.normal; f.smooth = False; nm = names[f.material_index]; rm = ROOMS[f[rl]]; du, dv = UVO.get((nm, rm), (0, 0))
        if nm in UVP: du, dv = UVP[nm].get('F' if abs(n.z) > .7 else 'S' if n.y > .5 else 'N' if n.y < -.5 else 'E' if n.x < 0 else 'W', (0, 0))
        if nm == 'porcelanato' and rm == 'hall': du, dv = -5.72, 2.42
        for l in f.loops:
            p = l.vert.co
            if abs(n.z) > .7 and nm == 'laminado' and rm.startswith('dorm'): l[uv].uv = (p.y+.13, p.x+.31)  # arriba las tablillas van de la calle hacia el fondo
            elif abs(n.z) > .7: l[uv].uv = (p.x+du, p.y+dv) if nm in UVP or rm == 'hall' else (p.x, p.y)
            else: l[uv].uv = (-p.x*n.y+p.y*n.x+du, p.z+dv)
    return bm, names, solid

def emitir(bm, names, name, group):
    rl = bm.faces.layers.int['room']; rr = [f[rl] for f in bm.faces]; bm.faces.layers.int.remove(rl)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for n in names: me.materials.append(mat(n))
    me.attributes.new('room', 'INT', 'FACE').data.foreach_set('value', rr)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); objs.setdefault(group, []).append(o); return o

def mfn(p, n, c):
    x, y, z = p; r = room_at(x, y, z)
    if z > 5.5: return None
    if r is None:
        if z < -.02 or abs(n[2]) == 1 and z < 0: return None
        return ('exterior', 'exterior')
    if z < 2 and r in ('cocina', 'sala') and (n[2] == 1 and abs(c-Z['cocina']) < .012 or not n[2] and x < (4.72 if r == 'sala' else 9) and z < Z['cocina']): return None  # el piso de la cocina es una cara propia
    if n[2] == 1 and abs(c-Z['sala']) < .012: return ('laminado', 'sala')
    up = z > 2.70; base = P2 if up and r != 'sala' and r != 'patio' else Z.get(r, Z['cocina'])
    if n[2] == 1:
        if up and r == 'patio': return ('exterior', r)
        fl = z < base+.45
        if fl: return (PISO[r], r)
        return ('muro', r)
    if n[2] == -1: return ('exterior' if r == 'patio' else 'muro' if z < 2.4 else 'techo', r)
    if up and r == 'bano2': return ('bano_n45' if z < base+.16 else 'bano_b45', r)
    if up and r == 'bano3': return ('bano_c', r)
    if r.startswith('bano') and not up: return ('bano_b', r)
    if r == 'patio': return ('pared60' if n[0] == 1 and x < .2 and .42 < z < 2.5 else 'exterior', r)
    if r == 'cocina' and not up and (n[0] == 1 and x < .4 or n[1] == -1 and x < .4 and y > 4.3): return ('pared60', r)
    if z < base: return (PISO[r], r)
    return ('muro', r)

def construir_casco():
    allb = S+vanos
    xs = [v for b in allb for v in (b[0], b[2])]+[v for r in R1+R2 for v in (r[1], r[3])]
    ys = [v for b in allb for v in (b[1], b[3])]+[v for r in R1+R2 for v in (r[2], r[4])]
    zs = [v for b in allb for v in (b[4], b[5])]+[2.70, 2.96, 0, 3.0, .42, 2.5]
    W = [s for s in S if s[5] > 2.6 and s[4] != 5.40 and not (s[4] == T1 and s[5] == 2.80)]; O = [s for s in S if s not in W]
    bm, names, sol = malla((W, O), vanos, xs, ys, zs, mfn)
    # recortar los pisos que pasan de la fachada inclinada
    # (en una malla aparte: si no, se borran caras de muros y columnas que comparten vertices)
    p = FP(0, -.12); bajo = lambda f: max(v.co.z for v in f.verts) < -.01; b0 = bm.copy()
    bmesh.ops.delete(b0, geom=[f for f in b0.faces if not bajo(f)], context='FACES'); bmesh.ops.delete(bm, geom=[f for f in bm.faces if bajo(f)], context='FACES')
    bmesh.ops.bisect_plane(b0, geom=list(b0.verts)+list(b0.edges)+list(b0.faces), dist=1e-5, plane_co=(p[0], -p[1], 0), plane_no=(-NV[0], NV[1], 0), clear_outer=True); emitir(b0, names, 'pisos0', 'shell0')
    # separar por piso para el atlas
    zc = [f.calc_center_median().z for f in bm.faces]
    b2 = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z > 2.75], context='FACES')
    bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.calc_center_median().z <= 2.75], context='FACES')
    emitir(bm, names, 'casco0', 'shell0'); emitir(b2, names, 'casco1', 'shell1')
    zocalos(sol)
    # fachada inclinada del primer piso
    def T(v): p = FP(v[0], -v[1]); return (p[0], p[1], v[2])
    fv = [(u0, -.1, u1, .4, z0, z1) for u0, u1, z0, z1 in VF]; fs = [(-.25, 0, 9.98, .249, B, T1+.02)]; us = FU(5.17, 5.43)[0]
    fx = [v for b in fs+fv for v in (b[0], b[2])]+[us]; fz = [v for b in fs+fv for v in (b[4], b[5])]+[-.74, -.37]
    def ff(p, n, c):
        if n[1] == -1 or (abs(p[1]-.12) < .13):
            r = 'cocina' if p[0] < us else 'sala'
            if p[2] < Z[r] or p[2] > T1: return None
            return ('pared60' if n[1] == -1 and p[0] < VF[0][0] else 'muro', r)
        return ('exterior', 'exterior') if p[2] > -.74 else None
    bm, names, _ = malla((fs, []), fv, fx, [0, .249], fz, ff, T); emitir(bm, names, 'fachada', 'shell0')
    return sol

# ---------- marco local de la fachada inclinada ----------
SL = .1979; AF = -math.degrees(math.atan(SL)); L_ = math.hypot(1, SL); DV = (1/L_, SL/L_); NV = (SL/L_, -1/L_); O_ = (.159, 4.446+SL*(.159-.208))
def FP(u, v): return (O_[0]+DV[0]*u+NV[0]*v, O_[1]+DV[1]*u+NV[1]*v)          # u a lo largo, v hacia adentro
def FU(x, y): dx, dy = x-O_[0], y-O_[1]; return (dx*DV[0]+dy*DV[1], dx*NV[0]+dy*NV[1])
VF = [(.69,2.90,.60,2.198),(4.20,5.34,.60,2.19),(5.57,8.09,.21,1.935)]  # ventanas medidas en las fotos: u0, u1, z0, z1

def zocalos(sol):
    xs, ys, zs, V = sol
    for rooms, zf in ((('hall', 'dorm1', 'dorm2', 'dorm3'), P2),):
        k = np.searchsorted(zs, zf+1e-4)-1; seg = {}
        k = min(range(len(zs)-1), key=lambda i: abs(zs[i]-zf)); M = V[:, :, k]; cx = (xs[1:]+xs[:-1])/2; cy = (ys[1:]+ys[:-1])/2
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                if M[i, j]: continue
                r = room_at(cx[i], cy[j], zf+.05)
                if r not in rooms: continue
                if r == 'sala' and (cx[i] > 8.55 and cy[j] < 2.75 or cy[j] < .2): continue
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = i+di, j+dj
                    if 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b]:
                        if di: seg.setdefault((r, 'x', xs[i+(di > 0)], di), []).append((ys[j], ys[j+1]))
                        else: seg.setdefault((r, 'y', ys[j+(dj > 0)], dj), []).append((xs[i], xs[i+1]))
        for (r, ax, c, s), L in seg.items():
            L.sort(); out = [list(L[0])]
            for a, b in L[1:]:
                if a <= out[-1][1]+1e-3: out[-1][1] = b
                else: out.append([a, b])
            for a, b in out:
                if b-a < .03: continue
                t = .012; q = (min(c, c-s*t), max(c, c-s*t))
                m = 'porc_liso' if r == 'hall' else 'zocalo'; e = .005; q2 = (min(c, c-s*(t+e)), max(c, c-s*(t+e)))
                if r == 'hall' and ax == 'y' and c < .2 and b > 6.3: b = 6.357
                P = [(q, 0, .095)] if r == 'hall' else [(q, 0, .092), (q2, .066, .080)]
                for w, z0, z1 in P:
                    if ax == 'x': boxp(w[0], a, zf+z0, w[1], b, zf+z1, m, r, 0 if z1 > .09 else .002, smooth=False if z1 > .09 else 'w')
                    else: boxp(a, w[0], zf+z0, b, w[1], zf+z1, m, r, 0 if z1 > .09 else .002, smooth=False if z1 > .09 else 'w')

def ventana(w, h, p, z, rot, room, n=2, m='aluminio', vid='vidrio', prof=.07):
    """ventana corrediza de aluminio; mira hacia adentro con rot"""
    f = .035; g = lambda bm, mm: finish(bm, 'v', mm, room, (*p, z), rot)
    for bm in (rbox(w, prof, f, .002, 1), rbox(w, prof, f, .002, 1, (0, 0, h-f)), rbox(f, prof, h-2*f, .002, 1, (-w/2+f/2, 0, f)), rbox(f, prof, h-2*f, .002, 1, (w/2-f/2, 0, f))): g(bm, m)
    if n == 0: finish(rbox(w-.04, .006, h-.04, 0, 1, (0, 0, .02)), 'v', vid, room, (*p, z), rot, smooth=False); return
    s = (w-2*f)/n+.02
    for i in range(n):
        cx = -w/2+f+(w-2*f)*(i+.5)/n; y = (-.014 if i % 2 else .014); q = .03; H = h-2*f
        for bm in (rbox(s, .022, q, .002, 1, (cx, y, f)), rbox(s, .022, q, .002, 1, (cx, y, h-f-q)), rbox(q, .022, H-2*q, .002, 1, (cx-s/2+q/2, y, f+q)), rbox(q, .022, H-2*q, .002, 1, (cx+s/2-q/2, y, f+q))): g(bm, m)
        bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((cx-s/2, y, f), (cx+s/2, y, f), (cx+s/2, y, h-f), (cx-s/2, y, h-f))]); finish(bm, 'v', vid, room, (*p, z), rot, smooth=False)

def puerta(x0, y0, x1, y1, z, h, hinge, cerr, abre, ang, room, room2=None, vidriada=False, m='wengue'):
    """vano rect; hinge (x,y); cerr/abre: angulos plano de la hoja cerrada y sentido (grados, x=0, y=90)"""
    t = .035; mm = 'aluminio' if vidriada else m; hor = (x1-x0) > (y1-y0)
    if hor: J = [(x0, y0-.012, x0+t, y1+.012), (x1-t, y0-.012, x1, y1+.012)]; D = (x0, y0-.012, x1, y1+.012)
    else: J = [(x0-.012, y0, x1+.012, y0+t), (x0-.012, y1-t, x1+.012, y1)]; D = (x0-.012, y0, x1+.012, y1)
    for a, b, c, d in J: boxp(a, b, z, c, d, z+h-t, mm, room, .003)
    boxp(D[0], D[1], z+h-t, D[2], D[3], z+h, mm, room, .003)
    w = ((x1-x0) if hor else (y1-y0))-2*t-.004; a = math.radians(cerr+(ang if abre > 0 else -ang)); c, s = math.cos(a), math.sin(a)
    mx = Matrix.Translation((w/2, 0, 0)); L = (hinge[0], hinge[1], z+.008); R = -math.degrees(a); H = h-t-.012
    if vidriada:
        q = .06
        for bm in (rbox(w, .035, q, .002, 1), rbox(w, .035, q, .002, 1, (0, 0, H-q)), rbox(q, .035, H-2*q, .002, 1, (-w/2+q/2, 0, q)), rbox(q, .035, H-2*q, .002, 1, (w/2-q/2, 0, q)), rbox(w-2*q, .033, .05, .002, 1, (0, 0, .95))): finish(bm, 'p', mm, room, L, R, mx=mx)
        bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, H), (-w/2, 0, H))]); finish(bm, 'p', 'vidrio', room, L, R, mx=mx, smooth=False)
    else:
        finish(rbox(w, .04, H, .002, 1), 'p', m, room, L, R, mx=mx, grain=2)
    for y in (-1, 1):
        finish(lathe([(0, 0), (.032, 0), (.032, .006), (.013, .010), (.013, .030), (.026, .040), (.031, .055), (.026, .070), (.012, .076), (0, .077)], 24, cap=False), 'p', 'cromo', room, L, R, mx=mx @ Matrix.Translation((w/2-.06, y*.02, 1.0)) @ Matrix.Rotation(math.radians(90*y), 4, 'X'))

def corte(sol, z, tag):
    """planta cortada para la vista de maqueta"""
    xs, ys, zs, V = sol; k = np.searchsorted(zs, z)-1; out = []
    M = V[:, :, k]
    for j in range(M.shape[1]):
        i = 0
        while i < M.shape[0]:
            if M[i, j]:
                a = i
                while i < M.shape[0] and M[i, j]: i += 1
                out.append((float(xs[a]), float(ys[j]), float(xs[i]), float(ys[j+1])))
            else: i += 1
    # fusion vertical
    out.sort(key=lambda r: (r[0], r[2], r[1])); R = []
    for r in out:
        if R and R[-1][0] == r[0] and R[-1][2] == r[2] and abs(R[-1][3]-r[1]) < 1e-6: R[-1] = (R[-1][0], R[-1][1], R[-1][2], r[3])
        else: R.append(r)
    return R
