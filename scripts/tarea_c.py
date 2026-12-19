"""
Tarea C: control de calidad con reglas deterministas y métodos estadísticos, comparación con la
columna calidad, clasificación de anomalías y diccionario inferido de códigos.

Lee data/raw/ sin modificarlo. Escribe tablas en outputs/tablas/tarea_c/, figuras en
outputs/figuras/tarea_c/ y las series con banderas en data/processed/ (no se publican porque
contienen los valores originales). Ejecutar desde la raíz: python scripts/tarea_c.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión de la Tarea C.
    - [2026-12-19][Claude]: Columna bandera pasa a bandera_qc.
    - [2026-12-19][Claude]: Evidencia de códigos de nivel y radiación.
    - [2026-12-19][Claude]: Código 2 confiable y significados publicados.
    - [2026-12-19][Claude]: Ráfaga menor que la media pasa a malo.
    - [2026-12-19][Claude]: Figuras con leyendas y fechas legibles.
    - [2026-12-19][Claude]: Nivel: STL e Isolation Forest coinciden.
    - [2026-12-19][Claude]: Regla de nivel alto sin lluvia en 24 h.
"""
from sys import path
from pathlib import Path
from numpy import sin, cos, radians
from pandas import Series, DataFrame, Timedelta, Timestamp, concat
from matplotlib.dates import DayLocator, HourLocator, DateFormatter, num2date
from matplotlib.ticker import FuncFormatter
from matplotlib.pyplot import figure, rcParams

path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from siata_qc.io import estaciones, leer, regularizar
from siata_qc.anomalies import stl_mad, bosque, eventos, metricas
from siata_qc.qc_rules import (rango, salto, persistencia, no_confirmado, coseno_cenital, limites_bsrn, banderas,
                               sospechoso, malo)

#%% CONFIGURACIÓN
raiz      = Path(__file__).resolve().parents[1]
tablas    = raiz / 'outputs' / 'tablas' / 'tarea_c'
figs      = raiz / 'outputs' / 'figuras' / 'tarea_c'
procesado = raiz / 'data' / 'processed'
dpi       = 150
colores   = {0: '#999999', 1: '#E69F00', 2: '#D55E00', 9: '#000000'}
meses     = ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic')
fmt_dia   = FuncFormatter(lambda x, _: f'{num2date(x).day}\n{meses[num2date(x).month - 1]}')
rcParams.update({'font.size': 10, 'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
                 'legend.frameon': False})
[d.mkdir(parents=True, exist_ok=True) for d in (tablas, figs, procesado)]

# los archivos no traen coordenadas: se usan las del piranómetro 6004 en el repositorio de datos de SIATA
lat, lon = estaciones['piranometro']['ubicacion']['lat'], estaciones['piranometro']['ubicacion']['lon']

#%% CARGA EN MALLA DE 1 MIN
# meteorológica, nivel y pluviométrica ya están en hora local; el piranómetro queda en su hora de
# archivo (UTC según el EDA) y se pasa a hora local solo para cruzarlo con las otras estaciones.
reg       = {n: regularizar(leer(n)) for n in estaciones}
met, niv  = reg['meteorologica'], reg['nivel']
pir, plu  = reg['piranometro'], reg['pluviometrica']
cosz      = coseno_cenital(pir.index, lat, lon)
bsrn      = limites_bsrn(cosz, pir.index)
lluvia_35 = plu[['p1', 'p2']].max(axis=1)
# lluvia de respaldo, el máximo de los dos sitios: previa en 3 h para el nivel y en ±60 min para el
# resto. Con calidad 1 el nivel solo pasó de 20 cm tras 14 mm o más en 3 h; 5 mm es un umbral holgado.
previa_3h = concat([lluvia_35.rolling('180min').sum(), met['p'].rolling('180min').sum()], axis=1).max(axis=1)
previa_1d = concat([lluvia_35.rolling('1440min').sum(), met['p'].rolling('1440min').sum()], axis=1).max(axis=1)
cerca_1h  = concat([lluvia_35.rolling('121min', center=True).sum(), met['p'].rolling('121min', center=True).sum()],
                   axis=1).max(axis=1)

