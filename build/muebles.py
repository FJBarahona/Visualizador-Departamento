# Muebles sueltos (solo version amoblada).
from piso2 import *
import barrio

def sofa(room, loc, rot, w, n, brazo_i=True, brazo_d=True, d=.86):
    g = G(room, loc, rot); a = .16; x0 = -w/2+(a if brazo_i else 0); x1 = w/2-(a if brazo_d else 0); s = (x1-x0)/n
    g(rbox(w-.04, d-.06, .20, .02, 3, (0, 0, .11)), 'sofa')
    g(soft(w-.02, .20, .56, .07, .0, .004, 12, 1, (0, d/2-.10, .22)), 'sofa')
    for i in range(n):
        cx = x0+s*(i+.5); g(soft(s-.012, d-.24, .17, .05, .022, .004, 9, i, (cx, -.10, .30)), 'sofa')
        g(soft(s-.02, .19, .40, .07, .0, .006, 9, i+5, (0, 0, 0), belly=.0), 'sofa', (cx, d/2-.27, .45), rx=-12)
    for on, x in ((brazo_i, -w/2+a/2), (brazo_d, w/2-a/2)):
        if on: g(soft(a, d-.02, .50, .055, .0, .003, 9, 3, (x, 0, .10)), 'sofa')
    for x in (-w/2+.09, w/2-.09):
        for y in (-d/2+.09, d/2-.09): g(lathe([(.018, 0), (.024, .11)], 14), 'madera_osc', (x, y, 0))

def silla(room, loc, rot):
    g = G(room, loc, rot)
    g(soft(.45, .44, .07, .03, .012, .0, 7, 0, (0, 0, .43)), 'tapiz')
    bm = soft(.43, .055, .40, .025, 0, 0, 9, 0)
    for v in bm.verts: v.co.y += .10*(v.co.x/.215)**2*-.45; v.co.x *= 1-.06*(v.co.z/.4)
    g(bm, 'tapiz', (0, .20, .52), rx=-9)
    for x in (-1, 1):
        g(tube([(x*.185, -.17, .435), (x*.205, -.205, 0)], .0145, 10), 'madera_osc')
        g(tube([(x*.17, .255, .80), (x*.18, .19, .45), (x*.20, .235, 0)], .0145, 10), 'madera_osc')
    for y in (-.17, .18): g(rbox(.36, .02, .035, .004, 1, (0, y, .40)), 'madera_osc')

def planta(room, loc, h=1.5, seed=0):
    g = G(room, loc); r = random.Random(seed)
    g(lathe([(.135, 0), (.17, .30), (.178, .34), (.160, .34), (.150, .29), (.0, .29)], 36, cap=False), 'maceta'); g(lathe([(0, .295), (.152, .295)], 20, cap=False), 'tierra')
    bm = bmesh.new()
    for i in range(17):
        a = i*2.399+r.random()*.4; L = h*(.55+.5*r.random()); lean = .25+.55*r.random(); w = .055+.02*r.random(); prev = None; n = 9
        for k in range(n+1):
            t = k/n; rad = .03+lean*L*(t**1.8)*.75; z = .29+L*math.sin(min(t, 1)*1.75)/1.0*.92; ww = w*math.sin(math.pi*min(1, t*.86+.10))**.8*(1 if t > .22 else .25+t*3)
            c = Vector((math.cos(a)*rad, math.sin(a)*rad, z)); s = Vector((-math.sin(a), math.cos(a), 0)); fold = Vector((0, 0, ww*.45))
            cur = (bm.verts.new(c+s*ww+fold), bm.verts.new(c), bm.verts.new(c-s*ww+fold))
            if prev: bm.faces.new((prev[0], prev[1], cur[1], cur[0])); bm.faces.new((prev[1], prev[2], cur[2], cur[1]))
            prev = cur
    g(bm, 'hoja')

