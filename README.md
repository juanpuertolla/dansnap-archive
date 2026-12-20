# DanSnap Archive

Gestor independiente de partidas guardadas para ZX Spectrum 48K y Dandanator Mini / Multiply.

## Versión 0.4 experimental

- Cinco slots de guardado permanente en memoria flash.
- Nombres personalizados de hasta 16 caracteres.
- Compresión RLE/LZ ejecutada directamente por el Z80.
- Verificación de integridad mediante CRC32.
- Compatible con juegos cargados desde cinta.
- No necesita microSD para guardar partidas.

## Descarga

https://github.com/juanpuertolla/dansnap-archive/releases

## Distribución de memoria

| Concepto | Capacidad |
|---|---:|
| Flash total | 512 KiB |
| DanSnap Archive | 240 KiB |
| DanSnap original | 64 KiB |
| Multiply | 32 KiB |
| Menú, diagnóstico y cabecera | 32 KiB + 300 bytes |
| Espacio libre para juegos comprimidos | 143,7 KiB |

Cada uno de los cinco slots admite hasta 40 KiB de datos comprimidos.

## Instalación

Utilizar Dandanator ROM Generator 10.4.3.

Añadir los MLD exactamente en este orden:

1. DanSnap original 48K.
2. DanSnap Archive 0.4.
3. Launch Multiply.

Opcionalmente, añadir juegos de 48K en formato Z80 con la compresión activada.

Mapa de bancos de 16 KiB requerido:

- Banco 0: menú.
- Bancos 1–9: juegos comprimidos, con 300 bytes reservados.
- Bancos 10–11: Multiply.
- Bancos 12–26: DanSnap Archive.
- Bancos 27–30: DanSnap original.
- Banco 31: diagnóstico.

Verificar esta distribución antes de transferir el ROMSET.

## Guardar una partida

1. Cargar un juego desde cinta.
2. Realizar una captura mediante el botón rojo y DanSnap original.
3. Regresar al menú del Dandanator.
4. Entrar en DanSnap Archive.
5. Seleccionar un slot del 1 al 5.
6. Pulsar S (Save).
7. Escribir un nombre y pulsar ENTER.
8. Esperar a que termine el cálculo del tamaño comprimido.
9. Cuando el borde esté amarillo, pulsar ENTER para confirmar.
10. Cuando el borde esté verde, pulsar RESET.

## Recuperar una partida

1. Entrar en DanSnap Archive.
2. Seleccionar el slot deseado.
3. Pulsar L (Load).
4. Esperar al borde amarillo y confirmar con ENTER.
5. Esperar al borde verde.
6. Pulsar RESET.
7. Entrar en DanSnap original y seleccionar Launch Snapshot.

## Colores del borde

| Color | Estado |
|---|---|
| Blanco | Preparado |
| Azul | Procesando |
| Amarillo | Esperando confirmación |
| Verde | Operación correcta |
| Rojo | Error o tamaño excedido |
| Cian | No hay captura activa |
| Magenta | Archivo o distribución de memoria inválidos |

IMPORTANTE: no apagar ni reiniciar el Spectrum mientras el borde esté azul.

La tecla C permite comprobar la presencia de las capturas.

## Pruebas en hardware real

| Juego | Tamaño | Resultado |
|---|---:|---|
| Knight Lore | 35 KiB | Guardado y restaurado |
| Cobra | 36 KiB | Guardado correctamente |
| Three Weeks in Paradise | Más de 40 KiB | Excede la capacidad del slot |

## Limitaciones

- Solo snapshots de 48K.
- Máximo de 40 KiB comprimidos por slot.
- La captura desde juegos ejecutados mediante Launch Multiply no funciona en las pruebas realizadas.
- No permite exportar snapshots a microSD.
- Instalar un nuevo ROMSET puede borrar las partidas existentes.
- Versión experimental, pendiente de ampliar las pruebas en hardware real.

## Próximas versiones

- Asignación dinámica de memoria flash.
- Eliminación del límite fijo de 40 KiB por partida.
- Mayor número de slots.
- Variantes sin Multiply.
- Indicador de memoria libre.
- Mejoras en la interfaz de guardado y recuperación.

## Código fuente y licencia

El paquete de código fuente incluye los generadores del MLD, las rutinas de compresión y las herramientas de pruebas.

Código original bajo licencia CC BY-SA 4.0.

Proyecto independiente y no oficial. Créditos a los desarrolladores originales de Dandanator, DanSnap y Multiply: Dandare, mad3001 y overCLK.

## English summary

DanSnap Archive is an experimental snapshot manager for ZX Spectrum 48K and Dandanator.

Version 0.4 provides five named, compressed save slots stored in flash memory, with CRC32 integrity verification and 143.7 KiB available for additional compressed games.

Select a slot using keys 1–5, press S to save or L to load, and confirm with ENTER when the border turns yellow. Wait for the green border before resetting.

Each slot currently supports up to 40 KiB of compressed data. Dynamic memory allocation is planned for future releases.

Feedback and hardware compatibility reports are welcome!
