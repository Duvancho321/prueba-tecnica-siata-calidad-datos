"""Detección estadística de anomalías (Tarea C2) y utilidades de comparación (C3).

Los métodos estadísticos solo proponen datos sospechosos: sin una causa física identificada no se
descarta ningún valor por ser raro.
"""
from pandas import Series, DataFrame
from statsmodels.tsa.seasonal import STL
from sklearn.ensemble import IsolationForest


def stl_mad(s, freq='10min', periodo=144, umbral=4.0):
    """Residuo de STL robusto sobre medias de `freq`, normalizado con la MAD.

    STL exige una serie sin huecos, así que los bloques vacíos se rellenan por interpolación lineal
    solo para ajustar y nunca se marcan. periodo=144 bloques de 10 min es el ciclo diurno. Un bloque
    con |z| > umbral marca todos sus minutos con dato.
    """
    agg   = s.resample(freq).mean()
    resid = STL(agg.interpolate(limit_direction='both'), period=periodo, robust=True).fit().resid
    z     = (resid - resid.median()) / (1.4826 * (resid - resid.median()).abs().median())
    marca = (z.abs() > umbral) & agg.notna()
    return Series(marca.reindex(s.index.floor(freq)).to_numpy(), index=s.index) & s.notna()


def bosque(x, contaminacion=0.005, semilla=0):
    """Isolation Forest sobre las filas completas de `x`; las filas con NaN quedan sin marcar.

    `contaminacion` fija la fracción marcada: es un supuesto del analista, no una propiedad de los
    datos, y por eso se reporta junto a la comparación con la columna calidad.
    """
    completo = x.dropna()
    marca    = IsolationForest(n_estimators=200, contamination=contaminacion, random_state=semilla).fit_predict(completo) == -1
    return Series(marca, index=completo.index).reindex(x.index, fill_value=False)


def eventos(mascara):
    """Bloques contiguos de minutos marcados: inicio, fin y duración en minutos."""
    bloque = (mascara != mascara.shift()).cumsum()[mascara]
    return (mascara.index[mascara].to_series()
        .groupby(bloque.to_numpy())
        .agg(inicio='min', fin='max', minutos='size')
        .reset_index(drop=True))


def metricas(pred, etiqueta):
    """Precisión, exhaustividad (recall) y F1 de `pred` frente a una etiqueta débil, en minutos."""
    vp, fp, fn = (pred & etiqueta).sum(), (pred & ~etiqueta).sum(), (~pred & etiqueta).sum()
    return {
        'marcados': int(pred.sum()),
        'etiqueta': int(etiqueta.sum()),
        'vp': int(vp),
        'fp': int(fp),
        'fn': int(fn),
        'precision': vp / (vp + fp) if vp + fp else float('nan'),
        'recall': vp / (vp + fn) if vp + fn else float('nan'),
        'f1': 2 * vp / (2 * vp + fp + fn) if vp + fp + fn else float('nan'),
    }
