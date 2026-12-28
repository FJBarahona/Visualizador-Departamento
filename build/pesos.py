# anota en plano.json que archivos cargar y cuanto pesan (para la barra de progreso); los de los muebles van aparte
import json, os
W = os.path.dirname(os.path.abspath(__file__))+'/../web'; p = json.load(open(f'{W}/plano.json')); T = [[], []]
for k in (0, 1):
    for m in sorted({s['m'] for s in p['subs'] if s['f'] == k}):
        for q in ('map', 'n', 'rm'):
            if q in p['mats'][m]: T[k].append(f"tex/{p['mats'][m][q]}.jpg")
f = ['modelo.json']+T[0]+[f'luz/{g}.webp' for g in ('shell0', 'shell1', 'furn0', 'furn1', 'calle', 'fondo', 'vista', 'vista_d', 'oeste', 'oeste_d')]+[f'luz/env_{n}.webp' for n in p['sonda']]; g = ['modelo_m.json']+[t for t in T[1] if t not in f]+[f'luz/{n}.webp' for n in ('shell0m', 'shell1m', 'mueb0', 'mueb1')]
fo = ['foto.json']+[f'luz/foto_{n}.webp' for n in ('f', 'o', 'c', 's')] if 'foto' in p else []   # la vista con fotos, que se baja al pedirla
z = lambda L: {n: os.path.getsize(f'{W}/{n}') if os.path.exists(f'{W}/{n}') else 1 for n in dict.fromkeys(L)}
p['pesos'], p['pesosM'], p['pesosF'] = z(f), z(g), z(fo); M = f'{W}/movil/'; p['ligeros'] = {n: os.path.getsize(M+n) for n in f+g+fo if os.path.exists(M+n)}; json.dump(p, open(f'{W}/plano.json', 'w'), separators=(',', ':'))
print(len(f), round(sum(p['pesos'].values())/1e6, 2), 'MB', '| muebles', len(g), round(sum(p['pesosM'].values())/1e6, 2), 'MB'); print('celular', round((sum(p['ligeros'].get(n, v) for n, v in p['pesos'].items()))/1e6, 2), 'MB'); print('fotos', round(sum(p['pesosF'].values())/1e6, 2), 'MB, en celular', round(sum(p['ligeros'].get(n, v) for n, v in p['pesosF'].items())/1e6, 2), 'MB'); print('sin usar:', [t for t in os.listdir(W+'/tex') if 'tex/'+t not in p['pesos'] and 'tex/'+t not in p['pesosM']])
