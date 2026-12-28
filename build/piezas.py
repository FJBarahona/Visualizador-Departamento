# Piezas para armar lo de afuera: materiales, mallas de miles de piezas, casas, arboles, autos, rejas y tubos (animales, juegos).
from casco import *
C_CALLE, C_OESTE = (6.0, 5.8, 4.0), (-.75, 3.1, 4.4)   # desde donde se hornean las vistas (x, y, z del plano)
R_ = random.Random(23); RN = np.random.default_rng(23); GRAD = math.pi/180
PU = lambda u, w, z=0: (*FP(u, -w), z)                 # u a lo largo de la calle (hacia abajo), w hacia el frente
PERFIL = [(-62, 7.6), (-40, 5.2), (-28, 3.5), (-20, 2.2), (-14, 1.28), (-9, .55), (-5, -.05), (-1, -.62), (3, -1.16), (7, -1.76), (11, -2.42), (16, -3.25), (24, -4.6), (32, -5.7), (62, -7.5)]
def CALZ(u): return float(np.interp(u, *zip(*PERFIL)))      # la calle baja hacia el este (medido en las fotos)
def hx(c): return np.array(lin(c)[:3])
def suave(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)

# ---------- materiales ----------
BRUMA = (.62, .72, .86)
def mat_b(name, tono=.10, esc=.35, brillo=0, bruma=5200, fino=0, trans=0):
    """color por cara (atributo c) con manchas suaves; lo lejano se aclara un poco hacia el azul"""
    if name in mats: return mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse')
    g = N.new('ShaderNodeNewGeometry'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'c'; f = None
    for e, t in ((esc, tono), (fino, tono*.7)):
        if not e: continue
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = e; n.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1-t*1.6; r.inputs[4].default_value = 1+t*1.6; L.new(n.outputs[0], r.inputs[0]); s = r.outputs[0]
        if f: q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L.new(f, q.inputs[0]); L.new(s, q.inputs[1]); s = q.outputs[0]
        f = s
    k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L.new(at.outputs['Color'], k.inputs[0]); L.new(f, k.inputs['Scale']); L.new(k.outputs[0], d.inputs[0]); sal = d.outputs[0]
    if trans: t = N.new('ShaderNodeBsdfTranslucent'); L.new(k.outputs[0], t.inputs[0]); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = trans; L.new(sal, x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); sal = x.outputs[0]
    if brillo: b = N.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .08; b.inputs[0].default_value = (.8, .85, .9, 1); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = brillo; L.new(sal, x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); sal = x.outputs[0]
    if bruma:
        c = N.new('ShaderNodeCameraData'); e = N.new('ShaderNodeMath'); e.operation = 'DIVIDE'; e.inputs[1].default_value = -bruma; L.new(c.outputs['View Distance'], e.inputs[0]); e2 = N.new('ShaderNodeMath'); e2.operation = 'EXPONENT'; L.new(e.outputs[0], e2.inputs[0]); e3 = N.new('ShaderNodeMath'); e3.operation = 'SUBTRACT'; e3.inputs[0].default_value = 1; L.new(e2.outputs[0], e3.inputs[1])
        lp = N.new('ShaderNodeLightPath'); e4 = N.new('ShaderNodeMath'); e4.operation = 'MULTIPLY'; L.new(e3.outputs[0], e4.inputs[0]); L.new(lp.outputs['Is Camera Ray'], e4.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*BRUMA, 1); em.inputs[1].default_value = 2.9; x = N.new('ShaderNodeMixShader'); L.new(e4.outputs[0], x.inputs[0]); L.new(sal, x.inputs[1]); L.new(em.outputs[0], x.inputs[2]); sal = x.outputs[0]
    L.new(sal, o.inputs[0]); mats[name] = m; return m

class Masa:
    """junta miles de piezas con color propio en una sola malla"""
    def __init__(s): s.V, s.F, s.C, s.S, s.T, s.n = [], [], [], [], [], 0
    def add(s, V, F, c, liso=False, tubo=False):
        s.S += [liso]*len(F); s.T += [tubo]*len(F); V = np.asarray(V, float); s.V.append(V*(1, -1, 1)); s.F += [tuple(i+s.n for i in f) for f in F]; c = hx(c) if isinstance(c, str) else np.asarray(c, float); s.C += [c]*len(F) if c.ndim == 1 else list(c); s.n += len(V)
    def caja(s, x, y, z, w, d, h, a, c, top=None):
        cs, sn = math.cos(a), math.sin(a); V = [(x+cs*i*w/2-sn*j*d/2, y+sn*i*w/2+cs*j*d/2, z+k*h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c = hx(c) if isinstance(c, str) else c; t = c if top is None else hx(top) if isinstance(top, str) else top; s.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], np.array([c, t, c, c, c, c]))
    def poli(s, P, c): s.add(P, [tuple(range(len(P)))], c)
    def sale(s, m, grupo='barrio', suave_=False, cuarto=0):
        if not s.V: return
        me = bpy.data.meshes.new('b'); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); me.update()
        if grupo == 'calle':   # se hornea: las caras tienen que mirar hacia afuera (o hacia la pista, si son planos sueltos)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); T = s.T if len(s.T) == len(s.F) else [False]*len(s.F)
            for f in bm.faces:
                if not T[f.index] and any(e.is_boundary for e in f.edges):   # los tubos ya miran hacia afuera
                    c = f.calc_center_median(); w = -FU(c.x, -c.y)[1]; hacia = Vector((0, 0, 1)) if abs(f.normal.z) > .5 else Vector((-NV[0], NV[1], 0))*(1 if w < 2.95 else -1)
                    if f.normal.dot(hacia) < 0: f.normal_flip()
            bm.to_mesh(me); bm.free(); me.update()
        ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); n = np.array([len(f) for f in s.F]); c = np.repeat(np.asarray(s.C), n, 0)
        if any(s.S):   # en los tubos el color pasa suave de una cara a otra
            vi = np.empty(len(c), np.int32); me.loops.foreach_get('vertex_index', vi); q = np.repeat(s.S, n); t = np.zeros((s.n, 4)); np.add.at(t, vi[q], np.column_stack([c[q], np.ones(q.sum())])); c[q] = (t[:, :3]/np.maximum(t[:, 3:], 1))[vi[q]]
        c = (c*.86+c.mean(1, keepdims=True)*.14)*.96; ca.data.foreach_set('color', np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
        me.materials.append(m); me.attributes.new('room', 'INT', 'FACE').data.foreach_set('value', [cuarto]*len(me.polygons)); me.uv_layers.new(name='uv0')
        if suave_ or any(s.S): me.polygons.foreach_set('use_smooth', [True]*len(me.polygons) if suave_ else s.S)
        o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); objs.setdefault(grupo, []).append(o); return o

