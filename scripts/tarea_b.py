"""
Tarea B: modelado de series de tiempo con validación de origen móvil.

Variables: temperatura (367), nivel (803), radiación global (6004) y ocurrencia de lluvia (35).
Usa las banderas de la Tarea C (data/processed/), así que primero se corre scripts/tarea_c.py.
Escribe tablas en outputs/tablas/tarea_b/ y figuras en outputs/figuras/tarea_b/.
Ejecutar desde la raíz: python scripts/tarea_b.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión de la Tarea B.
    - [2026-12-19][Claude]: Figuras legibles y columna bandera_qc.
    - [2026-12-19][Claude]: Bosque de cuantiles pasa a boosting.
    - [2026-12-19][Claude]: Nivel sin sospechosos e intervalo final.
    - [2026-12-19][Claude]: SARIMA, bosque aleatorio y naive.
    - [2026-12-19][Claude]: Elastic net y estrategia de anomalías.
"""
from sys import path
from pathlib import Path
from numpy import sin, cos, pi, nan, arange, array, select, percentile
from matplotlib.dates import DayLocator, MonthLocator, num2date
from matplotlib.ticker import FuncFormatter
from matplotlib.pyplot import figure, rcParams
from pandas import DataFrame, Timedelta, Timestamp, concat, cut, read_parquet, date_range
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import adfuller, kpss, acf
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from siata_qc.models import (horaria, rellenar, ets, sarima, directa, boosting_cuantil, bosque_aleatorio, elastic_net,
                             ciclo_medio, escala_mase, errores, conformal)

#%% CONFIGURACIÓN
raiz      = Path(__file__).resolve().parents[1]
tablas    = raiz / 'outputs' / 'tablas' / 'tarea_b'
figs      = raiz / 'outputs' / 'figuras' / 'tarea_b'
procesado = raiz / 'data' / 'processed'
dpi       = 150
inicio_ev = Timestamp('2026-04-01')
origenes  = date_range(inicio_ev, '2026-04-30', freq='1D')
reajuste  = 7
pasos     = 24
nivel_pi  = 0.8
rcParams.update({'font.size': 10, 'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
                 'legend.frameon': False})
# nombres y colores de visualización: las claves de las series no se imprimen crudas
nom       = {'t [°C]': 'T [°C]', 'nivel [cm]': 'Nivel [cm]', 'radiacion [W/m²]': 'Radiación [W/m²]',
             'lluvia 35 [mm/h]': 'Lluvia 35 [mm/h]'}
col       = {'t [°C]': '#CC79A7', 'nivel [cm]': '#0072B2', 'radiacion [W/m²]': '#E69F00', 'lluvia 35 [mm/h]': '#009E73'}
nom_mod   = {'persistencia': 'Persistencia', 'naive_estacional': 'Naive estacional (valor de 24 h antes)',
             'ets': 'ETS', 'sarima': 'SARIMA', 'boosting': 'Boosting por cuantiles', 'rf': 'Bosque aleatorio',
             'boosting_cqr': 'Boosting con ajuste conformal', 'en': 'Elastic net', 'arima_anom': 'ARIMA',
             'boosting_anom': 'Boosting por cuantiles', 'rf_anom': 'Bosque aleatorio', 'en_anom': 'Elastic net',
             'pronostico': 'Modelo recomendado', 'pronostico_cqr': 'Modelo recomendado con ajuste conformal'}
col_mod   = {'persistencia': '#999999', 'naive_estacional': '#000000', 'ets': '#56B4E9', 'sarima': '#009E73',
             'boosting': '#D55E00', 'rf': '#CC79A7', 'boosting_cqr': '#E69F00', 'en': '#0072B2', 'arima_anom': '#009E73',
             'boosting_anom': '#D55E00', 'rf_anom': '#CC79A7', 'en_anom': '#0072B2'}
mk_mod    = {'persistencia': '', 'naive_estacional': '', 'ets': 'o', 'sarima': '^', 'boosting': 's', 'rf': 'D',
             'boosting_cqr': 'v', 'en': 'P', 'arima_anom': 'v', 'boosting_anom': 's', 'rf_anom': 'D', 'en_anom': 'P'}
