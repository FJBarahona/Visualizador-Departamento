# Lo que se ve por las ventanas, medido sobre 12 fotos actuales: la calle en bajada con su reja amarilla y azul, el parque de los
# dinosaurios (parque.py), la avenida, la plaza, las casas y los cerros; y al oeste el lote verde, el muro y las casas de teja.
# La ciudad no se exporta: se hornea en luz/vista.webp (calle), luz/oeste.webp y luz/fondo.webp. La calle cercana si es 3D (grupo 'calle').
from piezas import *
OJO = (10.07, 7.35, 6.6)      # desde donde se tomaron las fotos: los rumbos y distancias de la ciudad salen de ahi
def polar(x, y): dx, dy = x-OJO[0], y-OJO[1]; return math.degrees(math.atan2(-dx, dy)), math.hypot(dx, dy)
def deaz(az, r): a = az*GRAD; return OJO[0]-math.sin(a)*r, OJO[1]+math.cos(a)*r
SN = lambda x, y: (-.925*x+.379*y, .379*x+.925*y)        # s a lo largo de la avenida (hacia el oeste), n hacia el frente
AV = lambda s, n: (-.925*s+.379*n, .379*s+.925*n)

# ---------- terreno ----------
CERCA = [(-160, .6, 5.5), (-85, 2.5, 5.0), (-57, 4.5, 5.0), (-46, 6.6, 4.9), (-38, 6.9, 4.6)]     # borde del parque sobre la calle, al oeste del pino: x, y, z
PIE = [(-150, 52, -3), (-120, 48, -3.4), (-95, 40, -3.8), (-80, 33, -4.0), (-63, 27, -4.0), (-52, 24.5, -3.2), (-42, 20.6, -2.75), (-29, 19.4, -2.8), (-26, 20.6, -4.9), (-19, 21.6, -5.15), (-6, 21.1, -5.0), (3, 19.4, -4.9), (10, 18.6, -4.85), (60, 18.6, -5)]
def borde(x):
    if x < -36: return tuple(float(np.interp(x, [c[0] for c in CERCA], [c[k] for c in CERCA])) for k in (1, 2))
    u = (x-O_[0]+NV[0]*6.2)/DV[0]; return FP(u, -6.2)[1], CALZ(u)
def piso_av(s): return float(np.interp(s, (-60, -25, 0, 30, 55, 100, 200), (-7.0, -6.6, -6.4, -6.2, -5.8, -6.8, -6.8)))
H1 = [(-180, 1), (-60, .3), (-30, .6), (-27, 2.6), (-21, 4.4), (-17, 5.0), (-12, 4.7), (-4, 4.9), (3, 4.5), (7, 4.4), (10, 3.8), (14, 3.0), (18, 1.8), (25, .9), (40, .3), (55, .5), (62, 2.3), (68, 4.2), (72, 6.2), (76, 7.4), (82, 8.6), (88, 11.6), (92, 13.4), (96, 15.1), (99, 15.6), (102, 14.9), (106, 13), (111, 11.6), (116, 11.6), (120, 12), (125, 13), (135, 14), (150, 15), (165, 16), (180, 15)]
H2 = [(5, 0), (12, 3.2), (14, 4.0), (16, 5.2), (20, 6.1), (28, 7.4), (32.7, 8.1), (35, 7.9), (37.4, 6.8), (39, 6.5), (45.5, 7.1), (48, 7.6), (53.4, 7.9), (56, 8.3), (59, 8.7), (62, 8.5), (64.5, 8.2), (67, 7.2), (70, 5.8), (74, 4.5), (84, 2), (100, 0)]
def lejos(x, y):
    """cerros: el de casas (cerca) y el pelado con el corte rojizo (atras), con la silueta medida en las fotos"""
    az, r = polar(x, y); e1 = float(np.interp(az, *zip(*H1))); r0 = float(np.interp(az, (-180, 20, 58, 72, 84, 98, 112, 180), (215, 215, 230, 205, 170, 120, 45, 30))); r1 = float(np.interp(az, (-180, 20, 58, 80, 98, 125, 180), (490, 490, 520, 470, 460, 210, 170)))
    base = float(np.interp(az, (-180, 60, 74, 84, 100, 180), (-7, -7, -3, 3, 4.5, 4.5))); h = OJO[2]+r1*math.tan(e1*GRAD); k = suave(r0, r1, r)**.9; z = base*(1-k)+h*k
    if r > r1: z = min(z, OJO[2]+r1*math.tan(e1*GRAD)-(r-r1)*.06)
    z += (noise.noise(Vector((x*.013, y*.013, 0)))*7+noise.noise(Vector((x*.04, y*.04, 3)))*2.2)*suave(r0+40, r0+190, r)*(.25 if r > r1*.92 else 1)
    if r > 420 and 5 < az < 100: e2 = float(np.interp(az, *zip(*H2))); k = suave(430, 1300, r)**.8; z = max(z, -4+(OJO[2]+4+1300*math.tan(e2*GRAD))*k+noise.noise(Vector((x*.006, y*.006, 5)))*16*k*(1-k)*4*.5)
    return z
XL = lambda y: max(9.6, float(np.interp(y, (16.35, 19.6, 23.2, 28.1, 30), (9.2, 9.85, 10.65, 11.5, 11.9))))      # linea de la reja entre el parque y el lote
def altura(x, y):
    u, v = FU(x, y); w = -v; s, n = SN(x, y); f, zf = borde(x)
    if y <= f or w < 6.2 and x > -36:
        if x > -30: return CALZ(u) if w > 0 else suelo_o(x, y)
        return max(altura_o(x, y), 0) if y < f-9 else zf+(altura_o(x, y)-zf)*suave(2, 9, f-y)
    az, r = polar(x, y); zl = lejos(x, y)
    if x < -150 or n > 120 or r > 175: return zl+(zf-zl)*suave(26, 4, y-f)*suave(-260, -150, x)
    if x > XL(y) and n < 30.6:   # lote de concreto, mas abajo que la vereda
        k, t = suave(9, 25, u), suave(24.5, 30.6, n); return ((-5.05-.05*(y-19))*(1-k)+min(CALZ(u), -4.4)*k)*(1-t)+piso_av(s)*t
    if n > 30.6: z = piso_av(s); return z+(zl-z)*suave(135, 175, r)
    p, zp = (float(np.interp(x, [c[0] for c in PIE], [c[k] for c in PIE])) for k in (1, 2)); t = (y-f)/(p-f); zg = -5.1-.012*(y-21) if x > -50 else -4.4-.012*(y-21); hoyo = noise.noise(Vector((x*.35, y*.35, 0)))*.10
    if t < 1: return zf-.35+(zp-zf+.35)*(1-(1-t)**1.6 if x > 0 else t+.12*math.sin(t*math.pi))+hoyo*2
    if -48 < x < -28.5 and y < arco(x): return zp                       # losa sin terminar, sobre su muro curvo
    return zg+(zp-zg)*suave(6, 0, y-p) if x < -50 else zg
def arco(x): return float(np.interp(x, (-48, -45, -42, -39, -36, -33.5, -31, -29, -28), (28.4, 28.3, 27.8, 26.9, 25.8, 24.6, 23.0, 21.0, 19.5)))
SUELO[0] = altura