def cama(room, loc, rot, w, l=2.0, seed=0, mesas=(True, True), cab=2.3):
    """loc = centro de la cabecera contra la pared; se extiende hacia el frente"""
    g = G(room, loc, rot); y = lambda v: -v
    g(rbox(cab, .045, 1.02, .008, 2, (0, -.0225, .10)), 'madera', grain=0)
    for i in range(1, 4): g(rbox(cab-.02, .006, .005, .001, 1, (0, -.047, .10+.255*i)), 'negro')
    g(rbox(w+.02, l-.06, .20, .015, 3, (0, y(.06+l/2-.02), .10)), 'tapiz')
    for x in (-1, 1):
        for q in (.18, l-.12): g(rbox(.05, .05, .10, .004, 1, (x*(w/2-.1), y(q), 0)), 'negro')
    g(soft(w, l-.05, .25, .06, .008, .002, 14, seed, (0, y(.055+l/2-.02), .30)), 'sabana')
    g(soft(w+.10, l*.71, .245, .055, .014, .009, 26, seed+2, (0, y(l*.665+.045), .345)), 'edredon')
    g(soft(w+.13, .30, .245, .05, .014, .006, 26, seed+3, (0, y(l*.355), .368)), 'sabana')
    g(soft(w+.15, .46, .245, .05, .014, .006, 26, seed+4, (0, y(l*.80), .372)), 'manta')
    for i, x in enumerate((-w/4, w/4)): g(pillow(w*.47, .46, .17, seed+i), 'sabana', (x, y(.27), .575), rx=24)
    g(pillow(.44, .44, .15, seed+7), 'cojin', (-.10, y(.47), .60), rx=48, rz=6)
    for on, s in zip(mesas, (-1, 1)):
        if not on: continue
        x = s*(cab/2-.225); g(rbox(.43, .38, .40, .006, 2, (x, y(.045+.19), .12)), 'madera', grain=0)
        for z in (.145, .33): g(rbox(.40, .014, .165, .003, 1, (x, y(.43), z)), 'blanco'); g(rbox(.12, .012, .01, .002, 1, (x, y(.445), z+.13)), 'negro')
        for xx in (-.18, .18):
            for q in (.09, .38): g(rbox(.025, .025, .12, .002, 1, (x+xx, y(q), 0)), 'negro')
        g(lathe([(0, 0), (.055, 0), (.06, .01), (.045, .05), (.055, .11), (.03, .16), (.008, .175), (.008, .24)], 28), 'loza', (x, y(.22), .52))
        g(lathe([(.105, .20), (.075, .38)], 32, cap=False), 'cojin2', (x, y(.22), .52))

def toallero(room, loc, rot, w=.45, m='cojin2'):
    g = G(room, loc, rot); g(tube([(-w/2, -.06, 1.25), (w/2, -.06, 1.25)], .008), 'cromo')
    for s in (-1, 1): g(tube([(s*w/2, 0, 1.25), (s*w/2, -.06, 1.25)], .007), 'cromo')
    g(soft(.30, .030, .55, .014, 0, .004, 14, 3, (0, -.062, .72)), m)

def cuadro(room, loc, rot, w, h, art):
    g = G(room, loc, rot); g(rbox(w, .025, h, .003, 1, (0, -.013, 0)), 'madera_osc', grain=0); quad_ = bmesh.new(); quad_.faces.new([quad_.verts.new(v) for v in ((-w/2+.02, -.031, .02), (w/2-.02, -.031, .02), (w/2-.02, -.031, h-.02), (-w/2+.02, -.031, h-.02))]); g(quad_, art, smooth=False, uvfit=True)

