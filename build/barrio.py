# Lo que se ve por las ventanas, segun las fotos y las vistas de la calle: explanada en bajada, casas de ladrillo, cerros,
# y al costado oeste el terreno con hierba, el muro con baranda celeste y las casas de techo a dos aguas.
# La ciudad no se exporta: se hornea en luz/vista.webp (calle), luz/oeste.webp y luz/fondo.webp. La calle cercana si es 3D (grupo 'calle').
from casco import *
C_CALLE, C_OESTE = (5.0, 6.8, 3.2), (-.75, 3.1, 4.4)   # desde donde se hornean las vistas (x, y, z del plano)
R_ = random.Random(23); RN = np.random.default_rng(23); GRAD = math.pi/180
PU = lambda u, w, z=0: (*FP(u, -w), z)                 # u a lo largo de la calle (hacia abajo), w hacia el frente
def CALZ(u): return -1.15-.102*(max(-40, min(60, u))-2)      # la calle baja hacia el este
def hx(c): return np.array(lin(c)[:3])
def suave(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)

# ---------- materiales ----------
BRUMA = (.50, .66, .92)
def mat_b(name, tono=.10, esc=.35, brillo=0, bruma=2600, fino=0, trans=0):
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
        lp = N.new('ShaderNodeLightPath'); e4 = N.new('ShaderNodeMath'); e4.operation = 'MULTIPLY'; L.new(e3.outputs[0], e4.inputs[0]); L.new(lp.outputs['Is Camera Ray'], e4.inputs[1]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*BRUMA, 1); em.inputs[1].default_value = 3.2; x = N.new('ShaderNodeMixShader'); L.new(e4.outputs[0], x.inputs[0]); L.new(sal, x.inputs[1]); L.new(em.outputs[0], x.inputs[2]); sal = x.outputs[0]
    L.new(sal, o.inputs[0]); mats[name] = m; return m

class Masa:
    """junta miles de piezas con color propio en una sola malla"""
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def add(s, V, F, c):
        V = np.asarray(V, float); s.V.append(V*(1, -1, 1)); s.F += [tuple(i+s.n for i in f) for f in F]; c = hx(c) if isinstance(c, str) else np.asarray(c, float); s.C += [c]*len(F) if c.ndim == 1 else list(c); s.n += len(V)
    def caja(s, x, y, z, w, d, h, a, c, top=None):
        cs, sn = math.cos(a), math.sin(a); V = [(x+cs*i*w/2-sn*j*d/2, y+sn*i*w/2+cs*j*d/2, z+k*h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        c = hx(c) if isinstance(c, str) else c; t = c if top is None else hx(top) if isinstance(top, str) else top; s.add(V, [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], np.array([c, t, c, c, c, c]))
    def poli(s, P, c): s.add(P, [tuple(range(len(P)))], c)
    def sale(s, m, grupo='barrio', suave_=False):
        if not s.V: return
        me = bpy.data.meshes.new('b'); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F); me.update()
        if grupo == 'calle':   # se hornea: las caras tienen que mirar hacia afuera (o hacia la pista, si son planos sueltos)
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces:
                if any(e.is_boundary for e in f.edges):
                    c = f.calc_center_median(); w = -FU(c.x, -c.y)[1]; hacia = Vector((0, 0, 1)) if abs(f.normal.z) > .5 else Vector((-NV[0], NV[1], 0))*(1 if w < 2.95 else -1)
                    if f.normal.dot(hacia) < 0: f.normal_flip()
            bm.to_mesh(me); bm.free(); me.update()
        ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); n = np.array([len(f) for f in s.F]); c = np.repeat(np.asarray(s.C), n, 0); ca.data.foreach_set('color', np.column_stack([c, np.ones(len(c))]).astype(np.float32).ravel())
        me.materials.append(m); me.attributes.new('room', 'INT', 'FACE').data.foreach_set('value', [0]*len(me.polygons)); me.uv_layers.new(name='uv0')
        if suave_: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
        o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); objs.setdefault(grupo, []).append(o); return o

def hojas(P, lado, colores, largo=1.0, vert=0, var=.22, mat=None, grupo='barrio', ancho=.45):
    """nube de hojas: P centros (n,3) del plano; cada hoja es un rombo con su propio tono"""
    n = len(P); d = RN.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.cross(d, RN.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1)[:, None]
    if vert: e = np.column_stack([RN.normal(0, vert, n), RN.normal(0, vert, n), np.ones(n)]); e /= np.linalg.norm(e, axis=1)[:, None]; d = np.cross(e, d); d /= np.linalg.norm(d, axis=1)[:, None]
    t = np.cross(d, e) if not vert else d; k = (lado*RN.uniform(.6, 1.45, n))[:, None]; V = np.stack([P-e*k*largo, P+t*k*ancho, P+e*k*largo, P-t*k*ancho], 1).reshape(-1, 3)
    c = np.array([hx(q) for q in colores])[RN.integers(len(colores), size=n)]*np.exp(RN.normal(0, var, n))[:, None]; m = Masa(); m.V = [V*(1, -1, 1)]; m.F = [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)]; m.C = list(c); m.n = 4*n; m.sale(mat or mat_b('v_hoja', .05, 1.2, trans=.35), grupo)

# ---------- terreno ----------
CRESTA = [(-100, 1.2), (-75, 1.6), (-60, 2.8), (-45, 3.8), (-32, 4.3), (-18, 4.0), (-12, 4.9), (-4, 4.3), (3, 4.6), (12, 4.0), (20, 3.4), (28, 4.6), (36, 7.0), (43, 8.0), (52, 7.4), (62, 6.2), (75, 5.2), (90, 5.0), (105, 8.2), (115, 6.4), (180, 5)]
def polar(x, y): dx, dy = x-C_CALLE[0], y-C_CALLE[1]; return math.degrees(math.atan2(-dx, dy)), math.hypot(dx, dy)
def deaz(az, r): a = az*GRAD; return C_CALLE[0]-math.sin(a)*r, C_CALLE[1]+math.cos(a)*r
def llano(w): return float(np.interp(w, (6.6, 7.6, 10, 18, 65, 120, 150), (-1.9, -2.6, -3.5, -4.2, -7.6, -12.6, -13.5)))
def altura(x, y):
    az, r = polar(x, y); u, v = FU(x, y); w = -v
    if w < 6.6: return CALZ(u)
    b = llano(w)+(CALZ(u)-CALZ(5))*suave(40, 8, w); h = 1.5+470*math.tan(GRAD*float(np.interp(az, *zip(*CRESTA)))); k = suave(215, 500, r)**.85
    if az > 18: k = suave(170, 470, r)
    return b*(1-k)+h*k+(noise.noise(Vector((x*.013, y*.013, 0)))*9+noise.noise(Vector((x*.04, y*.04, 3)))*2.5)*suave(210, 330, r)*(.3 if r > 440 else 1)+.12*noise.noise(Vector((x*.12, y*.12, 0)))

