# Recorrido 3D, dúplex 1 (frente izquierda)

`web/` es la página publicada. `build/` la genera, con Blender como módulo de Python (`pip install bpy==5.3.1 numpy pillow`, Python 3.13).

| Paso | Comando (desde `build/`) |
|---|---|
| Texturas | `python textures.py hardwood2_diffuse.jpg ../web/tex` (foto de madera: ejemplos de three.js r170) |
| Escena | `python armar.py` |
| Prueba de huecos | `python huecos.py` (debe dar casi 0) |
| Mapas UV | `python hornear.py uv` |
| Exportar | `python exportar.py` (al final corre `pesos.py`) |
| Luz | `bash todo.sh python` (unos 50 min) y luego `python pesos.py` |

- `casco.py`: muros, vanos y niveles, en metros. Todo corregido con las fotos, menos el Dormitorio 3 (solo plano).
- `piso1.py`: todo lo fijo del primer piso (plataforma, escalera, cocina, patio, baño, ventanas, cortinas, puerta).
- `piso2.py`: todo lo fijo del segundo piso (pasadizo, baños, dormitorios, closets, ventanas, rejas, cortinas, puertas).
- `muebles.py`: los muebles de ejemplo (grupos `mueb0`, `mueb1`).
- `barrio.py`: lo que se ve por las ventanas.
- `materiales.json`: colores y acabados, compartidos por Blender y la página.

Hay dos juegos de luz: vacío (`shell0`, `shell1`, `furn0`, `furn1`) y amoblado (`shell0m`, `shell1m`, `mueb0`, `mueb1`). La página baja los muebles (`modelo_m.json`) solo cuando alguien toca Amoblado.

Si cambia la geometría hay que repetir UV y luz. Si solo cambia un color, basta con exportar.

Medidas tomadas de las fotos que no coinciden con el plano: la ventana de la sala está cerca de 1 m más al oeste y es más ancha, la puerta de entrada está unos 50 cm más cerca de la escalera, la viga y la columna están unos 20 cm más cerca de la calle, y el techo tiene cerca de 2.87 m en la cocina y 3.24 m en la sala. En el segundo piso: el Dormitorio 1 es 10 cm más largo hacia la calle, sus ventanas laterales miden 70 cm de ancho, el pasadizo es unos 4 cm más angosto y el Dormitorio 2 es entre 14 y 17 cm más angosto (la pared del pasadizo entra 4 cm después de la columna) y 25 cm más corto.

Supuestos por confirmar: el Dormitorio 3 sigue el plano (sin fotos todavía), losa de 20 cm, orientación del sol.

Este repositorio guarda solo lo que se escribe a mano. `web/modelo.json`, `web/modelo_m.json`, `web/plano.json`, `web/tex/` y `web/luz/` no están: se generan con los pasos de arriba, y sin ellos la página no abre.

La geometría va en `web/modelo.json` y `web/modelo_m.json` (base64) y no en `.bin`, porque los `.bin` no se entregan a quien entra por enlace público.
