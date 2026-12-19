"""Reglas deterministas de control de calidad (Tarea C1) y esquema de banderas (C5).

Cada regla recibe series en la malla regular de 1 min (salida de io.regularizar) y devuelve una
máscara booleana del mismo índice. Un NaN nunca dispara una regla: el faltante se marca aparte.

Esquema de banderas propio (columna `bandera_qc`): 0 bueno, 1 sospechoso, 2 malo, 9 faltante. No equivale a
la columna `calidad` de SIATA, donde 1 es dato bueno. Un dato sospechoso se conserva y se muestra; solo el
malo se excluye de los cálculos posteriores.
"""
from numpy import cos, sin, pi, radians, where
from pandas import Series, DataFrame

bueno, sospechoso, malo, faltante = 0, 1, 2, 9


def rango(s, minimo, maximo):
    """Fuera de [minimo, maximo] en las unidades de la serie."""
    return (s < minimo) | (s > maximo)


def salto(s, maximo):
    """Cambio absoluto entre minutos consecutivos mayor que `maximo` (unidades por minuto)."""
    return s.diff().abs() > maximo


def persistencia(s, minutos, excluir=()):
    """Mismo valor repetido durante `minutos` o más (valor congelado).

    `excluir` deja fuera valores que pueden repetirse legítimamente, como lluvia 0. Un NaN corta la
    racha, así que un hueco no se cuenta como valor congelado.
    """
    racha = s.groupby((s != s.shift()).cumsum()).transform('size')
    return (racha >= minutos) & s.notna() & ~s.isin(excluir)


def no_confirmado(lluvia, vecino, ventana='61min'):
    """Lluvia > 0 sin ninguna basculada del vecino en una ventana centrada.

    Formaliza la regla de pulsos: lluvia con valores plausibles que el pluviómetro vecino no registra.
    Con un vecino sin dato en toda la ventana no se puede confirmar ni negar, y la regla no dispara.
    """
    suma = vecino.rolling(ventana, center=True, min_periods=1).sum()
    return (lluvia > 0) & (suma == 0)


def coseno_cenital(indice_utc, lat, lon):
    """Coseno del ángulo cenital solar con las fórmulas de NOAA (Spencer, 1971).

    lat y lon en grados (lon negativa al oeste); el índice debe estar en UTC. Error del orden de un
    minuto en la hora solar, despreciable frente a los umbrales que se aplican.
    """
    g    = 2 * pi / 365 * (indice_utc.day_of_year - 1 + (indice_utc.hour - 12) / 24)
    ecu  = 229.18 * (7.5e-5 + 1.868e-3 * cos(g) - 3.2077e-2 * sin(g) - 1.4615e-2 * cos(2 * g) - 4.0849e-2 * sin(2 * g))
    dec  = (6.918e-3 - 0.399912 * cos(g) + 0.070257 * sin(g) - 6.758e-3 * cos(2 * g) + 9.07e-4 * sin(2 * g)
        - 2.697e-3 * cos(3 * g) + 1.48e-3 * sin(3 * g))
    hora = radians((indice_utc.hour * 60 + indice_utc.minute + ecu + 4 * lon) / 4 - 180)
    return Series(sin(radians(lat)) * sin(dec) + cos(radians(lat)) * cos(dec) * cos(hora), index=indice_utc)


def limites_bsrn(cosz, indice_utc):
    """Límites físicamente posibles y extremadamente raros de radiación global (BSRN).

    Long y Dutton (2002): máximo posible Sa·1,5·μ0^1,2 + 100 y extremadamente raro Sa·1,2·μ0^1,2 + 50,
    con Sa la constante solar corregida por la distancia Tierra-Sol (W/m²). Con el Sol bajo el
    horizonte μ0 se toma como 0.
    """
    sa = 1361 * (1 + 0.033 * cos(2 * pi * indice_utc.day_of_year / 365))
    mu = cosz.clip(lower=0)
    return DataFrame({'posible': sa * 1.5 * mu ** 1.2 + 100, 'raro': sa * 1.2 * mu ** 1.2 + 50}, index=cosz.index)


def banderas(serie, reglas):
    """Combina las reglas de una variable en bandera y motivo.

    `reglas` es {nombre: (máscara, nivel)}. La bandera es el nivel más alto que se dispara y el motivo
    lista todas las reglas disparadas, separadas por '; '. Un NaN recibe bandera 9.
    """
    marcas = DataFrame({n: m.fillna(False).astype(bool) for n, (m, _) in reglas.items()}, index=serie.index)
    nivel  = DataFrame({n: where(marcas[n], v, bueno) for n, (_, v) in reglas.items()}, index=serie.index)
    return DataFrame({
        'bandera_qc': nivel.max(axis=1).where(serie.notna(), faltante).astype(int),
        'motivo': (DataFrame(where(marcas, marcas.columns + '; ', ''), index=serie.index)
            .sum(axis=1)
            .str.rstrip('; ')
            .where(serie.notna(), 'faltante')),
    }, index=serie.index)
