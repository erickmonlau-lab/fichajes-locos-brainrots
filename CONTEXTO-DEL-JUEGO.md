# Fichajes Locos (Roblox): contexto del juego

Estado a 23-12-2026. Vas a ayudar en un juego de Roblox que ya funciona. Es de Erick, que lo desarrolla con su propio Claude; tú trabajas con un colaborador suyo. Este documento es todo el contexto que necesitas. Si algo no coincide con el código, manda el código: dilo.

## 1. Antes de tocar nada: cómo no pisarnos

Hay dos Claude trabajando en el mismo juego. Reglas:

1. **Se trabaja en el lugar compartido** «Fichajes locos (pruebas)», desde Roblox Studio (Team Create). No está publicado y **no se publica**: eso lo decide Erick.
2. **Acuerda con Erick qué scripts llevas tú** antes de empezar. Dos personas en el mismo script es la forma segura de perder trabajo.
3. **Cambia solo lo necesario dentro de cada script.** No lo borres para crearlo de nuevo, no le cambies el nombre ni lo muevas, no lo reformatees entero. El Claude de Erick compara script a script, y así se ve qué es tuyo.
4. **Lee la versión actual del script justo antes de editarlo**, no la que tengas en el chat: puede haber cambiado.
5. **Lo que hagas fuera de los scripts no se detecta solo** (piezas, luces, textos, modelos). Apúntalo siempre en la nota de cambios.
6. **No muevas cosas a mano en `Workspace.VistaPrevia`:** es una vista previa que se borra al arrancar. El mapa lo construye el código (`Arena`, `Casa`, `Estadio`, `Parque`…); se cambia ahí.
7. **Prueba con Play antes de darlo por bueno**, y para la partida al acabar: los cambios hechos con la partida en marcha se pierden.
8. **Pregunta a Erick antes de:** publicar, activar compras, cambiar ajustes de la experiencia, meter modelos de la tienda, borrar algo que no hayas hecho tú o cambiar una decisión cerrada (sección 3).

**Al terminar, entrega esta nota** para que se la pase a Erick:

```
CAMBIOS (fecha)
Scripts tocados: nombre — qué cambia y por qué
Scripts nuevos: nombre, clase (Script, LocalScript o ModuleScript) y dónde está
Textos nuevos: inglés -> español
Fuera de los scripts: qué y dónde
Probado: qué has comprobado en Play
Sin probar o con dudas: …
```

## 2. Qué es el juego

Del género de «Roba un Brainrot»: compras personajes en una pasarela, generan dinero en tu celda y otros te los pueden robar. Copiamos **mecánicas**; nombre, personajes, arte e interfaz son nuestros. En los textos se dice «base» y «signing» en inglés, «celda» y «fichaje» en español.

## 3. Lo que le gusta a Erick y lo que está decidido

### Gustos confirmados
- Nada cuadrado ni plano: formas curvas, **profundidad**, detalle, gente que no para de saltar.
- Texturas e iluminación por encima de todo («que parezca un juego distinto de Roblox»; citó EA FC 25 y Rematch).
- Estadio grande **abierto, que se vea el cielo**. Referencia del cuenco y del panel: Bernabéu, «pero la mitad».
- **Mapa ordenado, amplio y con respiro:** nada que tape lo de detrás ni que estorbe al andar; cada zona separada y reconocible de lejos.
- **Habilidades y goles muy visuales**, y fondos impresionantes tipo Rocket League dentro del partido.
- Luz de Red Dead Redemption 2 de noche y cielo de shaders de Minecraft: atardecer dorado, estrellas y aurora.
- Casas supermodernas, como un palco VIP.
- Interfaz estilo Duolingo.
- **Rechazado:** toboganes y bolas de turbo en el césped, pórtico de carteles, arcos y farolas en la avenida, placas con haz de luz, campo de partido pequeño con muñecos gigantes, estadio cuadrado, estadio con techo, visera a distintas alturas, personajes mutantes.

### Personajes
- Son los brainrots que todo el mundo conoce, con su textura, vestidos de futbolistas y animados. Rechazó cuatro estilos propios: «muy infantiles», «parece que van flotando», «parecen de plástico», «parecen muñecos».
- **Sin pelo de punta** en los fichajes: solo lo lleva el jugador en Modo nova.
- Cualquier personaje nuevo, enseñarlo antes en foto o vídeo dentro de Roblox.

