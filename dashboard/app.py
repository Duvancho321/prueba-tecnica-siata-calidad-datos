"""
Tablero de calidad de datos de la red (Tarea F) en Dash.

Lee las salidas de los scripts (data/processed/ y outputs/tablas/), así que primero se corren
scripts/tarea_c.py, scripts/tarea_b.py y scripts/tarea_d.py. Ejecutar desde la raíz:
python dashboard/app.py y abrir http://127.0.0.1:8050

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión del tablero.
    - [2026-12-19][Claude]: Estados Aceptable, Alerta y Crítico.
    - [2026-12-19][Claude]: Columna bandera pasa a bandera_qc.
    - [2026-12-19][Claude]: Ciclo diurno y boosting en los textos.
    - [2026-12-19][Claude]: Eje del nivel y intervalo final.
    - [2026-12-19][Claude]: Pronóstico del modelo recomendado.
    - [2026-12-19][Claude]: Oportunidad como no calculable.
    - [2026-12-19][Claude]: Eje del nivel incluye sospechosos.
    - [2026-12-19][Claude]: Textos de la vista de rezagos.
    - [2026-12-19][Claude]: Banda del color de cada serie.
"""
from pathlib import Path
from pandas import DataFrame, Timedelta, Timestamp, read_csv, read_parquet
from plotly.subplots import make_subplots
from plotly.graph_objects import Bar, Figure, Heatmap, Scatter, Scattergl
from dash import Dash, Input, Output, State, callback, dash_table, dcc, html, no_update

#%% CONFIGURACIÓN
raiz      = Path(__file__).resolve().parents[1]
procesado = raiz / 'data' / 'processed'
tablas    = raiz / 'outputs' / 'tablas'
inicio    = '2025-12-01'
fin       = '2026-04-30'
# Okabe-Ito: se distingue con daltonismo; cada estado lleva además forma o texto
color     = {'serie': '#0072B2', 'sospechoso': '#E69F00', 'malo': '#D55E00', 'pronostico': '#009E73', 'gris': '#999999'}
estado_c  = {'Aceptable': '#009E73', 'Alerta': '#E69F00', 'Crítico': '#D55E00', 'Sin dato': '#999999'}
unidades  = {'t': '°C', 'h': '%', 'pr': 'hPa', 'vv': 'm/s', 'dv': '°', 'p': 'mm', 'nivel': 'cm', 'radiacion': 'W/m²',
             'p1': 'mm', 'p2': 'mm'}
nombres   = {'meteorologica': 'Meteorológica 367', 'nivel': 'Nivel 803', 'piranometro': 'Piranómetro 6004',
             'pluviometrica': 'Pluviométrica 35'}
lluvias   = {'p', 'p1', 'p2'}
pron_var  = {('meteorologica', 't'): 't [°C]', ('nivel', 'nivel'): 'nivel [cm]', ('piranometro', 'radiacion'): 'radiacion [W/m²]'}
# umbrales acordados para la Parte 1 (1.3): completitud con meta 90 %, validez en % marcado
umbral    = {'completitud': (75, 55), 'validez': (2, 10)}

#%% DATOS
# el piranómetro viene en UTC (Tarea C); aquí todo se muestra en hora local
ban     = {e: read_parquet(procesado / f'banderas_{e}.parquet') for e in nombres}
ban['piranometro'] = ban['piranometro'].set_axis(ban['piranometro'].index - Timedelta(hours=5))
pron    = read_parquet(procesado / 'pronosticos_tarea_b.parquet')
eventos = read_csv(tablas / 'tarea_c' / 'eventos_clasificados.csv', parse_dates=['inicio', 'fin'])
eventos = eventos.assign(estacion=eventos['estacion'].map(nombres), inicio=eventos['inicio'].dt.strftime('%Y-%m-%d %H:%M'),
                         fin=eventos['fin'].dt.strftime('%Y-%m-%d %H:%M'))
