"""Zufallsstrom, Aufgaben, Gewichte und Eigenschaften des Lernens."""

import numpy as np
import pytest

from mwa_kern import LERNER, REGELN, Strom, aufgaben, gewichte, laufen


def test_splitmix64_bekannte_werte():
    roh = [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]
    assert Strom(0).u(3).tolist() == [(x >> 11) / (1 << 53) for x in roh]


@pytest.mark.parametrize("k", [0, 2, 5, 10, 15, 20])
def test_aufgaben_haben_k_muenzwuerfe_ueber_die_schwierigkeiten_verteilt(k):
    pstern, d0 = aufgaben(k, 0.5)
    assert (pstern == 0.5).sum() == k and (pstern == 1).sum() == 20 - k
    assert d0[0] == -4 and d0[-1] == 0 and (np.diff(d0) > 0).all()
    if 0 < k < 20:
        stellen = np.flatnonzero(pstern == 0.5)
        assert stellen.min() < 10 <= stellen.max()


def test_bei_sicheren_aufgaben_ist_die_regel_der_arbeit_gleich_p_mal_eins_minus_p():
    pi = Strom(3).u(40).reshape(2, 20)
    eins = np.ones(20)
    assert (gewichte("zuwachs", eins, pi) == gewichte("p(1-p)", eins, pi)).all()


def test_wo_nichts_zu_holen_ist_wird_gleich_oft_geuebt():
    w = gewichte("rueckstand", np.ones(3), np.ones((1, 3)))
    assert w.tolist() == [[1.0, 1.0, 1.0]]


def test_muenzwuerfe_als_schwerste_griffe():
    pstern, d0 = aufgaben(4, 0.2, lage="schwer")
    assert pstern[:4].tolist() == [0.2] * 4 and (pstern[4:] == 1).all()
    with pytest.raises(ValueError):
        aufgaben(4, 0.2, lage="leicht")


def test_rabatt_waehlt_oft_geuebtes_seltener():
    pi = np.full((1, 2), 0.5)
    w = gewichte("p(1-p) rabattiert", np.ones(2), pi, geuebt=np.array([[0.0, 3.0]]))
    assert w.tolist() == [[0.25, 0.0625]]


@pytest.mark.parametrize("regel", REGELN)
def test_beim_grundlerner_sinkt_nie_etwas_und_jede_uebung_wird_gezaehlt(regel):
    pstern, d0 = aufgaben(10)
    R = laufen(regel, pstern, d0, T=2_000, M=5, punkte=20)
    assert (np.diff(R["pi"], axis=0) >= -1e-12).all()
    assert R["anzahl"][-1].sum() == pytest.approx(2_000)
    assert R["kurve"][-1] == pytest.approx(R["pi"][-1].mean())


@pytest.mark.parametrize("lerner", LERNER)
def test_alle_lerner_lernen(lerner):
    pstern, d0 = aufgaben(0)
    R = laufen("gleich", pstern, d0, T=4_000, M=5, punkte=4, lerner=lerner)
    assert R["kurve"][-1] > R["kurve"][0]


def test_unbekannte_regel_und_lerner():
    pstern, d0 = aufgaben(0)
    with pytest.raises(ValueError):
        laufen("alles", pstern, d0, T=10)
    with pytest.raises(ValueError):
        laufen("gleich", pstern, d0, T=10, lerner="netz")


def test_die_regel_der_ersten_arbeit():
    pi = np.array([[0.5, 0.5]])
    pstern = np.array([1.0, 0.5])
    assert gewichte("p(p*-p)", pstern, pi).tolist() == [[0.25, 0.0625]]
