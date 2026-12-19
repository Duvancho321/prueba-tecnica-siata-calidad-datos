"""
Tarea A: análisis exploratorio de los cuatro archivos y comparativo.

Lee data/raw/ sin modificarlo y escribe tablas en outputs/tablas/tarea_a/ y figuras en
outputs/figuras/tarea_a/. Ejecutar desde la raíz: python scripts/eda.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión del EDA (Tarea A).
    - [2026-12-19][Claude]: Ubicación, distancias y calidad dudosa.
"""
from sys import path
from pathlib import Path
from numpy import radians, sin, cos, arcsin, sqrt
from pandas import Series, DataFrame, concat
from matplotlib.pyplot import figure, rcParams

path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from siata_qc.io import estaciones, inicio, fin, leer, regularizar
from siata_qc.profiling import perfil, indice, huecos, completitud, tabla_calidad, ciclos, consistencia

#%% CONFIGURACIÓN
raiz   = Path(__file__).resolve().parents[1]
tablas = raiz / 'outputs' / 'tablas' / 'tarea_a'
figs   = raiz / 'outputs' / 'figuras' / 'tarea_a'
dpi    = 150
rcParams.update({'font.size': 10, 'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})
[d.mkdir(parents=True, exist_ok=True) for d in (tablas, figs)]

# rangos plausibles para Medellín (~1500 m s. n. m.); supuestos documentados en outputs/tablas/tarea_a/diccionario_variables.csv
reglas = {
    'meteorologica': {
        'h fuera de [0, 100] %': 'h < 0 or h > 100',
        't fuera de [5, 35] °C': 't < 5 or t > 35',
        'pr fuera de [780, 850] hPa': 'pr < 780 or pr > 850',
        'vv > vv_max': 'vv > vv_max',
        'dv = 0 con vv > 0': 'dv == 0 and vv > 0',
        'dv o dv_max = 360': 'dv == 360 or dv_max == 360',
        'p > 0 con h < 70 %': 'p > 0 and h < 70',
    },
    'nivel': {
        'nivel < 0': 'nivel < 0',
        'nivel > 40 (máx. con calidad 1 = 36,2)': 'nivel > 40',
        'salto > 50 en 1 min': 'd_nivel > 50',
    },
    'piranometro': {
        'radiacion < 0 W/m²': 'radiacion < 0',
        'radiacion > 1361 W/m² (constante solar)': 'radiacion > 1361',
        'radiacion > 0 entre 00 y 10 h del archivo': 'hora < 10 and radiacion > 0',
    },
    'pluviometrica': {
        'p1 != p2': 'p1 != p2',
        'p1 > 0 con p2 = 0': 'p1 > 0 and p2 == 0',
        'p2 > 0 con p1 = 0': 'p2 > 0 and p1 == 0',
        'p1 o p2 < 0': 'p1 < 0 or p2 < 0',
    },
}

#%% PERFILAMIENTO, COMPLETITUD, CALIDAD Y CONSISTENCIA POR ESTACIÓN
crudo   = {n: leer(n) for n in estaciones}
reg     = {n: regularizar(df) for n, df in crudo.items()}
comp_h  = {}
comp_m  = {}
resumen = {}
viol    = {}
for n, df in crudo.items():
    var = estaciones[n]['variables']
    perfil(df, var).to_csv(tablas / f'perfil_{n}.csv')
    tabla_calidad(df, var).round(3).to_csv(tablas / f'calidad_{n}.csv')
    (hu := huecos(reg[n], var)).to_csv(tablas / f'huecos_{n}.csv', index=False)
    comp_h[n], comp_m[n] = completitud(reg[n], var[0])
    viol[n] = consistencia(df.assign(d_nivel=df['nivel'].diff().abs()) if n == 'nivel' else df, reglas[n])
    resumen[n] = {**indice(df, inicio, fin),
                  'minutos_sin_dato': int(reg[n][var].isna().all(axis=1).sum()),
                  'completitud_pct': 100 * reg[n][var].notna().all(axis=1).mean(),
                  'n_huecos': len(hu),
                  'hueco_max_min': hu['minutos'].max() if len(hu) else 0,
                  'calidad_distinta_de_1_pct': 100 * (df['calidad'] != 1).mean(),
                  'calidad_dudosa_pct': 100 * (~df['calidad'].isin([1, 2])).mean(),
                  'codigos_calidad': ' '.join(map(str, sorted(df['calidad'].unique())))}

DataFrame(resumen).T.to_csv(tablas / 'resumen_indice_completitud.csv')

# ubicación pública de cada estación (repositorio de datos de SIATA) y distancia entre pares: gran círculo
# con radio medio de la Tierra de 6371 km
ubic = DataFrame({n: {'codigo': e['codigo'], **e['ubicacion']} for n, e in estaciones.items()}).T
ubic.to_csv(tablas / 'ubicacion_estaciones.csv', index_label='estacion')
(DataFrame([{'estacion_a': a, 'estacion_b': b, 'distancia_km': 2 * 6371 * arcsin(sqrt(
        sin(radians(ubic.loc[b, 'lat'] - ubic.loc[a, 'lat']) / 2) ** 2
        + cos(radians(ubic.loc[a, 'lat'])) * cos(radians(ubic.loc[b, 'lat']))
        * sin(radians(ubic.loc[b, 'lon'] - ubic.loc[a, 'lon']) / 2) ** 2))}
        for i, a in enumerate(ubic.index) for b in ubic.index[i + 1:]])
    .round(3)
    .to_csv(tablas / 'distancias_entre_estaciones.csv', index=False))
(concat([perfil(crudo[n], est['variables']).assign(estacion=n, codigo=est['codigo'], unidad_supuesta=est['unidades'])
         for n, est in estaciones.items()])
    .rename_axis('variable')
    [['estacion', 'codigo', 'unidad_supuesta', 'min', 'max', 'resolucion', 'pct_ceros']]
    .to_csv(tablas / 'diccionario_variables.csv'))

# minutos sin dato en dos estaciones a la vez: una falla común apunta a comunicación o adquisición compartida
vacio = DataFrame({n: r[estaciones[n]['variables']].isna().all(axis=1) for n, r in reg.items()})
DataFrame({a: {b: int((vacio[a] & vacio[b]).sum()) for b in vacio} for a in vacio}).to_csv(tablas / 'huecos_simultaneos.csv')
DataFrame(comp_h).mul(100).round(3).rename_axis('hora').to_csv(tablas / 'completitud_por_hora.csv')
DataFrame(comp_m).mul(100).round(3).rename_axis('mes').to_csv(tablas / 'completitud_por_mes.csv')
(concat({n: v for n, v in viol.items()}, names=['estacion', 'regla'])
    .rename('registros')
    .to_frame()
    .assign(pct=lambda d: 100 * d['registros'] / [len(crudo[e]) for e in d.index.get_level_values(0)])
    .round(4)
    .to_csv(tablas / 'consistencia.csv'))

#%% CICLOS Y TENDENCIA (hora del archivo; el piranómetro también en hora local supuesta)
series = {
    'Temperatura [°C]': reg['meteorologica']['t'],
    'Radiación, hora del archivo [W/m²]': reg['piranometro']['radiacion'],
    'Radiación, hora local supuesta [W/m²]': regularizar(leer('piranometro', hora_local=True))['radiacion'],
    'Nivel, calidad 1 [cm]': reg['nivel']['nivel'].where(reg['nivel']['calidad'] == 1),
    'Precipitación p1 [mm/h]': reg['pluviometrica']['p1'].resample('h').sum(min_count=1),
}
cic = {k: ciclos(s) for k, s in series.items()}
concat({k: c[0] for k, c in cic.items()}).round(3).to_csv(tablas / 'ciclo_diurno.csv')
concat({k: c[1] for k, c in cic.items()}, axis=1).round(3).rename_axis('dia_semana').to_csv(tablas / 'ciclo_semanal.csv')
concat({k: c[2] for k, c in cic.items()}, axis=1).round(3).to_csv(tablas / 'media_mensual.csv')
# lluvia: la mediana horaria es 0, el pico se toma de la media
(Series({k: c[0]['media' if 'Precipitación' in k else 'mediana'].idxmax() for k, c in cic.items()} |
        {'Temperatura mínima [°C]': cic['Temperatura [°C]'][0]['mediana'].idxmin()})
    .rename('hora_del_pico')
    .to_csv(tablas / 'hora_pico_ciclo_diurno.csv'))

#%% PRECIPITACIÓN: METEOROLÓGICA 367 FRENTE A PLUVIOMÉTRICA 35 (totales diarios)
lluvia = concat([reg['meteorologica']['p'].resample('D').sum(min_count=1).rename('p_367'),
                 reg['pluviometrica'][['p1', 'p2']].resample('D').sum(min_count=1).add_suffix('_35')], axis=1)
lluvia.round(3).to_csv(tablas / 'lluvia_diaria_367_vs_35.csv')
DataFrame({'total_mm': lluvia.sum(),
           'dias_con_lluvia': (lluvia > 0).sum(),
           'r_pearson_vs_p1_35': lluvia.corr()['p1_35'],
           'r_spearman_vs_p1_35': lluvia.corr('spearman')['p1_35']}).round(3).to_csv(tablas / 'lluvia_resumen.csv')

#%% FIGURA: COMPLETITUD POR HORA Y MES
fig = figure(figsize=(12, 4.5))
ax  = fig.add_gridspec(1, 2, wspace=.25).subplots()
DataFrame(comp_h).mul(100).plot(ax=ax[0], lw=1.4)
DataFrame(comp_m).mul(100).set_axis(DataFrame(comp_m).index.strftime('%b')).plot.bar(ax=ax[1], rot=0, width=.8)
[(a.spines[['top', 'right']].set_visible(False), a.set_ylabel('Completitud [%]'), a.legend(frameon=False, fontsize=8)) for a in ax]
ax[0].set_title('Por hora del día (hora del archivo)')
ax[1].set_title('Por mes')
ax[1].set_ylim(98, 100.2)
fig.savefig(figs / 'completitud_hora_mes.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: SERIES DIARIAS CON REGISTROS DE CALIDAD DISTINTA DE 1
paneles = [('meteorologica', 't', 'Temperatura [°C]'), ('nivel', 'nivel', 'Nivel [cm]'),
           ('piranometro', 'radiacion', 'Radiación [W/m²]'), ('pluviometrica', 'p1', 'p1 [mm/min]')]
fig = figure(figsize=(12, 11))
ax  = fig.add_gridspec(4, 1, hspace=.35).subplots(sharex=True)
for a, (n, c, titulo) in zip(ax, paneles):
    a.plot(reg[n].index, reg[n][c], lw=.3, color='0.35', label='Calidad 1')
    [a.scatter(g.index, g[c], s=3, label=f'Calidad {k}', zorder=3) for k, g in crudo[n].groupby('calidad') if k != 1]
    a.spines[['top', 'right']].set_visible(False)
    a.set_title(f'{titulo}, estación {estaciones[n]["codigo"]}')
    a.legend(frameon=False, fontsize=7, loc='upper left', bbox_to_anchor=(1, 1), markerscale=3)
fig.savefig(figs / 'series_y_codigos_calidad.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: CICLO DIURNO (mediana e IQR)
fig = figure(figsize=(10, 9))
ax  = fig.add_gridspec(3, 2, hspace=.45, wspace=.25).subplots(sharex=True).ravel()
for a, (k, c) in zip(ax, cic.items()):
    a.fill_between(c[0].index, c[0]['p25'], c[0]['p75'], color='C0', alpha=.25, lw=0, label='IQR')
    a.plot(c[0].index, c[0]['mediana'], color='C0', lw=1.6, label='Mediana')
    a.plot(c[0].index, c[0]['media'], color='C3', lw=1, ls='--', label='Media')
    a.spines[['top', 'right']].set_visible(False)
    a.set_title(k)
    a.set_xticks(range(0, 24, 3), [f'{h:02d}:00' for h in range(0, 24, 3)], fontsize=8)
ax[0].legend(frameon=False, fontsize=8)
ax[-1].set_visible(False)
fig.savefig(figs / 'ciclo_diurno.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: SALTOS DE NIVEL SIN LLUVIA
ventanas = [('2025-12-02', '2025-12-05'), ('2026-03-09', '2026-03-16')]
fig      = figure(figsize=(12, 7))
ax       = fig.add_gridspec(2, 1, hspace=.35).subplots()
for a, (i, f) in zip(ax, ventanas):
    v  = crudo['nivel'].loc[i:f]
    a2 = a.twinx()
    a2.bar(reg['pluviometrica'].loc[i:f].resample('h').sum().index, reg['pluviometrica']['p1'].loc[i:f].resample('h').sum(),
           width=1 / 24, color='C0', alpha=.4, label='p1 estación 35 [mm/h]')
    [a.scatter(g.index, g['nivel'], s=2, label=f'Calidad {k}') for k, g in v.groupby('calidad')]
    a.spines[['top']].set_visible(False)
    a2.spines[['top']].set_visible(False)
    a.set_ylabel('Nivel [cm]')
    a2.set_ylabel('p1 [mm/h]')
    a.legend(frameon=False, fontsize=8, markerscale=4, loc='upper left')
    a2.legend(frameon=False, fontsize=8, loc='upper right')
fig.savefig(figs / 'nivel_saltos_sin_lluvia.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: LLUVIA DIARIA 367 FRENTE A 35
fig = figure(figsize=(5.5, 5.5))
ax  = fig.add_subplot()
ax.scatter(lluvia['p1_35'], lluvia['p_367'], s=12)
ax.plot([0, lluvia['p1_35'].max()], [0, lluvia['p1_35'].max()], color='0.5', lw=1, ls='--', label='1:1')
ax.spines[['top', 'right']].set_visible(False)
ax.set_xlabel('p1, estación 35 [mm/día]')
ax.set_ylabel('p, estación 367 [unidad supuesta mm/día]')
ax.legend(frameon=False)
fig.savefig(figs / 'lluvia_diaria_367_vs_35.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: DISTRIBUCIÓN DE CADA VARIABLE (calidad 1 frente a otros códigos)
var = [(n, v) for n in estaciones for v in estaciones[n]['variables']]
fig = figure(figsize=(12, 10))
ax  = fig.add_gridspec(4, 3, hspace=.5, wspace=.3).subplots().ravel()
for a, (n, v) in zip(ax, var):
    s = crudo[n][v].where(crudo[n][v] > -900)
    a.hist([s[crudo[n]['calidad'] == 1].dropna(), s[crudo[n]['calidad'] != 1].dropna()], bins=50, log=True,
           label=['Calidad 1', 'Otros códigos'], histtype='stepfilled', alpha=.6)
    a.spines[['top', 'right']].set_visible(False)
    a.set_title(f'{v} ({estaciones[n]["codigo"]})')
ax[0].legend(frameon=False, fontsize=8)
ax[-1].set_visible(False)
fig.savefig(figs / 'distribuciones.png', dpi=dpi, bbox_inches='tight')
