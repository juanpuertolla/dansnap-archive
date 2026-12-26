# Manual de usuario — DanSnap Archive 48K 1.0 MAX

**Edición en castellano**


## 1. Antes de empezar

DanSnap original captura el estado del Spectrum. DanSnap Archive guarda varias capturas en la memoria flash del Dandanator y las conserva tras apagar el equipo. No es necesario guardar las partidas en una microSD.

Material: Spectrum 48K, Dandanator compatible de 512 KiB con DanSnap, Dandanator ROM Generator 10.4.3 y un método para transferir el ROMSET. Para transferencias de audio se necesita un PC, cable adecuado y un programa de grabación/reproducción como Audacity.

Si ya tienes partidas, exporta la flash y extrae sus DSA antes de instalar. No publiques copias de ROM ni partidas con contenido de terceros sin los derechos necesarios.

## 2. Instalar

1. Abre ROM Generator y crea un conjunto nuevo.
2. En Extras añade DanSnap original de 48K.
3. Añade el MLD de DanSnap Archive 48K 1.0 MAX.
4. En Extras añade Launch Multiply.
5. Comprueba que solo hay esas tres entradas y en ese orden. Genera el ROMSET.
6. Si usas Multiply, copia el ROMSET a una microSD compatible (FAT32) y transfiérelo desde su menú. Sigue las instrucciones del fabricante para otros métodos.
7. Espera a que termine. Abre Archive: debe aparecer la lista vacía con 356 KiB libres.

La instalación sobrescribe el contenido anterior. No apagues ni reinicies durante la escritura.

## 3. Guardar y recuperar

Carga un juego desde cinta o EAR (o un programa propio en ejecución). Pulsa el botón rojo para entrar en DanSnap original y realizar la captura. Espera a que termine, pulsa RESET amarillo y abre Archive desde el menú principal.

- **S:** escribe un nombre (hasta 16 caracteres; SYMBOL SHIFT borra) y pulsa ENTER. El gestor mide, comprime y guarda automáticamente.
- **Q/A:** mueve la selección por el listado. La fila amarilla es la elegida. El menú muestra hasta siete entradas desde la selección.
- **L:** recupera la entrada seleccionada a DanSnap original. Al terminar en verde, pulsa RESET amarillo, entra en DanSnap original y elige Launch Snapshot.
- **D:** elimina la entrada seleccionada. Confirma con otra D; cualquier otra tecla cancela.
- **C:** comprueba la presencia de captura y archivo. L realiza la verificación completa del snapshot.

Después de una operación finalizada, sigue el mensaje PULSE RESET PARA CONTINUAR.

| Indicador | Significado |
|---|---|
| Azul | Trabajando o esperando audio |
| Verde | Operación correcta |
| Rojo | Error |
| Cian | No hay captura activa |
| Magenta | Archivo o mapa inválido |

Las franjas amarillas/negras indican actividad de audio. No pulses RESET durante escrituras, restauraciones o importaciones.

## 4. Espacio y compresión

La flash tiene 512 KiB. El gestor usa 356 KiB (89 sectores de 4 KiB) para partidas, con el resto reservado a menú, herramientas, catálogo, captura activa y diagnóstico. No se pueden añadir juegos adicionales en MAX.

Una captura tiene 64 KiB lógicos (RAM y ventana ROM). Se comprime automáticamente y ocupa un número variable de sectores. Por ejemplo, un flujo de 35 KiB suele ocupar 36 KiB asignados; 41 KiB, 44 KiB. Una captura no comprimible puede ocupar 68 KiB por metadatos y redondeo de sectores. El listado y el contador muestran espacio asignado, no solo el flujo comprimido.

No hay límite fijo de cinco partidas. Si no queda suficiente espacio, se avisa sin reemplazar las existentes. Borrar libera los sectores, sin necesidad de compactar.

El catálogo alterna entre dos sectores y utiliza CRC32. Los datos se verifican antes de publicar la entrada; esto mejora la protección, pero una interrupción de alimentación o avería puede provocar pérdida de datos. Haz backups periódicos.

## 5. Exportar una partida al PC

1. Conecta MIC del Spectrum a la entrada de audio del PC.
2. En Audacity graba mono, sin efectos, a 44,1 o 48 kHz en modos 1–3 o 96 kHz en modos 4–5.
3. Selecciona la partida, pulsa E y elige la velocidad:

| Tecla | Velocidad aproximada de datos |
|---|---|
| 1 | Normal |
| 2 | 1,4× |
| 3 | 1,8× |
| 4 | 3× |
| 5 | 4× |

