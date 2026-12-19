"""
Tarea D: relaciones entre variables dentro y entre estaciones.

Compara cada par en tres formas (original, sin ciclo diurno y primera diferencia) para separar la
correlación que solo comparte el ciclo del Sol de la que aporta información. Usa Spearman,
información mutua y correlación cruzada con rezagos, y prueba una hipótesis: el nivel en la 803
sube cuando llueve en la 35 o la 367.
Usa las banderas de la Tarea C (data/processed/). Ejecutar desde la raíz: python scripts/tarea_d.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión de la Tarea D.
    - [2026-12-16][Claude]: Funciones movidas a relations.py.
    - [2026-12-19][Claude]: Columna bandera pasa a bandera_qc.
    - [2026-12-19][Claude]: Ciclo diario pasa a ciclo diurno.
    - [2026-12-19][Claude]: Figura lluvia-nivel con una banda por serie.
    - [2026-12-19][Claude]: Eventos de lluvia y respuesta del nivel.
    - [2026-12-19][Claude]: Textos de la banda nula más claros.
    - [2026-12-19][Claude]: Banda del color de cada serie.
"""
from sys import path
from pathlib import Path
from numpy import sin, cos, radians, arange
from numpy.random import default_rng
from pandas import DataFrame, Timedelta, concat, read_parquet
from matplotlib.pyplot import figure, rcParams
from sklearn.feature_selection import mutual_info_regression

path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from siata_qc.models import horaria
from siata_qc.relations import con_menos_sin, sin_ciclo

#%% CONFIGURACIÓN
raiz      = Path(__file__).resolve().parents[1]
tablas    = raiz / 'outputs' / 'tablas' / 'tarea_d'
figs      = raiz / 'outputs' / 'figuras' / 'tarea_d'
procesado = raiz / 'data' / 'processed'
dpi       = 150
rezagos   = range(-4, 13)
n_perm    = 500
semilla   = 0
rcParams.update({'font.size': 10, 'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
                 'legend.frameon': False})
[d.mkdir(parents=True, exist_ok=True) for d in (tablas, figs)]

#%% SERIES HORARIAS COMUNES (hora local)
ban  = {e: read_parquet(procesado / f'banderas_{e}.parquet') for e in ('meteorologica', 'nivel', 'piranometro', 'pluviometrica')}
met  = ban['meteorologica']
pirl = ban['piranometro'].set_axis(ban['piranometro'].index - Timedelta(hours=5))
# el viento es circular: se promedian componentes u, v (de dónde sopla, convención meteorológica)
ang  = radians(met['dv']['valor'])
b_uv = met[[('vv', 'bandera_qc'), ('dv', 'bandera_qc')]].max(axis=1)
# nivel solo con bandera 0: el episodio del 14-16 de marzo (meseta de ~22 cm sin lluvia, calidad 151
# y sospechoso en la Tarea C) dominaría cualquier relación con la lluvia
b_n  = ban['nivel']['nivel']['bandera_qc'].replace(1, 2)
x    = DataFrame({
    't [°C]': horaria(met['t']['valor'], met['t']['bandera_qc']),
    'h [%]': horaria(met['h']['valor'], met['h']['bandera_qc']),
    'pr [hPa]': horaria(met['pr']['valor'], met['pr']['bandera_qc']),
    'u [m/s]': horaria(-met['vv']['valor'] * sin(ang), b_uv),
    'v [m/s]': horaria(-met['vv']['valor'] * cos(ang), b_uv),
    'radiacion [W/m²]': horaria(pirl['radiacion']['valor'], pirl['radiacion']['bandera_qc']),
    'lluvia 367 [mm]': horaria(met['p']['valor'], met['p']['bandera_qc'], 'sum'),
    'lluvia 35 [mm]': concat([horaria(ban['pluviometrica'][c]['valor'], ban['pluviometrica'][c]['bandera_qc'], 'sum')
                              for c in ('p1', 'p2')], axis=1).max(axis=1, skipna=False),
    'nivel [cm]': horaria(ban['nivel']['nivel']['valor'], b_n)})
