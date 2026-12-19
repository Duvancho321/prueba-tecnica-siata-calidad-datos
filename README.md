# Prueba técnica SIATA: calidad de datos hidrometeorológicos

Solución de la evaluación técnica para el cargo de Científico de Datos (SIATA, diciembre de 2026). Trabaja con
cuatro estaciones entre el 1 de diciembre de 2025 y el 30 de abril de 2026, a resolución de un minuto:
meteorológica 367, nivel 803, piranómetro 6004 y pluviométrica 35.

## Resumen ejecutivo

Se analizaron cinco meses de datos por minuto de cuatro estaciones: la meteorológica 367, el nivel 803, el piranómetro
6004 y la pluviométrica 35. El objetivo fue medir la confiabilidad de los datos, encontrar fallas, probar si pueden
pronosticarse y presentar los resultados en un tablero. Todas las variables superan el 98 % de los minutos esperados:
el problema no es la cantidad de datos sino la confiabilidad de algunas mediciones.

![Salud de la red](outputs/figuras/tarea_f/vista_salud.png)

### Hallazgos, de mayor a menor importancia

1. **El sensor de nivel 803 necesita revisión.** El 16,4 % de sus minutos quedó marcado como sospechoso o malo. Hay
   saltos a 150-344 cm en días sin lluvia, que SIATA ya había marcado con el código 151, y del 14 al 16 de marzo el
   nivel subió unos 22 cm sin que lloviera en la 35 ni en la 367. Un dato así puede disparar
   una alerta falsa o tapar una real.
2. **La lluvia de la 367 y la de la 35 no coinciden en cantidad, aunque comparten sitio.** Coinciden en qué días
   llueve (correlación de rangos de 0,96 a escala diaria), pero la 367 acumula el 29 % de lo que acumula la 35. El
   repositorio de datos de SIATA publica la misma coordenada para las dos (I.E. Joaquín Vallejo Arbeláez), por lo que
   la distancia no explica la diferencia. La 35 es un pluviómetro de la red pluviométrica, de cazoletas basculantes, y
   la 367 es una estación meteorológica multiparamétrica cuya guía no indica cómo mide la lluvia. Con estos datos no se
   puede distinguir un problema de calibración de una diferencia entre los dos métodos de medición.
3. **El piranómetro registra en hora UTC, y el archivo no lo declara.** La guía de la red de piranómetros lo indica.
   Leído como hora local, el archivo marcaría radiación de noche en 39 882 minutos; leído como UTC, en ninguno.
4. **La columna de calidad no trae diccionario en los archivos.** Además del 1 (dato bueno) hay 13 códigos. Su
   significado se infirió de los datos y después se contrastó con las guías que SIATA publica por red: de 17
   interpretaciones, 12 coincidieron, 2 las complementó la guía y 2 se corrigieron. El código 2, leído al principio
   como dato en revisión, es un dato confiable recuperado fuera de tiempo real. En el nivel, las reglas automáticas
   encuentran el 36 % de los minutos que SIATA marcó como dudosos, y SIATA marcó el 56 % de lo que ellas encuentran.
   Las guías describen los códigos pero no las reglas que los asignan, así que no se puede saber cuántas de esas
   diferencias son errores de las reglas y cuántas del marcado original.
5. **No se puede medir si los datos llegan a tiempo.** Los archivos traen la hora de la medición pero no la de llegada
   al servidor, por lo que el indicador de oportunidad queda sin dato.

![Nivel 803 con sus banderas](outputs/figuras/tarea_f/vista_series_nivel.png)

### Qué tan bien se pueden pronosticar

Se probaron pronósticos de 1 a 24 horas, entrenando siempre sólo con datos anteriores al momento del pronóstico. Cada
modelo se comparó con la regla más simple: suponer que cada hora será igual a la misma hora del día anterior.

- **Temperatura, nivel y radiación:** el mejor modelo comete entre un 6 % y un 18 % menos error que esa regla. La
  mejora es moderada, y en el nivel pequeña, porque el ciclo diurno ya explica la mayor parte de la variación.
- **Lluvia:** el mejor modelo mejora apenas un 2,5 % a la probabilidad histórica de lluvia por hora. Con datos de una
  sola estación se gana casi nada; haría falta información de radar.