def hojas(P, lado, colores, largo=1.0, vert=0, var=.22, mat=None, grupo='fino', ancho=.45):
    """nube de hojas: P centros (n,3) del plano; cada hoja es un rombo con su propio tono"""
    n = len(P); d = RN.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.cross(d, RN.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1)[:, None]
    if vert: e = np.column_stack([RN.normal(0, vert, n), RN.normal(0, vert, n), np.ones(n)]); e /= np.linalg.norm(e, axis=1)[:, None]; d = np.cross(e, d); d /= np.linalg.norm(d, axis=1)[:, None]
    t = np.cross(d, e) if not vert else d; k = (lado*RN.uniform(.6, 1.45, n))[:, None]; V = np.stack([P-e*k*largo, P+t*k*ancho, P+e*k*largo, P-t*k*ancho], 1).reshape(-1, 3)
    c = np.array([hx(q) for q in colores])[RN.integers(len(colores), size=n)]*np.exp(RN.normal(0, var, n))[:, None]; m = Masa(); m.V = [V*(1, -1, 1)]; m.F = [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)]; m.C = list(c); m.n = 4*n; m.sale(mat or mat_b('v_hoja', .05, 1.2, trans=.35), grupo)

SUELO = [lambda x, y: 0]   # altura del terreno; la pone barrio.py