x    = x.loc[x['t [°C]'].index[0]:x['t [°C]'].index[-1]]

#%% TRES FORMAS DE CADA SERIE (D1, D3)
# sin ciclo diurno: se resta la media de cada hora del día dentro de su mes, que sigue los cambios
# lentos de amplitud (la radiación de diciembre no es la de abril) sin modelos que rellenen huecos
# la lluvia no se transforma: restarle la media horaria rompe los empates en cero y ordena las horas
# secas por la hora del día, lo que fabrica correlación entre las dos estaciones (0,66 → 0,92)
llu    = [c for c in x if 'lluvia' in c]
formas = {
    'original': x,
    'sin ciclo diurno': sin_ciclo(x).assign(**x[llu]),
    'primera diferencia': x.diff()}
spear  = {f: z.corr(method='spearman', min_periods=500) for f, z in formas.items()}
[s.round(3).to_csv(tablas / f"spearman_{f.replace(' ', '_')}.csv") for f, s in spear.items()]

#%% INFORMACIÓN MUTUA Y CLASIFICACIÓN DE PARES (D3, D4)
# la información mutua capta dependencia no monótona; se calcula sin ciclo diurno para no medir otra
# vez el Sol. No se calcula con lluvia: el estimador por vecinos se infla con miles de ceros empatados
z      = formas['sin ciclo diurno']
pares  = [(a, b) for i, a in enumerate(x) for b in list(x)[i + 1:]]
mi     = {(a, b): float('nan') if 'lluvia' in a + b else
          mutual_info_regression(z[[a, b]].dropna()[[a]], z[[a, b]].dropna()[b], random_state=semilla)[0]
          for a, b in pares}
# umbrales de lectura, no de significancia: con n ~ 3600 casi todo es significativo
tabla  = DataFrame([{'a': a, 'b': b, **{f'spearman_{f}': spear[f].loc[a, b] for f in formas}, 'mi_sin_ciclo': mi[(a, b)]}
                    for a, b in pares])
tabla['lectura'] = ['ciclo diurno compartido' if abs(o) >= 0.3 and abs(d) < 0.15 else 'informativa' if abs(d) >= 0.3
                    else 'débil' for o, d in zip(tabla['spearman_original'], tabla['spearman_sin ciclo diurno'])]
(tabla.round(3)
    .sort_values('spearman_original', key=abs, ascending=False)
    .to_csv(tablas / 'pares_tres_formas.csv', index=False))

#%% LLUVIA ENTRE ESTACIONES SEGÚN LA RESOLUCIÓN (D2)
# la 367 y la 35 miden la misma variable con equipos distintos: su acuerdo depende de la ventana
p367 = horaria(met['p']['valor'], met['p']['bandera_qc'], 'sum', 8, '10min')
p35  = concat([horaria(ban['pluviometrica'][c]['valor'], ban['pluviometrica'][c]['bandera_qc'], 'sum', 8, '10min')
               for c in ('p1', 'p2')], axis=1).max(axis=1, skipna=False)
(DataFrame([{'resolucion': r,
             'pearson': p367.resample(r).sum(min_count=n).corr(p35.resample(r).sum(min_count=n)),
             'spearman': p367.resample(r).sum(min_count=n).corr(p35.resample(r).sum(min_count=n), method='spearman'),
             'cociente_367_35': p367.resample(r).sum(min_count=n).sum() / p35.resample(r).sum(min_count=n).sum()}
            for r, n in (('10min', 1), ('1h', 5), ('1D', 120))])
    .round(3)
    .to_csv(tablas / 'lluvia_367_vs_35_por_resolucion.csv', index=False))