# ---------- la calle de verdad, en 3D ----------
W_ = dict(v0=.06, v1=1.18, g=4.35, p1=4.81, r0=5.03, r1=5.58, s1=5.95, m1=6.15); LP = 3.13; U0 = 9.42      # anchos y largo de cada pano, en metros
rojo, conc, sard, asf = '#9b6557', '#a79f96', '#d2a03c', '#655c55'
UO = U0-LP*13     # hasta donde sigue en 3D la vereda del parque
def ZC(u, w): return CALZ(u)+float(np.interp(u, (-6, 8), (.10, .065)))*(min(max(w, 1.18), 4.35)-2.2)      # la pista cae un poco hacia el departamento
def calle(M, u0, u1, detalle=True, D=None, lados=(0, 1), pista=True):
    """las dos veredas en gradas, la pista, el muro celeste con la reja amarilla y, pasada la esquina, la baranda celeste"""
    q = lambda P, c: M.poli([(*PU(u, w)[:2], z) for u, w, z in P], c); r = random.Random(5); W = W_; ro, co, am, as_ = hx(rojo), hx(conc), hx(sard), hx(asf); cl = hx('#857c72'); FIN = -13.0   # la vereda de aca termina donde empiezan las gradas
    k0, k1 = math.floor((U0-u1)/LP), math.ceil((U0-u0)/LP)
    for k in range(k0, k1):
        b, a = min(u1, U0-LP*k), max(u0, U0-LP*(k+1))
        if b-a < .1: continue
        B0, A0 = U0-LP*k, U0-LP*(k+1); zb, za = CALZ(B0), CALZ(A0); g = .14   # cada losa es un poco mas plana que la calle: queda una grada en cada junta
        for lado in lados:
            if lado and B0 > U0+.1 or not lado and a < FIN-.1: continue
            wk = W['v1'] if not lado else W['p1']; b0 = ZC(0, wk)-CALZ(0); zl = lambda u, w, zb=zb, za=za, B0=B0, A0=A0, wk=wk, lado=lado: zb+(za-zb-g)*(B0-u)/(B0-A0)+(ZC(u, wk)-CALZ(u))+(.15 if not lado else .19)+g*.5+(.13*(w-wk) if lado else .03*(wk-w))
            losa = lambda a, b, w0, w1, e, c: q([(a, w0, zl(a, w0)+e), (b, w0, zl(b, w0)+e), (b, w1, zl(b, w1)+e), (a, w1, zl(a, w1)+e)], c)
            for w0, w1, c, e in ([(W['v1']-.17, W['v1'], am, .004), (W['v0'], W['v1']-.17, co, 0)] if not lado else [(W['p1'], W['p1']+.17, am, .004), (W['p1']+.17, W['s1'], co, 0)]): losa(a, b, w0, w1, e, c*r.uniform(.94, 1.05))
            q([(a, wk, ZC(a, wk)-.05), (b, wk, ZC(b, wk)-.05), (b, wk, zl(b, wk)+.004), (a, wk, zl(a, wk)+.004)], am*.85); wa, wb = (W['v0'], W['v1']) if not lado else (W['p1'], W['s1'])
            q([(a, wa, zl(a, wa)-.02), (a, wb, zl(a, wb)-.02), (a, wb, zl(a, wb)+g), (a, wa, zl(a, wa)+g)], co*.62)
            r0, r1 = (.47, .98) if not lado else (W['r0'], W['r1']); n = 14; m = .20; L = B0-A0-2*m   # panos rojos con ranuras
            for i in range(n):
                s, t = B0-m-L*i/n-.008, B0-m-L*(i+1)/n+.008; s, t = min(b, s), max(a, t)
                if s-t > .03: losa(t, s, r0, r1, .004, ro*r.uniform(.88, 1.12))
            s, t = min(b, B0-m+.01), max(a, A0+m-.01)
            if s-t > .05: losa(t, s, r0-.01, r1+.01, .002, ro*.45)
        if not pista: continue
        nb = max(1, round((b-a)/1.0)); cu = .46 if 1 in lados else 1.5     # cuneta; donde la vereda va en 3D sigue por debajo, para que no asome un hueco
        for i in range(nb):
            s, t = a+(b-a)*i/nb, a+(b-a)*(i+1)/nb; c = (as_ if s > -11.2 else cl)*r.uniform(.95, 1.05); w1 = W['g'] if s < U0 else W['g']+suave(U0, 11.2, s)*1.0; w2 = W['g'] if t <= U0 else W['g']+suave(U0, 11.2, t)*1.0; w0 = W['v1']; f = (B0+B0*7.3) % 1 < .3
            for e0, e1 in ((0, .5), (.5, 1)): q([(s, w0+(w1-w0)*e0, ZC(s, w0+(w1-w0)*e0)), (t, w0+(w2-w0)*e0, ZC(t, w0+(w2-w0)*e0)), (t, w0+(w2-w0)*e1, ZC(t, w0+(w2-w0)*e1)), (s, w0+(w1-w0)*e1, ZC(s, w0+(w1-w0)*e1))], c*r.uniform(.96, 1.03))
            q([(s, w1, ZC(s, w1)+.003), (t, w2, ZC(t, w2)+.003), (t, w2+cu, ZC(t, w2)+.02), (s, w1+cu, ZC(s, w1)+.02)], co*r.uniform(.98, 1.06))
        q([(a, W['v1'], ZC(a, 1.18)+.003), (a+.03, W['v1'], ZC(a, 1.18)+.003), (a+.03, W['p1'], ZC(a, 4.35)+.006), (a, W['p1'], ZC(a, 4.35)+.006)], as_*.45)
    for k in range(k0, k1):   # muro y reja
        b, a = min(u1, U0-LP*k), max(u0, U0-LP*(k+1))
        if k < 0 or b-a < LP*.6 or 1 not in lados: continue
        B0, A0 = U0-LP*k, U0-LP*(k+1); wm = (W['s1']+W['m1'])/2; h = lambda u: CALZ(u)+1.02; D = D or M; pano(D, PU(B0, wm)[:2], PU(A0, wm)[:2], h(B0-.6), h(A0-.6)-h(B0-.6))
        if k % 3 == 1: x, y, _ = PU(B0+.02, wm+.02); pilar(D, x, y, CALZ(B0)-.4, CALZ(B0)+2.62, math.atan2(DV[1], DV[0]), .34)
    if u1 > U0+1:   # pasada la esquina: vereda con triangulos rojos y grises, sardinel que se abre, baranda
        gr = hx('#656b70'); ws = lambda u: W['p1']+suave(U0, 11.2, u)*1.0; bd = lambda u: ws(u)+1.55; n = int((u1-U0)/2.35)+1; ro = hx('#8a625a')
        for i in range(n):
            a, b = U0+2.35*i, min(u1, U0+2.35*(i+1)); za, zb = CALZ(a)+.30, CALZ(b)+.30
            if b-a < .3: continue
            w = lambda u, t: ws(u)+.18+(1.37)*t; P = lambda u, t, e=0: (u, w(u, t), za+(zb-za)*(u-a)/(b-a)+e)
            q([P(a, 0), P(b, 0), P(b, 1), P(a, 1)], co*r.uniform(.96, 1.05)); q([(a, ws(a), za), (b, ws(b), zb), (b, ws(b)+.18, zb), (a, ws(a)+.18, za)], am*r.uniform(.94, 1.05)); q([(a, ws(a), za-.32), (b, ws(b), zb-.32), (b, ws(b), zb), (a, ws(a), za)], am*.85)
            a_, b_ = a+.12, b-.12; q([P(a_, .06, .004), P(b_, .06, .004), P(b_, .62, .004)], ro*r.uniform(.9, 1.1)); q([P(a_, .10, .005), P(b_, .66, .005), P(a_, .66, .005)], gr*r.uniform(.9, 1.1)); q([P(a, 0, .003), P(a+.03, 0, .003), P(a+.03, 1, .003), P(a, 1, .003)], co*.45)
            wb = 1.12; L = [PU(u, w(u, wb), CALZ(u)+.28) for u in (a, b)]; cinta3(M, L, .22, .06, co*.9); cel = hx('#7fa9bd')
            for u in (a+.12, b-.12): x, y, z = PU(u, w(u, wb), CALZ(u)+.32); barra(M, (x, y, z-.05), (x, y, z+.93), .055, cel)
            for e in (.30, .60, .92): barra(M, PU(a+.12, w(a+.12, wb), CALZ(a+.12)+.32+e), PU(b-.12, w(b-.12, wb), CALZ(b-.12)+.32+e), .045, cel, 5)
            q([(a, bd(a), za), (b, bd(b), zb), (b, bd(b)+.02, zb-.5), (a, bd(a)+.02, za-.5)], co*.55)
    if detalle:   # poste de concreto, base celeste, crucetas con aisladores y luminaria
        x, y = 6.93, 10.9; zb = CALZ(FU(x, y)[0])
        for z0, z1, r0, r1, c in ((zb-.2, zb+1.45, .172, .166, '#6fb0c6'), (zb+1.45, 8.55, .166, .115, '#b3ada3')): tubo(M, [(x, y, z0+(z1-z0)*i/8) for i in range(9)], [r0+(r1-r0)*i/8 for i in range(9)], c, 18, var=.03)
        d = np.array((-.40, -.92)); g = hx('#8b8986'); a = math.atan2(d[1], d[0])
        for z in (8.35, 7.60, 6.87): M.caja(x+d[0]*.55, y+d[1]*.55, z, 1.42, .07, .085, a, g); p = (x+d[0]*1.16, y+d[1]*1.16); tubo(M, [(*p, z+e) for e in (.08, .24, .25, .30, .36, .40, .46, .47)], [.012, .012, .07, .10, .085, .05, .045, .01], '#2b2623', 12, var=.05)
        M.caja(x+d[0]*.62, y+d[1]*.62, 6.9, .07, .05, 1.5, a, g); barra(M, (x, y, 6.2), (x+d[0]*.75, y+d[1]*.75, 6.88), .07, g)
        for z in (6.1, 4.25, 3.85): tubo(M, [(x, y, z), (x, y, z+.09)], [.178, .178], g*.8, 16)
        e = np.array((-.94, -.34)); tubo(M, [(x+e[0]*s, y+e[1]*s, z) for s, z in ((.20, 3.75), (.20, 4.25), (.24, 4.48), (.36, 4.64), (.55, 4.71), (.9, 4.69), (1.35, 4.62))], [.035]*7, g*1.1, 8, var=0); tubo(M, [(x+e[0]*s, y+e[1]*s, 4.60-.01*i) for i, s in enumerate((1.25, 1.4, 1.65, 1.95, 2.02))], [(.04, .03), (.10, .05), (.12, .06), (.10, .05), (.03, .02)], '#9da1a3', 10, var=.02)

def cables(M):
    P = [(6.47, 9.83, z) for z in (8.82, 8.07, 7.34)]
    for i, (x, y, z) in enumerate(P): cable(M, (x, y, z), (46, 37.5, z-.6), .9, .017); cable(M, (x, y, z), (-28.6, 3.6, z+3.3), .7, .017)
    cable(M, (6.9, 10.75, 3.95), (45, 22, 1.5), .5, .016); cable(M, (6.9, 10.75, 3.95), (-28.6, 3.6, 9.5), .8, .012)

# ---------- la ciudad ----------
def edificio(M, V, x, y, w, d, pisos, a, z=None, frente=None, lado='#a97f6e', banda=None, vidrio='#2a323a', hp=2.8, n=None, vh=1.35, vz=1.0, techo='#a9a297', pretil=.5, col=None, corrido=False):
    """edificio con su frente detallado: bandas entre pisos, ventanas corridas o separadas; a = rumbo del frente"""
    z = altura(x, y)-1 if z is None else z; H = hp*pisos; c, s = math.cos(a), math.sin(a); loc = lambda u, v: (x+c*u-s*v, y+s*u+c*v); f = -d/2; fr = hx(frente) if frente else hx(lado); M.caja(x, y, z-4, w, d, H+4, a, hx(lado), hx(techo)); M.caja(*loc(0, f-.04), z-4, w+.02, .12, H+4+pretil, a, fr); n = n or max(1, round(w/2.8))
    for v in (d/2-.1,): M.caja(*loc(0, v), z+H, w, .2, pretil, a, hx(lado))
    for u in (-w/2+.1, w/2-.1): M.caja(*loc(u, 0), z+H, .2, d, pretil, a, hx(lado))
    for k in range(pisos):
        z0 = z+hp*k
        if banda: M.caja(*loc(0, f-.16), z0+hp-.42, w+.1, .28, .42, a, hx(banda))
        if corrido: V.caja(*loc(0, f-.08), z0+vz, w*.94, .12, vh, a, hx(vidrio)*R_.uniform(.8, 1.2)); [M.caja(*loc(-w*.47+w*.94*i/(2*n), f-.13), z0+vz, .07, .08, vh, a, hx('#c9ccce')) for i in range(2*n+1)]; continue
        for i in range(n):
            u = -w/2+w*(i+.5)/n; ww = min(2.0, w/n-.7); M.caja(*loc(u, f-.09), z0+vz-.06, ww+.14, .10, vh+.12, a, hx('#d5d2ca') if frente else hx('#9f978c')); V.caja(*loc(u, f-.12), z0+vz, ww, .12, vh, a, hx(vidrio)*R_.uniform(.7, 1.5)); M.caja(*loc(u, f-.19), z0+vz, .05, .04, vh, a, hx('#c9ccce'))
    if col:
        for i in range(n+1): M.caja(*loc(-w/2+w*i/n, f-.12), z, .30, .26, H, a, hx(col))
    return z+H
