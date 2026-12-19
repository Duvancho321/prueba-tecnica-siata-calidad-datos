from numpy import nan
from pandas import Series, date_range

from siata_qc.anomalies import eventos, metricas
from siata_qc.qc_rules import (rango, salto, persistencia, no_confirmado, coseno_cenital, limites_bsrn, banderas,
                               sospechoso, malo)

idx = date_range('2026-01-01 00:00', periods=6, freq='1min')


def test_rango_y_salto_ignoran_nan():
    s = Series([1.0, 50.0, nan, -2.0, 1.0, 1.5], index=idx)
    assert rango(s, 0, 40).tolist() == [False, True, False, True, False, False]
    assert salto(s, 5).tolist() == [False, True, False, False, False, False]


def test_persistencia_corta_en_nan_y_excluye_ceros():
    s = Series([2.0, 2.0, 2.0, nan, 2.0, 2.0], index=idx)
    assert persistencia(s, 3).tolist() == [True, True, True, False, False, False]
    assert not persistencia(Series(0.0, index=idx), 3, excluir=[0]).any()


def test_no_confirmado_solo_si_el_vecino_esta_seco():
    a = Series([0, 0.254, 0, 0, 0, 0.254], index=idx)
    b = Series([0, 0, 0, 0, 0, 0.254], index=idx)
    assert no_confirmado(a, b, ventana='3min').tolist() == [False, True, False, False, False, False]


def test_coseno_cenital_mediodia_y_medianoche_en_medellin():
    # mediodía solar en Medellín ~17:00 UTC (lon -75,6) y Sol cerca del cenit en marzo
    t = date_range('2026-03-21 05:00', periods=2, freq='12h')
    c = coseno_cenital(t, 6.25, -75.58)
    assert c.iloc[0] < -0.9 and c.iloc[1] > 0.95


def test_limites_bsrn_de_noche_y_al_cenit():
    t   = date_range('2026-01-01 05:00', periods=2, freq='12h')
    lim = limites_bsrn(Series([-0.5, 1.0], index=t), t)
    assert lim['posible'].iloc[0] == 100 and lim['raro'].iloc[0] == 50
    assert 2150 < lim['posible'].iloc[1] < 2250  # enero: Sa ~1406 W/m² en el perihelio


def test_banderas_toma_el_nivel_mas_alto_y_marca_faltante():
    s = Series([1.0, 2.0, nan, 4.0, 5.0, 6.0], index=idx)
    r = {'a': (s > 3, sospechoso), 'b': (s > 4, malo)}
    f = banderas(s, r)
    assert f['bandera_qc'].tolist() == [0, 0, 9, 1, 2, 2]
    assert f['motivo'].tolist() == ['', '', 'faltante', 'a', 'a; b', 'a; b']


def test_eventos_y_metricas():
    m = Series([False, True, True, False, True, False], index=idx)
    assert eventos(m)['minutos'].tolist() == [2, 1]
    r = metricas(m, Series([False, True, False, False, True, True], index=idx))
    assert (r['vp'], r['fp'], r['fn']) == (2, 1, 1)
    assert abs(r['precision'] - 2 / 3) < 1e-9