# ---------- casas ----------
LADR = ['#b58c78', '#ad8370', '#bd9480', '#a57b69', '#b88f7e', '#b0887a']; PINT = ['#d9cfbe', '#cfc4b2', '#e3ddd0', '#d8c08a', '#d9b9a0', '#c7d0cb', '#b9cbd2', '#dccdb4', '#e6c56a', '#d99d7c', '#cfd6d8', '#b7b1a6']
CONC, HUECO = '#aca59a', '#2b3036'
def casa(M, V, x, y, w, d, pisos, a, frente=None, lado=None, z=None, techo=None, vent=None, fina=False, remate=None):
    """a = rumbo del frente (0 mira hacia el departamento). frente: color tarrajeado, o None si queda de ladrillo"""
    r = R_; z = altura(x, y)-1.2 if z is None else z-1.2; hp = 2.75; H = 1.2+hp*pisos; cu = hx(lado or r.choice(LADR))*r.uniform(.85, 1.12); fr = hx(frente)*r.uniform(.93, 1.05) if frente else None; con = hx(CONC)*r.uniform(.85, 1.1); c, s = math.cos(a), math.sin(a)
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
def arbol(x, y, z, h, q, tipo='euca', dens=1.0, troncos=None):
    n = int(900*q*q*dens*(h/8)); n = max(n, 2600) if h < 5 else n; hc = .065 if h < 5 else None
    if tipo == 'pino':
        t = RN.random(n)**.8; a = RN.random(n)*6.283; rr = q*(1-t)*(.75+.35*np.sin(t*h*5))*np.sqrt(RN.random(n)*.8+.2); P = np.column_stack([x+np.cos(a)*rr, y+np.sin(a)*rr, z+h*.10+t*h*.92-rr*.22]); hojas(P, .16, ('#2f4530', '#3a5238', '#465c3c'), 1.3, var=.25)
    else:
        k = 26 if h > 5 else 16; cz = RN.random(k)**.8; ca = RN.random(k)*6.283; cr = q*(.25+.7*np.sin(np.clip(cz*2.7+.25, 0, 3.1)))*RN.random(k)**.5; B = np.column_stack([x+np.cos(ca)*cr, y+np.sin(ca)*cr, z+h*(.22+.76*cz)]); i = RN.integers(k, size=n); P = B[i]+RN.normal(size=(n, 3))*np.array([.34, .34, .40])*q*(.62 if h > 5 else .8)
        hojas(P, hc or (.13 if tipo == 'euca' else .10), {'euca': ('#6d7d5a', '#7f8d68', '#5a6b4a', '#8d9670'), 'verde': ('#55703a', '#6a8446', '#46602f'), 'retama': ('#5f6a42', '#74794c', '#8b8a58', '#4f5a38')}[tipo], 1.5 if tipo == 'euca' else 1, var=.24)
    if troncos is not None and h > 5:
        c = '#a89a88' if tipo == 'euca' else '#5b4a3c'; troncos.caja(x, y, z-.5, .14+h*.018, .14+h*.018, h*.75, R_.random(), c)
def auto(M, V, x, y, z, a, c, camioneta=False):
    cs, sn = math.cos(a), math.sin(a); L = lambda u, v: (x+cs*u-sn*v, y+sn*u+cs*v); c = hx(c); M.caja(*L(0, 0), z+.32, 4.1, 1.72, .52, a, c); h = .62 if camioneta else .54
    for i, W, zz, hh, m, q in ((0, (2.35, 1.45), z+.84, h, V, hx('#20262b')), (0, (1.7, 1.38), z+.84+h, .05, M, c)): M.caja(*L(-.1, 0), zz, *W, hh, a, q)
    for u in (-1.28, 1.3):
        for v in (-.80, .80): M.caja(*L(u, v), z, .62, .22, .62, a, hx('#17181a'))

