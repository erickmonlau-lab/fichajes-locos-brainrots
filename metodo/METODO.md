# Cómo se han hecho los seis y cómo hacer más

## Idea

1. Una **imagen** del personaje, de cuerpo entero, con luz suave y fondo liso.
2. Un generador de imagen a 3D ([TRELLIS.2](https://github.com/microsoft/TRELLIS.2)) saca la forma.
3. Los **píxeles de la imagen se proyectan** sobre el modelo. Por eso los ojos y los gestos son los del dibujo y no una interpretación. Es lo que más importa.

Antes se probó a esculpirlos por código en Blender, siete versiones. Las caras no llegaban al nivel: no volver a ese camino.

## Qué hace falta

Blender 5.3, Git Bash, Python con `numpy scipy pillow opencv-python` y una tarjeta NVIDIA. Medido en una RTX 5070 de 12 GB: pico de 3,3 GB de memoria y entre 30 y 90 s por modelo.

Para el generador: descargar la [adaptación para Windows](https://github.com/IgorAherne/TRELLIS.2-stableprojectorz) (v24, unos 27 GB instalada), copiar en su carpeta los dos archivos de `instalar/` y ejecutar `instalar_sin_nvidia.ps1`. Ese instalador deja fuera a propósito **`nvdiffrast`, `nvdiffrec` y `RMBG-2.0`, que no permiten uso comercial. No instalarlos.**

Sin tarjeta NVIDIA se puede usar otro generador de imagen a 3D, si su licencia permite uso comercial, y seguir desde el paso 3 con su malla.

## Pasos (Git Bash, dentro de `metodo/trellis`)

```bash
export TRELLIS_DIR='C:\ruta\a\trellis2'
export PYTHONNOUSERSITE=1
export PY="/c/ruta/a/trellis2/code/venv/Scripts/python.exe"
```

| Paso | Orden | Qué da |
|---|---|---|
| 1. Recorte | `python recortar.py <id>` (o recortarlo a mano) | `<id>.png`, fondo transparente |
| 2. Forma | `"$PY" generar.py <id> 1,2,3,5,8` (añadir `1536_cascade` para más detalle) | `<id>-<semilla>.npz` |
| 3. Verla | `bash hoja.sh <id> <semilla>` | `<id>-hoja.png` y el `.blend` |
| 4. Cámara | `python camara.py <id>` | `<id>-cam.json`: desde dónde está vista la imagen |
| 5. Modelo final | `bash todo3d.sh <id>` | `<id>.glb` y `<id>-final.png` al lado de la referencia |

Los pasos 4 y 5 trabajan con la semilla 42: copiar la elegida como `<id>-42.npz` y repetir el 3 con 42.

**Rehacer uno de los seis:** sus recortes y cámaras ya están aquí y no hace falta el generador. Primero se abre el modelo en alta y luego se lanza el paso 5 (sin `TRELLIS_DIR`; `PY` puede ser cualquier Python con los paquetes de arriba):

```bash
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --python abre_alta.py -- tung tung
bash todo3d.sh tung
```

El primer nombre es el id corto (`tung`, `bal`, `tral`, `chi`, `pat`, `bom`) y el segundo el del archivo (`tung`, `ballerina`, `tralalero`, `chimpanzini`, `patapim`, `bombardiro`). El `.glb` final se copia a `modelos/` con el nombre largo.

**Un personaje nuevo:** hay que añadir su id en las tablas de `recortar.py` (dónde está en la lámina), `ligero.py` (`TRI`, triángulos; `CU`, altura del corte del cuello), `proyecta.py` (`OJ`, zona de los ojos), `monta.py`, `todo3d.sh`, `lamina.py` y `caras.py`. Leer cada script antes de lanzarlo.

## Lo aprendido

- **La imagen decide el resultado.** De pie, piernas separadas, **brazos en A sin tocar el cuerpo**, manos vacías y sin sombra en el suelo. Tung tiene el bate al hombro y eso complica el esqueleto. La sombra bajo los pies se convierte en una losa.
- **Probar varias semillas** y elegir por la cara. En Tralalero hicieron falta más de diez; en Ballerina, cinco.
- Las motas oscuras vienen de una capa interior doble: `generar.py` ya rehace la malla en una sola piel.
- Los ojos con brillo o relieve pierden la mirada: `proyecta.py` los aplana.
- Lo que la imagen no enseña (espalda, interior de los muslos) se rellena, y ahí salen las manchas. Mirar siempre de lado y por detrás.
- Ningún trozo por encima de 20.000 triángulos.

## Los 14 que faltan

`lirili`, `vacca`, `assassino`, `trippi`, `boneca`, `frigo`, `timcheese`, `burbaloni`, `svinina`, `cocofanto`, `orangutini`, `blueberrinni`, `gorillo`, `glorbo`.

- **Cuerpo humano:** dos piernas, dos brazos y de pie, aunque el original sea un animal u objeto suelto. Tung es la base.
- **Tienen que reconocerse** como la imagen original del brainrot. No inventar rasgos.
- **Mismo estilo que `imagenes/OBJETIVO-lamina-erick.jpg`:** rasgos animados y expresivos; madera, piel y tela mates, nada de plástico ni muñeco.
- Los originales de Boneca, Assassino, Frigo, Lirilì y Trippi están en [Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Italian_brainrot). Los demás, por buscar. Mirar también el modelo que ya hay en el juego (`ServerStorage.Brainrots`).
- La placa del Assassino original lleva un símbolo de Naruto: poner otro. Sin marcas ni insignias militares reales.
- **Primero la imagen:** enseñar la lámina a Erick y generar el 3D cuando le guste.