def cocina():
    """electrodomesticos y bancos: no vienen con el departamento"""
    g = G('cocina', (.275, 3.98, K), 90); w, d, h = .62, .64, 1.74  # refrigeradora
    g(rbox(w, d-.07, h, .008, 2, (0, -(d-.07)/2, .02)), 'aluminio')
    for z0, z1 in ((.05, 1.13), (1.14, h+.015)): g(rbox(w-.004, .06, z1-z0, .012, 3, (0, -d+.035, z0)), 'acero')
    for z0, z1 in ((.55, 1.08), (1.19, 1.48)): g(tube(bend([(-w/2+.055, -d+.005, z0), (-w/2+.055, -d-.045, z0), (-w/2+.055, -d-.045, z1), (-w/2+.055, -d+.005, z1)], .02), .010), 'acero')
    col(.24, 3.67, .93, 4.30, K, 1.5)
    g = G('cocina', (.275, 2.05, K), 90); w, d, h = .60, .58, .85  # lavadora
    g(rbox(w, d, h, .012, 3, (0, -d/2, .02)), 'blanco'); g(rbox(w-.02, .008, .10, .003, 1, (0, -d-.001, .745)), 'melamina'); g(rbox(.16, .006, .045, .002, 1, (.03, -d-.005, .772)), 'vidrio_negro')
    g(lathe([(.030, 0), (.026, .022), (0, .022)], 24, cap=False), 'acero', (.20, -d-.003, .795), rx=90); g(lathe([(.205, 0), (.205, .02), (.185, .032), (.160, .026), (.155, .012)], 48, cap=False), 'acero', (0, -d, .40), rx=90); g(lathe([(.158, .012), (.13, .030), (.06, .042), (0, .044)], 40, cap=False), 'vidrio_negro', (0, -d, .40), rx=90)
    col(.24, 1.74, .88, 2.36, K, .6)
    g = G('cocina', (.275, 3.02, K), 90); W = .592; D = .58  # cocina a gas con horno
    g(rbox(W, D-.03, .82, .006, 2, (0, -(D-.03)/2-.015, .06)), 'acero'); g(rbox(W-.04, D-.10, .06, .0, 1, (0, -.28, 0)), 'negro'); g(rbox(W, D, .022, .004, 2, (0, -D/2-.012, .885)), 'negro')
    g(rbox(W-.02, .022, .47, .006, 2, (0, -D+.012, .235)), 'negro'); g(rbox(W-.14, .006, .28, .002, 1, (0, -D-.001, .30)), 'vidrio_negro'); g(tube([(-.23, -D-.035, .665), (.23, -D-.035, .665)], .010), 'acero')
    for s in (-.2, .2): g(tube([(s, -D+.01, .665), (s, -D-.035, .665)], .007), 'acero')
    g(rbox(W-.02, .02, .14, .004, 2, (0, -D+.012, .085)), 'acero'); g(rbox(W, .03, .13, .004, 2, (0, -D+.012, .74)), 'acero')
    for i in range(5): g(lathe([(.021, 0), (.018, .028), (0, .028)], 20, cap=False), 'negro', (-.22+.11*i, -D-.003, .805), rx=90)
    for sx in (-.145, .145):
        for y in (-.17, -.44):
            g(lathe([(0, .912), (.045, .912), (.045, .922), (.03, .93), (0, .93)], 24, cap=False), 'negro', (sx, y, 0))
            for q in (0, 90): g(rbox(.22, .010, .012, .002, 1), 'negro', (sx, y, .938), rz=q)
        g(rbox(.012, .48, .012, .002, 1, (sx-.125, -.305, .932)), 'negro'); g(rbox(.012, .48, .012, .002, 1, (sx+.125, -.305, .932)), 'negro')
    col(.24, 2.71, .88, 3.33, K, .6)
    for y in (4.12, 4.72):  # bancos altos en la barra
        g = G('cocina', (4.46, y, K)); g(lathe([(0, .600), (.155, .600), (.172, .612), (.172, .635), (.155, .652), (0, .655)], 40, cap=False), 'tapiz')
        for a in range(4): c, s_ = math.cos(a*math.pi/2+.785), math.sin(a*math.pi/2+.785); g(tube([(c*.12, s_*.12, .60), (c*.185, s_*.185, 0)], .012, 10), 'negro')
        g(tube([(math.cos(t*math.pi/12)*.158, math.sin(t*math.pi/12)*.158, .24) for t in range(24)], .008, 8, True), 'negro'); col(4.28, y-.18, 4.64, y+.18, K, .3)

