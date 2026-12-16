from numpy import pi, sin, arange
from pandas import Series, date_range
from siata_qc.relations import con_menos_sin, sin_ciclo


def test_sin_ciclo_quita_un_ciclo_diario_puro():
    t = date_range('2026-01-01', periods=24 * 60, freq='h')
    x = Series(5 + 3 * sin(2 * pi * t.hour / 24), index=t)
    assert sin_ciclo(x).abs().max() < 1e-9


def test_con_menos_sin_ve_la_respuesta_con_su_rezago():
    t = date_range('2026-01-01', periods=200, freq='30min')
    r = Series((arange(200) % 20 == 0).astype(float), index=t)
    a = r.shift(2, fill_value=0) * 4
    d = con_menos_sin(a, r, range(0, 4))
    assert d[2] == 4 and abs(d[0]) < 0.5