codigos = read_csv(tablas / 'tarea_c' / 'diccionario_codigos_inferido.csv')
spear   = {f: read_csv(tablas / 'tarea_d' / f"spearman_{f.replace(' ', '_')}.csv", index_col=0)
           for f in ('original', 'sin ciclo diurno', 'primera diferencia')}
resp    = read_csv(tablas / 'tarea_d' / 'respuesta_nivel_a_lluvia.csv')
rad_t   = read_csv(tablas / 'tarea_d' / 'correlacion_cruzada_radiacion_t.csv')


def semaforo(valor, bien, critico, mayor_es_mejor=True):
    """Texto del estado; el color sale del texto para que nunca dependa solo del color."""
    if valor != valor:
        return 'Sin dato'
    return (('Aceptable' if valor >= bien else 'Alerta' if valor >= critico else 'Crítico') if mayor_es_mejor else
            ('Aceptable' if valor <= bien else 'Alerta' if valor <= critico else 'Crítico'))


def salud(desde, hasta):
    """Completitud y validez por estación y variable en el periodo; la oportunidad no se puede medir."""
    filas = [{'Estación': nombres[e], 'Variable': v,
              'Completitud [%]': 100 * (b != 9).mean(),
              'Validez: marcado [%]': 100 * b.isin([1, 2]).sum() / max((b != 9).sum(), 1)}
             for e, df in ban.items() for v in df.columns.get_level_values(0).unique()
             for b in [df[v]['bandera_qc'].loc[desde:hasta]]]
    t = DataFrame(filas).round(1)
    return t.assign(**{'Estado completitud': [semaforo(x, *umbral['completitud']) for x in t['Completitud [%]']],
                       'Estado validez': [semaforo(x, *umbral['validez'], False) for x in t['Validez: marcado [%]']],
                       'Oportunidad': 'no calculable'})


#%% DISEÑO
filtro_fechas = lambda i: dcc.DatePickerRange(id=i, min_date_allowed=inicio, max_date_allowed=fin, start_date=inicio,
                                              end_date=fin, display_format='YYYY-MM-DD')
estilo_celda  = [{'if': {'filter_query': f'{{{c}}} = "{s}"', 'column_id': c}, 'backgroundColor': k, 'color': 'white'}
                 for c in ('Estado completitud', 'Estado validez') for s, k in estado_c.items()]
pestanas = dcc.Tabs(id='pestanas', value='salud', children=[
    dcc.Tab(label='1 · Salud de la red', value='salud', children=[
        html.Div([html.Label('Periodo '), filtro_fechas('fechas_salud')], style={'margin': '12px 0'}),
        dash_table.DataTable(id='tabla_salud', style_data_conditional=estilo_celda, sort_action='native',
                             style_cell={'fontFamily': 'sans-serif', 'fontSize': 13, 'padding': '4px'}),
        html.P('Completitud: Aceptable ≥ 75 %, Alerta 55-75 %, Crítico < 55 % (meta 90 %). Validez: % de minutos con '
               'bandera sospechoso o malo; Aceptable ≤ 2 %, Alerta 2-10 %, Crítico > 10 %.',
               style={'fontSize': 12, 'color': '#555'})]),
    dcc.Tab(label='2 · Series', value='series', children=[
        html.Div([dcc.Dropdown(id='estacion', options=[{'label': n, 'value': e} for e, n in nombres.items()],
                               value='nivel', clearable=False, style={'width': 220}),
                  dcc.Dropdown(id='variable', clearable=False, style={'width': 140}),
                  filtro_fechas('fechas_serie'),
                  dcc.Checklist(id='capas', value=['banderas', 'pronostico'], inline=True,
                                options=[{'label': ' banderas', 'value': 'banderas'},
                                         {'label': ' pronóstico (abril)', 'value': 'pronostico'}])],
                 style={'display': 'flex', 'gap': '12px', 'alignItems': 'center', 'margin': '12px 0'}),
        dcc.Store(id='destino'),
        dcc.Loading(dcc.Graph(id='grafica_serie', style={'height': '560px'}))]),
    dcc.Tab(label='3 · Anomalías', value='anomalias', children=[
        html.P('Filtre escribiendo en la fila bajo los encabezados (p. ej. "> 60" en minutos). '
               'Un clic en una fila abre la serie en esas fechas.', style={'fontSize': 12, 'color': '#555'}),
        dash_table.DataTable(id='tabla_eventos', data=eventos.to_dict('records'), page_size=15,
                             columns=[{'name': c, 'id': c} for c in eventos.columns],
                             filter_action='native', sort_action='native',
                             style_cell={'fontFamily': 'sans-serif', 'fontSize': 12, 'padding': '4px'})]),
    dcc.Tab(label='4 · Relaciones', value='relaciones', children=[
        dcc.RadioItems(id='forma', value='sin ciclo diurno', inline=True, style={'margin': '12px 0'},
                       options=[{'label': f' {f} ', 'value': f} for f in spear]),
        html.Div([dcc.Graph(id='matriz', style={'width': '55%'}), dcc.Graph(id='rezagos', style={'width': '45%'})],
                 style={'display': 'flex'})])])