#%% REGLAS DETERMINISTAS (C1)
# umbrales: rangos climatológicos amplios para el valle (~1500 m s. n. m.) y saltos por encima de
# lo observado con calidad 1; la persistencia de 15 min es el criterio de valor congelado de la red
# ciudadana; se alarga a 30 min en h y a 60 min en t y pr porque con su resolución se quedan quietas
# de noche (con 15 min, h marcaba 13 % del periodo).
viento_cero = ((met['vv'] == 0) & (met['vv_max'] == 0) & (met['dv'] == 0)).astype(float)
reglas      = {
    ('meteorologica', 't'): {
        'fuera de [5, 38] °C': (rango(met['t'], 5, 38), malo),
        'salto > 3 °C/min': (salto(met['t'], 3), sospechoso),
        'constante ≥ 60 min': (persistencia(met['t'], 60), sospechoso)},
    ('meteorologica', 'h'): {
        'fuera de [0, 100] %': (rango(met['h'], 0, 100), malo),
        'salto > 10 %/min': (salto(met['h'], 10), sospechoso),
        'constante ≥ 30 min': (persistencia(met['h'], 30), sospechoso)},
    ('meteorologica', 'pr'): {
        'fuera de [780, 870] hPa': (rango(met['pr'], 780, 870), malo),
        'salto > 1 hPa/min': (salto(met['pr'], 1), sospechoso),
        'constante ≥ 60 min': (persistencia(met['pr'], 60), sospechoso)},
    ('meteorologica', 'vv'): {
        'fuera de [0, 50] m/s': (rango(met['vv'], 0, 50), malo),
        'vv > vv_max': (met['vv'] > met['vv_max'], malo),
        'vv, vv_max y dv en 0 ≥ 15 min': (persistencia(viento_cero.where(viento_cero == 1), 15), sospechoso)},
    ('meteorologica', 'dv'): {
        'fuera de [0, 360] °': (rango(met['dv'], 0, 360), malo),
        'constante ≥ 15 min': (persistencia(met['dv'], 15), sospechoso),
        'vv, vv_max y dv en 0 ≥ 15 min': (persistencia(viento_cero.where(viento_cero == 1), 15), sospechoso)},
    ('meteorologica', 'p'): {
        'negativa': (met['p'] < 0, malo),
        'p > 0 con h < 70 %': ((met['p'] > 0) & (met['h'] < 70), sospechoso),
        'no confirmada por la estación 35 (±30 min)': (no_confirmado(met['p'], lluvia_35), sospechoso)},
    ('nivel', 'nivel'): {
        'bajo el cero de referencia': (niv['nivel'] < 0, sospechoso),
        'salto > 20 cm/min con < 5 mm en 3 h': (salto(niv['nivel'], 20) & (previa_3h < 5), malo),
        '> 60 cm con < 5 mm en 3 h': ((niv['nivel'] > 60) & (previa_3h < 5), malo),
        '> 60 cm con ≥ 5 mm en 3 h': ((niv['nivel'] > 60) & (previa_3h >= 5), sospechoso),
        # nivel alto sostenido sin lluvia en un día: en esta quebrada la lluvia intensa sube el nivel menos de 6 cm
        '15-60 cm con < 5 mm en 24 h': ((niv['nivel'] > 15) & (niv['nivel'] <= 60) & (previa_1d < 5), sospechoso),
        'constante ≥ 120 min': (persistencia(niv['nivel'], 120), sospechoso)},
    ('piranometro', 'radiacion'): {
        'menor que -4 W/m²': (pir['radiacion'] < -4, malo),
        'sobre el límite físicamente posible (BSRN)': (pir['radiacion'] > bsrn['posible'], malo),
        'sobre el límite extremadamente raro (BSRN)': (pir['radiacion'] > bsrn['raro'], sospechoso),
        'Sol bajo el horizonte con > 20 W/m²': ((cosz < 0) & (pir['radiacion'] > 20), sospechoso),
        'constante ≥ 30 min de día': (persistencia(pir['radiacion'].where(cosz > 0.1), 30), sospechoso)},
    **{('pluviometrica', c): {
        'negativa': (plu[c] < 0, malo),
        'no múltiplo de 0,254 mm': (((plu[c] / 0.254).round(6) % 1) > 1e-6, malo),
        'mayor que 5 mm/min': (plu[c] > 5, malo),
        f'no confirmada por {o} (±30 min)': (no_confirmado(plu[c], plu[o]), sospechoso)}
        for c, o in (('p1', 'p2'), ('p2', 'p1'))},
}
base = {(e, v): reg[e][v] for e, v in reglas}
flag = {k: banderas(base[k], r) for k, r in reglas.items()}

