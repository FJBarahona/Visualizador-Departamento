# Genera las texturas repetibles del recorrido. Uso: python textures.py <hardwood.jpg> <salida>
import sys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(7)

def fnoise(n, beta=1.6, ax=1.0, ay=1.0, seed=0, m=None):
    """ruido fractal periodico n x m, estirable por eje"""
    m = m or n; r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(n)[:, None]*n*ay; fx = np.fft.rfftfreq(m)[None]*m*ax
    f = np.sqrt(fx**2+fy**2); f[0, 0] = 1
    s = (r.normal(size=f.shape)+1j*r.normal(size=f.shape))/f**beta; s[0, 0] = 0
    a = np.fft.irfft2(s, s=(n, m)); a -= a.mean(); return a/a.std()

def save(a, name, q=88):
    Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('uint8')).save(f'{out}/{name}.jpg', quality=q, subsampling=0)

def normal(h, name, k):
    dx = (np.roll(h, -1, 1)-np.roll(h, 1, 1))*k; dy = (np.roll(h, -1, 0)-np.roll(h, 1, 0))*k
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    save(n*.5+.5, name, 90)

# ---------- laminado oscuro ----------
N = 2048
wood = np.asarray(Image.open(src).convert('RGB')).astype(float)/255
rows = [(3,127),(133,261),(267,390),(396,516),(522,645),(651,770),(776,897),(903,1021)]
cols = {0:[(4,964),(970,2044)], 1:[(4,594),(602,1561),(1568,2044)]}
patches = []
for i,(a,b) in enumerate(rows):
    for (c,d) in cols[i%2]:
        for x in range(c+4, d-440, 60):
            p = wood[a+16:b-16, x:x+430]
            if p.mean(2).min() > .34 and p.mean(2).std() < .075: patches.append(p)