meses     = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')
fmt_mes   = FuncFormatter(lambda x, _: f'{meses[num2date(x).month - 1]}\n{num2date(x).year}')
fmt_dia   = FuncFormatter(lambda x, _: f'{num2date(x).day}\n{meses[num2date(x).month - 1]}')
[d.mkdir(parents=True, exist_ok=True) for d in (tablas, figs)]

#%% PREPROCESAMIENTO (B1)
# banderas de la Tarea C: malo y faltante fuera; el sospechoso se conserva en temperatura y radiación, pero no en el nivel,
# donde incluye episodios como el ascenso de 22 cm sin lluvia del 14 al 16 de marzo (código 151) que contaminarían el entrenamiento. Agregación horaria: el
# minuto es más fino que cualquier decisión operativa con estas variables y reduce el ruido del
# sensor. El piranómetro pasa de UTC a hora local antes de agregar.
ban  = {e: read_parquet(procesado / f'banderas_{e}.parquet') for e in ('meteorologica', 'nivel', 'piranometro', 'pluviometrica')}
pirl = ban['piranometro'].set_axis(ban['piranometro'].index - Timedelta(hours=5))
y    = {
    't [°C]': horaria(ban['meteorologica']['t']['valor'], ban['meteorologica']['t']['bandera_qc']),
    'nivel [cm]': horaria(ban['nivel']['nivel']['valor'], ban['nivel']['nivel']['bandera_qc'], validas=(0,)),
    'radiacion [W/m²]': horaria(pirl['radiacion']['valor'], pirl['radiacion']['bandera_qc']),
}
lluvia_35  = concat([horaria(ban['pluviometrica'][c]['valor'], ban['pluviometrica'][c]['bandera_qc'], 'sum')
                     for c in ('p1', 'p2')], axis=1).max(axis=1, skipna=False)
lluvia_367 = horaria(ban['meteorologica']['p']['valor'], ban['meteorologica']['p']['bandera_qc'], 'sum')
h_met      = horaria(ban['meteorologica']['h']['valor'], ban['meteorologica']['h']['bandera_qc'])
pr_met     = horaria(ban['meteorologica']['pr']['valor'], ban['meteorologica']['pr']['bandera_qc'])
# malla horaria común en hora local: la radiación queda sin dato en sus 5 primeras horas
indice     = y['t [°C]'].index
y          = {k: s.reindex(indice) for k, s in y.items()}
DataFrame({k: {'horas': len(s), 'horas_nan': int(s.isna().sum()), 'pct_nan': round(100 * s.isna().mean(), 2)}
           for k, s in {**y, 'lluvia 35 [mm/h]': lluvia_35}.items()}).T.to_csv(tablas / 'preprocesamiento.csv')

#%% DESCOMPOSICIÓN, ESTACIONARIEDAD Y AUTOCORRELACIÓN (B2)
# STL y las pruebas necesitan series completas: se usa el relleno de models.rellenar y se reporta
# qué fracción es relleno. ADF (H0: raíz unitaria) y KPSS (H0: estacionaria) se leen juntas.
stl = {k: STL(rellenar(s), period=24, robust=True).fit() for k, s in y.items()}
(DataFrame([{
    'variable': k, 'serie': forma,
    'adf_p': adfuller(z, autolag='AIC')[1],
    'kpss_p': kpss(z, regression='c', nlags='auto')[1],
    'fuerza_estacional': max(0, 1 - stl[k].resid.var() / (stl[k].seasonal + stl[k].resid).var()),
    'fuerza_tendencia': max(0, 1 - stl[k].resid.var() / (stl[k].trend + stl[k].resid).var())}
    for k, s in y.items()
    for forma, z in (('original', rellenar(s)), ('sin ciclo diurno', rellenar(s) - stl[k].seasonal),
                     ('diferencia de 24 h', rellenar(s).diff(24).dropna()))])
    .round(4)
    .to_csv(tablas / 'estacionariedad.csv', index=False))