### Decisiones cerradas
- **En las camisetas, escudo, siglas, marca y patrocinador siempre inventados.** Los colores, sin calcar los de un club real (las equipaciones actuales ya cumplen); los nombres de club parecidos a los reales, tampoco.
- **Nada de futbolistas ni personas reales** reconocibles: ni cara, ni nombre retocado, ni motes, ni escudos.
- **Ni nombres ni diseños de otras franquicias** (Spider-Man, Dragon Ball…). Los poderes son versiones propias.
- **Sin apuestas:** Roblox prohíbe el juego simulado. Los retos son gratis y el premio lo pone el estadio.
- **Los muebles no chocan**, para que nadie monte un laberinto contra los robos.

## 4. Qué hay hecho

### Mapa
- Para 8 jugadores: dos filas de cuatro celdas enfrentadas y pasarela central. `A.FILA = 130`, `A.SEPARACION = 106` y `A.CENTRO_CELDAS = 6` (contorno: `A.Z = 200`) en `Arena`; `LARGO = 340` en `Servidor`. +Z es el lado naranja y -Z el azul. La pasarela entra y sale por dos porterías.
- **Estadio grande** (`A.construir` en `Arena`): cuenco ovalado sin techo, dos anillos de grada, palcos, vallas LED con anuncios inventados, focos y **panel 360** colgado de mástiles. Todo a la misma altura a propósito: al variarla por tramos quedaban piezas sin casar.
- **Panel 360:** qué se lee está en `Panel360` (`MENSAJES`, una línea por mensaje); lo mueve `Panel`. Ahora muestra el nombre del juego, el próximo torneo, el premio y el club líder; con un gol, «GOOOL».
- **Regla de Erick para el mapa: orden, amplitud y respiro.** Nada en medio de la pasarela ni del césped: quitó el estadio pequeño, los arcos, farolas, setos, carteles, guirnaldas y las placas con haz de luz. No volver a ponerlos.
- **Zonas:** al oeste (x = -222), el **premio** solo, sobre un pedestal alto que asoma por encima del túnel. Al este, pasada la portería, la **plaza de partidos** (centro 284, 0; `Estadio`): placa **JUGAR PARTIDO** (`K.PLACAS`) y placa **TORNEO** (`K.TORNEO`), se entra con pisarlas; panel bajo detrás de cada una y marcador del torneo al fondo. El **photocall** (284, -118) queda apartado a un lado; Erick dijo «ya veremos», falta decidirlo. La portería de salida no lleva túnel y debe quedar despejada; los fichajes no comprados bajan por una trampilla. Si se mueve algo, retocar la lista de suelos sin hierba de `Servidor`.
- **Parques** (`Parque`), entre celda y celda: penaltis (se apunta con el cuerpo; el portero se mueve), columpios con cama elástica, carrusel y balancín, y fuerza de chut con vallas y tentetiesos. No dan dinero, a propósito.
- **Photocall** (`Fotos` y `Album`): posas con tus tres mejores fichajes, la foto se puede guardar en la galería de Roblox y queda en el álbum (botón 📸, máximo 12). El álbum se vuelve a montar en 3D, no guarda la imagen.
- **Pantallas gigantes** (geometría en `Arena`, contenido en `Pantallas`), en las cuatro esquinas sobre el anillo 360: marco hondo en cuatro capas, alas de luz, altavoces y cañones de luz de noche. Rotan clasificación, fichaje estrella, premio, cámara del fan, marca y torneo en directo. En estrella y premio **sale de la pantalla el muñeco real** (`sacar`). Los visores 3D solo se dibujan si el SurfaceGui está en PlayerGui.
- **Cielo animado** (`Aire`): dos **dirigibles** ovalados con pantalla en cada costado, que dan la vuelta muy despacio (es lo que él llama «globos»); tres globos lejanos; y un vuelo cada 70 s, por turnos: avioneta con pancarta (`MENSAJES`) o siete reactores que **escriben con humo** (`FRASES`, en el idioma y con la hora de cada jugador; letras en `LETRAS`, sin Q, W ni X).
- **Mercadillo** (`Mercadillo`): repartido por el césped, a media distancia entre la pasarela y las celdas y en los huecos (`Z.SITIOS`), para que no estorbe; siete puestos con vendedor, dos poderes cada uno. El botón PODERES sigue vendiendo todo.
- **Público** (`Publico`): solo existe en cada cliente. Salta, hace la ola cada 14 s y se vuelve loco con los goles. En móvil hay menos gente.
- **Paisaje:** colinas, sierra, árboles, casas e iglesia alrededor.