print('tablillas utiles', len(patches))
def tablillas(n, filas, por, base, rojo, var, junta, seed, off=(0, .5, .25, .75, .1, .6), tabla=3):
    r_ = np.random.default_rng(seed); alb = np.zeros((n, n, 3)); h = np.ones((n, n)); L = -(-n//por)
    for r in range(filas):
        y0 = round(r*n/filas); y1 = round((r+1)*n/filas)
        for c in range(por):
            p = patches[r_.integers(len(patches))]
            if r_.random() < .5: p = p[:, ::-1]
            if r_.random() < .5: p = p[::-1]
            im = np.asarray(Image.fromarray((p*255).astype('uint8')).resize((L, y1-y0), Image.LANCZOS)).astype(float)/255
            g = im.mean(2, keepdims=True); g = (g-g.mean())/max(g.std(), .01)
            k = np.exp(r_.normal()*var); t = (np.array(base)*(1-(q := r_.random()))+np.array(rojo)*q)*k
            col = np.clip(t*(1+np.clip(g, -2.5, 2.5)*.115), 0, 1); xs = (np.arange(L)+int((c+off[r % len(off)])*L)) % n
            alb[y0:y1, xs] = col; hh = np.ones((y1-y0, L))+np.clip(g[..., 0], -2, 2)*.03; j = np.ones((y1-y0, L)); j[:, 0] = junta
            if r % tabla == 0: j[0] = junta*.8; hh[0] = .3; hh[1] = .7
            else: j[0] = junta
            alb[y0:y1, xs] *= j[..., None]; h[y0:y1, xs] = hh
    return alb, h
def laminado(n=2592, filas=12, seed=5):
    """piso de tablas de tres tiras (6.4 x 38.4 cm cada tira): 2.304 m; unas tiras casi negras y otras marrones, y ranura entre tablas"""
    r_ = np.random.default_rng(seed); alb = np.zeros((n, n, 3)); h = np.ones((n, n)); hf = n//filas//3; L = n//6; T = n//2
    pal = [((.158, .110, .102), .26), ((.268, .162, .132), .50), ((.325, .206, .164), .24)]; w = np.cumsum([q[1] for q in pal]); ult = {}
    for f in range(filas):
        o = int(r_.integers(0, 12)*n/24+(f % 2)*n/9)
        for c in range(2):
            cortes = r_.permutation(3)
            for t in range(3):
                y0 = (f*3+t)*hf; xs0 = [0]+[k for k in (int(L*(cortes[t]/3+i)) for i in range(4)) if 60 < k < T-60]+[T]
                for a, b in zip(xs0, xs0[1:]):
                    for _ in range(4):
                        k = int(np.searchsorted(w, r_.random()))
                        if ult.get((t, k)) != a//200: break
                    ult[t, k] = a//200; p = patches[r_.integers(len(patches))]
                    if r_.random() < .5: p = p[:, ::-1]
                    if r_.random() < .5: p = p[::-1]
                    im = np.asarray(Image.fromarray((p*255).astype('uint8')).resize((L+2, hf), Image.LANCZOS)).astype(float)/255; g = im.mean(2, keepdims=True); g = ((g-g.mean())/max(g.std(), .01))[:, :b-a]
                    col = np.array(pal[k][0])*np.exp(r_.normal()*.10)*(1+np.clip(g, -2.5, 2.5)*(.17 if k else .13)); m = np.ones((hf, b-a)); m[0] = .80; m[:, 0] = .74
                    xs = (np.arange(a, b)+o+c*T) % n; alb[y0:y0+hf, xs] = col*m[..., None]; h[y0:y0+hf, xs] = 1+np.clip(g[..., 0], -2, 2)*.03
            for q, v in ((0, .35), (1, .30), (2, .62), (-1, .72)):   # ranura entre tablas
                yy = (f*3*hf+q) % n; h[yy] = np.minimum(h[yy], v); alb[yy] *= .62 if q in (0, 1) else .85; xx = (o+c*T+q) % n; alb[f*3*hf:(f+1)*3*hf, xx] *= .62 if q in (0, 1) else .85; h[f*3*hf:(f+1)*3*hf, xx] = np.minimum(h[f*3*hf:(f+1)*3*hf, xx], v)
    return np.clip(alb, 0, 1), h
a, h = laminado(); save(a, 'laminado', 85)
h = np.asarray(Image.fromarray((h*200).astype('uint8')).resize((1296, 1296), Image.BOX)).astype(float)/200; normal(h, 'laminado_n', .7)
a, h = tablillas(512, 14, 3, (.415, .204, .196), (.525, .276, .268), .10, .84, 8); a[:, :3] = (.74, .60, .54); save(a, 'tina', 88)

# ---------- porcelanatos y mayolicas ----------
def tiles(n, nx, ny, base, grout, g, name, mott, seed, veins=0, nk=0, sp=0, q=88):
    a = np.ones((n, n, 3))*np.array(base); f1 = fnoise(n, 1.5, seed=seed); f2 = fnoise(n, .8, seed=seed+1)
    a *= (1+mott*(f1*.6+f2*.25))[..., None]
    if veins: a *= (1-veins*np.exp(-np.abs(fnoise(n, 1.9, seed=seed+5))*22))[..., None]
    if sp: a *= (1+sp*fnoise(n, .35, seed=seed+9))[..., None]
    r = np.random.default_rng(seed); X = np.arange(n)
    for i in range(ny):
        for j in range(nx): a[i*n//ny:(i+1)*n//ny, j*n//nx:(j+1)*n//nx] *= 1+r.normal()*.010
    dx = np.minimum(X % (n/nx), n/nx-X % (n/nx)); dy = np.minimum(X % (n/ny), n/ny-X % (n/ny))
    d = np.minimum(dx[None], dy[:, None]); m = np.clip((d-g)/1.2, 0, 1); save(a*m[..., None]+np.array(grout)*(1-m[..., None]), name, q)
    if nk: normal(np.clip((d-g)/4, 0, 1), name+'_n', nk)
tiles(1024, 2, 2, (.835, .800, .735), (.72, .68, .615), .9, 'porcelanato', .014, 11, .012)
tiles(1024, 2, 2, (.700, .672, .628), (.36, .34, .31), .9, 'pared60', .012, 21, .010)
tiles(1024, 2, 2, (.875, .868, .850), (.045, .045, .048), 2.4, 'bano_b', .006, 31, 0, 0, .012)
tiles(1024, 2, 2, (.120, .120, .126), (.055, .055, .058), 1.6, 'bano_n', .05, 41, 0, 0, .05)
tiles(1024, 2, 2, (.845, .790, .705), (.93, .885, .775), 1.6, 'bano_c', .012, 61, .008)
tiles(512, 1, 6, (.105, .100, .100), (.21, .20, .19), .8, 'listelo', .06, 51, 0, 0, .05)

# marmol emperador de la cocina: 2 x 2 piezas de 45 cm
def celdas(n, k, seed, wx, wy):
    """celdas de Voronoi periodicas: distancia al borde y un tono al azar para cada una"""
    r = np.random.default_rng(seed); J = r.random((k, k, 3)); Y, X = np.mgrid[:n, :n]/n*k; X = X+wx; Y = Y+wy; cx = np.floor(X).astype(int); cy = np.floor(Y).astype(int); f1 = np.full((n, n), 9.); f2 = f1.copy(); t = np.zeros((n, n))
    for i in range(-2, 3):
        for j in range(-2, 3):
            q = J[(cy+i) % k, (cx+j) % k]; d = np.hypot(cx+j+q[..., 0]-X, cy+i+q[..., 1]-Y); f2 = np.where(d < f1, f1, np.minimum(f2, d)); t = np.where(d < f1, q[..., 2], t); f1 = np.minimum(f1, d)
    return f2-f1, t
# trozos marrones casi negros, de tamaños distintos, pegados con una masa dorada clara
n = 1024; f1, f2 = fnoise(n, 1.1, seed=210), fnoise(n, 1.1, seed=211); w = [fnoise(n, 2.1, seed=s) for s in range(200, 208)]; md = [fnoise(n, 1.7, seed=s) for s in range(212, 217)]
suave = lambda x, a, b: (lambda q: q*q*(3-2*q))(np.clip((x-a)/(b-a), 0, 1))
r1, r2 = fnoise(n, 1.35, seed=218), fnoise(n, 1.35, seed=219); oro = np.clip(.46+.30*md[4]+.10*fnoise(n, 1.5, seed=208), 0, 1)
D1, t1 = celdas(n, 13, 3, w[0]*.55+md[0]*.28+r1*.08, w[1]*.45+md[1]*.28+r2*.08); D2, t2 = celdas(n, 29, 4, w[2]*.7+md[2]*.40+r1*.13, w[3]*.6+md[3]*.40+r2*.13); D3, t3 = celdas(n, 66, 5, md[1]*.8+r2*.35, md[3]*.8+r1*.35)
u1 = .03+.30*oro; u2 = .04+.40*oro; z = suave(oro, .40, .66); m1 = suave(D1, u1, u1+.24); m2 = suave(D2, u2, u2+.32)*(.55+.45*suave(t2, .1, .5)); m3 = suave(D3, .12, .5)*(t3 > .45)*.75
tr = np.clip(np.maximum(m1*(1-.85*z), np.maximum(m2*(.35+.65*z), m3*z)), 0, 1)[..., None]     # donde hay trozo oscuro
tono = np.clip(.10+.62*np.where(m1*(1-.85*z) > m2*z, t1, t2)**1.6+.12*w[7]+.10*f1, 0, 1)[..., None]; oscuro = np.array([.078, .054, .046])*(1-tono)+np.array([.235, .150, .115])*tono
g = np.clip(.50+.20*md[2]+.17*f2+.10*fnoise(n, .8, seed=221), 0, 1)[..., None]; masa = np.array([.225, .145, .108])*(1-g)+np.array([.500, .378, .275])*g
a = masa*(1-tr)+oscuro*tr; h = np.clip((np.exp(-D1*26)*np.clip(.7*w[5]-.25, 0, 1)*.6+np.exp(-D2*11)*np.clip(1.5*md[1]-1.7, 0, 1)*.8), 0, .7)[..., None]; a = a*(1-h)+np.array([.76, .68, .59])*h
X = np.arange(n) % (n//2); d = np.minimum(X, n//2-X); m = np.clip(np.minimum(d[None], d[:, None])-.4, 0, 1)[..., None]
save(a*m+np.array([.36, .28, .21])*(1-m), 'emperador', 86)

# ---------- telas, madera, varios ----------
n = 512; Y, X = np.mgrid[:n, :n]
w = np.sin(X*2*np.pi/8)*np.sin(Y*2*np.pi/8+np.pi*(X//8 % 2))
t = .86+.05*w+.035*fnoise(n, .7, seed=51)+.02*fnoise(n, .5, ax=6, seed=52)
save(np.dstack([t]*3), 'tela'); normal(w*.5+fnoise(n, .6, seed=53)*.18, 'tela_n', .8)
t = .84+.07*fnoise(n, .45, seed=61)+.05*fnoise(n, 1.4, seed=62)
save(np.dstack([t]*3), 'alfombra'); normal(fnoise(n, .4, seed=61), 'alfombra_n', .35)

n = 1024
ring = fnoise(n, 1.5, ax=.9, ay=9, seed=71)
v = fnoise(n, 1.1, ax=1.0, ay=26, seed=72); fib = fnoise(n, .7, ax=1, ay=60, seed=73)
b = 1+.10*np.sin(ring*4.0)*.6+.06*v+.05*fib
save(np.clip(b[..., None]*np.array([.72, .70, .68]), 0, 1), 'madera')

# chapa de las puertas: caoba con veta ancha en forma de llama
u = fnoise(n, 2.3, ax=1.0, ay=3.4, seed=74); w = fnoise(n, 1.2, ax=1.0, ay=16, seed=75); g = 4*np.arange(n)[None]/n+u*1.05+w*.035; q = g*2.5; q = q*2 % 1
llama = np.where(q < .86, q/.86, (1-q)/.14); poro = np.clip(fnoise(n, .55, ax=1, ay=34, seed=76), -2.5, 2.5); mancha = fnoise(n, 1.7, ax=1, ay=2.4, seed=77)
k = np.clip(.52-.20*(llama**3-.25)+.055*poro+.13*mancha+.06*np.clip(v, -2, 2), 0, 1)[..., None]
save(np.array([.175, .080, .070])*(1-k)+np.array([.425, .208, .174])*k, 'puerta')

n = 1024
c = .80+.02*fnoise(n, 1.3, seed=81)+.012*fnoise(n, .4, seed=82)
save(np.dstack([c, c*.99, c*.97]), 'cemento')

# cuadros abstractos (formas simples)
Y, X = np.mgrid[:768, :768]/768.
def art(name, fondo, formas, seed):
    im = np.ones((768, 768, 3))*np.array(fondo)
    for f, c in formas: m = np.clip(f(X, Y)*400, 0, 1)[..., None]; im = im*(1-m)+np.array(c)*m
    save(im*(1+.025*fnoise(768, .6, seed=seed))[..., None], name)
arco = lambda cx, cy, a, b: lambda x, y: np.minimum(np.minimum(np.hypot(x-cx, (y-cy)*1.32)-a, b-np.hypot(x-cx, (y-cy)*1.32)), cy-y)
disco = lambda cx, cy, r: lambda x, y: r-np.hypot(x-cx, (y-cy)*1.32)
art('cuadro1', (.92, .895, .845), [(arco(.5, .80, .30, .40), (.70, .47, .35)), (arco(.5, .80, .17, .26), (.83, .69, .53)), (disco(.5, .80, .13), (.33, .41, .40)), (lambda x, y: np.minimum(y-.80, .01-abs(y-.805)), (.25, .27, .28))], 101)
art('cuadro2', (.90, .885, .85), [(disco(.60, .34, .20), (.78, .56, .40)), (lambda x, y: y-.62-.07*np.sin(x*5+.6), (.55, .63, .60)), (lambda x, y: y-.76-.05*np.sin(x*6+2.4), (.30, .39, .40))], 140)