#%% PRUEBA DEL SUPUESTO DE HORA DEL PIRANÓMETRO
# si el archivo estuviera en hora local, el índice UTC real sería +5 h; se cuenta cuánta radiación
# cae con el Sol bajo el horizonte en cada hipótesis
cosz_local = coseno_cenital(pir.index + Timedelta(hours=5), lat, lon).set_axis(pir.index)
(DataFrame({
    'hipotesis': ['archivo en UTC (supuesto adoptado)', 'archivo en hora local'],
    'minutos_noche_mayor_20': [int(((cosz < 0) & (pir['radiacion'] > 20)).sum()),
                               int(((cosz_local < 0) & (pir['radiacion'] > 20)).sum())],
    'sobre_limite_posible': [int((pir['radiacion'] > bsrn['posible']).sum()),
                             int((pir['radiacion'] > limites_bsrn(cosz_local, pir.index)['posible']).sum())]})
    .to_csv(tablas / 'supuesto_hora_piranometro.csv', index=False))

#%% MÉTODOS ESTADÍSTICOS (C2)
# la lluvia queda fuera de STL: es intermitente, con más de 90 % de ceros, y su residuo no tiene
# una escala robusta. La radiación también: su residuo son las nubes, no fallas, y los límites BSRN
# ya la acotan. umbral 6 porque los residuos tienen colas pesadas (con 4 se marcaba ~20 % del nivel).
# El viento entra al bosque como componentes u, v porque dv es circular.
stl = {k: stl_mad(base[k], umbral=6) for k in [('meteorologica', 't'), ('meteorologica', 'h'), ('meteorologica', 'pr'),
                                               ('nivel', 'nivel')]}
rad = radians(met['dv'])
x_if = {
    'meteorologica': DataFrame({'t': met['t'], 'h': met['h'], 'pr': met['pr'], 'u': -met['vv'] * sin(rad),
                                'v': -met['vv'] * cos(rad), 'dt': met['t'].diff(), 'dh': met['h'].diff(),
                                'dpr': met['pr'].diff()}),
    'nivel': DataFrame({'nivel': niv['nivel'], 'dn': niv['nivel'].diff(), 'previa_3h': previa_3h}),
    'piranometro': DataFrame({'radiacion': pir['radiacion'], 'cosz': cosz, 'dr': pir['radiacion'].diff()}),
    'pluviometrica': DataFrame({'p1_30': plu['p1'].rolling('30min').sum(), 'p2_30': plu['p2'].rolling('30min').sum(),
                                'dif': (plu['p1'] - plu['p2']).abs().rolling('30min').sum()}),
}
bos = {e: bosque(x) for e, x in x_if.items()}

#%% COMPARACIÓN CON LA COLUMNA CALIDAD (C3)
# etiqueta débil: calidad dudosa, es decir distinta de 1 y de 2 (según la guía publicada, el 2 es un dato
# confiable recuperado fuera de tiempo real). Se compara por minuto y por estación, porque calidad es
# una sola columna para todas las variables de la estación.
etiq = {e: r['calidad'].notna() & ~r['calidad'].isin([1, 2]) for e, r in reg.items()}
regl = {e: concat([f['bandera_qc'].isin([1, 2]) for (s, _), f in flag.items() if s == e], axis=1).any(axis=1)
        for e in reg}
stle = {e: concat([m for (s, _), m in stl.items() if s == e] or [Series(False, index=reg[e].index)], axis=1).any(axis=1)
        for e in reg}
meto = {'reglas': regl, 'stl_mad': stle, 'isolation_forest': bos,
        'reglas o estadísticos': {e: regl[e] | stle[e] | bos[e] for e in reg}}
comp = DataFrame([{'estacion': e, 'metodo': n, **metricas(m[e], etiq[e])} for n, m in meto.items() for e in reg])
comp.round(3).to_csv(tablas / 'comparacion_con_calidad.csv', index=False)

