"""
Corre la solución completa en orden: verificación, EDA, Tareas C, B y D y capturas del tablero.

Cada paso lee lo que deja el anterior en data/processed/ y outputs/. Se detiene en el primer error.
Ejecutar desde cualquier carpeta: python scripts/pipeline.py

__author__: "Duvan Nieves"
__version__: "0.0.1"
__status__: "Developer"
__changues__:
    - [2026-12-16][Claude]: Primera versión.
"""
from sys import executable
from pathlib import Path
from subprocess import run

#%% CONFIGURACIÓN
raiz  = Path(__file__).resolve().parents[1]
# capturas_tablero.py necesita kaleido==0.2.1; si no está, el resto igual queda listo
pasos = ['verificar_datos', 'eda', 'tarea_c', 'tarea_b', 'tarea_d', 'capturas_tablero']

#%% EJECUCIÓN
[run([executable, str(raiz / 'scripts' / f'{p}.py')], cwd=raiz, check=True) for p in pasos]
