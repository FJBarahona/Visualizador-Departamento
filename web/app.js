// Recorrido en primera persona. Ejes: x = plano x, y = altura, z = plano y (hacia la calle).
import * as T from 'three';
const $ = id => document.getElementById(id), { PI, min, max, abs, hypot, sin, cos, atan2, sqrt } = Math;
const quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
const LM = 6, ENV = 16, FONDO = 8, FUERA = .95;              // escalas de la luz horneada (raiz cuadrada en 8 bits)

// La vista con muebles esta lista pero oculta: con true vuelven a salir los botones Vacío y Amoblado
const MUEBLES = false; for (const e of document.querySelectorAll('[data-muebles]')) e.hidden = !MUEBLES;
const FOTOS = false; for (const e of document.querySelectorAll('[data-fotos]')) e.hidden = !FOTOS;   // la vista de afuera hecha con fotos queda guardada y sin boton: con true vuelve a salir

// ---------- celular: menos memoria, y volver al mismo sitio si el telefono recarga la pagina ----------
const TACTIL = matchMedia('(pointer:coarse)').matches; document.documentElement.classList.toggle('tactil', TACTIL);
const CLAVE = 'recorrido', lee = () => { try { return JSON.parse(localStorage.getItem(CLAVE)); } catch { return null; } }, anota = v => { try { localStorage.setItem(CLAVE, JSON.stringify(v)); } catch { /* sin permiso: no se recuerda */ } };
const antes = lee(), hace = antes ? Date.now() - antes.t : 9e9, cayo = !!antes?.vivo && hace < 15e3;   // se cerro de golpe hace un instante: fue por memoria
const recarga = cayo || hace < 18e5 && performance.getEntriesByType('navigation')[0]?.type === 'reload';
let fallas = min(2, (hace < 216e5 ? antes.fallas | 0 : 0) + (cayo ? 1 : 0)), vivo = true;            // cada caida baja un escalon la calidad
let foto = () => ({ yo: recarga ? antes.yo : null, maq: recarga && antes.maq, piso: antes?.piso, am: recarga && antes.am, fo: recarga && antes.fo }); // mientras carga se conserva lo anterior
const guarda = () => anota({ t: Date.now(), vivo, fallas, ...foto() }), cuida = v => { vivo = v; guarda(); };
guarda(); setInterval(() => { if (vivo) guarda(); }, 1000); addEventListener('pagehide', () => cuida(false)); document.addEventListener('visibilitychange', () => cuida(!document.hidden));
const TOPE = [4096, 1536, 1024][fallas], NITIDEZ = TACTIL ? [2, 1.5, 1.15][fallas] : 2;

// ---------- ambientes ----------
const V = [ // nombre, x, y, piso, rumbo (0 este, 90 calle), clave de area, inclinacion
  // cada punto esta lo mas atras posible, con la espalda en la pared, para que se vea el cuarto entero
  ['Entrada', 9.45, 3.5, 0, 186, 'Sala comedor', -.13], ['Sala', 5.6, .5, 0, 62, 'Sala comedor', -.13], ['Escalera', 7.6, 5.7, 0, -72, 'Sala comedor', -.06],
  ['Cocina', 5.0, 3.5, 0, 168, 'Cocina y lavandería', -.15], ['Patio lavandería', 2.4, 1.2, 0, 196, 'Patio', -.2], ['Baño de visita', 3.8, 2.4, 0, 238, 'Baño de visita', -.35],
  ['Pasillo', 5.8, .4, 1, 88, '', -.14], ['Dormitorio 1', 5.0, 2.5, 1, 168, 'Dormitorio 1', -.15], ['Baño dormitorio 1', 4.8, 4.0, 1, 102, 'Baño del dormitorio 1', -.3],
  ['Dormitorio 2', 5.7, 3.1, 1, 66, 'Dormitorio 2', -.15], ['Dormitorio 3', 8.3, 1.7, 1, 68, 'Dormitorio 3', -.13], ['Baño del pasillo', 5.0, .6, 1, 148, 'Baño del pasillo', -.3]];
const ZONAS = [[['Escalera', 8.55, .1, 9.8, 2.85], ['Patio lavandería', .1, -.2, 2.66, 1.55], ['Baño de visita', 2.7, .85, 3.98, 2.75], ['Cocina', .1, 1.5, 4.05, 5.7], ['Cocina', 4, 3.69, 5.17, 5.8], ['Cocina', 4, 1.2, 4.74, 3.7], ['Entrada', 8.9, 2.85, 9.8, 3.95], ['Sala', 4.7, .1, 9.8, 6.5]],
  [['Baño dormitorio 1', 4.0, 3.92, 5.12, 6.4], ['Baño del pasillo', 2.7, .1, 5.19, 1.9], ['Pasillo', 5.18, .1, 6.4, 2.97], ['Escalera', 6.35, .1, 9.8, 1.3], ['Dormitorio 2', 5.2, 2.95, 8.07, 6.3], ['Dormitorio 3', 6.4, 1.3, 11, 7.4], ['Dormitorio 1', 0, 1.6, 5.2, 5.6]]];
// puertas: donde flota el letrero, ambiente al que llevan y a donde se vuelve desde adentro
const PUERTAS = [[4.5, 3.3, 0, 3, 1], [3.93, 2.38, 0, 5, 3], [2.1, 1.5, 0, 4, 3], [9.15, 2.55, 0, 6, 6, 'Segundo piso'], [6.55, .72, 1, 1, 1, 'Primer piso'], [5.27, 2.42, 1, 7, 6], [5.8, 3.0, 1, 9, 6], [6.5, 1.8, 1, 10, 6], [5.12, .6, 1, 11, 6], [4.8, 3.95, 1, 8, 7]];
const CORTE = [2.18, 5.35];                       // altura a la que se corta cada piso en la maqueta

// ---------- carga ----------
let plano; const bar = $('carga');
const pide = async (u, cb) => { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); if (!r.body) { const b = await r.blob(); cb(b.size); return b; }
  const rd = r.body.getReader(), p = []; for (;;) { const { done, value } = await rd.read(); if (done) break; p.push(value); cb(value.length); } return new Blob(p); };
const img = async b => { const i = new Image(); i.src = URL.createObjectURL(b); await i.decode(); return i; };
const bota = i => { URL.revokeObjectURL(i.src); i.src = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=='; };   // suelta la copia que ya esta en la tarjeta grafica
const binario = s => { const t = atob(s), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); return a.buffer; };

const lz = $('lienzo'), esc = new T.Scene(), cam = new T.PerspectiveCamera(60, 1, .04, 200);
let R; const ENVS = {}, GR = {}, uni = { abajo: [] }, espejos = [];

function oscuro() { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : matchMedia('(prefers-color-scheme:dark)').matches; }

T.ShaderChunk.tonemapping_pars_fragment = T.ShaderChunk.tonemapping_pars_fragment.replace('color *= toneMappingExposure;\n\tcolor = LINEAR_SRGB_TO_LINEAR_REC2020 * color;', 'color *= toneMappingExposure * vec3( 1., 1., 1.03 );\n\tcolor = LINEAR_SRGB_TO_LINEAR_REC2020 * color;').replace('color = agxDefaultContrastApprox( color );', 'color = agxDefaultContrastApprox( color );\ncolor = pow( max( color, vec3( 0. ) ), vec3( 1.42 ) ) * .968 + .032;color = mix( vec3( dot( color, vec3( .2126, .7152, .0722 ) ) ), color, 1.14 );'); // un poco mas de contraste

// la luz horneada se lee con un filtro bicubico: asi no se notan los cuadros de la textura
const BIC = `vec4 bic(sampler2D t,vec2 u){vec2 s=vec2(textureSize(t,0)),p=u*s-.5,f=fract(p);p-=f;vec2 a=1.-f,f2=f*f,w0=a*a*a/6.,w1=2./3.-f2+.5*f2*f,w3=f2*f/6.,w2=1.-w0-w1-w3,g0=w0+w1,g1=w2+w3,h0=(p+w1/g0-.5)/s,h1=(p+w3/g1+1.5)/s;
  return (texture2D(t,h0)*g0.x+texture2D(t,vec2(h1.x,h0.y))*g1.x)*g0.y+(texture2D(t,vec2(h0.x,h1.y))*g0.x+texture2D(t,h1)*g1.x)*g1.y;}\n`;
const uF = { value: FUERA }, uCam = { value: new T.Vector3() }; // brillo de la calle, que no cambia con la exposicion de cada ambiente
const LUZ = {};                                  // exposicion de cada ambiente, segun su luz

