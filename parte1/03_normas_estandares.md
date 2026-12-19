# 2.3 Normas y estándares [10 pts]

### 1.5

*Para cada grupo de estándares, indique en una frase qué práctica concreta aplicaría SIATA.*

**Respuesta**

| Estándar | Tema | Aplicación en SIATA |
| :---- | :---- | :---- |
| DAMA-DMBOK 2 | Gobierno y dimensiones de calidad | Nombrar un responsable de los datos por red y medir completitud, oportunidad y validez con fichas como las de la pregunta 1.3. |
| ISO 8000 e ISO/IEC 25012 y 25024 | Modelo y medición de calidad del dato | Usar el modelo de 25012 para elegir qué características se miden y las medidas de 25024 para calcularlas; los umbrales los fija SIATA, porque estas normas no los dan ([ISO/IEC 25024](https://www.iso.org/standard/35749.html)). |
| ISO 19115 y 19157 | Metadatos y calidad geoespacial | Publicar cada conjunto con coordenadas, extensión temporal y linaje (19115) y con un informe de su calidad ([ISO 19157-1](https://committee.iso.org/sites/tc211/home/projects/projects---complete-list/iso-19157-1.html)). |
| OMM No. 8 y No. 100 | Calidad de instrumentos y de datos climatológicos | Aplicar las pruebas de tiempo real y diferido de la Guía n.º 8 (valor plausible, tasa de cambio, consistencia interna, temporal y espacial) y las de formato, completitud y consistencia de la Guía n.º 100 a las series históricas ([OMM n.º 8, vol. V](https://community.wmo.int/node/36986); [OMM n.º 100, edición de 2018](https://community.wmo.int/en/product/602)). |
| OMM No. 1131 y metadatos WIGOS | Gestión de calidad y metadatos de estaciones | Registrar los metadatos de cada estación según las diez categorías del estándar WIGOS y guardar el historial de cambios de sensor y ubicación ([OMM n.º 1192](https://community.wmo.int/en/product/890)). |
| Principios FAIR | Acceso y reutilización de datos | Mantener el DOI que ya tiene cada conjunto y agregar una licencia estándar y la procedencia del dato (principios R1.1 y R1.2 de [Wilkinson et al., 2016](https://www.nature.com/articles/sdata201618)). |

### 1.6

*Describa una cadena de control de calidad de datos meteorológicos en al menos cuatro etapas (por ejemplo: formato y completitud, rango, coherencia temporal y persistencia, coherencia interna entre variables, coherencia espacial). Para cada etapa indique una prueba concreta, su umbral y qué bandera asignaría.*

**Respuesta**

Se usan cinco banderas: bueno, sospechoso, malo, faltante y corregido. En la Tarea C se usan las cuatro primeras, porque no se modifica ningún valor. Las pruebas automáticas sólo marcan; el analista confirma un sospechoso como bueno o como malo.

| Etapa | Prueba | Umbral | Bandera |
| :---- | :---- | :---- | :---- |
| 1. Formato y completitud | Fecha y hora válidas y únicas; valor numérico; valor de relleno del equipo o de la base de datos. | Duplicado por codigo y fecha_hora; valor igual a -999. | Duplicado se elimina; -999 pasa a faltante. |
| 2. Rango | Rango de medición del sensor y límite físico. | Humedad relativa fuera de 0–100 %; radiación global por encima del límite físicamente posible de la BSRN, que depende del ángulo cenital solar (Long y Dutton, 2002); lluvia en 1 min por encima del máximo del sensor. | Malo. |
| 3. Coherencia temporal y persistencia | Salto entre registros consecutivos y valor pegado. | Temperatura que cambia más de 3 °C en 1 min; mismo valor durante un tiempo mínimo que depende de la resolución de la variable (en la Parte 2: 15 min en el viento, 30 min en humedad y 60 min en temperatura y presión; con 15 min la humedad quedaba marcada en el 13,3 % de los minutos). No aplica a lluvia cero ni a radiación de noche. | Sospechoso. |
| 4. Coherencia interna | Relaciones físicas entre variables de la misma estación. | PM1 > PM2.5 o PM2.5 > PM10; ráfaga menor que la velocidad media; radiación positiva de noche (también delata una hora mal declarada); salto de nivel sin lluvia en la cuenca. | Malo en las desigualdades físicas y en el salto de nivel sin lluvia; sospechoso en la radiación positiva de noche. |
| 5. Coherencia espacial | Comparación con estaciones vecinas y radar. | Lluvia en una estación sin lluvia en las vecinas ni eco de radar; diferencia con el promedio del grupo de estaciones cercanas mayor que tres desviaciones. | Sospechoso, a revisión del analista. |

Cuando el analista encuentra el inicio real de una falla, marca hacia atrás desde ese momento y no sólo desde que la prueba la detectó. Así lo hace la Oklahoma Mesonet ([aseguramiento de calidad](https://www.mesonet.org/more/quality-assurance)).
