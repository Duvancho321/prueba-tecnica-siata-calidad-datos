"""Perfilamiento y completitud temporal (Tarea A)."""
from pandas import DataFrame, Series, Timedelta, concat, date_range

from siata_qc.io import centinelas


def perfil(df, variables):
    """Una fila por variable: nulos, centinelas, percentiles, resolución y racha constante más larga.

    La resolución es el menor salto entre valores distintos (redondeados a 4 decimales para no
    contar el ruido de float32). La racha se mide en registros consecutivos del archivo crudo.
    """
    return DataFrame({c: {
        'tipo': str(df[c].dtype),
        'n': df[c].size,
        'nulos': df[c].isna().sum(),
        'centinelas': df[c].isin(centinelas).sum(),
        'min': df[c].min(),
        'p01': df[c].quantile(.01),
        'mediana': df[c].median(),
        'p99': df[c].quantile(.99),
        'max': df[c].max(),
        'pct_ceros': 100 * (df[c] == 0).mean(),
        'n_unicos': df[c].nunique(),
        'resolucion': Series(df[c].round(4).unique()).sort_values().diff().loc[lambda s: s > 0].min(),
        'racha_max': (r := df[c].groupby((df[c] != df[c].shift()).cumsum()).agg(['size', 'first'])
            .sort_values('size').iloc[-1])['size'],
        'valor_racha': r['first'],
    } for c in variables}).T


def indice(df, desde, hasta, freq='1min'):
    """Regularidad del índice temporal crudo frente a la malla nominal."""
    paso = df.index.to_series().diff().dropna()
    return {
        'registros': len(df),
        'esperados': len(date_range(desde, hasta, freq=freq)),
        'primero': df.index.min(),
        'ultimo': df.index.max(),
        'duplicados': df.index.duplicated().sum(),
        'monotono': df.index.is_monotonic_increasing,
        'con_segundos': (df.index.second != 0).sum(),
        'pasos_1min': (paso == Timedelta(freq)).sum(),
        'pasos_mayores': (paso > Timedelta(freq)).sum(),
        'paso_max': paso.max(),
    }


def huecos(reg, columnas):
    """Bloques consecutivos de minutos donde todas las `columnas` son NaN en la malla regular."""
    vacio  = reg[columnas].isna().all(axis=1)
    bloque = (vacio != vacio.shift()).cumsum()[vacio]
    return (vacio[vacio].groupby(bloque)
        .agg(inicio=lambda s: s.index.min(), fin=lambda s: s.index.max(), minutos='size')
        .reset_index(drop=True))


def completitud(reg, columna):
    """Fracción de minutos con dato por hora del día y por mes (malla regular)."""
    ok = reg[columna].notna()
    return ok.groupby(reg.index.hour).mean(), ok.groupby(reg.index.to_period('M')).mean()


def tabla_calidad(df, variables):
    """Frecuencia de cada código de calidad y estadísticos de cada variable dentro del código."""
    g   = df.groupby('calidad')
    est = g[variables].agg(['min', 'median', 'max'])
    return concat([g.size().rename('n'), (100 * g.size() / len(df)).rename('pct'),
                   est.set_axis([f'{v}_{e}' for v, e in est.columns], axis=1)], axis=1)


def ciclos(s):
    """Ciclo diurno (p25, mediana, p75 y media por hora), semanal y mensual.

    El semanal y el mensual usan la media de los promedios diarios: la mediana de una variable con
    muchos ceros (lluvia, radiación nocturna) es cero y no muestra el ciclo.
    """
    hora = (s.groupby(s.index.hour).quantile([.25, .5, .75]).unstack()
        .set_axis(['p25', 'mediana', 'p75'], axis=1)
        .assign(media=s.groupby(s.index.hour).mean()))
    dia  = s.resample('D').mean()
    return hora, dia.groupby(dia.index.dayofweek).mean(), s.resample('MS').mean()


def consistencia(df, reglas):
    """Cuenta registros que violan cada regla (expresión booleana de `DataFrame.eval`).

    Antes de evaluar se agrega la columna `hora` del índice para reglas como radiación nocturna.
    """
    d = df.assign(hora=df.index.hour)
    return Series({nombre: int(d.eval(expr).sum()) for nombre, expr in reglas.items()})