ESPACIO cancela. Los factores de velocidad no incluyen las pausas, los pilotos ni la verificación.
4. Espera borde verde; detén Audacity y exporta WAV PCM de 16 bits.
5. Abre DanSnap_Partidas_v1.0.html, selecciona el WAV y pulsa Procesar archivo. La herramienta detecta la velocidad.
6. Si la verificación CRC32 es correcta, guarda el DSA ofrecido.

Un error de CRC o paquete incompleto significa que no se ha recuperado una copia válida. Evita clipping y comprueba el canal. Usa la detección adaptativa (umbral inicial 0,5 %); prueba menor velocidad si persiste.

## 6. Importar una partida al Spectrum

1. En DanSnap_Partidas_v1.0.html selecciona un archivo DSA.
2. Elige velocidad normal, turbo 1,43× o turbo rápido 1,78× y deja inicialmente 5 segundos de pausa entre bloques.
3. Pulsa Procesar archivo. Guarda el WAV generado; el botón de guardado permite crear otras copias.
4. Conecta salida de audio del PC a EAR del Spectrum.
5. En Archive pulsa I. Cuando indique ESPERANDO AUDIO, reproduce el WAV completo desde el principio. No cambies velocidad ni recortes silencios. Prueba sin amplificación extra ni DSP.
6. Espera borde verde. Pulsa RESET, entra en Archive y verifica el nuevo nombre. L recupera la partida; después RESET y Launch Snapshot en DanSnap.

El archivo conserva su nombre y crea una nueva entrada, aunque exista otra con el mismo nombre. Requiere espacio libre. Si hay fallos entre bloques, prueba pausas de 10–15 segundos; si falla desde el inicio, revisa cable, volumen y canal. En algunos Spectrums la señal necesitará ajustes: no existe un único nivel universal. Reduce el volumen de altavoces/monitores si el sonido resulta molesto.

## 7. Backup completo y restauración

1. Conecta MIC a la entrada del PC y comienza a grabar.
2. En Archive pulsa B y selecciona velocidad (tabla de la sección 5).
3. Espera al borde verde, exporta WAV PCM 16 bits.
4. Abre DanSnap_Copia_ROM_v1.0.html y selecciona el WAV. Pulsa Recuperar ROMSET. Solo se crea el archivo si los 128 sectores se reciben en orden y verifican CRC32.
5. Guarda el ROM de 524 288 bytes y conserva el original. La duración del backup depende del contenido y de la velocidad, no hay una duración fija.
6. Para restaurar, transfiere ese ROM exacto como ROMSET completo. No lo importes ni regeneres con ROM Generator, ya que perderías las partidas.

B es solo lectura y puede interrumpirse con RESET; una grabación parcial no sirve como backup completo. No extrapoles esta excepción a otras operaciones.

## 8. Extraer partidas de un backup sin el Spectrum

Abre DanSnap_Partidas_v1.0.html y elige un ROM de backup MAX compatible. Pulsa Procesar archivo. Aparecerá la lista de partidas con los botones para guardar sus DSA individuales. Conserva el ROM original intacto. Los DSA se importan en el Spectrum siguiendo la sección 6.

Las herramientas HTML funcionan localmente. En navegadores compatibles, se abre Guardar como al generar un WAV de importación o recuperar una ROM válida. Si el navegador no ofrece la ventana nativa, se utiliza la descarga habitual: habilita la opción de preguntar dónde guardar archivos si quieres elegir siempre la ruta. Los botones manuales siguen disponibles.

## 9. Compatibilidad y problemas habituales

- MAPA INVALIDO: comprueba que instalaste las tres entradas en orden y sin juegos añadidos. Si persiste, preserva cualquier backup y no fuerces escrituras.
- No hay captura: realiza primero un snapshot con DanSnap original y el programa en ejecución.
- Botón rojo sin respuesta en un juego lanzado desde Multiply: esta configuración no permite capturarlo; carga desde cinta/EAR.
- Archivo no cabe: borra una partida solo tras verificar su copia o libera espacio.
- Error de audio: anota bloque, fase, pulso y posición. Prueba menor velocidad, grabación PCM sin efectos, canal correcto y 96 kHz para las exportaciones 3×/4×.
- Al importar DSA, la versión 48K rechaza otros modelos. Los backups de Archive anteriores a 0.5 MAX no se admiten para extracción; migra las partidas con una versión compatible.
- No se ofrece todavía una versión 128K.

## 10. Créditos

DanSnap Archive es una utilidad independiente. Requiere DanSnap original y un Dandanator compatible. Consulta [CREDITS.md](CREDITS.es.md) y [LICENSE.txt](LICENSE.txt) y respeta las licencias de los componentes originales. Se distribuye código y MLD del gestor, no ROMSETs ni juegos de terceros.
