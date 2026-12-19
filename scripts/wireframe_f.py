"""
Wireframe del tablero (Tarea F1): cuatro vistas y el panel de ayuda.

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión del wireframe.
"""
from pathlib import Path
from matplotlib.pyplot import figure
from matplotlib.patches import Rectangle

#%% CONFIGURACIÓN
salida = Path(__file__).resolve().parents[1] / 'outputs' / 'figuras' / 'tarea_f' / 'wireframe.png'
gris   = '#999999'
vistas = {
    '1 · Salud de la red': [((0.03, 0.70, 0.94, 0.12), 'Periodo [selector de fechas] · Estación [todas]'),
                            ((0.03, 0.08, 0.94, 0.58), 'Tabla estación × indicador\ncompletitud · oportunidad · validez\n'
                                                       'semáforo con texto (Aceptable / Alerta / Crítico)\ny meta en cada celda')],
    '2 · Series': [((0.03, 0.70, 0.94, 0.12), 'Estación · Variable · Fechas · Capas'),
                   ((0.03, 0.08, 0.94, 0.58), 'Serie (WebGL, agregada según el zoom)\nhuecos sombreados · sospechoso ▲ · malo ✕\n'
                                              'pronóstico e intervalo del 80 %\nlluvia en barras · dirección del viento en puntos 0-360°')],
    '3 · Anomalías': [((0.03, 0.70, 0.94, 0.12), 'Filtros: estación · variable · categoría · duración'),
                      ((0.03, 0.08, 0.94, 0.58), 'Tabla de eventos (inicio, fin, minutos, motivo,\n'
                                                 'categoría, código SIATA) ordenable\nclic en una fila → abre la serie en esa fecha')],
    '4 · Relaciones': [((0.03, 0.70, 0.94, 0.12), 'Forma: original · sin ciclo diurno · diferencia'),
                       ((0.03, 0.08, 0.45, 0.58), 'Matriz de Spearman\n(el título dice la forma)'),
                       ((0.52, 0.08, 0.45, 0.58), 'Rezagos:\nlluvia → nivel\nradiación → temperatura')]}

#%% FIGURA
fig = figure(figsize=(12, 7.5))
gs  = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.55], wspace=0.08, hspace=0.18)
for (titulo, cajas), pos in zip(vistas.items(), ((0, 0), (0, 1), (1, 0), (1, 1))):
    ax = fig.add_subplot(gs[pos])
    ax.add_patch(Rectangle((0, 0), 1, 1, fill=False, ec='#000000', lw=1.2))
    [(ax.add_patch(Rectangle(xy[:2], *xy[2:], fill=False, ec=gris, lw=0.8, ls='--')),
      ax.text(xy[0] + xy[2] / 2, xy[1] + xy[3] / 2, txt, ha='center', va='center', fontsize=8))
     for xy, txt in cajas]
    ax.set(xlim=(-0.01, 1.01), ylim=(-0.01, 1.01), title=titulo)
    ax.axis('off')
    ax.title.set(fontweight='bold', fontsize=10, ha='left', x=0)
ax = fig.add_subplot(gs[:, 2])
ax.add_patch(Rectangle((0, 0), 1, 1, fill=False, ec='#000000', lw=1.2))
ax.text(0.06, 0.95, 'Ayuda (panel lateral)\n\n· Qué mide cada indicador\n  y sus umbrales\n· Banderas 0/1/2/9\n  y qué regla las puso\n'
        '· Diccionario de códigos\n  de calidad inferido\n· Supuestos: piranómetro\n  en UTC, ciclo diurno\n  restado por mes y hora\n'
        '· Cómo leer la banda\n  del pronóstico', va='top', fontsize=8)
ax.set(xlim=(-0.01, 1.01), ylim=(-0.01, 1.01))
ax.axis('off')
fig.suptitle('Barra superior: pestañas 1-4 · botón de ayuda', x=0.125, ha='left', fontsize=9, color=gris)
fig.savefig(salida, dpi=150, bbox_inches='tight')