def sala():
    r = 'sala'; z = SA
    sofa(r, (5.90, 3.95, z), 90, 1.40, 2, True, True, d=.84); col(5.48, 3.25, 6.32, 4.65, z, .1)
    sofa(r, (7.38, 5.12, z), 180, 1.90, 3, True, True, d=.84); col(6.43, 4.70, 8.33, 5.55, z, .1)
    g = G(r, (5.93, 5.06, z)); g(lathe([(0, .50), (.24, .50), (.25, .508), (.25, .528), (.24, .536), (0, .536)], 56, cap=False), 'madera'); g(lathe([(.14, 0), (.14, .012), (.022, .02), (.022, .50)], 32), 'negro'); col(5.68, 4.81, 6.18, 5.31, z, .1)
    g(lathe([(0, 0), (.075, 0), (.09, .05), (.06, .19), (.028, .23), (.035, .26)], 36), 'loza', (.02, .04, .536))
    g = G(r, (7.36, 3.92, z)); g(rbox(.94, .60, .035, .008, 3, (0, 0, .385)), 'madera', grain=0); g(rbox(.82, .48, .02, .004, 1, (0, 0, .14)), 'madera', grain=0); col(6.89, 3.62, 7.83, 4.22, z, -.2)
    for x in (-.42, .42):
        for y in (-.25, .25): g(rbox(.03, .03, .385, .003, 1, (x, y, 0)), 'negro')
    g(rbox(.24, .17, .025, .003, 1, (-.2, .08, .42)), 'cojin2'); g(rbox(.21, .15, .022, .003, 1, (-.19, .08, .445)), 'cojin', rz=0); g(lathe([(0, 0), (.05, 0), (.10, .045), (.105, .05), (.095, .047), (.045, .008), (0, .008)], 36, cap=False), 'loza', (.2, -.05, .42))
    finish(rbox(2.4, 1.70, .014, .006, 2), 'al', 'alfombra', r, (7.38, 4.02, z), 0)
    for x, y, rot, m, s in ((5.74, 3.52, 90, 'cojin', 1), (6.76, 5.32, 180, 'cojin2', 2), (8.03, 5.30, 170, 'cojin', 3)): G(r, (x, y, z), rot)(pillow(.42, .42, .15, s), m, (0, -.02, .47), rx=68)
    c = (6.84, 1.62); g = G(r, (*c, z)); g(lathe([(0, .715), (.47, .715), (.50, .722), (.505, .735), (.50, .748), (0, .75)], 72, cap=False), 'madera'); g(lathe([(.27, 0), (.27, .012), (.24, .025), (.05, .06), (.04, .12), (.04, .62), (.16, .71), (.16, .715)], 40), 'negro')
    g(lathe([(0, 0), (.07, 0), (.14, .06), (.145, .065), (.13, .06), (.06, .01), (0, .01)], 40, cap=False), 'loza', (0, 0, .75)); COLM.append([c[0], c[1], .46, .46, 45, z, 0.1])
    for k in range(6): t = k*math.pi/3+math.pi/6; dx, dy = math.cos(t)*.74, math.sin(t)*.74; silla(r, (c[0]+dx, c[1]+dy, z), math.degrees(math.atan2(-dx, -dy))); COLM.append([round(c[0]+dx, 3), round(c[1]+dy, 3), .19, .19, 0, z, .1])
    planta(r, (9.28, 5.78, z), 1.45, 2); col(9.08, 5.58, 9.48, 6.0, z, .5)
    cuadro(r, (9.70, 5.05, z+1.25), -90, .56, .74, 'cuadro1') if False else None
    cuadro(r, (6.45, .144, z+1.30), 0, .6, .8, 'cuadro2')

def dormitorios():
    cama('dorm1', (1.300, 1.65, U), 0, 1.30, 2.05, 1, cab=2.25); col(.62, 1.65, 1.98, 3.73, U, U+.6); col(.17, 1.65, 2.43, 2.10, U, U+.6)
    cama('dorm3', (9.48, 1.40, U), 0, 1.30, 2.02, 3, cab=2.33); col(8.80, 1.40, 10.16, 3.45, U, U+.6); col(8.32, 1.40, 10.65, 1.83, U, U+.6); cuadro('dorm3', (8.156, 4.6, U+1.15), 90, .6, .8, 'cuadro2')
    cama('dorm2', (7.983, 4.55, U), -90, 1.30, 2.0, 5, cab=2.25); col(5.955, 3.88, 7.985, 5.22, U, U+.6); col(7.535, 3.42, 7.985, 5.68, U, U+.6)
    toallero('bano1', (3.45, 2.692, K), 180); toallero('bano2', (4.01, .52, U), 90, .40, m='manta'); toallero('bano3', (5.112, 5.05, U), -90)

def todo():
    sol = construir_casco(); primer_piso(); segundo_piso(); barrio.barrio()
    CTX['mob'] = True; cocina(); sala(); dormitorios(); CTX['mob'] = False
    return sol