def ciudad(M, V, D, P3):
    r = R_; HW = [(-80, 50, 40)]
    def en(az, rr, w, d, p, giro=0, **k): x, y = deaz(az, rr); HW.append((x, y, max(w, d)*.62)); return x, y, az*GRAD+giro, edificio(M, V, x, y, w, d, p, az*GRAD+giro, **k)
    lad = '#a57a69'
    # frente a la plaza: los de cinco pisos, la esquina naranja y las casas comerciales
    en(6.6, 116, 7.6, 11, 5, -.16, lado='#99705f', vidrio='#33404d', banda='#7d6a60', n=3); x, y, a, zt = en(10.8, 118, 7.6, 11, 5, -.16, lado='#8d877e', frente='#8f8a82', banda='#a39c91', n=2, corrido=True); M.caja(*deaz(8.6, 113), zt, 3.4, 3, 2.2, a, '#7b8d92'); M.caja(*deaz(9.2, 112.5), zt+2.2, 3.8, 3.4, .5, a, '#4aa6a2')
    en(14.6, 113, 6.8, 9, 2, -.1, frente='#dba66c', lado='#cfc5b4', banda='#ece4d4', n=2)
    en(-5.6, 107, 11.5, 10, 3, .25, frente='#d9a551', lado='#c7a26a', banda='#e6d5ae', n=4, vidrio='#3a4650'); en(-10.6, 108, 7, 10, 3, .2, frente='#9d9590', lado=lad, banda='#b04a44', n=2, corrido=True)
    x, y, a, zt = en(-15.6, 108, 13, 10, 3, .15, frente='#d3cfae', lado='#b7b093', banda='#ddd9bf', n=4, corrido=True); q = deaz(-12.6, 112); tubo(M, [(q[0]+math.cos(t)*2.6*(-1 if k else 1), q[1], zt+.2) for k in (0,) for t in np.linspace(0, math.pi, 3)], [.1]*3, '#2fa9a4', 6); tubo(M, [(*q, zt), (*q, zt+1.0), (*q, zt+1.9), (*q, zt+2.4)], [3.0, 2.8, 1.8, .2], '#4aa6a2', 18)
    en(2.4, 152, 9, 9, 3, 0, frente='#e2ded6', lado='#cdc7bb', n=3); en(-1.4, 150, 8, 9, 2, 0, frente='#d9d5cb', lado=lad, n=3)
    # hilera de la calle de tierra, a la izquierda
    def casa_c(x, y, w, d, p, a, **k): HW.append((x, y, max(w, d)*.6)); return edificio(M, V, x, y, w, d, p, a, **k)
    al = math.atan2(-6.9, 23)   # la hilera mira hacia la plaza
    fr = lambda t: (47.6-15.4*t, 31.4+24.5*t); aw = math.pi/2+.56+math.pi
    aw = math.atan2(24.5, -15.4)+math.pi   # rumbo del frente, que da a la calle de tierra
    def fila(t, w, d, p, **k): x, y = fr(t); nx, ny = .847, .532; x, y = x+nx*d/2, y+ny*d/2; HW.append((x, y, max(w, d)*.6)); return (x, y, edificio(M, V, x, y, w, d, p, aw, z=altura(*fr(t)), **k))
    x, y, zt = fila(.10, 9.5, 5.5, 1, frente='#d5d1c6', lado='#cdc8bc', n=2, hp=2.4, vh=.01, pretil=.9); techo2(M, x, y, 9.8, 5.8, zt+.2, aw, 1.3, hx('#a2705c'), .3)
    x, y, zt = fila(.43, 7.6, 9, 2, frente='#59575a', lado='#8d7f76', banda='#6b5f5c', n=2, corrido=True, hp=2.7); M.caja(x, y, zt+.5, 8.2, 9.6, .14, aw, '#c9b878'); q = fr(.43); M.caja(q[0]-.2, q[1]-.1, altura(*q), 7.2, .5, 2.2, aw, '#9b3f47')
    x, y, zt = fila(.76, 8.2, 9, 4, frente='#dfdcd3', lado=lad, banda='#e6e3da', n=2, corrido=True, hp=2.7, vh=1.5); M.caja(x, y, zt+.5, 9.2, 10, .18, aw, '#b0444a'); q = fr(.76); [M.caja(q[0]+e*-.533-.3, q[1]+e*.847-.2, altura(*q), 2.9, .3, 2.3, aw, '#6b4433') for e in (-2.1, 2.1)]
    fila(1.06, 6, 8, 2, frente='#dac8a4', lado='#b98a78', n=2); x, y, zt = fila(1.62, 8.6, 9, 3, frente='#a39b94', lado='#97857a', banda='#b8b1a7', n=2, hp=2.6); M.caja(x, y, zt+1.9, 6, 6, .12, aw, '#b0544a'); fila(2.2, 9, 7, 1, frente='#e0dcd2', lado='#d2ccc0', n=2, hp=3)
    for x, y in ((49.5, 27.5), (54, 22.5)): M.caja(x, y, altura(x, y)-1, 7.6, .3, 3.2, -.84, '#cfcbc0')
    # detras de la hilera: ladrillo grande, el blanco largo, el hotel negro
    en(-45.6, 66, 17, 12, 4, .15, lado='#9b6f5f', n=1, vh=.02, z=-7); en(-52.5, 60, 9, 11, 4, 0, frente='#c0b7a9', lado='#93695a', banda='#cfc8bc', n=2, corrido=True, z=-7); en(-35.4, 98, 11.5, 12, 7, .1, lado='#9a6e5e', n=2, vh=.8, z=-8); en(-30.8, 92, 6, 9, 4, 0, lado='#a39d92', n=2)
    en(-46.2, 152, 23, 12, 4, .2, frente='#e4e4e0', lado='#d5d4cf', n=6, corrido=True, z=-8, vh=1.5); en(-55.9, 250, 18.5, 15, 10, .15, frente='#33393e', lado='#d9d9d4', banda='#d9d9d4', vidrio='#1c242b', n=4, corrido=True, z=-6, vh=1.7); en(-54.6, 244, 13, 6, 4, .15, frente='#e8e7e2', lado='#dedcd5', n=1, vh=.01, z=-7)
    en(-20.6, 172, 13, 11, 6, 0, lado='#a4796a', n=3, vh=1.0); en(-17, 158, 7.5, 9, 6, .1, frente='#d5c98f', lado='#b08c78', n=2); en(-9.3, 170, 13, 10, 4, 0, lado='#ad8574', n=4)
    # torres y edificios de la derecha
    x, y, a, zt = en(29.9, 279, 13.5, 13, 11, -.1, frente='#8f8f8c', lado='#96948f', n=1, vh=.01, z=-4); en(27.6, 276, 6.5, 12, 11, -.1, frente='#c9c2c0', lado='#b9a9a9', banda='#c79aa6', n=2, z=-4); x, y, a, zt = en(57.6, 266, 13, 12, 12, -.35, frente='#e1e4df', lado='#55695d', banda='#55695d', n=4, z=-6, hp=2.85); M.caja(x, y, zt, 4, 4, 3, a, '#dfe0db')
    x, y, a, zt = en(60.5, 206, 9.5, 11, 5, -.15, frente='#26292e', lado='#8b6456', banda='#d5d3cf', n=3, corrido=True, z=-1, hp=3.0, vidrio='#1d242c'); c, s = math.cos(a), math.sin(a); [M.caja(x+c*u+s*5.8, y+s*u-c*5.8, -2, w_, .5, 18, a, '#c23a3a') for u, w_ in ((-4.6, .6), (4.6, .6))]; M.caja(x+s*5.8, y-c*5.8, zt-.2, 9.8, .6, 1.3, a, '#c23a3a')
    en(63.6, 204, 8, 11, 5, -.1, lado='#95705f', n=3, vh=.02, z=-1, hp=3); en(67.0, 200, 19, 12, 5, -.1, lado='#a37d6c', frente='#a08d80', banda='#b9afa2', n=6, corrido=True, z=-1, hp=3.1, col='#a89d90'); en(71.6, 190, 12, 11, 4, -.1, lado='#a4806f', frente='#a69488', banda='#b5aa9c', n=4, corrido=True, z=1, hp=3.1); en(75.2, 186, 13, 11, 4, -.1, lado='#9d7463', n=2, vh=.5, z=2, hp=3.2)
    q = deaz(64.8, 222); a = 64.8*GRAD; c, s = math.cos(a), math.sin(a); n = 12; L = [(q[0]+c*7.5*math.cos(t), q[1]+s*7.5*math.cos(t), 15+4.4*math.sin(t)) for t in np.linspace(0, math.pi, n)]; b = np.array((-s, c, 0))*16; [M.add([p, o, tuple(np.array(o)+b), tuple(np.array(p)+b)], [(0, 1, 2, 3)], hx('#c0444a')*r.uniform(.9, 1.05)) for p, o in zip(L, L[1:])]; M.poli(L, '#d4bd4a')
    en(82.4, 151, 6.4, 9, 3, 0, frente='#e9ebea', lado='#cfcdc6', banda='#4db3b5', n=2, z=4.0); en(85.4, 149, 9, 10, 3, 0, frente='#e4e4e2', lado='#cdc9c1', n=3, z=4.6, hp=3.0); en(86, 200, 14, 11, 5, 0, lado='#a57d6c', n=4, z=14); en(79.5, 206, 16, 11, 3, -.1, lado='#a47a68', n=5, z=15); en(73.6, 262, 15, 11, 4, 0, lado='#9c7362', n=5, z=21); en(78.4, 236, 11, 10, 3, 0, frente='#7fc4c6', lado='#a5806f', n=3, z=26); en(70.2, 270, 9, 9, 3, 0, frente='#e2e2dd', lado='#c9c4ba', n=3, z=14)
    # colegio, esquina con mural y casas bajas a lo largo de la avenida
    q = [(-60.5, 101), (-61.5, 118), (-64, 150), (-71, 192)]; [M.add([(*a_, -8), (*b_, -8), (*b_, -5.0), (*a_, -5.0)], [(0, 1, 2, 3)], '#e3e0d8') for a_, b_ in zip(q, q[1:])]
    for (x, y, w, d, a), cs in zip(((-84, 150, 34, 8, .35), (-78, 186, 30, 8, .1), (-104, 168, 40, 8, .4), (-72, 128, 10, 6, .2)), (('#d2ccbd', '#6a7596', '#d2ccbd'), ('#d2ccbd', '#7c6c90', '#c4ae66'), ('#d2ccbd', '#a8685c', '#d2ccbd'), ('#7c6c90', '#c4ae66', '#d2ccbd'))):
        z = altura(x, y); HW.append((x, y, w*.5)); c, s = math.cos(a), math.sin(a); [M.caja(x+c*w*(k+.5-3)/6, y+s*w*(k+.5-3)/6, z-.5, w/6, d, 3.7, a, cs[k % 3]) for k in range(6)]; techo2(M, x, y, d, w, z+3.1, a+math.pi/2, 1.2, hx('#b9bfc0'), .7)
    for x, y, a in ((-90, 135, .3), (-120, 190, .3)): M.caja(x, y, altura(x, y)-.3, 26, 14, .45, a, '#4f8a63')
    for x, y, w, d, p, f, l in ((-73, 97, 15, 8, 1, '#dcd7cb', '#c9b9a8'), (-88, 106, 17, 9, 2, None, '#a9806e'), (-104, 116, 14, 9, 2, '#d8c08a', '#b08b78'), (-120, 126, 16, 9, 2, None, '#a37a69')): casa_c(x, y, w, d, p, math.atan2(.62, -.78)+math.pi, frente=f, lado=l, n=5, z=altura(x, y), hp=3.2)
    rr = 70   # manzanas detras de la hilera de la izquierda
    while rr < 158:
        az = -100+r.random()*3
        while az < -34:
            w = r.uniform(6.5, 11); da = math.degrees(w/rr); x, y = deaz(az+da/2, rr+r.uniform(-3, 3))
            if r.random() < .84 and w and FU(x, y)[1] < -13 and all(math.hypot(x-p, y-o) > q_+w*.5 for p, o, q_ in HW): casa(M, V, x, y, w*.97, r.uniform(7, 10), r.choice((2, 2, 3, 3, 4)) if rr > 100 else r.choice((1, 2, 2, 3)), (az+da/2)*GRAD+r.uniform(-.25, .25), r.choice(PINT) if r.random() < .5 else None)
            az += da+r.choice((0, 0, .5, 3.0))
        rr += 12.5
    # ladera poblada y ciudad al fondo
    rr = 158
    while rr < 505:
        az = -92+r.random()*3
        while az < 118:
            w = r.uniform(6.5, 12); da = math.degrees(w/rr); x, y = deaz(az+da/2, rr+r.uniform(-4, 4)); a_ = az+da/2; k = suave(490, 320, rr)
            if a_ < 14: den = .90*k+.06
            elif a_ < 58: den = .62*suave(180, 230, rr)*suave(480, 330, rr)*(.4 if 38 < a_ < 50 and rr < 260 else 1)
            elif a_ < 100: den = (.86*k+.03)*suave(188, 212, rr)
            else: den = 0
            if a_ < -28: den = .75
            if y > 60 and x > -170 and 20 < a_ < 62 and rr < 190: den = 0
            if r.random() < den and altura(x, y) < OJO[2]+rr*math.tan(float(np.interp(a_, (55, 80, 86, 92, 100, 120), (20, 7.5, 8, 9, 9.5, 9)))*GRAD) and all(math.hypot(x-p, y-o) > q_+w*.5 for p, o, q_ in HW): casa(M, V, x, y, w*.97, r.uniform(7, 11), r.choice((1, 1, 2, 2, 2, 3, 3, 4) if rr > 200 else (2, 2, 3, 3, 4)), a_*GRAD+r.uniform(-.25, .25), r.choice(PINT) if r.random() < (.5 if a_ > 14 and a_ < 58 else .38) else None)
            az += da+r.choice((0, 0, .1, .8, 2.0))*(160/rr)
        rr += 12.5+rr*.012
    # en la cumbre: la torre gris con su base clara; edificio de cupula roja
    x, y = deaz(-16.9, 486); z = altura(x, y); M.caja(x, y, z-3, 5, 5, 21, .3, '#5f5a56'); x, y = deaz(-19, 486); M.caja(x, y, altura(x, y)-3, 32, 14, 9, .3, '#c9c6bd'); x, y = deaz(7.9, 400); z = altura(x, y); M.caja(x, y, z-3, 8, 8, 22, .1, '#86786f'); tubo(M, [(x, y, z+19), (x, y, z+21.5), (x, y, z+23)], [4.4, 3.8, .5], '#b0393c', 14)
    # arboles: la avenida, el parque y la ladera
    ar = lambda x, y, h, q, t='verde', d=1.0: arbol(x, y, altura(x, y), h, q, t, d, M)
    ar(-66, 70, 5.0, 3.6, 'verde', 1.6); ar(-74.5, 67.5, 5.6, 3.6, 'verde', 1.6); ar(29.6, 46.6, 15.5, 4.0, 'euca', 2.2); ar(31.2, 64, 11.5, 2.7, 'pino', 1.5); ar(28.6, 70, 10, 2.4, 'pino', 1.4); ar(-38.9, 7.6, 15.0, 4.3, 'pino', 2.6)
    for az, q, h in ((57.5, 128, 7), (59, 140, 8), (56, 150, 8), (54.6, 163, 8), (57.6, 176, 9), (53.6, 185, 8), (55.4, 200, 9), (52.2, 176, 7), (61.3, 180, 12), (50.8, 210, 8), (34.0, 262, 14), (36.2, 250, 13), (32.8, 232, 12), (40.2, 236, 9), (25, 262, 10), (-26, 128, 9), (-24.6, 134, 11)): ar(*deaz(az, q), h, h*.42, r.choice(('verde', 'verde', 'euca')), 1.0)
    for i in range(420):
        az, q = r.uniform(-85, 108), r.uniform(165, 480); x, y = deaz(az, q)
        if az > 14 and r.random() < .45: continue
        h = r.uniform(2.5, 7.5); n = 170; t = RN.random(n); a = RN.random(n)*6.283; k = h*.32*np.sin(np.clip(t*2.8+.3, 0, 3.1))*RN.random(n)**.4; hojas(np.column_stack([x+np.cos(a)*k, y+np.sin(a)*k, altura(x, y)+t*h]), .55, ('#4c5a38', '#5a6640', '#414f32'), var=.25)
    for x, y, h, cel in ((29.6, 39.6, 9, 0), (31.8, 38.6, 8.5, 0), (40.6, 35.6, 8, 0), (45.4, 30.6, 8, 0), (-6.7, 53.7, 7.4, 1), (-30, 68, 7.4, 0), (-40, 76, 7.4, 0), (2, 96, 8, 0), (-64, 82, 8, 0), (-58, 78, 8, 0), (24, 60, 4.5, 1), (18, 74, 4.5, 1), (12, 60, 4.5, 1)): barra(P3, (x, y, altura(x, y)-.3), (x, y, altura(x, y)+h), .22 if not cel else .12, '#a9a49b' if not cel else '#5f7f98')
