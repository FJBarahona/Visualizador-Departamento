# El parque de enfrente y la avenida: piso pintado visto desde arriba (mapa), sardineles, animales, juegos, pileta y pabellon. Medidas tomadas de las fotos.
from piezas import *
from PIL import Image, ImageDraw
X0, X1, Y0, Y1, PX = -80, 50, 5, 120, .04      # rectangulo del plano que cubre el mapa, y metros por pixel
SN = lambda x, y: (-.925*x+.379*y, .379*x+.925*y); AV = lambda s, n: (-.925*s+.379*n, .379*s+.925*n)
CAM_N = [(-20.2, 21.3), (-19.1, 21.95), (-12, 21.75), (-5.8, 21.4), (2.7, 20.9), (9.9, 20.5)]        # camino recto: borde de aca
CAM_L = [(10.3, 23.9), (3.1, 24.4), (3.6, 28.0), (.7, 28.4), (.4, 24.55), (-5, 24.8), (-14.5, 25.2)]     # borde de alla, con el entrante
CUR_E = [(-14.5, 25.2), (-15, 27.6), (-16.4, 30), (-18, 32.2), (-20.1, 34.1), (-22.1, 35.1), (-23.9, 35.6), (-26.1, 36.0), (-28.9, 36.4), (-31.6, 36.5)]
ISLA = [(-17.9, 25.15), (-16.9, 26.2), (-18.1, 28.2), (-20.6, 31), (-23.5, 33.3), (-26.3, 34.5), (-29.2, 35.0), (-31.0, 34.3), (-31.2, 32.6)]
IZQ_E = [(-12.8, 32.7), (-14.6, 35.4), (-17.2, 37.8), (-20, 39.6), (-23.1, 40.8), (-26.8, 41.3), (-27.3, 38.9), (-23.7, 37.9), (-21.6, 37.0), (-22.1, 35.1)]; TRI = [(-20.1, 34.1), (-18, 32.2), (-16.4, 32.4), (-17, 34.2), (-19, 35.7)]
CESP1 = CAM_L+CUR_E[1:4]+[(-15.9, 32.4), (-12.8, 32.7), (-11.5, 33.6), (-10.6, 37.2), (11.2, 28.3)]; CESP2 = [(-38, 44), (-34.1, 34.3), (-36.8, 32.4), (-43, 29.2), (-51, 28.5), (-55.5, 28.9), (-56, 53), (-40, 46.6)]
CEN, R_PI, R_BA, R_RO = (-26.8, 22.6), 3.9, 6.3, 7.9      # pileta: centro, radio del agua, de la banca y del piso rojo

