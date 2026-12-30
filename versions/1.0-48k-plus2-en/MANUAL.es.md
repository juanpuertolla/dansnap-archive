# Manual de usuario — DanSnap Archive 48K para +2 gris v1.0 MAX

[README](README.es.md) | [English manual](MANUAL.md)

## 1. Instalación

1. Haz una copia de seguridad de las partidas previas. Flashear sobrescribe la flash.
2. Usa ROM Generator 10.4.3. Crea un ROMSET limpio de 512 KiB con DanSnap original **48K**, el MLD incluido `DanSnap_Archive_48K_PLUS2_1.0_MAX_EN.mld` y Launch Multiply, en ese orden exacto.
3. Genera el ROMSET (por ejemplo `MiROM.rom`) y ejecuta desde la carpeta descomprimida `python patch_plus2.py MiROM.rom`. Necesitas Python 3; no requiere librerías adicionales.
4. Si el parche termina con OK, instala **MiROM_PLUS2.rom** con Multiply desde microSD FAT32 o con el método de transferencia compatible con tu Dandanator. Nunca instales la ROM sin parchear en el +2. No apagues durante la escritura.
5. Archive debe estar vacío y mostrar 356 KiB libres. Si aparece INVALID MAP, no fuerces ninguna operación.
6. Selecciona la opción del DanSnap original 48K: debe conducir a BASIC 48K. No arranques el juego desde BASIC 128K ni Multiply.

## 2. Capturar y guardar

Carga un juego de 48K desde la cinta o EAR. Con el juego en ejecución, pulsa el botón rojo y espera a que el DanSnap original termine la captura. RESET amarillo vuelve al menú Dandanator. Entra en Archive.

| Tecla | Acción |
|---|---|
| Q / A | Subir / bajar por las partidas |
| S | Guardar captura con nombre (máximo 16 caracteres) |
| L | Restaurar partida seleccionada |
| D | Borrar (D otra vez confirma) |
| C | Comprobar presencia de captura y archivo |
| E | Exportar partida |
| I | Importar partida |
| B | Copia de la ROM completa |

Al guardar, escribe el nombre y pulsa ENTER; SYMBOL SHIFT borra caracteres. Espera al borde verde y al aviso PRESS RESET TO CONTINUE. Al cargar, espera el verde, pulsa RESET, entra en DanSnap original y elige Launch Snapshot. El programa restaura al instante capturado.

Azul: trabajando/esperando audio. Verde: correcto. Rojo: error. Cian: sin captura. Magenta: mapa/archivo inválido. Franjas amarillas/negras: actividad de audio. No pulses reset mientras se escribe, restaura o importa.

## 3. Espacio

356 KiB (89 sectores de 4 KiB), slots dinámicos. La cabecera indica ocupado/libre; cada entrada muestra espacio asignado, redondeado a sectores. Las capturas se comprimen automáticamente y no se sobrescriben otras partidas al quedarse sin espacio. Borrar libera sectores. Una captura sin comprimir contiene 64 KiB y puede necesitar 68 KiB con cabecera y redondeo. La ventaja frente a 128K MAX son 80 KiB extra; las partidas 48K pueden ocupar casi lo mismo en ambas.

## 4. Exportar una partida

Conecta SOUND (junto a TV) a entrada de audio del PC. Graba en Audacity WAV PCM mono de 16 bits, sin efectos. Usa 96 kHz para las velocidades 3× o 4× (también sirve para las menores). Pulsa E sobre la partida y elige 1 normal, 2 1,4×, 3 1,8×, 4 3× o 5 4×. SPACE cancela. Los multiplicadores son aproximados y se refieren a los pulsos de datos.

Al terminar en verde, exporta la grabación. Abre `DanSnap_Snapshots_v1.0.html`, selecciona el WAV y pulsa Process file. Guarda el DSA si la verificación da OK. Si falla, revisa canal, clipping, umbral y prueba menor velocidad.

## 5. Importar una partida

En el mismo HTML abre un DSA de 48K, elige velocidad normal, 1,43× o 1,78× y pausa entre bloques (empieza con 5 segundos). Process file genera el WAV. Conecta la salida del PC a una entrada EAR operativa del +2; **SOUND no es entrada**. El autor dispone de EAR mediante modificación; un adaptador de casete no está verificado.

Pulsa I, espera WAITING AUDIO y reproduce el WAV completo, sin modificar silencios o velocidad. Si falla entre bloques, prueba pausas de 10–15 s; si falla al inicio, ajusta nivel/cable. Al verde, pulsa RESET y vuelve a Archive; la partida aparece con su nombre siempre que haya espacio. Restaura con L y Launch Snapshot del DanSnap original.

## 6. Copia completa y extracción

Conecta SOUND al PC. Inicia grabación WAV y pulsa B; elige velocidad. Al verde, guarda el WAV PCM 16 bits y ábrelo con `DanSnap_Audio_Backup_v1.0.html`. Recover ROMSET genera una ROM de 524288 bytes solo si los 128 sectores están verificados por CRC32. Puedes cancelar la exportación B (solo lectura), pero una copia incompleta no vale.

Para recuperar todas las partidas flashea directamente esa ROM completa del mismo modelo; no la regeneres con ROM Generator. Para extraer partidas por separado, selecciona la ROM en `DanSnap_Snapshots_v1.0.html` y guarda los DSA que ofrece. Los HTML funcionan sin internet y muestran Guardar como si el navegador lo permite.

## 7. Limitaciones

Solo juegos de 48K en BASIC 48K; para 128K usa la release nativa. No añadas juegos al ROMSET MAX. Si INVALID MAP, revisa el orden y el parche. Los DSA son de 48K, no importables como capturas nativas 128K. Mantén copias externas. La salida completa AY 4×, captura y restauración están verificadas en +2 gris real; la ida y vuelta de audio individual en esta variante precisa queda pendiente de confirmación independiente en hardware.

[Créditos](CREDITS.md) | [Licencia](LICENSE.txt) | [Detalles técnicos](TECHNICAL.md).
