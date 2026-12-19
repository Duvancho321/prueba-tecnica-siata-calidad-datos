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
   nivel subió unos 22 cm sin que lloviera en ninguna de las dos estaciones pluviométricas. Un dato así puede disparar
   una alerta falsa o tapar una real.
2. **Los dos pluviómetros no coinciden en cantidad.** La 367 y la 35 coinciden en qué días llueve (correlación de
   rangos de 0,96 a escala diaria), pero la 367 acumula el 29 % de lo que acumula la 35. Con estos datos no se puede
   distinguir un problema de calibración de una diferencia real por la distancia entre las estaciones.
3. **El piranómetro parece registrar en hora UTC.** Leído como hora local, marcaría radiación de noche en 39 767
   minutos; leído como UTC, en ninguno. El archivo no declara la zona horaria.
4. **La columna de calidad de SIATA no tiene diccionario.** Además del 1 (dato bueno) hay 13 códigos, cuyo significado
   se infirió de los datos. En el nivel, las reglas automáticas de la Tarea C encuentran el 36 % de los minutos que
   SIATA marcó, y SIATA marcó el 56 % de lo que ellas encuentran. Sin un diccionario oficial no se puede saber cuántas
   de esas diferencias son errores de las reglas y cuántas del marcado original.
5. **No se puede medir si los datos llegan a tiempo.** Los archivos traen la hora de la medición pero no la de llegada
   al servidor, por lo que el indicador de oportunidad queda sin dato.

![Nivel 803 con sus banderas](outputs/figuras/tarea_f/vista_series_nivel.png)

### Qué tan bien se pueden pronosticar

Se probaron pronósticos de 1 a 24 horas, entrenando siempre sólo con datos anteriores al momento del pronóstico. Cada
modelo se comparó con la regla más simple: suponer que cada hora será igual a la misma hora del día anterior.

- **Temperatura, nivel y radiación:** el mejor modelo comete entre un 13 % y un 18 % menos error que esa regla. La
  mejora es moderada porque el ciclo diurno ya explica la mayor parte de la variación.
- **Lluvia:** el mejor modelo mejora apenas un 2,5 % a la probabilidad histórica de lluvia por hora. Con datos de una
  sola estación se gana casi nada; haría falta información de radar.

Cada pronóstico trae un rango probable. En la temperatura, el rango del 80 % contuvo el dato real el 73 % de las
veces; con un ajuste adicional, el 82 %.

![Pronóstico de temperatura con su rango](outputs/figuras/tarea_f/vista_series_pronostico.png)

### Recomendaciones

1. Programar una visita de mantenimiento al sensor de nivel 803 y, mientras tanto, aplicar en tiempo real la regla de
   saltos sin lluvia, que por sí sola marca el 59 % de los minutos con código 151.
2. Verificar la calibración del pluviómetro de la 367 contra la 35 y registrar la distancia entre ambas.
3. Declarar la zona horaria en los metadatos de cada estación, empezando por el piranómetro.
4. Publicar el diccionario de códigos de calidad.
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

Estos supuestos salen de los datos y no de una confirmación de SIATA. Cada uno está comentado en el código junto a la
línea que lo usa.

- **Hora del piranómetro:** el archivo se interpreta en UTC y se pasa a hora local (UTC−5). En hora local habría
  radiación de noche en 39 767 minutos; en UTC no queda ninguno (`outputs/tablas/tarea_c/supuesto_hora_piranometro.csv`).
- **Banderas:** 0 bueno, 1 sospechoso, 2 malo y 9 faltante. Los promedios horarios de la Tarea B usan los minutos
  con bandera 0 o 1 y piden al menos 45 minutos válidos.
- **Columna `calidad`:** el significado de cada código se infirió de los datos
  (`outputs/tablas/tarea_c/diccionario_codigos_inferido.csv`), con la confianza de cada inferencia.
- **Oportunidad:** los CSV no traen la hora de llegada de cada dato, así que ese indicador no se calcula y el
  tablero lo dice.
