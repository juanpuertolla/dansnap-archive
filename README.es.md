# DanSnap Archive MAX

[English](README.md) | [Castellano](README.es.md)

<!-- 128K-RELEASE-1.0 -->
## Nueva version 128K v1.0 MAX

[Descargar 128K v1.0](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-128k) | [README 128K](versions/1.0-128k-en/README.es.md) | [Manual 128K](versions/1.0-128k-en/MANUAL.es.md)

276 KiB de almacenamiento dinamico, exportacion AY hasta 4x, importacion EAR y copia completa. Probado en +2 gris con entrada EAR modificada. Las ediciones 48K siguen disponibles abajo.

<!-- END 128K-RELEASE-1.0 -->

# DanSnap Archive 48K — v1.0 MAX

[English](README.md) | **Español**

**Descargas:** [Castellano v1.0 MAX](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-es) · [English v1.0 MAX](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-en)


Gestor de partidas para ZX Spectrum 48K con Dandanator Mini / Multiply compatible, inspirado en los antiguos dispositivos de captura de memoria. Guarda, comprime, recupera y organiza snapshots en la flash del cartucho, sin depender de una microSD para guardar partidas.

![Menú del gestor con entradas de ejemplo](versions/1.0-48k-es/MENU_PREVIEW.png)

## Funciones

- 356 KiB de almacenamiento dinámico para partidas, de una flash total de 512 KiB.
- Compresión automática y nombres de hasta 16 caracteres.
- Guardado, restauración, borrado individual y contador de espacio.
- Catálogo redundante y comprobaciones CRC32.
- Exportación e importación de partidas mediante audio.
- Volcado completo de la flash por MIC, hasta aproximadamente 4× en datos.
- Importación por EAR en velocidad normal, 1,43× o 1,78×.
- Herramientas HTML autónomas para Windows, Linux y otros sistemas con navegador moderno.

## Descarga e instalación

Descarga la release [**v1.0-48k-es**](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-es) y descomprime el ZIP. Necesitas un ZX Spectrum 48K y un Dandanator de 512 KiB compatible con DanSnap. Se ha probado en un ZX Spectrum + (48K) con Multiply Plus V2; no se garantiza compatibilidad con todas las revisiones.

En Dandanator ROM Generator 10.4.3 crea un ROMSET nuevo con estas tres entradas, **en este orden**:

1. DanSnap original 48K (Extras).
2. DanSnap Archive 48K 1.0 MAX (MLD incluido).
3. Launch Multiply (Extras).

No añadas juegos ni cambies el orden. MAX reserva todo el espacio posible para partidas. Transfiere el ROMSET al dispositivo mediante Multiply o el método compatible con tu equipo.

**Importante:** reprogramar la flash borra las partidas existentes. Realiza primero una copia de seguridad.

## Uso rápido

Carga un juego desde cinta o EAR. Con el programa en ejecución, pulsa el botón rojo y realiza una captura en DanSnap original. Después vuelve al menú con RESET, abre DanSnap Archive y pulsa S para guardarla con un nombre.

| Tecla | Acción |
|---|---|
| Q / A | Subir / bajar |
| S | Guardar captura como nueva partida |
| L | Restaurar la partida seleccionada |
| D | Borrar (segunda D confirma) |
| C | Comprobar presencia de captura y archivo |
| B | Exportar flash completa por audio |
| E | Exportar partida seleccionada por audio |
| I | Importar partida por audio |

Después de una restauración correcta, pulsa RESET amarillo y selecciona Launch Snapshot en DanSnap original. No interrumpas una operación de escritura.

## Herramientas para PC

- **DanSnap_Partidas_v1.0.html** (v1.0): WAV de exportación → DSA; DSA → WAV de importación; ROM MAX → DSA individuales.
- **DanSnap_Copia_ROM_v1.0.html** (v1.0): WAV de copia completa → ROM de 524 288 bytes verificada.

Los datos se procesan localmente. Consulta el [manual completo](MANUAL.es.md), con instalación, velocidades, solución de problemas y mantenimiento.

## Capacidad y limitaciones

Una captura lógica ocupa 64 KiB antes de comprimir. Cada archivo consume sectores de 4 KiB según su tamaño comprimido. No hay un número fijo de slots: el límite teórico es 89 entradas de un sector, pero los juegos suelen necesitar varios sectores. Una captura que no comprime requiere hasta 68 KiB. No queda espacio reservado a juegos Z80 adicionales.

Esta versión es exclusivamente 48K. No captura juegos lanzados desde Multiply en la configuración probada. Conviene capturar con el juego o programa en ejecución, no en BASIC inactivo. Los niveles y velocidades de audio dependen del hardware. Conserva copias fuera del Spectrum.

## Código y licencia

El código fuente original, las herramientas HTML, el generador del MLD y las pruebas están incluidos. Para regenerar el MLD:

```bash
cd versions/1.0-48k-es
python -m pip install -r requirements.txt
python build_dansnap.py
python test_ui.py
```

La versión 1.0 conserva el código ejecutable de la 0.9.1 MAX; solo se actualiza el título del menú. Las herramientas HTML pasan a llamarse v1.0 sin cambios en su código de procesamiento. El programa y herramientas de las versiones previas fueron probados en hardware real; la etiqueta 1.0 se verificó también mediante comparación binaria y prueba de menú en modelo.

Proyecto independiente y no oficial. Consulta los [créditos y licencias de
los proyectos originales](CREDITS.es.md), el [historial de cambios](CHANGELOG.es.md)
y la [licencia completa CC BY-SA 4.0](LICENSE.txt). Los componentes de terceros
conservan sus propios términos. No se incluyen juegos, snapshots comerciales,
ROMSETs ni firmware de terceros.

<!-- 48K-PLUS2-RELEASE-1.0 -->

## 48K MAX para ZX Spectrum +2 gris - v1.0

[Descargar edición +2](https://github.com/juanpuertolla/dansnap-archive/releases/tag/v1.0-48k-plus2) | [README](versions/1.0-48k-plus2-en/README.es.md) | [Manual](versions/1.0-48k-plus2-en/MANUAL.es.md)

356 KiB para partidas (80 KiB más que 128K MAX), exportación AY hasta 4x e importación EAR individual. Solo para juegos de 48K en BASIC 48K. Requiere el parche incluido para ROM Generator 10.4.3.

<!-- END 48K-PLUS2-RELEASE-1.0 -->