# ---------- casas ----------
LADR = ['#9a7868', '#917062', '#a28373', '#89695a', '#97786a', '#8d7061']; PINT = ['#cfc8ba', '#c2b9aa', '#d6d1c6', '#cbb98c', '#c5ad99', '#bcc3bf', '#aebdc2', '#cfc3ae', '#cbb06a', '#bd9279', '#c2c8c9', '#aba599']
CONC, HUECO = '#a29a8f', '#262a2f'
def casa(M, V, x, y, w, d, pisos, a, frente=None, lado=None, z=None, techo=None, vent=None, fina=False, remate=None):
    """a = rumbo del frente (0 mira hacia el departamento). frente: color tarrajeado, o None si queda de ladrillo"""
    r = R_; z = SUELO[0](x, y)-1.2 if z is None else z-1.2; hp = 2.75; H = 1.2+hp*pisos; cu = hx(lado or r.choice(LADR))*r.uniform(.85, 1.12); fr = hx(frente)*r.uniform(.93, 1.05) if frente else None; con = hx(CONC)*r.uniform(.85, 1.1); c, s = math.cos(a), math.sin(a)
    loc = lambda u, v: (x+c*u-s*v, y+s*u+c*v); az = hx('#b7afa4')*r.uniform(.8, 1.05)
    M.caja(x, y, z, w, d, H, a, cu, az); f = -d/2
    if fr is not None: M.caja(*loc(0, f-.03), z, w+.02, .12, H+.55, a, fr)
    for k in range(pisos):   # losas y columnas a la vista
        zz = z+1.2+hp*(k+1)-.28
        if fr is None: M.caja(x, y, zz, w+.10, d+.10, .26, a, con)
        elif r.random() < .5: M.caja(*loc(0, f-.10), zz, w+.04, .30, .20, a, fr*.9)
    if fr is None:
        for i in (-1, 1): M.caja(*loc(i*(w/2-.14), f+.10), z, .30, .32, H, a, con)
    n = max(1, round(w/r.uniform(2.3, 3.1))); vo = vent or r.choice((1.2, 1.5, 1.8, 2.1)); marco = hx(r.choice(('#d8d5cd', '#3a3a3c', '#5a4a40', '#c9c4ba')))
    for k in range(pisos):
        z0 = z+1.2+hp*k; bal = k and r.random() < .13 and pisos > 1
        if bal: M.caja(*loc(0, f-.55), z0-.16, w*.8, 1.1, .16, a, con); M.caja(*loc(0, f-1.05), z0, w*.8, .06, .95, a, hx(r.choice(('#8f8a80', '#5d6f7a', '#a4553f'))))
        for i in range(n):
            u = -w/2+w*(i+.5)/n; ww = min(vo, w/n-.5); hh = 1.30; zb = z0+.95; q = (hx(HUECO) if r.random() < .6 else hx('#56707f'))*r.uniform(.7, 1.4)
            if not k and r.random() < .45: ww, hh, zb = r.choice(((1.0, 2.1), (2.2, 2.2), (2.4, 2.3)))+(z0+.02,); q = hx(r.choice(('#6e6a66', '#7d4a38', '#4c5f6c', '#8b8d8c', '#5a2f28', '#3d3a38')))
            elif r.random() < .07: continue
            e = .07; M.caja(*loc(u, f-.06), zb-e, ww+2*e, .16, hh+2*e, a, marco if fr is not None else con*.9); V.caja(*loc(u, f-.10), zb, ww, .12, hh, a, q)
            if fina or w/n > 2: M.caja(*loc(u, f-.17), zb, .05, .04, hh, a, marco); M.caja(*loc(u, f-.17), zb+hh*.62, ww, .04, .05, a, marco)
    for i in (-1, 1):   # medianeras: alguna ventana chica
        if r.random() < .5:
            for k in range(pisos):
                if r.random() < .5: V.caja(*loc(i*(w/2+.01), r.uniform(-.3, .3)*d), z+1.2+hp*k+1.2, .06, .9, .9, a, hx(HUECO))
    zt = z+H
    if remate: return zt
    if r.random() < .6:
        for u, v, ww, dd in ((0, f+.07, w, .14), (0, -f-.07, w, .14), (-w/2+.07, 0, .14, d), (w/2-.07, 0, .14, d)): M.caja(*loc(u, v), zt, ww, dd, r.choice((.5, .9)), a, cu)
    if r.random() < .55:
        for i in (-1, 1):
            for j in (-1, 1):
                q = loc(i*(w/2-.2), j*(d/2-.2)); hc = r.uniform(.7, 1.9); M.caja(*q, zt, .27, .27, hc, a, con)
                for e in (-.07, .07): M.caja(q[0]+e, q[1]+e, zt+hc, .025, .025, .7, a, hx('#6b4a3a'))
    if r.random() < .5: ww, dd = w*r.uniform(.3, .5), d*r.uniform(.35, .6); u, v = r.uniform(-.2, .2)*w, .15*d; M.caja(*loc(u, v), zt, ww, dd, 2.3, a, r.choice((cu, con)), az); V.caja(*loc(u, v-dd/2-.03), zt+.1, .8, .06, 1.9, a, hx(HUECO))
    if r.random() < .5:   # tanque de agua
        q = loc(r.uniform(-.3, .3)*w, r.uniform(-.1, .3)*d); cc = hx(r.choice(('#26282b', '#2a5f9a', '#c8c4bb', '#26282b'))); zz = zt+r.choice((.3, 1.6)); P = [(math.cos(t*GRAD*36)*.55, math.sin(t*GRAD*36)*.55) for t in range(10)]
        M.add([(q[0]+i, q[1]+j, zz+h) for h in (0, 1.1) for i, j in P]+[(q[0], q[1], zz+1.35)], [(i, (i+1) % 10, 10+(i+1) % 10, 10+i) for i in range(10)]+[(10+i, 10+(i+1) % 10, 20) for i in range(10)], cc); M.caja(*q, zt, .9, .9, zz-zt, a, con*.8)
    return zt