def barrio():
    M, V, D = Masa(), Masa(), Masa(); import parque
    fuera = lambda x, y: (x > -31 and -FU(x, y)[1] < 6.05) or y < borde(x)[0]-.5
    parque.suelo(altura, arco, fuera, XL); P3 = Masa(); parque.parque(M, V, D, P3, altura, arco); ciudad(M, V, D, P3)
    # terreno lejano (malla polar): pasto, tierra y el corte rojizo del cerro
    G = Masa(); RR = np.concatenate([np.arange(20, 160, 4), np.arange(160, 560, 7), np.arange(560, 1700, 20)]); AZ = np.concatenate([np.arange(-104, 2, .7), np.arange(2, 74, .3), np.arange(74, 128.1, .7)]); seco, verde, tie, roca = hx('#5f5340'), hx('#505334'), hx('#6a5b50'), hx('#553a2f'); VV = []; CC = []
    COR = [(27.5, 3.6, 7.2), (29, 3.6, 7.6), (31, 3.4, 8.0), (34, 3.0, 8.2), (36.5, 2.8, 7.4), (39, 2.6, 6.6), (43, 2.2, 6.3), (46, 2.2, 6.4), (48.5, 2.2, 5.0), (50.5, 2.3, 3.0)]
    for q in RR:
        for az in AZ:
            x, y = deaz(az, q); z = altura(x, y); el = math.degrees(math.atan2(z-OJO[2], q)); VV.append((x, y, z)); n1 = noise.noise(Vector((x*.05, y*.05, 7))); n2 = noise.noise(Vector((x*.010, y*.010, 2))); c = tie*(1+.2*n1)
            if q > 175: n3 = noise.noise(Vector((x*.022, y*.022, 11))); n4 = noise.noise(Vector((az*1.1, q*.0022, 4))); k = suave(-.35, .4, n2+.5*n1+.5*n3); c = seco*(1-k)+verde*k; c = c*(1+.22*n1+.30*n3-.28*max(0, n4))
            if q > 430 and 27 < az < 51: lo, hi = (float(np.interp(az, [e[0] for e in COR], [e[j] for e in COR])) for j in (1, 2)); k = suave(lo-.3, lo+.3, el+.6*n2)*suave(hi+.15, hi-.35, el); k *= .8; c = c*(1-k)+roca*(1+.8*noise.noise(Vector((az*2.2, q*.003, 1)))+.5*noise.noise(Vector((az*6, q*.006, 1)))+.25*n1)*k
            CC.append(np.clip(c, 0, 1))
    na = len(AZ); F = [(i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j) for i in range(len(RR)-1) for j in range(na-1)]; cen = lambda f: ((VV[f[0]][0]+VV[f[2]][0])/2, (VV[f[0]][1]+VV[f[2]][1])/2)
    dentro = lambda x, y: -79.5 < x < 49.5 and 5.5 < y < 119.5; F = [f for f in F if not dentro(*cen(f)) and not (cen(f)[1] < 12 and -60 < cen(f)[0] < 49.5) and not (cen(f)[1] < borde(cen(f)[0])[0] and cen(f)[0] > -160 and cen(f)[1] > -60)]; CC = np.array(CC); G.add(VV, F, np.array([CC[list(f)].mean(0) for f in F])); G.sale(mat_b('v_tierra', .10, .07, fino=1.1, bruma=9000), suave_=True)
    K = Masa()   # la avenida sigue hacia el oeste; sierra azulada al fondo, a la izquierda
    P = [(-68, 84), (-90, 98), (-120, 121), (-160, 152), (-230, 210)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = int(math.dist((x0, y0), (x1, y1))/4); d = np.array((y1-y0, x0-x1)); d = d/np.linalg.norm(d)*7
        for i in range(n): p, q = [np.array((x0+(x1-x0)*t, y0+(y1-y0)*t)) for t in (i/n, (i+1)/n)]; K.poli([(*e, altura(*e)+.15) for e in (p+d, q+d, q-d, p-d)], hx('#9f978e')*R_.uniform(.97, 1.03))
    K.sale(mat_b('v_tierra', .10, .07, fino=1.1, bruma=4200)); K = Masa(); A_ = np.arange(-110, 16, 1.0); E_ = [1.5+.5*math.sin(a*.21)+.35*math.sin(a*.55+1)+.2*math.sin(a*1.3) for a in A_]
    K.add([(*deaz(a, 5200), z) for a, e in zip(A_, E_) for z in (-300, 5200*math.tan(e*GRAD))], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(len(A_)-1)], '#6d7a72'); K.sale(mat_b('v_sierra', .1, .004, bruma=4200))
    # hierba del talud
    def hier(n, f, lado, cs, v=.35): hojas(np.array([f() for _ in range(n)]), lado, cs, 1.0, v, .22, ancho=.075)
    def talud():
        while 1:
            x = R_.uniform(-34, 8); f = R_.random(); a, b = FP((x+1)/DV[0], -6.4)[1], float(np.interp(x, [c[0] for c in PIE], [c[1] for c in PIE])); y = a+(b-a)*f
            if x < -2 or f < .5 and R_.random() < .6: return x, y, altura(x, y)+.03
    hier(70000, talud, .13, ('#7f8a45', '#8f8f4c', '#6d7a3a', '#a39a5c', '#9a8f58'))
    oeste(M, V, D, P3, hier); M.sale(mat_b('v_masa', .07, .45, fino=3.5)); V.sale(mat_b('v_vidrio', .05, .5, brillo=.30)); mc = mat_b('v_calle', .10, .9, bruma=0, fino=9)
    N = Masa(); calle(N, -4, 26); parque.cerca_lote(N, altura, 0, 3); N.sale(mc, 'calle'); N = Masa(); cables(N); N.sale(mc, 'calle', cuarto=1)     # cuarto 1: los cables comparten un solo pedacito de la textura
    calle(P3, UO, -4, False, lados=(1,), pista=False); P3.sale(mc, 'calle', cuarto=2)     # la vereda del parque sigue en 3D cuesta arriba, para que la reja no salga ondulada desde las ventanas del costado
    N = Masa(); calle(N, -46, UO, False, D); calle(N, UO, -4, False, lados=(0,)); calle(N, 26, 48, False, D); N.sale(mc, 'calle_o'); D.sale(mat_b('v_masa', .07, .45, fino=3.5), 'fino'); BULTO.sale(mat_b('v_masa', .07, .45, fino=3.5), 'bulto').hide_render = True

