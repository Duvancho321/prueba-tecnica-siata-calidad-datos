"""
Imágenes estáticas de las vistas del tablero para el resumen ejecutivo (E5).

Usa las mismas funciones de dashboard/app.py, así que la imagen es la figura que ve el usuario.
Requiere kaleido==0.2.1 (la versión que no necesita Chrome). Ejecutar desde la raíz:
python scripts/capturas_tablero.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión.
    - [2026-12-19][Claude]: Salud y anomalías completas.
"""
from sys import path
from pathlib import Path
from plotly import __file__ as plotly_py
from kaleido.scopes.plotly import PlotlyScope
from plotly.graph_objects import Figure, Table

#%% CONFIGURACIÓN
raiz    = Path(__file__).resolve().parents[1]
salida  = raiz / 'outputs' / 'figuras' / 'tarea_f'
path.insert(0, str(raiz / 'dashboard'))
from app import estado_c, eventos, relaciones, salud, serie  # noqa: E402

# plotly 7 trae su propio plotly.min.js; kaleido 0.2.1 lo necesita explícito
scope   = PlotlyScope(plotlyjs=str(Path(plotly_py).parent / 'package_data' / 'plotly.min.js'))
guardar = lambda fig, n, w=1100, h=560: (salida / f'{n}.png').write_bytes(scope.transform(fig.to_plotly_json(), format='png',
                                                                                         width=w, height=h, scale=1.5))
tabla   = lambda t, fondo, titulo: Figure(Table(header={'values': list(t.columns), 'fill_color': '#E8E8E8', 'align': 'left'},
                                                cells={'values': [t[c] for c in t.columns], 'fill_color': fondo, 'align': 'left'}),
                                          layout={'title': {'text': titulo, 'font': {'size': 14}}, 'margin': {'t': 40, 'l': 5, 'r': 5, 'b': 5}})

#%% CAPTURAS
salida.mkdir(parents=True, exist_ok=True)
s       = salud('2025-12-01', '2026-04-30 23:59')
fondo   = [[estado_c[x] + '55' for x in s[c]] if c.startswith('Estado') else ['white'] * len(s) for c in s.columns]
guardar(tabla(s, fondo, 'Salud de la red, 1 dic 2025 a 30 abr 2026. Oportunidad no calculable: los archivos no traen la hora de llegada de cada dato'), 'vista_salud', h=290)
guardar(serie('nivel', 'nivel', '2026-03-10', '2026-03-20', ['banderas']), 'vista_series_nivel')
guardar(serie('meteorologica', 't', '2026-04-14', '2026-04-17', ['banderas', 'pronostico']), 'vista_series_pronostico')
e       = eventos.sort_values('minutos', ascending=False).head(12).astype(object).fillna('—')
guardar(tabla(e, [['white'] * len(e)] * e.shape[1], 'Anomalías: los 12 eventos más largos'), 'vista_anomalias', w=1300, h=670)
fm, fr  = relaciones('sin ciclo diurno')
guardar(fm, 'vista_relaciones_matriz', w=760, h=620)
guardar(fr, 'vista_relaciones_rezagos', w=760, h=640)
