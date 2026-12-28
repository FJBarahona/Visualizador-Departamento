# Sube web/ a Vercel: python subir.py <nombre-del-proyecto> [direccion publica para la vista previa del enlace]
# Sin clave: python subir.py zip recorrido.zip arma el archivo para soltarlo a mano en vercel.com/drop
# La clave sale de VERCEL_TOKEN; nunca se guarda en el repositorio
import hashlib, json, os, sys, time, urllib.request, urllib.error, zipfile
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web'); NOMBRE = sys.argv[1]; URL = sys.argv[2].rstrip('/') if len(sys.argv) > 2 else ''
EQ = ''
def api(metodo, ruta, cuerpo=None, **cab):
    h = {'Authorization': 'Bearer '+os.environ.get('VERCEL_TOKEN', 'x'), 'User-Agent': 'subir.py', 'Content-Type': 'application/json', **cab}
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://api.vercel.com'+ruta+(('&' if '?' in ruta else '?')+EQ if EQ else ''), cuerpo if isinstance(cuerpo, (bytes, type(None))) else json.dumps(cuerpo).encode(), h, method=metodo), timeout=120))
        except urllib.error.HTTPError as e:
            t = e.read().decode()[:400]
            if e.code < 500 and e.code != 429 or i == 3: sys.exit(f'{ruta}: {e.code} {t}')
        except urllib.error.URLError as e:
            if i == 3: sys.exit(f'{ruta}: {e}')
        time.sleep(3*(i+1))
def archivos():
    """todo lo que usa la pagina: lo que nombra plano.json mas lo fijo"""
    p = json.load(open(f'{W}/plano.json')); L = {'index.html', 'app.js', 'estilo.css', 'plano.json', 'compartir.jpg', 'modelo.json', 'modelo_m.json', *p['pesos'], *p['pesosM'], *p.get('pesosF', {}), *('movil/'+n for n in p['ligeros'])}
    if 'const MUEBLES = false' in open(f'{W}/app.js').read(): L -= {'modelo_m.json', *p['pesosM'], *('movil/'+n for n in p['pesosM'])}   # muebles ocultos: no se suben
    if 'const FOTOS = false' in open(f'{W}/app.js').read(): L -= {*p.get('pesosF', {}), *('movil/'+n for n in p.get('pesosF', {}))}   # lo mismo con la vista de afuera hecha con fotos
    falta = [n for n in L if not n.startswith('movil/') and not os.path.exists(f'{W}/{n}')]
    if falta: sys.exit(f'faltan archivos: {falta}')
    return sorted(n for n in L if os.path.exists(f'{W}/{n}'))
if NOMBRE == 'zip':
    with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED) as z: [z.write(f'{W}/{n}', n) for n in archivos()]
    sys.exit()
EQ = api('GET', '/v2/user')['user'].get('defaultTeamId'); EQ = f'teamId={EQ}' if EQ else ''   # las llaves nuevas valen solo dentro del espacio de la cuenta
F = []; L = archivos(); ver = {n: hashlib.sha1(open(f'{W}/{n}', 'rb').read()).hexdigest()[:10] for n in L}     # la direccion de cada archivo lleva su huella: si cambia el archivo, el navegador lo baja de nuevo
for n in L:
    b = open(f'{W}/{n}', 'rb').read()
    if n == 'plano.json': b = json.dumps({**json.loads(b), 'v': {q: h for q, h in ver.items() if q.startswith(('luz/', 'tex/', 'movil/', 'modelo', 'foto'))}}, separators=(',', ':')).encode()
    if n == 'index.html':
        for q in ('app.js', 'estilo.css'): assert b.count(f'"{q}"'.encode()) == 1; b = b.replace(f'"{q}"'.encode(), f'"{q}?v={ver[q]}"'.encode())
    if n == 'index.html' and URL: b = b.replace(b'content="compartir.jpg"', f'content="{URL}/compartir.jpg"'.encode())   # WhatsApp y Facebook piden la direccion completa
    s = hashlib.sha1(b).hexdigest(); api('POST', '/v2/files', b, **{'Content-Type': 'application/octet-stream', 'x-vercel-digest': s}); F.append(dict(file=n, sha=s, size=len(b)))
v = json.dumps({'headers': [{'source': '/(luz|tex|movil)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=2592000'}]}]}).encode()
s = hashlib.sha1(v).hexdigest(); api('POST', '/v2/files', v, **{'Content-Type': 'application/octet-stream', 'x-vercel-digest': s}); F.append(dict(file='vercel.json', sha=s, size=len(v)))
d = api('POST', '/v13/deployments?skipAutoDetectionConfirmation=1', dict(name=NOMBRE, files=F, target='production', projectSettings=dict(framework=None, buildCommand=None, outputDirectory=None, installCommand=None)))
while d.get('readyState') not in ('READY', 'ERROR', 'CANCELED'): time.sleep(3); d = api('GET', '/v13/deployments/'+d['id'])
print(d['readyState'], len(F), 'archivos', round(sum(f['size'] for f in F)/1e6, 1), 'MB', ' '.join('https://'+a['name'] for a in api('GET', f'/v9/projects/{NOMBRE}/domains')['domains']))   # las demas direcciones piden cuenta de Vercel
