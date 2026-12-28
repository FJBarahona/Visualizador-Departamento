# Segundo piso tal como se ve en las fotos: pasadizo, baño compartido, Dormitorio 1 con su baño, Dormitorio 2 y Dormitorio 3.
# Medidas sacadas de las fotos (error de 2 a 5 cm); lo que no aparece en ninguna foto sigue el plano.
from piso1 import *
U = P2; TT = 5.40; TELA = ('cortina3', 'cortina3', 'cortina4')
RUMBO = {180: (0, -1), 90: (1, 0), 0: (0, 1), -90: (-1, 0)}  # hacia donde mira cada pared

def negra(room, x, y, z, rot, w=.118, h=.074, tipo='toma'):
    """placa negra; z = centro"""
    g = G(room, (x, y, z), rot); g(rbox(w, .010, h, .003, 2, (0, -.005, -h/2)), 'vidrio_negro')
    if tipo == 'doble':   # dos teclas, placa vertical
        g(rbox(w-.018, .003, h-.018, .002, 1, (0, -.0105, -h/2+.009)), 'negro'); g(rbox(w-.024, .002, .014, .001, 1, (0, -.0125, -.007)), 'gris')
        for zz in (-.040, .010): g(rbox(w-.030, .006, .030, .002, 2, (0, -.0135, zz), ), 'vidrio_negro')
    elif tipo == 'toma':
        for s in (-.026, .026): g(lathe([(.017, 0), (.016, .0015), (0, .0015)], 18, cap=False), 'negro', (s, -.010, 0), rx=90)
    else: g(rbox(.030 if w < .1 else .07, .004, .05, .001, 1, (0, -.011, -.025)), 'negro')

# ---------- ventanas de aluminio negro ----------
def vent(lado, a0, a1, z0, z1, c, mul=(), zs=None, vid='vidrio', room='dorm1', f=.035, corr=None):
    """lado S (pared de la calle, plano y=c) u O (pared oeste, plano x=c). mul: parantes; zs: hoja batiente del paño central; corr: ventana corrediza (z del travesaño, junta)"""
    m = 'aluminio'
    def B(a, b, c0, c1, v0=0, v1=.05, mm=m, r=.002):
        if lado == 'S': boxp(a, c-v1, c0, b, c-v0, c1, mm, room, r)
        else: boxp(c+v0, a, c0, c+v1, b, c1, mm, room, r)
    def V(a, b, c0, c1, v=.025):
        if lado == 'S': caras([([(a, c-v, c0), (b, c-v, c0), (b, c-v, c1), (a, c-v, c1)], (0, -1, 0))], vid, room, 'nolm')
        else: caras([([(c+v, a, c0), (c+v, b, c0), (c+v, b, c1), (c+v, a, c1)], (1, 0, 0))], vid, room, 'nolm')
    B(a0, a1, z0, z0+f); B(a0, a1, z1-f, z1); B(a0, a0+f, z0+f, z1-f); B(a1-f, a1, z0+f, z1-f)
    if corr:
        zt, j = corr; B(a0+f, a1-f, zt-.022, zt+.022); V(a0+f, a1-f, zt+.022, z1-f)
        for a, b, v, h, i, d in ((a0+f, j+.012, .012, .036, .016, .012), (j-.012, a1-f, .034, .010, .012, .010)):
            V(a, b, z0+f, zt-.022, v)
            for q in ((a, b, z0+f, z0+f+h), (a, a+i, z0+f+h, zt-.022), (b-d, b, z0+f+h, zt-.022)): B(*q, v-.008, v+.008, r=.001)
        return
    for q in mul: B(q-.024, q+.024, z0+f, z1-f, -.004, .066)
    cols = [a0+f]+[x for q in mul for x in (q-.024, q+.024)]+[a1-f]
    for i in range(0, len(cols), 2):
        a, b = cols[i], cols[i+1]
        if zs and i == 2:
            zt, s = zs, .052; B(a, b, zt-.028, zt+.028, -.004, .066); V(a, b, zt+.028, z1-f)
            for q in ((a, b, z0+f, z0+f+s), (a, b, zt-.028-s, zt-.028), (a, a+s, z0+f+s, zt-.028-s), (b-s, b, z0+f+s, zt-.028-s)): B(*q, .008, .058)
            V(a+s, b-s, z0+f+s, zt-.028-s); k = (a+b)/2; B(k-.06, k+.06, z0+f+s+.004, z0+f+s+.018, .056, .080, r=.003); B(k-.05, k+.012, z0+f+s+.014, z0+f+s+.026, .070, .086, r=.003)
        else: V(a, b, z0+f, z1-f)