fig = figure(figsize=(12, 8))
gs  = fig.add_gridspec(4, 3, hspace=0.15, wspace=0.3)
for j, (k, r) in enumerate(stl.items()):
    axs = [fig.add_subplot(gs[0, j])]
    axs += [fig.add_subplot(gs[i, j], sharex=axs[0]) for i in range(1, 4)]
    [a.plot(c.index, c, lw=0.5, color=col[k]) for a, c in zip(axs, (y[k], r.trend, r.seasonal, r.resid))]
    axs[0].set_title(nom[k])
    [a.spines[['top', 'right']].set_visible(False) for a in axs]
    [a.tick_params(labelbottom=False) for a in axs[:3]]
    axs[3].xaxis.set_major_locator(MonthLocator())
    axs[3].xaxis.set_major_formatter(fmt_mes)
    if j == 0:
        [a.set_ylabel(n) for a, n in zip(axs, ('Observada', 'Tendencia', 'Ciclo diurno', 'Residuo'))]
fig.savefig(figs / 'stl_horario.png', dpi=dpi, bbox_inches='tight')

fig = figure(figsize=(10, 4))
gs  = fig.add_gridspec(1, 1)
ax  = fig.add_subplot(gs[0])
[ax.plot(arange(73), acf(rellenar(s), nlags=72), color=col[k], ls=ls, label=nom[k])
 for (k, s), ls in zip({**y, 'lluvia 35 [mm/h]': lluvia_35}.items(), ('-', '--', '-.', ':'))]
ax.axhline(0, color='#999999', lw=0.8)
ax.set(xlabel='Rezago [h]', ylabel='ACF [-]', xticks=range(0, 73, 12), title='Autocorrelación')
ax.spines[['top', 'right']].set_visible(False)
fig.legend(*ax.get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.97), ncol=4)
fig.savefig(figs / 'acf_horaria.png', dpi=dpi, bbox_inches='tight')

#%% PRONÓSTICO DE VARIABLES CONTINUAS CON ORIGEN MÓVIL (B3, B4, B5)
# cada origen es la medianoche de un día de abril; horizonte 1-24 h. ETS se reajusta en cada origen
# con las 4 semanas previas. SARIMA usa las mismas 4 semanas y reestima sus parámetros cada 7 orígenes; entre
# reajustes solo filtra la serie nueva. El boosting por cuantiles y el bosque aleatorio se reajustan cada 7
# orígenes con todo lo anterior (solo filas cuyo objetivo ya se conocía en el origen). Ningún modelo ve datos
# posteriores al origen. Elastic net se reajusta como el boosting.
# Segunda estrategia: se resta el ciclo diurno medio (móvil de 28 días en temperatura y radiación, acumulado en el
# nivel, cuyo ciclo es débil y ruidoso), se pronostica la anomalía y se le suma el ciclo de la hora pronosticada.
# Sobre la anomalía se usa un ARIMA(1,0,1) sin parte estacional y sin variables externas, porque estas habría que
# conocerlas en el futuro.
exo = {
    't [°C]': DataFrame({'h': h_met, 'pr': pr_met, 'dpr3': pr_met.diff(3)}),
    'nivel [cm]': DataFrame({'ll1': lluvia_35, 'll3': lluvia_35.rolling(3).sum(), 'll367_3': lluvia_367.rolling(3).sum()}),
    'radiacion [W/m²]': DataFrame({'h': h_met, 'll1': lluvia_35}),
}
ciclo = {k: ciclo_medio(s, None if k == 'nivel [cm]' else 28) for k, s in y.items()}
anom  = {k: s - ciclo[k] for k, s in y.items()}
pron  = []
for k, s in y.items():
    tab = directa(s, exo[k], range(1, pasos + 1))
    taa = directa(anom[k], exo[k], range(1, pasos + 1))
    xs  = tab.columns.difference(['objetivo', 'fecha_objetivo'])
    for i, o in enumerate(origenes):
        hist = s.loc[:o - Timedelta(hours=1)]
        real = s.loc[o:o + Timedelta(hours=pasos - 1)]
        if i % reajuste == 0:
            ent = tab.loc[(tab['fecha_objetivo'] < o) & tab['objetivo'].notna()]
            mod = boosting_cuantil(ent[xs], ent['objetivo'])
            ena = taa.loc[(taa['fecha_objetivo'] < o) & taa['objetivo'].notna()]
            rf  = bosque_aleatorio(ent[xs], ent['objetivo'])
            en  = elastic_net(ent.sort_values('fecha_objetivo')[xs], ent.sort_values('fecha_objetivo')['objetivo'])
            moa = boosting_cuantil(ena[xs], ena['objetivo'])
            rfa = bosque_aleatorio(ena[xs], ena['objetivo'])
            ea  = elastic_net(ena.sort_values('fecha_objetivo')[xs], ena.sort_values('fecha_objetivo')['objetivo'])
            sar = ari = None
        fila    = tab.loc[[o - Timedelta(hours=1)]].sort_values('h')
        e       = ets(hist.iloc[-28 * 24:], pasos, nivel_pi)
        sar, sa = sarima(hist.iloc[-28 * 24:], pasos, nivel_pi, sar)
        arb     = array([t.predict(fila[xs].to_numpy()) for t in rf.estimators_])
        fia     = taa.loc[[o - Timedelta(hours=1)]].sort_values('h')
        cic     = ciclo[k].loc[real.index].to_numpy()
        ari, ar = sarima(anom[k].loc[:o - Timedelta(hours=1)].iloc[-28 * 24:], pasos, nivel_pi, ari, (1, 0, 1), (0, 0, 0, 0))
        ara     = array([t.predict(fia[xs].to_numpy()) for t in rfa.estimators_])
        pron.append(DataFrame({
            'variable': k, 'origen': o, 'h': range(1, pasos + 1), 'fecha': real.index, 'real': real.to_numpy(),
            'persistencia': hist.iloc[-1],
            'naive_estacional': hist.iloc[-24:].to_numpy(),
            'ets': e['media'], 'ets_inf': e['inf'], 'ets_sup': e['sup'],
            'sarima': sa['media'], 'sarima_inf': sa['inf'], 'sarima_sup': sa['sup'],
            'rf': arb.mean(axis=0), 'rf_inf': percentile(arb, 10, axis=0), 'rf_sup': percentile(arb, 90, axis=0),
            'boosting': mod[0.5].predict(fila[xs]), 'boosting_inf': mod[0.1].predict(fila[xs]),
            'boosting_sup': mod[0.9].predict(fila[xs]),
            'en': en.predict(fila[xs]),
            'arima_anom': ar['media'] + cic, 'arima_anom_inf': ar['inf'] + cic, 'arima_anom_sup': ar['sup'] + cic,
            'boosting_anom': moa[0.5].predict(fia[xs]) + cic, 'boosting_anom_inf': moa[0.1].predict(fia[xs]) + cic,
            'boosting_anom_sup': moa[0.9].predict(fia[xs]) + cic,
            'rf_anom': ara.mean(axis=0) + cic, 'rf_anom_inf': percentile(ara, 10, axis=0) + cic,
            'rf_anom_sup': percentile(ara, 90, axis=0) + cic,
            'en_anom': ea.predict(fia[xs]) + cic}))