def techo2(M, x, y, w, d, z, a, h, c, vuelo=.4, muro=None):
    """techo a dos aguas con la cumbrera hacia el fondo"""
    cs, sn = math.cos(a), math.sin(a); L = lambda u, v, zz: (x+cs*u-sn*v, y+sn*u+cs*v, zz); W, D = w/2+vuelo, d/2+vuelo; t = .10; k = h*(W/(w/2)); zb = z+h-k
    for i in (-1, 1):
        P = [(i*W, -D, zb), (0, -D, z+h), (0, D, z+h), (i*W, D, zb)]; M.add([L(*p) for p in P]+[L(p[0], p[1], p[2]+t) for p in P], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], c)
    if muro is not None:
        for v in (-d/2, d/2): M.poli([L(-w/2, v, z), L(w/2, v, z), L(0, v, z+h)], muro)

# ---------- vegetacion y autos ----------
BULTO = Masa()   # volumen liso de cada copa: no se ve, solo le da su distancia al arbol para que se mueva entero al caminar
def bola(x, y, F, n=9):
    """solido de revolucion: F = [(altura, radio), ...]"""
    BULTO.add([(x+r*math.cos(j/n*6.283), y+r*math.sin(j/n*6.283), z) for z, r in F for j in range(n)], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(F)-1) for j in range(n)], '#808080')