(concat([DataFrame({'reglas': regl[e], 'estadisticos': stle[e] | bos[e], 'calidad_dudosa': etiq[e]})
    .value_counts()
    .rename('minutos')
    .reset_index()
    .assign(estacion=e) for e in reg])
    .to_csv(tablas / 'desacuerdos.csv', index=False))

recall_codigo = (concat([DataFrame({'codigo_calidad': reg[e]['calidad'], **{n: m[e] for n, m in meto.items()}})
    .loc[lambda d: d['codigo_calidad'].notna() & (d['codigo_calidad'] != 1)]
    .groupby('codigo_calidad')
    .agg(minutos=('reglas', 'size'), **{n: (n, 'mean') for n in meto})
    .reset_index()
    .assign(estacion=e) for e in reg]))
recall_codigo.round(3).to_csv(tablas / 'recall_por_codigo.csv', index=False)

#%% BANDERA FINAL Y CLASIFICACIÓN DE ANOMALÍAS (C4)
# un minuto que solo marcan los métodos estadísticos queda sospechoso, salvo que otra medición lo
# explique: ahí se conserva con bandera 0 como extremo con respaldo físico. Respaldo: ≥ 5 mm en 3 h
# para el nivel, lluvia en ±60 min en la meteorológica, la estación 367 lloviendo para la 35 y estar
# bajo el límite extremadamente raro para la radiación.
fisico = {'nivel': previa_3h >= 5, 'meteorologica': cerca_1h > 0,
          'pluviometrica': met['p'].rolling('121min', center=True).sum() > 0,
          'piranometro': pir['radiacion'].le(bsrn['raro'])}
final  = {}
for (e, v), f in flag.items():
    # en el nivel se exige que coincidan STL e Isolation Forest: su amplitud es de pocos centímetros y el STL solo marca
    # oscilaciones normales (precisión de 0,34 frente a la columna calidad)
    stl_e   = stl.get((e, v), Series(False, index=f.index))
    modelo  = ((stl_e & bos[e]) if e == 'nivel' else (stl_e | bos[e])) & base[(e, v)].notna()
    solo_m  = modelo & (f['bandera_qc'] == 0)
    respal  = solo_m & fisico[e].reindex(f.index, fill_value=False)
    final[(e, v)] = f.assign(
        valor=base[(e, v)],
        calidad=reg[e]['calidad'],
        estadistico=modelo,
        bandera_qc=f['bandera_qc'].mask(solo_m & ~respal, sospechoso),
        motivo=f['motivo'].mask(solo_m & ~respal, 'anomalía estadística sin causa asignada')
            .mask(respal, 'extremo con respaldo físico'))

categoria = {
    'faltante': 'comunicación (sin dato)',
    'bajo el cero de referencia': 'configuración (cero del sensor)',
    'Sol bajo el horizonte': 'configuración (hora del registro)',
    'extremo con respaldo físico': 'evento físico probable',
    'anomalía estadística': 'sin causa asignada (revisión manual)',
}
evts = []
for (e, v), f in final.items():
    m  = f['motivo'] != ''
    ev = eventos(m)
    evts.append(ev.assign(
        estacion=e, variable=v,
        motivo=[f['motivo'].loc[a:b].mode().iloc[0] for a, b in zip(ev['inicio'], ev['fin'])],
        bandera_max=[int(f['bandera_qc'].loc[a:b].max()) for a, b in zip(ev['inicio'], ev['fin'])],
        codigo_calidad=[f['calidad'].loc[a:b].mode().iloc[0] if f['calidad'].loc[a:b].notna().any() else None
                        for a, b in zip(ev['inicio'], ev['fin'])],
        lluvia_previa_3h=previa_3h.reindex(ev['inicio']).round(3).to_numpy() if e != 'piranometro' else None))
evts = concat(evts, ignore_index=True)
evts['categoria'] = [next((c for k, c in categoria.items() if k in mo), 'falla de sensor') for mo in evts['motivo']]
evts.to_csv(tablas / 'eventos_clasificados.csv', index=False)
(evts.groupby(['estacion', 'variable', 'categoria'])
    .agg(eventos=('minutos', 'size'), minutos=('minutos', 'sum'))
    .reset_index()
    .to_csv(tablas / 'resumen_categorias.csv', index=False))