def reja_o(y0, y1, z0, z1, x=-.19):
    g = dict(group='nolm'); n = 4; d = .154
    for i in range(n): c = (y0+y1)/2+d*(i-(n-1)/2); boxp(x-.017, c-.017, z0-.08, x+.017, c+.017, z1+.02, 'reja', 'exterior', 0, **g)
    for z, h in ((z1-.16, .09), (z0-.10, .04)): boxp(x-.02, y0-.04, z, x+.02, y1+.04, z+h, 'reja', 'exterior', 0, **g)

def cort(lado, a0, a1, c, zt, zv, zb, room, seed):
    """cortina gris; lado S u O como las ventanas; c = plano de la pared"""
    if lado == 'S': cortina_r(-a1, -a0, zt, zv, zb, room, seed, lambda u, v: (-u, c-v), (0, -1), TELA, .057, .10)
    else: cortina_r(a0, a1, zt, zv, zb, room, seed, lambda u, v: (c+v, u), (1, 0), TELA, .057, .10)

def riel(lado, a0, a1, c, z, room, d=.098):
    q = (a0, c-d-.012, z, a1, c-d+.012, z+.018) if lado == 'S' else (c+d-.012, a0, z, c+d+.012, a1, z+.018); boxp(*q, 'blanco', room, .002)
    for t in (.04, .5, .96):
        a = a0+(a1-a0)*t; q = (a-.012, c-d, z+.018, a+.012, c-d+.024, min(z+.05, TT)) if lado == 'S' else (c+d-.024, a-.012, z+.018, c+d, a+.012, min(z+.05, TT)); boxp(*q, 'blanco', room, .001)

