# Vista de la calle parecida a la real (a partir de las fotos): ladera con casas de ladrillo, parque, cerro pelado y cielo nublado.
# No se exporta: se hornea en luz/fondo.webp y luz/vista.webp
from lib import *
PISO_CALLE = -13.5
def mb(name, c, tono=.12, esc=.35, ladr=False):
    """material solo para la vista (con variacion por objeto y manchas)"""
    if name in mats: return mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); d = N.new('ShaderNodeBsdfDiffuse'); L.new(d.outputs[0], o.inputs[0])
    g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = 6; L.new(g.outputs['Position'], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1-tono*2; r.inputs[4].default_value = 1+tono*2; L.new(n.outputs[0], r.inputs[0])
    k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; k.inputs[0].default_value = lin(c)[:3]; L.new(r.outputs[0], k.inputs['Scale']); L.new(k.outputs[0], d.inputs[0]); mats[name] = m; return m
def malla_b(bm, m):
    me = bpy.data.meshes.new('b'); bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o); objs.setdefault('barrio', []).append(o); return o
def ladera_o(x, y):
    """costado oeste: el terreno sube desde el jardin y se pierde hacia la explanada"""
    w = min(1, max(0, (75-y)/52)); w = w*w*(3-2*w); h = 2.2+max(0, -x-34)*.155+1.2*math.sin(x*.05+y*.04) if x < -34 else 2.2+1.2*math.sin(x*.05+y*.04)*min(1, (-x-13)/21)
    h -= max(0, y-2)*.24*max(0, min(1, 1-(-x-34)/40))
    return PISO_CALLE+(h-PISO_CALLE)*w
def altura(x, y):
    """llano 17 m mas abajo hasta 135 m; al frente sube una ladera poblada y a la derecha de quien mira (oeste) un cerro pelado"""
    if x < -13 and y < 75: return ladera_o(x, y)
    t = max(0, y-140-10*math.sin(x*.02)); h = PISO_CALLE+min(t*.19, 50+8*math.sin(x*.017+1.2)+5*math.sin(x*.041)); w = min(1, max(0, -x-38-(y-140)*.16)/70); w = w*w*(3-2*w)
    if w > 0: h = h*(1-w)+w*(PISO_CALLE+max(0, y-190)*.05+128*math.exp(-((x+250)/150)**2-((y-560)/190)**2))
    return h+1.5*noise.noise(Vector((x*.02, y*.02, 0)))