#%% EVENTOS DE LLUVIA INTENSA Y RESPUESTA DEL NIVEL
# dice si la muestra permite un pronóstico de extremos: horas con lluvia intensa en la 35 y subida máxima del nivel en
# las 3 h siguientes, frente a la hora previa. Abril es el mes de evaluación de la Tarea B.
niv_h  = horaria(ban['nivel']['nivel']['valor'], b_n)
ll_h   = concat([horaria(ban['pluviometrica'][c]['valor'], ban['pluviometrica'][c]['bandera_qc'], 'sum') for c in ('p1', 'p2')],
                axis=1).max(axis=1, skipna=False)
subida = [niv_h.loc[t:t + Timedelta(hours=3)].max() - niv_h.get(t - Timedelta(hours=1), float('nan')) for t in ll_h.index[ll_h >= 10]]
(DataFrame({
    'horas_lluvia_ge_10_mm': [int((ll_h >= 10).sum())],
    'horas_lluvia_ge_20_mm': [int((ll_h >= 20).sum())],
    'lluvia_max_mm_h': [ll_h.max()],
    'subida_nivel_3h_min_cm': [min(x for x in subida if x == x)],
    'subida_nivel_3h_max_cm': [max(x for x in subida if x == x)],
    'nivel_p99_cm': [niv_h.quantile(0.99)],
    'horas_abril_sobre_p99': [int((niv_h.loc['2026-04'] > niv_h.quantile(0.99)).sum())]})
    .round(2)
    .to_csv(tablas / 'eventos_lluvia_y_nivel.csv', index=False))

#%% HIPÓTESIS (D5): EL NIVEL SUBE CUANDO LLUEVE EN LA 35 O LA 367
# H1: la anomalía del nivel (sin ciclo diurno) es mayor en los intervalos de 30 min con lluvia que en
# los secos, y la diferencia se mantiene unas horas. Nula: se desplaza la lluvia un número entero de
# días, lo que conserva la hora de las lluvias de la tarde y rompe la coincidencia con el nivel.
# Una correlación directa lluvia-cambio de nivel sale negativa solo por el ciclo diurno: llueve en
# la tarde y el nivel baja en la noche, con o sin lluvia.
niv30 = horaria(ban['nivel']['nivel']['valor'], b_n, 'mean', 22, '30min')
an30  = sin_ciclo(niv30)
llu30 = {'lluvia 35': concat([horaria(ban['pluviometrica'][c]['valor'], ban['pluviometrica'][c]['bandera_qc'], 'sum', 22,
                                      '30min') for c in ('p1', 'p2')], axis=1).max(axis=1, skipna=False),
         'lluvia 367': horaria(met['p']['valor'], met['p']['bandera_qc'], 'sum', 22, '30min')}
