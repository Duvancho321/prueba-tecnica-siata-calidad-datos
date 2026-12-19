# 2.2 Indicadores [20 pts]

### 1.3

*Proponga tres (3) indicadores de calidad aplicables a los datos que SIATA publica. Para cada uno, complete la ficha técnica:*

*Criterios de la pregunta. Los indicadores deben ser medibles, automatizables, accionables y comparables entre variables y estaciones. Se penalizan indicadores redundantes entre sí (por ejemplo, dos formas de medir completitud). Los tres deben cubrir dimensiones distintas.*

**Respuesta**

**Indicador 1. Completitud temporal**

| Campo | Descripción |
| :---- | :---- |
| Nombre y dimensión de calidad | Completitud temporal. Dimensión: completitud. |
| Objetivo y pregunta que responde | ¿Qué fracción de los registros esperados llegó en el periodo? En un sistema de alerta temprana el dato faltante es el peor caso, porque no permite ni siquiera dudar. |
| Fórmula (con definición de cada término) | C = 100 × N_recibidos / N_esperados. N_esperados = duración del periodo / intervalo nominal de muestreo de la estación. N_recibidos = registros sin duplicar, con valor no nulo y distinto del valor de relleno, dentro del periodo. En el cálculo de tiempo real, un registro que llega más de 30 minutos tarde cuenta como no recibido. |
| Unidad de medida y periodicidad de cálculo | Porcentaje. Diario por estación y variable; mensual por red. |
| Fuente de datos y nivel de agregación | Tabla de datos (codigo, fecha_hora, valor) e inventario de estaciones con el intervalo nominal. Nivel estación y variable, agregado por red. |
| Umbrales de semáforo y su justificación | Aceptable ≥ 75 %; alerta 55–75 %; crítico < 55 %. Meta de la red: 90 %. El 75 % tiene un referente normativo en calidad del aire: el Protocolo de calidad del aire pide una captura de 75–80 % para sus promedios ([Manual de operación, sección 7.1.1](https://www.minambiente.gov.co/wp-content/uploads/2021/06/Protocolo_Calidad_del_Aire_-_Manual_Operacion.pdf)), y la OMM clasifica como normal una disponibilidad ≥ 80 % ([WDQMS, 2023](https://wmo.int/sites/default/files/2023-12/WDQMS_Concept_Functions_Santander.pdf)). El 55 % y la meta del 90 % son criterio experto propio. |
| Responsable y acción correctiva asociada | Mantenimiento en campo restablece la estación; telemetría revisa la transmisión si el hueco es de comunicación. Una estación en crítico genera una visita. |
| Limitaciones y posibles sesgos | Un hueco de una hora pesa igual en un día seco que en plena tormenta. Depende de conocer el intervalo nominal. No dice nada de si el dato recibido es correcto. |

**Indicador 2. Oportunidad de llegada**

| Campo | Descripción |
| :---- | :---- |
| Nombre y dimensión de calidad | Latencia de llegada. Dimensión: oportunidad. |
| Objetivo y pregunta que responde | ¿El dato llega a tiempo para emitir una alerta? |
| Fórmula (con definición de cada término) | latencia_i = t_ingesta_i − t_medición_i, donde t_ingesta es la hora en que el registro entra a la base de datos y t_medición la hora que marca el datalogger. Indicador = percentil 95 de las latencias del periodo. |
| Unidad de medida y periodicidad de cálculo | Minutos. Cada hora en operación; resumen diario por estación y mensual por red. |
| Fuente de datos y nivel de agregación | Registro de ingesta con la hora de llegada de cada dato. Nivel estación y variable. |
| Umbrales de semáforo y su justificación | Aceptable ≤ 5 min; alerta 5–15 min; crítico 15–30 min. Más de 30 min cuenta como "no llegó" y suma en completitud. Los extremos tienen respaldo: para pronóstico inmediato de precipitación la OMM fija una oportunidad meta de 5 min y un umbral de 30 min ([OSCAR, requisito 442](https://space.oscar.wmo.int/requirements/view/442)). Los 15 min son criterio propio. |
| Responsable y acción correctiva asociada | Telemetría y comunicaciones revisan enlace, módem y cola de transmisión; si persiste, mantenimiento. |
| Limitaciones y posibles sesgos | Exige relojes sincronizados en datalogger y servidor. Los datos que la estación guarda y reenvía cuando vuelve el enlace suben la latencia aunque el dato exista. No aplica a series históricas. |

**Indicador 3. Proporción de datos sospechosos o malos**

| Campo | Descripción |
| :---- | :---- |
| Nombre y dimensión de calidad | Porcentaje de datos con bandera de sospechoso o malo. Dimensión: validez. |
| Objetivo y pregunta que responde | ¿Qué fracción de los datos recibidos no pasó las pruebas de control de calidad? |
| Fórmula (con definición de cada término) | V = 100 × N_sospechoso_o_malo / N_recibidos. N_recibidos es el mismo de la completitud, así que los faltantes no entran aquí. |
| Unidad de medida y periodicidad de cálculo | Porcentaje. Diario por estación y variable; mensual por red. |
| Fuente de datos y nivel de agregación | Columna de bandera que produce la cadena de la pregunta 1.6. Nivel estación y variable. |
| Umbrales de semáforo y su justificación | Aceptable ≤ 2 %; alerta 2–10 %; crítico > 10 %. No se encontró una norma que fije estos valores; son criterio propio. Como referencia, el control de calidad de GHCN-Daily marcó el 0,24 % de los valores ([Durre et al., 2010](https://ncei.noaa.gov/pub/data/ghcn/daily/papers/durre-menne-etal2010.pdf)). En los datos de la Parte 2 el porcentaje de minutos con código de calidad dudoso (distinto de 1 y de 2, según las guías publicadas por SIATA) va de 0,05 % (estación 35) a 12,1 % (estación de nivel 803), que quedaría en crítico. Es el porcentaje de la columna `calidad` de SIATA, no el de las banderas propias de la Tarea C. |
| Responsable y acción correctiva asociada | Los analistas revisan los datos marcados; si la proporción sube varios días seguidos, el equipo de campo revisa el sensor. |
| Limitaciones y posibles sesgos | Depende de las reglas: unas reglas más estrictas suben el indicador sin que el dato empeore, por eso se reporta con la versión de las reglas. Un sensor con deriva lenta puede pasar todas las pruebas. |

Los tres indicadores miden dimensiones distintas. La regla de los 30 minutos conecta oportunidad con completitud, pero cada indicador responde una pregunta diferente: si el dato llegó, cuándo llegó y si pasó las pruebas.

### 1.4

*Para uno de los tres indicadores, escriba el pseudocódigo o la consulta (SQL o Python) que lo calcula sobre una tabla con columnas codigo, fecha_hora, valor y calidad, e indique cómo trataría las estaciones con intervalos de muestreo distintos.*

**Respuesta**

Se calcula la completitud diaria. La columna calidad no entra aquí: la usa el indicador de validez.

```python
from pandas import MultiIndex, Timedelta, cut, date_range, read_csv

ruta   = 'datos.csv'
inicio = '2025-12-01'
fin    = '2026-04-30'

df = (read_csv(ruta, parse_dates=['fecha_hora'])
    .drop_duplicates(['codigo', 'fecha_hora']))
df = df[df['valor'].notna() & (df['valor'] != -999)]

# intervalo nominal por estación: moda de las diferencias entre registros
paso = (df.sort_values('fecha_hora')
    .groupby('codigo')['fecha_hora']
    .agg(lambda s: s.diff().mode().iloc[0]))

# malla completa estación x día, para que los días sin datos cuenten como 0
df['dia']   = df['fecha_hora'].dt.floor('D')
malla       = MultiIndex.from_product([paso.index, date_range(inicio, fin, freq='D')], names=['codigo', 'dia'])
n_recibidos = df.groupby(['codigo', 'dia']).size().reindex(malla, fill_value=0)
n_esperados = Timedelta('1D') / malla.get_level_values('codigo').map(paso)
completitud = (100 * n_recibidos / n_esperados).clip(upper=100)

semaforo = cut(completitud, [0, 55, 75, 100.1], right=False, labels=['crítico', 'alerta', 'aceptable'])
```

El código no aplica la regla de los 30 minutos de tardanza de la ficha del indicador 1, porque la tabla no trae la hora de llegada. El porcentaje ya normaliza por el intervalo: una estación que mide cada minuto espera 1440 registros al día y una que mide cada cinco espera 288, pero ambas se comparan en la misma escala. El intervalo debería venir del inventario de estaciones; la moda de las diferencias es el respaldo cuando el inventario no lo tiene. Si una estación cambia de intervalo dentro del periodo, el cálculo se hace por tramos. Para comparar variables con resoluciones distintas, primero se agrega a la hora y se cuenta como válida una hora con al menos el 75 % de sus registros.