pron = concat(pron, ignore_index=True)
# la radiación no puede ser negativa: se recorta el pronóstico, no el dato
cols = [f'{m}{c}' for m in ('ets', 'sarima', 'boosting', 'rf', 'arima_anom', 'boosting_anom', 'rf_anom')
        for c in ('', '_inf', '_sup')] + ['en', 'en_anom']
pron.loc[pron['variable'] == 'radiacion [W/m²]', cols] = pron.loc[pron['variable'] == 'radiacion [W/m²]', cols].clip(lower=0)
# de noche la radiación es casi cero: en las horas cuyo ciclo medio es nulo, la estrategia de anomalías devolvería un
# intervalo de cientos de W/m² sin sentido físico. Se fija el pronóstico en cero y el límite superior en el percentil 90
# de la radiación nocturna del entrenamiento, que recoge el ruido del sensor
noche = (pron['variable'] == 'radiacion [W/m²]') & (ciclo['radiacion [W/m²]'].reindex(pron['fecha']).to_numpy() <= 1)
entr  = y['radiacion [W/m²]'].loc[:inicio_ev - Timedelta(hours=1)]
tol   = entr[ciclo['radiacion [W/m²]'].loc[:inicio_ev - Timedelta(hours=1)] <= 1].quantile(0.9)
pron.loc[noche, [c for c in cols if 'anom' in c and not c.endswith('_sup')]] = 0
pron.loc[noche, [c for c in cols if 'anom' in c and c.endswith('_sup')]] = tol
# CQR por serie y horizonte con orígenes previos. Los 7 primeros
# orígenes no tienen con qué calibrar, por eso la cobertura se compara en los orígenes 8 a 30.
cqr  = [conformal(g['real'], g['boosting_inf'], g['boosting_sup'], g['origen'], nivel_pi)
        for _, g in pron.groupby(['variable', 'h'])]