# ---------- la calle de verdad, en 3D ----------
def calle(M, u0, u1, detalle=True):
    """vereda, pista, vereda del frente, muro azul con coronacion blanca, reja oxidada y poste"""
    q = lambda P, c: M.poli([(*PU(u, w)[:2], z) for u, w, z in P], c); st = 1.0; n = int(round((u1-u0)/st)); W = dict(v0=.05, v1=1.20, p1=4.70, s1=6.38, m1=6.58); r = random.Random(5); am = hx('#d3a23c'); ro = hx('#c3ab9f'); gr = hx('#bdb7ad')
    for i in range(n):
        a, b = u0+i*st, u0+(i+1)*st; za, zb = CALZ(a), CALZ(b); g = .012; e = .15
        for w0, w1, k in ((W['v0'], W['v1']-.16, 0), (W['p1']+.16, W['s1'], 1)):   # panos de vereda con su junta
            col_ = (ro if (i % 5) else gr)*r.uniform(.93, 1.05); q([(a, w0, za+e-.01), (b, w0, zb+e-.01), (b, w1, zb+e-.01), (a, w1, za+e-.01)], gr*.62); q([(a+g, w0+.02, za+e), (b-g, w0+.02, zb+e), (b-g, w1-.02, zb+e), (a+g, w1-.02, za+e)], col_)
        for w0, w1, wf in ((W['v1']-.16, W['v1'], W['v1']), (W['p1'], W['p1']+.16, W['p1'])):   # sardinel amarillo
            c = am*r.uniform(.90, 1.06); q([(a, w0, za+e+.004), (b, w0, zb+e+.004), (b, w1, zb+e+.004), (a, w1, za+e+.004)], c); q([(a, wf, za-.02), (b, wf, zb-.02), (b, wf, zb+e+.004), (a, wf, za+e+.004)], c*.9)
        c = hx('#a39d93')*r.uniform(.96, 1.04); q([(a, W['v1'], za), (b, W['v1'], zb), (b, W['p1'], zb), (a, W['p1'], za)], c)
        if i % 4 == 0: q([(a, W['v1'], za+.003), (a+.03, W['v1'], za+.003), (a+.03, W['p1'], za+.003), (a, W['p1'], za+.003)], c*.55)
    q([(u0, 2.95, CALZ(u0)+.003), (u1, 2.95, CALZ(u1)+.003), (u1, 2.98, CALZ(u1)+.003), (u0, 2.98, CALZ(u0)+.003)], hx('#6f6a62'))
    # muro del frente y reja, por tramos que bajan con la calle; la altura del riel esta medida desde la sala
    ox = [hx(c) for c in ('#7c4a35', '#8a5540', '#6d4030', '#93604a')]; bl, az = hx('#d9d3c8'), hx('#2f62b0'); P0 = 5.2; Lp = 4.4
    for k in range(math.floor((u0-P0)/Lp), math.ceil((u1-P0)/Lp)):
        a, b = max(u0, P0+k*Lp), min(u1, P0+(k+1)*Lp)
        if b-a < .5: continue
        zt = .25-.45*k; m = a+(b-a)*.42; m2 = m+.75; h0, h1 = zt-1.32, zt-1.72; S = [(a, h0), (m, h0), (m2, h1), (b, h1)]
        for (p, hp), (s, hs) in zip(S, S[1:]):
            for w0, w1, z0, z1, c in ((W['s1'], W['m1'], -9, 0, az), (W['s1']-.03, W['m1']+.03, 0, .15, bl)):
                lo = lambda u, h: CALZ(u)-1.6 if z0 == -9 else h+z0
                V = [PU(p, w0, lo(p, hp)), PU(s, w0, lo(s, hs)), PU(s, w1, lo(s, hs)), PU(p, w1, lo(p, hp)), PU(p, w0, hp+z1), PU(s, w0, hs+z1), PU(s, w1, hs+z1), PU(p, w1, hp+z1)]
                M.add(V, [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)], c)
        wf = (W['s1']+W['m1'])/2; ang_ = math.atan2(DV[1], DV[0]); hz = lambda u: float(np.interp(u, *zip(*S)))+.15
        x, y, _ = PU((a+b)/2, wf); M.caja(x, y, zt-.045, b-a-.06, .045, .045, ang_, ox[0])
        nb = int((b-a)/.15)
        for i in range(nb+1): u = a+.04+(b-a-.08)*i/nb; x, y, _ = PU(u, wf); t = .040 if i in (0, nb) else .026; M.caja(x, y, hz(u), t, t, zt-.03-hz(u), ang_, ox[r.randrange(4)]*r.uniform(.85, 1.15))
        p, s = PU(a+.05, wf, h0+.19), PU(m2, wf, h1+.19)   # riel de abajo, que sigue la coronacion
        for A, B_ in ((PU(a, wf, h0+.19), PU(m, wf, h0+.19)), (PU(m, wf, h0+.19), PU(m2, wf, h1+.19)), (PU(m2, wf, h1+.19), PU(b, wf, h1+.19)), (PU(m2, wf, h1+.2), PU(min(b, m2+1.5), wf, zt-.05))):
            v = Vector(B_)-Vector(A); n_ = Vector((NV[0], NV[1], 0))*.016; up = Vector((0, 0, .032)); A, B_ = Vector(A), Vector(B_); M.add([tuple(p) for p in (A-n_, B_-n_, B_+n_, A+n_, A-n_+up, B_-n_+up, B_+n_+up, A+n_+up)], [(0, 1, 5, 4), (2, 3, 7, 6), (4, 5, 6, 7), (3, 2, 1, 0)], ox[1])
        if k % 2: x, y, _ = PU(a, wf+.02); M.caja(x, y, CALZ(a)-.3, .24, .24, zt-CALZ(a)+.42, ang_, hx('#a9a59d'))
    if detalle:   # poste de concreto con la base azul (medido desde la sala y el Dormitorio 2)
        for z0, z1, r0, r1, c in ((CALZ(8)-.2, CALZ(8)+1.55, .172, .168, '#2f6fb4'), (CALZ(8)+1.55, 10.2, .168, .115, '#b9b3a8')):
            P = [(math.cos(t*math.pi/10), math.sin(t*math.pi/10)) for t in range(20)]; M.add([(6.93+i*q_, 10.9+j*q_, zz) for zz, q_ in ((z0, r0), (z1, r1)) for i, j in P], [(i, (i+1) % 20, 20+(i+1) % 20, 20+i) for i in range(20)], c)
        for z, l in ((9.6, 1.5), (8.7, 1.2)): x, y = 6.93, 10.9; M.caja(x, y, z, l, .10, .12, math.atan2(DV[1], DV[0])+math.pi/2, hx('#8f8a80'))

def cable(M, A, B_, flecha=.6, g=.012, c='#26282a'):
    A, B_ = Vector(A), Vector(B_); n = 16; P = [A.lerp(B_, i/n)-Vector((0, 0, flecha*4*(i/n)*(1-i/n))) for i in range(n+1)]
    for p, q in zip(P, P[1:]): M.add([tuple(p), tuple(q), tuple(q+Vector((0, 0, g*2))), tuple(p+Vector((0, 0, g*2)))], [(0, 1, 2, 3)], c)

