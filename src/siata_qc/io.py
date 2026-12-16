"""Carga de los CSV y regularización del índice temporal.

Los archivos de data/raw/ nunca se modifican: toda transformación devuelve un DataFrame nuevo.
Unidades y zona horaria son supuestos reconstruidos en el EDA (docs/diccionario_variables.md).
"""
from pathlib import Path
from pandas import read_csv, date_range, Timedelta

raiz   = Path(__file__).resolve().parents[2]
crudos = raiz / 'data' / 'raw'
inicio = '2025-12-01 00:00'
fin    = '2026-04-30 23:59'

# desfase_h: horas a sumar para llevar el índice a hora local (UTC-5), inferido del ciclo diurno.
# unidades: supuestas a partir de rangos y resolución (no hay diccionario oficial); ver diccionario_variables.csv
estaciones = {
    'meteorologica': {'codigo': 367, 'desfase_h': 0,
                      'archivo': 'Estacion_meteorologica_367_2025-12-01_2026-04-30.csv',
                      'variables': ['h', 't', 'pr', 'vv', 'vv_max', 'dv', 'dv_max', 'p'],
                      'unidades': ['%', '°C', 'hPa', 'm/s', 'm/s', '° (de donde viene)', '° (de donde viene)',
                                   'mm por minuto (sin confirmar)']},
    'nivel': {'codigo': 803, 'desfase_h': 0,
              'archivo': 'Estacion_nivel_803_2025-12-01_2026-04-30.csv',
              'variables': ['nivel'], 'unidades': ['cm sobre cero de referencia']},
    'piranometro': {'codigo': 6004, 'desfase_h': -5,
                    'archivo': 'Estacion_piranometro_6004_2025-12-01_2026-04-30.csv',
                    'variables': ['radiacion'], 'unidades': ['W/m² (global horizontal)']},
    'pluviometrica': {'codigo': 35, 'desfase_h': 0,
                      'archivo': 'Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv',
                      'variables': ['p1', 'p2'], 'unidades': ['mm por minuto (0,254 mm por basculada)'] * 2},
}
centinelas = [-999, -9999]


def leer(nombre, carpeta=crudos, hora_local=False):
    """Lee un CSV tal como viene, con índice fecha_hora ordenado.

    hora_local=True aplica desfase_h de `estaciones` (solo cambia el índice, no los valores).
    """
    est = estaciones[nombre]
    df  = (read_csv(Path(carpeta) / est['archivo'], parse_dates=['fecha_hora'])
        .set_index('fecha_hora')
        .sort_index())
    return df.set_axis(df.index + Timedelta(hours=est['desfase_h'] if hora_local else 0))


def regularizar(df, freq='1min', desde=inicio, hasta=fin):
    """Malla regular de `freq` entre `desde` y `hasta`.

    Redondea hacia abajo al minuto (hay marcas con segundos), conserva el primer registro de cada
    minuto, reindexa (minuto sin registro = NaN) y convierte los centinelas en NaN. La columna
    calidad se conserva sin cambios para no perder la etiqueta débil.
    """
    variables = df.columns.difference(['codigo', 'calidad'])
    reg       = (df.set_axis(df.index.floor(freq))
        .loc[lambda d: ~d.index.duplicated()]
        .reindex(date_range(desde, hasta, freq=freq, name='fecha_hora')))
    reg[variables] = reg[variables].mask(reg[variables].isin(centinelas))
    return reg