# ---------- costado oeste: lote verde, muro con baranda, calle de arriba con sus casas de teja, ladera ----------
MURO = [(-12.7, .05, 1.35), (-13.8, .05, 1.75), (-15.2, .10, 2.45), (-16.6, .20, 3.05), (-18.0, .7, 3.6), (-19.0, 1.6, 3.9), (-19.0, 2.8, 4.05), (-18.0, 3.8, 4.15), (-16.4, 4.6, 4.2), (-14.9, 5.3, 4.22), (-13.4, 6.1, 4.25), (-11.7, 6.75, 4.28), (-9.7, 7.2, 4.32), (-7.6, 7.35, 4.35), (-5.4, 7.35, 4.38), (-3.2, 7.2, 4.4), (.7, 6.9, 4.45)]   # u, v (hacia atras), altura del borde
def zu(x): return float(np.interp(x, (-70, -57, -40, -32, -26, -18, -10, 2), (8.6, 7.4, 5.5, 4.75, 4.35, 4.25, 4.3, 4.45)))   # calle de arriba
def cruce(u, v, x): f = suave(-2.2, 2.6, v); return ZC(u, -v)*(1-f)+zu(x)*f      # donde se juntan las dos calles
def suelo_o(x, y):
    """terreno del lote: sube desde la vereda hacia el muro"""
    u, v = FU(x, y); return CALZ(u)+.10+max(0, v+.05)*.215+.12*noise.noise(Vector((x*.5, y*.5, 3)))+.05*noise.noise(Vector((x*1.9, y*1.9, 1)))+float(np.interp(u, (-19, -18, -15.2, -13.8, -12.7), (1.75, 1.5, .78, .35, 0)))*suave(5.0, 1.4, v)-.10
