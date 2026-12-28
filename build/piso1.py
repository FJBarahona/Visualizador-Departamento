# Primer piso tal como se ve en las fotos: cocina, patio-lavanderia, baño de visita, ventanas, cortinas, escalera y puertas.
# Medidas sacadas de las fotos (error de 2 a 5 cm). u = a lo largo de la fachada, v = hacia adentro.
from casco import *
from casco import Z as ZZ
K, SA, PA = ZZ['cocina'], ZZ['sala'], ZZ['patio']; HS = 3.54/19
LUZ = []

def G(room, loc, rot=0):
    """atajo: agrega piezas en el marco local de un mueble"""
    def g(bm, m, at=(0, 0, 0), rx=0, ry=0, rz=0, **k):
        mx = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X')
        return finish(bm, 'm', m, room, loc, rot, mx=mx, **k)
    return g

def fb(u0, u1, v0, v1, z0, z1, m, r=.002, room='cocina', **k):
    """caja alineada con la fachada inclinada"""
    return finish(prism([FP(u0, v0), FP(u1, v0), FP(u1, v1), FP(u0, v1)], z0, z1, r), 'f', m, room, smooth='w' if r else False, **k)

def fq(u0, u1, v, z0, z1, m, room, **k):
    a, b = FP(u0, v), FP(u1, v); return caras([([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (NV[0], NV[1], 0))], m, room, 'nolm', **k)

def led(room, x, y, z, w, r=.15):
    """plafon LED redondo, apagado: de dia el departamento se ve con la luz de las ventanas"""
    g = G(room, (x, y, z)); g(lathe([(r, 0), (r, -.024), (r-.003, -.028), (r-.007, -.028)], 56, cap=False), 'blanco'); g(lathe([(0, -.054), (r*.5, -.053), (r*.8, -.049), (r-.016, -.043), (r-.009, -.036), (r-.007, -.026)], 56, cap=False), 'plastico'); LUZ.append((x, y, z-.05, w, r*2))

def placa(room, x, y, z, rot, tipo='toma', w=.118, h=.074):
    """tomacorriente / interruptor en la pared; rot 0 mira a la calle, 90 este, 180 fondo, -90 oeste"""
    g = G(room, (x, y, z), rot); g(rbox(w, .009, h, .003, 2, (0, -.0045, -h/2)), 'blanco')
    if tipo == 'toma':
        for s in (-.026, .026):
            for dx, dz in ((-.007, .006), (.007, .006), (0, -.008)): g(rbox(.0035, .001, .007, 0, 1, (s+dx, -.0096, dz)), 'negro', smooth=False)
    elif tipo == 'llave':
        for s in ((-.022, .022) if w > .1 else (0,)): g(rbox(.026, .004, .045, .001, 1, (s, -.010, -.0225)), 'melamina')

# ---------- plataforma y grada ----------
PLAT = [(5.17, 4.52), (5.15, 3.92), (4.955, 3.69), (4.33, 3.69), (4.43, 2.01), (4.73, 2.0), (4.74, 1.242)]  # borde del nivel de cocina
GRADA = [(4.33, 3.69), (4.75, 3.69), (4.73, 2.0), (4.43, 2.01)]
def plataforma():
    r = 'cocina'; ys = 5.17; yf = O_[1]+SL*(5.17-O_[0])
    piso = [(.159, 1.644), (1.81, 1.644), (1.81, 1.50), (2.609, 1.50), (2.609, 2.844), (4.046, 2.844), (4.046, 2.692), (3.97, 2.692), (3.97, 1.992), (4.046, 1.992), (4.046, 1.242)]+PLAT[::-1]+[(5.108, 4.52), (5.108, 4.82), (5.17, 4.82), (5.17, yf), (.159, O_[1])]
    caras([([(x, y, K) for x, y in piso], (0, 0, 1))], 'porcelanato', r)
    caras([([(x, y, ZI) for x, y in GRADA], (0, 0, 1))], 'porcelanato', r)
    F = []; q = lambda a, b, z0, z1: F.append(([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (b[1]-a[1], -(b[0]-a[0]), 0)))
    q((5.17, yf), (5.17, 4.82), SA, K); q(PLAT[0], PLAT[1], SA, K); q(PLAT[1], PLAT[2], SA, K); q(PLAT[2], (4.75, 3.69), SA, K); q((4.75, 3.69), PLAT[3], ZI, K); q(PLAT[3], PLAT[4], ZI, K); q(PLAT[4], PLAT[5], ZI, K); q(PLAT[5], PLAT[6], SA, K); q(GRADA[1], GRADA[2], SA, ZI)
    F = [(P, (1, 0, 0) if abs(n[0]) > abs(n[1])*1.2 else ((1, -1, 0) if P[0][0] > 4.9 and P[1][0] > 4.9 else (0, 1 if P[0][1] < 3 else -1, 0))) for P, n in F]
    caras(F, 'porcelanato', r, uvf=lambda p: (p[1] if abs(p[0]-4.6) < .35 and p[1] < 3.6 else p[0], p[2]+.90))
    for P, z in ((PLAT, K), ([(5.17, yf), (5.17, 4.82)], K), (GRADA[1:3], ZI)): finish(tube([(x, -y, z-.003) for x, y in P], .0065, 8), 'g', 'perfil', r)
    finish(tube([(4.957, -3.692, SA), (4.957, -3.692, K)], .005, 8), 'g', 'perfil', r); finish(tube([(5.151, -3.922, SA), (5.151, -3.922, K)], .005, 8), 'g', 'perfil', r)

def rodapie():
    t, h = .010, .10
    def z(x0, y0, x1, y1, zf, m, r, hh): boxp(x0, y0, zf, x1, y1, zf+hh, m, r, 0, smooth=False)
    c = lambda *a: z(*a, K, 'porcelanato', 'cocina', h)
    c(2.609, 2.844, 4.056, 2.844+t); c(4.046, 2.692, 4.046+t, 2.854); c(4.046, 1.242, 4.046+t, 1.992); c(4.046, 1.242, 4.74, 1.242+t); c(4.03, 3.695, 4.03+t, 5.2); c(3.71, 3.695, 4.04, 3.705); c(5.098, 4.52, 5.108, 4.82); c(5.10, 4.51, 5.17, 4.52); c(2.599, 2.42, 2.609, 2.844); c(.24, 1.644, 1.81, 1.654)
    fb(FU(4.03, 5.21)[0], FU(5.17, 5.43)[0], 0, t, K, K+h, 'porcelanato', 0)
    p = lambda *a: z(*a, PA, 'porcelanato', 'patio', h)
    p(.27, -.10, 2.609, -.10+t); p(2.599, -.10, 2.609, 1.492); p(.24, 1.482, 1.81, 1.492); p(.159, -.003, .27, .007)
    s = lambda *a: z(*a, SA, 'zocalo', 'sala', .08); X0 = 8.602
    s(5.255, .144, X0, .144+t); s(5.255, .144, 5.255+t, 1.252); s(4.745, 1.242, 5.265, 1.242+t); s(9.7-t, 2.785, 9.7, 2.95); s(9.7-t, 3.85, 9.7, 6.4); s(5.407, 4.51, 5.417, 4.83); s(5.18, 4.51, 5.417, 4.52); s(5.18, 4.82, 5.417, 4.83)
    fb(FU(5.18, 5.43)[0], FU(9.7, 6.32)[0], 0, t, SA, SA+.08, 'zocalo', 0, 'sala')

# ---------- escalera: una sola piel limpia, sin solidos encimados ----------
SX0, SX1, SY0, SY1, SYA, SXE = 8.602, 9.7, .144, 1.275, 2.775, 6.359
def escalera():
    r = 'sala'; X0, X1, Y0, Y1, YA, XE = SX0, SX1, SY0, SY1, SYA, SXE; zk = lambda k: SA+HS*k; ry = lambda k: YA-.25*(k-1); rx = lambda k: X0-.25*(k-10); W1 = (X1, .70); W2 = (9.17, Y0); T = []; H = []
    for k in range(1, 7): T.append((k, [(X0, ry(k)), (X1, ry(k)), (X1, ry(k+1)), (X0, ry(k+1))]))
    T += [(7, [(X0, Y1), (X1, Y1), W1]), (8, [(X0, Y1), W1, (X1, Y0), W2]), (9, [(X0, Y1), W2, (X0, Y0)])]
    for k in range(10, 19): b = rx(k+1) if k < 18 else XE; y1 = Y1 if k < 18 else 1.251; T.append((k, [(rx(k), Y0), (rx(k), y1), (b, y1), (b, Y0)]))
    piso = [([(x, y, zk(k)) for x, y in P], (0, 0, 1)) for k, P in T]
    fr = {k: ((X1, ry(k)), (X0, ry(k)), (0, 1, 0)) for k in range(1, 8)}; fr[8] = (W1, (X0, Y1), (.5, 1, 0)); fr[9] = (W2, (X0, Y1), (1, .5, 0))
    for k in range(10, 19): fr[k] = ((rx(k), Y0), (rx(k), Y1 if k < 18 else 1.251), (1, 0, 0))
    fr[19] = ((XE, Y0), (XE, 1.251), (1, 0, 0)); cont = [([(*a, zk(k-1)), (*b, zk(k-1)), (*b, zk(k)), (*a, zk(k))], n) for k, (a, b, n) in fr.items()]
    cx, cy = (X0+X1)/2, (Y0+Y1)/2
    caras(piso[:6], 'porcelanato', r, uvf=lambda p: (p[0]-cx, (YA-p[1]) % .25001*.98+.18)); caras(piso[6:9], 'porcelanato', r, uvf=lambda p: (p[0]-cx, p[1]-.72)); caras(piso[9:], 'porcelanato', r, uvf=lambda p: (p[1]-cy, .18+((X0-p[0]) % .25001)*.98))
    caras(cont[:7], 'porcelanato', r, uvf=lambda p: (p[0]-cx, .2+(p[2]-SA) % HS)); caras(cont[7:9], 'porcelanato', r, uvf=lambda p: (p[0]-cx, .2+(p[2]-SA) % HS)); caras(cont[9:], 'porcelanato', r, uvf=lambda p: (p[1]-cy, .2+(p[2]-SA) % HS))
    # costados y fondo inclinado, tarrajeados
    zs = 2.50-(X0-6.28)*HS/.25; L = [(X0, YA, SA), (X0, YA, zk(1))]
    for k in range(1, 7): L += [(X0, ry(k), zk(k)), (X0, ry(k+1), zk(k))]
    S = [([(X0, Y1, SA)]+L[0:1]+L[2:], (-1, 0, 0)), ([(X0, Y0, SA), (X0, Y1, SA), (X0, Y1, zs), (X0, Y0, zs)], (-1, 0, 0)), ([(X0, Y0, zs), (X0, Y1, zs), (6.28, Y1, 2.50), (6.28, Y0, 2.50)], (-.5, 0, -1))]
    P = [(X0, zs), (6.28, 2.50), (rx(18), 2.50)]
    for k in range(17, 9, -1): P += [(rx(k+1), zk(k)), (rx(k), zk(k))]
    S.append(([(x, Y1, z) for x, z in P], (0, 1, 0))); caras(S, 'muro', r)
    caras([([(rx(18), 1.251, zk(17)), (rx(18), Y1, zk(17)), (rx(18), Y1, 2.50), (rx(18), 1.251, 2.50)], (1, 0, 0))], 'muro', r)
    # canto metalico de cada paso
    for k, (a, b, n) in fr.items():
        d = Vector((b[0]-a[0], b[1]-a[1])).normalized(); q = Vector((-d.y, d.x)); q = q if q.dot(Vector(n[:2])) < 0 else -q; A, C = Vector(a), Vector(b)
        f_, g_ = -q*.004, q*.042; z0, z1 = zk(k)-.012, zk(k)+.002; W_ = lambda p, z: (p.x, p.y, z)   # platina de aluminio: tapa y labio, con la misma luz limpia de los pasos
        caras([([W_(A+f_, z1), W_(C+f_, z1), W_(C+g_, z1), W_(A+g_, z1)], (0, 0, 1)), ([W_(A+f_, z0), W_(C+f_, z0), W_(C+f_, z1), W_(A+f_, z1)], (-q.x, -q.y, 0))], 'platina', r)
    # zocalo escalonado contra las paredes
    def banda(pasos, fin, eje, c0, c1, sg, u0, ini):
        U = [p[0] for p in pasos]+[fin]; z = [p[1] for p in pasos]; e = .10; P = [(U[0]-(e if ini else 0), SA if ini else z[0])]+([(U[0], SA)] if ini else [])
        for i in range(len(z)): P += [(U[i]+(.010 if i else 0), z[i]), (U[i+1]+(.010 if i+1 < len(z) else 0), z[i])]   # la testa entra en la contrahuella, para que no asome
        P.append((fin, z[-1]+e))
        for i in range(len(z)-1, -1, -1):
            u = U[i]-(e if i or ini else 0); P.append((u, z[i]+e))
            if i: P.append((u, z[i-1]+e))
        Q = [];  [Q.append(p) for p in P if not Q or math.dist(p, Q[-1]) > 1e-5]
        finish(extr([(u0+sg*u, zz) for u, zz in Q], eje, c0, c1), 'e', 'porc_liso', r, smooth=False, group='shell0')
    banda([(.25*(k-1), zk(k)) for k in range(1, 8)]+[(YA-W1[1], zk(8))], YA-Y0, 'x', X1-.011, X1, -1, YA, True)
    banda([(0, zk(8)), (X1-W2[0], zk(9))]+[(X1-rx(k), zk(k)) for k in range(10, 19)], X1-XE, 'y', Y0, Y0+.011, -1, X1, False)
    banda([(X1-rx(k), zk(k)) for k in (17, 18)], X1-XE, 'y', 1.241, 1.2505, -1, X1, False)
    boxp(rx(17), 1.241, 2.502, X1, 1.2505, 2.70, 'porcelanato', r, 0, group='shell1' if False else None, smooth=False)  # franja de porcelanato en el canto del techo
    # tubos de acero, de cada paso al techo
    def tubo(x, y, z): finish(tube([(0, 0, 0), (0, 0, 2.499-z)], .0095, 10), 'b', 'inox', r, (x, y, z)); [finish(lathe([(0, 0), (.017, 0), (.017, .006), (0, .006)], 14, cap=False), 'b', 'inox', r, (x, y, zz)) for zz in (z, 2.493)]
    for k in range(10, 18):
        for d in (.065, .19):
            if (k, d) != (17, .19): tubo(rx(k)-d, 1.2635, zk(k))
    for k in range(4, 7):
        for d in (.065, .19): tubo(X0+.022, ry(k)-d, zk(k))
    # pasamanos de acero en la pared
    for pts, n in (([(9.11, .222, 1.59), (6.50, .222, 1.59+(9.11-6.50)*HS/.25)], (0, -1)), ([(9.622, .58, 1.66), (9.622, 2.22, .69), (9.622, 2.66, .43)], (1, 0))):
        Q = [(x, -y, z) for x, y, z in pts]; finish(tube(bend(Q, .1) if len(Q) > 2 else Q, .022, 14), 'b', 'inox', r, group='furn0')
        a, b = Vector(pts[0]), Vector(pts[-1])
        for t in (.08, .5, .92):
            p = a.lerp(b, t); w = Vector((p.x, .146, p.z-.055)) if n[0] == 0 else Vector((9.698, p.y, p.z-.055)); finish(tube(bend([(p.x, -p.y, p.z-.018), (p.x, -p.y, p.z-.055), (w.x, -w.y, w.z)], .02), .006, 8), 'b', 'inox', r, group='furn0')
            finish(lathe([(0, 0), (.024, 0), (.024, .005), (0, .005)], 16, cap=False), 'b', 'inox', r, tuple(w), 0 if n[0] == 0 else -90, mx=Matrix.Rotation(math.radians(90), 4, 'X'), group='furn0')
    col(X0-.03, Y1-.02, X0+.07, YA, SA, .9+SA+HS*4); col(6.40, Y1-.045, X0, Y1+.02, .9, 4); col(8.0, .144, X0+.05, Y1, SA, .1); col(X0, .144, 9.7, Y1, SA, SA+HS*4.5)

# ---------- ventanas ----------
def vfach(u0, u1, z0, z1, mul, zs, vid, room, f=.035):
    m = 'aluminio'; F = lambda a, b, c, d, va=-.165, vb=-.115, r=.002: fb(a, b, va, vb, c, d, m, r, room)
    F(u0, u1, z0, z0+f); F(u0, u1, z1-f, z1); F(u0, u0+f, z0+f, z1-f); F(u1-f, u1, z0+f, z1-f)
    for q in mul: F(q-.029, q+.029, z0+f, z1-f, -.17, -.10)
    cols = [u0+f]+[c for q in mul for c in (q-.029, q+.029)]+[u1-f]
    for i in range(0, len(cols), 2):
        a, b = cols[i], cols[i+1]
        if zs and i == 2:
            za, zb, zc, zd = zs; F(a, b, za, zb, -.17, -.10); F(a, b, zc, zd, -.17, -.10); s = .032
            for q in ((a, b, zb, zb+s), (a, b, zc-s, zc), (a, a+s, zb+s, zc-s), (b-s, b, zb+s, zc-s)): F(*q, -.155, -.108)
            c = (a+b)/2; fb(c-.055, c+.055, -.108, -.082, zb+.012, zb+.026, m, .003, room); fb(c-.008, c+.05, -.092, -.075, zb+.022, zb+.034, m, .003, room)
            for c0, c1 in ((z0+f, za), (zb+s, zc-s), (zd, z1-f)): fq(a, b, -.14, c0, c1, vid, room)
        else: fq(a, b, -.14, z0+f, z1-f, vid, room)

def reja(u0, u1, z0, z1, paso=.2, marco=False):
    if marco:   # la de la cocina: marco de tubo cuadrado y barrotes, separada de la pared
        n = round((u1-u0)/.18); g = dict(group='nolm'); a, b, c, d = u0-.09, u1+.09, z0-.10, z1+.09
        for i in range(1, n): u = a+(b-a)*i/n; fb(u-.016, u+.016, -.365, -.333, c+.04, d-.04, 'reja', 0, 'exterior', **g)
        for q in ((a, b, c, c+.04), (a, b, d-.04, d), (a, a+.04, c+.04, d-.04), (b-.04, b, c+.04, d-.04)): fb(q[0], q[1], -.37, -.33, q[2], q[3], 'reja', 0, 'exterior', **g)
        for u in (a+.02, b-.02):
            for z in (c+.02, d-.02): fb(u-.015, u+.015, -.33, -.249, z-.015, z+.015, 'reja', 0, 'exterior', **g)
        return
    n = round((u1-u0)/paso); d = (u1-u0)/n
    for i in range(n): u = u0+d*(i+.5); fb(u-.019, u+.019, -.325, -.290, z0-.10, z1+.10, 'reja', 0, 'exterior', group='nolm')
    for z in (z0-.12, z1+.08): fb(u0-.05, u1+.05, -.33, -.285, z, z+.04, 'reja', 0, 'exterior', group='nolm')

def cortina_r(u0, u1, zt, zv, zb, room, seed, FP=FP, NV=NV, tela=('cortina1', 'cortina2', 'cortina2'), L=.088, pin=0):
    """cortina gris con cenefa, flecos y banda oscura abajo, como la de las fotos"""
    r = random.Random(seed); ph = [r.random()*6.28 for _ in range(4)]; w = u1-u0; n = max(24, int(w/min(.0085, L/8.5))); nc = int(n*2.2); ka = 1 if L > .08 else .74; uc = (u0+u1)/2
    def pt(t, z, dv=0, amp=1):
        s = (zt-z)/(zt-zb); a = (.020+.016*min(1, s*3))*amp*ka; q = t*w*2*math.pi/L+ph[0]+.5*math.sin(t*5+ph[1])+.42*math.sin(t*w*23+ph[2]); o = math.sin(q); v = .108+a*(o+.16*math.sin(2*q+ph[3])*min(1, s*2))+a*.35*math.sin(q*.5+ph[2])+.006*math.sin(s*5+t*8+ph[3])+dv
        if amp > 1: k = math.exp(-max(0, zt-z-.055)/.05); v = v*(1-k)+(.120+dv+.010*max(0, math.cos(q*.5))**6*math.cos(q*3)+.013*max(0, math.cos(q*.5))**4)*k   # arriba, pellizcos cosidos de tres en tres
        x = u0+w*t+.006*math.sin(s*4+t*11)+(.10*L*math.sin(2*q) if ka < 1 else 0); x = uc+(x-uc)*(1-pin*math.exp(-(zt-z)/.13)); p = FP(x, v); return (p[0], -p[1], z)
    def hoja(z0, z1, k, m, dv=0, amp=1):
        bm = bmesh.new(); prev = None; n = nc if amp > 1 else max(24, int(w/min(.0085, L/8.5)))
        for i in range(n+1):
            cur = [bm.verts.new(pt(i/n, z1+(z0-z1)*j/k, dv+(0 if amp == 1 else .012*j/k), amp)) for j in range(k+1)]
            if prev:
                for j in range(k): bm.faces.new((prev[j], cur[j], cur[j+1], prev[j+1]))
            prev = cur
        bm.normal_update(); s = Vector()
        for f in bm.faces: s += f.normal*f.calc_area()
        if s.dot(Vector((NV[0], -NV[1], 0))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        finish(bm, 'c', m, room, grain=2)
    hoja(zb+.17, zv+.05, 9, tela[0]); hoja(zb, zb+.17, 2, tela[1]); hoja(zv, zt, 10, tela[2], .020, 1.25)
    P = [Vector(pt(i/n, zv, .034, 1.25)) for i in range(0, n+1, 2)]; finish(tube(P, .005, 6), 'c', 'cinta', room); N = Vector((NV[0], -NV[1], 0))
    S = 0; pas = .034; j = 0
    for a, b in zip(P, P[1:]):
        S += (b-a).length
        if S < pas: continue
        S = 0; j += 1; finish(lathe([(.004, 0), (.0105, -.012), (.0125, -.050), (0, -.053)], 7, cap=False), 'c', 'borla' if j % 4 else 'cinta', room, mx=Matrix.Translation(b+N*.003))

def ventanas():
    (a0, a1, az0, az1), (b0, b1, bz0, bz1), (c0, c1, cz0, cz1) = VF
    vfach(a0, a1, az0, az1, (1.46, 2.19), (1.085, 1.166, 1.58, 1.68), 'esmerilado_r', 'cocina'); reja(a0, a1, az0, az1, marco=True)
    vfach(b0, b1, bz0, bz1, (), None, 'vidrio', 'cocina', .022); vfach(c0, c1, cz0, cz1, (6.40, 7.25), (.75, .85, 1.29, 1.39), 'vidrio', 'sala')
    reja(b0, b1, bz0, bz1); reja(c0, c1, cz0, cz1)
    for u0, u1, r, z in ((3.84, 5.33, 'cocina', 2.285), (5.33, 8.34, 'sala', 2.055)):
        p, q = FP(u0, .105), FP(u1, .105); finish(tube([(p[0], -p[1], z), (q[0], -q[1], z)], .009, 10), 'r', 'blanco', r)
        for t in (.02, .5, .98): u = u0+(u1-u0)*t; fb(u-.01, u+.01, 0, .10, z-.012, z+.012, 'blanco', .002, r)
    cortina_r(3.88, 4.31, 2.31, 1.87, .57, 'cocina', 1); cortina_r(5.12, 5.40, 2.31, 1.87, .57, 'sala', 2); cortina_r(5.46, 6.04, 2.08, 1.61, -.45, 'sala', 3); cortina_r(7.62, 8.27, 2.08, 1.61, -.45, 'sala', 4)

# ---------- cocina ----------
def cocina1():
    r = 'cocina'; top = .515; e = .09; v = .58; ub = .70; PX0, PX1, PY = 3.55, 4.24, 3.70
    yv = lambda x, vv: FP(FU(x, 0)[0]+0, vv)  # auxiliar
    def en_x(x, vv):  # punto de la linea v = vv en esa x
        u = (x-O_[0]-NV[0]*vv)/DV[0]; return FP(u, vv)
    esq = en_x(PX0, v); uq = FU(*esq)[0]
    # tablero: tramo recto (con hueco del lavadero) y peninsula en L
    s0, s1, w0, w1 = .93, 1.95, .075, .515
    for q in ((ub, s0, 0, v), (s0, s1, 0, w0), (s0, s1, w1, v), (s1, 2.75, 0, v)): fb(*q, top-e, top, 'emperador', 0)
    finish(prism([FP(2.75, 0), FP(2.75, v), esq, (PX0, PY), (PX1, PY), en_x(PX1, 0)], top-e, top), 'k', 'emperador', r, smooth=False)
    borde = [FP(ub, 0), FP(ub, v), esq, (PX0, PY), (PX1, PY), en_x(PX1, 0)]; finish(tube([(x, -y, top-.002) for x, y in borde], .0065, 8), 'k', 'perfil', r)
    for p in (FP(ub, v), (PX0, PY), (PX1, PY)): finish(tube([(p[0], -p[1], top-e), (p[0], -p[1], top)], .0055, 8), 'k', 'perfil', r)
    # salpicadero y repisa de la ventana
    ue = FU(*en_x(PX1, 0))[0]; fb(ub, ue, 0, .013, top, .602, 'emperador', 0); fb(VF[0][0]+.002, VF[0][1]-.002, -.114, .013, .6005, .606, 'emperador', 0)
    a, b = FP(ub, .013), FP(ue, .013); finish(tube([(a[0], -a[1], .604), (b[0], -b[1], .604)], .005, 8), 'k', 'perfil', r)
    # apoyos de albañileria, zocalo y puertas negras
    zt = top-e; fb(ub+.012, .80, 0, .552, K, zt, 'muro', .003); fb(2.19, 2.32, 0, .552, K, zt, 'muro', .003); fb(.80, 2.19, 0, .550, K, K+.10, 'muro', .002); fb(2.32, uq+.12, 0, .550, K, K+.10, 'muro', .002)
    fb(.80, 2.19, .02, .528, K+.10, .33, 'negro', 0); fb(2.32, uq+.12, .02, .528, K+.10, .40, 'negro', 0)
    def hoja(u0, u1, z0, z1, asa=None):
        fb(u0+.0025, u1-.0025, .531, .549, z0, z1, 'melamina_n', .0015)
        if asa is None: return
        o, du, dz = asa; c = FP(o, .578); d = Vector((DV[0], -DV[1], 0)); P = Vector((c[0], -c[1], dz)); D = d*.10 if du else Vector((0, 0, .11))
        finish(tube([P-D, P+D], .0052, 10), 'k', 'inox', r)
        for s in (-.8, .8): p = P+D*s; q = p-Vector((NV[0], -NV[1], 0))*.030; finish(tube([p, q], .004, 8), 'k', 'inox', r)
    zb, zc = K+.103, zt-.004; za = zc-.16
    for i in range(2): c = .80+.695*(i+.5); hoja(.80+.695*i, c, zb, zc, (c-.035, 0, za)); hoja(c, .80+.695*(i+1), zb, zc, (c+.035, 0, za))
    hoja(2.32, 2.73, zb, zc, (2.695, 0, za)); hoja(3.09, uq-.004, zb, zc, (3.125, 0, za)); hd = (zc-zb)/3
    for i in range(3): hoja(2.73, 3.09, zb+hd*i+.001, zb+hd*(i+1)-.001, (2.91, 1, zb+hd*(i+.62)))
    # lavadero de acero: poza y escurridor
    P = lambda u, vv, z: (FP(u, vv)[0], -FP(u, vv)[1], z); zt = top+.003
    b0, b1, bw0, bw1 = 1.00, 1.42, .125, .475; m = 'acero'; F = []
    for q in ((s0-.012, b0, w0-.012, w1+.012), (b0, b1, w0-.012, bw0), (b0, b1, bw1, w1+.012), (b1, 1.47, w0-.012, w1+.012), (1.88, s1+.012, w0-.012, w1+.012), (1.47, 1.88, w0-.012, .115), (1.47, 1.88, .475, w1+.012)): fb(*q, top-.004, zt, m, 0)
    bm = bmesh.new(); an = []
    for z, k, ex in ((zt, 0, 7), (zt-.012, .012, 6), (zt-.13, .024, 5), (zt-.150, .045, 4), (zt-.156, .10, 3)):
        L = []; cu, cv, hu, hv = (b0+b1)/2, (bw0+bw1)/2, (b1-b0)/2-k, (bw1-bw0)/2-k
        for i in range(40): t = 2*math.pi*i/40; c, s = math.cos(t), math.sin(t); L.append(bm.verts.new(P(cu+math.copysign(abs(c)**(2/ex), c)*hu, cv+math.copysign(abs(s)**(2/ex), s)*hv, z)))
        an.append(L)
    for A, B_ in zip(an, an[1:]):
        for i in range(40): bm.faces.new((A[i], B_[i], B_[(i+1) % 40], A[(i+1) % 40]))
    bm.faces.new(an[-1]); bm.normal_update()
    if sum(f.normal.z*f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    finish(bm, 'k', m, r); q = FP((b0+b1)/2, (bw0+bw1)/2); finish(lathe([(0, 0), (.035, 0), (.038, .003), (.030, .004), (0, .002)], 24, cap=False), 'k', 'cromo', r, (*q, zt-.157))
    # esquinas de la poza y escurridor acanalado
    bm = bmesh.new(); N = 44; prev = None
    for i in range(N+1):
        vv = .115+.36*i/N; h = zt-.007+.0055*math.cos(i/N*2*math.pi*11); cur = [bm.verts.new(P(1.47, vv, h-.006)), bm.verts.new(P(1.50, vv, h)), bm.verts.new(P(1.88, vv, h))]
        if prev: [bm.faces.new((prev[j], prev[j+1], cur[j+1], cur[j])) for j in (0, 1)]
        prev = cur
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    finish(bm, 'k', m, r)
    g = G(r, (*FP(1.21, .098), zt), 180+AF); g(lathe([(.028, 0), (.027, .008), (.020, .014), (.020, .05), (.013, .058)], 24), 'cromo'); g(tube(bend([(0, 0, .05), (0, 0, .30), (0, -.055, .345), (0, -.145, .30), (0, -.155, .285)], .06, 8), .0095, 14), 'cromo')
    for s in (-1, 1): g(tube([(s*.012, 0, .032), (s*.055, 0, .036)], .010, 12), 'cromo'); g(tube([(s*.050, 0, .036), (s*.078, -.012, .058)], .0055, 10), 'cromo')
    # repostero negro abierto
    z0, z1 = 1.155, 1.63; d = .345; t = .018; m = 'melamina_n'; U0, U1, U2 = 2.92, 3.58, 3.95
    for z in (z0, z1-t): fb(U0, U1, 0, d, z, z+t, m)
    fb(U0, U0+t, 0, d, z0+t, z1-t, 'gris', .001); fb(U0+t, U0+2*t, .002, d-.002, z0+t, z1-t, m, .001); fb(U1-t, U1, 0, d, z0+t, z1-t, m)
    for q in ((3.50, U1-t, z0+t, z1-t), (U0+2*t, 3.50, 1.49, z1-t)): fb(q[0], q[1], .001, .010, q[2], q[3], m, 0)
    for z in (z0, 1.42, z1-t): finish(prism([FP(U1, 0), FP(U2, 0), FP(U2, .10), FP(U2-.10, .27), FP(U1, .335)], z, z+t, .002), 'k', m, r)
    fb(U1, U2, .001, .010, z0+t, z1-t, m, 0)
    # tomacorrientes, llaves
    p = FP(3.29, 0); placa(r, *p, .86, 180+AF); p = FP(.50, 0); placa(r, *p, .90, 180+AF, w=.105); placa(r, .159, 3.18, 1.04, 90, 'llave', .074, .118); placa(r, .38, 4.42, .93, 180, 'llave', .074, .118) if False else None
    placa(r, 4.03, 4.37, .14, 90, w=.118); placa(r, 3.11, 2.844, .95, 0, 'llave'); placa(r, 3.46, 2.844, 1.26, 0, 'llave', .074, .118); placa(r, 1.16, 1.644, -.02, 0)
    g = G(r, (.29, 1.644, .30), 0); g(lathe([(0, 0), (.045, 0), (.045, .006), (.040, .010), (0, .010)], 28, cap=False), 'gris', rx=90)
    # muro bajo de la pared oeste
    boxp(.159, 1.644, K, .245, 4.40, .60, 'muro', r, .003); boxp(.159, 1.644, K, .275, 4.40, K+.17, 'muro', r, .003)
    led(r, 1.75, 3.05, T1, 8)
    # choques
    um = (ub+ue)/2; x, y = FP(um, .29); COL.append([round(x, 3), round(y, 3), round((ue-ub)/2, 3), .29, round(-AF, 2), K, .55]); col(PX0, PY, PX1, 5.35, K, .6); col(.159, 1.64, .26, 4.45, K, .6); a, b = FP((U0+U2)/2, d/2); COL.append([round(a, 3), round(b, 3), .52, .17, round(-AF, 2), 1.1, 1.7])

# ---------- patio y mampara ----------
def patio():
    r = 'patio'; q = 'cocina'; m = 'aluminio'; a, b = 1.57, 1.63; B_ = lambda x0, x1, z0, z1, y0=a, y1=b, mm=m, rr=.002: boxp(x0, y0, z0, x1, y1, z1, mm, q, rr)
    boxp(.159, 1.480, .398, 1.81, 1.656, .412, 'blanco', q, .003)
    B_(.159, .21, .412, T1); B_(1.765, 1.815, .412, T1); B_(1.765, 1.815, K, .412, 1.60, 1.665); B_(2.572, 2.609, K, T1); B_(.21, 1.765, .412, .445); B_(.21, 1.765, 1.72, 1.765); B_(.21, 1.765, T1-.035, T1); B_(1.815, 2.572, 1.745, 1.785); B_(1.815, 2.572, T1-.035, T1)
    B_(.985, .991, 1.765, T1-.035, 1.596, 1.604, rr=0)
    V = lambda x0, x1, y, z0, z1, mm='vidrio': caras([([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, 1, 0))], mm, q, 'nolm')
    V(.21, 1.765, 1.60, 1.765, T1-.035); V(1.815, 2.572, 1.60, 1.785, T1-.035, 'esm_patio')
    for x0, x1, y in ((.21, .75, 1.588), (.73, 1.29, 1.612), (1.27, 1.765, 1.588)):
        V(x0, x1, y, .445, 1.72)
        for x in ((x1-.006,) if y < 1.6 and x0 < .5 else ((x0+.006,) if y < 1.6 else (x0+.006, x1-.006))): B_(x-.006, x+.006, .445, 1.72, y-.008, y+.008, rr=0)
    # hoja de la puerta, abierta contra la pared (abre hacia la cocina)
    w, H = .752, 1.735-K-.008; ang = 88; L = (2.568, 1.632, K+.008); an = math.radians(180-ang); R = -math.degrees(an); mx = Matrix.Translation((w/2, 0, 0)); p = lambda bm, mm, **k: finish(bm, 'p', mm, q, L, R, mx=mx, **k)
    z = lambda v_: v_-L[2]; zs = (.60, 1.09, 1.14, 1.635); xs = (-.255, -.095, -.080, .080, .095, .255); t = .038
    for bx in ((-w/2, -.255, 0, H), (.255, w/2, 0, H), (-.255, .255, z(1.635), H), (-.255, .255, z(1.09), z(1.14)), (-.255, .255, z(.50), z(.60)), (-.255, .255, 0, .10)): p(rbox(bx[1]-bx[0], t, bx[3]-bx[2], .002, 1, ((bx[0]+bx[1])/2, 0, bx[2])), m)
    for x0, x1 in ((-.095, -.080), (.080, .095)): p(rbox(x1-x0+.012, t-.006, z(1.635)-z(.60), .001, 1, ((x0+x1)/2, 0, z(.60))), m)
    p(rbox(.51, .016, z(.50)-.10, 0, 1, (0, 0, .10)), m, smooth=False)
    for i in range(17): p(rbox(.014, .026, z(.50)-.10, .003, 1, (-.24+.03*i, 0, .10)), m)
    for z0, z1 in ((.60, 1.09), (1.14, 1.635)): bm = bmesh.new(); bm.faces.new([bm.verts.new(c) for c in ((-.255, 0, z(z0)), (.255, 0, z(z0)), (.255, 0, z(z1)), (-.255, 0, z(z1)))]); p(bm, 'esm_patio', smooth=False)
    for y in (-1, 1): p(lathe([(0, 0), (.027, 0), (.027, .006), (.012, .010), (.012, .04), (0, .04)], 20, cap=False), 'laton') if False else None; finish(lathe([(0, 0), (.027, 0), (.027, .006), (.012, .010), (.012, .045), (0, .045)], 20, cap=False), 'p', 'laton', q, L, R, mx=mx @ Matrix.Translation((w/2-.06, y*t/2, z(.55))) @ Matrix.Rotation(math.radians(90*y), 4, 'X')); p(tube(bend([(w/2-.06, y*.060, z(.55)), (w/2-.10, y*.062, z(.55)), (w/2-.17, y*.058, z(.545))], .02), .008, 10), 'laton')
    x, y = L[0]+math.cos(an)*w/2, L[1]+math.sin(an)*w/2; col(2.52, 1.63, 2.60, 2.40, K, 1.7)
    # ventanas de la pared este: la del baño de visita y la del vecino (solo por fuera)
    for y0, y1, vec in ((.89, 1.45, 0), (.11, .71, 1)):
        x0, x1 = (2.625, 2.665); mm = m; e = .026; W = lambda c0, c1, z0, z1, xa=x0, xb=x1: boxp(xa, c0, z0, xb, c1, z1, mm, r if vec else 'bano1', .002)
        W(y0, y1, 1.165, 1.165+e); W(y0, y1, 1.97-e, 1.97); W(y0, y0+e, 1.165+e, 1.97-e); W(y1-e, y1, 1.165+e, 1.97-e); W(y0+e, y1-e, 1.605, 1.640); W((y0+y1)/2-.012, (y0+y1)/2+.012, 1.165+e, 1.605)
        if vec: boxp(2.652, y0+e, 1.165+e, 2.656, y1-e, 1.97-e, 'vidrio_osc', r, 0, smooth=False)
        else: boxp(2.632, y0+e, 1.165+e, 2.638, y1-e, 1.97-e, 'vidrio_osc', r, 0, smooth=False); caras([([(2.645, y0+e, 1.165+e), (2.645, y1-e, 1.165+e), (2.645, y1-e, 1.97-e), (2.645, y0+e, 1.97-e)], (1, 0, 0))], 'esmerilado', 'bano1', 'nolm')
        if vec:
            for i in range(7): c = y0-.01+(y1-y0+.02)*i/6; boxp(2.578, c-.006, 1.15, 2.590, c+.006, 2.02, m, r, .001)
            for zz in (1.15, 1.28, 1.56, 2.00): boxp(2.574, y0-.02, zz, 2.594, y1+.02, zz+.022, m, r, .001)
    # panel amarillo con barras, arriba en la pared del fondo
    x0, x1, z0, z1 = .12, 2.10, 2.525, 4.1; bm = bmesh.new(); prev = None; n = 132
    for i in range(n+1):
        s = i/n*(x1-x0)/.18 % 1; h = -.085+.018*max(0, min(1, (abs(s-.5)-.22)*9)); cur = [bm.verts.new((x0+(x1-x0)*i/n, -h, zz)) for zz in (z0, z1)]
        if prev: bm.faces.new((prev[0], cur[0], cur[1], prev[1]))
        prev = cur
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    finish(bm, 'y', 'calamina', r, smooth=False, group='furn0')
    for i in range(11): c = x0+.02+(x1-x0-.04)*i/10; boxp(c-.008, -.045, z0, c+.008, -.029, z1, m, r, .001, group='furn0')
    for zz in (z0, 3.3, z1-.02): boxp(x0, -.047, zz, x1, -.027, zz+.022, m, r, .001, group='furn0')
    # lavadero de ropa enchapado en ceramico rojizo
    zr = .38; X0, X1, Y0, YM, Y1 = .175, .685, .13, .50, 1.05; T = 'tina'; e = .045; bx = lambda *c: boxp(*c, T, r, .004)
    bx(X0, YM, .02, X1, Y1, .065); bx(X0, Y1-e, .065, X1, Y1, zr); bx(X0, YM, .065, X1, YM+.03, .268); bx(X0, YM+.03, .065, X0+e, Y1-e, zr); bx(X1-e, YM+.03, .065, X1, Y1-e, zr)
    finish(extr([(YM+.03, .30), (YM+.03, .268), (Y0+.02, zr-.055), (Y0, zr-.04), (Y0, zr), (Y0+.03, zr)], 'x', X0, X1), 'l', T, r, smooth=False)
    for xx in (X0, X1-e): finish(extr([(YM+.03, .302), (YM+.03, zr), (Y0+.03, zr)], 'x', xx, xx+e), 'l', T, r, smooth=False)
    bx(X0, .27, .05, X1-.03, YM, .085); finish(lathe([(0, 0), (.022, 0), (.026, .010), (.020, .018), (0, .018)], 20, cap=False), 'l', 'negro', r, (.40, .56, .066))
    for yy in (.58, .95): finish(extr([(.27, PA), (.60, PA), (.60, PA+.05), (.535, PA+.09), (.50, PA+.20), (.515, PA+.32), (.62, .02), (.26, .02), (.36, PA+.32), (.375, PA+.18), (.34, PA+.08), (.27, PA+.05)], 'y', yy-.045, yy+.045), 'l', 'cemento', r, smooth=False)
    finish(tube([(.42, -.76, .02), (.42, -.76, PA+.02)], .026, 16), 'l', 'blanco', r); col(.16, .10, .70, 1.06, PA, .45)
    boxp(.159, -.003, PA, .235, 1.48, PA+.13, 'cemento', r, .006)
    # caño, plafon, tendedero, interruptor
    g = G(r, (.159, .84, .66), 90); g(lathe([(0, 0), (.028, 0), (.026, .008), (.012, .012), (0, .012)], 20, cap=False), 'celeste', rx=90); g(tube(bend([(0, 0, 0), (0, -.09, 0), (0, -.105, -.05)], .025), .010, 12), 'cromo'); g(tube([(0, -.05, .0), (0, -.05, .035)], .006, 8), 'cromo'); g(tube([(-.045, -.05, .038), (.02, -.05, .034)], .006, 8), 'celeste'); g(tube([(0, -.105, -.045), (0, -.105, -.075)], .007, 10), 'blanco')
    g = G(r, (.159, .57, 1.80), 90); g(lathe([(0, .055), (.05, .053), (.095, .038), (.112, .016), (.112, 0)], 40, cap=False), 'blanco', rx=90)
    boxp(.159, .02, 1.455, .172, .58, 1.495, 'negro', r, .002)
    for i in range(4):
        y = .06+.155*i; P = [(.176, -y, 1.475)]
        for k in range(1, 12): t = k/12; P.append((.176+2.40*t, -(y+.02*t+.03), 1.475-.09*t-.10*t*(1-t)))
        finish(tube(P+[(2.576, -(y+.05), 1.385)], .0022, 5), 'l', 'acero', r); finish(lathe([(0, 0), (.008, 0), (.008, .012), (0, .012)], 10, cap=False), 'l', 'acero', r, (.172, y, 1.475), 90, mx=Matrix.Rotation(math.radians(90), 4, 'X'))
    placa(r, .159, 1.40, .90, 90, 'llave')

# ---------- baño de visita ----------
def bano():
    r = 'bano1'; boxp(2.93, .894, K, 3.50, .902, T1, 'listelo', r, 0, smooth=False)
    g = G(r, (3.215, .902, K), 0); m = 'loza'; e = 2.35  # inodoro de una pieza
    g(loft([(0, 0, -.35, .105, .255, .30, 3), (.05, 0, -.35, .100, .245, .30, 3), (.18, 0, -.36, .112, .255, .30, 2.8), (.29, 0, -.39, .160, .285, .28, 2.5), (.365, 0, -.42, .186, .275, .25, e), (.392, 0, -.42, .187, .276, .25, e), (.398, 0, -.42, .180, .268, .245, e)], 48), m)
    g(loft([(.10, 0, -.16, .115, .16, .155, 4), (.30, 0, -.15, .165, .15, .145, 4), (.40, 0, -.125, .185, .13, .120, 4.5), (.62, 0, -.105, .195, .105, .100, 4.5), (.645, 0, -.105, .196, .106, .101, 4.5)], 48), m)
    g(loft([(.647, 0, -.105, .202, .112, .103, 4.5), (.672, 0, -.105, .204, .114, .104, 4.5), (.688, 0, -.105, .196, .106, .098, 4.5), (.692, 0, -.105, .170, .085, .080, 4)], 48), m)
    g(loft([(.400, 0, -.425, .188, .275, .205, e), (.416, 0, -.425, .191, .279, .207, e), (.434, 0, -.425, .188, .275, .205, e), (.443, 0, -.425, .160, .245, .180, e)], 48), m)
    g(lathe([(0, .002), (.026, .002), (.026, .008), (0, .010)], 24, cap=False), 'cromo', (0, -.105, .690)); col(3.02, .894, 3.41, 1.62, K, .5)
    g = G(r, (2.756, 2.16, K), 90); d = .42; h = .82  # lavatorio de pedestal
    g(loft([(0, 0, -.17, .105, .10, .09, 2.6), (.04, 0, -.17, .098, .092, .085, 2.6), (.30, 0, -.165, .075, .07, .07, 2.4), (.62, 0, -.17, .095, .09, .10, 2.4)], 40), m)
    cy = -.20; g(loft([(.60, 0, cy+.02, .10, .10, .12, 2.2), (.68, 0, cy, .19, .17, .19, 2.3), (.76, 0, cy, .25, .22, .20, 2.6), (h-.012, 0, cy, .265, .235, .20, 2.8), (h, 0, cy, .258, .228, .198, 2.8), (h, 0, cy-.025, .205, .165, .125, 2.4), (h-.03, 0, cy-.025, .19, .15, .11, 2.3), (h-.11, 0, cy-.02, .12, .09, .07, 2.1), (h-.125, 0, cy-.02, .03, .03, .03, 2)], 56), m)
    g(lathe([(.024, 0), (.024, .012), (.015, .02), (.013, .075), (.016, .085), (.016, .105), (0, .110)], 20), 'cromo', (0, -.052, h)); g(tube(bend([(0, -.052, h+.055), (0, -.12, h+.070), (0, -.150, h+.048)], .02), .009, 12), 'cromo'); g(tube([(-.03, -.052, h+.112), (.03, -.052, h+.112)], .006, 8), 'cromo'); col(2.756, 1.88, 3.21, 2.44, K, .6)
    # llave de paso empotrada y tomacorriente
    boxp(2.7565, 1.72, K+.17, 2.760, 1.96, K+.40, 'negro', r, 0, smooth=False)
    for zz in (.24, .33): finish(tube([(2.772, -1.74, K+zz), (2.772, -1.94, K+zz)], .011, 10), 'v', 'blanco', r); finish(lathe([(.016, 0), (.016, .02), (0, .02)], 12, cap=False), 'v', 'cromo', r, (2.775, 1.84, K+zz), 90, mx=Matrix.Rotation(math.radians(90), 4, 'X'))
    placa(r, 2.756, 1.77, .69, 90); led(r, 3.3, 1.85, T1, 13, .11)

# ---------- sala: puertas, placas, luces ----------
def sala1():
    r = 'sala'; puerta(3.894, 1.992, 4.046, 2.692, K, 1.87-K, (3.925, 2.655), -90, -1, 88, 'bano1')
    # puerta principal: cerrada, negra con apliques claros
    m = 'melamina_n'; ya, yb, zt = 2.95, 3.85, 1.45; boxp(9.695, ya, SA, 9.86, ya+.045, zt, m, r, .002); boxp(9.695, yb-.045, SA, 9.86, yb, zt, m, r, .002); boxp(9.695, ya+.045, zt-.045, 9.86, yb-.045, zt, m, r, .002); boxp(9.722, ya+.047, SA+.006, 9.765, yb-.047, zt-.047, m, r, .002)
    A = lambda y0, y1, z0, z1: boxp(9.7175, y0, SA+z0, 9.723, y1, SA+z1, 'perfil', r, .001)
    for y in (3.31, 3.455):
        for z in (.20, .36, 1.66, 1.82): A(y, y+.062, z, z+.085)
        A(y+.016, y+.046, .56, 1.52)
    g = G(r, (9.722, ya+.135, SA+.98), -90); g(rbox(.075, .010, .17, .002, 1, (0, -.005, 0)), 'acero'); g(tube(bend([(0, -.008, .035), (0, -.045, .035), (0, -.045, .135), (0, -.008, .135)], .012), .008, 10), 'acero'); g(lathe([(0, .02), (.016, .02), (.020, 0)], 20, cap=False), 'laton', (0, -.0, -.05), rx=90)
    # tablero electrico, intercomunicador, tomas
    g = G(r, (9.7, 4.22, .82), -90); g(rbox(.24, .020, .22, .006, 2, (0, -.010, 0)), 'blanco'); g(rbox(.17, .010, .07, .003, 1, (0, -.024, .085)), 'negro')
    for y, z, t in ((5.43, 1.56, 'toma'), (5.62, 1.57, 'llave'), (5.45, -.20, 'toma')): placa(r, 9.7, y, z, -90, t)
    for u, z in ((8.63, -.26), (5.31, -.39)): placa(r, *FP(u, 0), z, 180+AF)
    fb(9.33, 9.41, 0, .022, .84, .99, 'negro', .004, r); placa(r, 6.36, .144, -.09, 0, 'toma'); placa(r, 6.55, .144, -.08, 0, 'llave'); placa(r, 5.93, .144, 1.95, 0, '', .074, .074); placa(r, 5.255, .64, -.20, 90)
    led(r, 6.84, 1.95, T1, 9, .16); g = G(r, (6.94, 4.31, T1)); g(lathe([(.05, 0), (.05, -.018), (.038, -.030), (0, -.034)], 28, cap=False), 'blanco')

# ---------- lo que se ve por la ventana, cerca ----------
def primer_piso():
    plataforma(); rodapie(); escalera(); ventanas(); cocina1(); patio(); bano(); sala1()