def esfera(x, y, z, r, rz): bola(x, y, [(z+rz*math.sin(t), r*math.cos(t)+.001) for t in np.linspace(-1.57, 1.57, 7)])
def arbol(x, y, z, h, q, tipo='euca', dens=1.0, troncos=None):
    n = int(900*q*q*dens*(h/8)); n = max(n, 2600) if h < 5 else n; hc = .065 if h < 5 else None
    if tipo == 'pino':
        if h > 5: bola(x, y, [(z+h*t, q*r*.95) for t, r in ((.03, .5), (.12, 1), (.25, 1.05), (.45, .9), (.62, .58), (.85, .36), (1.02, .24))])
        k = int(h*13); tb = np.sort(RN.random(k))**.9; ab = RN.random(k)*6.283; lb = q*np.interp(tb, (0, .07, .22, .45, .62, 1), (.55, .92, 1.0, .82, .42, .03))*RN.uniform(.62, 1.12, k)   # ramas sueltas: ancho abajo y con punta, como los de aqui
        i = RN.choice(k, size=n, p=(lb+.15)/(lb+.15).sum()); s = RN.random(n)**.62; g = .10+.075*q*(1-tb[i])*(.4+s); P = np.column_stack([x+np.cos(ab[i])*lb[i]*s, y+np.sin(ab[i])*lb[i]*s, z+h*(.07+.93*tb[i])+lb[i]*(.30*s-.38*np.sin(s*2.2))])+RN.normal(size=(n, 3))*np.column_stack([g, g, g*.55]); hojas(P, .15, ('#2b3a2d', '#354636', '#405140', '#233026'), 1.4, var=.25)
    else:
        if tipo == 'euca' and h > 9:   # copa abierta, en varios penachos sobre ramas
            k = int(13+h*.5); cz = np.linspace(.30, .97, k)+RN.normal(0, .03, k); ca = np.arange(k)*2.4+RN.normal(0, .4, k); cr = q*np.interp(cz, (.28, .45, .7, .9, 1), (.45, .95, .85, .5, .12))*RN.uniform(.45, 1.05, k); rb = q*RN.uniform(.24, .46, k)*np.interp(cz, (.3, .6, 1), (.9, 1, .75)); B = np.column_stack([x+np.cos(ca)*cr, y+np.sin(ca)*cr, z+h*cz]); esfera(x, y, z+h*.64, q*1.12, h*.43); i = RN.choice(k, size=n, p=rb**2/(rb**2).sum()); e = RN.normal(size=(n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; P = B[i]+e*(RN.random(n)**.5*rb[i])[:, None]*(1, 1, .8); hojas(P, .12, ('#4c5a43', '#59674c', '#3f4c38', '#667255'), 1.5, var=.24)
            if troncos is not None: [tubo(troncos, [(x, y, z+h*max(.08, c-.30)), (x+(b[0]-x)*.5, y+(b[1]-y)*.5, z+h*(c-.10)), tuple(b)], [.05+h*.004, .04+h*.002, .03], '#8d8072', 6) for b, c in zip(B, cz)]; tubo(troncos, [(x, y, z-.5), (x+.1, y, z+h*.4), (x-.1, y+.1, z+h*.9)], [.10+h*.012, .07+h*.009, .04], '#978a7b', 9)
            return
        if h > 5: esfera(x, y, z+h*.60, q*.95, h*.42)
        k = 26 if h > 5 else 16; cz = RN.random(k)**.8; ca = RN.random(k)*6.283; cr = q*(.25+.7*np.sin(np.clip(cz*2.7+.25, 0, 3.1)))*RN.random(k)**.5; B = np.column_stack([x+np.cos(ca)*cr, y+np.sin(ca)*cr, z+h*(.22+.76*cz)]); i = RN.integers(k, size=n); P = B[i]+np.clip(RN.normal(size=(n, 3)), -1.7, 1.7)*np.array([.34, .34, .40])*q*(.62 if h > 5 else .8)
        hojas(P, hc or (.13 if tipo == 'euca' else .10), {'euca': ('#4c5a43', '#59674c', '#3f4c38', '#667255'), 'verde': ('#475c36', '#566b3d', '#3a4d2c'), 'retama': ('#58623f', '#696e47', '#7d7c50', '#485234')}[tipo], 1.5 if tipo == 'euca' else 1, var=.24)
    if troncos is not None and h > 5:
        c = '#a89a88' if tipo == 'euca' else '#5b4a3c'; troncos.caja(x, y, z-.5, .14+h*.018, .14+h*.018, h*.75, R_.random(), c)
PERF = {'auto': ([(-2.08, .34), (-2.12, .80), (-1.96, 1.00), (-1.58, 1.40), (-1.1, 1.48), (.25, 1.46), (.92, 1.02), (1.75, .90), (2.04, .72), (2.08, .34)], .86, .68, 1.0, [(-1.72, 1.05), (-1.42, 1.36), (-1.05, 1.41), (.22, 1.39), (.74, 1.04)], (4, 5, 6), (2, 3), (-1.28, 1.3), .32),
 'suv': ([(-2.1, .40), (-2.14, .95), (-2.06, 1.12), (-1.86, 1.68), (-1.5, 1.76), (.35, 1.73), (1.02, 1.18), (1.86, 1.06), (2.12, .85), (2.14, .40)], .90, .74, 1.15, [(-1.86, 1.20), (-1.66, 1.62), (.30, 1.62), (.82, 1.20)], (4, 5, 6), (2, 3), (-1.32, 1.36), .36),
 'van': ([(-2.66, .36), (-2.70, .95), (-2.62, 2.12), (-2.42, 2.30), (1.35, 2.30), (1.72, 2.16), (2.36, 1.30), (2.74, 1.06), (2.80, .36)], .98, .86, 1.3, [(-2.42, 1.34), (-2.42, 1.98), (1.42, 1.98), (1.95, 1.34)], (4, 5, 6), (1, 2), (-1.75, 1.85), .35)}
def auto(M, V, x, y, z, a, c, tipo='auto'):
    """auto con su perfil: techo mas angosto que la carroceria, parabrisas inclinados, lunas y llantas"""
    P, h0, h1, zc, lu, fr, tr, ej, rl = PERF[tipo]; cs, sn = math.cos(a), math.sin(a); L = lambda u, v, w: (x+cs*u-sn*v, y+sn*u+cs*v, z+w); c = hx(c); top = max(p[1] for p in P); hw = lambda w: h0 if w <= zc else h0+(h1-h0)*(w-zc)/(top-zc); n = len(P)
    for i in range(n): (u0, w0), (u1, w1) = P[i], P[(i+1) % n]; M.poli([L(u0, -hw(w0), w0), L(u1, -hw(w1), w1), L(u1, hw(w1), w1), L(u0, hw(w0), w0)], c*(1 if w0 > .5 else .5))
    for s in (-1, 1):
        bajo = [p for p in P if p[1] <= zc]; alto = [p for p in P if p[1] > zc]; k0, k1 = max(bajo, key=lambda p: (p[0] < 0, p[1])), max(bajo, key=lambda p: (p[0] > 0, p[1])); M.poli([L(u, s*h0, w) for u, w in bajo], c*.96); M.poli([L(u, s*hw(w), w) for u, w in [k0]+alto+[k1]], c*.96)
        V.poli([L(u, s*(hw(w)+.012), w) for u, w in lu], '#1d2328'); us = [p[0] for p in lu]
        for t in ((.42,) if tipo == 'auto' else (.36, .68)): u = min(us)+(max(us)-min(us))*t; za, zb = min(p[1] for p in lu), max(p[1] for p in lu); M.poli([L(u-.04, s*(hw(za)+.02), za), L(u+.04, s*(hw(za)+.02), za), L(u+.04, s*(hw(zb)+.02), zb), L(u-.04, s*(hw(zb)+.02), zb)], c*.9)
        for u in ej: tubo(M, [L(u, s*(h0-.16), rl), L(u, s*(h0+.015), rl)], [rl, rl], '#17181a', 14, var=0); tubo(M, [L(u, s*(h0-.1), rl), L(u, s*(h0+.025), rl)], [rl*.55]*2, '#8b8e90', 10, var=0)
        M.poli([L(P[-1][0]-.02+.03, s*(h0-.34), .66), L(P[-1][0]+.01, s*(h0-.08), .66), L(P[-1][0]-.02, s*(h0-.08), .80), L(P[-1][0]-.02, s*(h0-.34), .80)], '#dfe3e2'); M.poli([L(P[0][0]-.05, s*(h0-.30), .72), L(P[0][0]-.05, s*(h0-.06), .72), L(P[0][0]-.05, s*(h0-.06), .92), L(P[0][0]-.05, s*(h0-.30), .92)], '#9a2a24')
    for q, e in ((fr, 1), (tr, -1)):
        A, B_ = np.array(P[q[-2]]), np.array(P[q[-1]]); d = B_-A; A, B_ = A+d*.10, B_-d*.08; o = .015*e; V.poli([L(A[0]+o, -hw(A[1])*.90, A[1]+.012), L(B_[0]+o, -hw(B_[1])*.92, B_[1]+.012), L(B_[0]+o, hw(B_[1])*.92, B_[1]+.012), L(A[0]+o, hw(A[1])*.90, A[1]+.012)], '#1d2328')

def tubo(M, P, R, c, n=12, tapa=True, var=.10, franja=None):
    """tubo por una linea de puntos (x, y, z) con radio propio en cada uno: R = r o (r horizontal, r vertical)"""
    P = np.asarray(P, float); m = len(P); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; V = []; c = hx(c) if isinstance(c, str) else np.asarray(c)
    for p, t, r in zip(P, T, R):
        rh, rv = r if isinstance(r, tuple) else (r, r); up = np.array((0, 0, 1.)) if abs(t[2]) < .95 else np.array((1., 0, 0)); a = np.cross(t, up); a /= np.linalg.norm(a); b = np.cross(a, t); V += [p+a*math.cos(q)*rh+b*math.sin(q)*rv for q in np.arange(n)/n*2*math.pi]
    F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]; C = np.exp(RN.normal(0, var, len(F)))[:, None]*c
    if franja is not None: q = np.array([math.sin(i*1.9+.8*math.sin(j)) > .35 for i in range(m-1) for j in range(n)]); C[q] = C[q]*.4+hx(franja)*.6
    M.add(V, F, C, n > 6, True)
    if tapa: M.add(V[:n]+V[-n:], [tuple(range(n)), tuple(range(n, 2*n))], c)
def barra(M, A, B_, g, c, n=6): tubo(M, [A, B_], [g/2, g/2], c, n, var=0)
def cinta3(M, L, an, al, c, cerrada=False):
    """sardinel: franja de an x al que sigue una linea de puntos (x, y, z)"""
    c = hx(c) if isinstance(c, str) else c; L = [np.array(p, float) for p in L]; m = len(L); N = []
    for i in range(m):
        a, b = L[(i-1) % m] if cerrada or i else L[0], L[(i+1) % m] if cerrada or i < m-1 else L[-1]; d = (b-a)[:2]; d /= max(np.linalg.norm(d), 1e-9); N.append(np.array((d[1], -d[0], 0))*an/2)
    V = [q for p, q_ in zip(L, N) for q in (p-q_-(0, 0, .5), p-q_+(0, 0, al), p+q_+(0, 0, al), p+q_-(0, 0, .5))]; F = []; C = []
    for i in range(m if cerrada else m-1):
        j = (i+1) % m; k = R_.uniform(.9, 1.06)
        for e in range(3): F.append((i*4+e, j*4+e, j*4+e+1, i*4+e+1)); C.append(c*k*(1 if e == 1 else .85))
    M.add(V, F, np.array(C))
AZUL, AMAR, GRISB, TAPA_ = '#648cba', '#d8be74', '#8d9197', '#a8a49c'
def pano(M, A, B_, h, paso, alto=1.70, pie=-1.2, nb=.15, fino=1, muro=.20, gris=6):
    """un pano de reja, de A (abajo) a B (arriba). h = altura del muro en A; a la mitad el muro sube 'paso' con una rampa, y ahi la reja amarilla remata en diagonal y sigue la gris"""
    A, B_ = np.array(A, float), np.array(B_, float); d = B_-A; L = np.linalg.norm(d); d /= L; p = np.array((d[1], -d[0])); g = .032*fino; am, az, gr = hx(AMAR), hx(AZUL), hx(GRISB)
    S = [(0, h), (.37*L, h), (.51*L, h+paso), (L, h+paso)]; zt = h+alto; q = lambda s, z, w=0: (*(A+d*s+p*w), z)
    for (s0, z0), (s1, z1), c in zip(S, S[1:], (0, 1, 1)):
        for w, a, b, t in ((muro/2, 0, 0, az), (muro/2+.02, 1, .07, hx('#a9bccb') if c else az*1.05)):
            lo = (lambda s, z: z) if a else (lambda s, z: pie(*(A+d*s)) if callable(pie) else h+pie)     # pie: hasta donde baja el muro (o una funcion con la altura del suelo, para que no asome la parte enterrada)
            V = [q(s0, lo(s0, z0), -w), q(s1, lo(s1, z1), -w), q(s1, lo(s1, z1), w), q(s0, lo(s0, z0), w), q(s0, z0+b, -w), q(s1, z1+b, -w), q(s1, z1+b, w), q(s0, z0+b, w)]
            M.add(V, [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7), (3, 2, 1, 0)], t)
    def riel(a, b, g, c): barra(M, a, b, g*1.25, c, 4)
    hz = lambda s: float(np.interp(s, *zip(*S)))+.07; s0, z0 = .42*L, hz(.42*L)+.03; dg = lambda s: z0+(zt-.06-z0)*(s-s0)/(L-.06-s0)   # la diagonal
    riel(q(0, zt), q(L, zt), .05*fino, hx('#a89a72')); riel(q(0, h+.1), q(.38*L, h+.1), g, am); riel(q(s0, z0), q(L-.05, zt-.05), g*1.2, am); riel(q(0, h+.07), q(0, zt), g*1.3, hx('#8f8a78')); riel(q(L, h+paso+.07), q(L, zt), g*1.3, hx('#7d8187'))
    for i in range(1, int(L/nb)):
        s = i*L/int(L/nb); a = hz(s)+.03 if s <= s0 else dg(s)
        if zt-a > .06: M.caja(*(A+d*s), a, g*.8, g*.8, zt-a, math.atan2(d[1], d[0]), am*R_.uniform(.93, 1.05))
    for i in range(1, gris+1):   # reja gris: varillas echadas, casi paralelas a la rampa
        z1 = hz(L)+(zt-hz(L)-.10)*i/(gris+1); f = lambda s: z1-.30*(L-s); s_ = next((s for s in np.linspace(L, s0, 60) if dg(s) <= f(s)), s0)
        if L-s_ > .1: riel(q(s_, f(s_)), q(L, z1), g*.7, gr)
def pilar(M, x, y, z0, z1, a, l=.32): M.caja(x, y, z0, l, l, z1-z0, a, hx(AZUL)*.95); M.caja(x, y, z1, l+.05, l+.05, .06, a, hx(TAPA_)); M.caja(x, y, z0, l*.2, l+.012, z1-z0, a, hx(AZUL)*.75)
# Grupos: 'calle' (3D de verdad, se hornea), 'barrio' (va en la vista) y 'fino' (rejas, postes, hojas: van en la vista pero no cuentan para la distancia, que si no saldrian temblorosos)
def cable(M, A, B_, flecha=.6, g=.012, c='#26282a'):
    A, B_ = Vector(A), Vector(B_); n = 24; P = [A.lerp(B_, i/n)-Vector((0, 0, flecha*4*(i/n)*(1-i/n))) for i in range(n+1)]; tubo(M, [tuple(p) for p in P], [g]*(n+1), c, 5, var=0)
