# Fichajes Locos: meter los 6 brainrots nuevos en el juego

Para el colaborador y su Claude. 25-12-2026. Las reglas de trabajo y cómo es el juego están en `CONTEXTO-DEL-JUEGO.md`: léelo antes. En lo que toca a estos seis personajes, manda este archivo. Si algo no coincide con el código, manda el código: dilo.

## Masterprompt: pégale esto a tu Claude

```
Vas a continuar los personajes 3D («brainrots») de un juego de Roblox que ya funciona. Clona este repositorio y lee enteros README.md, CONTEXTO-DEL-JUEGO.md y metodo/METODO.md antes de tocar nada. Mira también las imágenes de la carpeta imagenes/.
Hay tres trabajos: meter en el juego los seis personajes hechos, mejorar los que tienen defectos y crear los 14 que faltan. Pregúntame por cuál empezamos; si me da igual, empieza por meter a Ballerina en el juego.
Antes de importar nada a Roblox, dime desde qué cuenta se va a subir y espera a que lo acuerde con Erick. montar_moldes.lua no se ha probado en Studio: léelo primero y corrígelo si falla.
Enseña cada resultado al lado de su referencia, de frente, de lado y por detrás, y di qué queda mal o sin probar. No publiques el juego.
```

## Qué hay que hacer

| Trabajo | Dónde se explica |
|---|---|
| **1. Meter los seis en el juego:** fase A, de una pieza con el balanceo que ya existe (`entero`); fase B, con esqueleto | Más abajo |
| **2. Mejorar los seis:** defectos conocidos | Más abajo y `metodo/METODO.md` |
| **3. Crear los 14 que faltan** | `metodo/METODO.md` |

Puedes hacer cualquiera de los tres. Para no repetir trabajo, dile a Erick cuál llevas.

![Referencia y modelo de los seis](imagenes/LAMINA-3D.png)

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `modelos/*.glb` | Los seis, con sus texturas dentro (color, normales, rugosidad y metal, 2048) |
| `montar_moldes.lua` | Los convierte en moldes del juego (Command Bar) |
| `modelos-alta/*.blend` | Los seis en alta resolución, con color por vértice: para retocar o rehacer la versión ligera |
| `metodo/` | Cómo se han hecho, con los scripts, y cómo hacer más |
| `molde-esqueleto/` | Esqueleto R15 de Erick para Blender, con validador y exportación FBX |
| `imagenes/OBJETIVO-lamina-erick.jpg` | Cómo tienen que verse |
| `imagenes/LAMINA-3D.png`, `CUERPOS.png` | Cómo son ahora, también de lado y por detrás |

| Archivo e id en el juego | Triángulos (cabeza + cuerpo) |
|---|---|
| `tung` | 12.962 + 3.037 |
| `ballerina` | 12.857 + 7.137 |
| `tralalero` | 12.899 + 11.051 |
| `chimpanzini` | 16.681 + 15.244 |
| `patapim` | 13.453 + 16.147 |
| `bombardiro` | 18.472 + 11.435 |

Cada modelo son dos mallas sin huesos, con los pies en 0, 2 m de alto y la cara hacia +Z (en el GLB). El corte entre las dos va por el cuello, pero no es limpio: parte de las alas de Bombardiro va en la malla de la cabeza, y en Tung puede pasar con el bate. Míralo antes de separar piezas.

**Probado:** solo en Blender. **Sin probar:** la importación en Studio, `montar_moldes.lua`, las animaciones y el rendimiento.

## Antes de empezar

- **Importar sube los modelos a Roblox.** Acuerda con Erick desde qué cuenta se hace. Lo más sencillo es que los importe él en el lugar compartido, así quedan a su nombre. Si los importas tú, comprueba en la página de cada malla e imagen que la experiencia tiene permiso para usarlas; si no, no se verán en partida.
- **No publicar el juego ni poner los modelos en la tienda de Roblox.** Lo decide Erick.
- Avisa a Erick de que vas a tocar `Futbolistas` y `ServerStorage.Brainrots` y, en la fase B, `Anima`.
- Guarda una copia local del lugar (`File > Save to File As`).

## Fase A: que salgan en el juego

Hazlo entero con **Ballerina** y sigue con los demás solo si sale bien.

1. Importa `ballerina.glb` con el importador 3D de Studio. No juntes las mallas en una.
2. Deja el modelo suelto en `Workspace` con el nombre `ballerina`. Mira que se vean las texturas y que cada `MeshPart` tenga su `SurfaceAppearance`.
3. Con la partida parada, pega `montar_moldes.lua` en la Command Bar. El molde antiguo queda en `ServerStorage.BrainrotsAntiguos`.
4. En `ReplicatedStorage.Futbolistas`, cambia **solo** la línea de ese personaje:

```lua
	ballerina = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.2, fiesta = "gira" },
	tung = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.6, fiesta = "gira" },
	tralalero = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.6, fiesta = "gira" },
	chimpanzini = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.6, fiesta = "voltereta" },
	patapim = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.2, fiesta = "gira" },
	bombardiro = { rig = "entero", a = 9, pie = 1, largo = 0.5, centro = 4, salto = 1.2, fiesta = "gira" },
```

   Son valores de partida, para ajustar a ojo. No llevan `autor` porque ese crédito es del modelo antiguo. Quítalo solo al cambiar el personaje; si vuelves al antiguo, vuelve a ponerlo.
5. Dale a Play y comprueba: mira hacia donde anda, pisa el suelo, llega a su celda, se puede robar, se ve en las miniaturas y en las pantallas, juega un partido entero, y no salen errores en la consola. Prueba también una mutación y una nova.
   - Anda de espaldas: `GIRO = 180` en `montar_moldes.lua` y repetir.
   - Sale quieto y sin gestos: el atributo `Motores` no coincide con los `Motor6D` que hay en el molde.
   - Sale el muñeco de bloques: falta el molde en `ServerStorage.Brainrots` o su nombre no es el id.
6. Quita el modelo suelto de `Workspace`, haz fotos o un vídeo y enséñaselo a Erick **antes** de seguir con los otros cinco.

**Para volver atrás:** devuelve el molde de `BrainrotsAntiguos` a `Brainrots` y recupera la línea anterior de `Futbolistas`.

## Fase B: esqueleto

Primero uno, también con Ballerina: ya tiene los brazos separados del cuerpo.

- **En Blender:** importa el GLB y ajusta las articulaciones de `molde-esqueleto/molde_base.blend` a ese cuerpo. Conserva los mismos huesos, nombres, jerarquía y ejes. Máximo 4 influencias por vértice, nada de peso en la raíz y ninguna malla de más de 20.000 triángulos. Pasa `validate()` y exporta con `export_fbx()`.
- **Ojo con las medidas:** el molde de Blender mide 1,80 m y mira a -Y; estos modelos miden 2 m.
- **En el juego no vale el `rig = "humano"` actual.** Ese mueve 15 piezas separadas con `Motor6D`; estos serán mallas con huesos (`Bone`). Hay que añadir a `Anima` un tipo nuevo, por ejemplo `huesos`: los mismos gestos y ángulos de `RIG.humano`, aplicados a los huesos como hace `RIG.tiburon`. `A.nueva` también prepara los huesos solo para `tiburon`, y `montar_moldes.lua` borra los `Bone`: hay que adaptar los dos.
- **No subas animaciones:** el juego calcula las posturas en `Anima`, en cada cliente.
- **Casos especiales:** Tung lleva el brazo doblado con el bate al hombro (bate como pieza aparte, unido a la mano); la falda y la taza de Ballerina; la cola de Tralalero; las tiras de plátano de Chimpanzini; las alas y hélices de Bombardiro.

## Qué no cambiar

- **Caras, ojos y gestos:** Erick los quiere iguales a su lámina. No los repintes, no los suavices y no reduzcas la malla de la cabeza sin enseñárselo.
- **Sin ropa de futbolista por ahora:** estos modelos no la llevan y los antiguos sí. Lo decide Erick.
- Las zapatillas de Tralalero no llevan logo. No añadir marcas.

## Defectos conocidos

- **Ballerina:** manchas granates en los muslos. Es lo primero.
- **Tralalero:** dientes más oscuros e irregulares que en la lámina.
- **Chimpanzini:** parche claro en la oreja y espalda más amarilla que el frente.
- **Tung:** mancha clara en la espalda.
- **Bombardiro:** la boca, algo más abierta y oscura.
- **Varios:** aristas en algunos hombros.

Las manchas son de la textura: se pueden arreglar pintando el color del `.glb` en Blender, sin tocar la malla. Guarda el corregido con el mismo nombre, súbelo aquí y repite el montaje. Hazlo **antes de la fase B**, para no poner el esqueleto dos veces.

## Al terminar

Entrega la nota de cambios de `CONTEXTO-DEL-JUEGO.md` (sección 1), con los ids de lo subido y desde qué cuenta.

Sube los modelos nuevos o corregidos a este repositorio. Para poder hacerlo directamente, pide a Erick que te añada como colaborador; si no, con un fork y un pull request.

## Uso

Repositorio público para trabajar en Fichajes Locos. No lleva licencia abierta: los modelos no son de uso libre fuera del juego sin permiso de Erick.