pron = pron.join(concat([DataFrame({'boosting_cqr_inf': lo, 'boosting_cqr_sup': hi}) for lo, hi in cqr]))
# modelo recomendado por variable (menor MASE con intervalo; ver README). El ajuste conformal (CQR) está pensado para
# regresión por cuantiles, así que solo se aplica cuando el recomendado es el boosting; SARIMA y ARIMA conservan su
# intervalo paramétrico. Los orígenes sin calibración previa conservan el intervalo sin ajuste.
rec   = {'t [°C]': 'boosting_anom', 'nivel [cm]': 'sarima', 'radiacion [W/m²]': 'arima_anom'}
cond  = [pron['variable'] == v for v in rec]
pron  = pron.assign(**{f'pronostico{c}': select(cond, [pron[f'{m}{c}'] for m in rec.values()], nan) for c in ('', '_inf', '_sup')})
cqr   = [conformal(g['real'], g['pronostico_inf'], g['pronostico_sup'], g['origen'], nivel_pi)
         for _, g in pron.groupby(['variable', 'h'])]
pron  = pron.join(concat([DataFrame({'pronostico_cqr_inf': lo, 'pronostico_cqr_sup': hi}) for lo, hi in cqr]))
usa_cqr = pron['pronostico_cqr_inf'].notna() & pron['variable'].map(rec).str.startswith('boosting')
pron['intervalo_inf'] = pron['pronostico_cqr_inf'].where(usa_cqr, pron['pronostico_inf'])
pron['intervalo_sup'] = pron['pronostico_cqr_sup'].where(usa_cqr, pron['pronostico_sup'])
pron.loc[pron['variable'] == 'radiacion [W/m²]', 'intervalo_inf'] = pron.loc[pron['variable'] == 'radiacion [W/m²]', 'intervalo_inf'].clip(lower=0)
pron.to_parquet(procesado / 'pronosticos_tarea_b.parquet', index=False)

escala = {k: escala_mase(s.loc[:inicio_ev - Timedelta(hours=1)]) for k, s in y.items()}
modelos = {'persistencia': (None, None), 'naive_estacional': (None, None), 'ets': ('ets_inf', 'ets_sup'),
           'sarima': ('sarima_inf', 'sarima_sup'), 'boosting': ('boosting_inf', 'boosting_sup'), 'rf': ('rf_inf', 'rf_sup'),
           'en': (None, None), 'arima_anom': ('arima_anom_inf', 'arima_anom_sup'),
           'boosting_anom': ('boosting_anom_inf', 'boosting_anom_sup'), 'rf_anom': ('rf_anom_inf', 'rf_anom_sup'),
           'en_anom': (None, None)}
met = DataFrame([{'variable': k, 'modelo': m,
                  'estrategia': 'anomalías + ciclo diurno' if m.endswith('_anom') else 'serie original', **errores(g['real'], g[m], escala[k],
                                                         None if lo is None else g[lo], None if hi is None else g[hi])}
                 for k, g in pron.groupby('variable') for m, (lo, hi) in modelos.items()])
met.round(3).to_csv(tablas / 'metricas_continuas.csv', index=False)
(DataFrame([{'variable': k, 'modelo': m, 'h': h, **errores(g['real'], g[m], escala[k])}
            for (k, h), g in pron.groupby(['variable', 'h']) for m in modelos])
    .round(3)
    .to_csv(tablas / 'metricas_por_horizonte.csv', index=False))

#%% LLUVIA: PROBABILIDAD DE OCURRENCIA (B3 para variable intermitente)
# la lluvia horaria en la 35 es cero en ~90 % de las horas: un error medio premiaría pronosticar
# siempre cero. Se pronostica la probabilidad de lluvia (>= 0,254 mm, una basculada) en la hora
# t + h, h = 1-6, y se evalúa con Brier frente a la climatología por hora del día.
ocurre = (lluvia_35 >= 0.254).astype(float).where(lluvia_35.notna())
base   = DataFrame({'ll1': lluvia_35, 'll3': lluvia_35.rolling(3).sum(), 'll367_3': lluvia_367.rolling(3).sum(),
                    'h': h_met, 'dh3': h_met.diff(3), 'dpr3': pr_met.diff(3)})