(concat([f['bandera_qc'].value_counts().rename('minutos').reset_index().assign(estacion=e, variable=v)
         for (e, v), f in final.items()])
    .assign(pct=lambda d: (100 * d['minutos'] / d.groupby(['estacion', 'variable'])['minutos'].transform('sum')).round(3))
    .to_csv(tablas / 'resumen_banderas.csv', index=False))
(concat([f['motivo'].str.split('; ').explode().value_counts().rename('minutos').reset_index().assign(estacion=e, variable=v)
         for (e, v), f in final.items()])
    .loc[lambda d: d['motivo'] != '']
    .to_csv(tablas / 'conteo_por_regla.csv', index=False))
[concat({v: f for (s, v), f in final.items() if s == e}, axis=1).to_parquet(procesado / f'banderas_{e}.parquet')
 for e in reg]

#%% EVIDENCIA DE CÓDIGOS DE CALIDAD DEL NIVEL Y DEL PIRANÓMETRO (C5)
# contraste de cada código con los minutos de código 1: variación minuto a minuto, signo del nivel y
# lluvia en las 3 h previas; en el piranómetro, la altura del Sol y la razón al valor extraterrestre
niv  = reg['nivel']
dif  = niv['nivel'].diff().abs()
lluv = previa_3h.reindex(niv.index)
cods = (1, 1502, 1504, 2502)
(DataFrame({
    'codigo_calidad': cods,
    'minutos': [int((niv['calidad'] == c).sum()) for c in cods],
    'nivel_mediana_cm': [niv['nivel'][niv['calidad'] == c].median() for c in cods],
    'minutos_nivel_negativo': [int((niv['nivel'][niv['calidad'] == c] < 0).sum()) for c in cods],
    'dif_minuto_mediana_cm': [dif[niv['calidad'] == c].median() for c in cods],
    'pct_dif_mayor_0_5_cm': [100 * (dif[niv['calidad'] == c] > 0.5).mean() for c in cods],
    'pct_con_lluvia_previa_3h': [100 * (lluv[niv['calidad'] == c] > 0).mean() for c in cods],
    'pct_en_diciembre': [100 * (niv.index[niv['calidad'] == c].month == 12).mean() for c in cods]})
    .round(2)
    .to_csv(tablas / 'evidencia_codigos_nivel.csv', index=False))

pir  = reg['piranometro']
cosz = coseno_cenital(pir.index, lat, lon)
cods = (1, 1582, 1583)
(DataFrame({
    'codigo_calidad': cods,
    'minutos': [int((pir['calidad'] == c).sum()) for c in cods],
    'radiacion_mediana': [pir['radiacion'][pir['calidad'] == c].median() for c in cods],
    'pct_radiacion_menor_100': [100 * (pir['radiacion'][pir['calidad'] == c] < 100).mean() for c in cods],
    'cos_cenital_mediana': [cosz[pir['calidad'] == c].median() for c in cods],
    'razon_extraterrestre_mediana': [(pir['radiacion'] / (1361 * cosz.clip(lower=0.05)))[pir['calidad'] == c].median() for c in cods]})
    .round(3)
    .to_csv(tablas / 'evidencia_codigos_piranometro.csv', index=False))