async function cargar() {
  R = new T.WebGLRenderer({ canvas: lz, antialias: fallas < 2, powerPreference: 'high-performance' });
  R.toneMapping = T.AgXToneMapping; R.toneMappingExposure = 1.0; R.setPixelRatio(min(devicePixelRatio, NITIDEZ));
  plano = await (await fetch('plano.json', { cache: 'no-cache' })).json();
  const F = {}, chico = TACTIL && plano.ligeros || {}, baja = async (pesos, avisa) => { const nom = Object.keys(pesos), tot = nom.reduce((a, n) => a + (chico[n] || pesos[n]), 0); let got = 0; const cb = n => { got += n; avisa(min(.99, got / tot), got, tot); };
    await Promise.all(nom.map(async n => { const q = chico[n] ? 'movil/' + n : n, b = await pide(plano.v?.[q] ? `${q}?v=${plano.v[q]}` : q, cb);   // cada archivo lleva su version, para no mezclar lo nuevo con lo que el navegador tenga guardado
      F[n] = n.endsWith('.json') ? binario(JSON.parse(await b.text()).datos) : b; })); };
  // las imagenes se abren de una en una: a la tarjeta grafica y afuera, para no juntar todas en memoria
  const cola = [], pon = (n, ...ts) => { cola.push([n, ts]); return ts[0]; };
  const sube = async () => { while (cola.length) { const [n, ts] = cola.shift(), i = await img(F[n]), g = max(i.width, i.height), lz2 = g > TOPE && document.createElement('canvas');
    if (lz2) { lz2.width = Math.round(i.width * TOPE / g); lz2.height = Math.round(i.height * TOPE / g); lz2.getContext('2d').drawImage(i, 0, 0, lz2.width, lz2.height); }
    ts[0].image = lz2 || i; for (const t of ts) t.needsUpdate = true; for (const t of ts) R.initTexture(t); ts[0].source.data = null; if (lz2) lz2.width = lz2.height = 0; bota(i); if (n.startsWith('tex/')) delete tex['=' + n.slice(4, -4)]; else if (!/shell/.test(n)) delete F[n]; } };
  await baja(plano.pesos, (p, got, tot) => { bar.firstElementChild.style.setProperty('--p', p * 100 + '%'); bar.lastElementChild.textContent = `Cargando ${(got / 1e6).toFixed(1)} de ${(tot / 1e6).toFixed(1)} MB`; });
  const tex = {}; const aniso = min(8, R.capabilities.getMaxAnisotropy());
  const textura = (n, s, srgb) => { const k = n + s; if (tex[k]) return tex[k]; const L = tex['=' + n]; let t; if (L) { t = L[0].clone(); L.push(t); } else { t = new T.Texture(); tex['=' + n] = [t]; cola.push([`tex/${n}.jpg`, tex['=' + n]]); }   // la misma imagen a otra escala no ocupa el doble
    t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1 / s, 1 / s); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = aniso; return tex[k] = t; };
  const luz = {}, ponLuz = L => { for (const g of L) { const t = luz[g] = new T.Texture(); t.channel = 1; t.generateMipmaps = false; t.minFilter = T.LinearFilter; pon(`luz/${g}.webp`, t); } }; ponLuz(['shell0', 'shell1', 'furn0', 'furn1']);
  const calle = pon('luz/calle.webp', new T.Texture()); calle.channel = 1; calle.anisotropy = aniso;

  // sondas de reflejo por ambiente
  const pm = new T.PMREMGenerator(R), cv = document.createElement('canvas'), cx = cv.getContext('2d', { willReadFrequently: true });
  for (const n in plano.sonda) {
    const im = await img(F[`luz/env_${n}.webp`]), w = cv.width = im.width, h = cv.height = im.height; cx.drawImage(im, 0, 0); bota(im); delete F[`luz/env_${n}.webp`]; const d = cx.getImageData(0, 0, w, h).data, a = new Uint16Array(w * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = (y * w + (x + w / 4) % w) * 4, o = ((h - 1 - y) * w + x) * 4; for (let c = 0; c < 3; c++) { const v = d[s + c] / 255; a[o + c] = T.DataUtils.toHalfFloat(v * v * ENV); } a[o + 3] = 15360; }
    { let q = 0, l = 0; for (let y = 0; y < h; y++) { const k = sin((y + .5) / h * PI); for (let x = 0; x < w; x += 2) { const o = (y * w + x) * 4, v = (d[o] ** 2 * .2126 + d[o + 1] ** 2 * .7152 + d[o + 2] ** 2 * .0722) / 65025 * ENV; q += k; l += Math.log(max(.02, min(v, 4))) * k; } } LUZ[n] = Math.exp(l / q); } // promedio logaritmico: las ventanas no mandan
    const t = new T.DataTexture(a, w, h, T.RGBAFormat, T.HalfFloatType); t.mapping = T.EquirectangularReflectionMapping; t.magFilter = t.minFilter = T.LinearFilter; t.needsUpdate = true; ENVS[n] = pm.fromEquirectangular(t).texture; t.dispose();
  }
  pm.dispose();

  // materiales: la luz viene horneada; los pulidos suman reflejo con correccion de paralaje
  const basico = (m, tela) => { m.dithering = true; m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + BIC).replace('vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );', 'vec4 lightMapTexel = bic( lightMap, vLightMapUv );').replace('lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI', tela ? 'telaLuz(lightMapTexel.rgb * lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI)' : 'lightMapTexel.rgb * lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI'); if (tela) s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvec3 telaLuz(vec3 l){return l*.66*pow(max(dot(l,vec3(.3333)),.004),-.42);}'); }; m.customProgramCacheKey = () => 'b' + !!tela; return m; };   // en las cortinas el contraluz de la ventana se suaviza, como en las fotos
  const pulido = (m, r, lm, ocl, br = 1) => {
    const [x0, y0, x1, y1] = plano.cuartos[r][0], z0 = plano.cuartos[r][1], z1 = plano.cuartos[r][2], p = plano.sonda[r];
    m.envMap = ENVS[r]; m.dithering = true; m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uA: { value: new T.Vector3(x0, z0, y0) }, uB: { value: new T.Vector3(x1, z1, y1) }, uC: { value: new T.Vector3(p[0], z0 + 1.35, p[1]) }, uO: { value: ocl } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;uniform vec3 uA,uB,uC;uniform float uO;' + BIC)
        .replace('#include <envmap_physical_pars_fragment>', T.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
          'vec3 q=clamp(vWP,uA+.01,uB-.01),e=max((uB-q)/reflectVec,(uA-q)/reflectVec);reflectVec=normalize(q+reflectVec*min(min(e.x,e.y),e.z)-uC);vec4 envMapColor=textureCubeUV(envMap,reflectVec,roughness);'))
        .replace('#include <lights_fragment_maps>', `${lm ? 'vec4 lt=bic(lightMap,vLightMapUv);lt.rgb*=lt.rgb;irradiance+=lt.rgb*lightMapIntensity;float oc=mix(1.,clamp(sqrt(dot(lt.rgb,vec3(.33))*3.),.12,1.),uO);' : 'float oc=1.;'} radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*oc*${br.toFixed(2)};`);
    }; m.customProgramCacheKey = () => 'p' + lm + br; return m; };
  const mats = {};
  const material = (n, r, g) => {
    const k = n + r + g; if (mats[k]) return mats[k]; const d = plano.mats[n], c = new T.Color(d.c), lm = !d.nolm, o = { color: c }; if (d.map) o.map = textura(d.map, d.s, true); if (lm) { o.lightMap = luz[g]; o.lightMapIntensity = PI * LM; } if (d.side) o.side = T.DoubleSide; let m;
    if (n === 'afuera') { m = new T.MeshBasicMaterial({ map: calle, dithering: true }); m.onBeforeCompile = s => { s.uniforms.uF = uF; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uF;').replace('#include <map_fragment>', `vec4 af=texture2D(map,vMapUv);diffuseColor.rgb=af.rgb*af.rgb*vec3(1.06,1.,.92)*${FONDO}.*uF;`); }; m.customProgramCacheKey = () => 'af'; }
    else if (n === 'reja') { m = new T.MeshBasicMaterial(o); m.onBeforeCompile = s => { s.uniforms.uF = uF; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vN;').replace('#include <project_vertex>', '#include <project_vertex>\nvN=normal;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uF;varying vec3 vN;').replace('#include <color_fragment>', `diffuseColor.rgb*=mix(.62,1.,abs(normalize(vN).z))*uF*${(1.05 / FUERA).toFixed(3)};`); }; m.customProgramCacheKey = () => 'rj'; }
    else if (n === 'vidrio') m = pulido(new T.MeshStandardMaterial({ color: 0xe6f0ef, metalness: 1, roughness: .02, transparent: true, opacity: .05, depthWrite: false, side: T.DoubleSide }), r, 0, 0);
    else if (n.startsWith('esm_')) m = pulido(new T.MeshStandardMaterial({ color: 0, emissive: d.c, roughness: d.r, transparent: true, opacity: .93, side: T.DoubleSide }), r, 0, 0);   // vidrio pavonado de las puertas
    else if (d.unlit) { m = new T.MeshBasicMaterial(o); if (n === 'foco') m.color.multiplyScalar(5); if (n === 'esmerilado2') m.color.multiplyScalar(1.6); else if (n.startsWith('esmerilado')) { m.color.multiplyScalar(3.4); m.transparent = true; m.opacity = .985; m.side = T.DoubleSide; }
      if (n === 'esmerilado_r') { m.opacity = .97; m.onBeforeCompile = s => { // vidrio de la cocina: la reja de afuera se adivina como sombra suave
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <color_fragment>', 'float ub=(length(vec2(vWP.x-.159,vWP.z-4.4363))-.60)/.19917,fb=abs(fract(ub+.5)-.5)*.19917;diffuseColor.rgb*=1.-.13*exp(-fb*fb/.00055);diffuseColor.rgb*=mix(.80,1.06,smoothstep(.55,2.1,vWP.y));'); }; } }
    else if (n === 'persiana') { m = new T.MeshBasicMaterial(o); m.color.multiplyScalar(.95); }
    else if (n === 'cortina') { m = new T.MeshBasicMaterial(o); m.transparent = true; m.opacity = .84; m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vN;').replace('#include <project_vertex>', '#include <project_vertex>\nvN=normal;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vN;').replace('#include <color_fragment>', 'float cf=abs(normalize(vN).z);diffuseColor.rgb*=mix(.40,.98,cf*cf);diffuseColor.a*=mix(1.15,.92,cf);'); }; }
    else if (d.env) { if (d.n) o.normalMap = textura(d.n, d.s); if (d.rm) o.roughnessMap = textura(d.rm, d.s); m = pulido(new T.MeshStandardMaterial({ ...o, roughness: d.r, metalness: d.m || 0 }), r, 1, d.m ? 0 : 1, d.br); }
    else m = basico(new T.MeshBasicMaterial(o), n.startsWith('cortina'));
    return mats[k] = m; };

  const arma = k => { const B = F[k ? 'modelo_m.json' : 'modelo.json']; for (const s of plano.subs) { if (s.f !== k) continue;
    const g = new T.BufferGeometry(), P = new Uint16Array(B, s.p, s.n * 4);
    const ia = new T.InterleavedBuffer(P, 4), po = new T.InterleavedBufferAttribute(ia, 3, 0, true); g.setAttribute('position', po);
    g.setAttribute('normal', new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(B, s.q, s.n * 4), 4), 3, 0, true));
    const uv = new Uint16Array(B, s.a, s.n * 2), f = new Float32Array(s.n * 2); for (let i = 0; i < f.length; i++) f[i] = uv[i] / 65535 * s.us; g.setAttribute('uv', new T.BufferAttribute(f, 2));
    g.setAttribute('uv1', new T.BufferAttribute(new Uint16Array(B, s.b, s.n * 2), 2, true)); g.setIndex(new T.BufferAttribute(s.w === 2 ? new Uint16Array(B, s.i, s.k) : new Uint32Array(B, s.i, s.k), 1));
    const m = new T.Mesh(g, material(s.m, s.r, s.g)); m.scale.setScalar(s.sc); m.position.fromArray(s.lo); m.updateMatrixWorld(); m.matrixAutoUpdate = false; m.name = s.m; g.computeBoundingSphere();
    if (m.material.transparent) m.renderOrder = s.m === 'vidrio' ? 3 : 2; if (!GR[s.g]) esc.add(GR[s.g] = new T.Group()); GR[s.g].add(m); if (s.g === 'furn0' && (s.m === 'calamina' || /cocina|patio|bano/.test(s.r))) uni.abajo.push(m);   // lo de cocina, patio y bano no se ve desde arriba, y de canto dejaba puntitos sobre las paredes
  } };
  arma(0);
  // muebles: se bajan recien cuando alguien los pide, con su propia luz
  uni.amoblar = async (si, avisa) => { if (si && !GR.mueb0) { await baja(plano.pesosM, avisa); ponLuz(['mueb0', 'mueb1']); arma(1); for (const g of ['mueb0', 'mueb1', 'nolmM']) if (GR[g]) GR[g].visible = false; await sube(); }
    for (const g of ['shell0', 'shell1']) { const a = si ? g + 'm' : g, z = si ? g : g + 'm'; if (!luz[a]) { ponLuz([a]); await sube(); } for (const m of GR[g].children) if (m.material.lightMap) m.material.lightMap = luz[a]; if (TACTIL && luz[z]) { luz[z].dispose(); delete luz[z]; } }   // en celular solo queda la luz que se usa
    for (const g of ['mueb0', 'mueb1', 'nolmM']) if (GR[g]) GR[g].visible = si; };

  // vista exterior: dos panoramas con su distancia, para que la calle se mueva como debe al caminar; arriba, el cielo
  const cielo = (n, w) => { const t = pon(`luz/${n}.webp`, new T.Texture()); t.wrapS = w; t.generateMipmaps = false; t.minFilter = T.LinearFilter; return { value: t }; }, B = T.ClampToEdgeWrapping;
  uni.cielo = new T.Mesh(new T.SphereGeometry(80, 48, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { t: cielo('fondo', T.RepeatWrapping), v: cielo('vista', B), vd: cielo('vista_d', B), w: cielo('oeste', B), wd: cielo('oeste_d', B), uF, uCam }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D t,v,vd,w,wd;uniform vec3 uCam;uniform float uF;varying vec3 d;
      vec2 an(vec3 n){return degrees(vec2(atan(-n.x,n.z),asin(clamp(n.y,-1.,1.))));}
      vec2 uv(vec3 n,vec4 r){vec2 q=an(n);if(r.x>0.&&q.x<0.)q.x+=360.;return (q-r.xy)/r.zw;}
      // busca que punto de la panoramica se ve en esa direccion; en los bordes (copas, techos) la busqueda salta entre lo cercano y lo lejano: ahi gana lo lejano
      vec3 hacia(vec3 n,vec3 o,float b,float c2,float l){return normalize(o+n*(-b+sqrt(max(0.,b*b-c2+l*l))));}
      float lej(sampler2D m,vec3 p,vec4 r){float k=texture2D(m,clamp(uv(p,r),0.,1.)).r;return min(900.,4./max(k*k,.004));}
      vec2 sigue(sampler2D m,vec3 n,vec3 c,vec4 r){vec3 o=uCam-c;float b=dot(o,n),c2=dot(o,o);vec3 p=hacia(n,o,b,c2,60.);for(int i=0;i<6;i++)p=hacia(n,o,b,c2,lej(m,p,r));
        float l=lej(m,p,r);vec3 p2=hacia(n,o,b,c2,l);return uv(lej(m,p2,r)>l?p2:p,r);}
      float marco(vec2 q){vec2 e=smoothstep(vec2(0.),vec2(.05,.06),q)*smoothstep(vec2(1.),vec2(.95,.94),q);return e.x*e.y;}
      void main(){vec3 n=normalize(d);vec2 a=vec2(atan(n.z,n.x)*.15915494+.75,asin(n.y)*.31830989+.5);vec3 c=texture2D(t,a).rgb;
      float s=(-.05-uCam.x)/n.x,y=uCam.z+n.z*s;bool lado=n.x<0.&&y<4.45;vec4 r=lado?vec4(15.,-52.,150.,82.):vec4(-80.,-36.,160.,54.);
      vec2 q=lado?sigue(wd,n,vec3(-.75,4.4,3.1),r):sigue(vd,n,vec3(6.,4.,5.8),r);vec2 g=clamp(q,0.,1.);vec3 k=lado?texture2D(w,g).rgb:texture2D(v,g).rgb;c=mix(c,k,marco(q));
      gl_FragColor=vec4(c*c*vec3(1.06,1.,.92)*${FONDO}.*uF,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); uni.cielo.renderOrder = -1; esc.add(uni.cielo);

  // la misma vista de afuera, pero hecha con las fotos del lugar: el suelo y las casas son una malla con la foto encima, y lo que esta parado (rejas, postes, juegos) va recortado aparte. Se baja recien al pedirla
  const FO = { c: null, tex: [] }, MO = [['luz/calle.webp', calle], ...[['fondo', 't'], ['vista', 'v'], ['vista_d', 'vd'], ['oeste', 'w'], ['oeste_d', 'wd']].map(([n, u]) => [`luz/${n}.webp`, uni.cielo.material.uniforms[u].value])]; let sueltas = false;
  const texF = (n, mip) => { const t = new T.Texture(); t.colorSpace = T.SRGBColorSpace; t.anisotropy = aniso; if (!mip) { t.generateMipmaps = false; t.minFilter = T.LinearFilter; } FO.tex.push([`luz/${n}.webp`, t]); return pon(`luz/${n}.webp`, t); };
  const lado = (map, q, o) => { const m = new T.MeshBasicMaterial({ map, toneMapped: false, side: T.DoubleSide, ...o }); m.onBeforeCompile = s => { s.uniforms.uCam = uCam; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');   // por la ventana del costado se ve la foto del costado
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;uniform vec3 uCam;').replace('#include <map_fragment>', `vec3 rn=vWP-uCam;bool costado=rn.x<0.&&uCam.z+rn.z*(-.05-uCam.x)/rn.x<4.45;${['if(costado)discard;', 'if(!costado)discard;', ''][q]}\n#include <map_fragment>`); }; m.customProgramCacheKey = () => 'fo' + q; return m; };
  const armaFotos = () => { const B = F['foto.json'], g = FO.c = new T.Group(), q = plano.foto, C = texF('foto_c', true);
    [['f', 0], ['o', 1]].forEach(([n, k]) => { const d = q[n], la = new Float32Array(B, ...d.la), dz = new Uint16Array(B, ...d.d), p = new Float32Array(d.nx * d.ny * 3), u = new Float32Array(d.nx * d.ny * 2), ix = new Uint32Array((d.nx - 1) * (d.ny - 1) * 6); let e = 0;
      for (let j = 0, i = 0; j < d.ny; j++) for (let a = 0; a < d.nx; a++, i++) { const lo = (d.lon[0] + (d.lon[1] - d.lon[0]) * a / (d.nx - 1)) * PI / 180, l = la[j] * PI / 180, t = Math.exp(dz[i] / 65535 * 6), c = cos(l) * t; p[i * 3] = d.P[0] - sin(lo) * c; p[i * 3 + 1] = d.P[2] + sin(l) * t; p[i * 3 + 2] = d.P[1] + cos(lo) * c; u[i * 2] = a / (d.nx - 1); u[i * 2 + 1] = (la[j] - d.lat[0]) / (d.lat[1] - d.lat[0]);
        if (j < d.ny - 1 && a < d.nx - 1) { ix.set([i, i + 1, i + d.nx, i + 1, i + d.nx + 1, i + d.nx], e); e += 6; } }
      const ge = new T.BufferGeometry(); ge.setAttribute('position', new T.BufferAttribute(p, 3)); ge.setAttribute('uv', new T.BufferAttribute(u, 2)); ge.setIndex(new T.BufferAttribute(ix, 1)); g.add(new T.Mesh(ge, lado(texF('foto_' + n, !TACTIL), k))); });
    q.c.forEach((d, k) => { const v = new T.InterleavedBuffer(new Float32Array(B, ...d.v), 5), ge = new T.BufferGeometry(); ge.setAttribute('position', new T.InterleavedBufferAttribute(v, 3, 0)); ge.setAttribute('uv', new T.InterleavedBufferAttribute(v, 2, 3)); ge.setIndex(new T.BufferAttribute(new Uint32Array(B, ...d.i), 1)); const m = new T.Mesh(ge, lado(C, k, { transparent: true, depthWrite: false })); m.renderOrder = 1; g.add(m); });
    const s = new T.Mesh(new T.SphereGeometry(600, 32, 16), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { t: { value: texF('foto_s') } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform sampler2D t;varying vec3 d;void main(){vec3 n=normalize(d);gl_FragColor=vec4(texture2D(t,vec2(atan(-n.x,n.z)*.15915494+.5,asin(n.y)*.31830989+.5)).rgb,1.);\n#include <colorspace_fragment>\n}' }));
    s.renderOrder = -1; g.add(s); uni.cieloF = s; for (const m of g.children) m.frustumCulled = false; esc.add(g); uni.fotosG = g; };
  uni.fotos = async (si, avisa) => { const deja = L => { for (const [, t] of L) t.dispose(); }, trae = (L, otra) => baja(Object.fromEntries(L.map(([n]) => [n, plano.pesos[n] || plano.pesosF[n]])), avisa).then(() => { deja(otra); for (const [n, t] of L) pon(n, t); return sube(); });   // en celular solo se queda en memoria la vista que se esta usando; la otra se suelta recien cuando ya bajo la nueva
    if (si && !FO.c) { await baja(plano.pesosF, avisa); if (TACTIL) { deja(MO); sueltas = true; } armaFotos(); await sube(); delete F['foto.json']; } else if (TACTIL && sueltas) await trae(...(si ? [FO.tex, MO] : [MO, FO.tex])); };

  // tapas del corte para la maqueta
  uni.capas = [0, 1].map(k => { const p = [], y = CORTE[k] - .001, q = (a, b, c, d) => p.push(...a, ...c, ...b, ...a, ...d, ...c); for (const [x0, y0, x1, y1] of [...plano.capas[k], ...(k ? [] : [[6.71, .144, 7.10, 1.274]])]) { const e = .006; q([x0 - e, y, y0 - e], [x1 + e, y, y0 - e], [x1 + e, y, y1 + e], [x0 - e, y, y1 + e]); } // se enciman un poco para no dejar rendijas
    if (!k) q([-.09, y, 4.387], [9.95, y, 6.374], [9.9, y, 6.62], [-.14, y, 4.633]); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: 0x2b3134, toneMapped: false, side: T.DoubleSide })); m.visible = false; esc.add(m); return m; });
  { // base de la maqueta del primer piso
    const p = [], q = (a, b, c, d) => p.push(...a, ...b, ...c, ...a, ...c, ...d), A = [-.12, 4.5], B = [10.0, 6.5], C = [9.97, 6.75], D = [-.15, 4.75], h = -.004, l = -.86; q([A[0], h, A[1]], [B[0], h, B[1]], [C[0], h, C[1]], [D[0], h, D[1]]); q([D[0], h, D[1]], [C[0], h, C[1]], [C[0], l, C[1]], [D[0], l, D[1]]);
    for (const [x0, y0, x1, y1] of [[9.8, -.18, 10, 6.5], [-.12, -.18, -.05, 4.5], [-.12, -.18, 10, -.1]]) q([x0, h, y0], [x1, h, y0], [x1, h, y1], [x0, h, y1]);
    for (const [a, b] of [[D, A], [A, [-.12, -.18]], [[-.12, -.18], [10.0, -.18]], [[10.0, -.18], B], [B, C]]) q([a[0], h, a[1]], [b[0], h, b[1]], [b[0], l, b[1]], [a[0], l, a[1]]);
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); uni.base = new T.Mesh(g, new T.MeshBasicMaterial({ color: 0xb9c0c2, side: T.DoubleSide, toneMapped: false })); uni.base.visible = false; esc.add(uni.base); }
  uni.marca = new T.Mesh(new T.RingGeometry(.13, .17, 40).rotateX(-PI / 2), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .9, depthTest: true, toneMapped: false })); uni.marca.visible = false; esc.add(uni.marca);
  bar.lastElementChild.textContent = 'Preparando los ambientes'; await sube();
}

// ---------- piso, choques y rutas ----------
const SA = -.74, KO = -.37, PA = -.47, ZI = -.535, UP = 2.8, HS = 3.54 / 19, EX = 8.602, EY = 1.275, EI = 2.775, CAIDA = .43; // EX, EY: eje de la escalera; EI: primer paso; CAIDA: lo mas que se baja de un paso
function alturas(x, y) { // el Dormitorio 3 pasa por encima del primer tramo: ahi hay escalera y piso a la vez
  const o = [];
  if (y < 1.5 && x < 2.609) o.push(PA); else if (y < 2 ? x < 4.735 : y < 3.69 ? x < 4.43 - (y - 2.01) * .06 : x < (y < 3.92 ? 4.955 + (y - 3.69) * .85 : 5.16)) o.push(KO); else if (y >= 2 && y < 3.69 && x < 4.73 + (y - 2) * .012) o.push(ZI); else o.push(SA);
  if (x > EX && x < 9.75 && y >= EY && y < EI + .06) o.push(SA + HS * max(0, min(6.6, (EI - y) / .25 + .6)), UP); else if (x > EX && y < EY) o.push(SA + HS * (6.6 + 3.4 * atan2(EY - y, x - EX) / (PI / 2)));
  else if (x > 6.352 && y < EY) o.push(SA + HS * min(19, 10 + (EX - x) / .25)); else if (!(y < 1.5 && x < 2.649)) o.push(UP);
  return o; }
const nivelDe = (x, y, k) => k ? UP : alturas(x, y)[0];
const suelo = (x, y, z) => { let b = null; for (const h of alturas(x, y)) if (h <= z + .26 && (b === null || h > b)) b = h; return b; };
let COL;
function empuja(p, r) { // saca el circulo de los obstaculos
  let t = false; for (let k = 0; k < 3; k++) { let hit = false; for (const c of COL) {
    if (c[5] > p.z + 1.6 || c[6] < p.z + .3) continue; const dx = p.x - c[0], dy = p.y - c[1], X = dx * c[7] + dy * c[8], Y = -dx * c[8] + dy * c[7]; if (abs(X) > c[2] + r || abs(Y) > c[3] + r) continue;
    let qx = max(-c[2], min(c[2], X)), qy = max(-c[3], min(c[3], Y)), ex = X - qx, ey = Y - qy, d = hypot(ex, ey); if (d >= r) continue; let nx, ny, m; hit = t = true;
    if (d > 1e-6) { nx = ex / d; ny = ey / d; m = r - d; } else { const a = c[2] - abs(X), b = c[3] - abs(Y); if (a < b) { nx = Math.sign(X) || 1; ny = 0; m = a + r; } else { nx = 0; ny = Math.sign(Y) || 1; m = b + r; } }
    p.x += (nx * c[7] - ny * c[8]) * m; p.y += (nx * c[8] + ny * c[7]) * m; } if (!hit) break; } return t; }
const libre = (x, y, z, r, h) => !COL.some(c => { if (h ? c[5] > h || c[6] < h : c[5] > z + 1.6 || c[6] < z + .3) return false; const dx = x - c[0], dy = y - c[1], X = dx * c[7] + dy * c[8], Y = -dx * c[8] + dy * c[7]; return hypot(max(0, abs(X) - c[2]), max(0, abs(Y) - c[3])) < r; });
const ve = (x, y, a, b, h) => { const d = hypot(a - x, b - y), n = Math.ceil(d / .06); if (d > 9) return false; for (let i = 1; i < n; i++) if (!libre(x + (a - x) * i / n, y + (b - y) * i / n, h - .9, .005, h)) return false; return true; };
const PASO = .1, nodos = new Map(); const kk = (i, j, z) => i + ',' + j + ',' + (z > 1.7 ? 1 : 0);
function malla() { // inundacion desde la entrada: solo lo que de verdad se puede caminar
  nodos.clear(); const n0 = { i: 92, j: 34, z: SA, v: [] }, q = [n0]; nodos.set(kk(92, 34, SA), n0);
  while (q.length) { const a = q.pop(); for (let di = -1; di < 2; di++) for (let dj = -1; dj < 2; dj++) { if (!di && !dj) continue; const i = a.i + di, j = a.j + dj, x = i * PASO, y = j * PASO, z = suelo(x, y, a.z); if (z === null || a.z - z > CAIDA) continue; let b = nodos.get(kk(i, j, z)); if (b && abs(b.z - z) > .5) continue;
    if (!b) { if (!libre(x, y, z, .2)) continue; b = { i, j, z, v: [] }; nodos.set(kk(i, j, z), b); q.push(b); } a.v.push(b); } }
  for (const n of nodos.values()) n.c = libre(n.i * PASO, n.j * PASO, n.z, .38) ? 1 : 2.2; }
const cerca = (x, y, z) => { let b, m = 9e9; for (const n of nodos.values()) { const d = hypot(n.i * PASO - x, n.j * PASO - y) + abs(n.z - z) * 1.5; if (d < m) { m = d; b = n; } } return b; };
function ruta(a, b) { // A*
  const g = new Map([[a, 0]]), de = new Map(), ab = [a], f = new Map([[a, 0]]), H = n => hypot(n.i - b.i, n.j - b.j) + abs(n.z - b.z) * 4;
  while (ab.length) { let k = 0; for (let i = 1; i < ab.length; i++) if (f.get(ab[i]) < f.get(ab[k])) k = i; const n = ab.splice(k, 1)[0]; if (n === b) { const r = [n]; let c = n; while (de.has(c)) r.push(c = de.get(c)); return r.reverse(); }
    for (const v of n.v) { const c = g.get(n) + hypot(v.i - n.i, v.j - n.j) * v.c; if (c < (g.get(v) ?? 9e9)) { g.set(v, c); de.set(v, n); f.set(v, c + H(v)); if (!ab.includes(v)) ab.push(v); } } } return null; }
const suave = r => { let p = r.map(n => ({ x: n.i * PASO, y: n.j * PASO, z: n.z })); for (let k = 0; k < 14; k++) p = p.map((q, i) => i && i < p.length - 1 ? { x: (p[i - 1].x + q.x * 2 + p[i + 1].x) / 4, y: (p[i - 1].y + q.y * 2 + p[i + 1].y) / 4, z: q.z } : q); return p; };

// ---------- estado ----------
const yo = { x: 9.4, y: 3.5, z: SA, r: 186 * PI / 180, p: -.13, ojo: SA }, maq = { on: true, piso: 0, a: innerWidth < innerHeight ? .16 : 1.12, e: 1.02, d: 1 }; let viaje = null, guia = null, zoom = 1, ancho = 1, sucio = 3; const teclas = new Set(), jo = { x: 0, y: 0 };
const ang = d => atan2(sin(d), cos(d)), nivel = () => yo.z > 1.7 ? 1 : 0;
const zona = () => { const k = nivel(); if (sitio !== null) { const v = V[sitio]; if (v[3] === k && hypot(yo.x - v[1], yo.y - v[2]) < .3) return v[0]; } if (!k && yo.z > -.3) return 'Escalera'; for (const [n, a, b, c, d] of ZONAS[k]) if (yo.x >= a && yo.x <= c && yo.y >= b && yo.y <= d) return n; return ''; };
function ir(x, y, z, rumbo, fin, mira = -.07) { const a = cerca(yo.x, yo.y, yo.z), b = cerca(x, y, z), r = ruta(a, b); if (!r) return; let p = suave(r); if (p.length < 2) p.push({ ...p[0] }); p[0] = { x: yo.x, y: yo.y, z: yo.z }; const L = [0]; for (let i = 1; i < p.length; i++) L.push(L[i - 1] + hypot(p[i].x - p[i - 1].x, p[i].y - p[i - 1].y)); const t = L.at(-1);
  if (quieto) { Object.assign(yo, { x: p.at(-1).x, y: p.at(-1).y, z: b.z, ojo: b.z }); if (rumbo != null) { yo.r = rumbo; yo.p = mira; } sucio = 3; fin?.(); return; }
  viaje = { p, L, t, s: 0, v: 0, vm: guia ? 1.25 : max(1.5, min(3.2, t / 3.2)), rumbo, fin, mira, x: p.at(-1).x, y: p.at(-1).y, z: b.z }; sucio = 3; }
let sitio = null; // ultimo ambiente pedido: su nombre se queda mientras no te muevas de ahi
const irA = i => { sitio = i; zoom = 1; const [, x, y, k, r, , m] = V[i]; ir(x, y, nivelDe(x, y, k), r * PI / 180, null, m); };
const txGuia = () => { document.body.classList.toggle('guiado', !!guia); $('bGuia').textContent = guia ? 'Detener' : innerWidth < 560 ? 'Guiado' : 'Recorrido guiado'; };
function hoja() { const h = $('hoja'); if (!h.open) { for (const b of $('hLista').querySelectorAll('button')) b.ariaPressed = !maq.on && b.textContent === zona(); h.showModal(); h.scrollTop = 0; } }
function parar() { viaje = null; uni.marca.visible = false; avisaFin(false); if (guia) { guia = null; txGuia(); mapaBase(); } }
const ORDEN = [0, 1, 3, 4, 5, 2, 6, 11, 7, 8, 9, 10];
function salta(d) { const i = viaje && sitio !== null ? sitio : V.findIndex(v => v[0] === zona()), n = ORDEN.indexOf(max(0, i)); parar(); irA(ORDEN[(n + d + ORDEN.length) % ORDEN.length]); }
function guiar() { if (guia) { parar(); return; } avisaFin(false); if (maq.on) caminar(); guia = { n: 0, t: 0 }; txGuia(); pasoGuia(); }
// recorrido guiado: ambiente y sus paradas. Cada parada es x, y, y luego hacia donde mira, en orden (rumbo, inclinacion en grados):
// entra al cuarto, pasa por todas las ventanas y termina frente al ropero
const GUION = [[0, [9.45, 3.5, 186, -7, 150, -7]], [1, [5.6, .6, 92, -7, 36, -7]], [3, [4.4, 2.9, 150, -9], [.9, 2.6, 32, -10]], [4, [2.4, 1.2, 196, -11]], [5, [3.8, 2.4, 224, -19, 254, -23]], [2, [7.6, 5.5, -72, -3]],
  [6, [5.8, .4, 88, -8]], [11, [5, .6, 136, -20, 164, -16]], [7, [3, 2.4, 178, -7, 108, -7], [.9, 4, 12, -10]], [8, [4.8, 4.1, 102, -15, 145, -24]], [9, [6.1, 3.8, 80, -7], [6.3, 5.6, -64, -9]], [10, [8.3, 1.7, 30, -8], [8.9, 2.9, 88, -8], [8.4, 4.7, 24, -10], [8.6, 6.4, -80, -9]]]
  .flatMap(([i, ...P]) => P.flatMap(([x, y, ...M], a) => M.flatMap((r, b) => b % 2 ? [] : [{ i, x, y, r: r * PI / 180, p: M[b + 1] * PI / 180, entra: !a && !b }])));
function pasoGuia() { if (!guia) return; zoom = 1; const g = guia, q = GUION[g.n++]; if (!q) { parar(); avisaFin(true); return; } g.t = 0; sitio = q.i;
  ir(q.x, q.y, nivelDe(q.x, q.y, V[q.i][3]), q.r, () => { if (guia === g) g.t = performance.now() + (quieto ? 2400 : 1300); }, q.p);
  if (viaje && !q.entra) { const dr = ang(q.r - yo.r); viaje.cine = { u: 0, r: yo.r, dr, p: yo.p, dp: q.p - yo.p, D: max(1, viaje.t / .85, abs(dr) / .48) }; } }   // dentro del cuarto se mueve y gira a la vez, despacio, como una camara de video
function avisaFin(si) { document.body.classList.toggle('fin', si); $('fin').hidden = !si; }

// ---------- exposicion: el ojo se acostumbra a la luz de cada ambiente ----------
let expo = 1.45; const CUARTO = { 'Entrada': 'sala', 'Sala': 'sala', 'Escalera': 'sala', 'Cocina': 'cocina', 'Patio lavandería': 'patio', 'Baño de visita': 'bano1', 'Pasillo': 'hall', 'Dormitorio 1': 'dorm1', 'Baño dormitorio 1': 'bano3', 'Dormitorio 2': 'dorm2', 'Dormitorio 3': 'dorm3', 'Baño del pasillo': 'bano2' };
const expoDe = () => { const l = LUZ[nivel() && zona() === 'Escalera' ? 'hall' : CUARTO[zona()]]; return l ? max(.9, min(3.4, 1.7 * (EXPO0 / l) ** .75)) : expo; }, EXPO0 = .15;

// ---------- vistas ----------
function caminar() { maq.on = false; zoom = 1; document.body.classList.remove('maqueta', 'inicio'); $('bCaminar').ariaPressed = true; $('bMaqueta').ariaPressed = false; modo(); lz.focus({ preventScroll: true }); }
function maqueta(p) { parar(); maq.on = true; if (p != null) maq.piso = p; document.body.classList.add('maqueta'); $('bCaminar').ariaPressed = false; $('bMaqueta').ariaPressed = true; $('bPiso1').ariaPressed = !maq.piso; $('bPiso2').ariaPressed = !!maq.piso; modo(); }
function modo() { const m = maq.on; R.clippingPlanes = m ? [new T.Plane(new T.Vector3(0, -1, 0), CORTE[maq.piso])] : []; uni.capas.forEach((c, i) => c.visible = m && i === maq.piso); uni.cielo.visible = GR.calle.visible = !m && !conFotos; if (uni.fotosG) uni.fotosG.visible = !m && conFotos; uni.base.visible = m && !maq.piso; for (const e of espejos) e.visible = !m; esc.background = new T.Color(oscuro() ? '#22282b' : '#dfe5e6'); expo = m ? 1.7 : expoDe(); R.toneMappingExposure = expo; uni.marca.visible = false; sucio = 3; }
let W = 1, HH = 1; function medir() { W = innerWidth; HH = innerHeight; R.setSize(W, HH, false); sucio = 3; mapaBase(); txGuia(); }

// ---------- plano pequeño ----------
const mini = $('mini'), mc = mini.getContext('2d'), MX = [-.25, -.35, 11.25, 7.5]; let mk = 1;
function mapaBase() { const w = mini.clientWidth; if (!w) return; const q = min(devicePixelRatio, 2); mini.width = w * q; mini.height = w * q * (MX[3] - MX[1]) / (MX[2] - MX[0]); mk = mini.width / (MX[2] - MX[0]); document.body.style.setProperty('--mapa', $('mapa').getBoundingClientRect().bottom + 'px'); }   // debajo del plano va el boton de la vista de afuera
function mapa() { if (!mini.width || maq.on) return; if (mini.width < 20) mapaBase(); const c = mc, k = nivel(), st = getComputedStyle(document.body); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, mini.width, mini.height); c.setTransform(mk, 0, 0, mk, -MX[0] * mk, -MX[1] * mk); c.fillStyle = st.color; for (const [a, b, d, e] of plano.muros[k]) c.fillRect(a, b, d - a, e - b);
  if (!k) { c.strokeStyle = st.color; c.lineWidth = .25; c.beginPath(); for (const [a, b] of [[-.09, .84], [3.0, 4.28], [5.4, 5.62], [8.1, 9.9]]) { c.moveTo(a, 4.53 + .1979 * a); c.lineTo(b, 4.53 + .1979 * b); } c.stroke(); }
  c.lineWidth = .05; c.globalAlpha = .5; c.strokeStyle = st.color; c.beginPath(); for (let i = 0; i < 9; i++) { const x = EX - .25 * i; c.moveTo(x, .15); c.lineTo(x, EY); } if (!k) { for (let i = 0; i < 7; i++) { const y = EI - .25 * i; c.moveTo(EX, y); c.lineTo(9.7, y); } for (const L of [[5.17, 4.52, 5.15, 3.92, 4.955, 3.69, 4.33, 3.69, 4.43, 2.01, 4.73, 2, 4.74, 1.242], [4.75, 3.69, 4.73, 2]]) for (let i = 0; i < L.length; i += 2) c[i ? 'lineTo' : 'moveTo'](L[i], L[i + 1]); } c.stroke(); c.globalAlpha = 1;
  const ac = getComputedStyle($('bGuia')).color; if (viaje) { c.strokeStyle = ac; c.lineWidth = .09; c.setLineDash([.2, .16]); c.beginPath(); viaje.p.forEach((q, i) => (q.z > 1.7 ? 1 : 0) === k ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y)); c.stroke(); c.setLineDash([]); }
  c.fillStyle = ac; c.globalAlpha = .28; c.beginPath(); c.moveTo(yo.x, yo.y); c.arc(yo.x, yo.y, 1.5, yo.r - .55, yo.r + .55); c.fill(); c.globalAlpha = 1; c.beginPath(); c.arc(yo.x, yo.y, .24, 0, 7); c.fill(); }
mini.addEventListener('click', e => { if (TACTIL) { hoja(); return; } const b = mini.getBoundingClientRect(), x = (e.clientX - b.left) / b.width * (MX[2] - MX[0]) + MX[0], y = (e.clientY - b.top) / b.height * (MX[3] - MX[1]) + MX[1]; parar(); ir(x, y, nivel() ? UP : SA, null); });

// ---------- controles ----------
const ptr = new Map(), giro = { v: 0, t: 0 }; let toque = null, pin = 0, dedo = null, meta = null; const ray = new T.Raycaster();
function destino(h) { const p = h.point, z = alturas(p.x, p.z).find(a => abs(a - p.y) < .13); return h.face.normal.y > .6 && z !== undefined ? { x: p.x, y: p.z, z } : null; }   // solo piso y gradas: tocar una pared o el techo no te lleva a ningun lado
function apunta(e) { ray.setFromCamera(new T.Vector2(e.clientX / W * 2 - 1, 1 - e.clientY / HH * 2), cam); const pl = maq.on ? CORTE[maq.piso] : 99; return ray.intersectObjects([GR.shell0, GR.shell1, GR.furn0, GR.furn1, ...(amoblado ? [GR.mueb0, GR.mueb1] : [])], true).find(h => h.point.y < pl && h.object.material.transparent !== true); }
const agarra = (el, e) => { try { el.setPointerCapture(e.pointerId); } catch { /* el dedo ya se levanto */ } };
lz.addEventListener('pointerdown', e => { giro.v = 0; agarra(lz, e); lz.focus({ preventScroll: true }); ptr.set(e.pointerId, [e.clientX, e.clientY]); toque = ptr.size === 1 && dedo === null ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; if (ptr.size === 2) { const [a, b] = [...ptr.values()]; pin = hypot(a[0] - b[0], a[1] - b[1]); } });
lz.addEventListener('pointermove', e => { const a = ptr.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; ptr.set(e.pointerId, [e.clientX, e.clientY]); if (toque && hypot(e.clientX - toque.x, e.clientY - toque.y) > 9) toque = null; if (document.body.classList.contains('inicio')) return;
  if (ptr.size === 2) { const [p, q] = [...ptr.values()], d = hypot(p[0] - q[0], p[1] - q[1]); acercar(pin / d); pin = d; return; }
  if (maq.on) { maq.a += dx * .006; maq.e = max(.3, min(1.5, maq.e + dy * .005)); } else { const k = cam.fov / HH * PI / 180 * 1.15, kx = e.pointerType === 'mouse' ? k : max(k, (W > HH ? 165 : 135) / W * PI / 180); if (guia) parar(); if (viaje) viaje.libre = true; yo.r -= dx * kx;   // con el dedo, cruzar la pantalla da casi media vuelta
    { const t = performance.now(), d = max(4, t - giro.t); giro.v = d > 90 ? 0 : giro.v * .6 - dx * kx / d * 400; giro.t = t; } yo.p = max(-1.2, min(1.2, yo.p + dy * k)); } sucio = 3; });
const suelta = e => { ptr.delete(e.pointerId); if (e.pointerType === 'mouse' || quieto || performance.now() - giro.t > 70 || abs(giro.v) < .35) giro.v = 0; else giro.v = max(-4.5, min(4.5, giro.v)); if (!toque || e.type !== 'pointerup' || performance.now() - toque.t > 450 || document.body.classList.contains('inicio')) return; toque = null; const l = letrero(e.clientX, e.clientY); if (l) { l.va(); return; }
  const h = apunta(e); if (!h) return; const p = h.point;
  if (maq.on) { const n = cerca(p.x, p.z, maq.piso ? UP : SA); Object.assign(yo, { x: n.i * PASO, y: n.j * PASO, z: n.z, ojo: n.z, r: maq.a + PI, p: -.05 }); const v = V.find(a => a[0] === zona()); if (v) { yo.r = v[4] * PI / 180; yo.p = v[6] ?? -.07; } caminar(); return; }
  const d = destino(h); if (!d) { meta = null; return; } if (e.pointerType === 'mouse') { vaA(d); return; }
  if (viaje || guia) return; meta = { ...d, t: performance.now() }; uni.marca.position.set(d.x, d.z + .02, d.y); uni.marca.visible = true; sucio = 3; };   // con el dedo, el primer toque solo marca el punto: camina al tocar "Ir aquí"
function vaA(d) { parar(); meta = sitio = null; ir(d.x, d.y, d.z, null); if (viaje) { uni.marca.position.set(viaje.x, viaje.z + .02, viaje.y); uni.marca.visible = true; } }

// ---------- letreros: el nombre de cada cuarto flota en su puerta; en la maqueta, sobre cada ambiente ----------
const LE = $('letreros'), letras = [], q3 = new T.Vector3(); let ultimo = 0, iba = false;
const nuevo = o => { const e = document.createElement('span'); LE.append(e); letras.push(Object.assign(o, { e, ver: false, ok: false, x: 0, y: 0, tx: '' })); return o; };
for (const [x, y, k, a, b, tx] of PUERTAS) nuevo({ px: x, py: y, k, maqueta: false, de: k ? tx ? ['Pasillo', 'Escalera'] : [V[a][0], V[b][0], b === 6 ? 'Escalera' : ''] : null, nombre: () => tx ?? V[zona() === V[a][0] ? b : a][0], va() { const i = zona() === V[a][0] ? b : a; ocultaPista(); parar(); irA(i); } });
for (const [i, a, b] of [[1, 7.2, 3.7], [3, 2.2, 3.5], [4, 1.4, .8], [5, 3.35, 1.75], [6, 5.8, 1.6], [7, 2.5, 3.6], [8, 4.55, 5.2], [9, 6.6, 4.7], [10, 8.9, 3.6], [11, 3.9, .95]]) nuevo({ px: a, py: b, k: V[i][3], maqueta: true, nombre: () => V[i][0], va() { $('c' + i).onclick(); } });
const irAqui = nuevo({ aqui: true, nombre: () => 'Ir aquí', va() { ocultaPista(); vaA(meta); } });
const letrero = (x, y) => letras.filter(l => l.ver && abs(x - l.x) < l.w / 2 + 8 && abs(y - l.y) < 29).sort((a, b) => hypot(a.x - x, a.y - y) - hypot(b.x - x, b.y - y))[0] ?? (irAqui.ver && hypot(x - irAqui.x, y - irAqui.y - 46) < 44 ? irAqui : null);
function letreros(t) { const ini = document.body.classList.contains('inicio'), k = nivel(), z0 = zona(), puestos = []; if (meta && (t - meta.t > 6000 || viaje || maq.on || hypot(vel.x, vel.y) > .2)) { meta = null; if (!viaje) uni.marca.visible = false; }
  const mira = t - ultimo > 120 || iba && !viaje; iba = !!viaje; if (mira) ultimo = t; const arr = W < 821 || HH < 461 ? 118 : 90, L = [];
  for (const l of letras) { let s = false, d = 0; if (l.aqui) { s = !!meta; if (s) q3.set(meta.x, meta.z, meta.y); } else if (l.maqueta) { s = maq.on && !ini && l.k === maq.piso; if (s) q3.set(l.px, (l.k ? UP : SA) + .5, l.py); }
    else { s = !maq.on && !viaje && !guia && l.k === k && (!l.de || l.de.includes(z0)); if (s) { d = hypot(l.px - yo.x, l.py - yo.y); const z = l.k ? UP : l.py > 2.5 && l.px > 5 ? SA : -.37; if (mira) l.ok = d > .75 && d < 8.5 && ve(yo.x, yo.y, l.px + (yo.x - l.px) * .55 / d, l.py + (yo.y - l.py) * .55 / d, z + 1.3); s = l.ok; q3.set(l.px, z + 1.22, l.py); } }
    if (s) { q3.project(cam); s = q3.z < 1 && abs(q3.x) < 1.05; } if (s) { l.x = (q3.x + 1) / 2 * W; l.y = (1 - q3.y) / 2 * HH - (l.aqui ? 46 : 0); const tx = l.nombre(); if (tx !== l.tx) { l.e.textContent = l.tx = tx; l.w = l.e.offsetWidth; } l.x = max(l.w / 2 + 10, min(W - l.w / 2 - 10, l.x)); s = l.y > arr && l.y < HH - 96; }
    l.d = l.aqui ? -1 : d; if (s) L.push(l); else if (l.ver) { l.ver = false; l.e.className = ''; } }
  L.sort((a, b) => a.d - b.d); const alto = maq.on ? 34 : 44; for (const l of L) { const o = [0, alto, -alto].find(o => !puestos.some(p => abs(p.x - l.x) < (p.w + l.w) / 2 + 6 && abs(p.y - l.y - o) < alto - 1)), s = o !== undefined; if (s) { l.y += o;   // si dos se tapan, el mas lejano se corre un poco
    puestos.push(l); l.e.style.transform = `translate(${l.x.toFixed(1)}px,${l.y.toFixed(1)}px) translate(-50%,-50%)`; } if (s !== l.ver) { l.ver = s; l.e.className = s ? 'ver' : ''; } } }
let pista = false; function ocultaPista() { if (pista) { pista = false; $('pista').hidden = true; } }
function daPista() { if (!TACTIL || leePista()) return; pista = true; $('pista').hidden = false; setTimeout(ocultaPista, 9000); }
const leePista = () => { try { const v = localStorage.getItem('pista'); localStorage.setItem('pista', '1'); return v; } catch { return null; } };
lz.addEventListener('pointerup', suelta); lz.addEventListener('pointercancel', suelta); lz.addEventListener('lostpointercapture', e => ptr.delete(e.pointerId));
lz.addEventListener('pointermove', e => { if (e.pointerType === 'mouse' && !e.buttons) lz.style.cursor = letrero(e.clientX, e.clientY) ? 'pointer' : ''; });
function acercar(f) { if (maq.on) maq.d = max(.3, min(1.7, maq.d * f)); else zoom = max(.5, min(1.1, zoom * f)); sucio = 3; }
lz.addEventListener('wheel', e => { e.preventDefault(); acercar(Math.exp(e.deltaY * .0009)); }, { passive: false });
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey || $('ayuda').open || document.body.classList.contains('inicio')) return; if (/^(Key[WASD]|Arrow\w+|Shift\w+)$/.test(e.code)) { if (e.code.startsWith('Arrow')) { if (document.activeElement !== lz && document.activeElement !== document.body) return; e.preventDefault(); } teclas.add(e.code); if (!e.code.startsWith('Shift')) parar(); } });
addEventListener('keyup', e => teclas.delete(e.code));
// palanca: nace donde apoyas el pulgar y vuelve a cero apenas lo levantas
const pal = $('palanca'), aro = pal.firstElementChild, bola = aro.firstElementChild; let centro = null;
function quietaPalanca() { dedo = centro = null; jo.x = jo.y = 0; aro.style.transform = bola.style.transform = ''; pal.classList.remove('activa'); }
pal.addEventListener('pointerdown', e => { quietaPalanca(); parar(); ocultaPista(); giro.v = 0; dedo = e.pointerId; agarra(pal, e); const r = pal.getBoundingClientRect(), R0 = aro.offsetWidth / 2; centro = [e.clientX, e.clientY, R0 * .72];   // el centro es el dedo: apoyarlo nunca te mueve
  aro.style.transform = `translate(${e.clientX - r.left - aro.offsetLeft - R0}px,${e.clientY - r.top - aro.offsetTop - R0}px)`; pal.classList.add('activa'); });
pal.addEventListener('pointermove', e => { if (e.pointerId !== dedo) return; const x = (e.clientX - centro[0]) / centro[2], y = (e.clientY - centro[1]) / centro[2], l = hypot(x, y), k = l < .16 ? 0 : min(1, (l - .16) / .84) / l; jo.x = x * k; jo.y = y * k; const m = centro[2] / max(1, l); bola.style.transform = `translate(${x * m}px,${y * m}px)`; });
for (const t of ['pointerup', 'pointercancel', 'lostpointercapture']) pal.addEventListener(t, e => { if (e.pointerId === dedo) quietaPalanca(); });
// si el telefono se queda con el gesto (notificacion, cambio de app), el aviso de "dedo levantado" se pierde: se cuentan los dedos que de verdad siguen en la pantalla
const sueltaTodo = () => { quietaPalanca(); ptr.clear(); teclas.clear(); toque = null; giro.v = 0; };
for (const t of ['touchstart', 'touchend', 'touchcancel']) addEventListener(t, e => { const q = [...e.touches].map(a => a.target); if (dedo !== null && !q.some(a => pal.contains(a))) quietaPalanca(); const n = q.filter(a => a === lz).length; for (const k of ptr.keys()) { if (ptr.size <= n) break; ptr.delete(k); } }, { capture: true, passive: true });
for (const t of ['blur', 'pagehide']) addEventListener(t, sueltaTodo); document.addEventListener('visibilitychange', sueltaTodo);
for (const el of [lz, pal]) { el.addEventListener('touchstart', e => e.preventDefault(), { passive: false }); el.addEventListener('contextmenu', e => e.preventDefault()); } // sin lupa, menu ni zoom del telefono

// ---------- bucle ----------
let ant = 0, lento = 0, nomb = null, andando = false, vuelta = 0; const vel = { x: 0, y: 0 };
// si el marco de una puerta o una esquina estorba, busca el paso mas cercano hacia los lados
function esquiva(h) { const pasa = b => [.3, .55].every(d => libre(yo.x + cos(h + b) * d, yo.y + sin(h + b) * d, yo.z, .2) && suelo(yo.x + cos(h + b) * d, yo.y + sin(h + b) * d, yo.z) !== null); if (pasa(0)) return 0; for (const b of [.2, .4, .6, .8, 1]) { const i = pasa(-b), d = pasa(b); if (i || d) return i && d ? 0 : i ? -b : b; } return 0; }
function cuadro(t) {
  requestAnimationFrame(cuadro); const dt = min(.05, (t - ant) / 1000 || .016), real = t - ant; ant = t; let mov = false;
  if (maq.on) { if (document.body.classList.contains('inicio') && !quieto) { maq.a += dt * .05; sucio = 2; } }
  else {
    let f = (teclas.has('KeyW') || teclas.has('ArrowUp')) - (teclas.has('KeyS') || teclas.has('ArrowDown')) , s = teclas.has('KeyD') - teclas.has('KeyA'); const g = teclas.has('ArrowRight') - teclas.has('ArrowLeft'); if (g) { yo.r += g * dt * 1.9; mov = true; }
    // palanca: adelante y atras camina, a los lados gira; asi se maneja con un solo pulgar
    { const q = Math.sign(jo.x) * (max(0, abs(jo.x) - .2) / .8) ** 1.5 * 1.75; vuelta += (q - vuelta) * (1 - Math.exp(-dt * 12)); if (abs(vuelta) > .004) { yo.r += vuelta * dt; mov = true; } f -= jo.y * (jo.y > 0 ? .6 : 1) * (1 - .35 * abs(jo.x)); if (dedo !== null && !ptr.size && abs(jo.y) > .3) yo.p += (-.1 - yo.p) * min(1, dt * 1.1); }
    if (giro.v && !ptr.size) { yo.r += giro.v * dt; giro.v *= Math.exp(-dt * 5.5); if (abs(giro.v) < .03) giro.v = 0; mov = true; }
    if (TACTIL && zoom !== 1 && !ptr.size && (viaje || jo.y)) { zoom += (1 - zoom) * min(1, dt * 3); if (abs(zoom - 1) < .004) zoom = 1; }
    const l = max(1, hypot(f, s)), v = teclas.has('ShiftLeft') || teclas.has('ShiftRight') ? 3.2 : 1.75; f *= v / l; s *= v / l; let vx = cos(yo.r) * f - sin(yo.r) * s, vy = sin(yo.r) * f + cos(yo.r) * s; if (jo.y < -.3) { const b = esquiva(atan2(vy, vx)); if (b) { const w = hypot(vx, vy), h = atan2(vy, vx) + b; vx = cos(h) * w; vy = sin(h) * w; yo.r += Math.sign(b) * min(abs(b), 1.1) * dt * 1.6; } } const a = 1 - Math.exp(-dt * 11); vel.x += (vx - vel.x) * a; vel.y += (vy - vel.y) * a;
    if (hypot(vel.x, vel.y) > .01) { const p = { x: yo.x + vel.x * dt, y: yo.y + vel.y * dt, z: yo.z }; empuja(p, .19); const z = suelo(p.x, p.y, yo.z); if (z !== null && yo.z - z < CAIDA && libre(p.x, p.y, yo.z, .12)) { yo.x = p.x; yo.y = p.y; yo.z = z; } mov = true; }
    if (viaje?.cine) { const q = viaje, c = q.cine; c.u = min(1, c.u + dt / c.D); const e = c.u * c.u * (3 - 2 * c.u), s = q.t * e; let i = 1; while (i < q.L.length - 1 && q.L[i] < s) i++; const A = q.p[i - 1], B = q.p[i], u = q.L[i] > q.L[i - 1] ? (s - q.L[i - 1]) / (q.L[i] - q.L[i - 1]) : 1; yo.x = A.x + (B.x - A.x) * u; yo.y = A.y + (B.y - A.y) * u; const z = suelo(yo.x, yo.y, yo.z); if (z !== null && yo.z - z < CAIDA) yo.z = z; yo.r = c.r + c.dr * e; yo.p = c.p + c.dp * e; mov = true; if (c.u >= 1) { viaje = null; q.fin?.(); } }
    else if (viaje) { const q = viaje; q.v = min(q.vm, q.v + dt * 2.6, sqrt(2 * 2.2 * max(.004, q.t - q.s))); q.s = min(q.t, q.s + q.v * dt); let i = 1; while (i < q.L.length - 1 && q.L[i] < q.s) i++; const A = q.p[i - 1], B = q.p[i], u = q.L[i] > q.L[i - 1] ? (q.s - q.L[i - 1]) / (q.L[i] - q.L[i - 1]) : 1; yo.x = A.x + (B.x - A.x) * u; yo.y = A.y + (B.y - A.y) * u; const z = suelo(yo.x, yo.y, yo.z); if (z !== null && yo.z - z < CAIDA) yo.z = z;
      if (!q.libre) { let j = i; while (j < q.L.length - 1 && q.L[j] < q.s + .9) j++; const D = q.p[j], resto = q.t - q.s; let r = resto > .7 ? atan2(D.y - yo.y, D.x - yo.x) : (q.rumbo ?? yo.r); const k = 1 - Math.exp(-dt * (resto > .7 ? 3.2 : 3)); if (guia) { q.w = max(-1.5, min(1.5, (q.w || 0) + (10 * ang(r - yo.r) - 6.3 * (q.w || 0)) * dt)); yo.r += q.w * dt; } else yo.r += ang(r - yo.r) * k; const sube = resto > .7 ? max(-.35, min(.3, (D.z - yo.z) * .35)) : (q.rumbo == null ? -.04 : q.mira + .03); yo.p += (sube - .03 - yo.p) * min(1, dt * 2.5); if (q.t - q.s < .01 && (q.rumbo == null || abs(ang(q.rumbo - yo.r)) < .02)) { viaje = null; uni.marca.visible = false; q.fin?.(); } } else if (q.t - q.s < .01) { viaje = null; uni.marca.visible = false; q.fin?.(); }
      mov = true; }
    if (guia?.t && t > guia.t) { guia.t = 0; pasoGuia(); }
    const dz = yo.z - yo.ojo; if (abs(dz) > .0005) { yo.ojo += dz * (1 - Math.exp(-dt * 9)); mov = true; } }
  { const a = !maq.on && nomb?.startsWith('Baño') ? 1.3 : 1; if (abs(a - ancho) > .002) { ancho += (a - ancho) * min(1, dt * 3); mov = true; } } if (!maq.on) { const e = expoDe(); if (abs(e - expo) > .004) { expo += (e - expo) * min(1, dt * 1.8); R.toneMappingExposure = expo; mov = true; } uF.value = FUERA * 1.45 / expo; } if (mov || meta && t - meta.t > 6000) sucio = 3; if (sucio <= 0) return; sucio--;
  const as = W / HH; cam.aspect = as; { const n = maq.on ? 2 : .04; if (cam.near !== n) { cam.near = n; cam.far = maq.on ? 140 : 700; } }
  if (maq.on) { const y = maq.piso ? 3.1 : 0, ini = document.body.classList.contains('inicio'), sa = abs(sin(maq.a)), ca = abs(cos(maq.a)), tg = Math.tan(19 * PI / 180), D = maq.d * (ini ? as > 1 ? 1.55 : 1.4 : as > 1 ? 1.2 : 1.12) * (2.2 + 1.06 * max((5.2 * sa + 3.7 * ca) / (tg * as), (5.2 * ca + 3.7 * sa) * sin(maq.e) / tg)); cam.fov = 38; const cx = maq.piso ? 5.3 : 4.9, cz = maq.piso ? 3.5 : 3.0; cam.position.set(cx + cos(maq.a) * cos(maq.e) * D, y + sin(maq.e) * D, cz + sin(maq.a) * cos(maq.e) * D); cam.lookAt(cx, y, cz); if (ini) cam.setViewOffset(W, HH, 0, HH * .2, W, HH); else cam.clearViewOffset(); }
  else { cam.clearViewOffset(); cam.fov = min(100, 2 * Math.atan(Math.min(Math.tan(47 * PI / 180), max(Math.tan(33 * PI / 180), .5317 / as)) * zoom * ancho) * 180 / PI);   // bien abierto: en vertical se ven unos 52 grados a lo ancho
    cam.position.set(yo.x, yo.ojo + 1.58, yo.y); cam.lookAt(yo.x + cos(yo.r) * cos(yo.p), yo.ojo + 1.58 + sin(yo.p), yo.y + sin(yo.r) * cos(yo.p)); uni.cielo.position.copy(cam.position); uni.cieloF?.position.copy(cam.position); uCam.value.copy(cam.position); for (const e of espejos) e.visible = abs(e.position.y - cam.position.y) < 1.2 && e.userData.p.some(q => ve(yo.x, yo.y, q[0], q[1], cam.position.y)); }
  for (const m of uni.abajo) m.visible = maq.on || !nivel(); cam.updateProjectionMatrix(); R.render(esc, cam); mapa(); rotulo(); letreros(t); { const a = !!(viaje || guia); if (a !== andando) { andando = a; $('bAmbientes').textContent = a ? 'Detener' : 'Ambientes'; } }
  if (mov && real > 42 && real < 400) { if (++lento > 25 && R.getPixelRatio() > 1) { R.setPixelRatio(max(1, R.getPixelRatio() - .35)); lento = 0; medir(); R.render(esc, cam); } } else if (lento > 0) lento -= .5; }
function rotulo() { const n = maq.on ? (maq.piso ? 'Segundo piso' : 'Primer piso') : zona(); if (n === nomb) return; nomb = n; const v = V.find(a => a[0] === n), ar = v && plano.areas[v[5]]; $('nombre').textContent = n || 'Dúplex 1'; $('detalle').textContent = maq.on ? 'Toca un ambiente para entrar' : ar ? `${v[5] === n || n.startsWith('Baño') ? '' : v[5] + ', '}${ar.toLocaleString('es-PE')} m² aprox.` : 'Dúplex 1';
  for (const b of $('cuartos').children) { const on = !maq.on && b.textContent === n; b.ariaPressed = on; if (on) { const p = $('cuartos'); p.scrollTo({ left: b.offsetLeft - p.offsetLeft - p.clientWidth / 2 + b.clientWidth / 2, behavior: quieto ? 'auto' : 'smooth' }); } } }

// ---------- la vista de afuera: modelada o con fotos del lugar ----------
let conFotos = false, cambia = false;
async function afuera(si) { if (cambia || si === conFotos) return; const turno = cambia = {}, b = $(si ? 'bFotos' : 'bModelo'), tx = b.textContent; $('fuera').ariaBusy = true;
  try { await uni.fotos(si, p => { if (cambia === turno) b.textContent = `${Math.round(p * 100)} %`; }); conFotos = si; modo(); guarda(); } catch (e) { console.error(e); $('detalle').textContent = 'No se pudo cargar esa vista. Prueba otra vez.'; }
  b.textContent = tx; $('bFotos').ariaPressed = conFotos; $('bModelo').ariaPressed = !conFotos; $('fuera').ariaBusy = false; cambia = false; sucio = 3; }

// ---------- con o sin muebles ----------
let amoblado = false, ocupado = false;
function choques() { COL = [...plano.col, ...(amoblado ? plano.colM : [])].map(c => [...c, cos(c[4] * PI / 180), sin(c[4] * PI / 180)]); malla(); }
async function amoblar(si) { if (ocupado || si === amoblado) return; const b = $('bAmoblado'); ocupado = true; try { await uni.amoblar(si, p => { b.textContent = `${Math.round(p * 100)} %`; }); amoblado = si; parar(); choques(); if (!libre(yo.x, yo.y, yo.z, .19)) { const n = cerca(yo.x, yo.y, yo.z); yo.x = n.i * PASO; yo.y = n.j * PASO; yo.z = n.z; } $('bVacio').ariaPressed = !si; b.ariaPressed = si; }
  catch (e) { console.error(e); $('detalle').textContent = 'No se pudieron cargar los muebles. Prueba otra vez.'; } b.textContent = 'Amoblado'; ocupado = false; sucio = 3; }

// ---------- arranque ----------
try {
  await cargar(); choques();
  $('cuartos').append(...V.map((v, i) => { const b = document.createElement('button'); b.textContent = v[0]; b.id = 'c' + i; b.ariaPressed = false; b.onclick = () => { $('hoja').close(); parar(); if (maq.on) { sitio = i; const [, x, y, k, r, , m] = v, n = cerca(x, y, nivelDe(x, y, k)); Object.assign(yo, { x: n.i * PASO, y: n.j * PASO, z: n.z, ojo: n.z, r: r * PI / 180, p: m ?? -.07 }); caminar(); } else irA(i); }; return b; }));
  for (const k of [0, 1]) $('hLista').append(Object.assign(document.createElement('h3'), { textContent: k ? 'Segundo piso' : 'Primer piso' }), ...V.map((v, i) => { if (v[3] !== k) return ''; const b = document.createElement('button'); b.textContent = v[0]; b.ariaPressed = false; b.onclick = () => $('c' + i).onclick(); return b; }));
  $('bAnt').onclick = () => { ocultaPista(); salta(-1); }; $('bSig').onclick = () => { ocultaPista(); salta(1); }; $('bAyuda2').onclick = () => $('bAyuda').onclick();
  $('bAmbientes').onclick = () => { if (viaje || guia) parar(); else hoja(); sucio = 3; }; $('hCerrar').onclick = () => $('hoja').close(); $('bFin').onclick = () => avisaFin(false); $('hGuia').onclick = () => { $('hoja').close(); guiar(); }; for (const d of [$('hoja'), $('ayuda')]) d.addEventListener('click', e => { if (e.target === d) { const r = d.getBoundingClientRect(); if (e.clientY < r.top || e.clientY > r.bottom || e.clientX < r.left || e.clientX > r.right) d.close(); } });
  $('areas').append(...Object.entries(plano.areas).map(([n, a]) => { const l = document.createElement('li'); l.append(n, Object.assign(document.createElement('b'), { textContent: a.toLocaleString('es-PE') + ' m²' })); return l; }));
  modo(); addEventListener('resize', medir); new ResizeObserver(() => { mapaBase(); sucio = 3; }).observe($('mapa')); new MutationObserver(() => { modo(); }).observe(document.documentElement, { attributeFilter: ['data-theme'] }); medir();
  $('bCaminar').onclick = caminar; $('bMaqueta').onclick = () => maqueta(nivel()); $('bPiso1').onclick = () => maqueta(0); $('bPiso2').onclick = () => maqueta(1); $('bModelo').onclick = () => afuera(false); $('bFotos').onclick = () => afuera(true); $('bVacio').onclick = () => amoblar(false); $('bAmoblado').onclick = () => amoblar(true); $('bGuia').onclick = guiar; $('bAyuda').onclick = () => { $('ayuda').showModal(); $('ayuda').scrollTop = 0; }; $('bCerrar').onclick = () => $('ayuda').close();
  $('bEntrar').onclick = () => { caminar(); daPista(); }; $('bEntrarGuia').onclick = () => { caminar(); guiar(); };
  bar.classList.add('listo'); $('bEntrar').disabled = $('bEntrarGuia').disabled = false;
  const vuelve = q => { Object.assign(yo, q); if (!libre(yo.x, yo.y, yo.z, .15)) { const n = cerca(yo.x, yo.y, yo.z); Object.assign(yo, { x: n.i * PASO, y: n.j * PASO, z: n.z, ojo: n.z }); } caminar(); };
  const h = window.claude?.hot, e = h?.data; if (e?.yo) vuelve(e.yo); else if (recarga && antes.yo) { vuelve(antes.yo); if (antes.maq) maqueta(antes.piso); if (MUEBLES && antes.am && !cayo) amoblar(true); }
  foto = () => ({ maq: maq.on, piso: maq.piso, am: amoblado, fo: conFotos, yo: document.body.classList.contains('inicio') ? null : { x: yo.x, y: yo.y, z: yo.z, r: yo.r, p: yo.p, ojo: yo.z } });
  if (FOTOS && !cayo && (location.hash === '#fotos' || recarga && antes.fo)) afuera(true);   // el enlace terminado en #fotos abre directo esa vista
  // si el telefono le quita la tarjeta grafica a la pagina, se vuelve a abrir en el mismo sitio
  lz.addEventListener('webglcontextlost', e => { e.preventDefault(); $('pausa').hidden = false; const otra = () => { cuida(false); location.reload(); }; $('bSeguir').onclick = otra; if (document.hidden) { addEventListener('visibilitychange', () => { if (!document.hidden) otra(); }); return; } if (fallas === 2 && performance.now() < 3e4) return; fallas = min(2, fallas + 1); otra(); });   // si ni asi alcanza, espera a que toquen Continuar
 h?.snapshot?.(() => document.body.classList.contains('inicio') ? {} : { yo: { x: yo.x, y: yo.y, z: yo.z, r: yo.r, p: yo.p, ojo: yo.z } });
  requestAnimationFrame(cuadro); window.__rec = { LUZ, uF, R, expo: () => expo, amoblar, afuera, uni, maq, GR, nivelDe, cam, ruta, libre, suelo, alturas, yo, nodos, ir, V, cerca, viaje: () => viaje, info: () => R.info.render };
} catch (e) { console.error(e); bar.lastElementChild.textContent = R ? 'No se pudo cargar el modelo. Revisa tu conexión y vuelve a abrir la página.' : 'Este navegador no puede mostrar gráficos 3D. Prueba con Chrome, Safari o Edge actualizados.'; }