tab_ll = concat([base.assign(hor=k, hs=sin(2 * pi * (base.index.hour + k) / 24), hc=cos(2 * pi * (base.index.hour + k) / 24),
                             obj=ocurre.shift(-k), fecha_objetivo=base.index + Timedelta(hours=k)) for k in range(1, 7)])
x_ll   = ['ll1', 'll3', 'll367_3', 'h', 'dh3', 'dpr3', 'hor', 'hs', 'hc']
ent    = tab_ll.loc[(tab_ll['fecha_objetivo'] < inicio_ev)].dropna()
pru    = tab_ll.loc[(tab_ll.index >= inicio_ev)].dropna()
clima  = ent.groupby(ent['fecha_objetivo'].dt.hour)['obj'].mean()
prob   = DataFrame({
    'obs': pru['obj'].to_numpy(),
    'hor': pru['hor'].to_numpy(),
    'climatologia': clima.reindex(pru['fecha_objetivo'].dt.hour).to_numpy(),
    'persistencia': (pru['ll1'] >= 0.254).astype(float).to_numpy(),
    'logistica': LogisticRegression(max_iter=1000).fit(ent[x_ll], ent['obj']).predict_proba(pru[x_ll])[:, 1],
    'boosting': HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0)
        .fit(ent[x_ll], ent['obj']).predict_proba(pru[x_ll])[:, 1]})
brier = {m: ((prob[m] - prob['obs']) ** 2).mean() for m in ('climatologia', 'persistencia', 'logistica', 'boosting')}
(DataFrame({'brier': brier, 'bss_vs_climatologia': {m: 1 - b / brier['climatologia'] for m, b in brier.items()}})
    .assign(frecuencia_observada=prob['obs'].mean(), n=len(prob))
    .round(4)
    .to_csv(tablas / 'metricas_lluvia.csv'))
prob.to_parquet(procesado / 'probabilidades_lluvia.parquet', index=False)

#%% FIGURA: MASE POR HORIZONTE, SERIE ORIGINAL Y ANOMALÍAS
mh    = DataFrame([{'variable': k, 'modelo': m, 'h': h, 'mase': errores(g['real'], g[m], escala[k])['mase']}
                   for (k, h), g in pron.groupby(['variable', 'h']) for m in modelos])
filas = (('serie original', ['persistencia', 'naive_estacional', 'ets', 'sarima', 'boosting', 'rf', 'en']),
         ('anomalías + ciclo diurno', ['persistencia', 'naive_estacional', 'arima_anom', 'boosting_anom', 'rf_anom', 'en_anom']))
fig   = figure(figsize=(16, 7.5))
gs    = fig.add_gridspec(2, 3, wspace=0.2, hspace=0.35)
arr   = {}
for r, (est, ms_) in enumerate(filas):
    for j, k in enumerate(y):
        ax = fig.add_subplot(gs[r, j], sharey=arr.get(j))
        arr.setdefault(j, ax)
        [ax.plot(d['h'], d['mase'], color=col_mod[m], ls={'persistencia': ':', 'naive_estacional': '--'}.get(m, '-'),
                 marker=mk_mod[m], ms=3, label=nom_mod[m])
         for m, d in mh[(mh['variable'] == k) & mh['modelo'].isin(ms_)].groupby('modelo', sort=False)]
        ax.set(title=f'{nom[k]}, {est}', xticks=range(0, 25, 6), xlabel='Horizonte [h]' if r == 1 else '')
        ax.spines[['top', 'right']].set_visible(False)
        ax.set_ylabel('MASE [-]') if j == 0 else None