rng   = default_rng(semilla)
dias  = rng.integers(3, len(an30) // 48 - 3, n_perm)
cruz  = {}
for nombre, ll in llu30.items():
    ll  = ll.reindex(an30.index)
    obs = con_menos_sin(an30, ll, rezagos)
    nul = DataFrame([con_menos_sin(an30, ll.shift(int(d) * 48), rezagos) for d in dias], columns=list(rezagos))
    cruz[nombre] = DataFrame({'rezago_min': [30 * k for k in rezagos], 'diferencia_cm': obs,
                              'nula_p2_5': nul.quantile(0.025).to_numpy(), 'nula_p97_5': nul.quantile(0.975).to_numpy()})
    pos = [k for k in rezagos if k >= 0]
    cruz[nombre].attrs = {'n_lluvia': int((ll > 0).sum()), 'diferencia_simultanea_cm': obs[rezagos.index(0)],
                          'p_simultaneo': (1 + (nul[0] >= obs[rezagos.index(0)]).sum()) / (1 + n_perm),
                          'p_max_0_6h': (1 + (nul[pos].max(axis=1) >= max(obs[rezagos.index(0):])).sum()) / (1 + n_perm)}
(concat(cruz, names=['serie'])
    .round(4)
    .to_csv(tablas / 'respuesta_nivel_a_lluvia.csv'))
(DataFrame({k: {**c.attrs, 'n_permutaciones': n_perm}
            for k, c in cruz.items()}).T
    .round(4)
    .to_csv(tablas / 'hipotesis_lluvia_nivel.csv'))

# rezago de la temperatura respecto a la radiación, sin ciclo diurno (D2 dentro de la física conocida)
tr = DataFrame({'rezago_h': arange(-6, 7),
                'spearman': [z['radiacion [W/m²]'].corr(z['t [°C]'].shift(-k), method='spearman') for k in range(-6, 7)]})
tr.round(3).to_csv(tablas / 'correlacion_cruzada_radiacion_t.csv', index=False)

#%% FIGURA: MATRICES DE SPEARMAN ORIGINAL Y SIN CICLO DIURNO
etq = [c.split(' [')[0] for c in x]
fig = figure(figsize=(12, 5.2))
gs  = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.04], wspace=0.15)
for j, f in enumerate(('original', 'sin ciclo diurno')):
    ax = fig.add_subplot(gs[j])
    im = ax.imshow(spear[f].to_numpy(), cmap='RdBu_r', vmin=-1, vmax=1)
    [ax.text(c, r, f'{spear[f].iat[r, c]:.2f}', ha='center', va='center', fontsize=7)
     for r in range(len(etq)) for c in range(len(etq)) if r != c]
    ax.set(xticks=range(len(etq)), yticks=range(len(etq)), title=f'Spearman, {f}')
    ax.set_xticklabels(etq, rotation=45, ha='right')
    ax.set_yticklabels(etq if j == 0 else [])
fig.colorbar(im, cax=fig.add_subplot(gs[2]), label='ρ de Spearman [-]')
fig.savefig(figs / 'matrices_spearman.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: NIVEL ALREDEDOR DE LA LLUVIA Y RADIACIÓN → TEMPERATURA
# la banda es el rango de la diferencia que saldría por azar si la lluvia y el nivel no se relacionaran (95 %, lluvia
# desplazada un número entero de días). Una curva que sale de la banda indica un efecto mayor que el esperado por azar.
fig = figure(figsize=(16, 4))
gs  = fig.add_gridspec(1, 3, wspace=0.2)
axs = [fig.add_subplot(gs[0])]
axs.append(fig.add_subplot(gs[1], sharey=axs[0]))
axs.append(fig.add_subplot(gs[2]))
for ax, (k, c), col, tit in zip(axs[:2], cruz.items(), ('#0072B2', '#E69F00'), ('Lluvia en la 35', 'Lluvia en la 367')):
    ax.fill_between(c['rezago_min'] / 60, c['nula_p2_5'], c['nula_p97_5'], color=col, alpha=0.2, lw=0,
                    label='Diferencia que daría el azar (95 %)')
    ax.plot(c['rezago_min'] / 60, c['diferencia_cm'], color=col, marker='o', ms=3, label='Diferencia observada')
    ax.axhline(0, color='#999999', lw=0.8)
    ax.set(xlabel='Tiempo desde el intervalo con lluvia [h]', title=tit)
    ax.spines[['top', 'right']].set_visible(False)
axs[0].set(ylabel='Nivel con lluvia − sin lluvia [cm]')
axs[1].tick_params(labelleft=False)
fig.legend(*axs[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.36, 0.93), ncol=2)
axs[2].plot(tr['rezago_h'], tr['spearman'], color='#D55E00', marker='s', ms=3)
axs[2].axvline(0, color='#999999', lw=0.8)
axs[2].set(xlabel='Rezago de la temperatura respecto a la radiación [h]', ylabel='ρ de Spearman [-]',
           title='Radiación y temperatura, sin ciclo diurno')
axs[2].spines[['top', 'right']].set_visible(False)
fig.text(0.36, -0.06, 'Si la línea sale de la franja de su color, el efecto no se explica por azar.', ha='center', fontsize=9,
         color='#444444')
fig.savefig(figs / 'lluvia_nivel_y_radiacion_t.png', dpi=dpi, bbox_inches='tight')
