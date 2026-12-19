"""Preprocesamiento, modelos y métricas de pronóstico (Tarea B).

Todas las funciones reciben series horarias en hora local. La validación es de origen móvil: cada
pronóstico usa solo datos anteriores a su origen.
"""
from numpy import sin, cos, pi, sqrt, nan
from pandas import Series, DataFrame, concat
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import ElasticNetCV
from sklearn.model_selection import TimeSeriesSplit
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.exponential_smoothing.ets import ETSModel


def horaria(valor, bandera, agregacion='mean', min_validos=45, freq='1h', validas=(0, 1)):
    """Agrega a `freq` (1 h por defecto) con los minutos de bandera `validas`: por defecto bueno (0) y sospechoso (1).

    Quedan fuera el malo (2) y el faltante (9). Con validas=(0,) el sospechoso tampoco entra.

    Una hora con menos de `min_validos` minutos útiles queda NaN: así un hueco no se disfraza de
    calma (lluvia 0) ni de un promedio con pocos minutos.
    """
    util = valor.where(bandera.isin(validas))
    return util.resample(freq).agg(agregacion).where(util.resample(freq).count() >= min_validos)


def rellenar(y, limite=3):
    """Relleno solo para ajustar modelos que no aceptan NaN: lineal hasta `limite` horas y, el resto,
    con el valor de la misma hora del día anterior. Las métricas nunca se calculan sobre horas rellenas."""
    z = y.interpolate(limit=limite, limit_area='inside')
    for _ in range(14):
        z = z.fillna(z.shift(24))
    return z.bfill()


def ets(y, pasos, nivel=0.8):
    """ETS aditivo con ciclo diurno (24 h), sin tendencia; media e intervalo central."""
    ajuste = ETSModel(rellenar(y), error='add', trend=None, seasonal='add', seasonal_periods=24).fit(disp=False)
    pred   = ajuste.get_prediction(start=len(y), end=len(y) + pasos - 1).summary_frame(alpha=1 - nivel)
    return DataFrame({'media': pred['mean'].to_numpy(), 'inf': pred['pi_lower'].to_numpy(),
                      'sup': pred['pi_upper'].to_numpy()})


def ciclo_medio(y, ventana=28):
    """Ciclo diurno medio causal: para cada hora, la media de esa hora del día en los días anteriores.

    `ventana` son los días previos que entran; None usa todo el pasado (media acumulada). Nunca usa el propio
    día, así que el ciclo de un día de pronóstico se conoce en su origen (medianoche) y no hay fuga.
    """
    return y.groupby(y.index.hour).transform(
        lambda s: (s.shift(1).expanding(14) if ventana is None else s.shift(1).rolling(ventana, min_periods=ventana // 2)).mean())


def sarima(y, pasos, nivel=0.8, ajuste=None, orden=(1, 0, 0), estacional=(0, 1, 1, 24)):
    """SARIMA sencillo, por defecto (1,0,0)(0,1,1) con periodo 24; media e intervalo central.

    Con `ajuste` reutiliza los parámetros ya estimados y solo filtra la serie nueva (statsmodels apply), lo que
    permite pronosticar en cada origen sin reestimar. Devuelve el ajuste usado y el pronóstico.
    """
    modelo = SARIMAX(y, order=orden, seasonal_order=estacional).fit(disp=False) if ajuste is None else ajuste.apply(y)
    pred   = modelo.get_forecast(pasos)
    ic     = pred.conf_int(alpha=1 - nivel)
    return modelo, DataFrame({'media': pred.predicted_mean.to_numpy(), 'inf': ic.iloc[:, 0].to_numpy(),
                              'sup': ic.iloc[:, 1].to_numpy()})


def directa(y, exogenas=None, horizontes=range(1, 25)):
    """Tabla para un modelo directo con el horizonte como variable.

    Cada fila es (origen t, horizonte h): rezagos conocidos en t, el valor de la misma hora del día
    anterior al objetivo (t + h - 24, siempre conocido si h <= 24), la hora del objetivo en seno y
    coseno, y `exogenas` medidas en t. El objetivo es y(t + h).
    """
    base = DataFrame({'y0': y, 'y1': y.shift(1), 'y2': y.shift(2), 'y3': y.shift(3), 'm24': y.rolling(24).mean(),
                      **({} if exogenas is None else exogenas.to_dict('series'))})
    return concat([base.assign(
        h=h,
        ayer=y.shift(24 - h),
        hs=sin(2 * pi * (base.index.hour + h) / 24),
        hc=cos(2 * pi * (base.index.hour + h) / 24),
        objetivo=y.shift(-h),
        fecha_objetivo=base.index + h * base.index.freq) for h in horizontes])


def boosting_cuantil(x, y, cuantiles=(0.1, 0.5, 0.9), semilla=0):
    """Un HistGradientBoosting por cuantil; la mediana es el pronóstico puntual."""
    return {q: HistGradientBoostingRegressor(loss='quantile', quantile=q, max_iter=300, learning_rate=0.05,
                                             random_state=semilla).fit(x, y) for q in cuantiles}


def bosque_aleatorio(x, y, semilla=0):
    """Bosque aleatorio para la misma tabla directa del boosting.

    El intervalo se toma de los percentiles de las predicciones de cada árbol: refleja solo la variabilidad
    del modelo y no el ruido de la observación, así que se espera que quede angosto.
    """
    return RandomForestRegressor(n_estimators=200, min_samples_leaf=5, max_samples=0.5, n_jobs=-1,
                                 random_state=semilla).fit(x, y)


def elastic_net(x, y):
    """Elastic net con imputación por mediana y escalado; la penalización se elige con validación temporal.

    Las filas deben venir en orden de tiempo (TimeSeriesSplit lo supone). Solo da pronóstico puntual.
    """
    return make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                         ElasticNetCV(l1_ratio=[0.1, 0.5, 0.9], cv=TimeSeriesSplit(5), n_jobs=-1)).fit(x, y)


def escala_mase(y, m=24):
    """Error absoluto medio del naive estacional dentro del entrenamiento (Hyndman y Koehler, 2006)."""
    return (y - y.shift(m)).abs().mean()


def errores(real, pred, escala, inf=None, sup=None):
    """MAE, RMSE, MASE y, si hay intervalo, cobertura empírica y ancho medio."""
    ok = real.notna() & pred.notna()
    e  = real[ok] - pred[ok]
    return {
        'n': int(ok.sum()),
        'mae': e.abs().mean(),
        'rmse': sqrt((e ** 2).mean()),
        'mase': e.abs().mean() / escala,
        'cobertura': nan if inf is None else ((real[ok] >= inf[ok]) & (real[ok] <= sup[ok])).mean(),
        'ancho': nan if inf is None else (sup[ok] - inf[ok]).mean(),
    }


def conformal(real, inf, sup, origen, nivel=0.8, min_n=7):
    """Ensancha un intervalo por cuantiles con los errores de orígenes anteriores (CQR).

    Puntaje de no conformidad: max(inf - real, real - sup). Para cada origen se usa el cuantil
    `nivel` de los puntajes de los orígenes previos de la misma serie y horizonte, así que no hay
    fuga. Con menos de `min_n` orígenes previos devuelve NaN: no hay con qué calibrar.
    Romano, Patterson y Candès (2019), Conformalized Quantile Regression.
    """
    q = (DataFrame({'s': DataFrame([inf - real, real - sup]).max(), 'o': origen})
        .sort_values('o')['s']
        .expanding(min_n)
        .quantile(nivel)
        .shift(1)
        .reindex(real.index))
    return inf - q, sup + q
