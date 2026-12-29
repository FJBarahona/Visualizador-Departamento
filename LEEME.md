# Recorrido 3D, dúplex 1 (frente izquierda)

`web/` es la página publicada (https://recorrido-duplex.vercel.app). `build/` la genera, con Blender como módulo de Python (`pip install bpy==5.3.1 numpy pillow`, Python 3.13).

| Paso | Comando (desde `build/`) |
|---|---|
| Texturas | `python textures.py hardwood2_diffuse.jpg ../web/tex` (foto de madera: ejemplos de three.js r170) |
| Escena | `python armar.py` |
| Prueba de huecos | `python huecos.py` (debe dar casi 0) |
| Mapas UV | `python hornear.py uv` |
| Exportar | `python exportar.py` (al final corre `ligero.py` y `pesos.py`) |
| Luz | `bash todo.sh python` (cerca de dos horas) y luego `python ligero.py` y `python pesos.py` |

- `casco.py`: muros, vanos y niveles, en metros. Todo corregido con las fotos.
- `piso1.py`: todo lo fijo del primer piso (plataforma, escalera, cocina, patio, baño, ventanas, cortinas, puerta).
- `piso2.py`: todo lo fijo del segundo piso (pasadizo, baños, dormitorios, closets, ventanas, rejas, cortinas, puertas).
- `muebles.py`: los muebles de ejemplo (grupos `mueb0`, `mueb1`).
- `barrio.py`: lo que se ve por las ventanas, armado a mano y medido sobre 12 fotos de diciembre de 2026: la calle con su reja, el terreno, la ciudad, los cerros, el costado oeste y el cielo con nubes. `parque.py`: el parque de los dinosaurios, la avenida y el pabellón. `piezas.py`: las piezas sueltas (casas, árboles, reja, tubos, cables). No lleva vehículos, a pedido.
  La vereda, la pista, las rejas del parque, los postes, los cables, los juegos y los dinosaurios cercanos son 3D de verdad (grupo `calle`). Lo lejano (`barrio`, `fino`) se hornea en dos panoramas (`vista`, `oeste`) con su distancia (`vista_d`, `oeste_d`), para que se mueva bien al caminar; las piezas delgadas (`fino`: rejas lejanas, barandas, hojas) no cuentan para la distancia; en su lugar cada copa tiene un volumen liso invisible (`bulto`), así el árbol se mueve entero.
- `fotos/`: la segunda vista de afuera, hecha con las fotos (abajo se explica).
- `materiales.json`: colores y acabados, compartidos por Blender y la página.

## Las dos vistas de afuera

La página usa solo la calle en 3D. Hay otra, armada con fotos reales, que está lista pero oculta porque se veía rara: para mostrar el botón que cambia entre las dos, poner `FOTOS = true` al inicio de `web/app.js`. `subir.py` no la sube mientras esté oculta.

La de fotos une 12 fotos en dos panoramas, uno de la calle (`foto_f`) y otro del costado (`foto_o`), puestos sobre una malla con la distancia real de cada cosa, para que se muevan bien al caminar. Lo que está parado delante (rejas, baranda, poste, faroles, juegos, dinosaurios) va recortado aparte en `foto_c`; los tres cables son 3D. Se borraron los carros, las personas, las placas y un anuncio con teléfono, y se rellenó lo que quedaba detrás. Las fotos y lo que sale de ellas no están en este repositorio.

Orden, desde `build/fotos/`, con la variable `TRABAJO` apuntando a la carpeta de trabajo (fotos derechas, poses de cámara y modelos LaMa y SAM): `junta2.py`, `poste.py`, `poste2.py`, `capa1.py`, `capa1b.py`, `capa2m.py`, `capa3m.py`, `capa3.py`, `capa4.py`, `capa5.py`, `capa6.py`, `borde.py`, `capa7.py`, `capa8.py`, `capa9.py`, `borde.py cielo` y `arma.py`. Al final, `python ../pesos.py`. Ojo: `exportar.py` vuelve a escribir `plano.json`, así que después hay que repetir `arma.py` y `pesos.py`.

En celular solo se queda en memoria la vista que se está usando; la de fotos se baja recién al tocar el botón (unos 3 MB).

La vista amoblada está lista pero oculta: para mostrarla, poner `MUEBLES = true` al inicio de `web/app.js`.

## Colores y luz

Los colores de `materiales.json` se ajustaron comparando cada foto con el recorrido desde la misma cámara (cuánto más clara u oscura es cada cosa que la pared). `cb` es el color con que ese material rebota la luz al hornear, un poco más apagado que el que se ve.

La luz es de día, con las lámparas casi apagadas, como en las fotos, y con el sol de tarde entrando por el costado al Dormitorio 1. `GAN` en `limpiar.py` la sube antes de pasarla a 8 bits.

Hay dos juegos de luz: vacío (`shell0`, `shell1`, `furn0`, `furn1`) y amoblado (`shell0m`, `shell1m`, `mueb0`, `mueb1`). La página baja los muebles (`modelo_m.json`) solo cuando alguien toca Amoblado.

En celular la página usa las texturas reducidas de `web/movil/` (las crea `ligero.py`), abre las imágenes de una en una y recuerda dónde estabas: si el teléfono la cierra por memoria, vuelve al mismo cuarto con menos calidad. Cada puerta tiene un letrero que se toca para ir a ese cuarto; con el círculo se avanza y se gira usando un solo pulgar.

`hornear.py repaso` recalcula con muchas más muestras los roperos y los rincones oscuros, donde el ruido dejaba manchas. `todo.sh` ya lo incluye. Con `bash todo.sh python dentro` se hornea solo el departamento vacío, si lo de afuera no cambió.

Para subir la página a Vercel: `VERCEL_TOKEN=... python build/subir.py <proyecto> <dirección>`. Sin clave: `python build/subir.py zip recorrido.zip` y soltar el archivo en vercel.com/drop.

Para cambiar solo lo de afuera, sin tocar la luz del departamento: `hornear.py barrio`, `hornear.py bake calle 2560 48`, `hornear.py vista 32`, `hornear.py oeste 32`, `hornear.py fondo 32`, `limpiar.py calle fondo vista oeste` y `exportar.py`.

Si cambia la geometría hay que repetir UV y luz. Si solo cambia un color, basta con exportar.

Medidas tomadas de las fotos que no coinciden con el plano: la ventana de la sala está cerca de 1 m más al oeste y es más ancha, la puerta de entrada está unos 50 cm más cerca de la escalera, la viga y la columna están unos 20 cm más cerca de la calle, y el techo tiene cerca de 2.87 m en la cocina y 3.24 m en la sala. En el segundo piso: el Dormitorio 1 es 10 cm más largo hacia la calle, sus ventanas laterales miden 70 cm de ancho, el pasadizo es unos 4 cm más angosto y el Dormitorio 2 es entre 14 y 17 cm más angosto (la pared del pasadizo entra 4 cm después de la columna) y 25 cm más corto.

El Dormitorio 3 también salió distinto al plano: el clóset va en el lado este, pegado a la ventana, y hay dos vigas y un pilar que el plano no muestra.

Supuestos por confirmar: losa de 20 cm, orientación del sol.

Este repositorio guarda solo lo que se escribe a mano. `web/modelo.json`, `web/modelo_m.json`, `web/plano.json`, `web/tex/` y `web/luz/` no están: se generan con los pasos de arriba, y sin ellos la página no abre.

La geometría va en `web/modelo.json` y `web/modelo_m.json` (base64) y no en `.bin`, porque los `.bin` no se entregan a quien entra por enlace público.

## Recorrido guiado

Mientras dura, la clase `guiado` del body (`body.guiado` en `web/estilo.css`) (ver `txGuia()` en `web/app.js`) deja en pantalla solo el nombre del ambiente y el botón Detener. Al detenerlo vuelven los demás controles.

Las paradas están en `GUION` (`web/app.js`): por ambiente, el punto donde se para y hacia dónde mira, en orden. Dentro de cada cuarto la cámara se mueve y gira a la vez, pasa por todas las ventanas y termina frente al ropero. Al acabar, `avisaFin()` muestra el aviso de que ya se puede caminar libre, que se va solo cuando la persona empieza a moverse.