ayuda = html.Div([
    html.H4('Ayuda'),
    html.Details([html.Summary('Banderas'), html.P('0 bueno · 1 sospechoso (▲) · 2 malo (✕) · 9 faltante. La columna '
                  'motivo dice qué regla la puso; los métodos estadísticos solo suben a sospechoso.')]),
    html.Details([html.Summary('Indicadores'), html.P('Completitud: % de minutos esperados que llegaron. Validez: % '
                  'de los minutos recibidos marcados sospechoso o malo. Oportunidad: requiere la hora de llegada '
                  'de cada dato, que estos archivos no traen.')]),
    html.Details([html.Summary('Pronóstico'), html.P('Abril, 30 orígenes diarios a las 00:00, horizonte 1-24 h. La '
                  'línea es el pronóstico del modelo recomendado (boosting sobre anomalías en temperatura, SARIMA en nivel y ARIMA sobre '
                  'anomalías en radiación) y la banda su intervalo del 80 % (con ajuste conformal en temperatura).')]),
    html.Details([html.Summary('Relaciones'), html.P('Sin ciclo diurno: a cada hora se le resta la media de esa hora '
                  'en su mes. La lluvia no se transforma. Rezagos: diferencia de nivel con y sin lluvia; la banda '
                  'es el 95 % de la nula (lluvia desplazada días enteros).')]),
    html.Details([html.Summary('Supuestos'), html.P('El piranómetro se registra en UTC y aquí se muestra en hora '
                  'local (UTC-5). El significado de los códigos de calidad de SIATA es inferido:')]),
    dash_table.DataTable(data=codigos[['estacion', 'codigo_calidad', 'interpretacion_inferida', 'confianza']]
                         .to_dict('records'), style_cell={'fontSize': 11, 'whiteSpace': 'normal', 'textAlign': 'left'})],
    style={'width': '24%', 'padding': '0 12px', 'borderLeft': '1px solid #ddd', 'fontSize': 13})
app = Dash(__name__, title='Calidad de datos SIATA')
app.layout = html.Div([html.H3('Calidad de datos de la red hidrometeorológica · dic 2025-abr 2026'),
                       html.Div([html.Div(pestanas, style={'width': '76%'}), ayuda], style={'display': 'flex'})],
                      style={'fontFamily': 'sans-serif', 'margin': '0 16px'})


#%% CALLBACKS
@callback(Output('tabla_salud', 'data'), Output('tabla_salud', 'columns'),
          Input('fechas_salud', 'start_date'), Input('fechas_salud', 'end_date'))
def tabla_salud(desde, hasta):
    t = salud(Timestamp(desde), Timestamp(hasta) + Timedelta(hours=23, minutes=59))
    return t.to_dict('records'), [{'name': c, 'id': c} for c in t.columns]


@callback(Output('variable', 'options'), Output('variable', 'value'), Input('estacion', 'value'), Input('destino', 'data'),
          State('variable', 'value'))
def variables(estacion, destino, actual):
    v    = list(ban[estacion].columns.get_level_values(0).unique())
    pide = destino['variable'] if destino and destino['estacion'] == estacion else actual
    return v, pide if pide in v else v[0]