def barrio():
    r = R_; M, V, T = Masa(), Masa(), Masa()
    # --- primera linea de edificios, al otro lado de la explanada (lugar y altura segun las fotos)
    amar, tar = '#e3bd4e', '#cbc2b4'; HW = []
    def frente(x, y, w, d, p, fr=None, **k): HW.append((x, y, max(w, d)*.62)); return casa(M, V, x, y, w, d, p, -polar(x, y)[0]*GRAD*-1, fr, **k)
    for x, y, w, d, p, f in ((-2, 133, 9, 9, 3, None), (3.5, 128, 6.5, 8, 3, amar), (10.5, 129, 7, 8, 3, '#e0a552'), (18, 128, 7, 9, 3, tar), (-20.5, 130, 8, 9, 4, None), (-30, 133, 9, 9, 3, '#d9b9a0'), (-40, 134, 9, 9, 2, tar), (42, 126, 9, 9, 3, None), (52, 122, 7, 8, 4, amar), (60, 126, 9, 9, 2, tar), (71, 122, 9, 9, 4, None), (82, 120, 9, 9, 3, '#e3ddd0')): frente(x, y, w, d, p, f)
    frente(-13.6, 121, 7.6, 10, 5, None, fina=True); frente(-6.4, 121, 7.2, 10, 5, '#c5c0b6', fina=True, vent=2.1)   # los dos de departamentos
    zt = frente(29, 122, 11, 10, 4, '#e6e3da', fina=True)   # blanco con franjas turquesa y paños rojos
    a = polar(29, 122)[0]*GRAD
    for k in range(4): u, v = 0, -5.18; M.caja(29+math.cos(a)*u-math.sin(a)*v, 122+math.sin(a)*u+math.cos(a)*v, zt-2.75*k-.5, 11.1, .2, .42, a, hx('#3aa7a2')); M.caja(29+math.cos(a)*4.4-math.sin(a)*v, 122+math.sin(a)*4.4+math.cos(a)*v, zt-2.75*k-2.4, 2.0, .3, 1.5, a, hx('#b34a3e'))
    P = [(math.cos(j*GRAD*22.5)*math.cos(i*GRAD*15)*2.7, math.sin(j*GRAD*22.5)*math.cos(i*GRAD*15)*2.7, math.sin(i*GRAD*15)*2.7) for i in range(0, 7) for j in range(16)]; M.add([(24.5+x, 131+y, zt+.6+z) for x, y, z in P], [(i*16+j, i*16+(j+1) % 16, (i+1)*16+(j+1) % 16, (i+1)*16+j) for i in range(6) for j in range(16)], '#2fa9a4')   # cupula turquesa
    def en(az, rr, w, d, p, fr=None, **k): x, y = deaz(az, rr); HW.append((x, y, max(w, d)*.62)); return casa(M, V, x, y, w, d, p, az*GRAD, fr, **k)
    # torre blanca y edificios altos
    x, y = deaz(36, 188); en(36, 188, 13, 13, 10, '#dcd8cf', lado='#d6d1c7', vent=1.5, remate=1); x, y = deaz(-46, 112); HW.append((x, y, 9)); a = -46*GRAD; z = altura(x, y); casa(M, V, x, y, 11, 11, 7, a, '#cbb9a8', remate=1); c, s = math.cos(a), math.sin(a)
    V.caja(x-c*2.6+s*5.7, y-s*2.6-c*5.7, z, 5.4, .5, 20.5, a, hx('#2f6fb8')); [M.caja(x-c*2.6+s*6.0, y-s*2.6-c*6.0, z+2.75*k, 5.5, .1, .14, a, hx('#1e3c5e')) for k in range(1, 8)]; [M.caja(x-c*(2.6+u)+s*6.0, y-s*(2.6+u)-c*6.0, z, .08, .1, 20.5, a, hx('#1e3c5e')) for u in (-2.7, -1.35, 0, 1.35, 2.7)]
    en(-69, 125, 24, 14, 6, '#e6e6e2', vent=2.4, fina=True, remate=1); en(-60, 250, 17, 15, 11, '#dfe2e4', vent=1.0, remate=1)
    for az, rr, w, d, p, f in ((-52, 70, 9, 9, 2, None), (-60, 78, 11, 10, 3, None), (-66, 62, 10, 10, 3, None), (-74, 66, 10, 10, 3, None), (-57, 96, 12, 10, 4, None), (-79, 90, 12, 12, 4, tar), (-50, 92, 10, 10, 3, '#e3ddd0'), (-40, 118, 10, 10, 5, None), (-35.5, 112, 9, 9, 4, '#d8c08a'), (-31, 122, 10, 10, 5, None), (-26, 118, 9, 9, 4, None), (-22, 126, 9, 9, 3, None)): en(az, rr, w, d, p, f)
    # casas bajas con techo a dos aguas, antes de la explanada
    for az, rr, w, d, p, f, t in ((-50, 45, 8, 9, 1, '#d9cdbb', '#a8564a'), (-43, 52, 8, 8, 1, '#cfc6b8', '#8e9196'), (-37, 60, 9, 8, 1, '#d8b9a6', '#a9604f'), (-45, 66, 8, 8, 2, '#c9c0b2', '#9a9da0'), (-31, 70, 8, 8, 1, '#dcd6ca', '#9a9da0'), (-38, 80, 9, 8, 1, '#d7cbb8', '#b0705c'), (-27, 84, 8, 8, 1, '#c8b7a4', '#a6a8aa'), (-32, 94, 9, 8, 2, '#d9cfbe', '#a8564a'), (-22, 98, 8, 8, 1, '#e3ddd0', '#8e9196')):
        x, y = deaz(az, rr); HW.append((x, y, w*.62)); z = casa(M, V, x, y, w, d, p, az*GRAD+r.uniform(-.2, .2), f, lado=f, remate=1); techo2(M, x, y, d, w, z-.1, az*GRAD+math.pi/2, 1.7, hx(t), .5, hx(f))
    # --- ladera poblada
    rr = 158
    while rr < 505:
        az = -92+r.random()*3
        while az < 32:
            w = r.uniform(6.5, 12); da = math.degrees(w/rr); k = suave(480, 300, rr); den = .90*k+.05; den *= suave(30, 14, az+(rr-160)*.03) if az > 0 else 1
            x, y = deaz(az+da/2, rr+r.uniform(-4, 4))
            if r.random() < den and all(math.hypot(x-a, y-b) > q+w*.5 for a, b, q in HW): casa(M, V, x, y, w*.97, r.uniform(7, 11), r.choice((1, 1, 2, 2, 2, 3, 3, 4) if rr > 200 else (2, 2, 3, 3, 4)), (az+da/2)*GRAD+r.uniform(-.25, .25), r.choice(PINT) if r.random() < .40 else None)
            az += da+r.choice((0, 0, .1, .8, 2.0))*(160/rr)
        rr += 12.5+rr*.012
    for az, rr in ((47, 175), (52, 182), (57, 176), (63, 168), (41, 205), (68, 160), (73, 150), (33, 200)): en(az, rr, r.uniform(9, 13), 10, r.choice((2, 2, 3)), r.choice([None, tar, '#e3ddd0']))
    # --- terreno (malla polar desde el departamento)
    G = Masa(); RR = np.concatenate([np.arange(5, 40, 1.2), np.arange(40, 135, 1.9), np.arange(135, 160, 4), np.arange(160, 560, 7), (600, 700, 900)]); AZ = np.arange(-104, 100.1, .8); seco, pasto, tie, cant = hx('#c4a77c'), hx('#84a04e'), hx('#c9b79c'), hx('#e0c5b4'); VV = []; CC = []
    for q in RR:
        for az in AZ:
            x, y = deaz(az, q); z = altura(x, y); VV.append((x, y, z-(.25 if -FU(x, y)[1] < 7 else 0))); w = -FU(x, y)[1]; n1 = noise.noise(Vector((x*.05, y*.05, 7))); n2 = noise.noise(Vector((x*.012, y*.012, 2))); c = tie*(1+.10*n1)
            if w < 9.5: c = seco*.9
            jar = max(math.exp(-(((x-cx)*math.cos(t)+(y-cy)*math.sin(t))/a_)**4-(((y-cy)*math.cos(t)-(x-cx)*math.sin(t))/b_)**4) for cx, cy, a_, b_, t in ((12, 82, 8.5, 17, -.1), (40, 80, 9, 16, .1), (1, 38, 9, 9, .3), (-9, 78, 9, 14, 0), (40, 32, 14, 7, -.35)))
            verde = min(1, .30*suave(.05, .5, n1)+jar*(.75+.5*n1+.35*noise.noise(Vector((x*.4, y*.4, 4))))) if 10 < w < 112 else 0; verde = max(0, verde); c = c*(1-.80*verde)+pasto*.80*verde
            if q > 190: c = seco*(1+.20*n1)*(1-.25*suave(0, .5, n2))+hx('#8a8a58')*.25*suave(0, .5, n2)
            if az > 26 and q > 260: k = suave(.12, .34, noise.noise(Vector((az*.09, q*.012, 5)))+.42*math.exp(-((az-45)/7)**2-((q-430)/90)**2)); c = c*(1-k)+cant*(1+.18*noise.noise(Vector((x*.09, q*.12, 1))))*k
            CC.append(np.clip(c, 0, 1))
    na = len(AZ); F = [(i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j) for i in range(len(RR)-1) for j in range(na-1)]; CC = np.array(CC); G.add(VV, F, np.array([CC[list(f)].mean(0) for f in F])); G.sale(mat_b('v_tierra', .10, .07, fino=1.1), suave_=True)
    K = Masa()   # pistas y losas sobre el terreno
    def cinta(L, an, c, dz=.10):
        for (x0, y0), (x1, y1) in zip(L, L[1:]):
            n = max(1, int(math.hypot(x1-x0, y1-y0)/3)); d = Vector((y1-y0, x0-x1)).normalized()*an/2
            for i in range(n): p, q = [(x0+(x1-x0)*t, y0+(y1-y0)*t) for t in (i/n, (i+1)/n)]; E_ = [(p[0]+d.x, p[1]+d.y), (q[0]+d.x, q[1]+d.y), (q[0]-d.x, q[1]-d.y), (p[0]-d.x, p[1]-d.y)]; K.poli([(*e, altura(*e)+dz) for e in E_], hx(c)*r.uniform(.97, 1.03))
    cinta([(-130, 112), (-40, 113), (40, 108), (130, 90)], 9, '#968f87'); cinta([(110, 30), (74, 38), (52, 45), (36, 53), (27, 63), (23, 75), (24, 90), (28, 109)], 6.4, '#8c867f'); cinta([(-32, 46), (-14, 47), (2, 51), (14, 57), (24, 68)], 1.6, '#cfc7b9'); cinta([(-2, 24), (6, 34), (8, 43), (3, 51)], 1.4, '#cfc7b9')
    K.sale(mat_b('v_tierra', .10, .07, fino=1.1))
    # --- cosas de la explanada: caseta verde, juegos, cerco blanco, autos
    def ang(x, y): return polar(x, y)[0]*GRAD
    x, y, _ = PU(-1.2, 11.6); z = altura(x, y); a = .10
    for i in range(6): M.caja(x, y, z+.42*i, 5.4, 3.0, .41, a, hx(r.choice(('#3f7d62', '#4c8a6c', '#39705a')))*r.uniform(.8, 1.2))
    for i in range(22): u = -2.9+5.8*(i+.5)/22; M.caja(x+math.cos(a)*u, y+math.sin(a)*u, z+2.55+.03*(i % 2), .25, 3.7, .05, a, hx('#b9bcbf')*r.uniform(.72, 1.1))
    for u0, v0, h, c in ((-13, 27, 2.6, '#e8c23a'), (-16.5, 30, 2.2, '#d9512f'), (-11, 32, 2.8, '#3f7fc4')):
        x, y = u0, v0; z = altura(x, y); [M.caja(x+i, y+j, z, .09, .09, h, 0, hx('#3f7fc4')) for i in (-.8, .8) for j in (-.8, .8)]; M.caja(x, y, z+1.1, 1.7, 1.7, .08, 0, hx('#c9853a')); techo2(M, x, y, 1.6, 1.6, z+h, .3, .8, hx(c), .2); S_ = [(x+1+i*.35, y-.3, z+1.15*(1-i/7)+.02) for i in range(8)]
        for p, q in zip(S_, S_[1:]): M.add([p, q, (q[0], q[1]+.6, q[2]), (p[0], p[1]+.6, p[2])], [(0, 1, 2, 3)], hx('#6fb07a'))
    for i in range(-46, 40):   # cerco bajo de listones y muretes de colores
        x, y, _ = PU(i*.62+2, 18+.9*math.sin(i*.11)); z = altura(x, y)
        for e in (-.2, 0, .2): M.caja(x+e, y, z, .055, .05, 1.05, .1, hx('#e2e2dc') if i % 9 else hx('#7fae8a'))
        for h in (.3, .8): M.caja(x, y, z+h, .64, .04, .05, .15, hx('#e2e2dc'))
        if i % 11 in (0, 1, 2): M.caja(x, y+.5, z, .62, .2, .5, .15, hx(('#c2503f', '#e2ddd2', '#5f9a6a')[(i//11) % 3]))
    CA = ['#d8d9da', '#b9bcc0', '#2c3a55', '#8f1f22', '#e6e6e4', '#3a3d40', '#6d7f8c', '#c9c4b8', '#1f2023', '#4a6a8f']
    for i in range(16): az = 40+i*1.55; x, y = deaz(az+r.uniform(-.3, .3), 78+r.uniform(-1, 1)+(i % 2)*7); auto(M, V, x, y, altura(x, y)+.05, az*GRAD+math.pi/2+r.uniform(-.1, .1), r.choice(CA), r.random() < .3)
    for x, y in ((-22, 110.5), (-5, 114.5), (12, 108), (24, 112), (45, 106), (17.5, 70), (24, 92), (60, 103), (39, 50)): auto(M, V, x, y, altura(x, y)+.12, r.choice((0, math.pi))-.05 if y > 100 else 1.35, r.choice(CA), r.random() < .3)
    # --- arboles
    arbol(*deaz(-56.5, 44), altura(*deaz(-56.5, 44)), 12.5, 2.6, 'euca', 1.6, M); arbol(*deaz(-62, 47), altura(*deaz(-62, 47)), 10.5, 2.0, 'euca', 1.3, M); arbol(*deaz(-42.5, 58), altura(*deaz(-42.5, 58)), 11.5, 3.0, 'pino', 1.6, M); arbol(*deaz(42, 100), altura(*deaz(42, 100)), 9, 2.8, 'verde', 1.2, M); arbol(*deaz(30, 104), altura(*deaz(30, 104)), 6, 2.3, 'verde', 1, M)
    for i in range(46):
        az, q = r.uniform(-60, 45), r.uniform(30, 112); x, y = deaz(az, q); u, v = FU(x, y)
        if all(math.hypot(x-a, y-b) > c+1 for a, b, c in HW) and -v > 21: arbol(x, y, altura(x, y), r.uniform(1.4, 3.6), r.uniform(.7, 1.4), r.choice(('verde', 'retama', 'euca')), .8)
    for i in range(330):   # entre las casas de la ladera
        az, q = r.uniform(-85, 66), r.uniform(150, 480); x, y = deaz(az, q)
        if az > 22 and r.random() < .6: continue
        h = r.uniform(2.5, 7.5); n = 170; t = RN.random(n); a = RN.random(n)*6.283; k = h*.32*np.sin(np.clip(t*2.8+.3, 0, 3.1))*RN.random(n)**.4; hojas(np.column_stack([x+np.cos(a)*k, y+np.sin(a)*k, altura(x, y)+t*h]), .55, ('#5c6b44', '#6d7850', '#4d5c3c'), var=.25)
    def hier(n, f, lado, cs, v=.35): P = np.array([f() for _ in range(n)]); hojas(P, lado, cs, 1.0, v, .22, ancho=.075)
    def ribera(): u, w = r.uniform(-16, 26), r.uniform(6.8, 13); x, y, _ = PU(u, w); return x, y, altura(x, y)+.05
    hier(60000, ribera, .17, ('#d9c08c', '#cdb27c', '#c0a56c', '#a9a468'))
    # --- postes y cables de la calle
    x0 = PU(-20.5, 5.2, CALZ(-20.5)); M.caja(*x0, .2, .2, 9.4, 0, hx('#b9b3a8')); M.caja(*x0, .22, .22, 1.6, 0, hx('#2f6fb4'))
    for az, q in ((-14, 104), (4, 100), (22, 98), (-33, 58), (52, 74)): x, y = deaz(az, q); M.caja(x, y, altura(x, y), .22, .22, 9, 0, hx('#b0aaa0'))
    oeste(M, V, T, hier); M.sale(mat_b('v_masa', .09, .45, fino=3.5)); V.sale(mat_b('v_vidrio', .05, .5, brillo=.30))
    N = Masa(); calle(N, -4, 30); N.sale(mat_b('v_calle', .13, .9, bruma=0, fino=9), 'calle'); N = Masa(); calle(N, -62, -4, False); calle(N, 30, 62, False); N.sale(mat_b('v_calle', .13, .9, bruma=0, fino=9), 'calle_o')

def suelo_o(x, y):
    """terreno del costado: sube desde la vereda hacia el muro del fondo y hacia el oeste"""
    u, v = FU(x, y); return CALZ(u)+.10+max(0, v+.05)*.225+.10*noise.noise(Vector((x*.5, y*.5, 3)))
def oeste(M, V, T, hier):
    """costado oeste, desde las dos ventanas laterales del Dormitorio 1"""
    r = R_; G = Masa(); X = np.arange(-24, .01, .4); Y = np.arange(-6.2, 9, .4); VV = []; CC = []; gr = lambda u, v: v > -.2
    for x in X:
        for y in Y: VV.append((x, y, suelo_o(x, y))); n1 = noise.noise(Vector((x*.4, y*.4, 1))); k = suave(-.1, .35, n1+(.45 if x > -3.5 else 0)); CC.append(hx('#c2a273')*(1-k*.6)+hx('#8a9553')*k*.6)
    ny = len(Y); F = [(i*ny+j, i*ny+j+1, (i+1)*ny+j+1, (i+1)*ny+j) for i in range(len(X)-1) for j in range(ny-1) if FU(X[i], Y[j])[1] > -.1]; CC = np.array(CC); G.add(VV, F, np.array([CC[list(f)].mean(0) for f in F])); G.sale(mat_b('v_tierra2', .14, .8, bruma=0, fino=6), suave_=True)
    def lote():
        while 1:
            x, y = r.uniform(-22, -.15), r.uniform(-5.2, 8.6)
            if FU(x, y)[1] > .1: return x, y, suelo_o(x, y)+.04
    hier(120000, lote, .13, ('#dcc594', '#d0b680', '#c2a56e', '#e2cfa2', '#b5ab72')); hier(42000, lote, .12, ('#8fa45c', '#7d9550', '#a3b26c'))
    for i in range(46):   # matas altas, como las que crecen junto a la pared
        x, y, z = lote()
        if i < 16: x, y = r.uniform(-3.4, -.5), r.uniform(-3, 4.4); z = suelo_o(x, y)
        h = r.uniform(.5, 1.7) if i < 30 else r.uniform(.3, .8); n = int(700*h); t = RN.random(n); a = RN.random(n)*6.283; k = (.10+.30*(1-t))*RN.random(n)**.5*(1+h*.3); c = ('#6f8a4c', '#87a05e', '#5b7540', '#a3b07a') if r.random() < .62 else ('#a58a58', '#8f7a50', '#b79c66')
        hojas(np.column_stack([x+np.cos(a)*k, y+np.sin(a)*k, z+t*h]), .045, c, 1.1, var=.25)
    # muro de contencion con baranda celeste; detras, la vereda de arriba
    P0, P1 = Vector((.4, -5.6)), Vector((-21.5, -7.0)); zt = 4.35; d = P1-P0; Lm = d.length; a = math.atan2(d.y, d.x); con = hx('#b3a89b'); cel = hx('#6fb2d6')
    for i in range(14): p = P0+d*((i+.5)/14); M.caja(p.x, p.y, -2, Lm/14+.01, .28, zt+2+.045*i, a, con*r.uniform(.94, 1.05)); M.caja(p.x, p.y, zt+.045*i, Lm/14+.01, .36, .10, a, hx('#c9c0b3'))
    for i in range(12): p = P0+d*(i/11); M.caja(p.x, p.y, zt+.05*i, .055, .055, 1.05, a, cel)
    for h in (.52, 1.02): A, B_ = (P0.x, P0.y, zt+h), (P1.x, P1.y, zt+h+.56); M.add([A, B_, (B_[0], B_[1], B_[2]+.05), (A[0], A[1], A[2]+.05), (A[0], A[1]-.05, A[2]+.05), (B_[0], B_[1]-.05, B_[2]+.05)], [(0, 1, 2, 3), (3, 2, 5, 4)], cel)
    M.poli([(2, -5.8, zt-.05), (-23, -7.2, zt+.55), (-23, -12.5, zt+.6), (2, -11.2, zt)], hx('#bdb3a5'))
    # casas de techo a dos aguas con mirador de madera oscura y cochera
    for i, (x, w, puerta) in enumerate(((-3.2, 6.4, '#3a3a3e'), (-9.9, 6.6, '#7e2f2a'), (-16.7, 6.6, '#3a3a3e'), (-23.5, 6.6, '#5a4638'))):
        y = -14.8-.28*i; z = zt+.08*i; b = hx(('#cbb9a4', '#c6b39e', '#cfc0ae', '#bfae9b')[i]); M.caja(x, y, z-1, w, 7, 6.1, .06, b); M.caja(x+.35, y-0+3.9, z+2.55, w*.62, 1.1, 2.6, .06, b*1.03); techo2(M, x+.35, y+1.6, w*.66, 5.6, z+5.1, .06, 1.5, hx('#a9705a'), .35, b); M.caja(x, y, z+5.1, w+.3, 7.3, .14, .06, hx('#a88d7c'))
        V.caja(x+.35, y+4.50, z+2.95, w*.44, .06, 1.75, .06, hx('#3a2a26')); V.poli([(x+.35-w*.20, y+4.44, z+4.95), (x+.35+w*.20, y+4.44, z+4.95), (x+.35, y+4.44, z+6.1)], hx('#3a2a26')); [M.caja(x+.35+u*w*.147, y+4.54, z+2.95, .05, .05, 1.75, .06, hx('#5a3f34')) for u in (-1, 0, 1)]
        M.caja(x-w*.18, y+3.54, z, w*.40, .08, 2.25, .06, hx(puerta)); [M.caja(x-w*.18, y+3.60, z+.45*k, w*.40, .02, .03, .06, hx(puerta)*.6) for k in range(1, 5)]; M.caja(x+w*.22, y+3.54, z, .95, .08, 2.1, .06, hx('#4a352c')); V.caja(x+w*.40, y+3.54, z+1.0, .8, .06, 1.0, .06, hx('#46525c'))
    # arbusto grande sobre el muro (se ve por la ventana del fondo) y arboles detras
    for x, y, h, q, t in ((-6.2, -7.9, 4.3, 2.0, 'retama'), (-9.0, -8.3, 3.6, 1.7, 'retama')): arbol(x, y, zt, h, q, t, 7, M)
    C_ = np.clip(RN.normal(size=(2200, 3)), -1.6, 1.6)*(1.25, .75, .85)+(-7.3, -7.7, zt+2.4); hojas(C_, .055, ('#d9b84a', '#c9a640'), var=.15)
    for x, y, h, q, t in ((-20, 12.6, 13, 3.0, 'pino'), (-24, 15.5, 12, 2.6, 'pino'), (-40, -19, 11, 2.6, 'euca'), (-47, -14, 9, 2.4, 'euca'), (-30, -22, 12, 2.6, 'euca'), (-12, -23, 12, 2.8, 'euca'), (-55, 3, 8, 2.2, 'verde')): arbol(x, y, altura_o(x, y), h, q, t, 1.7, M)
    # escalones y baranda de la esquina, cerco blanco del frente que sube con la calle
    for i in range(7): x, y, _ = PU(-22.8-.34*i, -.2); M.caja(x, y, CALZ(-22.8)-.2, .36, 2.6, .35+.16*i, math.atan2(DV[1], DV[0]), hx('#c4b0a2'))
    for i in range(60): u = -34+i*.5; x, y, _ = PU(u, 6.75); z = CALZ(u); M.caja(x, y, z+.9+.12*(i % 8 > 3), .5, .06, .05, math.atan2(DV[1], DV[0]), hx('#d8d3c6')); M.caja(x, y, z+.2, .05, .05, 2.1, 0, hx('#c9a58c') if i % 3 else hx('#d8d3c6'))
    # ladera del oeste
    for i in range(70):   # matas en el talud, para que no quede pelado
        u, v = r.uniform(-75, -26), r.uniform(1.5, 16); x, y, _ = PU(u, -v)
        if y > -4.5 or x < -26: arbol(x, y, altura_o(x, y)-.1, r.uniform(.8, 2.6), r.uniform(.5, 1.2), r.choice(('retama', 'verde', 'retama')), .8)
    def talud(): x, y, _ = PU(r.uniform(-80, -25), -r.uniform(.6, 18)); return x, y, altura_o(x, y)+.08
    hier(22000, talud, .30, ('#d0b680', '#c2a56e', '#dcc594', '#a9a468'))
    HO = Masa(); XX = np.concatenate([np.arange(-420, -160, 12), np.arange(-160, -60, 3), np.arange(-60, -21.9, 1.5)]); YY = np.concatenate([np.arange(-190, -40, 6), np.arange(-40, 14, 1.4), np.arange(14, 72, 4)]); VV = [(x, y, altura_o(x, y)) for x in XX for y in YY]; n = len(YY); F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(XX)-1) for j in range(n-1)]
    k = len(VV); m_ = (len(XX)-1)*n; VV += [(XX[-1]+max(0, YY[j]-6)*.35, YY[j], altura(XX[-1]+max(0, YY[j]-6)*.35, YY[j])-1.2) for j in range(n)]; F += [(m_+j, m_+j+1, k+j+1, k+j) for j in range(n-1)]   # talud hacia la explanada
    HO.add(VV, F, np.array([hx('#b49a70')*(1+.25*noise.noise(Vector((VV[f[0]][0]*.03, VV[f[0]][1]*.03, 0)))) for f in F])); HO.sale(mat_b('v_tierra', .10, .07, fino=1.1), suave_=True)
    x = -44
    while x > -300:
        y = -110+r.uniform(0, 6)
        while y < 26:
            w = r.uniform(7, 12); den = suave(-300, -90, x)*.86
            vv = abs(FU(x, y+w/2)[1]+3); q = r.choice((1, 2, 2, 3, 3, 4)); q = min(q, 2) if vv < 24 else q
            if r.random() < den and not vv < (7+w/2 if x > -200 else 0): casa(M, V, x+r.uniform(-3, 3), y+w/2, w*.96, r.uniform(7, 10), q, math.pi/2+r.uniform(-.2, .2), r.choice(PINT) if r.random() < .38 else None, z=altura_o(x+4, y+w/2))
            y += w+r.choice((0, .2, 1.5, 5))
        x -= 15
    q = PU(-395, 3.5); z = altura_o(q[0], q[1]); M.caja(q[0], q[1], z-1, 5, 5, 4.5, 0, hx('#e8e6e0')); M.caja(q[0], q[1], z+3.5, 1.5, 1.7, 8, 0, hx('#f2f1ec')); M.caja(q[0], q[1], z+8.6, 1.3, 7, 1.1, 0, hx('#f2f1ec'))   # monumento blanco en la cumbre
    for i in range(150):
        x, y = r.uniform(-360, -40), r.uniform(-120, 24); h = r.uniform(4, 10); n = 260; t = RN.random(n); a = RN.random(n)*6.283; k = h*.26*np.sin(np.clip(t*2.8+.3, 0, 3.1))*RN.random(n)**.4; hojas(np.column_stack([x+np.cos(a)*k, y+np.sin(a)*k, altura_o(x, y)+t*h]), .42, ('#55663f', '#66734a', '#475637'), var=.25)
def altura_o(x, y):
    """ladera del oeste"""
    u, v = FU(x, y); b = CALZ(max(u, -40))+max(0, min(v, 9))*.30+max(0, v-9)*.10; k = suave(-26, -330, x)*suave(75, 15, y); az = math.degrees(math.atan2(-x, y-3)); el = float(np.interp(az, (40, 70, 90, 103, 112, 130, 180), (4, 4.6, 6.5, 9, 8, 6.5, 6))); z = b*(1-k)+(4.4+400*math.tan(el*GRAD))*k+3*noise.noise(Vector((x*.02, y*.02, 9)))*suave(-40, -90, x)-(.22 if -7 < v < 0 else 0); k = suave(15, 7.5, abs(v+3))*suave(-150, -80, x); z = z*(1-k)+(CALZ(u)-.25)*k; s = suave(9, 62, y); return z*(1-s)+(altura(x, y)-.3)*s

# ---------- cielo despejado y sol alto para la vista ----------
def cielo_vista(sc):
    w = bpy.data.worlds.new('vista'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs[2], cr.inputs[0]); bg.inputs[1].default_value = 3.6
    e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.62, .76, .93, 1); e[1].position = 1; e[1].color = (.09, .24, .62, 1)
    for p, c in ((.10, (.42, .62, .90, 1)), (.28, (.22, .44, .80, 1)), (.55, (.13, .32, .72, 1))): k = e.new(p); k.color = c
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.2); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.3; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .56; L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs[0])
    nr = N.new('ShaderNodeMapRange'); nr.inputs[1].default_value = .52; nr.inputs[2].default_value = .74; nr.inputs[3].default_value = 0; nr.inputs[4].default_value = .85; L.new(nz.outputs[0], nr.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(nr.outputs[0], mx.inputs[0]); L.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.93, .95, .98, 1); L.new(mx.outputs[2], bg.inputs[0]); L.new(bg.outputs[0], o.inputs[0])
    s = bpy.data.objects['sol']; s.data.energy = 9.5; s.data.angle = .02; s.data.color = (1, .95, .86); s.rotation_euler = Vector((-.34, -.62, -.95)).to_track_quat('-Z', 'Y').to_euler()