# ---------- puertas ----------
def tabla(w, t, H, hueco=None):
    """hoja de puerta con hueco rectangular para el vidrio (centrada en x, base z=0)"""
    if not hueco: return rbox(w, t, H, .002, 1)
    X = (-w/2, hueco[0], hueco[1], w/2); Z = (0, hueco[2], hueco[3], H); bm = bmesh.new(); v = {}
    P = lambda i, j, s: v.setdefault((i, j, s), None) or v.__setitem__((i, j, s), bm.verts.new((X[i], s*t/2, Z[j]))) or v[i, j, s]
    for s in (-1, 1):
        for i in range(3):
            for j in range(3):
                if (i, j) != (1, 1): bm.faces.new([P(i, j, s), P(i+1, j, s), P(i+1, j+1, s), P(i, j+1, s)])
    bd = [((i, 0), (i+1, 0)) for i in range(3)]+[((i, 3), (i+1, 3)) for i in range(3)]+[((0, j), (0, j+1)) for j in range(3)]+[((3, j), (3, j+1)) for j in range(3)]+[((1, 1), (2, 1)), ((1, 2), (2, 2)), ((1, 1), (1, 2)), ((2, 1), (2, 2))]
    for a, b in bd: bm.faces.new([P(*a, -1), P(*b, -1), P(*b, 1), P(*a, 1)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def puerta2(x0, y0, x1, y1, hinge, cerr, abre, ang, room, fuera, vidrio=True, h=2.15, hz=(.265, 1.885)):
    """puerta del segundo piso: madera rojiza, tres varillas y franja de vidrio pavonado, chapa de perilla. fuera = (x,y) hacia el pasadizo"""
    m = 'caoba'; t = .045; hor = (x1-x0) > (y1-y0); z = U; e = .014
    if hor: J = [(x0, y0-e, x0+t, y1+e), (x1-t, y0-e, x1, y1+e)]; D = (x0, y0-e, x1, y1+e)
    else: J = [(x0-e, y0, x1+e, y0+t), (x0-e, y1-t, x1+e, y1)]; D = (x0-e, y0, x1+e, y1)
    for a, b, c, d in J: boxp(a, b, z, c, d, z+h-t, m, room, .003, grain=2)
    boxp(D[0], D[1], z+h-t, D[2], D[3], z+h, m, room, .003)
    w = ((x1-x0) if hor else (y1-y0))-2*t-.005; H = h-t-.010; c0 = math.radians(cerr); a = math.radians(cerr+(ang if abre > 0 else -ang)); L = (hinge[0], hinge[1], z+.006); R = -math.degrees(a)
    s = 1 if math.sin(c0)*fuera[0]-math.cos(c0)*fuera[1] > 0 else -1   # cara de la hoja que da al pasadizo
    mx = Matrix.Translation((w/2, 0, 0)); p = lambda bm, mm, at=(0, 0, 0), rx=0, **k: finish(bm, 'p', mm, room, L, R, mx=mx @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(rx), 4, 'X'), **k)
    hu = (-w/2+.130, -w/2+.312, *hz) if vidrio else None; p(tabla(w, .04, H, hu), m, smooth=False if vidrio else 'w', grain=2)
    if vidrio:
        bm = bmesh.new(); bm.faces.new([bm.verts.new((x, 0, zz)) for x, zz in ((hu[0], hu[2]), (hu[1], hu[2]), (hu[1], hu[3]), (hu[0], hu[3]))]); p(bm, 'esm_int', smooth=False)
        for y in (-.0195, .0195):
            for b in (rbox(hu[1]-hu[0]+.016, .008, .010, .002, 1, ((hu[0]+hu[1])/2, y, hu[2]-.004)), rbox(hu[1]-hu[0]+.016, .008, .010, .002, 1, ((hu[0]+hu[1])/2, y, hu[3]-.006)), rbox(.010, .008, hu[3]-hu[2], .002, 1, (hu[0]+.001, y, hu[2])), rbox(.010, .008, hu[3]-hu[2], .002, 1, (hu[1]-.001, y, hu[2]))): p(b, m)
    for d in (.155, .201, .247): p(rbox(.0075, .004, H-.135, .001, 1, (w/2-d, s*.0205, .08)), 'acero')
    for y in (-1, 1): p(lathe([(0, 0), (.033, 0), (.033, .004), (.026, .010), (.013, .014), (.012, .030), (.022, .036), (.029, .050), (.028, .062), (.016, .071), (0, .072)], 28, cap=False), 'bronce', (w/2-.060, y*.020, 1.085), 90*(-y))
    p(rbox(.004, .022, .055, .001, 1, (w/2, 0, 1.058)), 'laton')
    for zz in (.20, 1.02, 1.86): p(lathe([(0, 0), (.0065, 0), (.0065, .095), (0, .095)], 12, cap=False), 'laton', (-w/2-.003, -s*.022, zz))

# ---------- closet abierto de melamina ----------
CLO = dict(p=.105, t=2.165, cubos=(.52, .845, 1.18, 1.545, 1.86), izq=1.155, der=(1.785, .47), tubos=(2.09, 1.06, 1.695), y0=.095, zoc=True, mp='cedro')
def closet(room, loc, rot, w, d, xi, xd, **o):
    """loc = centro del frente, en el piso; el fondo queda a +d. xi/xd: eje de los dos paneles verticales. z medidos en las fotos"""
    g = G(room, loc, rot); m = 'melamina_w'; o = {**CLO, **o}; t = .018; y0 = o['y0']; dp = d-y0; yc = y0+dp/2; b = lambda x0, x1, z0, z1, mm=m, ya=y0, yb=d, r=.0015, **k: g(rbox(x1-x0, yb-ya, z1-z0, r, 1, ((x0+x1)/2, (ya+yb)/2, z0)), mm, **k)
    A, B_ = -w/2, w/2; zp = o['p']; zt = o['t']; zi = o['izq']; zd = o['der']; za = o['tubos']
    b(A, B_, 0, zp-.004, 'cedro', .004, d, 0, grain=0, smooth=False); b(A, B_, zp-.004, zp, o['mp'], .0, d, 0, grain=0, smooth=False); g(tube([(A, .001, zp-.012), (B_, .001, zp-.012)], .010, 10), 'cedro')
    if o['zoc']: b(A, B_, .0, .055, 'zocalo', -.010, .004, .002)
    else: b(A, B_, 0, zp-.026, 'cedro', -.008, .005, .003, grain=0)   # moldura del mismo color
    for i in (1, 2): b(A+w*i/3-.0008, A+w*i/3+.0008, zp, zp+.0004, 'negro', .02, d, 0, smooth=False)
    b(A, B_, zt-t, zt)
    for x in (xi, xd): b(x-t/2, x+t/2, zp, zt-t, grain=2)
    for z in o['cubos']: b(xi+t/2, xd-t/2, z-t, z, r=.001)
    for z in (zi,): b(A, xi-t/2, z-t, z)
    for z in zd: b(xd+t/2, B_, z-t, z)
    R = .013
    for x0, x1, z in ((A, xi-t/2, za[0]), (A, xi-t/2, za[1]), (xd+t/2, B_, za[2])):
        g(tube([(x0+.004, y0+.31, z), (x1-.004, y0+.31, z)], R, 16), 'cromo')
        for x, k in ((x0, 1), (x1, -1)): g(lathe([(0, 0), (.024, 0), (.024, .004), (.017, .010), (.017, .014)], 20, cap=False), 'cromo', (x, y0+.31, z), ry=90*k)
    for x, k, z in ((A, 1, zt-t), (A, 1, zi-t), (B_, -1, zt-t), (B_, -1, zd[0]-t)): g(extr([(-y0-.05, z), (-d+.06, z), (-d+.06, z-.055), (-y0-.085, z-.055), (-y0-.05, z-.035)], 'x', x, x+k*t), m, smooth=False)

# ---------- aparatos de baño ----------
def wc(room, x, y, rot, m='loza'):
    g = G(room, (x, y, U), rot); e = 2.35
    g(loft([(0, 0, -.35, .105, .255, .30, 3), (.05, 0, -.35, .100, .245, .30, 3), (.18, 0, -.36, .112, .255, .30, 2.8), (.29, 0, -.39, .160, .285, .28, 2.5), (.365, 0, -.42, .186, .275, .25, e), (.392, 0, -.42, .187, .276, .25, e), (.398, 0, -.42, .180, .268, .245, e)], 48), m)
    g(loft([(.10, 0, -.16, .115, .16, .155, 4), (.30, 0, -.15, .165, .15, .145, 4), (.40, 0, -.125, .185, .13, .120, 4.5), (.62, 0, -.105, .195, .105, .100, 4.5), (.695, 0, -.105, .196, .106, .101, 4.5)], 48), m)
    g(loft([(.697, 0, -.105, .202, .112, .103, 4.5), (.722, 0, -.105, .204, .114, .104, 4.5), (.738, 0, -.105, .196, .106, .098, 4.5), (.742, 0, -.105, .170, .085, .080, 4)], 48), m)
    g(loft([(.400, 0, -.425, .188, .275, .205, e), (.416, 0, -.425, .191, .279, .207, e), (.434, 0, -.425, .188, .275, .205, e), (.443, 0, -.425, .160, .245, .180, e)], 48), m)
    g(lathe([(0, .002), (.026, .002), (.026, .008), (0, .010)], 24, cap=False), 'cromo', (0, -.105, .740))

def lavabo(room, x, y, rot, m='loza', h=.875, a=.275):
    """lavatorio de pedestal con griferia monocomando"""
    g = G(room, (x, y, U), rot); cy = -.215
    g(loft([(0, 0, -.19, .115, .105, .10, 2.6), (.05, 0, -.19, .105, .097, .092, 2.6), (.30, 0, -.185, .080, .075, .075, 2.4), (h-.18, 0, -.19, .100, .095, .11, 2.4)], 44), m)
    g(loft([(h-.215, 0, cy+.02, .10, .10, .12, 2.2), (h-.15, 0, cy, .20, .175, .19, 2.4), (h-.07, 0, cy, a-.018, .235, .205, 2.7), (h-.014, 0, cy, a, .250, .213, 2.9), (h-.003, 0, cy, a-.004, .247, .212, 2.9), (h, 0, cy, a-.014, .238, .206, 2.9), (h, 0, cy-.035, a-.060, .172, .118, 2.35), (h-.012, 0, cy-.035, a-.072, .160, .108, 2.3), (h-.075, 0, cy-.03, a-.115, .118, .085, 2.2), (h-.120, 0, cy-.025, .085, .070, .055, 2.1), (h-.130, 0, cy-.02, .03, .03, .03, 2)], 60), m)
    g(lathe([(0, 0), (.021, 0), (.021, .003), (0, .003)], 18, cap=False), 'cromo', (0, cy-.02, h-.129)); g(lathe([(0, .0), (.009, 0), (.009, .003), (0, .003)], 14, cap=False), 'negro', (0, cy+.068, h-.05), rx=62)
    g(lathe([(.027, 0), (.026, .006), (.022, .012), (.021, .060), (.024, .072), (.022, .092), (.012, .102), (0, .104)], 26, cap=False), 'cromo', (0, -.062, h)); g(tube(bend([(0, -.075, h+.048), (0, -.150, h+.060), (0, -.176, h+.036)], .02), .0105, 14), 'cromo'); g(tube([(0, -.060, h+.098), (0, -.105, h+.124), (0, -.150, h+.130)], .0065, 10), 'cromo')

def ducha2(room, x, y, rot, zr, zl, dl=0):
    """rociador y llave empotrada en la pared"""
    g = G(room, (x, y, 0), rot); g(lathe([(0, 0), (.034, 0), (.032, .006), (.014, .014), (.012, .020)], 26, cap=False), 'cromo', (0, 0, zr), rx=90)
    g(tube(bend([(0, -.002, zr), (0, -.105, zr+.004), (0, -.180, zr-.062)], .06, 8), .0095, 14), 'cromo'); g(lathe([(0, .052), (.013, .050), (.017, .034), (.034, .026), (.050, .020), (.052, 0), (.046, -.003), (0, -.004)], 32, cap=False), 'cromo', (0, -.196, zr-.106), rx=-24)
    g(lathe([(0, 0), (.044, 0), (.043, .006), (.030, .012), (.023, .016), (.023, .046), (.018, .054), (0, .055)], 30, cap=False), 'cromo', (dl, 0, zl), rx=90); g(tube(bend([(dl, -.040, zl), (dl, -.066, zl-.004), (dl, -.072, zl-.055)], .02), .0068, 12), 'cromo')

def plafon(room, x, y, w):
    """plafon de sobreponer, blanco, en forma de media luna"""
    g = G(room, (x, y, TT)); g(lathe([(.112, 0), (.114, -.018), (.108, -.026)], 44, cap=False), 'blanco'); g(lathe([(.106, -.022), (.100, -.052), (.080, -.075), (.045, -.090), (0, -.094)], 44, cap=False), 'plastico'); LUZ.append((x, y, TT-.11, w, .22))

def valvulas(room, x, y, z, rot, w=.235, h=.20):
    """cajuela negra con las llaves de agua"""
    g = G(room, (x, y, z), rot); g(rbox(w, .006, h, .001, 1, (0, -.003, -h/2)), 'vidrio_negro')
    for s in (-.055, .055): g(lathe([(0, 0), (.013, 0), (.012, .018), (0, .018)], 16, cap=False), 'cromo', (s, -.006, .01), rx=90)
    g(rbox(.030, .010, .010, .002, 1, (0, -.010, .038)), 'borla')

def bano2():
    r = 'bano2'; boxp(4.497, 1.841, U+.16, 4.868, 1.849, TT, 'listelo', r, 0, smooth=False)
    wc(r, 4.683, 1.841, 180); lavabo(r, 3.985, 1.849, 180); col(4.45, 1.10, 4.90, 1.85, U, U+.8); col(3.70, 1.36, 4.27, 1.85, U, U+.9)
    vent('O', .898, 1.468, 4.28, TT, 2.700, room=r, vid='esmerilado2', f=.014, corr=(5.075, 1.19))
    # sardinel de la ducha, juntas del piso hacia el sumidero
    boxp(3.612, .898, U, 3.700, 1.849, U+.140, 'bano_n45', r, 0, smooth=False); boxp(3.610, .898, U+.140, 3.702, 1.849, U+.150, 'bano_b45', r, .002); boxp(3.608, 1.376, U+.1495, 3.704, 1.380, U+.1505, 'negro', r, 0, smooth=False); col(3.612, .898, 3.70, 1.849, U, U+.15)
    c = (3.01, 1.41); finish(lathe([(0, .0035), (.036, .0035), (.040, 0)], 26, cap=False), 'd', 'inox', r, (*c, U))
    for i in range(5): boxp(c[0]-.026, c[1]-.022+.011*i-.0018, U+.0036, c[0]+.026, c[1]-.022+.011*i+.0018, U+.0042, 'negro', r, 0, smooth=False)
    for ex, ey in ((2.803, 1.847), (3.610, 1.847), (3.610, .900), (2.803, .900)):  # juntas en diagonal hacia el sumidero
        d = Vector((ex-c[0], ey-c[1])); n = Vector((-d.y, d.x)).normalized()*.0016; i = d.normalized()*.042; caras([([(c[0]+i.x+n.x, c[1]+i.y+n.y, U+.0012), (ex+n.x, ey+n.y, U+.0012), (ex-n.x, ey-n.y, U+.0012), (c[0]+i.x-n.x, c[1]+i.y-n.y, U+.0012)], (0, 0, 1))], 'junta', r, 'furn1')
    ducha2(r, 3.230, 1.849, 180, 4.943, 4.045); negra(r, 4.40, 1.849, 4.205, 180); negra(r, 5.112, 1.028, 4.24, -90, .074, .118, 'llave'); valvulas(r, 5.112, 1.534, 3.085, -90)
    plafon(r, 4.45, .98, 9); LUZ.append((3.2, 1.35, TT-.02, 3, .2))

def bano3():
    r = 'bano3'; boxp(4.015, 4.912, U, 4.023, 5.282, TT, 'listelo', r, 0, smooth=False)
    wc(r, 4.023, 5.097, 90, 'loza_c'); lavabo(r, 4.015, 4.36, 90, 'loza_c'); col(4.015, 4.88, 4.74, 5.31, U, U+.8); col(4.015, 4.08, 4.49, 4.64, U, U+.9)
    vent('S', 4.015, 5.112, 3.865, TT, 6.405, (4.246, 4.868), 5.045, 'esmerilado', r)
    # bandeja de la ducha: escalon enchapado
    boxp(4.015, 5.523, U, 5.112, 6.293, U+.160, 'bano_c', r, 0, smooth=False); finish(tube([(4.015, -5.524, U+.158), (5.112, -5.524, U+.158)], .005, 8), 'd', 'perfil', r); col(4.015, 5.523, 5.112, 6.293, U, U+.16)
    c = (4.56, 5.93); finish(lathe([(0, .0035), (.036, .0035), (.040, 0)], 26, cap=False), 'd', 'inox', r, (*c, U+.16)); ducha2(r, 4.015, 5.745, 90, 4.971, 4.106, -.02)
    placa(r, 4.015, 4.13, 4.31, 90); placa(r, 4.15, 3.995, 4.29, 0); valvulas(r, 4.235, 3.995, 3.18, 0); plafon(r, 4.49, 4.40, 9); LUZ.append((4.56, 5.7, TT-.02, 2, .2)); placa(r, 4.345, 3.995, 4.33, 0, 'llave', .074, .118)

def dorm1():
    r = 'dorm1'
    for y0, y1 in ((2.12, 2.82), (3.385, 4.085)):
        vent('O', y0, y1, 3.78, TT, -.03, room=r, f=.014); reja_o(y0, y1, 3.78, TT); a, b, c, d, k = y0+.014, y1-.014, 3.794, TT-.014, .030  # marco negro delgado y hoja gris
        for q in ((a, b, c, c+k), (a, b, d-k, d), (a, a+k, c+k, d-k), (b-k, b, c+k, d-k)): boxp(-.028, q[0], q[2], .004, q[1], q[3], 'gris', r, .002)
    vent('S', .905, 3.10, 3.79, TT, 5.60, (1.690, 2.382), 5.010, room=r)
    # cortinas y rieles
    for a, b, z in ((3.262, 4.34, 5.372), (1.86, 2.93, 5.372)): riel('O', a, b, .065, z, r)
    cort('O', 3.97, 4.32, .065, 5.385, 5.03, 3.12, r, 11); cort('O', 1.875, 2.215, .065, 5.385, 5.03, 3.12, r, 12)
    riel('S', .76, 3.19, 5.50, 5.350, r); cort('S', 2.77, 3.12, 5.50, 5.365, 4.95, 3.17, r, 13); cort('S', .79, 1.20, 5.50, 5.365, 4.95, 3.17, r, 14)
    finish(tube(bend([(.185, -1.90, 5.37), (.150, -1.885, 4.15), (.165, -1.90, 4.10), (.180, -1.925, 4.15), (.200, -1.915, 5.37)], .02), .0022, 5), 'r', 'blanco', r)
    closet(r, (3.216, 4.7475, U), -90, 1.505, .647, 4.674-4.7475, 4.974-4.7475); col(3.24, 3.995, 3.863, 5.50, U, TT)
    placa(r, .065, 5.355, 4.885, 90); negra(r, .065, 5.19, 4.885, 90); negra(r, .065, 5.176, 3.265, 90); negra(r, 1.936, 5.50, 3.32, 180); negra(r, 2.365, 1.648, 3.29, 0); negra(r, 4.235, 1.996, 3.31, 0); negra(r, 4.09, 3.848, 3.21, 180); negra(r, 5.112, 3.115, 4.285, -90, .074, .118, 'llave')
    LUZ.append((2.4, 3.2, TT-.02, 8, .3))

def dorm2():
    """medido en cinco fotos: la pared oeste entra 4 cm despues de la columna; closet como el del Dormitorio 1, un poco mas ancho y bajo"""
    r = 'dorm2'; O1, O2, E = 5.372, 5.41, 7.985
    vent('S', 5.62, 7.76, 3.77, TT, 6.135, (6.455, 7.197), 5.0, room=r); riel('S', 5.52, E-.01, 6.04, 5.350, r); cort('S', 7.535, 7.94, 6.04, 5.365, 4.98, 3.05, r, 15); cort('S', 5.53, 5.95, 6.04, 5.365, 4.98, 3.03, r, 16)
    q = [(5.555, 5.945, 5.345), (5.545, 5.932, 4.75), (5.578, 5.925, 4.16), (5.566, 5.925, 4.105), (5.548, 5.925, 4.092), (5.530, 5.925, 4.105), (5.520, 5.925, 4.16), (5.535, 5.932, 4.75), (5.543, 5.945, 5.345)]; finish(tube([(x, -y, z) for x, y, z in q], .0016, 6), 'x', 'blanco', r)   # cordon de la cortina
    negra(r, E, 5.81, 3.25, -90); negra(r, E, 3.85, 3.26, -90); negra(r, O1, 4.11, 3.23, 90); negra(r, 6.372, 3.045, 4.213, 0, .066, .118, 'doble'); placa(r, O2, 5.0, 4.79, 90, 'ciega', .075, .118)
    closet(r, (7.214, 3.07, U), 0, 1.542, .66, -.146, .178, p=.066, t=2.135, cubos=(.523, .847, 1.171, 1.489, 1.799), izq=1.084, der=(1.751, .425), tubos=(2.033, .996, 1.656), y0=.05, zoc=False, mp='cedro2')
    col(6.443, 2.41, E, 3.07, U, TT); LUZ.append((6.6, 4.0, TT-.02, 8, .3))

def closet3(r, x0, xb, y0, yp, y1, yv):
    """closet del Dormitorio 3: un solo panel vertical (yv); a la izquierda repisas con mensulas y tubo, a la derecha cubos hasta la pared.
    x0 = frente, xb = fondo, y0 = pared norte (detras del pilar), yp = cara del pilar, y1 = pared sur"""
    m = 'melamina_w'; t = .018; f = x0+.088; zp = U+.072; b = lambda a, c, z0, z1, mm=m, xa=f, xf=xb, q=.0015, **k: boxp(xa, a, z0, xf, c, z1, mm, r, q, **k)
    b(yp, y1, U, zp-.004, 'cedro2', x0+.004, xb, 0, grain=1, smooth=False); b(y0, y1, zp-.004, zp, 'cedro2', x0, xb, 0, grain=1, smooth=False)
    finish(tube([(x0+.001, -yp, zp-.012), (x0+.001, -y1, zp-.012)], .010, 10), 'c', 'cedro2', r); b(yp, y1, U, U+.050, 'cedro2', x0-.008, x0+.005, .003, grain=1)
    for y in (yp+(y1-yp)/3, yp+(y1-yp)*2/3): boxp(x0+.02, y-.0008, zp, xb, y+.0008, zp+.0004, 'negro', r, 0, smooth=False)
    zt = U+2.140; b(y0, y1, zt-t, zt); b(yv-t/2, yv+t/2, zp, zt-t, grain=2)
    for z in (1.820, 1.505, 1.195, .885, .570): b(yv+t/2, y1, U+z-t, U+z, q=.001)
    for z in (1.750, .440): b(y0, yv-t/2, U+z-t, U+z)
    def mensula(y, z, xa, xf, s):   # tira con la punta redondeada
        k = [(xa+.048*(1-math.cos(a)), z-.050+.050*(1-math.sin(a))) for a in [i*math.pi/16 for i in range(9)]]; finish(extr([(xa, z)]+k+[(xf, z-.050), (xf, z)], 'y', y, y+s*t), 'c', m, r, smooth=False)
    for z, xf in ((2.140, x0+.40), (1.750, x0+.36), (.440, x0+.30)): mensula(yp, U+z-t, f+.012, x0+.331, 1); mensula(y0, U+z-t, x0+.331, xb-.10, 1)
    b(yv+t/2, yv+t/2+t, U+.52, U+.552, xa=f+.02, xf=xb-.1)
    xt, zz = 10.10, U+1.665; finish(tube([(xt, -y0-.004, zz), (xt, -yv+t/2+.004, zz)], .013, 16), 'c', 'cromo', r)
    for y, a in ((y0, 90), (yv-t/2, -90)): finish(lathe([(0, 0), (.024, 0), (.024, .004), (.017, .010), (.017, .014)], 20, cap=False), 'c', 'cromo', r, mx=Matrix.Translation((xt, -y, zz)) @ Matrix.Rotation(math.radians(a), 4, 'X'))

def dorm3():
    """medido en cinco fotos: viga alta de norte a sur, dintel antes del tramo de la ventana, closet abierto entre el pilar y la pared"""
    r = 'dorm3'; W, YS = 8.130, 6.95
    vent('S', 8.182, 9.40, 3.78, TT, 7.045, (8.492, 9.083), 5.01, room=r); riel('S', 8.20, 9.55, YS, 5.350, r); cort('S', 9.195, 9.505, YS, 5.365, 4.99, 3.09, r, 17); cort('S', 8.195, 8.475, YS, 5.365, 4.99, 3.04, r, 18)
    closet3(r, 9.748, 10.457, 4.586, 4.764, 5.88, 5.535); col(9.80, 4.586, 10.457, 5.88, U, TT)
    negra(r, 10.250, 4.432, 4.822, 180); placa(r, 10.117, 4.432, 4.852, 180, 'ciega'); negra(r, 10.222, 4.432, 3.272, 180); negra(r, 8.295, 1.398, 3.298, 0); negra(r, 10.565, 1.95, 3.232, -90)
    negra(r, W, 5.90, 3.255, 90); negra(r, W, 3.495, 3.24, 90); negra(r, 6.81, 2.30, 4.255, 180, .066, .118, 'doble')
    led(r, 8.95, 2.75, TT, 7, .15); LUZ.append((8.85, 5.9, TT-.02, 4, .3)); LUZ.append((7.3, 1.85, TT-.02, 5, .2))

def pasadizo():
    r = 'hall'; w = lambda y, z, t, **k: placa(r, 5.26, y, z, 90, t, **k)
    w(1.145, 4.02, 'llave'); w(1.012, 4.03, 'toma'); w(1.03, 3.30, 'toma')
    g = G(r, (6.10, .149, 5.0), 0); g(rbox(.10, .022, .030, .003, 1, (0, -.011, 0)), 'gris'); g(rbox(.014, .030, .055, .002, 1, (.022, -.015, -.035)), 'gris')  # soporte de la luz de emergencia
    LUZ.append((5.8, 1.7, TT-.02, 13, .3))
    # foco colgante sobre la escalera
    x, y = 7.05, .70; finish(tube([(x, -y, TT), (x, -y, TT-.42)], .0028, 6), 'f', 'negro', 'sala'); finish(lathe([(0, 0), (.040, 0), (.038, -.014), (0, -.020)], 20, cap=False), 'f', 'blanco', 'sala', (x, y, TT)); finish(lathe([(.012, .05), (.017, .045), (.018, .0), (.014, -.004)], 18, cap=False), 'f', 'negro', 'sala', (x, y, TT-.45))
    finish(lathe([(.012, 0), (.014, -.014), (.029, -.046), (.031, -.064), (.024, -.084), (.010, -.093), (0, -.094)], 26, cap=False), 'f', 'plastico', 'sala', (x, y, TT-.452)); LUZ.append((x, y, TT-.60, 9, .12))

def segundo_piso():
    p = puerta2
    p(5.112, .149, 5.26, .849, (5.135, .196), 90, 1, 82, 'bano2', (1, 0), False); p(5.112, 1.996, 5.26, 2.898, (5.135, 2.043), 90, 1, 80, 'dorm1', (1, 0)); p(4.412, 3.848, 5.112, 3.995, (5.065, 3.972), 180, -1, 82, 'bano3', (0, -1), False)
    p(5.38, 2.898, 6.30, 3.045, (5.427, 3.022), 0, 1, 84, 'dorm2', (0, -1), hz=(.215, 1.885)); p(6.32, 1.398, 6.509, 2.30, (6.486, 1.445), 90, -1, 80, 'dorm3', (-1, 0))
    bano2(); bano3(); dorm1(); dorm2(); dorm3(); pasadizo()
    ventana(1.352, 1.60, (-.01, .825), 3.8, 90, 'patio')