@callback(Output('pestanas', 'value'), Output('estacion', 'value'), Output('destino', 'data'),
          Output('fechas_serie', 'start_date'), Output('fechas_serie', 'end_date'),
          Input('tabla_eventos', 'active_cell'), State('tabla_eventos', 'derived_viewport_data'), prevent_initial_call=True)
def abrir_evento(celda, vista):
    if not celda or not vista:
        return (no_update,) * 5
    fila = vista[celda['row']]
    e    = {n: k for k, n in nombres.items()}[fila['estacion']]
    return ('series', e, {'estacion': e, 'variable': fila['variable']},
            str((Timestamp(fila['inicio']) - Timedelta(days=1)).date()), str((Timestamp(fila['fin']) + Timedelta(days=1)).date()))


@callback(Output('grafica_serie', 'figure'), Input('estacion', 'value'), Input('variable', 'value'),
          Input('fechas_serie', 'start_date'), Input('fechas_serie', 'end_date'), Input('capas', 'value'))
def serie(estacion, variable, desde, hasta, capas):
    if variable not in ban[estacion].columns.get_level_values(0):
        return no_update
    d     = ban[estacion][variable].loc[Timestamp(desde):Timestamp(hasta) + Timedelta(hours=23, minutes=59)]
    # agregación según la ventana: más de 3 días a 10 min y más de 20 días a 1 h, para que el navegador
    # dibuje miles de puntos y no cientos de miles; la lluvia se suma y lo demás se promedia
    paso  = '1min' if len(d) <= 4320 else '10min' if len(d) <= 28800 else '1h'
    util  = d['valor'].where(d['bandera_qc'].isin([0, 1]))
    agg   = util.resample(paso).sum(min_count=1) if variable in lluvias else util.resample(paso).mean()
    tira  = d['bandera_qc'].resample(paso).max()
    fig   = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.9, 0.1], vertical_spacing=0.03)
    traza = (Bar(x=agg.index, y=agg, name=f'{variable} ({paso})', marker_color=color['serie']) if variable in lluvias else
             Scattergl(x=agg.index, y=agg, mode='markers', marker={'size': 3, 'color': color['serie']}, name=variable)
             if variable == 'dv' else
             Scattergl(x=agg.index, y=agg, mode='lines', line={'width': 1, 'color': color['serie']}, name=f'{variable} ({paso})'))
    fig.add_trace(traza, row=1, col=1)
    if 'banderas' in capas:
        [fig.add_trace(Scattergl(x=m.index, y=m['valor'], mode='markers', name=n,
                                 marker={'symbol': s, 'size': 6, 'color': color[n]}), row=1, col=1)
         for n, s, b in (('sospechoso', 'triangle-up', 1), ('malo', 'x', 2)) for m in [d[d['bandera_qc'] == b].iloc[::max(1, len(d) // 20000)]]]
    if 'pronostico' in capas and (estacion, variable) in pron_var:
        p = pron[(pron['variable'] == pron_var[(estacion, variable)]) & pron['fecha'].between(agg.index.min(), agg.index.max())]
        for o, g in p.groupby('origen'):
            fig.add_trace(Scatter(x=list(g['fecha']) + list(g['fecha'][::-1]), y=list(g['intervalo_sup']) + list(g['intervalo_inf'][::-1]),
                                  fill='toself', fillcolor='rgba(0,158,115,0.2)', line={'width': 0}, hoverinfo='skip',
                                  showlegend=o == p['origen'].min(), name='intervalo 80 %'), row=1, col=1)
            fig.add_trace(Scatter(x=g['fecha'], y=g['pronostico'], line={'color': color['pronostico'], 'width': 1.5},
                                  showlegend=o == p['origen'].min(), name='pronóstico'), row=1, col=1)
    fig.add_trace(Heatmap(x=tira.index, y=['calidad'], z=[tira.to_numpy()], zmin=0, zmax=9, showscale=False,
                          colorscale=[[0, '#F2F2F2'], [0.05, '#F2F2F2'], [0.05, color['sospechoso']], [0.16, color['sospechoso']],
                                      [0.16, color['malo']], [0.5, color['malo']], [0.5, '#444444'], [1, '#444444']],
                          hovertemplate='%{x}<br>bandera máx.: %{z}<extra></extra>'), row=2, col=1)
    rango = [0, 360] if variable == 'dv' else None
    if variable == 'nivel' and (buenos := d['valor'][d['bandera_qc'].isin([0, 1])].dropna()).size:
        # eje ajustado a los datos buenos y sospechosos: los malos de unos 330 cm aplastarían la serie; se avisa cuántos quedan fuera
        margen = 0.1 * (buenos.max() - buenos.min()) + 1
        rango  = [buenos.min() - margen, buenos.max() + margen]
        fuera  = d['valor'][(d['valor'] < rango[0]) | (d['valor'] > rango[1])]
        fig.add_annotation(text=f'{len(fuera)} minutos fuera del cuadro (hasta {fuera.max():.0f} cm); ver la tabla de anomalías',
                           xref='paper', yref='paper', x=1, y=1.0, xanchor='right', yanchor='bottom', showarrow=False,
                           font={'size': 11}) if len(fuera) else None
    fig.update_yaxes(title_text=f'{variable} [{unidades[variable]}]', row=1, col=1, range=rango)
    fig.update_layout(template='simple_white', margin={'t': 70, 'l': 60, 'r': 10, 'b': 30}, uirevision=f'{estacion}{variable}',
                      legend={'orientation': 'h', 'x': 0, 'y': 1.0, 'yanchor': 'bottom'}, title={'y': 0.98, 'text': f'{nombres[estacion]} · franja inferior: '
                              'gris claro bueno, naranja sospechoso, rojo malo, gris oscuro faltante', 'font': {'size': 12}})
    return fig


@callback(Output('matriz', 'figure'), Output('rezagos', 'figure'), Input('forma', 'value'))
def relaciones(forma):
    m   = spear[forma]
    etq = [c.split(' [')[0] for c in m.columns]
    fm  = Figure(Heatmap(z=m.to_numpy(), x=etq, y=etq, zmin=-1, zmax=1, colorscale='RdBu_r', text=m.round(2).to_numpy(),
                         texttemplate='%{text}', colorbar={'title': 'ρ'}))
    fm.update_layout(template='simple_white', title=f'Spearman, {forma}', yaxis={'autorange': 'reversed'},
                     margin={'t': 40, 'l': 10, 'r': 10, 'b': 10})
    fr  = make_subplots(rows=2, cols=1, vertical_spacing=0.22,
                        subplot_titles=('Nivel 803 con − sin lluvia [cm]; franja: diferencia que daría el azar (95 %)',
                                        'ρ radiación → temperatura, sin ciclo diurno'))
    for (s, g), c in zip(resp.groupby('serie'), ('#0072B2', '#E69F00')):
        h = g['rezago_min'] / 60
        fr.add_trace(Scatter(x=list(h) + list(h[::-1]), y=list(g['nula_p97_5']) + list(g['nula_p2_5'][::-1]), fill='toself',
                             line={'width': 0}, fillcolor=f'rgba({int(c[1:3], 16)},{int(c[3:5], 16)},{int(c[5:7], 16)},0.18)',
                             showlegend=False, hoverinfo='skip'), row=1, col=1)
        fr.add_trace(Scatter(x=h, y=g['diferencia_cm'], name=s, line={'color': c}), row=1, col=1)
    fr.add_trace(Scatter(x=rad_t['rezago_h'], y=rad_t['spearman'], name='radiación → t', line={'color': '#D55E00'}, showlegend=False), row=2, col=1)
    fr.update_xaxes(title_text='rezago [h]')
    fr.update_layout(template='simple_white', margin={'t': 40, 'l': 40, 'r': 10, 'b': 10},
                     legend={'x': 1, 'xanchor': 'right', 'y': 1, 'title': {'text': ''}})
    return fm, fr


if __name__ == '__main__':
    app.run(debug=False)