TRAZOS = [[[(.9, .82), (.55, 1.0), (.15, .8), (.25, .55), (.75, .45), (.88, .2), (.5, 0), (.08, .16)]], [[(.0, 0), (.42, 1.0), (.55, 1.0), (1.0, 0)], [(.22, .36), (.8, .36)]], [[(.1, 0), (.12, 1.0), (.7, .95), (.82, .72), (.6, .5), (.15, .48)], [(.45, .48), (.95, 0)]], [[(.92, .95), (.12, .95), (.08, .04), (.95, .06)], [(.1, .5), (.72, .54)]], [[(.08, 1.0), (.1, .25), (.4, 0), (.78, .2), (.85, 1.0)]], [[(.1, 1.0), (.12, 0)], [(.9, 1.0), (.2, .48), (.95, .02)]]]
def graffiti(M, W, s0, zc, w, h, relleno, borde_, letras, sem, halo='#a9ccd2'):
    """letras infladas y abstractas, de trazo grueso: W(s, z, e) lleva a un punto del muro, e = cuanto sobresale"""
    r = random.Random(sem); rel, bor = hx(relleno), hx(borde_); m = w/len(letras); N = 14
    def disco(x, z, q, e, c): M.poli([W(x+math.cos(t)*q, z+math.sin(t)*q, e) for t in np.linspace(0, 2*math.pi, N, endpoint=False)], c)
    def trazo(P, g, e, c, o=(0, 0)):
        P = np.array(P)+o; Q = [P[0]]
        for a, b in zip(P, P[1:]): n = max(2, int(np.linalg.norm(b-a)/.06)); Q += [a+(b-a)*k/n for k in range(1, n+1)]
        for k in range(2): Q = [Q[0]]+[(Q[i-1]+2*Q[i]+Q[i+1])/4 for i in range(1, len(Q)-1)]+[Q[-1]]
        for i, p in enumerate(Q): disco(p[0], p[1], g/2*(1+.12*math.sin(i*.7)), e+i*2e-5, c)
    L = [[[(s0+w-m*(i+.08)-x*m*.92, zc-h/2+h*z+r.uniform(-.05, .05)+.10*math.sin(i*2+sem)) for x, z in t] for t in TRAZOS[k]] for i, k in enumerate(letras)]
    for g, e, c in ((m*.80, .008, hx(halo)), (m*.52, .012, bor)): [trazo(t, g, e, c) for l in L for t in l]
    for i, l in enumerate(L):
        [trazo(t, m*.47, .016+.004*i, bor) for t in l]; [trazo(t, m*.36, .018+.004*i, rel*r.uniform(.92, 1.06)) for t in l]; [trazo(t[:len(t)//2+1], m*.06, .0195+.004*i, rel*1.5+.04, (-m*.06, m*.07)) for t in l]
def oeste(M, V, D, P3, hier):
    r = R_; G = Masa(); X = np.arange(-21, .01, .3); Y = np.arange(-7.6, 6, .3); WL = [(*FP(u, v), z) for u, v, z in MURO]; pol = [(p[0], p[1]) for p in WL]+[(.4, -7), (.4, 6)]+[PU(1, .02)[:2]]
    def dentro(x, y, L=[tuple(PU(u, 0)[:2]) for u in (.8, -4, -8, -12.7)]+[(p[0], p[1]) for p in WL]):
        c = False
        for (x0, y0), (x1, y1) in zip(L, L[1:]+L[:1]):
            if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0: c = not c
        return c
    VV, CC = [], []
    for x in X:
        for y in Y:
            VV.append((x, y, suelo_o(x, y))); n1 = noise.noise(Vector((x*.45, y*.45, 1))); n2 = noise.noise(Vector((x*1.7, y*1.7, 4))); k = suave(-.25, .30, n1+.3*n2+.12); q = suave(3.0, 5.5, FU(x, y)[1])*suave(-6, -11, x); CC.append((hx('#6b5e50')*(1-k)+hx('#4c5a2b')*k)*(1-q*.6)+hx('#8d7f70')*q*.6*(1+.4*n2))
    ny = len(Y); F = [(i*ny+j, i*ny+j+1, (i+1)*ny+j+1, (i+1)*ny+j) for i in range(len(X)-1) for j in range(ny-1) if FU(X[i], Y[j])[1] > -.25]; CC = np.array(CC); G.add(VV, F, np.array([CC[list(f)].mean(0) for f in F])); G.sale(mat_b('v_tierra2', .14, .8, bruma=0, fino=6), suave_=True)
    def lote():
        while 1:
            x, y = r.uniform(-19, -.1), r.uniform(-6.6, 4.9)
            if dentro(x, y): return x, y, suelo_o(x, y)+.03
    def verdeo():
        while 1:
            x, y, z = lote()
            if noise.noise(Vector((x*.45, y*.45, 1)))+.12 > r.uniform(-.3, .25): return x, y, z
    hier(130000, verdeo, .085, ('#6a7f3c', '#5a7034', '#7a8c46', '#4f632e', '#888f4e')); hier(16000, lote, .15, ('#a7996a', '#b3a578', '#8f8558'))
    for i in range(150):   # matas: verde oscuro junto al muro, retama con flores, paja seca, pasto alto
        x, y, z = lote(); v = FU(x, y)[1]; t = 'o' if v > r.uniform(1.8, 4.5) or i % 7 == 0 else 'fpg'[i % 3]
        h = r.uniform(.45, 1.2) if t == 'o' else r.uniform(.25, .65); n = int(1500*h*(1.5 if t == 'o' else .7)); q = RN.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q *= RN.random(n)[:, None]**.4; P = np.array((x, y, z+h*.42))+q*(h*.62, h*.62, h*.5)
        if t == 'g': hojas(P*(1, 1, .8)+(0, 0, z*.2), .12, ('#687d3b', '#788a45', '#54682f'), 1, .45, .2, ancho=.07); continue
        if t == 'p': hojas(P, .13, ('#a59a68', '#8d8558', '#b8ab7c'), 1, .5, .2, ancho=.06); continue
        hojas(P, .032, r.choice((('#506442', '#5e724b', '#425338', '#6a7b51'), ('#56673c', '#677846', '#475732', '#768150'))) if t == 'o' else ('#566d30', '#677d3a', '#475e2a'), 1.2, var=.28)
        if t == 'f': k = RN.random(n) < .06; hojas(P[k]+(0, 0, .10), .030, ('#e6c52e', '#f0d548'), var=.1)
    # muro, su borde y la baranda de dos tubos
    con = hx('#9d968c'); cel = hx('#74afc6'); S = [0]; [S.append(S[-1]+math.dist(a[:2], b[:2])) for a, b in zip(WL, WL[1:])]; dn = np.arange(0, S[-1]+.01, .5); PT = [tuple(float(np.interp(s, S, [p[k] for p in WL])) for k in range(3)) for s in dn]
    for a, b in zip(PT, PT[1:]):
        c = con*r.uniform(.95, 1.04)
        for k in range(4): z0a, z1a, z0b, z1b = [lo+(hi-lo)*e for lo, hi in ((suelo_o(*a[:2])-.8, a[2]), (suelo_o(*b[:2])-.8, b[2])) for e in (k/4, (k+1)/4)]; M.poli([(*a[:2], z0a), (*b[:2], z0b), (*b[:2], z1b), (*a[:2], z1a)], c*(1.0-.05*(3-k))*r.uniform(.96, 1.03))
    cinta3(M, [(p[0], p[1], p[2]-.02) for p in PT], .22, .05, '#9c958a')
    for e in (.52, 1.0): tubo(D, [(p[0], p[1], p[2]+.04+e) for p in PT], [.028]*len(PT), cel, 7, var=0)
    for i in range(0, len(PT), 4): p = PT[i]; barra(D, (*p[:2], p[2]), (*p[:2], p[2]+1.04), .055, cel)
    def W(s, z, e):   # s = metros desde el extremo este, z = metros bajo el borde
        q = S[-1]-s; x, y, zt = [float(np.interp(q, S, [p[k] for p in WL])) for k in range(3)]; x1, y1 = [float(np.interp(q+.3, S, [p[k] for p in WL])) for k in range(2)]; dx, dy = x1-x, y1-y; n = math.hypot(dx, dy) or 1; return x-dy/n*e, y+dx/n*e, zt+z
    graffiti(M, W, 11.0, -1.0, 3.3, 1.05, '#d3d8d6', '#22262b', (3, 4, 2, 5), 3); graffiti(M, W, 7.3, -1.12, 3.3, 1.2, '#6f9c84', '#1f2326', (0, 1, 2), 8, '#b9beb8'); graffiti(M, W, 3.2, -1.1, 3.3, 1.1, '#56749e', '#1f2326', (4, 2, 0), 12, '#b4bcc4')
    for i in range(3): P = [(14.9+i*.42+.17*math.cos(t), -.75+.24*math.sin(t*1.5+i)) for t in np.linspace(0, 5, 14)]; [M.poli([W(a, b-.02, .015), W(c, d-.02, .015), W(c, d+.02, .015), W(a, b+.02, .015)], '#6d6a60') for (a, b), (c, d) in zip(P, P[1:])]
    zc = suelo_o(-3.5, 2.3); [M.caja(-3.5+a*.42, 2.3+b*.34, zc-.3, w, d_, .55, 0, '#9d9588') for a, b, w, d_ in ((1, 0, .14, .82), (-1, 0, .14, .82), (0, 1, .98, .14), (0, -1, .98, .14))]; M.caja(-3.5, 2.3, zc-.3, .8, .6, .32, 0, '#23251f')
    UU = np.arange(-62, -18.4, .8); VV_ = np.concatenate([np.arange(-4.35, 4.4, .55), [4.5, 4.52, 4.68, 4.70, 6.6]]); X_ = Masa()   # cruce de las dos calles, con su vereda
    zq = lambda u, v: cruce(u, min(v, 4.5), FP(u, v)[0])+(.16 if v > 4.51 else 0); co_ = [hx('#857c72')]*(len(VV_)-5)+[hx(sard)*.85, hx(sard), hx(sard), hx('#a49c92')]
    for i, u in enumerate(UU[:-1]):
        for j, v in enumerate(VV_[:-1]):
            if u > -20.8 and v > .5 and j < len(VV_)-5: 
                if v < 5 and FP(u, v)[0] > -19.4: continue
            X_.poli([(*FP(a, b), zq(a, b)) for a, b in ((u, v), (u+.8, v), (u+.8, VV_[j+1]), (u, VV_[j+1]))], co_[min(j, len(co_)-1)]*(1+.12*noise.noise(Vector((u*.4, v*.4, 5)))))
    X_.sale(mat_b('v_calle', .10, .9, bruma=0, fino=9))
    for i in range(9):   # gradas de la vereda que suben pegadas a la baranda
        u = -13.3-.62*i; zt = float(np.interp(u, (-19, -18, -16.6, -15.2, -13.8, -12.7), (3.75, 3.5, 2.95, 2.35, 1.68, 1.28)))-.06; at_ = math.atan2(DV[1], DV[0]); q = PU(u, .50); M.caja(q[0], q[1], zt-1.6, .63, 1.0, 1.6, at_, hx(rojo)*r.uniform(.9, 1.1), hx(rojo)*r.uniform(.95, 1.15)); q = PU(u, 1.09); zk = min(zt, ZC(u, 1.18)+.32+.05*i); M.caja(q[0], q[1], zk-1.2, .63, .18, 1.2, at_, sard)
    # calle de arriba: vereda, pista, sardinel, vereda de las casas
    up = lambda P, c: M.poli([(x, y, zu(x)+e) for x, y, e in P], c); FC = [(3, -10.9), (-3.6, -10.8), (-7.6, -10.7), (-11.0, -10.35), (-17.2, -9.0), (-24, -7.4), (-31, -6.3), (-40, -5.6), (-57, -5.0)]; fy = lambda x: float(np.interp(x, [p[0] for p in FC[::-1]], [p[1] for p in FC[::-1]])); my = lambda x: float(np.interp(x, [p[0] for p in WL[9:]], [p[1] for p in WL[9:]]))
    for x in np.arange(-20.6, 2, .4):   # pista de arriba, pegada al muro
        for y in np.arange(-10.4, .6, .4):
            c_ = (x+.2, y+.2); u, v = FU(*c_)
            if dentro(*c_) or v < -.3 or u > -12.6 and v < 5 or y < fy(x)+.7: continue
            M.poli([(p, q, cruce(*FU(p, q), p)-.13) for p, q in ((x, y), (x+.4, y), (x+.4, y+.4), (x, y+.4))], hx('#857c72')*(1+.12*noise.noise(Vector((x*.6, y*.6, 5)))))
    for s in np.arange(0, S[-1]-7.2, .5):   # vereda roja al borde del muro
        for e0, e1, c, dz in ((.10, .98, hx(rojo)*r.uniform(.85, 1.05), .02), (.98, 1.16, hx(sard), .025)): M.poli([W(s, dz, -e0), W(s+.5, dz, -e0), W(s+.5, dz, -e1), W(s, dz, -e1)], c)
        M.poli([W(s, .02, -1.16), W(s+.5, .02, -1.16), W(s+.5, -.3, -1.16), W(s, -.3, -1.16)], hx(sard)*.85)
    for x in np.arange(-19, 2, 1.0):
        a, b = x, x+1; fa, fb = fy(a), fy(b)
        up([(a, fa+1.12, .02), (b, fb+1.12, .02), (b, fb+.94, .02), (a, fa+.94, .02)], sard); up([(a, fa+1.12, -.14), (b, fb+1.12, -.14), (b, fb+1.12, .02), (a, fa+1.12, .02)], hx(sard)*.85); up([(a, fa+.95, .01), (b, fb+.95, .01), (b, fb-.5, .01), (a, fa-.5, .01)], hx('#a89f95')*r.uniform(.94, 1.05))
    casas_teja(M, V, fy); casas_calle(M, V, D, P3, fy)
    # escalera de piedra con baranda, a la izquierda de las casas de teja, y matorral
    for i in range(20): M.caja(-5.3+.02*i, -11.0-.42*i, 4.0, 3.0, .43, .45+.19*i, .06, hx('#8f887c')*r.uniform(.92, 1.05)); M.caja(-5.3+.02*i, -10.8-.42*i, 4.45+.19*i-.16, 3.0, .02, .05, .06, '#4d8a5f')
    for x in (-6.75, -3.85): barra(D, (x, -11, 5.35), (x+.4, -19.2, 9.1), .05, cel); [barra(D, (x+.02*k*2, -11-.42*k*2, 4.4+.19*k*2), (x+.02*k*2, -11-.42*k*2, 5.38+.19*k*2), .04, cel) for k in range(10)]
    for i in range(60):
        x, y = r.uniform(-3.3, 9), r.uniform(-18, -11.2); h = r.uniform(.6, 1.5); arbol(x, y, 4.3+max(0, -11.2-y)*.62, h, h*.7, r.choice(('retama', 'verde', 'retama')), .5)
    x, y = -2.4, -10.2; tubo(M, [(x, y, 4.2), (x, y, 5.9)], [.15, .15], '#6fb0c6', 12); tubo(M, [(x, y, 5.9), (x, y, 12.6)], [.145, .10], '#b3ada3', 12); [M.caja(x, y, z, 1.6, .08, .10, .1, '#8b8986') for z in (12.2, 11.4)]; [cable(D, (x-.6, y, z), (-19.2, -7.2, z-.4), .4, .012) for z in (12.4, 11.6, 10.4)]
    # ladera, casas, eucaliptos
    for i in range(70):
        x, y = r.uniform(-60, 12), r.uniform(-60, -20)
        if r.random() < .5: arbol(x, y, altura_o(x, y)-.1, r.uniform(.8, 2.6), r.uniform(.5, 1.2), r.choice(('retama', 'verde', 'retama')), .6)
    for x, y, h, q in ((-33, -20.5, 12, 3.2), (-29.5, -21.5, 15, 3.8), (-26, -22, 17, 4.2), (-22.5, -23.5, 18, 4.4), (-19, -25, 18, 4.2), (-14.5, -26, 17, 4.0), (-10, -27, 18, 4.0), (-31, -27, 17, 4.0), (-37, -26, 13, 3.4), (-6, -28, 16, 3.6), (-1, -31, 15, 3.6), (-17, -33, 18, 4.2), (-25, -34, 17, 4.0), (-11, -35, 17, 4.0), (-34, -36, 13, 3.0), (6, -28, 13, 3.0)): arbol(x, y, altura_o(x, y), h, q, 'euca', 1.8, M)
    arbol(-30.5, -17.6, altura_o(-30.5, -17.6), 9.5, 1.9, 'pino', 2.2, M)
    HO = Masa(); XX = np.concatenate([np.arange(-420, -160, 12), np.arange(-160, -60, 3), np.arange(-60, 40.1, 1.5)]); YY = np.concatenate([np.arange(-330, -190, 14), np.arange(-190, -40, 5), np.arange(-40, 14, 1.2), np.arange(14, 72, 4)]); VV = [(x, y, altura_o(x, y)) for x in XX for y in YY]; n = len(YY)
    def vale(x, y): u, v = FU(x, y); return not (u > -20.2 and v < 8.4 and y > -11) and not (x > -20 and y > -12.5) and not (-61 < u and -4.2 < v < 6.0) and y < borde(x)[0]+1.5
    F = [(i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j) for i in range(len(XX)-1) for j in range(n-1) if vale((XX[i]+XX[i+1])/2, (YY[j]+YY[j+1])/2)]; col = []
    for f in F:
        x, y, z = VV[f[0]]; u, v = FU(x, y); n1 = noise.noise(Vector((x*.05, y*.05, 0))); k = suave(-.3, .3, n1); c = hx('#62583f')*(1-k)+hx('#5a6138')*k
        if x > -75 and y > -13 and v < 4.6 and v > -7: c = hx('#79746d')
        if x > -75 and v <= -4.6 and v > -6.4: c = hx('#a89f95')
        col.append(c*(1+.15*noise.noise(Vector((x*.4, y*.4, 0)))))
    HO.add(VV, F, np.array(col)); HO.sale(mat_b('v_tierra', .10, .07, fino=1.1, bruma=4200), suave_=True)
    x = -62
    while x > -330:
        y = -200+r.uniform(0, 6)
        while y < 8:
            w = r.uniform(7, 11.5); az, q0 = polar(x, y+w/2); den = suave(-330, -120, x)*.9*suave(-215, -120, y); f = fy(max(x, -57)); q = r.choice((1, 2, 2, 3, 3, 4))
            if r.random() < den and altura_o(x, y+w/2) < OJO[2]+q0*math.tan((9.2 if az < 112 else 13)*GRAD) and (y+w < -8 or x < -66 and y+w < borde(x)[0]-6): casa(M, V, x+r.uniform(-3, 3), y+w/2, w*.96, r.uniform(7, 10), min(q, 3) if x > -90 else q, math.pi/2+r.uniform(-.25, .1), r.choice(PINT) if r.random() < .38 else None, z=altura_o(x+4, y+w/2))
            y += w+r.choice((0, .2, 1.5, 5))
        x -= 14
    for y0, xs in ((-21, (-60, -51, -42, -33)), (-33, (-62, -52, -43, -33, -4, 6)), (-46, (-60, -50, -40)), (-58, (-62, -48, -36))):
        for x in xs: x += r.uniform(-1.5, 1.5); casa(M, V, x, y0+r.uniform(-1.5, 1.5), r.uniform(7.5, 9.5), 8.5, r.choice((1, 2, 2, 3)), math.pi+r.uniform(-.2, .2)+suave(-20, -60, x)*-.5, r.choice(PINT) if r.random() < .35 else None, z=altura_o(x, y0+4))
    x, y = deaz(99.3, 452); z = altura_o(x, y); w = hx('#eceeee')   # cristo blanco y cerco de piedras en la cumbre
    M.caja(x, y, z-1, 5, 5, 3.6, 0, w*.9); M.caja(x, y, z+2.6, 2.0, 2.2, 9.5, 0, w); M.caja(x, y, z+9.4, 1.5, 9.5, 1.4, 0, w); tubo(M, [(x, y, z+12), (x, y, z+13), (x, y, z+14.2)], [.7, 1.1, .6], w, 10)
    for i in range(520):
        x, y = (r.uniform(-400, -70), r.uniform(-230, 6)) if i < 300 else deaz(r.uniform(95, 112), r.uniform(270, 430)); h = r.uniform(3.5, 10); n = 200; t = RN.random(n); a = RN.random(n)*6.283; k = h*.27*np.sin(np.clip(t*2.8+.3, 0, 3.1))*RN.random(n)**.4; hojas(np.column_stack([x+np.cos(a)*k, y+np.sin(a)*k, altura_o(x, y)+t*h]), .48, ('#46543a', '#55633f', '#3b4932'), var=.25)
def casas_teja(M, V, fy):
    """las casas de la calle de arriba: segundo piso volado con techos de teja a dos aguas y ventanal oscuro, cochera roja"""
    r = R_; P0, P1 = np.array((-7.4, fy(-7.4))), np.array((-20.2, fy(-20.2))); d = P1-P0; Lm = np.linalg.norm(d); d /= Lm; n = np.array((-d[1], d[0])); n = n if n[1] > 0 else -n; a = math.atan2(d[1], d[0]); zb = 4.45; tej = hx('#a85f45'); mu = hx('#a69c90'); Q = lambda s, e, z: (*(P0+d*s+n*e), z)
    def bl(s0, s1, e0, e1, z0, z1, c, m=M): q = P0+d*(s0+s1)/2+n*(e0+e1)/2; m.caja(q[0], q[1], z0, s1-s0, abs(e1-e0), z1-z0, a, c)
    bl(0, Lm, -9, 0, zb-1, zb+5.2, mu*.95); bl(-.1, Lm+.1, -.2, .55, zb+2.62, zb+3.35, mu*.92); bl(-.1, Lm+.1, .50, .60, zb+2.62, zb+3.6, mu)     # volado con antepecho
    C = [(0, 4.9), (4.9, 9.4), (9.4, Lm)]
    for i, (s0, s1) in enumerate(C):   # hastiales con ventanal
        sm = (s0+s1)/2; h = (s1-s0)*.24; e = .52; z0, zv = zb+3.6, zb+4.95; bl(s0, s0+.22, .2, .6, z0-.1, zv+.1, mu); bl(s1-.22, s1, .2, .6, z0-.1, zv+.1, mu); V.poli([Q(s0+.2, e, z0), Q(s1-.2, e, z0), Q(s1-.2, e, zv), Q(sm, e, zv+h-.25), Q(s0+.2, e, zv)], '#33291f'); M.poli([Q(s0, e-.35, z0), Q(s1, e-.35, z0), Q(s1, e-.35, zv), Q(sm, e-.35, zv+h), Q(s0, e-.35, zv)], '#4a3a2c')
        for k in range(1, 8):
            s = s0+(s1-s0)*k/8; zt = zv+h*(1-abs(s-sm)/((s1-s0)/2))-.15; bl(s-.025, s+.025, .52, .57, z0, zt, hx('#5a4a3c'))
        bl(s0+.2, s1-.2, .52, .57, z0+1.02, z0+1.07, hx('#5a4a3c'))
        for sa, sb in ((s0-.12, sm), (s1+.12, sm)):   # dos aguas con hileras de teja
            for k in range(9):
                e0, e1 = 1.0-k*1.1, 1.0-(k+1)*1.1; zA = zv-.02; zB = zv+h+.10; M.poli([Q(sa, e0, zA), Q(sb, e0, zB), Q(sb, e1, zB), Q(sa, e1, zA)], tej*r.uniform(.85, 1.12))
            nt = 11
            for k in range(nt): t = (k+.5)/nt; p0 = Q(sa+(sb-sa)*t, 1.05, zv+(h+.10)*t+.02); p1 = Q(sa+(sb-sa)*t, -8.6, zv+(h+.10)*t+.02); tubo(M, [p0, p1], [.085, .085], tej*r.uniform(.8, 1.2), 6, var=.05)
    # primer piso: puerta negra con reja, ventana, cochera roja, puerta y ventana con tejadito
    for s0, s1, z1, c in ((1.0, 3.0, 2.45, '#1f262c'), (6.0, 8.9, 2.5, '#7a4341'), (9.8, 10.7, 2.35, '#20262b')): bl(s0, s1, -.05, .06, zb+.1, zb+z1, hx(c)); [bl(s, s+.03, .06, .09, zb+.1, zb+z1, hx(c)*.55) for s in np.arange(s0, s1+.01, (s1-s0)/4)]
    bl(.8, 3.2, 0, .5, zb-.2, zb+.12, hx('#a04a44')); bl(3.7, 5.2, -.05, .05, zb+.75, zb+2.3, '#2f343a', V); [bl(s, s+.025, .05, .09, zb+.75, zb+2.3, hx('#8f8d88')) for s in np.arange(3.7, 5.25, .19)]; bl(10.9, 12.6, -.05, .05, zb+.75, zb+2.3, '#252a2f', V); [bl(s, s+.025, .05, .09, zb+.75, zb+2.3, hx('#5d6166')) for s in np.arange(10.9, 12.65, .16)]
    M.poli([Q(9.6, .05, zb+2.62), Q(12.9, .05, zb+2.62), Q(12.9, .75, zb+2.36), Q(9.6, .75, zb+2.36)], tej); [tubo(M, [Q(s, .05, zb+2.64), Q(s, .76, zb+2.38)], [.075, .075], tej*r.uniform(.8, 1.2), 6) for s in np.arange(9.7, 12.9, .22)]
    for i in range(26): s, z = r.uniform(9.5, 12.8), zb+r.uniform(0, .65); bl(s, s+r.uniform(.25, .5), 0, .05, z, z+.13, hx('#c2b596')*r.uniform(.8, 1.15))
    bl(1.5, 7.5, -9, -3.4, zb+4.5, zb+7.9, hx('#cbbb95')); bl(1.3, 3.8, -9, -3, zb+7.9, zb+9.1, hx('#d6c8a4')); bl(6.5, Lm, -14, -8.5, zb+3, zb+7.2, hx(LADR[1]))
def casas_calle(M, V, D, P3, fy):
    """siguen hacia el oeste: casa de concreto con ventanal, ladrillo de un piso, y dos torres con balcones"""
    a = lambda x: math.atan2(fy(x-2)-fy(x+2), -4)+0; r = R_
    for x, w, p, f, k in ((-24.6, 8.2, 2, '#a59d92', 1), (-32.8, 7.8, 1, None, 0), (-41.4, 9.0, 2, None, 0)):
        t = a(x); d = 9; y = fy(x)-d/2; z = zu(x)+.1; zt = edificio(M, V, x, y, w, d, p, t+math.pi if math.cos(t) > 0 else t, z=z, frente=f, lado='#94725f', n=3 if k else 4, corrido=False, hp=2.9, vh=1.15, banda='#978f85', vidrio='#2c3a42')
        for i in range(5): M.caja(x+r.uniform(-.4, .4)*w, y+r.uniform(-.3, .3)*d, zt, .28, .28, r.uniform(.6, 1.6), 0, CONC)
    x = -51; t = a(x)
    for x, w, p, f in ((-50.6, 8.0, 3, None), (-59.5, 8.0, 4, '#c9b29b')):
        y = fy(x)-4.6; z = zu(x); casa(M, V, x, y, w, 9, p, math.pi, f, z=z)
        for k in range(1, p): M.caja(x+1.0, y+5.0, z+2.75*k-.15, 5, 1.3, 1.0, 0, hx('#c9a992'))
    for i, x in enumerate((-43, -47, -51)): M.caja(x, fy(x)+1.2, zu(x)-.1, 1.8, .9, .65, 0, '#d8a93c')
    x, y = -44.5, -2.0; z = CALZ(FU(x, y)[0])+.02; M.caja(x, y, z+.45, 2.5, 1.35, .55, .12, '#e4e6e4'); V.caja(x, y, z+1.0, 2.0, 1.25, .5, .12, '#27323a'); M.caja(x, y, z+1.5, 2.2, 1.35, .12, .12, '#e4e6e4'); M.caja(x+1.27, y+.15, z+.5, .04, 1.2, .35, .12, '#3a68b0'); [M.caja(x+e, y+f, z, .5, .2, .5, .12, '#17181a') for e in (-.8, .8) for f in (-.5, .6)]
    x, y = -28.6, 3.35; z = CALZ(FU(x, y)[0]); tubo(P3, [(x, y, z), (x, y, z+1.3)], [.16, .16], '#6fb0c6', 12); tubo(P3, [(x, y, z+1.3), (x, y, z+9)], [.155, .11], '#b3ada3', 12); [P3.caja(x, y, z+e, 1.5, .08, .1, .3, '#8b8986') for e in (8.7, 7.9, 7.1)]; barra(P3, (x, y, z+7.6), (x-1.9, y-.9, z+8.3), .07, '#8b8986')
    x, y = -19.4, -7.3; z = zu(x); tubo(M, [(x, y, z), (x, y, z+1.5)], [.15, .15], '#6fb0c6', 12); tubo(M, [(x, y, z+1.5), (x, y, z+8)], [.145, .10], '#c5bfb4', 12)
def altura_o(x, y):
    """cerro del oeste y del sur, con las calles que suben por el"""
    u, v = FU(x, y); az, r = polar(x, y); b = cruce(u, v, x); y0 = -13 if x > -25 else -11; b += max(0, y0-y)*(.17*suave(-90, 15, x)+.13)
    el = float(np.interp(az if az > 0 else 180, [e[0] for e in H1], [e[1] for e in H1])); r1 = float(np.interp(az if az > 0 else 180, (20, 58, 80, 98, 106, 125, 180), (490, 520, 480, 455, 420, 210, 170))); r0 = float(np.interp(az if az > 0 else 180, (80, 98, 112, 180), (150, 110, 60, 34))); h = OJO[2]+r1*math.tan(el*GRAD); k = suave(r0, r1, r)**.9; z = b*(1-k)+h*k; z = h-(r-r1)*.05 if r > r1 else z
    return z+(noise.noise(Vector((x*.02, y*.02, 9)))*3+noise.noise(Vector((x*.06, y*.06, 9))))*suave(-60, -110, min(x, y*1.4))

# ---------- cielo con nubes y sol alto, como en las fotos pero con mas luz ----------
def cielo_vista(sc):
    w = bpy.data.worlds.new('vista'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); cr = N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'], sx.inputs[0]); L.new(sx.outputs[2], cr.inputs[0]); bg.inputs[1].default_value = 3.6
    def nodo(t, **k):
        n = N.new('ShaderNode'+t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def mate(op, a, b=None, c=False):
        n = nodo('Math', operation=op, use_clamp=c)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if hasattr(v, 'links'): L.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    def rango(v, a, b, c, d): n = nodo('MapRange', interpolation_type='SMOOTHSTEP'); L.new(v, n.inputs[0]); [setattr(n.inputs[i+1], 'default_value', q) for i, q in enumerate((a, b, c, d))]; return n.outputs[0]
    e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.70, .80, .91, 1); e[1].position = 1; e[1].color = (.13, .28, .62, 1)
    for p, c in ((.10, (.50, .66, .88, 1)), (.28, (.28, .47, .80, 1)), (.55, (.17, .35, .72, 1))): k = e.new(p); k.color = c
    # cumulos: mas anchos que altos, y mas juntos hacia el horizonte
    co = nodo('CombineXYZ'); L.new(sx.outputs[0], co.inputs[0]); L.new(sx.outputs[1], co.inputs[1]); L.new(mate('MULTIPLY', mate('POWER', mate('MAXIMUM', sx.outputs[2], 0), .72), 1.75), co.inputs[2])
    def ruido(dx, dy, esc, det, rug, dz=0): mp = nodo('Mapping'); mp.inputs['Location'].default_value = (dx, dy, dz); L.new(co.outputs[0], mp.inputs[0]); n = nodo('TexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rug; n.inputs['Distortion'].default_value = .12; L.new(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    A, B = ruido(3.1, 7.4, 2.7, 13, .57), ruido(3.1-.045, 7.4+.03, 2.7, 13, .57, .07); cob = rango(A, .41, .475, 0, 1); den = rango(A, .44, .66, 0, 1); luz = rango(mate('SUBTRACT', A, B), -.06, .07, 0, 1)     # cobertura, espesor y borde iluminado
    nu = nodo('ValToRGB'); L.new(mate('SUBTRACT', mate('ADD', mate('MULTIPLY', luz, .55), .62), mate('MULTIPLY', den, .62), True), nu.inputs[0]); q = nu.color_ramp.elements; q[0].color = (.40, .45, .52, 1); q[1].color = (1.0, 1.0, .99, 1); k = q.new(.5); k.color = (.72, .77, .83, 1)
    mx = nodo('Mix', data_type='RGBA'); L.new(mate('MULTIPLY', cob, .96), mx.inputs[0]); L.new(cr.outputs[0], mx.inputs[6]); L.new(nu.outputs[0], mx.inputs[7]); hz = nodo('Mix', data_type='RGBA'); L.new(rango(sx.outputs[2], .0, .20, .55, 0), hz.inputs[0]); L.new(mx.outputs[2], hz.inputs[6]); hz.inputs[7].default_value = (.80, .86, .92, 1); L.new(hz.outputs[2], bg.inputs[0]); L.new(bg.outputs[0], o.inputs[0])
    s = bpy.data.objects['sol']; s.data.energy = 7.0; s.data.angle = .06; s.data.color = (1, .96, .89); s.rotation_euler = Vector((-.50, .36, -.86)).to_track_quat('-Z', 'Y').to_euler()     # viene del frente y la izquierda, alto: la sombra del poste cae hacia la casa