### Cancha del cielo (partidos jugables)
- **Idea de Erick (dibujo del 22-12):** un campo curvo boca abajo sobre el estadio, con la gravedad al revés; se ve jugar desde el césped a través de cristal y se ve el cielo. Referencia de mecánicas: **Illegal Soccer** («fútbol prohibido»); de fondos, **Rocket League**. Pidió campo mucho más grande que los jugadores, porterías grandes y con fondo, y habilidades muy visuales.
- `Cancha`: medidas y geometría. Todo se coloca con `K.cf(u, v, h, ru, rv)`. 300 x 180, porterías de 48 x 19, `K.CENTRO` en (85, 218, 0), `K.ESCALA` 1.3 y placas para subir en `K.PLACAS`.
- `Duelo` (servidor): el partido. Cuatro por equipo con portero; cada persona lleva a su mejor fichaje y la máquina al resto. 90 s y gol de oro. Balón, choques, trampas y objetos los decide el servidor; la posición propia la manda el cliente y se limita por velocidad. Una sola cancha: los partidos hacen cola. Solo se juega si hay una persona; entre clubes de la casa se sortea (`jugar` en `Estadio`).
- `CanchaCliente`: dibujo, cámara invertida, controles, efectos (`FX`) y **VER EL PARTIDO** (cámara de retransmisión). `Escenario`: ciudad de neón, gradas, arcos, láseres y videomarcadores; solo existe para quien juega o mira (atributo local `Arriba`).
- **Controles:** clic tirar (mantener), clic derecho pasar, F vaselina, E entrada, ESPACIO + dirección regate (autopase, dos croquetas y ruleta), ESPACIO saltar (en el aire, volea y chilena), Q toque, R pedir, 1 objeto, G supertiro con la barra llena, SHIFT correr. Aguante de cuatro barras (`COSTE`).
- **Objetos de la caja «?»:** bebida, aceite, rayo de hielo, guante cohete, imán, escudo y mina.
- **Se entra** por las placas de la plaza, el botón JUGAR (busca rival 8 s; si no hay, club de la casa), RETAR o el torneo. Mientras se juega, el avatar queda anclado y la celda se cierra.
- Al cambiar escala hay que tocar a la vez `Cancha`, `Duelo` y `CanchaCliente` (velocidades y alcances están en números).

### Cielo e iluminación
- `Cielo`: día de 12 minutos, igual para todos. Tabla `HORAS` (cómo es la luz a cada hora) y `RELOJ` (a qué ritmo pasa). Atardecer dorado, noche con farolas cálidas, charcos, hojas, estrellas y aurora.
- **Luna:** dibujada en `Cielo` (la de Roblox le parecía un PNG): pequeña, con mares, borde en sombra y halo.
- De noche y en los partidos, `alumbrar` (`Cliente`) pone una luz suave delante de cada personaje, del lado de quien mira: sin ella salían negros. Saturación mínima 0,15.
- Las luces se encienden de noche **por el nombre de la pieza**: `Bombilla`, `FocoLED`, `Ventana`, `LuzTorre`, `LuzVieja`.
- **Ajustes puestos a mano dentro del .rbxlx**, porque los scripts no pueden: `Technology=5`, `LightingStyle=0`, `PrioritizeLightingQuality=true`, `ExtendLightRangeTo120=1`. Antes estaba en el modo más básico. **No tocarlos.**

### Celdas (`Casa`)
- Palco VIP de 40 x 52: cristal, moqueta, lamas de madera, luz cálida, barra, tele, balcón con butacas y azotea.
- **Un piso por renacimiento, hasta 4**, con escalera de cristal detrás. Cada piso alto añade 4 huecos: 8, 12, 16 y 20 fichajes. Lo comprado sube andando por la escalera.
- `Casa.sitio(h)` da el sitio de cada hueco, `Casa.escalera(k)` el camino, `Casa.levantar` construye los pisos dentro de `Techo`, en carpetas `P2`, `T2`… y `Azotea`, para ocultar al decorar solo lo que tapa.
- **Cada piso alto sale vacío** y se decora por separado (botones PISO 1 a 4): muebles, pared y suelo propios, hasta 30 objetos por piso.
- **Ascensor** a partir de 3 pisos, con parada en la azotea. El servidor guarda a dónde va en atributos y cada cliente lo mueve (`Vida`).
- **Barrotes rojos con cuenta atrás:** empieza cerrada 45 s. Al abrirse hay que esperar 10 s y pisar el **botón plano del candado** (rojo abierto, verde cerrado) para volver a cerrarla. Se probó un balón en relieve y Erick lo quitó. **El dueño entra y sale siempre**; los intrusos salen expulsados, también de los pisos altos.
- **Amigos:** señal pequeña con una mano, en la pared del fondo entre el tablón y el ascensor (como en Brainrot; a la entrada y grande no le gustó), roja o verde. En verde pasan con la celda cerrada, pero no pueden robar.
- **Decorar, estilo Los Sims:** cámara cenital, 15 muebles, 7 paredes y 6 suelos. **Se usan con la tecla C** (`Usos`): sentarse, acostarse, jacuzzi, tele con 3 canales, nevera, futbolín, altavoz, lámpara, vitrina y estatua. Va en C y no en E para que nadie tape el botón de robar con una silla. Estrellas en el rótulo según su valor.