Cada pronóstico trae un rango probable. En la temperatura, el rango del 80 % contuvo el dato real el 73 % de las
veces; con un ajuste adicional, el 82 %.

![Pronóstico de temperatura con su rango](outputs/figuras/tarea_f/vista_series_pronostico.png)

### Recomendaciones

1. Programar una visita de mantenimiento al sensor de nivel 803 y, mientras tanto, aplicar en tiempo real la regla de
   saltos sin lluvia, que por sí sola marca el 59 % de los minutos con código 151.
2. Comparar en el sitio la lluvia de la 367 con el pluviómetro de la 35, que comparten ubicación, y documentar el
   principio de medición de la lluvia en la estación meteorológica.
3. Declarar la zona horaria en los metadatos de cada estación, empezando por el piranómetro.
4. Enlazar la guía de códigos de calidad desde cada estación y aclarar el código 1504 del nivel, que la guía describe
   igual que el 1502.
5. Guardar la hora de llegada de cada dato, para medir la oportunidad.
6. Usar los modelos de temperatura, nivel y radiación como apoyo operativo, y no invertir en pronóstico de lluvia por
   estación sin datos de radar.

El tablero (`python dashboard/app.py`) muestra estos resultados en cuatro vistas: salud de la red, series con banderas
y pronóstico, tabla de anomalías y relaciones entre variables. La propuesta para llevar el pipeline a la nube está en
[`docs/propuesta_nube.md`](docs/propuesta_nube.md).

## Qué hay en el repositorio

| Parte | Dónde | Qué responde |
|---|---|---|
| Parte 1 | `parte1/` | Preguntas conceptuales 1.1 a 1.12 |
| A. Exploración | `scripts/eda.py`, `src/siata_qc/profiling.py` | Perfil, huecos, ciclos y consistencia entre estaciones |
| B. Pronóstico | `scripts/tarea_b.py`, `src/siata_qc/models.py` | Temperatura, nivel y radiación horarios a 1-24 h, y probabilidad de lluvia |
| C. Calidad | `scripts/tarea_c.py`, `src/siata_qc/qc_rules.py`, `src/siata_qc/anomalies.py` | Banderas por reglas y por métodos estadísticos, y comparación con la columna `calidad` |
| D. Relaciones | `scripts/tarea_d.py`, `src/siata_qc/relations.py` | Relaciones dentro y entre estaciones y una prueba de hipótesis lluvia-nivel |
| E. Producto | este README (resumen ejecutivo), [`docs/propuesta_nube.md`](docs/propuesta_nube.md), `scripts/pipeline.py`, `tests/` | Reproducibilidad, pruebas, propuesta en la nube y resumen ejecutivo |
| F. Tablero | `dashboard/app.py` | Salud de la red, series, anomalías y relaciones |
| Uso de IA | [`MANIFIESTO_IA.md`](MANIFIESTO_IA.md) | Qué se delegó y qué se verificó |

Las tablas derivadas quedan en `outputs/tablas/` y las figuras en `outputs/figuras/`, separadas por tarea.

## Datos

Los CSV originales **no están en el repositorio** y el código nunca los modifica: solo los lee. Para reproducir,
copie los cuatro archivos en `data/raw/`:

```
data/raw/Estacion_meteorologica_367_2025-12-01_2026-04-30.csv
data/raw/Estacion_nivel_803_2025-12-01_2026-04-30.csv
data/raw/Estacion_piranometro_6004_2025-12-01_2026-04-30.csv
data/raw/Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv
```

Lo que se deriva de ellos con valores observados (banderas por minuto, series horarias y pronósticos) se escribe
en `data/processed/` en formato parquet, que tampoco se publica. Solo se versionan resúmenes, métricas y figuras.

## Estaciones y fuentes externas