#%% DICCIONARIO INFERIDO DE CÓDIGOS DE CALIDAD (C5)
# interpretación inferida de la estructura temporal, los valores y la comparación con las reglas. Los
# archivos de la prueba no traen diccionario: la inferencia se hizo primero y después se contrastó con
# las guías publicadas en el repositorio de datos de SIATA.
interpretacion = {
    ('meteorologica', 154): ('h fija en 100 % durante ~1 h de madrugada', 'humedad congelada o saturación sostenida', 'media'),
    ('meteorologica', 1511): ('p = 0,01 en minutos aislados, sin lluvia en la estación 35', 'pulso de lluvia no confirmado', 'media'),
    ('meteorologica', 1567): ('vv, vv_max y dv en 0 por bloques de hasta 49 min, de tarde', 'viento congelado en cero', 'alta'),
    ('nivel', 2): ('29 bloques cortos', 'dato confiable recuperado fuera de tiempo real', 'alta'),
    ('nivel', 151): ('saltos a 150-344 cm sin lluvia previa, bloques de horas', 'salto o lectura espuria del sensor', 'alta'),
    ('nivel', 251): ('2 bloques largos en diciembre con valores > 150 cm', 'variante de 151 (salto o lectura espuria)', 'media'),
    ('nivel', 1502): ('bloques cortos con más variación minuto a minuto que el código 1; con lluvia previa en menos minutos que el código 1 (evidencia_codigos_nivel.csv)', 'oscilación de corto plazo del nivel no asociada a lluvia', 'media'),
    ('nivel', 1504): ('todos con nivel negativo y solo en diciembre; otros minutos negativos conservan el código 1 (evidencia_codigos_nivel.csv)', 'nivel bajo el cero de referencia, marcado solo en diciembre', 'alta'),
    ('nivel', 2502): ('bloques cortos con más variación minuto a minuto que el código 1, casi todos en diciembre (evidencia_codigos_nivel.csv)', 'oscilación de corto plazo del nivel, de comportamiento similar al 1502', 'media'),
    ('piranometro', 1582): ('radiación casi nula con el Sol en el horizonte (evidencia_codigos_piranometro.csv)', 'radiación con Sol bajo (amanecer y atardecer)', 'alta'),
    ('piranometro', 1583): ('con el Sol alto, mediana cercana al valor extraterrestre y casi un tercio de los minutos bajo 100 W/m² (evidencia_codigos_piranometro.csv)', 'radiación inconsistente con la altura del Sol, en ambos sentidos', 'media'),
    ('pluviometrica', 2): ('un bloque de 2944 min en diciembre', 'dato confiable recuperado fuera de tiempo real', 'alta'),
    ('pluviometrica', 151): ('9 minutos, incluye -999', 'valor de relleno del registrador', 'media'),
    ('pluviometrica', 251): ('1 minuto', 'sin interpretación con estos datos', 'baja'),
    ('pluviometrica', 1511): ('p1 > 0 con p2 = 0', 'basculada solo en el pluviómetro 1', 'alta'),
    ('pluviometrica', 1512): ('p2 > 0 con p1 = 0', 'basculada solo en el pluviómetro 2', 'alta'),
    ('pluviometrica', 2512): ('1 minuto', 'sin interpretación con estos datos', 'baja'),
}
# significado publicado en las guías «Generalidades» de cada red (repositorio de datos de SIATA, versión del
# 25-11-2024) y relación con lo inferido: coincide, complementa, difiere o corregida tras la guía (la
# inferencia inicial del código 2 fue «sin interpretación» y «mantenimiento», y la guía la corrigió)
publicado = {
    ('meteorologica', 154): ('dudosa en humedad relativa, tiempo real', 'coincide'),
    ('meteorologica', 1511): ('dudosa en precipitación, tiempo real', 'coincide'),
    ('meteorologica', 1567): ('combinación de dudosa en magnitud y en dirección del viento (se combinan por dígito)', 'coincide'),
    ('nivel', 2): ('confiable, no obtenido en tiempo real', 'corregida tras la guía'),
    ('nivel', 151): ('dudosa en tiempo real, sin causa', 'complementa'),
    ('nivel', 251): ('dudosa, no obtenida en tiempo real, sin causa', 'coincide'),
    ('nivel', 1502): ('dudosa por oscilaciones fuera de rango, tiempo real', 'coincide'),
    ('nivel', 1504): ('descrita igual que el 1502 (oscilaciones fuera de rango); el 2504 es degradación del lecho', 'difiere'),
    ('nivel', 2502): ('dudosa por oscilaciones fuera de rango, no obtenida en tiempo real', 'coincide'),
    ('piranometro', 1582): ('dudosa por valores mayores a cero durante la noche', 'coincide'),
    ('piranometro', 1583): ('dudosa por superar la radiación teórica', 'coincide'),
    ('pluviometrica', 2): ('confiable, no obtenido en tiempo real', 'corregida tras la guía'),
    ('pluviometrica', 151): ('dudosa en ambos pluviómetros, tiempo real; -999 es dato faltante', 'complementa'),
    ('pluviometrica', 251): ('dudosa en ambos pluviómetros, no obtenida en tiempo real', 'coincide'),
    ('pluviometrica', 1511): ('dudosa en el pluviómetro 1, tiempo real', 'coincide'),
    ('pluviometrica', 1512): ('dudosa en el pluviómetro 2, tiempo real', 'coincide'),
    ('pluviometrica', 2512): ('dudosa en el pluviómetro 2, no obtenida en tiempo real', 'coincide'),
}
(recall_codigo
    .assign(evidencia=lambda d: [interpretacion.get((e, int(c)), ('', '', ''))[0] for e, c in zip(d['estacion'], d['codigo_calidad'])],
            interpretacion_inferida=lambda d: [interpretacion.get((e, int(c)), ('', '', ''))[1] for e, c in zip(d['estacion'], d['codigo_calidad'])],
            confianza=lambda d: [interpretacion.get((e, int(c)), ('', '', ''))[2] for e, c in zip(d['estacion'], d['codigo_calidad'])],
            significado_publicado=lambda d: [publicado.get((e, int(c)), ('', ''))[0] for e, c in zip(d['estacion'], d['codigo_calidad'])],
            relacion_con_publicado=lambda d: [publicado.get((e, int(c)), ('', ''))[1] for e, c in zip(d['estacion'], d['codigo_calidad'])])
    .rename(columns={'reglas': 'frac_marcada_por_reglas'})
    [['estacion', 'codigo_calidad', 'minutos', 'evidencia', 'interpretacion_inferida', 'confianza', 'frac_marcada_por_reglas',
      'significado_publicado', 'relacion_con_publicado']]
    .round(3)
    .to_csv(tablas / 'diccionario_codigos_inferido.csv', index=False))