### Juego
- **Comprar:** lo comprado va andando a la celda (16 de velocidad). Otro jugador puede golpearlo (E, uno cada 4 s): vuelve a la pasarela y se devuelve el dinero.
- **Robar:** mantener E dentro de la celda y llegar a la tuya. El dueño lo recupera tocando al ladrón. El servidor comprueba distancias; teletransportarse hace perder el fichaje.
- **Puño muelle:** gratis y para todos, solo dentro de la celda propia. Sobre el intruso sale un botón (E) que solo ve el dueño: suelta lo robado y sale volando a la calle atravesando paredes, desde cualquier piso. Cada 2 s. `echar` en `Servidor`, `E.puno` en `Efectos`.
- **Renacer:** cuesta 5000 x (n+1)² y dos personajes concretos. Da +50 % de ingresos, +5 s de cierre (máximo 75 s), color nuevo y un piso. Se pierden dinero y fichajes; se conservan decoración y poderes.
- **Mutaciones:** GOLD (8 %, renta x2), DIAMOND (2,5 %, x4), RAINBOW (0,6 %, x10) y siete **novas** con aura y rayos: dorada, verde, roja, azul, rosa, plateada y negra (del 0,3 % al 0,02 %, renta de x20 a x100). **Sin pelo de punta en los fichajes** (pedido el 23-12): ese pelo es solo del jugador en Modo nova. El tinte es suave (0,74 y 0,86) para no tapar la textura. Se guardan como `robot:oro`.
- **Economía:** inicio 150 €, mínimo 1 €/s, vender a mitad de precio.
- **Torneo:** cada media hora de reloj, a la vez en todos los servidores, con 60 s de inscripción pisando la placa TORNEO de la plaza. Los partidos con alguna persona se juegan de verdad en la cancha del cielo, de uno en uno; los demás se sortean. Al apuntarse se elige estrella (+15 % de fuerza). El premio, un fichaje rarísimo, posa en gigante detrás de la portería de entrada y se lo lleva quien gana. Código en `Estadio` (`CICLO`, `nuevoPremio`, `darPremio`).
- **Retos 1 contra 1** desde RETAR: también se juegan en la cancha del cielo.
- **Fuerza:** los 5 mejores más química: 10 % por cada puesto distinto a partir del primero y 10 % por no repetir teniendo 3 o más.
- **Guardado:** escrito con DataStore, nunca probado porque exige publicar.

### Superpoderes (14; se compran con dinero y no se pierden al renacer)
| Tecla | Poder | Precio | Renac. | Qué hace |
|---|---|---|---|---|
| 1 | Botas turbo | 800 | 0 | Corre más 5 s |
| 2 | Muelles | 1.200 | 0 | Supersalto 6 s |
| 3 | Entrada dura | 2.500 | 0 | Derriba al más cercano |
| 4 | Plátano | 4.000 | 0 | Trampa |
| H | Balonazo | 6.000 | 0 | Tumba y devuelve fichajes ajenos que van andando |
| V | Bomba de humo | 7.500 | 0 | Nube 8 s; vale robando |
| B | Telaraña | 9.000 | 0 | Mantener para balancearse, soltar para volar; a un rival lo atrapa (cada 7 s) |
| 5 | Capa invisible | 12.000 | 1 | 6 s, hasta que robes |
| T | Onda de hielo | 18.000 | 1 | Congela 3 s alrededor |
| 6 | Candado a distancia | 22.000 | 2 | Cierra tu celda |
| G | Modo gigante | 35.000 | 2 | 9 s aplastando |
| Y | Tanque | 50.000 | 2 | 14 s; Y o clic dispara |
| Z | Modo nova | 75.000 | 3 | Pelo rubio, 14 s de vuelo; clic lanza ráfagas |
| X | Rayo nova | 120.000 | 4 | Rayo enorme; deja chamuscado |