Los archivos no traen coordenadas ni diccionario. Se consultó el repositorio de datos de SIATA
(https://datos.siata.gov.co/), que el enunciado señala como fuente adicional: las tablas de estaciones y las guías
«Generalidades» de cada red (versión del 25 de noviembre de 2024) en los conjuntos
[Red pluviométrica](https://doi.org/10.83041/JSGPWD), [Red meteorológica](https://doi.org/10.83041/NXHIKW),
[Red de nivel](https://doi.org/10.83041/5ZOUUO) y [Red de piranómetros](https://doi.org/10.83041/BD6U2H).

| Estación | Nombre en el repositorio | Municipio | Distancia a la 35 |
|---|---|---|---|
| 35 pluviométrica | I.E. Joaquín Vallejo Arbeláez (red pluviométrica) | Medellín | 0 km |
| 367 meteorológica | Joaquín Vallejo - Meteorológica (red meteorológica) | Medellín | 0 km (misma coordenada) |
| 803 nivel | Q. La Aguadita - Colinas de Enciso | Medellín | 0,24 km (misma subcuenca, Q. Santa Elena) |
| 6004 piranómetro | Piranómetro Parque de las Aguas | Barbosa | 21,6 km |

Las coordenadas y las distancias salen de `outputs/tablas/tarea_a/ubicacion_estaciones.csv` y
`distancias_entre_estaciones.csv`. De las guías se tomaron las unidades (mm, cm y W/m²), la hora UTC del
piranómetro, los valores de relleno (-999 y -9999) y el significado publicado de cada código de calidad, que se
compara con lo inferido en `outputs/tablas/tarea_c/diccionario_codigos_inferido.csv`. Las guías no indican la marca
de los sensores. La estación 35 también aparece como pluviómetro, con su acumulado en mm, en los informes de
eventos de precipitación que SIATA publica en su sitio (por ejemplo el del
[19 de enero de 2026](https://siata.gov.co/reporte_eventos/3617-Informe_Evento_Precipitacion_(2026-01-19).pdf)).

## Instalación

Probado con Python 3.13.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

Todo en orden, con un solo comando (unos minutos; la Tarea B es la más lenta):

```bash
python scripts/pipeline.py
```

El orden es verificación de los CSV, exploración, Tarea C, Tarea B, Tarea D y capturas del tablero. Cada paso
lee lo que deja el anterior, así que también se puede correr uno solo, por ejemplo `python scripts/tarea_d.py`.

El tablero se abre con:

```bash
python dashboard/app.py
```

y queda en http://127.0.0.1:8050. Necesita que antes hayan corrido las Tareas B, C y D.

Las pruebas automáticas:

```bash
python -m pytest
```

## Supuestos que cambian resultados

Estos supuestos salen de los datos y de las guías públicas de SIATA, no de una confirmación del equipo. Cada uno está comentado en el código junto a la
línea que lo usa.

- **Hora del piranómetro:** el archivo se interpreta en UTC, como indica la guía de su red, y se pasa a hora local
  (UTC−5). En hora local habría radiación de noche en 39 882 minutos; en UTC no queda ninguno
  (`outputs/tablas/tarea_c/supuesto_hora_piranometro.csv`).
- **Banderas:** esquema propio en la columna `bandera_qc`: 0 bueno, 1 sospechoso, 2 malo y 9 faltante. No equivale a la
  columna `calidad` de SIATA, donde 1 es dato bueno.
- **Promedios horarios (Tarea B):** usan los minutos con bandera 0 o 1 en temperatura, radiación y lluvia, y sólo 0 en
  el nivel, porque el ascenso de unos 22 cm sin lluvia del 14 al 16 de marzo (código 151) contaminaría el
  entrenamiento. Piden al menos 45 minutos válidos por hora.
- **Intervalo del pronóstico (Tarea B):** se usa con ajuste conformal en las tres series, porque acerca la cobertura del
  intervalo del 80 % al valor nominal en todas (`outputs/tablas/tarea_b/cobertura_conformal.csv`).
- **Cortes de correlación (Tarea D):** 0,3 y 0,15 clasifican cada par como informativo, de ciclo diurno compartido o
  débil. Son cortes de lectura y no una prueba de significancia: con unas 3 600 horas casi cualquier correlación sale
  significativa, así que una prueba no separaría los pares.
- **Columna `calidad`:** el significado de cada código se infirió de los datos y se contrastó con las guías
  publicadas (`outputs/tablas/tarea_c/diccionario_codigos_inferido.csv`). Un dato es dudoso si su código no es 1 ni 2:
  el 2 es un dato confiable recuperado fuera de tiempo real.
- **Oportunidad:** los CSV no traen la hora de llegada de cada dato, así que ese indicador no se calcula y el
  tablero lo dice.
