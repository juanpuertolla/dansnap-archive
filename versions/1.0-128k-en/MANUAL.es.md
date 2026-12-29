# DanSnap Archive 128K MAX — Manual v1.0

## 1. Instalación

Utiliza ROM Generator 10.4.3 y un Dandanator de 512 KiB compatible con Multiply. Haz copia de la flash antes de reemplazar el ROMSET. Añade DanSnap original **128K**, el MLD Archive 128K MAX y Launch Multiply, en este orden. Genera un ROMSET de 524.288 bytes y transfiérelo por el método admitido. No añadas juegos. Si aparece INVALID MAP, comprueba el modelo de DanSnap y el orden.

## 2. Capturar y archivar

Carga tu programa o juego desde cinta/EAR en modo 128K. Con el programa en ejecución, pulsa el botón rojo y espera a que DanSnap termine la captura. Pulsa RESET y abre Archive. Pulsa S, escribe un nombre de hasta 16 caracteres y pulsa ENTER. Espera OPERATION OK (verde) y pulsa RESET. Q/A selecciona entradas; L copia una partida al área activa de DanSnap. Tras L, pulsa RESET y restaura desde DanSnap original. D dos veces borra una partida; C comprueba disponibilidad. Conserva copias externas.

## 3. Exportar audio

Conecta SOUND del +2 gris a la entrada de audio del PC. Graba WAV mono PCM 16 bits a 96 kHz. Pulsa E para exportar la partida seleccionada o B para toda la flash. Elige velocidad:
| Tecla | Velocidad aproximada |
|---|---|
| 1 | Normal |
| 2 | 1,4× |
| 3 | 1,8× |
| 4 | 3× |
| 5 | 4× |

Inicia la grabación antes de seleccionar velocidad y detenla tras OPERATION OK verde. Evita saturación. El chip AY genera pulsos y el borde alterna amarillo/negro. Ajusta el nivel en función de tu equipo. Si falla el modo rápido, prueba normal.

Abre el HTML de partidas 128K, selecciona el WAV y pulsa Process. Guarda el DSA. Para la copia completa utiliza Audio Backup y Recover ROMSET: deben verificarse los 128 sectores con CRC32. Guarda la ROM de 524.288 bytes. Abre esa ROM en el HTML de partidas para extraer DSA individuales. Puedes restaurar la copia completa mediante el procedimiento normal de programación de ROMSET (reemplaza el contenido actual).

## 4. Importar audio

SOUND original del +2 gris es solo salida. Para inyectar audio necesitas una entrada EAR, validada con un +2 modificado. Un adaptador de casete puede ser alternativa, pero aún no se ha probado con esta versión.

Abre el HTML de partidas 128K, selecciona un DSA 128K, elige Normal, Turbo 1,43× o Fast turbo 1,78× y pulsa Process. Guarda el WAV. Conecta la salida del PC a EAR, pulsa I y reproduce el archivo. Mantén las pausas entre bloques por defecto. Empieza por velocidad normal y señal sin saturación. Espera OPERATION OK y comprueba la partida restaurándola. No borres la copia original hasta verificarla. Los DSA 48K no son compatibles.

## 5. Capacidad y mapa

512 KiB de flash, captura activa de 144 KiB (16 KiB de control + 128 KiB RAM), 276 KiB de almacenamiento (69 sectores), dos sectores de catálogo de 4 KiB. Sectores de partidas 5–7 y 22–87; catálogo 20–21; captura activa 88–123. Bancos de 16 KiB desde cero: menú 0, cargador 1, Multiply 2–3, Archive 4–21, DanSnap 22–30, diagnóstico 31. Una captura incompresible puede necesitar hasta 37 sectores. Máximo teórico 69 partidas de un sector; depende de la compresión. Sin espacio reservado para juegos adicionales. Catálogo DSA5, byte de modelo 128 en DSA1, paquete individual 0x43 y copia completa 0x41.

## 6. Problemas

- INVALID MAP: DanSnap 128K, orden exacto, sin juegos, paginación desbloqueada.
- NO SNAPSHOT: captura primero con DanSnap original.
- Espacio insuficiente: borra partidas innecesarias tras hacer copia.
- Errores CRC de audio: prueba velocidad inferior, WAV PCM 16 bits a 96 kHz y señal limpia. Deja activa la detección automática del umbral.
- Errores de importación: comprueba EAR, DSA 128K y nivel de reproducción. Prueba normal.
- No resetees durante compresión, escritura, restauración ni importación.

Validado en +2 gris real con EAR añadido, incluida exportación individual y completa a 4×. Otros modelos pendientes. Consulta los [créditos](CREDITS.md).
