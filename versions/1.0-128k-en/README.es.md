# DanSnap Archive 128K — v1.0 MAX

[English](README.md) | **Español**

Un TransTape moderno para ZX Spectrum 128K. Captura una partida con DanSnap original y después comprímela, nómbrala y archívala en la flash del Dandanator. Las partidas sobreviven al apagado.

![Menú con partidas de ejemplo](MENU_PREVIEW.png)

- 276 KiB de almacenamiento dinámico (69 sectores de 4 KiB) en una flash de 512 KiB.
- Compresión automática en el Z80, nombres de 16 caracteres, borrado y recuperación de espacio.
- Catálogo redundante y comprobación CRC32.
- Exportación individual y copia de flash completa mediante el chip AY hasta 4×.
- Importación individual por EAR a 1×, 1,43× o 1,78×.
- Herramientas HTML locales para convertir WAV/DSA/ROM y extraer partidas de una copia completa.

## Instalación

Probado en ZX Spectrum +2 gris real con Multiply Plus V2 y entrada EAR añadida. El 128K original es un modelo objetivo sin prueba física independiente. +2A/+2B/+3 pendientes de validación. El firmware y las herramientas se distribuyen en inglés con documentación bilingüe.

En ROM Generator 10.4.3 crea un ROMSET con estas tres entradas en orden:

1. DanSnap original **128K** (8 bancos RAM reservados).
2. `DanSnap_Archive_128K_1.0_MAX_EN.mld`.
3. Launch Multiply.

No añadas juegos ni alteres el orden. El ROMSET debe medir 524.288 bytes. Haz copia de tus partidas antes de reflashear. El gestor verifica el mapa de memoria antes de permitir escrituras. Carga juegos desde cinta/EAR y captura con el programa en ejecución. No uses 48 BASIC ni bloquees la paginación antes de lanzar Archive.

## Uso

Consulta el [manual en castellano](MANUAL.es.md) o [inglés](MANUAL.md).

| Tecla | Acción |
|---|---|
| Q / A | Seleccionar partida |
| S | Guardar captura activa con nombre |
| L | Restaurar partida seleccionada |
| D | Borrar (segunda D confirma) |
| C | Comprobar captura/archivo |
| E | Exportar partida |
| I | Importar partida |
| B | Exportar flash completa |

Tras L, espera el borde verde, pulsa RESET y restaura la captura desde DanSnap original. No interrumpas una operación. La salida SOUND del +2 gris sirve para exportar, pero para importar necesitas una entrada EAR, validada con el mod del equipo de pruebas. Un adaptador de casete es una alternativa aún no validada en este proyecto.

## Herramientas PC

- `DanSnap_128K_Snapshots_v1.0.html`: WAV → DSA, DSA → WAV y ROM → DSA.
- `DanSnap_Audio_Backup_v1.0.html`: WAV de copia completa → ROM (compartido con 48K).
- Graba WAV mono PCM 16 bits a 96 kHz para todas las velocidades.
- Los DSA de 48K y 128K no son intercambiables. El protocolo de copia completa es común.
- Todo el procesamiento es local y los archivos requieren superar las comprobaciones de integridad.

## Validación

El autor ha confirmado guardado, restauración (incluido sonido AY), persistencia, borrado, exportación individual a 4×, copia completa a 4× con 128 sectores correctos e importación mediante EAR añadido. No se indicó la velocidad de esa importación física. Las pruebas simuladas cubren las cinco velocidades de exportación y tres de importación.

La 1.0 solo cambia el número de versión visible del MLD respecto a la 0.1.2 validada; código ejecutable y mapa sin cambios.

## Código y licencia

Consulta [créditos](CREDITS.md), [cambios](CHANGELOG.md) y [licencia CC BY-SA 4.0](LICENSE.txt). El código original y las herramientas están incluidos. No se distribuyen ROMSETs completos, juegos ni firmware ajeno.
