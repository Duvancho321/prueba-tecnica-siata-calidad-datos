from numpy import nan
from pandas import Series, date_range

from siata_qc.models import conformal, errores

origen = Series(date_range('2026-04-01', periods=10, freq='1D'))


def test_conformal_usa_solo_origenes_previos():
    real = Series([0.0] * 9 + [100.0])
    inf, sup = Series(-1.0, index=real.index), Series(1.0, index=real.index)
    lo, hi = conformal(real, inf, sup, origen, nivel=0.8, min_n=3)
    assert lo[:3].isna().all()
    # el valor extremo del último origen no puede ensanchar su propio intervalo
    assert hi.iloc[-1] == 0.0 and lo.iloc[-1] == 0.0


def test_errores_cobertura_y_mase():
    real, pred = Series([1.0, 2.0, nan]), Series([1.0, 3.0, 5.0])
    r = errores(real, pred, 2.0, pred - 0.5, pred + 0.5)
    assert r['n'] == 2 and r['mase'] == 0.25 and r['cobertura'] == 0.5
