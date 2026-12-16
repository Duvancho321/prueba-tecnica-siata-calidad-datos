# Prueba técnica SIATA: calidad de datos hidrometeorológicos

Solución de la evaluación técnica para el cargo de Científico de Datos (SIATA, diciembre de 2026).

> En construcción. El resumen ejecutivo (Parte 2) y las instrucciones finales se completan antes de la entrega.

## Estructura

| Carpeta | Contenido |
|---|---|
| `parte1/` | Respuestas de la Parte 1 en Markdown |
| `src/siata_qc/` | Paquete con carga, perfilamiento, reglas de calidad, anomalías, modelos y relaciones |
| `tests/` | Pruebas automáticas de las reglas de calidad |
| `scripts/` | Puntos de entrada (verificación de datos, pipeline completo) |
| `dashboard/` | Prototipo de dashboard (Streamlit) |
| `outputs/` | Tablas derivadas y figuras versionables |
| `data/raw/` | Datos originales (no se publican, ver abajo) |

## Datos

Los CSV originales **no están en el repositorio** (uso exclusivo de la prueba). Para reproducir, copie los cuatro archivos en `data/raw/`:

```
data/raw/Estacion_meteorologica_367_2025-12-01_2026-04-30.csv
data/raw/Estacion_nivel_803_2025-12-01_2026-04-30.csv
data/raw/Estacion_piranometro_6004_2025-12-01_2026-04-30.csv
data/raw/Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv
```

y verifique su integridad:

```bash
python scripts/verificar_datos.py
```

## Instalación

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Uso de IA

Ver [`MANIFIESTO_IA.md`](MANIFIESTO_IA.md).