ley = {l: h for a in fig.axes for h, l in zip(*a.get_legend_handles_labels())}
fig.legend(ley.values(), ley.keys(), loc='lower center', bbox_to_anchor=(0.5, 0.95), ncol=8, fontsize=9)
fig.savefig(figs / 'mase_por_horizonte.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: CALIBRACIÓN (COBERTURA POR HORIZONTE Y DIAGRAMA DE FIABILIDAD DE LLUVIA)
cal = pron[pron['origen'] >= origenes[reajuste]]
cob = DataFrame([{'variable': k, 'modelo': m, 'h': h,
                  'cobertura': ((g['real'] >= g[f'{m}_inf']) & (g['real'] <= g[f'{m}_sup']))[g['real'].notna()].mean()}
                 for (k, h), g in cal.groupby(['variable', 'h'])
                 for m in ('ets', 'sarima', 'boosting', 'boosting_cqr', 'rf', 'pronostico', 'pronostico_cqr')])
(DataFrame([{'variable': k, 'modelo': m, **errores(g['real'], g[m.replace('_cqr', '')], escala[k],
                                                    g[f'{m}_inf'], g[f'{m}_sup'])}
            for k, g in cal.groupby('variable')
            for m in ('ets', 'sarima', 'boosting', 'boosting_cqr', 'rf', 'pronostico', 'pronostico_cqr')])
    .round(3)
    .to_csv(tablas / 'cobertura_conformal.csv', index=False))
cob.round(3).to_csv(tablas / 'cobertura_por_horizonte.csv', index=False)
fig = figure(figsize=(20, 3.6))
gs  = fig.add_gridspec(1, 4, wspace=0.25)
axs = [fig.add_subplot(gs[0])]
axs += [fig.add_subplot(gs[j], sharey=axs[0]) for j in (1, 2)]
for ax, k in zip(axs, y):
    [ax.plot(d['h'], d['cobertura'], color=col_mod[m], marker=mk_mod[m], ms=3, label=nom_mod[m])
     for m, d in cob[(cob['variable'] == k) & ~cob['modelo'].str.startswith('pronostico')].groupby('modelo', sort=False)]
    ax.axhline(nivel_pi, color='#999999', ls='--', lw=0.8)
    ax.set(xlabel='Horizonte [h]', title=nom[k], ylim=(0, 1), xticks=range(0, 25, 6))
    ax.spines[['top', 'right']].set_visible(False)
axs[0].set_ylabel('Cobertura del intervalo 80 % [-]')
ax  = fig.add_subplot(gs[3])
bins = [0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0]
fiab = {m: prob.groupby(cut(prob[m], bins, include_lowest=True), observed=True)[[m, 'obs']].mean()
        for m in ('logistica', 'boosting')}
[ax.plot(f[m], f['obs'], marker=mk, color=c, label=n) for (m, f), c, mk, n in
 zip(fiab.items(), ('#56B4E9', '#D55E00'), ('o', 's'), ('Logística', 'Boosting'))]
ax.plot([0, 1], [0, 1], color='#999999', ls='--', lw=0.8)
ax.set(xlabel='Probabilidad pronosticada [-]', ylabel='Frecuencia observada [-]', title='Lluvia 35, h = 1-6 h',
       xlim=(0, 1), ylim=(0, 1))
ax.spines[['top', 'right']].set_visible(False)
fig.legend(*axs[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.38, 0.95), ncol=5, fontsize=9)
ax.legend(loc='upper left')
fig.savefig(figs / 'calibracion.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: EJEMPLO DE PRONÓSTICO CON INTERVALO
fig = figure(figsize=(20, 3.6))
gs  = fig.add_gridspec(1, 3, wspace=0.2)
for j, k in enumerate(y):
    ax = fig.add_subplot(gs[j])
    d  = pron[(pron['variable'] == k) & (pron['origen'].isin(origenes[14:17]))]
    ax.plot(y[k].loc[origenes[14] - Timedelta(hours=24):origenes[17]], color='#000000', lw=1, label='Observado')
    for _, g in d.groupby('origen'):
        ax.plot(g['fecha'], g['pronostico'], color='#D55E00', lw=1)
        ax.fill_between(g['fecha'], g['intervalo_inf'], g['intervalo_sup'], color='#D55E00', alpha=0.2, lw=0)
        ax.plot(g['fecha'], g['ets'], color='#56B4E9', lw=1, ls='--')
    ax.set(title=nom[k])
    ax.xaxis.set_major_locator(DayLocator())
    ax.xaxis.set_major_formatter(fmt_dia)
    ax.spines[['top', 'right']].set_visible(False)
axs = fig.get_axes()
axs[0].plot([], [], color='#D55E00', label='Modelo recomendado (e intervalo del 80 %)')
axs[0].plot([], [], color='#56B4E9', ls='--', label='ETS')
fig.legend(*axs[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.95), ncol=3)
fig.savefig(figs / 'ejemplo_pronostico.png', dpi=dpi, bbox_inches='tight')
