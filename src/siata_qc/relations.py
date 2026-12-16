"""Relaciones dentro y entre estaciones (Tarea D)."""


def sin_ciclo(x):
    """Resta la media de cada hora del día dentro de su mes; sirve a Series y DataFrame con índice horario."""
    return x - x.groupby([x.index.month, x.index.hour]).transform('mean')


def con_menos_sin(anomalia, lluvia, rezagos):
    """Anomalía media k pasos después de un intervalo con lluvia menos la de uno seco, para cada k."""
    return [anomalia.shift(-k)[lluvia > 0].mean() - anomalia.shift(-k)[lluvia == 0].mean() for k in rezagos]