#%% FIGURA: NIVEL CON BANDERAS Y LLUVIA
ventana = slice('2026-03-11', '2026-03-17')
fn      = final[('nivel', 'nivel')].loc[ventana]
fig     = figure(figsize=(12, 5))
gs      = fig.add_gridspec(2, 1, height_ratios=[3, 1], hspace=0.08)
ax1     = fig.add_subplot(gs[0])
ax2     = fig.add_subplot(gs[1], sharex=ax1)
[ax1.scatter(fn.index[fn['bandera_qc'] == b], fn['valor'][fn['bandera_qc'] == b], s=2, color=colores[b], marker=mk, label=et)
 for b, mk, et in ((0, '.', 'Buenos'), (1, 's', 'Sospechosos'), (2, 'x', 'Malos'))]
ax1.set(ylabel='Nivel [cm]', yscale='symlog', title='Nivel 803')
fig.legend(*ax1.get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.92), ncol=3, markerscale=4)
ax2.bar(lluvia_35.loc[ventana].resample('1h').sum().index, lluvia_35.loc[ventana].resample('1h').sum(), width=0.04, color='#0072B2')
ax2.set(ylabel='Lluvia 35 [mm/h]')
ax2.xaxis.set_major_locator(DayLocator())
ax2.xaxis.set_major_formatter(fmt_dia)
[a.spines[['top', 'right']].set_visible(False) for a in (ax1, ax2)]
ax1.tick_params(labelbottom=False)
fig.savefig(figs / 'nivel_banderas_y_lluvia.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: RADIACIÓN MEDIDA FRENTE AL LÍMITE FÍSICO EN LAS DOS HIPÓTESIS DE HORA
# el límite físicamente posible (BSRN) sigue la posición del Sol. Si la hora del archivo se lee mal, la radiación
# medida deja de acompañar la curva: aparece después del ocaso y con el máximo corrido varias horas.
dia   = (pir.index >= '2026-03-10') & (pir.index < '2026-03-13')
lim_b = limites_bsrn(cosz_local, pir.index + Timedelta(hours=5))['posible']
hipo  = {'Archivo leído en UTC': (pir.index[dia] - Timedelta(hours=5), bsrn['posible'][dia]),
         'Archivo leído en hora local': (pir.index[dia], lim_b[dia])}
fig   = figure(figsize=(14, 4))
gs    = fig.add_gridspec(1, 2, wspace=0.08)
axs   = [fig.add_subplot(gs[0])]
axs.append(fig.add_subplot(gs[1], sharey=axs[0]))
for ax, (tit, (x, lim)) in zip(axs, hipo.items()):
    ax.plot(x, pir['radiacion'][dia], color='#0072B2', lw=1, label='Radiación medida')
    ax.plot(x, lim, color='#D55E00', lw=1, label='Límite físicamente posible (BSRN)')
    ax.set(title=tit, xlim=(Timestamp('2026-03-10'), Timestamp('2026-03-13')))
    ax.xaxis.set_major_locator(DayLocator())
    ax.xaxis.set_major_formatter(fmt_dia)
    ax.spines[['top', 'right']].set_visible(False)
axs[0].set(ylabel='Radiación global [W/m²]')
axs[1].tick_params(labelleft=False)
fig.legend(*axs[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.93), ncol=2)
fig.savefig(figs / 'radiacion_limites_bsrn.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: PULSOS DE LLUVIA NO CONFIRMADOS
ventana = slice('2026-02-01 18:00', '2026-02-02 04:00')
fm      = final[('meteorologica', 'p')].loc[ventana]
fig     = figure(figsize=(12, 5))
gs      = fig.add_gridspec(2, 1, hspace=0.08)
ax1     = fig.add_subplot(gs[0])
ax2     = fig.add_subplot(gs[1], sharex=ax1)
ax1.vlines(fm.index, 0, fm['valor'], color=[colores[b] for b in fm['bandera_qc']], lw=1)
ax1.set(ylabel='Lluvia 367 [mm/min]', title='Lluvia de la 367 y de la 35')
[ax1.plot([], [], color=colores[b], label=et) for b, et in ((0, 'Buenos'), (1, 'Sospechosos'), (2, 'Malos'))]
fig.legend(*ax1.get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.92), ncol=3)
ax2.vlines(lluvia_35.loc[ventana].index, 0, lluvia_35.loc[ventana], color='#0072B2', lw=1)
ax2.set(ylabel='Lluvia 35 [mm/min]', xlabel='Hora local, del 1 al 2 de febrero de 2026')
ax2.xaxis.set_major_locator(HourLocator(interval=2))
ax2.xaxis.set_major_formatter(DateFormatter('%H:%M'))
[a.spines[['top', 'right']].set_visible(False) for a in (ax1, ax2)]
ax1.tick_params(labelbottom=False)
fig.savefig(figs / 'pulsos_lluvia_no_confirmados.png', dpi=dpi, bbox_inches='tight')

#%% FIGURA: PRECISIÓN Y EXHAUSTIVIDAD FRENTE A CALIDAD
nom_m = {'reglas': 'Reglas', 'stl_mad': 'STL con MAD', 'isolation_forest': 'Isolation Forest',
         'reglas o estadísticos': 'Reglas o estadísticos'}
nom_e = {'meteorologica': 'Meteorológica 367', 'nivel': 'Nivel 803', 'piranometro': 'Piranómetro 6004',
         'pluviometrica': 'Pluviométrica 35'}
fig = figure(figsize=(13, 4.2))
gs  = fig.add_gridspec(1, 2, wspace=0.08)
axs = [fig.add_subplot(gs[0])]
axs.append(fig.add_subplot(gs[1], sharey=axs[0]))
est = list(reg)
for ax, (met_, tit) in zip(axs, (('precision', 'Precisión'), ('recall', 'Exhaustividad'))):
    tab = comp.pivot(index='estacion', columns='metodo', values=met_).loc[est, list(meto)]
    [ax.barh([i + 0.2 * j for i in range(len(est))], tab[c], height=0.2, color=co, label=nom_m[c])
     for j, (c, co) in enumerate(zip(tab.columns, ('#0072B2', '#E69F00', '#009E73', '#CC79A7')))]
    ax.set(xlim=(0, 1), xlabel=f'{tit} [-]', title=tit)
    ax.spines[['top', 'right']].set_visible(False)
axs[0].set_yticks([i + 0.3 for i in range(len(est))], [nom_e[e] for e in est])
axs[1].tick_params(labelleft=False)
fig.legend(*axs[0].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.93), ncol=4)
fig.text(0.5, -0.04, 'Referencia: minutos con calidad dudosa en SIATA (código distinto de 1 y 2). Precisión: de lo que marca el método, '
         'fracción que SIATA también marca. Exhaustividad: de lo que SIATA marca, fracción que el método detecta.',
         ha='center', fontsize=8, color='#444444')
fig.savefig(figs / 'comparacion_con_calidad.png', dpi=dpi, bbox_inches='tight')
