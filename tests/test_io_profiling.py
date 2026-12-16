from numpy import nan
from pandas import DataFrame, Timestamp, date_range

from siata_qc.io import regularizar
from siata_qc.profiling import huecos, perfil


def test_regularizar_malla_segundos_y_centinela():
    idx = [Timestamp('2026-01-01 00:00'), Timestamp('2026-01-01 00:01:20'), Timestamp('2026-01-01 00:04')]
    df  = DataFrame({'codigo': 35, 'p1': [0.0, -999.0, 0.254], 'calidad': [1, 151, 1]}, index=idx)
    reg = regularizar(df, desde='2026-01-01 00:00', hasta='2026-01-01 00:05')
    assert len(reg) == 6
    assert reg['p1'].isna().tolist() == [False, True, True, True, False, True]
    assert reg.loc['2026-01-01 00:01', 'calidad'] == 151


def test_regularizar_conserva_primer_registro_del_minuto():
    idx = [Timestamp('2026-01-01 00:00'), Timestamp('2026-01-01 00:00:30')]
    reg = regularizar(DataFrame({'t': [1.0, 2.0], 'calidad': 1}, index=idx), desde='2026-01-01 00:00', hasta='2026-01-01 00:00')
    assert reg['t'].tolist() == [1.0]


def test_huecos_bloques():
    reg = DataFrame({'x': [1, nan, nan, 1, nan]}, index=date_range('2026-01-01', periods=5, freq='1min'))
    assert huecos(reg, ['x'])['minutos'].tolist() == [2, 1]


def test_perfil_racha_y_centinela():
    df = DataFrame({'x': [0.0, 0.0, 0.0, 1.0, -999.0]})
    p  = perfil(df, ['x']).loc['x']
    assert (p['racha_max'], p['valor_racha'], p['centinelas']) == (3, 0.0, 1)