def mapa(arco):
    H, W = int((Y1-Y0)/PX), int((X1-X0)/PX); im = Image.new('RGB', (W, H)); D = ImageDraw.Draw(im); p = lambda L: [((x-X0)/PX, (y-Y0)/PX) for x, y in L]; rn = np.random.default_rng(7)
    def ruido(e, n=4, sem=0):
        a = np.zeros((H, W), np.float32); r = np.random.default_rng(sem)
        for i in range(n): k = max(2, int(e/PX/2**i)); q = r.random((H//k+3, W//k+3)).astype(np.float32); a += np.asarray(Image.fromarray(q).resize((W+2*k, H+2*k), 3))[k:k+H, k:k+W]/2**i
        return a/sum(.5**i for i in range(n))-.5
    cod = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5)); XX, YY = np.meshgrid(X0+(np.arange(W)+.5)*PX, Y0+(np.arange(H)+.5)*PX); S, N = SN(XX, YY); n1, n2, n3 = ruido(6), ruido(1.2, 5, 1), ruido(22, 3, 2)
    T = lambda c: np.array(cod(c), np.float32); A = np.zeros((H, W, 3), np.float32)
    def poli(L): m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(p(L), fill=255); return np.asarray(m) > 0
    def pon(m, c, v=.06, g=n2): A[m] = (c if isinstance(c, np.ndarray) and c.ndim == 3 else np.broadcast_to(T(c) if isinstance(c, str) else c, A.shape))[m]*(1+v*2*g[m])[:, None]
    def losas(m, c, l, a, v=.07, org=(0, 0), an=None):   # losas de concreto con juntas y tono propio
        s, n = (S, N) if an is None else (XX, YY); i, j = np.floor((s-org[0])/l).astype(int), np.floor((n-org[1])/a).astype(int); t = rn.normal(0, v*.5, (400, 400))[i % 400, j % 400]; b = (np.abs((s-org[0])/l-np.round((s-org[0])/l))*l < .035) | (np.abs((n-org[1])/a-np.round((n-org[1])/a))*a < .035)
        q = T(c)[None, None]*(1+t+.16*n1+.22*n2)[..., None]; q[b] *= .62; A[m] = q[m]
    # tierra y pasto
    t = np.clip((n1+n3*.6+n2*.5)*4.5+.15-(XX+4)*.055, 0, 1); t = np.where(YY > 60, np.clip(n1*4-.3, 0, 1)*.6, t); f1 = rn.normal(0, 1, (H//2+1, W//2+1)).repeat(2, 0).repeat(2, 1)[:H, :W]*.10; suelo = T('#58493d')*(1+.55*n2+f1)[..., None]; pasto = T('#5f6838')*(1+.7*n2+f1)[..., None]; A[:] = suelo*(1-t[..., None])+pasto*t[..., None]
    g = np.clip(1.6-np.hypot((XX-5)/6.5, (YY-17.4)/2.6)*1.5+n1*2, 0, 1)[..., None]; A[:] = A*(1-g)+(T('#6e6861')*(1+.8*n2+2.6*f1)[..., None])*g   # ripio
    lado = N < 30.5; pq = lado & (YY > 21) & (XX < 11.5) & (XX > -58); pon(pq, '#62663a', .30); m = pq & (n1+n3 > .14); pon(m, '#776a4a', .3)
    # adoquines en espina de pescado, con manchas rosadas y borde
    a = np.radians(-4); I, J = np.floor((XX*math.cos(a)+YY*math.sin(a))/.12).astype(int), np.floor((-XX*math.sin(a)+YY*math.cos(a))/.12).astype(int); k = (I-J) % 4; ID = np.where(k == 0, I*7919+J, np.where(k == 1, (I-1)*7919+J, np.where(k == 2, I*7919+J+500000, I*7919+(J+1)+500000))); jun = (ID != np.roll(ID, 1, 0)) | (ID != np.roll(ID, 1, 1)); to = rn.normal(0, .055, 65536)[ID % 65536]
    ado = T('#aba69e')*(1+to+.10*n1)[..., None]; ado[jun] *= .82; ros = T('#a98078')*(1+to)[..., None]; ros[jun] *= .85
    man = np.zeros((H, W), bool)
    for x, y in ((8.2, 22.4), (4.4, 22.6), (2.0, 26.4), (.6, 22.9), (-3.4, 23.3), (-7.4, 23.4), (-11.4, 23.6), (-15.6, 23.6), (-17.6, 30.6), (-20.2, 33), (-24.5, 34.9), (-16, 36), (-20.5, 38.6), (-25, 40)): man |= (np.abs(XX-x-(YY-y)*.25) < .62) & (np.abs(YY-y) < 1.0+.2*np.sin(XX*9))
    for L in (CAM_N+CAM_L, CUR_E+ISLA[::-1], IZQ_E+[(-20.1, 34.1), (-19, 35.7), (-17, 34.2), (-16.4, 32.4)]): m = poli(L); A[m] = ado[m]; m &= man; A[m] = ros[m]
    for L in (CESP1, CESP2): pon(poli(L), '#31492f', .12); m = poli(L) & (np.abs(((XX*.379+YY*.925)/1.9) % 1-.5) > .492); A[m] *= .9
    pon(poli(ISLA+[(-28, 28), (-20, 24)]), '#6d6a3f', .3); pon(poli(TRI), '#5f683a', .3)
    # piso rojo de la pileta y franjas rojas y blancas
    R = np.hypot(XX-CEN[0], YY-CEN[1]); pon((R < R_RO) & (YY > 19.6), '#a4574f', .10); m = poli([(-38, 44), (-34.1, 34.3), (-36.8, 32.4), (-43, 29.2), (-51, 28.5), (-51, 26.9), (-42.5, 27.6), (-33.2, 30.3), (-31, 32), (-31.5, 36.4), (-33.4, 40.5), (-34.6, 46)]); b = ((np.where(YY > 33.4, YY*1.0, XX*.92))/.95).astype(int) % 2 == 0; pon(m & b, '#a85c53', .08); pon(m & ~b, '#cdc6ba', .08)
    m = (XX > -48.5) & (XX < -28) & (YY < np.interp(XX, *zip(*[(x, arco(x)) for x in np.arange(-48.5, -27.9, .5)]))) & (YY > 18.8); losas(m, '#a5958b', 4.2, 4.2, .1); m &= n1+n3 > .10; A[m] *= .82
    # avenida: carril, vereda de triangulos, jardinera, pista grande, vereda de la plaza y plaza
    B = N > 30.6; losas(B & (N < 37.9), '#a49c93', 5.2, 3.6, org=(0, 30.7)); m = B & (np.abs(N-34.3) < .07) & ((S % 5) < 2.6); pon(m, '#e3e0da', .05)
    tri = lambda n0, a_: (((S/2.6) % 1)+(N-n0)/a_ > 1)
    m = (N >= 37.9) & (N < 39.4); pon(m, '#aca59b', .08); u = (S/2.6) % 1; v = (N-37.9)/1.5; m &= (u > .05) & (u < .95) & (v > .16) & (v < .86); pon(m & (u+v > 1), '#747b84', .06); pon(m & (u+v <= 1), '#ab6d64', .06)
    pon((N >= 39.4) & (N < 40.9), '#59513f', .3); losas((N >= 40.9) & (N < 51.5), '#aaa29a', 4.6, 3.5, .06, (0, 40.9))
    for s0 in (4, 47): m = (N > 41.2) & (N < 51.2) & (np.abs(S-s0-2) < 2) & (((N-41.2)/1.25 % 1) < .5); pon(m, '#d8d5cf', .08)
    m = N >= 51.5; pon(m & (N < 54), '#a39b91', .08); u = (S/2.6) % 1; v = (N-51.5)/2.5; q = m & (N < 54) & (u > .05) & (u < .95) & (v > .1) & (v < .92); pon(q & (u+v > 1), '#8d7a74', .07); pon(q & (u+v <= 1), '#ad7f76', .07)
    pz = (N >= 54) & (N < 101) & (S > 2) & (S < 82); losas(pz, '#a99c90', 4.4, 4.4, .10); q = pz & (n1*1.1+n3*.7+n2*.25 > .13); A[q] *= .72; q = pz & (n1*1.1+n3*.7+n2*.25 > .235) & (N > 62); pon(q, '#a9b1b9', .05)   # manchas y charcos
    for x, y, r in ((-14, 74, 3.6), (-24, 92, 3.6), (0, 82, 3.2)): m = np.abs(np.hypot(XX-x, YY-y)-r) < .06; A[m] = T('#c9b98a')
    tie = T('#7d665a')*(1+.35*n2+.25*n1)[..., None]
    for L in ([(37.5, 33), (32, 47), (30.5, 62), (28, 78), (22, 96), (12, 108), (10, 121), (51, 121), (51, 33)], [(-8, 105), (-30, 112), (-47, 92), (-52, 82), (-63, 88), (-66, 121), (-8, 121)]): m = poli(L); A[m] = tie[m]
    for L in ([(26.3, 49.5), (27.5, 58), (22.5, 80), (13, 91), (9.8, 80), (10.5, 62), (14.5, 53.5)], [(8, 64), (6.5, 78), (9, 90), (2.2, 84), (-1.6, 66), (3, 63)]): m = poli(L); pon(m, '#556036', .25)
    # triangulo de vereda y lote de concreto
    m = poli([(34.2, 40.9), (30.4, 41.8), (28.6, 38.6), (33.2, 36.2), (35.2, 38)]); pon(m, '#a86f66', .10)
    m = lado & (XX > 9.9+(YY-20)*.17) & (YY < 34) & (YY > 6); losas(m, '#857a71', 5, 5, .08, an=1); m &= n1+n3*.5 > .06; A[m] *= .88
    for x, y in ((30, 25.6), (30.6, 26.9), (31.2, 28.2)): m = (np.abs((XX-x)*.925-(YY-y)*.379) < 2.2) & (np.abs((XX-x)*.379+(YY-y)*.925) < .22); pon(m, '#d8d5cf', .1)
    return (np.clip(A, 0, 255)/255).astype(np.float32)
def mat_mapa(arco):
    if 'v_mapa' in mats: return mats['v_mapa']
    L = mapa(arco); h, w = L.shape[:2]; im = bpy.data.images.new('mapa', w, h); im.pixels.foreach_set(np.dstack([L, np.ones((h, w), np.float32)]).ravel()); im.update(); im.pack()
    m = mat_b('v_mapa', .05, .8, fino=0); m = mats['v_mapa']; N, K = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'uv0'; K.new(uv.outputs[0], t.inputs[0]); sc = next(n for n in N if n.type == 'VECT_MATH'); K.new(t.outputs[0], sc.inputs[0]); return m
def suelo(altura, arco, fuera, XL):
    """malla del terreno cercano, con el mapa encima. Los vertices junto a los muros se corren hasta la linea del muro, para que el cesped no termine en dientes"""
    X = np.arange(X0, X1+.01, .5); Y = np.arange(Y0, Y1+.01, .5); V = np.array([(x, y, altura(x, y)) for x in X for y in Y]); ny = len(Y); F = [(i*ny+j, i*ny+j+1, (i+1)*ny+j+1, (i+1)*ny+j) for i in range(len(X)-1) for j in range(ny-1) if not fuera((X[i]+X[i+1])/2, (Y[j]+Y[j+1])/2)]
    for i, (x, y, z) in enumerate(V):
        s, n = SN(x, y)
        if abs(n-30.6) < .36 and -.4 < s < 60: V[i] = (*AV(s, 30.6), altura(*AV(s, 30.5)))
        elif 17 < y < 29 and n < 30.6 and abs(x-XL(y)) <= .26: V[i] = (XL(y), y, altura(XL(y)-.02, y))
    me = bpy.data.meshes.new('mapa'); me.from_pydata((V*(1, -1, 1)).tolist(), [], F); me.update(); me.attributes.new('room', 'INT', 'FACE'); u = me.uv_layers.new(name='uv0'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.column_stack([(V[vi, 0]-X0)/(X1-X0), (V[vi, 1]-Y0)/(Y1-Y0)]).astype(np.float32).ravel())
    me.materials.append(mat_mapa(arco)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = bpy.data.objects.new('mapa', me); bpy.context.collection.objects.link(o); objs.setdefault('barrio', []).append(o)

# ---------- animales ----------
def piel(M, P, R, c, n=12, var=.1, franja=None):
    """como tubo, pero con la linea suavizada, piel con manchas y pliegues"""
    P = np.asarray(P, float); m = len(P)
    if m < 3: return tubo(M, P, R, c, n, var=var*.5)
    R = np.array([r if isinstance(r, tuple) else (r, r) for r in R], float); D = np.column_stack([P, R]); E = np.vstack([2*D[0]-D[1], D, 2*D[-1]-D[-2]]); Q = []; q = 5
    for i in range(1, m):
        a, b, c_, d = E[i-1:i+3]; Q += [.5*((2*b)+(c_-a)*t+(2*a-5*b+4*c_-d)*t*t+(3*b-a-3*c_+d)*t**3) for t in np.arange(q)/q]
    Q = np.array(Q+[E[m]]); Q[:, 3:] = np.maximum(Q[:, 3:], .006); Q[:, 3:] *= 1+.035*np.sin(np.arange(len(Q))*2.3)[:, None]; n = max(n, 14)+6; c = hx(c); f = hx(franja) if franja else c*.6; k = len(M.C); tubo(M, Q[:, :3], [tuple(r) for r in Q[:, 3:]], c, n, var=.04); w = Vector(P[0])
    for i in range(len(Q)-1):
        for j in range(n):
            v = noise.noise(Vector((i*.42, math.cos(j/n*6.283)*1.3, math.sin(j/n*6.283)*1.3))+w); z = math.sin(j/n*6.283); g = suave(.02, .30, v+.12*z) if franja else suave(.1, .5, v)*.5; M.C[k+i*n+j] = (c*(1-g)+f*g)*(1+.16*z)*M.C[k+i*n+j]/c
def marco(x, y, z, a, k=1):
    c, s = math.cos(a), math.sin(a); return lambda u, v, w: (x+k*(c*u-s*v), y+k*(s*u+c*v), z+k*w)     # u hacia la cabeza
def pata(M, L, u, v, h, r, c, d=.15): piel(M, [L(u-.05, v*.8, h*1.05), L(u+d, v, h*.55), L(u-.02, v*1.05, h*.12), L(u+.10, v*1.05, 0)], [r*1.25, r, r*.72, r*.95], c, 10, var=.14)
def estegosaurio(M, x, y, z, a):
    L = marco(x, y, z, a); c = '#6f6a45'; o = '#463c28'
    P = [(-3.9, .5, 1.55), (-3.3, .35, 1.25), (-2.5, .15, 1.15), (-1.7, 0, 1.30), (-.9, 0, 1.48), (0, 0, 1.52), (.8, 0, 1.34), (1.45, 0, 1.12), (2.1, -.05, 1.0), (2.7, -.1, 1.12), (3.1, -.15, 1.3), (3.35, -.15, 1.33), (3.75, -.18, 1.24)]; R = [.03, .10, .18, .34, .58, .70, .60, .42, .24, .19, .19, .21, .09]
    piel(M, [L(*p) for p in P], [(r*.92, r*1.04) for r in R], c, 18, var=.16, franja=o)
    for u, v in ((-.75, .42), (-.75, -.42), (.85, .38), (.85, -.38)): pata(M, L, u, v, .95, .24, c); q = L(u+.1, v, 0); M.caja(*q[:2], z-.02, .62, .46, .09, a, '#8d4a3f')
    for i in range(15):   # placas en dos filas
        u = -2.9+i*.36; t = np.interp(u, [p[0] for p in P], [p[2]+r for p, r in zip(P, R)]); h = .22+.62*math.exp(-((u+.35)/1.25)**2); v = .10*(-1)**i; b = h*.42; k = '#8c4636' if i % 2 else '#7a3b30'
        for e in (-.025, .025): M.poli([L(u-b*.6, v+e, t-.06), L(u-b, v+e*1.2, t+h*.45), L(u-.05, v*1.5, t+h), L(u+b, v+e*1.2, t+h*.42), L(u+b*.6, v+e, t-.06)], hx(k)*R_.uniform(.85, 1.15))
    for e in (.2, -.2): piel(M, [L(-3.5, .4, 1.35), L(-3.85, .45+e*1.6, 1.62)], [.05, .008], '#b7a98c', 6)
def triceratops(M, x, y, z, a):
    L = marco(x, y, z, a); c = '#5d665c'; o = '#363d36'; P = [(-2.7, 0, .35), (-2.1, 0, .72), (-1.5, 0, 1.05), (-.8, 0, 1.22), (0, 0, 1.25), (.7, 0, 1.18), (1.2, 0, 1.12), (1.55, 0, 1.12)]; R = [.05, .18, .42, .62, .68, .58, .44, .36]
    piel(M, [L(*p) for p in P], R, c, 16, var=.14, franja=o); piel(M, [L(1.45, 0, 1.12), L(1.9, 0, 1.02), L(2.3, 0, .82), L(2.55, 0, .62)], [.40, .36, .24, .06], c, 12, var=.12)
    n = 13; C = [L(1.45+.10*math.cos(t), .88*math.sin(t), 1.30+.80*math.cos(t)) for t in np.linspace(-2.1, 2.1, n)]; b = L(1.62, 0, 1.05)
    for p, q in zip(C, C[1:]): M.poli([b, p, q], hx('#6b7265')*R_.uniform(.85, 1.1)); piel(M, [p, tuple(np.array(p)*1.0+(0, 0, .10))], [.05, .01], '#c9c2b0', 5)
    for v in (.24, -.24): piel(M, [L(1.95, v, 1.22), L(2.35, v*1.4, 1.62), L(2.9, v*1.5, 1.92)], [.085, .06, .01], '#d5cfbf', 8)
    piel(M, [L(2.38, 0, .92), L(2.55, 0, 1.18)], [.07, .01], '#d5cfbf', 7)
    for u, v in ((-1.0, .42), (-1.0, -.42), (.85, .42), (.85, -.42)): pata(M, L, u, v, .85, .22, c)
def cuellilargo(M, x, y, z, a):
    L = marco(x, y, z, a); c = '#7d837f'; o = '#565c58'; piel(M, [L(*p) for p in ((-3.0, .3, .5), (-2.3, .15, .85), (-1.5, 0, 1.35), (-.7, 0, 1.75), (.1, 0, 1.9), (.7, 0, 2.05), (1.05, 0, 2.5), (1.25, 0, 3.05), (1.4, 0, 3.6), (1.62, 0, 3.92), (1.95, 0, 3.92), (2.2, 0, 3.8))], [.04, .13, .34, .58, .62, .46, .28, .20, .17, .18, .16, .06], c, 14, var=.12, franja=o)
    for u, v in ((-.8, .36), (-.8, -.36), (.55, .34), (.55, -.34)): pata(M, L, u, v, 1.35, .20, c, .05)
def espinosaurio(M, x, y, z, a):
    L = marco(x, y, z, a); c = '#4a6a4c'; o = '#2c4431'; P = [(-3.0, .2, .35), (-2.2, .1, .65), (-1.4, 0, 1.0), (-.6, 0, 1.25), (.1, 0, 1.45), (.7, 0, 1.75), (1.05, 0, 2.05), (1.4, 0, 2.12), (1.9, 0, 2.05), (2.35, 0, 1.98)]; piel(M, [L(*p) for p in P], [.05, .18, .38, .52, .50, .36, .26, .26, .17, .10], c, 14, var=.13, franja=o); piel(M, [L(1.35, 0, 1.92), L(1.8, 0, 1.70), L(2.2, 0, 1.58)], [.16, .11, .07], '#8d4440', 9)
    n = 12
    for i in range(n): t = i/(n-1); u = -1.35+1.95*t; h = .10+.62*math.sin(math.pi*t); b = np.interp(u, [p[0] for p in P], [p[2] for p in P])+.36; M.poli([L(u-.09, 0, b), L(u-.09, 0, b+h), L(u, 0, b+h+.08), L(u+.09, 0, b+h), L(u+.09, 0, b)], hx('#b9a24d' if i % 2 else '#8d4a38'))
    for v in (.34, -.34): pata(M, L, -.55, v, 1.15, .24, c, .3); piel(M, [L(.65, v*.8, 1.45), L(.95, v, 1.15), L(1.2, v, 1.2)], [.10, .07, .03], c, 7)
def raptor(M, x, y, z, a, k=1.0):
    L = marco(x, y, z, a, k); c = '#59604f'; piel(M, [L(*p) for p in ((-1.5, 0, 1.0), (-.8, 0, .88), (-.2, 0, .85), (.25, 0, .98), (.5, 0, 1.25), (.72, 0, 1.36), (1.05, 0, 1.28))], [.02, .09, .19, .17, .10, .11, .04], c, 9, franja='#33392c')
    for v in (.12, -.12): pata(M, L, -.1, v, .75, .075, c, .12)
def barandita(M, P, h=.55):   # soga entre postecitos
    for p in P: M.caja(p[0], p[1], p[2], .06, .06, h, 0, '#6a5a48')
    for p, q in zip(P, P[1:]): cable(M, (p[0], p[1], p[2]+h-.05), (q[0], q[1], q[2]+h-.05), .12, .012, '#d5cfc2')

# ---------- juegos ----------
def torre(M, x, y, z, a, techo, h=1.35, l=1.15, c='#2f62a8', ht=1.75):
    L = marco(x, y, z, a)
    for u in (-l/2, l/2):
        for v in (-l/2, l/2): barra(M, L(u, v, 0), L(u, v, h+ht), .075, c)
    M.caja(x, y, z+h, l+.1, l+.1, .07, a, '#b98a4a')
    for e in (.45, .85):
        for v in (-l/2, l/2): barra(M, L(-l/2, v, h+e), L(l/2, v, h+e), .04, '#d8b53a')
    A = [L(u*.85, v*.85, h+ht) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; c_ = L(0, 0, h+ht+.62); [M.poli([A[i], A[(i+1) % 4], c_], hx(techo)*(.86+.07*i)) for i in range(4)]; M.poli(A, hx(techo)*.5)
def resbaladera(M, x, y, z, a, h, l, c, an=.5):
    L = marco(x, y, z, a); S = [(0, h), (.25, h-.05), (l*.5, h*.50), (l*.82, h*.16), (l, .14), (l+.35, .12)]
    for (u0, z0), (u1, z1) in zip(S, S[1:]):
        M.poli([L(u0, -an/2, z0), L(u1, -an/2, z1), L(u1, an/2, z1), L(u0, an/2, z0)], c); [M.poli([L(u0, v, z0), L(u1, v, z1), L(u1, v*1.12, z1+.2), L(u0, v*1.12, z0+.2)], hx(c)*1.1) for v in (-an/2, an/2)]
    for v in (-.2, .2): barra(M, L(l*.5, v, 0), L(l*.5, v, h*.5), .05, '#5a5d60')
def escalera(M, x, y, z, a, h, l, c):
    L = marco(x, y, z, a)
    for v in (-.3, .3): barra(M, L(l, v, 0), L(0, v, h), .06, c); barra(M, L(l, v, .55), L(0, v, h+.6), .04, c)
    for i in range(1, 7): t = i/7; barra(M, L(l*(1-t), -.3, h*t), L(l*(1-t), .3, h*t), .05, c)
def columpio(M, x, y, z, a, c1='#3b62a0', c2='#3f8a55', h=2.35, l=2.7):
    L = marco(x, y, z, a)
    for u in (-l/2, l/2):
        for v in (-.75, .75): barra(M, L(u, v, 0), L(u, 0, h), .075, c1 if v < 0 else '#c9a63a' if u > 0 else c1)
        barra(M, L(u, -.42, 1.05), L(u, .42, 1.05), .05, c1)
    barra(M, L(-l/2, 0, h), L(l/2, 0, h), .08, c2)
    for u in (-.85, 0, .85):
        for v in (-.2, .2): barra(M, L(u+v, 0, .52), L(u+v, 0, h), .02, '#55585a', 4)
        M.caja(*L(u, 0, 0)[:2], z+.5, .48, .22, .05, a, hx(('#c04a3c', '#3f9a5a', '#c9a63a')[int(u*1.2+1)]))
def subeybaja(M, x, y, z, a, n=3):
    for i in range(n):
        L = marco(x-.9*i*math.sin(a), y+.9*i*math.cos(a), z, a+.12*i); s = .28*(-1)**i; barra(M, L(-1.6, 0, .62+s), L(1.6, 0, .62-s), .08, ('#2f6b4a', '#2f62a8', '#2f6b4a')[i % 3]); M.caja(*L(0, 0, 0)[:2], z, .12, .12, .62, a, '#2f6b4a')
        for u, c in ((-1.5, '#c04a3c'), (1.5, ('#5cc0a0', '#d8b53a', '#c04a3c')[i % 3])): p = L(u, 0, .66-s*u/1.6); M.caja(p[0], p[1], p[2], .42, .22, .05, a, c)
def farol(M, x, y, z, h=2.95):
    barra(M, (x, y, z), (x, y, z+h), .075, '#33513a'); M.caja(x, y, z-.02, .55, .55, .07, .1, '#8d4a3f'); tubo(M, [(x, y, z+h-.02), (x, y, z+h+.05), (x, y, z+h+.09)], [.10, .30, .24], '#c3cbc9', 14)
def poste_alto(M, x, y, z, h, c='#3a5a40', luces=2):
    barra(M, (x, y, z), (x, y, z+h), .10, c); M.caja(x, y, z-.1, .4, .4, .4, .2, '#a39c92')
    for i in range(luces): M.caja(x+(.35 if i else -.35), y, z+h-.05, .5, .32, .16, .2, '#d5d8d8')

def cerca_lote(M, altura, i0, i1):
    """reja que baja de la esquina a la avenida, entre el parque y el lote"""
    E = [(8.36, 12.05), (8.66, 13.85), (9.2, 16.35), (9.85, 19.6), (10.65, 23.2), (11.5, 28.1)]; hz = [-1.12, -2.2, -3.2, -3.95, -4.55]
    for i in range(i0, i1):
        a, b = E[i], E[i+1]; pano(M, b, a, hz[i], .32, 1.62, lambda x, y: altura(x-.12, y)-.14, .15)
        if i in (3, 4): pilar(M, *a, altura(a[0]-.12, a[1])-.14, hz[i]+1.95, .1)
def parque(M, V, D, P3, altura, arco):     # D = piezas delgadas; P3 = animales, juegos y postes cercanos, en 3D de verdad
    r = R_; Z = lambda x, y, e=0: (x, y, altura(x, y)+e); am = '#e0a92e'
    fin = lambda L, m=.8: [Z(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for a, b in zip(L, L[1:]) for n in [max(1, int(math.dist(a, b)/m))] for i in range(n)]+[Z(*L[-1])]
    for L in (CAM_N, CAM_L, CUR_E, ISLA, IZQ_E, TRI+TRI[:1], CESP2[:6]): cinta3(M, fin(L), .20, .17, am)
    for L in ([(-28.6, 20.5), (-28.4, 21.5)]+[(x, arco(x)) for x in np.arange(-29, -48.6, -1.0)],):   # muro curvo de la losa, con puntas de piedra
        P = [(x, y, -5.4) for x, y in L]; cinta3(M, [(x, y, -3.2) for x, y in L], .30, .75, '#b7aea2'); [M.poli([(*a[:2], -5.4), (*b[:2], -5.4), (*b[:2], -2.6), (*a[:2], -2.6)], '#a59c91') for a, b in zip(P, P[1:])]
        for x, y in L[2:]: M.caja(x+.3, y+.45, -2.75, .16, .4, .12, .7, '#6a5f56')
    # pileta: agua, borde celeste, bancas en gradas, estatua y muro azul de atras
    cx, cy = CEN; z = -5.2; ar = lambda R, a0, a1, n, zz: [(cx+math.cos(a*GRAD)*R, cy+math.sin(a*GRAD)*R, zz) for a in np.linspace(a0, a1, n)]
    M.poli(ar(R_PI, 0, 352, 40, z+.42), '#4a5538'); cinta3(M, ar(R_PI, 0, 351, 40, z), .38, .62, '#3f73b0', True); cinta3(M, ar(R_PI+.35, -30, 170, 34, z), .28, .42, '#d9a93e')
    cinta3(M, ar(R_BA, -12, 128, 40, z), .55, .40, '#d0a94f'); cinta3(M, ar(R_BA+.35, -12, 128, 40, z), .22, .74, '#d0a94f'); cinta3(M, ar(R_BA+.52, -12, 128, 40, z), .14, .69, '#4a78ae')
    for i in range(3): cinta3(M, ar(R_BA-1.0+i*.55, 132, 178, 18, z), .56, .18*(i+1), ('#8f463f', '#9c5148', '#a85b51')[i])
    cinta3(M, ar(R_BA+.6, 134, 176, 16, z), .5, 1.0, '#d9b04a')
    for a in (28, 112): x, y = cx+math.cos(a*GRAD)*R_PI*1.08, cy+math.sin(a*GRAD)*R_PI*1.08; tubo(M, [(x, y, z), (x, y, z+.95), (x, y, z+1.0)], [.55, .55, .62], '#3f73b0', 16); tubo(M, [(x, y, z+.98), (x, y, z+1.08)], [.62, .58], '#dcb24e', 16)
    M.caja(cx, cy, z, .5, .5, 1.05, .3, '#4d7fb8'); tubo(M, [(cx-.75, cy+.1, z+1.25), (cx, cy, z+1.2), (cx+.75, cy-.1, z+1.35), (cx+1.0, cy-.1, z+1.6)], [.08, .20, .14, .03], '#c8c9c4', 9); tubo(M, [(cx, cy, z+1.35), (cx, cy, z+1.75), (cx, cy, z+2.1), (cx, cy, z+2.2), (cx, cy, z+2.42)], [.12, .17, .12, .06, .11], '#cfcfca', 10)
    P = [(-31.0, 21.6), (-28.6, 19.6), (-25.0, 18.6), (-21.0, 18.3), (-18.4, 18.8)]
    for a, b in zip(P, P[1:]): M.poli([(*a, z-.2), (*b, z-.2), (*b, z+2.35), (*a, z+2.35)], '#3f73b0')
    cinta3(M, [(*p, z+2.0) for p in P], .30, .42, '#d2c896'); M.caja(-29.6, 22.2, z+1.6, 2.6, 2.0, .9, -.7, '#4d7fb8'); M.caja(-29.6, 22.2, z+2.5, 2.8, 2.2, .1, -.7, '#cfc9bc')
    # animales
    estegosaurio(P3, *Z(6.6, 26.0), 3.12); triceratops(P3, *Z(-11.6, 29.6), 2.55); cuellilargo(D, *Z(-30.9, 41.0), 2.5); espinosaurio(D, *Z(-37.4, 30.1), 2.35); raptor(D, *Z(-27.7, 41.9), .9)
    barandita(D, [Z(x, y) for x, y in ((-24.8, 40.8), (-26.2, 39.9), (-28.4, 38.7), (-30.6, 38.0), (-32.6, 38.4))]); barandita(D, [Z(x, y) for x, y in ((-33.5, 31), (-35.5, 30.6), (-38.4, 29.3), (-41, 28.8))])
    # juegos: torres, resbaladeras, columpios, sube y baja
    for (x, y), c in (((-3.6, 32.6), '#c9594e'), ((-5.6, 33.6), '#dcb93a')): torre(P3, *Z(x, y), .42, c, c='#2f62a8' if c[1] == 'c' else '#6b3a34')
    resbaladera(P3, *Z(-4.0, 31.9), -1.15, 1.4, 2.6, '#2f66b8'); escalera(P3, *Z(-3.0, 32.8), .25, 1.4, 1.1, '#3b6fae'); L = marco(*Z(-6.0, 32.9), -1.2); P3.poli([L(0, -.5, 1.4), L(2.0, -.5, 0), L(2.0, .5, 0), L(0, .5, 1.4)], '#9a5a48')
    columpio(P3, *Z(-2.1, 27.2), -.95); columpio(P3, *Z(-10.6, 33.9), -.75); subeybaja(P3, *Z(-9.0, 32.6), -.2)
    for x, y, c in ((-42.6, 41.6, '#dcaf33'), (-41.4, 37.6, '#dcaf33'), (-40.6, 34.6, '#dcaf33')): torre(D, *Z(x, y), .1, c, 1.7, 1.5, ht=1.9)
    M.caja(-42, 39.6, altura(-42, 39.6)+1.7, 1.2, 3.0, .08, .28, '#4a86c4'); M.caja(-41, 36.1, altura(-41, 36.1)+1.7, 1.2, 2.2, .08, .28, '#4a86c4'); resbaladera(D, *Z(-41.6, 41.4), -.25, 1.7, 3.4, '#7a3b36'); resbaladera(D, *Z(-40.8, 34.0), -1.2, 1.7, 2.6, '#7a3b36')
    x, y, zz = Z(-40.6, 37.0); tubo(M, [(x+.5+1.0*math.sin(t*4.2)*t**.4+t*1.2, y-1.0*math.cos(t*4.2)*t**.4, zz+2.2-1.75*t) for t in np.linspace(0, 1, 16)], [.42]*16, '#2f7d4e', 14, tapa=False, var=.05); tubo(M, [(x+2.4, y+.7, zz), (x+2.4, y+.7, zz+.95)], [.35, .38], '#2f5fa0', 12)
    subeybaja(D, *Z(-47, 32), 1.5); columpio(D, *Z(-50.2, 31.2), 1.55, '#2f62a8', '#a8453c')
    for x, y in ((0, 24.75), (-8, 25.15), (-17.9, 28.6), (-21.3, 34.6), (-14.4, 36.4), (-26.2, 38.6), (-35.6, 38.7), (-31.2, 33.9), (9.4, 24.2)): farol(P3, *Z(x, y))
    poste_alto(P3, *Z(-11.8, 20.2), 7.1); poste_alto(P3, *Z(-6.9, 35.0), 6.6, luces=1); poste_alto(P3, *Z(-21.8, 41.4), 6.6, luces=1); poste_alto(P3, *Z(9.0, 28.2), 6.4, luces=1)
    for x, y in ((8.5, 20.35), (4.7, 20.65), (.8, 20.85), (-3.2, 21.1), (-7.2, 21.35), (-11, 21.6), (-15, 21.75), (-18.6, 21.8)): P3.caja(*Z(x, y), .09, .09, .55, .3, '#5b4a3c')
    for i in range(26):   # arbustos del talud, mas tupidos hacia el oeste
        x = r.uniform(-34, 4); f = r.random(); y = 21-(21-FP((x+1)/DV[0], -7.5)[1])*f*.9; h = r.uniform(.4, 1.3)*(1 if x < -6 else .6); arbol(x, y, altura(x, y)-.1, h, h*.65, r.choice(('verde', 'retama', 'verde')), .55)
    # avenida: sardineles, jardinera con arbustos redondos, postes azules, vallas
    linea = lambda n, s0, s1, m=4: [Z(*AV(s, n)) for s in np.arange(s0, s1, m)]
    for n in (37.9, 39.45, 40.85): cinta3(M, linea(n, -34, 62), .20, .16, am)
    cinta3(M, linea(51.5, -20, 116), .20, .16, am); cinta3(M, linea(30.75, 58, 110), .2, .15, am)
    s = -30
    while s < 34:
        x, y = AV(s, 40.15+r.uniform(-.1, .1)); h = r.uniform(.65, .95); n = 1500; q = RN.normal(size=(n, 3)); q /= np.abs(q).max(1)[:, None]**.7*np.linalg.norm(q, axis=1)[:, None]**.3; w = r.uniform(.7, 1.0); M.caja(x, y, altura(x, y), w*1.45, .75, h*.85, math.atan2(-.379, .925), '#1d2618'); hojas(np.array((x, y, altura(x, y)+h*.52))+np.column_stack([q[:, 0]*w*.925+q[:, 1]*.45*.379, -q[:, 0]*w*.379+q[:, 1]*.45*.925, q[:, 2]*h*.5]), .085, ('#3f5630', '#4f6a3a', '#364a2a'), var=.2); s += r.choice((1.9, 2.1, 2.5, 3.6))
    for s, h in ((-25.6, 3.4), (-9.6, 3.4), (6.5, 3.4), (22.5, 3.4), (38.5, 3.4)):
        x, y, z = Z(*AV(s, 40.2)); barra(P3, (x, y, z), (x, y, z+h), .10, '#2f62a8'); [P3.caja(x+e, y+e*.3, z+h, .62, .34, .06, .4, '#8d98a3') for e in (-.45, .45)]
    x, y, z = Z(*AV(17.6, 36.6)); b = math.atan2(.379, -.925); L = marco(x, y, z, b)
    for u in (-1.6, 1.6): barra(P3, L(u, 0, 0), L(u, 0, 4.4), .09, '#8b8f91')
    for i in range(3):
        for j in range(2): P3.poli([L(-1.55+i*1.04, 0, 1.6+j*1.4), L(-.55+i*1.04, 0, 1.6+j*1.4), L(-.55+i*1.04, 0, 2.95+j*1.4), L(-1.55+i*1.04, 0, 2.95+j*1.4)], hx('#b4c4c0')*r.uniform(.9, 1.06))
    # rejas del parque: la de la avenida (con su porton azul) y la del lote
    B = AV(-.3, 30.55); n = 15
    for i in range(n):
        s = -.04+3.13*i; a, b = AV(s, 30.55), AV(s+3.13, 30.55); h = altura(*AV(s, 29.5))+.42; pano(P3, a, b, h, .22, 1.55, lambda x, y: altura(x-.379*.15, y-.925*.15)-.14, .16)
        if i % 3 == 2: pilar(P3, *AV(s+3.13, 30.55), altura(*AV(s+3.13, 30.4))-.14, h+1.95, .39)
    g = lambda s, n_: AV(s, n_); zg = altura(*AV(48, 29.6))
    for s, w in ((47.0, .9), (52.6, .9)): M.caja(*AV(s, 30.4), zg-.8, 1.5, .5, 3.6, math.atan2(-.379, .925), '#3f73b0')
    M.caja(*AV(49.8, 30.4), zg+2.3, 6.8, .5, .7, math.atan2(-.379, .925), '#3f73b0'); [barra(D, (*AV(47.9+.25*i, 30.4), zg-.5), (*AV(47.9+.25*i, 30.4), zg+2.2), .05, AMAR) for i in range(17)]
    for i in range(4): s = 53.4+3.13*i; pano(D, AV(s, 30.55), AV(s+3.13, 30.55), zg+.3, .1, 1.8, -1.4, .2)
    cerca_lote(P3, altura, 3, 5)
    pabellon(M, V, altura)
    # plaza: jardin con cerco verde y jardineras de piedra, autos
    pie = '#8f8374'
    for L in ([(26.3, 49.5), (27.5, 58), (22.5, 80)], [(26.3, 49.5), (14.5, 53.5), (10.5, 62), (9.8, 80), (13, 91)], [(3, 63), (-1.6, 66), (2.2, 84), (9, 90), (6.5, 78), (8, 64), (3, 63)]): cinta3(M, fin(L, 1.5), .45, .45, pie)
    for a, b in (((25.6, 50.6), (15.4, 54.2)), ((25.2, 52.4), (17, 55.4)), ((26.3, 52), (27, 57))):
        n = int(math.dist(a, b)*170); t = RN.random(n)[:, None]; P = np.array(a)*(1-t)+np.array(b)*t+RN.uniform(-.45, .45, (n, 2)); hojas(np.column_stack([P, [altura(*p) for p in P]+RN.uniform(.1, .85, n)]), .12, ('#3f5630', '#4f6a3a', '#364a2a'), var=.2)
    for x, y, h in ((23.6, 50.2, 2.0), (12.6, 54.4, 1.0)): z = altura(x, y); M.caja(x, y, z, 1.8, 1.8, .9, .39, pie); arbol(x, y, z+.5, h, .9, 'verde', 1.2)
    M.caja(14, 82, altura(14, 82), 9, 2.2, 1.6, .25, pie); M.caja(6, 70, altura(6, 70)+.2, 1.6, 9, .5, .1, '#b0a392')
    for x, y, a, c, t in ((16.4, 46.9, -.42, '#e3e4e3', 'van'), (8.3, 45.6, 1.2, '#c9ccce', 0), (-4.2, 55.2, -.40, '#e0e1e1', 0), (-9.6, 56.6, 0, '#e6e2da', 'carro'), (-18, 63.2, -.4, '#2c4480', 'moto'), (-45.4, 50.4, -.40, '#dfe0de', 'camion'), (-34.6, 47.6, -.40, '#6d7278', 1), (-71, 79, -.7, '#8f2a2c', 0), (-75.5, 77, -.7, '#1f2023', 1), (-79, 80, -.7, '#1f2023', 1), (-83, 88, -.7, '#e6e6e4', 0)):
        z = altura(x, y)+.03
        if t in (0, 1, 'van'): auto(M, V, x, y, z, a, c, {0: 'auto', 1: 'suv'}.get(t, t))
        elif t == 'carro': M.caja(x, y, z+.6, 3.4, 1.8, 1.9, a, c); M.caja(x, y-.95, z+1.5, 2.6, .06, .8, a, '#7a4a30'); M.caja(x, y, z+2.5, 3.6, 2.0, .14, a, '#d9d4c8'); [M.caja(x+u, y-.7, z, .6, .2, .6, a, '#17181a') for u in (-.6, .5)]
        elif t == 'moto': M.caja(x, y, z+.55, 2.4, 1.4, .5, a, c); M.caja(x-1.5*math.cos(a), y-1.5*math.sin(a), z+.4, 1.0, 1.3, 1.5, a, c); [M.caja(x+u*math.cos(a), y+u*math.sin(a)-.6, z, .55, .16, .55, a, '#17181a') for u in (-1.5, .8)]
        else: M.caja(x-1.9*math.cos(a), y-1.9*math.sin(a), z+.6, 1.7, 2.0, 1.9, a, c); M.caja(x+1.0*math.cos(a), y+1.0*math.sin(a), z+.8, 4.0, 2.1, .25, a, '#c9cac8'); [M.caja(x+1.0*math.cos(a)-math.sin(a)*v, y+1.0*math.sin(a)+math.cos(a)*v, z+1.1+.42*k, 4.0, .06, .12, a, '#e2e3e2') for v in (-1, 1) for k in range(4)]; [M.caja(x+math.cos(a)*u-math.sin(a)*v, y+math.sin(a)*u+math.cos(a)*v, z, .8, .26, .8, a, '#17181a') for u in (-1.9, 1.9) for v in (-.9, .9)]

def pabellon(M, V, altura):
    """salon de techo piramidal blanco con franja oscura arriba, y detras las bovedas blancas de arcos azules, la torre y los cobertizos"""
    d = np.array((-.925, .379)); p = np.array((.379, .925)); az, bl, g = '#3f73b0', hx('#e4e8ea'), -5.15; F = np.array((-57.0, 41.6)); w = 12.4; ze, zc = -2.35, 4.3; Q = lambda s, t, z: (*(F+d*s+p*t), z)
    def faldon(P, c, n, osc=None):   # plancha con nervaduras: P0-P1 abajo, P3-P2 arriba
        P = [np.array(q, float) for q in P]
        for i in range(n):
            a, b = i/n, (i+.86)/n; M.poli([tuple(P[0]+(P[1]-P[0])*a), tuple(P[0]+(P[1]-P[0])*b), tuple(P[3]+(P[2]-P[3])*b), tuple(P[3]+(P[2]-P[3])*a)], c*R_.uniform(.96, 1.03)); M.poli([tuple(P[0]+(P[1]-P[0])*b), tuple(P[0]+(P[1]-P[0])*(i+1)/n), tuple(P[3]+(P[2]-P[3])*(i+1)/n), tuple(P[3]+(P[2]-P[3])*b)], c*.80)
    faldon([Q(.4, -w, ze+.75), Q(.4, w, ze+.75), Q(11.4, .02, zc), Q(11.4, -.02, zc)], bl, 44)
    for t in (-1, 1): faldon([Q(.4, t*w, ze+.75), Q(46, t*w, ze+.75), Q(46, 0, zc+.2), Q(11.4, 0, zc)], bl*.97, 60); P = [np.array(Q(*q)) for q in ((7.8, t*5.2, zc-2.40), (38, t*5.2, zc-2.32), (38, 0, zc+.22), (12.0, 0, zc+.06))]; M.poli([tuple(q+(0, 0, .10)) for q in P], '#34373b'); [M.poli([tuple(P[0]+(P[1]-P[0])*a+(0, 0, .13)), tuple(P[0]+(P[1]-P[0])*(a+.012)+(0, 0, .13)), tuple(P[3]+(P[2]-P[3])*(a+.012)+(0, 0, .13)), tuple(P[3]+(P[2]-P[3])*a+(0, 0, .13))], '#7d8488') for a in np.arange(.08, 1, .11)]
    for a, b in ((Q(.2, -w, 0), Q(.2, w, 0)), (Q(.2, -w, 0), Q(46, -w, 0)), (Q(.2, w, 0), Q(46, w, 0))): M.poli([(*a[:2], ze+.05), (*b[:2], ze+.05), (*b[:2], ze+.80), (*a[:2], ze+.80)], az)
    c = Q(22, 0, 0); a = math.atan2(d[1], d[0]); M.caja(c[0], c[1], ze-.35, 47.5, 2*w+2.6, .42, a, '#cfd2d2'); M.caja(c[0], c[1], g-1, 42, 2*w-3.0, ze-.3-g+1, a, '#59636b')
    for i in range(9):   # frente: columnas azules y bloques de vidrio
        t = -w+.6+i*(2*w-1.2)/8; M.caja(*Q(.6, t, 0)[:2], g-.6, .55, .55, ze-.3-g+.6, a, az)
        if i < 8: V.caja(*Q(1.75, t+1.45, 0)[:2], g+.35, .1, 2.3, 1.9, a, '#5c6b75'); [M.caja(*Q(1.66, t+.35+.24*k, 0)[:2], g+.35, .03, .04, 1.9, a, '#aab4ba') for k in range(10)]; [M.caja(*Q(1.66, t+1.45, 0)[:2], g+.35+.24*k, .03, 2.3, .04, a, '#aab4ba') for k in range(8)]
    M.caja(*Q(.9, 0, 0)[:2], g-.2, .3, 2*w, .45, a, '#d8b04a'); M.caja(*Q(1.2, -w-.2, 0)[:2], g-1, 3.2, .6, ze-g+.7, a, az); M.caja(*Q(1.2, w+.2, 0)[:2], g-1, 3.2, .6, ze-g+.7, a, az); M.caja(*Q(4, w+4, 0)[:2], g-1, .4, 7.5, 3.2, a, '#d8b04a'); M.caja(*Q(4, -w-3.4, 0)[:2], g-1, .4, 6, 3.2, a, '#d8b04a')
    # bovedas: dos arcos bajos a cada lado del salon
    for t0, t1, s0, s1, zb, hf in ((9, 25, 26, 48, -2.2, 3.4), (-7, -29, 32, 58, -2.0, 3.6)):
        n = 18; arc = [(t0+(t1-t0)*i/n, zb+hf*math.sin(math.pi*(.12+.88*i/n))) for i in range(n+1)]
        for (u0, z0), (u1, z1) in zip(arc, arc[1:]): M.poli([Q(s0, u0, z0), Q(s0, u1, z1), Q(s1, u1, z1), Q(s1, u0, z0)], bl*R_.uniform(.95, 1.02)); barra(M, Q(s0-.1, u0, z0-.1), Q(s0-.1, u1, z1-.1), .22, az, 5); barra(M, Q(s0-.1, u0, z0-.75), Q(s0-.1, u1, z1-.75), .18, az, 5); barra(M, Q(s0-.1, u0, z0-.75), Q(s0-.1, u1, z1-.1), .10, az, 4)
        M.poli([Q(s0+3, t0, g-1), Q(s0+3, t1, g-1), Q(s0+3, t1, zb+.8), Q(s0+3, t0, zb+.8)], '#d5dade'); [M.poli([Q(s0+2.9, t0, z_), Q(s0+2.9, t1, z_), Q(s0+2.9, t1, z_+.18), Q(s0+2.9, t0, z_+.18)], az) for z_ in (-4.2, -3.2, -2.2)]
    # torre celeste, galpon largo, casetas y tanque
    M.caja(-119, 46, -8, 4.6, 4.6, 10.6, .3, '#4f8ccc'); M.caja(-119, 46, 2.6, 5, 5, .2, .3, '#7fb0dc'); [M.caja(-116.6+.02*i, 44.6+.0*i, -4+.55*i, .08, 1.0, .06, .3, '#2f4a6a') for i in range(12)]
    M.caja(-108, 57, -6, 24, 9, 6.0, -.39, '#c9cdd0'); techo2(M, -108, 57, 9, 24, -.0, -.39+math.pi/2, 1.4, hx('#b3b8bb'), .6)
    for x, y, w_, dd, a_, m, t, h in ((-88, 33.0, 5, 6, .2, '#8f3b36', '#a04a42', 2.6), (-92, 27, 9, 6, .5, '#3d6ea8', '#a8453c', 2.8), (-69, 30.5, 4.4, 5.0, .25, '#d3d6d5', '#e2e6e6', 2.4)): z = altura(x, y)-.3; M.caja(x, y, z, w_, dd, h+.3, a_, m); techo2(M, x, y, w_, dd, z+h+.3, a_, .9, hx(t), .35, hx(m))
    x, y = -84, 23; z = altura(x, y); M.caja(x, y, z-.5, 6, 4, 1.3, .3, '#5b8cc4'); tubo(M, [(x-1.9, y+.6, z+1.6), (x-1.7, y+.55, z+1.6), (x+1.7, y-.5, z+1.6), (x+1.9, y-.55, z+1.6)], [.3, .8, .8, .3], '#dcdfdf', 16); tubo(M, [(x-1, y-1.2, z+2.3), (x-1, y-1.2, z+3.6), (x-1, y-1.2, z+3.9)], [.7, .7, .25], '#d5d2c8', 14)
    x, y = -43.6, 20.9; z = altura(x, y); tubo(M, [(x, y, z-.3), (x, y, z+1.55)], [1.05, 1.05], '#94433b', 20); M.caja(x, y, z+1.55, 2.4, 1.6, .06, .5, '#b7aea0')
    for i in range(16): x, y = -40.2+R_.uniform(-2.4, 2.4), 23+R_.uniform(-1.2, 1.2); M.caja(x, y, altura(x, y)+.02+.02*i, 2.6, .5, .05, .5+R_.uniform(-.3, .3), R_.choice(('#6fa59a', '#d3c069', '#c9ccc9', '#6fa59a')))
