# 2.1 Calidad de los datos: marco conceptual [15 pts]

### 1.1

*Explique con sus propias palabras qué significa que un dato hidrometeorológico tenga calidad. Su respuesta debe: (a) Definir calidad como aptitud para el uso y vincularla al menos con tres dimensiones tomadas de un marco formal (por ejemplo DAMA-DMBOK, ISO/IEC 25012 o ISO 8000). (b) Distinguir entre calidad del dato, calidad del instrumento (exactitud, calibración, trazabilidad) y calidad del proceso. (c) Explicar por qué un dato físicamente plausible no es necesariamente un dato correcto.*

**Respuesta**

(a) Un dato hidrometeorológico tiene calidad cuando sirve para el uso que se le va a dar: emitir una alerta, cerrar un balance hídrico o validar un modelo. La misma serie puede ser apta para un acumulado mensual y no serlo para una alerta en tiempo real. ISO 8000-8 distingue la calidad sintáctica (formato), la semántica (significado) y la pragmática, que se refiere a la utilidad del dato para un propósito ([vista previa de ISO 8000-8](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+8000-8-2015.pdf)). Tomando las dimensiones de DAMA ([DAMA UK, seis dimensiones](https://www.gov.uk/government/news/meet-the-data-quality-dimensions)):

- **Completitud:** están los registros esperados para ese uso.
- **Oportunidad:** el dato llega a tiempo para actuar, que en un sistema de alerta temprana pesa tanto como su valor.
- **Validez:** el dato cumple formato, unidades y rango físico y del sensor.

Estas tres son las que se miden con los indicadores de la pregunta 1.3. La norma ISO/IEC 25012 recoge entre sus quince características la completitud, la exactitud y la actualidad (*currentness*), próximas a esas tres dimensiones ([ISO/IEC 25012](https://www.iso.org/standard/35736.html)). La exactitud, es decir que el dato refleje lo que de verdad pasó, no se puede verificar sólo con reglas sobre la serie, y por eso existe la parte (c).

(b) La calidad del instrumento es la del sensor: su exactitud, su calibración y la trazabilidad de esa calibración a un patrón. La calidad del proceso cubre todo lo que pasa entre el sensor y el usuario: la transmisión, la agregación, las reglas de validación, el mantenimiento en campo y la revisión de los analistas. La calidad del dato es el resultado de las dos. Un sensor bien calibrado puede entregar datos malos si falla la agregación o la telemetría.

(c) Un valor dentro del rango físico puede ser falso. En redes de estaciones pluviométricas se reportan pulsos de lluvia periódicos con valores plausibles. No coinciden con el pluviómetro vecino, ni con el radar, ni con las estaciones cercanas, y se atribuyen a variaciones de voltaje o con errores en el código de agregación. Esos pulsos inflan los acumulados. También pasa lo contrario: concentraciones de PM2.5 que parecen atípicas en la estadística pueden ser reales, como en una alborada o una quema de pólvora. Por eso la validación combina pruebas automáticas con contexto físico, redundancia entre sensores y el criterio de un analista que conozca la red.

### 1.2

*Complete la siguiente tabla y justifique en un párrafo la diferencia entre cada nivel. Incluya qué se espera que cambie del dato al pasar de un nivel al siguiente.*

**Respuesta**

| Aspecto | Dato crudo | Dato validado con metadatos | Dato para consumo del usuario |
| :---- | :---- | :---- | :---- |
| Definición | Valor tal como sale del datalogger o de la telemetría, sin revisión. | Valor que pasó las pruebas automáticas y la revisión del analista, con bandera y metadatos de estación y sensor. | Producto derivado (agregado, mapa, indicador) listo para una decisión, con su advertencia de calidad. |
| Unidades y resolución | Las del equipo (pueden ser pulsos o mV), resolución nativa de 1 minuto y hora del datalogger, que puede no estar declarada. | Unidades del Sistema Internacional declaradas, resolución nativa y zona horaria explícita. | Unidades del usuario (mm/h, mm/día, µg/m³ en 24 h) y resolución agregada al uso. |
| Banderas de calidad | Ninguna, o el código interno del equipo. | Una bandera por dato (bueno, sospechoso, malo, faltante, corregido) y la prueba que la asignó. | Bandera resumida o porcentaje de datos válidos usados en el agregado; los datos malos quedan fuera. |
| Metadatos mínimos | Código de estación, fecha y hora, variable. | Coordenadas, altitud, tipo y modelo de sensor, fecha de calibración, zona horaria, versión de las reglas de validación e historial de cambios. | Fuente, fecha de corte, método de agregación, licencia, forma de citar y contacto. |
| Tratamiento de faltantes | Ausentes o con valor de relleno (por ejemplo -999). | Marcados como faltantes; nunca se rellenan sin declararlo. | Un agregado se publica sólo si cumple el umbral de completitud; si se imputa, se declara el método. |
| Usuario típico | Operación, mantenimiento y telemetría. | Analistas, investigadores y modeladores. | Ciudadanía, gestión del riesgo, entidades públicas y medios. |
| Riesgo de mal uso | Tomar un pulso falso o un -999 como dato real y sumar acumulados inflados. | Ignorar las banderas y usar datos sospechosos como buenos. | Tomar un promedio como medición puntual o usarlo a una escala que no le corresponde. |

Al pasar de crudo a validado el valor no tiene por qué cambiar; lo que cambia es lo que se sabe de él. Las pruebas automáticas y el criterio del analista le agregan una bandera, la zona horaria y los metadatos que permiten interpretarlo. Al pasar de validado a consumo cambia la forma: se agrega a la escala del uso, se excluyen los datos malos y se resume la calidad en una advertencia que el usuario entienda. Se considera que el dato crudo también debe estar disponible, con una advertencia de responsabilidad, porque ocultarlo le quita transparencia al servicio. En una respuesta a una solicitud de información, el IDEAM indica que los datos suministrados por estaciones automáticas son preliminares y no pueden usarse para decisiones oficiales hasta que se validen ([respuesta oficial del IDEAM, 2025](https://ideam.gov.co/sites/default/files/transparencia/planeacion/respuesta_radicado_no_20259050164704_gsc.pdf)).
