"""Carga de los CSV y regularización del índice temporal.

Los archivos de data/raw/ nunca se modifican: toda transformación devuelve un DataFrame nuevo.
Las unidades y la zona horaria se contrastan con las guías «Generalidades» del repositorio de datos de SIATA
(https://datos.siata.gov.co/, conjuntos «Información de la Red ...», versión del 25 de noviembre de 2024).
La ubicación de cada estación sale de las tablas de estaciones de esos mismos conjuntos.
"""
from pathlib import Path
from pandas import read_csv, date_range, Timedelta

raiz   = Path(__file__).resolve().parents[2]
crudos = raiz / 'data' / 'raw'
inicio = '2025-12-01 00:00'
fin    = '2026-04-30 23:59'

# desfase_h: horas a sumar para llevar el índice a hora local (UTC-5). Se infirió del ciclo diurno y la guía
# de la red de piranómetros lo confirma: fecha_hora está en UTC.
# unidades: de las guías de cada red (mm, cm y W/m²); ver diccionario_variables.csv
estaciones = {
    'meteorologica': {'codigo': 367, 'desfase_h': 0,
                      'archivo': 'Estacion_meteorologica_367_2025-12-01_2026-04-30.csv',
                      'ubicacion': {'nombre': 'Joaquin Vallejo - Meteorologica', 'lat': 6.255245, 'lon': -75.542478,
                                    'municipio': 'Medellin', 'instalada': '2019-03-18'},
                      'variables': ['h', 't', 'pr', 'vv', 'vv_max', 'dv', 'dv_max', 'p'],
                      'unidades': ['%', '°C', 'hPa', 'm/s', 'm/s', '° (de donde viene)', '° (de donde viene)',
                                   'mm por minuto']},
    'nivel': {'codigo': 803, 'desfase_h': 0,
              'archivo': 'Estacion_nivel_803_2025-12-01_2026-04-30.csv',
              'ubicacion': {'nombre': 'Q. La Aguadita - Colinas De Enciso', 'lat': 6.25375, 'lon': -75.544067,
                            'municipio': 'Medellin', 'instalada': '2025-04-14'},
              'variables': ['nivel'], 'unidades': ['cm sobre cero de referencia']},
    'piranometro': {'codigo': 6004, 'desfase_h': -5,
                    'archivo': 'Estacion_piranometro_6004_2025-12-01_2026-04-30.csv',
                    'ubicacion': {'nombre': 'Piranometro Parque de las Aguas', 'lat': 6.406612, 'lon': -75.419344,
                                  'municipio': 'Barbosa', 'instalada': '2017-05-05'},
                    'variables': ['radiacion'], 'unidades': ['W/m² (global horizontal)']},
    'pluviometrica': {'codigo': 35, 'desfase_h': 0,
                      'archivo': 'Estacion_pluviometrica_35_2025-12-01_2026-04-30.csv',
                      'ubicacion': {'nombre': 'I.E Joaquin Vallejo Arbelaez', 'lat': 6.255245, 'lon': -75.542478,
                                    'municipio': 'Medellin', 'instalada': '2010-01-28'},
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