def barrio():
    r = random.Random(23); G = {}
    def bx(m, x, y, z, w, d, h, a=0):
        bm = G.setdefault(m, bmesh.new()); c, s = math.cos(a), math.sin(a); V = [bm.verts.new((x+c*i*w/2-s*j*d/2, -(y+s*i*w/2+c*j*d/2), z+k*h)) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([V[i] for i in f])
    col_ = dict(ladrillo='#a9765a', ladrillo2='#9a6a52', tarrajeo='#b5aa9b', concreto='#a29b90', blanco='#e4e0d6', amarillo='#dfb84d', verde='#8fb3a0', salmon='#cf9a80', hueco='#2e2b2a', techo='#8d8a86', celeste='#7fb2c4', rojo='#b5413a', turq='#2fb3b0')
    def casa(x, y, w, d, pisos, m, a=0, fr=1):
        z = min(altura(x+i*w/2, y+j*d/2) for i in (-1, 1) for j in (-1, 1))-.6; h = pisos*2.7+.6+r.random()*.5; bx(m, x, y, z, w, d, h, a); c, s = math.cos(a), math.sin(a)
        for k in range(pisos):
            n = max(1, int(w/2.6))
            for i in range(n):
                u = -w/2+w*(i+.5)/n; ww = r.choice((1.1, 1.4, 1.7)); hh = r.choice((1.2, 1.4)); zz = z+.6+2.7*k+.95
                if k == 0 and i == r.randrange(n): zz = z+.6; hh = 2.2; ww = 1.0
                yy = -d/2-.02; bx('hueco', x+c*u-s*yy, y+s*u+c*yy, zz, ww, .12, hh, a)
            if m.startswith('ladrillo') or m == 'concreto': yy = -d/2-.05; bx('concreto', x-s*yy, y+c*yy, z+.6+2.7*(k+1)-.35, w+.05, .2, .28, a)
        if r.random() < .6 and pisos > 1:  # columnas y fierros del piso que falta
            for i in (-1, 1):
                for j in (-1, 1): bx('concreto', x+c*i*(w/2-.2)-s*j*(d/2-.2), y+s*i*(w/2-.2)+c*j*(d/2-.2), z+h, .28, .28, .9+r.random()*.8, a)
        elif r.random() < .5: bx(r.choice(('ladrillo', 'techo', 'tarrajeo')), x+c*w*.2, y+s*w*.2, z+h, w*.45, d*.5, 2.2, a)
        if r.random() < .25: bx(r.choice(('celeste', 'hueco', 'turq')), x-c*w*.25, y-s*w*.25, z+h, 1.1, 1.1, 1.3, a)
    P = ['ladrillo']*8+['ladrillo2']*7+['tarrajeo']*4+['concreto']*3+['blanco', 'salmon', 'verde', 'amarillo', 'celeste']
    # primera linea, al otro lado de la explanada (como en la foto)
    for x, y, w, d, p, m in ((-2, 133, 9, 9, 3, 'ladrillo2'), (3.5, 128, 6.5, 8, 2, 'amarillo'), (10.5, 129, 7, 8, 2, 'amarillo'), (18, 128, 7, 9, 3, 'tarrajeo'), (-10.5, 117, 7, 9, 5, 'tarrajeo'), (-20, 128, 9, 9, 3, 'ladrillo'), (-30, 131, 9, 9, 2, 'salmon'), (42, 126, 9, 9, 3, 'ladrillo'), (52, 122, 7, 8, 4, 'amarillo'), (60, 126, 9, 9, 2, 'tarrajeo'), (71, 122, 9, 9, 3, 'ladrillo2'), (82, 125, 9, 9, 3, 'concreto'), (93, 122, 9, 9, 4, 'ladrillo')): casa(x, y, w, d, p, m, r.uniform(-.06, .06))
    bx('blanco', 29, 122, PISO_CALLE, 11, 10, 9.2, .1)  # edificio blanco con franjas turquesa y balcones rojos
    for k in range(3): bx('turq', 29, 116.9, PISO_CALLE+2.7*(k+1), 11.1, .3, .4, .1); [bx('hueco', 29+u*2.6, 116.95+u*.26, PISO_CALLE+2.7*k+1.0, 1.7, .2, 1.3, .1) for u in (-1.5, -.5, .5)]; bx('rojo', 33, 116.9, PISO_CALLE+2.7*k+.8, 2.2, .7, .9, .1)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=2.6)
    for v in bm.verts: v.co += Vector((24.5, -131, PISO_CALLE+9.5))
    malla_b(bm, mb('v_turq', col_['turq']))
    y = 146  # ladera
    while y < 420:
        x = -60-r.random()*8
        while x < 330:
            w = 6.5+r.random()*6; den = .84 if y < 250 else .62 if y < 330 else .4
            if r.random() < den and (-x-38-(y-140)*.16) < 12: casa(x+w/2, y+r.uniform(-3, 3), w*.96, 7+r.random()*4, r.choice((1, 1, 2, 2, 2, 3, 3, 4)), r.choice(P), r.uniform(-.25, .25))
            x += w+r.choice((0, 0, .4, 2.5, 6))
        y += 13+y*.02
    # costado oeste (lo que se ve por las dos ventanas laterales del Dormitorio 1): casas blancas con rejas, muro y ladera poblada
    def casa_o(y0, y1, x, z, h, m='blanco2', vuelo=0):
        bx(m, x-4, (y0+y1)/2, z, 8, y1-y0, h)
        if vuelo: bx(m, x-3.6, (y0+y1)/2-.6, z+3.0, 8, (y1-y0)*.72, h-3.0)
        n = max(2, int((y1-y0)/2.5)); xf = x+(.42 if vuelo else .02)
        for k in range(int(h/2.9)):
            for i in range(n):
                y = y0+(y1-y0)*(i+.5)/n; ww = r.choice((1.2, 1.5)); zz = z+2.9*k+1.05; f = x+.02 if not k else xf
                if k and vuelo and abs(y-(y0+y1)/2+.6) > (y1-y0)*.34: f = x+.02
                bx('hueco' if r.random() < .6 else 'vidrio_v', f, y, zz, .10, ww, 1.45)
                for q in range(7): bx('reja_v', f+.10, y-ww/2+ww*q/6, zz-.05, .03, .03, 1.55)
                for q in (0, .75, 1.5): bx('reja_v', f+.10, y, zz-.05+q, .03, ww+.06, .03)
                bx('concreto', f+.06, y, zz-.14, .22, ww+.2, .08)
        bx('techo', x-3.6, (y0+y1)/2, z+h, 9.2, y1-y0+.5, .16)
    col_.update(blanco2='#dcd8cf', vidrio_v='#5f7f88', reja_v='#4a4440', azul='#3f63a3', muro_o='#d9d5cb')
    casa_o(-9.2, .6, -13.0, 2.6, 7.4, vuelo=1); casa_o(-21, -9.6, -14.2, 2.9, 8.2); casa_o(-34, -21.4, -13.4, 3.2, 6.6, 'tarrajeo', 1)
    bx('muro_o', -11.6, -13, 2.2, .22, 28, 2.75); [bx('reja_v', -11.6, 1-28*i/16, 4.95, .05, .05, .85) for i in range(17)]; [bx('reja_v', -11.6, -13, 4.95+z, .04, 28, .04) for z in (.42, .82)]
    for i in range(16):  # muro blanco con zocalo azul que baja hacia la calle
        u = (i+.5)/16; x = -9.6-24*u; y = 4.9+9.0*u; zb = 1.7-2.9*u; bx('muro_o', x, y, zb-2, 1.62, .2, 4.6-.5*u, -.359); bx('azul', x+.04, y+.11, zb-2, 1.62, .04, 2.75, -.359)
    for q in range(26): u = q/25; bx('reja_v', -9.6-24*u, 4.9+9.0*u, 1.7-2.9*u+2.5, .04, .04, .7)
    x = -50
    while x > -230:
        y = -70
        while y < 48:
            w = 7+r.random()*5
            if r.random() < .8: casa(x+r.uniform(-3, 3), y+w/2, w*.95, 7+r.random()*4, r.choice((1, 2, 2, 3, 3, 4)), r.choice(P+['blanco', 'celeste', 'tarrajeo']), math.pi/2+r.uniform(-.2, .2))
            y += w+r.choice((0, .5, 2, 5))
        x -= 15
    for k, bm in G.items(): malla_b(bm, mb('v_'+k, col_[k], .16 if 'ladr' in k else .09, .5))
    # terreno
    bm = bmesh.new(); X = np.arange(-700, 701, 11); Y = np.concatenate([np.arange(-300, 130, 30), np.arange(130, 900, 9)]); g = [[bm.verts.new((x, -y, altura(x, y) if y > 125 else PISO_CALLE)) for y in Y] for x in X]
    for i in range(len(X)-1):
        for j in range(len(Y)-1): bm.faces.new((g[i][j], g[i+1][j], g[i+1][j+1], g[i][j+1])).smooth = True
    malla_b(bm, mb('v_tierra', '#b8a08a', .16, .03))
    bm = bmesh.new(); X = np.concatenate([np.arange(-300, -40, 9), np.arange(-40, -13, 3)]); Y = np.arange(-120, 80, 6); g = [[bm.verts.new((x, -y, ladera_o(x, y))) for y in Y] for x in X]
    for i in range(len(X)-1):
        for j in range(len(Y)-1): bm.faces.new((g[i][j], g[i][j+1], g[i+1][j+1], g[i+1][j])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); malla_b(bm, mb('v_tierra_o', '#a49478', .2, .12))
    # jardin en pendiente junto a las ventanas laterales
    J = lambda x, y: (2.4-(x+12)*.155 if x > -12 else 2.4)-max(0, y-2)*.24+.25*noise.noise(Vector((x*.5, y*.5, 3)))+(0 if x < -2 else -(x+2)*1.2)
    bm = bmesh.new(); X = np.arange(-15, -.4, .5); Y = np.arange(-34, 30, .5); g = [[bm.verts.new((x, -y, J(x, y))) for y in Y] for x in X]
    for i in range(len(X)-1):
        for j in range(len(Y)-1): bm.faces.new((g[i][j], g[i][j+1], g[i+1][j+1], g[i+1][j])).smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); malla_b(bm, mb('v_jardin', '#8b9560', .24, 1.6))
    def matas(n, m, f, lado, hebra=0):
        bm = bmesh.new()
        for i in range(n):
            c = Vector(f()); d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); e = d.orthogonal().normalized(); t = d.cross(e); k = lado*r.uniform(.6, 1.4); w = .45
            if hebra: e = Vector((r.gauss(0, .35), r.gauss(0, .35), 1)).normalized(); t = e.cross(d).normalized(); w = .09
            bm.faces.new([bm.verts.new(c+e*a*k+t*b*k*w) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))])
        malla_b(bm, m)
    def pasto(): x, y = r.uniform(-11.4, -2.2), r.uniform(-20, 9); return x, -y, J(x, y)+abs(r.gauss(0, .10))
    matas(60000, mb('v_hierba', '#7f9650', .28, 1.2), pasto, .13, 1); matas(20000, mb('v_seca', '#b3a878', .2, 3), pasto, .12, 1)
    C = []  # arbusto y arbol de flores amarillas frente a la ventana norte
    for i in range(120): h = r.random()**1.15; k = 1.25-h*.95; a = r.random()*6.283; q = r.random()**.6; C.append((-7.6+math.cos(a)*q*1.25*k, 3.15+math.sin(a)*q*1.1*k, 1.3+6.2*h+.25*q, .30+.16*k))
    def copa(e=1):
        def f(): x, y, z, q = r.choice(C); d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .7)))*q*.55*e; return x+d.x, -y+d.y, z+d.z
        return f
    matas(34000, mb('v_hoja', '#6b6f50', .28, 2.5), copa(), .055); matas(15000, mb('v_hoja2', '#8f9674', .2, 2.5), copa(1.05), .045); matas(7000, mb('v_flor', '#d6b352', .15, 3), copa(1.1), .034)
    malla_b(tube([(-7.6, -3.15, .8), (-7.5, -3.1, 4), (-7.7, -3.2, 7)], .09, 8), mb('v_tronco', '#5b4a3c'))
    for x, y, q in ((-9.8, -1.2, .8), (-9.2, -4.5, .6), (-10.4, 1.0, .7), (-8.4, -7.5, .7), (-10.6, -10.5, .9), (-9.0, 6.4, .7), (-6.5, 7.6, .6)):
        def mata(): d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8)))*q*.42; return x+d.x, -y+d.y, J(x, y)+q*.5+d.z*.8
        matas(5200, mb('v_mata', '#6a8348', .25, 3), mata, .05)
    def plano(pts, z, m):
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, -y, z)) for x, y in pts]); f.normal_update()
        if f.normal.z < 0: f.normal_flip()
        malla_b(bm, m)
    plano([(-260, 106), (260, 98), (260, 109), (-260, 118)], PISO_CALLE+.06, mb('v_calle', '#c4b8a9', .06, .2)); plano([(-20, 40), (-10, 40), (14, 104), (3, 105)], PISO_CALLE+.08, mats['v_calle']); plano([(-260, 40), (260, 34), (260, 44), (-260, 52)], PISO_CALLE+.06, mats['v_calle'])
    for q in ([(-4, 60), (10, 98), (28, 96), (30, 55), (12, 52)], [(-34, 56), (-14, 55), (0, 102), (-30, 106)], [(36, 56), (62, 54), (60, 92), (38, 95)]): plano(q, PISO_CALLE+.10, mb('v_pasto', '#8b9c62', .2, .25))
    # arboles y matas
    bm = bmesh.new()
    for i in range(700):
        if i < 46: x, y, q = r.uniform(-36, 60), r.uniform(56, 112), r.uniform(.9, 1.8)
        else: x, y, q = r.uniform(-70, 300), r.uniform(146, 430), r.uniform(1.2, 3.0)
        z = altura(x, y) if y > 125 else PISO_CALLE; b = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q)['verts']
        for v in b: v.co = v.co*(1+.4*noise.noise(v.co*1.3+Vector((i, 0, 0)))); v.co += Vector((x, -y, z+q*(1.1 if i < 46 else .5)))
    malla_b(bm, mb('v_arbol', '#66774a', .3, .9))
    bm = bmesh.new()  # arboles entre las casas de la ladera oeste
    for i in range(170):
        x, y, q = r.uniform(-210, -36), r.uniform(-60, 55), r.uniform(1.5, 3.4); b = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=q)['verts']
        for v in b: v.co = v.co*(1+.55*noise.noise(v.co*1.1+Vector((i, 0, 0)))); v.co.z *= 1.5; v.co += Vector((x, -y, ladera_o(x, y)+q))
    malla_b(bm, mb('v_arbol_o', '#5f6d45', .35, 1.4))
    # postes lejanos y cables
    bm = bmesh.new(); malla_b(tube([(34, -108, PISO_CALLE), (34, -108, PISO_CALLE+9)], .15, 8), mb('v_poste', '#a8a39a', .05)); malla_b(tube([(-6, -106, PISO_CALLE), (-6, -106, PISO_CALLE+9)], .15, 8), mats['v_poste']); bm.free()