- Durante un partido estas teclas no valen: mandan las de la cancha del cielo.
- **Rueda estilo GTA:** mantener **Q**, apuntar y soltar; **R** usa el poder que llevas en la mano. En móvil, dos botones. Los atajos de la tabla siguen valiendo; la telaraña pasó a B y el balonazo a H.
- Dentro de tu celda cerrada no te dan. Tras un golpe hay 1,5 s de respiro. Cargando algo robado no hay telaraña, capa, gigante, tanque, nova ni rayo.
- El servidor decide (`Poderes`) y avisa por el remoto `Efecto`; lo visual y el sonido están en `Efectos`.

### Interfaz, sonido e idiomas
- **Interfaz:** usar siempre `Estilo` (colores, botones, letra Nunito). `Interfaz` dibuja los botones de acción del mundo.
- **Sonidos y música:** de la biblioteca con licencia de Roblox; ids en `SONIDOS` y `MUSICA` de `Efectos`. Elegidos por el título y comprobado que cargan, **pero nadie los ha escuchado aún**: preguntar a Erick cuáles no pegan. La música se callaba porque se daba a `Play` antes de cargar la canción siguiente; ahora espera y hay un vigilante.
- **Idiomas:** el código está en inglés y la tabla `LocalizationService.Textos` lleva el español (más de 300 textos). **Todo texto nuevo o cambiado hay que añadirlo ahí** (Source = inglés, `es` = español) y apuntarlo en la nota de cambios. Partes variables como `{n}`; un texto solo se traduce entero. Personajes, clubes y anuncios no se traducen.

### Modo prueba (solo en Studio)
Botón **MODO PRUEBA**: 5 millones, novas a montones, poderes sin exigir renacimientos, cuatro muñecos amarillos para pegarles y un torneo inmediato. **HORA DEL DÍA** cambia la hora y **+1 PISO** hace crecer la celda. El servidor lo ignora todo fuera de Studio.

### Personajes que hay ahora en el juego
| id | Nombre | Rareza | Precio | €/s | Calidad | Puesto |
|---|---|---|---|---|---|---|
| timcheese | Tim Cheese | Cantera | 50 | 2 | 10 | POR |
| burbaloni | Burbaloni Loliloli | Cantera | 120 | 5 | 15 | MED |
| trippi | Trippi Troppi | Cantera | 200 | 8 | 19 | DEL |
| frigo | Frigo Camelo | Cantera | 300 | 11 | 23 | DEF |
| ballerina | Ballerina Cappuccina | Cantera | 400 | 14 | 26 | DEL |
| boneca | Boneca Ambalabu | Titular | 650 | 22 | 31 | MED |
| svinina | Svinina Bombardino | Titular | 900 | 29 | 35 | DEF |
| cocofanto | Cocofanto Elefanto | Titular | 1200 | 38 | 38 | DEF |
| lirili | Lirilì Larilà | Titular | 1700 | 52 | 43 | MED |
| chimpanzini | Chimpanzini Bananini | Titular | 2300 | 68 | 48 | DEL |
| orangutini | Orangutini Ananassini | Estrella | 3000 | 86 | 53 | POR |
| blueberrinni | Blueberrinni Octopusini | Estrella | 4000 | 110 | 58 | POR |
| assassino | Cappuccino Assassino | Estrella | 5500 | 148 | 63 | DEL |
| patapim | Brr Brr Patapim | Estrella | 7000 | 185 | 68 | DEF |
| gorillo | Gorillo Watermelondrillo | Estrella | 9000 | 235 | 73 | DEF |
| glorbo | Glorbo Fruttodrillo | Leyenda | 11500 | 295 | 78 | MED |
| vacca | La Vacca Saturno Saturnita | Leyenda | 13000 | 335 | 81 | MED |
| tung | Tung Tung Sahur | Leyenda | 15000 | 380 | 85 | DEF |
| bombardiro | Bombardiro Crocodilo | Leyenda | 26000 | 640 | 91 | DEL |
| tralalero | Tralalero Tralala | Leyenda | 40000 | 950 | 96 | DEL |

## 5. Dónde está cada script

