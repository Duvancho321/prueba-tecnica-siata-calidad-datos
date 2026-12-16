# Prueba técnica SIATA: calidad de datos hidrometeorológicos

Solución de la evaluación técnica para el cargo de Científico de Datos (SIATA, diciembre de 2026). Trabaja con
cuatro estaciones entre el 1 de diciembre de 2025 y el 30 de abril de 2026, a resolución de un minuto:
meteorológica 367, nivel 803, piranómetro 6004 y pluviométrica 35.

## Qué hay en el repositorio

| Parte | Dónde | Qué responde |
|---|---|---|
| Parte 1 | `parte1/` | Preguntas conceptuales 1.1 a 1.12 |
| A. Exploración | `scripts/eda.py`, `src/siata_qc/profiling.py` | Perfil, huecos, ciclos y consistencia entre estaciones |
| B. Pronóstico | `scripts/tarea_b.py`, `src/siata_qc/models.py` | Temperatura, nivel y radiación horarios a 1-24 h, y probabilidad de lluvia |
| C. Calidad | `scripts/tarea_c.py`, `src/siata_qc/qc_rules.py`, `src/siata_qc/anomalies.py` | Banderas por reglas y por métodos estadísticos, y comparación con la columna `calidad` |
| D. Relaciones | `scripts/tarea_d.py`, `src/siata_qc/relations.py` | Relaciones dentro y entre estaciones y una prueba de hipótesis lluvia-nivel |
| E. Producto | este README, `scripts/pipeline.py`, `tests/` | Reproducibilidad, pruebas, propuesta en la nube y resumen ejecutivo |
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
