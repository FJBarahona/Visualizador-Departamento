# versiones livianas para celular (web/movil/): el telefono cierra la pagina si las texturas ocupan demasiada memoria
# las luces de paredes y pisos (shell*) van completas, son las que mas se notan
import os, sys
from PIL import Image
W = os.path.dirname(os.path.abspath(__file__))+'/../web'
LADO = {'luz/calle.webp': 1792, 'luz/furn0.webp': 1792, 'luz/furn1.webp': 1536, 'luz/mueb0.webp': 1536, 'luz/mueb1.webp': 1536, 'luz/vista.webp': 3200, 'luz/oeste.webp': 2100,
        **{'luz/'+n: 512 for n in sorted(os.listdir(W+'/luz')) if n.startswith('env_')},
        'tex/laminado.jpg': 1296, 'tex/laminado_n.jpg': 648, 'tex/cemento.jpg': 512, 'tex/bano_n.jpg': 512}
t0 = t1 = 0
for n, w in LADO.items():
    a, b = f'{W}/{n}', f'{W}/movil/{n}'
    if not os.path.exists(a): print('falta', n); continue
    im = Image.open(a).convert('RGB'); h = round(im.height*w/im.width); os.makedirs(os.path.dirname(b), exist_ok=True); t0 += im.width*im.height*4; t1 += w*h*4
    im.resize((w, h), Image.BOX if n.startswith('luz/') and n[4:9] not in ('vista', 'oeste') else Image.LANCZOS).save(b, quality=90 if n.startswith('luz/') else 86, **({'method': 6} if n.endswith('webp') else {'optimize': True}))
print('livianas', len(LADO), f'{t0/2**20:.0f} -> {t1/2**20:.0f} MB en memoria')