- **`ServerScriptService`:** `Servidor` (celdas, mercado, robos, decoración, guardado; `crearFigura`), `Estadio` (plaza, torneo, retos, partido rápido), `Duelo` (el partido), `Poderes`, `Mercadillo`, `Casa`, `Usos`, `Parque`, `Avenida` (solo los caminos), `Fotos`.
- **`ReplicatedStorage`:** `Reglas` (personajes, precios, mutaciones, renacimientos, poderes, `figurin`), `Futbolistas` (cómo se mueve cada uno y su autor), `Anima` (posturas), `Muebles`, `Arena`, `Estilo`, `Panel360`, `Cancha` (medidas de la cancha del cielo).
- **`StarterPlayerScripts`:** `Cliente` (dinero, avisos, verjas, renacer, animación de los fichajes y su luz de noche), `Extras` (poderes, retos, estrella, marcador, modo prueba), `Efectos`, `Interfaz`, `Decorar`, `Publico`, `Cielo`, `Panel`, `Vida` (teles, ascensor, columpios, penaltis…), `Aire`, `Pantallas`, `Album` (fotos y créditos), `CanchaCliente` (el partido visto por el jugador), `Escenario`.
- **`ServerStorage.Brainrots`:** los 20 personajes montados. **No borrar ni renombrar.** `Candidatos`, `Cand2`, `Cand3` y `Cand3a` son modelos en bruto que el juego no usa; dejarlos.

**Estilo del código:** Luau, nombres y comentarios en español, textos del juego en inglés, comentarios cortos que explican el porqué. El servidor decide y comprueba (dinero, robos, distancias, balón); el cliente solo dibuja y pide. No fiarse nunca de lo que mande el cliente.

## 6. Los personajes por dentro

- Cada molde es una caja invisible con las piezas y la ropa unidas por `Motor6D`. `crearFigura` lo copia dentro de un modelo con una pieza `Raiz`, y la caja pasa a llamarse `Malla`.
- El servidor mueve el modelo; cada cliente calcula la postura en `Anima` y gira las articulaciones. No hay animaciones subidas. Gestos: quieto, corre, chuta, celebra, suelo, barre y vuela.
- Tipos (`rig` en `Futbolistas`): **humano** (Tung, Patapim), **piezas** (Tim Cheese, Ballerina, Svinina, Cocofanto, Orangutini, Blueberrinni, Gorillo, Glorbo, Vacca), **tiburon** (Tralalero), **avion** (Bombardiro) y **entero** (los otros siete, de una sola pieza: se balancean).
- Tapado a propósito: el logo de las zapatillas de Tralalero y el símbolo de la cinta de Assassino. No quitarlo.
- Los créditos de los autores (en `Album`) los exige la licencia: no quitarlos.
- **Modelos de la tienda:** hay copias con código malicioso y otras sacadas de otros juegos. Solo con permiso de Erick, solo mallas, y borrando cualquier script.

## 7. Cómo probar

- Play en Studio. El botón **MODO PRUEBA** da dinero, novas, poderes y un torneo inmediato; **HORA DEL DÍA** cambia la hora y **+1 PISO** hace crecer la celda. Solo existen en Studio.
- Lo que siempre hay que repasar si has tocado algo cercano: fichar y que el personaje llegue andando a la celda, robar y recuperar, cerrar la celda, renacer, un partido entero y que no salgan errores en la consola.
- Los avisos «Failed to upload TexturePack… 429» y «No asset content representation found» son conocidos y no rompen nada.
- De noche o si la cámara salta lejos, las luces tardan unos segundos en encenderse.

## 8. Qué está pendiente

1. **Burbaloni pesa 101.000 triángulos** (los demás, de 5.000 a 32.000): hace falta uno ligero.
2. **Móvil:** sin probar. Es lo primero antes de publicar.
3. Partidos: dificultad de la máquina, más de una persona por equipo, más gestos (pase, regate, cabezazo, estirada de portero) y que la cancha se entienda sin explicarla.
4. Partido con dos personas de verdad a la vez y mando: sin probar.
5. Precios, premios y mutaciones: falta ver si enganchan. El premio del torneo renta muchísimo.
6. Contenido del panel 360 y qué hacer con el photocall: lo decide Erick.
7. El guardado está escrito, pero no se ha probado porque exige publicar.

## 9. Primer paso

Pregunta a la persona con la que trabajas qué quiere hacer y si Erick sabe qué scripts vas a tocar. Después lee solo esos scripts en el lugar compartido y empieza.
