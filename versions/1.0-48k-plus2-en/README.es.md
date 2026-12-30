# DanSnap Archive 48K para ZX Spectrum +2 gris — v1.0 MAX

[English](README.md) | **Castellano**

Un TransTape moderno para partidas de 48K en el Spectrum +2 gris. Esta variante reúne el mayor espacio disponible de Archive 48K, un parche de compatibilidad para el menú del Dandanator y la exportación de audio mediante el chip AY.

**No es una versión nativa de 128K.** Para jugar y capturar, entra primero en el DanSnap 48K del menú del Dandanator, que inicia BASIC 48K. Carga el juego desde cinta/EAR. Durante esa sesión se bloquea la paginación de memoria de 128K. Para juegos de 128K utiliza la [edición 128K MAX](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-128k).

## Características y ventajas

- 356 KiB para partidas en una flash de 512 KiB (89 sectores de 4 KiB).
- 80 KiB más que la versión 128K MAX (276 KiB): aproximadamente un 29 % más de capacidad.
- Compresión sin pérdidas automática, nombres personalizados, slots dinámicos, borrado y contadores de espacio ocupado/libre.
- Partidas persistentes sin ordenador ni microSD para guardar/restaurar; catálogo redundante y comprobaciones CRC32.
- Exportación de partidas individuales y de la ROM completa mediante AY, por la salida SOUND junto a TV.
- Cinco velocidades de exportación, hasta aproximadamente 4×; importación individual normal, 1,43× o 1,78× por EAR.
- Herramientas HTML locales para convertir WAV a DSA/ROM, generar WAV de importación y extraer partidas de una copia de la flash.

| Edición | Equipo / modo | Capacidad | Exportación |
|---|---|---:|---|
| 48K MAX | Spectrum 48K | 356 KiB | MIC / beeper |
| 48K MAX para +2 | +2 gris en BASIC 48K | 356 KiB | AY / SOUND |
| 128K MAX | +2 gris, juegos de 128K | 276 KiB | AY / SOUND |

El tamaño comprimido de una partida de 48K puede ser prácticamente idéntico en ambas variantes: los bancos que no se utilizan se comprimen muy bien. La ventaja principal son los 80 KiB de capacidad adicional, no el tamaño de cada partida. Una captura lógica de 48K son 64 KiB sin comprimir (48 KiB RAM y 16 KiB de control/ventana ROM).

## Instalación

En ROM Generator **10.4.3**, genera un ROMSET nuevo con exactamente estas tres entradas, por orden:

1. DanSnap original **48K** (Extras).
2. `DanSnap_Archive_48K_PLUS2_1.0_MAX_EN.mld` incluido.
3. Launch Multiply (Extras).

Puedes cambiar el nombre de la segunda entrada a `DanSnap 48K +2 MAX 1.0`. Ejecuta el parche (Python 3, sin dependencias):

```powershell
python .\patch_plus2.py .\MiROM.rom
```

Flashea el archivo nuevo **MiROM_PLUS2.rom**, no el original. El parche comprueba la versión del firmware, el MLD y los sectores vacíos; nunca modifica la entrada ni sobreescribe una salida existente. No uses una copia con partidas ni metas juegos adicionales. Flashear borra las partidas existentes: exporta antes.

Consulta el [manual en castellano](MANUAL.es.md). El menú del Archive y las herramientas PC están en inglés. El título interno sigue siendo `DANSNAP ARCHIVE 1.0 48K` para conservar exactamente el binario AY probado.

## Inconvenientes y pruebas

- Probado en +2 gris real con CTX Multiply Plus V2: acceso a BASIC 48K, captura, guardado/restauración y exportación completa a 4× con verificación de los 128 sectores. La comparación de ROM antes/después confirmó que solo cambiaron los sectores de captura activa y archivo.
- No permite capturar juegos de 128K; no hay espacio reservado para juegos en ROM y no se admite captura desde Launch Multiply en las pruebas.
- SOUND solo es salida. Para importar se necesita una entrada EAR operativa (por ejemplo la modificación del autor); el adaptador de casete no se ha verificado.
- La exportación/importación individual conserva el protocolo 48K; las rutas están probadas por software, pero no se ha confirmado por separado una ida y vuelta individual en esta variante exacta en hardware real.
- Los DSA siguen siendo de 48K, no de 128K; la restauración entre máquinas puede depender del estado capturado.
- Sin pruebas específicas en +2A/+2B/+3, 128K original ni clones.
- No resetees ni desconectes durante escrituras. Haz copias externas.

[Código y detalles técnicos](TECHNICAL.md) | [créditos](CREDITS.md) | [licencia](LICENSE.txt).
