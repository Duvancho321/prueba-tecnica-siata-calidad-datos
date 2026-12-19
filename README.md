# Prueba técnica SIATA: calidad de datos hidrometeorológicos

Solución de la evaluación técnica para el cargo de Científico de Datos (SIATA, diciembre de 2026). Trabaja con
cuatro estaciones entre el 1 de diciembre de 2025 y el 30 de abril de 2026, a resolución de un minuto:
meteorológica 367, nivel 803, piranómetro 6004 y pluviométrica 35.

## Resumen ejecutivo

Se analizaron cinco meses de datos por minuto de cuatro estaciones: la meteorológica 367, el nivel 803, el piranómetro
6004 y la pluviométrica 35. Todas las variables superan el 98 % de los minutos esperados: el problema no es la cantidad
de datos sino la confiabilidad de algunas mediciones.

<img src="outputs/figuras/tarea_f/vista_salud.png" alt="Salud de la red" width="480">

### Hallazgos, de mayor a menor importancia

1. **El sensor de nivel 803 necesita revisión.** El 16,4 % de sus minutos quedó marcado como sospechoso o malo. Hay
   saltos a 150-344 cm en días sin lluvia, que SIATA ya marcó con el código 151, y del 14 al 16 de marzo el nivel subió
   unos 22 cm sin lluvia en la 35 ni en la 367. Un dato así puede disparar una alerta falsa o tapar una real.
2. **La lluvia de la 367 y la de la 35 no coinciden en cantidad, aunque comparten sitio.** Coinciden en qué días llueve
   (correlación de rangos de 0,96 a escala diaria), pero la 367 acumula el 29 % de lo que acumula la 35. SIATA publica
   la misma coordenada para las dos. La 35 es un pluviómetro de cazoletas; la 367, una estación meteorológica cuya guía
   no indica cómo mide la lluvia. No se puede distinguir un problema de calibración de una diferencia entre métodos.
3. **El piranómetro registra en hora UTC, y el archivo no lo declara.** Leído como hora local, marcaría radiación de
   noche en 39 882 minutos; leído como UTC, en ninguno.
4. **Los archivos no traen diccionario de la columna de calidad, pero las guías de SIATA lo publican.** De 17
   interpretaciones inferidas de los datos, 12 coincidieron con la guía, 2 las complementó y 2 se corrigieron: el
   código 2 es un dato confiable, no dudoso. La guía no describe las reglas que asignan los códigos, así que no se sabe
   por qué las reglas de la Tarea C encuentran solo el 36 % de los minutos marcados por SIATA en el nivel.
5. **No se puede medir si los datos llegan a tiempo.** Los archivos no traen la hora de llegada al servidor.

<img src="outputs/figuras/tarea_f/vista_series_nivel.png" alt="Nivel 803 con sus banderas" width="480">

### Qué tan bien se pueden pronosticar

Se probaron pronósticos de 1 a 24 horas, entrenando sólo con datos anteriores al momento del pronóstico, y se
compararon con la regla más simple: suponer que cada hora será igual a la misma hora del día anterior.

- **Temperatura, nivel y radiación:** el mejor modelo comete entre un 6 % y un 19 % menos error que esa regla. La mejora
  es moderada, y en el nivel pequeña, porque el ciclo diurno ya explica casi toda la variación.
- **Lluvia:** el mejor modelo mejora apenas un 2,5 % a la probabilidad histórica de lluvia por hora; haría falta radar.

Cada pronóstico trae un intervalo del 80 %. En la temperatura contuvo el dato real el 73 % de las veces, y con un
ajuste adicional, el 82 %.

<img src="outputs/figuras/tarea_f/vista_series_pronostico.png" alt="Pronóstico de temperatura con su intervalo" width="480">

### Recomendaciones

1. Visitar el sensor de nivel 803 y, mientras tanto, aplicar en tiempo real la regla de saltos sin lluvia, que por sí
   sola marca el 59 % de los minutos con código 151.
2. Comparar en el sitio la lluvia de la 367 con el pluviómetro de la 35 y documentar cómo mide la lluvia la 367.
3. Declarar la zona horaria en los metadatos de cada estación, empezando por el piranómetro.
4. Enlazar la guía de códigos de calidad desde cada estación y aclarar el código 1504, descrito igual que el 1502.
5. Guardar la hora de llegada de cada dato, para medir la oportunidad.
6. Usar los modelos de temperatura, nivel y radiación como apoyo operativo, y no invertir en pronóstico de lluvia por
   estación sin datos de radar.

El tablero (`python dashboard/app.py`) tiene cuatro vistas: salud de la red, series, anomalías y relaciones. La propuesta
de nube está en [`docs/propuesta_nube.md`](docs/propuesta_nube.md).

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

## Tarea B: modelos y recomendación

Se compararon seis pronósticos de 1 a 24 h, con origen móvil en los 30 días de abril: dos referencias (persistencia y
naive estacional, el valor de 24 h antes), dos estadísticos (ETS y SARIMA(1,0,0)(0,1,1) con periodo 24) y dos de
aprendizaje automático con rezagos y variables de otras estaciones (boosting por cuantiles y bosque aleatorio). El MASE
es menor que 1 cuando el modelo supera al naive estacional del entrenamiento
(`outputs/tablas/tarea_b/metricas_continuas.csv`):

| Variable | Naive estacional | ETS | SARIMA | Boosting | Bosque aleatorio |
|---|---|---|---|---|---|
| Temperatura | 0,864 | 0,760 | 0,729 | **0,705** | 0,823 |
| Nivel | 0,642 | 0,927 | 0,654 | **0,602** | 0,634 |
| Radiación | 0,984 | 0,821 | **0,798** | 0,961 | 0,964 |

**Recomendación para operación:** boosting por cuantiles con ajuste conformal en temperatura y nivel, y SARIMA en
radiación. En el nivel la ventaja sobre el naive estacional es pequeña (6 %). Los intervalos del 80 % de ETS quedan
demasiado anchos (cobertura de 0,95 a 0,99) y los del bosque aleatorio demasiado angostos (0,55 a 0,67), porque estos
últimos solo miden la variabilidad entre árboles (`cobertura_conformal.csv`). SARIMA se reestima cada 7 orígenes y ETS
en cada uno; los dos usan las 4 semanas previas.

**Cuándo fallaría:**
- En otros meses: el periodo cubre solo diciembre a abril, y la relación lluvia-nivel y el ciclo diurno pueden cambiar.
- Si una falla del sensor entra al entrenamiento: el nivel depende de que las banderas excluyan episodios como el
  ascenso de 22 cm sin lluvia del 14 al 16 de marzo.
- En crecientes: la muestra no tiene eventos grandes de nivel, así que el modelo no aprendió a anticiparlos.
- Si falla la estación 35: el boosting del nivel usa su lluvia como principal variable externa.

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
