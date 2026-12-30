"""Jede Aussage der Texte gegen die vorgerechneten Daten; dazu zwei Zellen neu gerechnet (passen Daten und Kern noch zusammen?)."""

from pathlib import Path

import numpy as np
import pytest

import mwa_constants as C
import mwa_erzeugen as G
import mwa_evaluation as E
import mwa_texte as T
from mwa_kern import aufgaben, laufen

FRUEH, MITTE, ENDE = C.ZEITEN
ALLE = G.faelle()
MIT_MUENZEN = [f for f in ALLE if f[0]]


def w(regel, k, q, t, probe="haupt"):
    return E.wert(regel, k, q, t, probe)


def test_alle_daten_sind_da():
    daten = E.lade()
    assert len(ALLE) == 16 and len(MIT_MUENZEN) == 15
    for a in G.auftraege():
        assert G.schluessel(*a) + "|kurve" in daten, a


@pytest.mark.parametrize("auftrag", [("haupt", "p(1-p)", 10, 0.5), ("haupt", "gleich", 0, 1.0)])
def test_zelle_neu_gerechnet_gleicht_den_daten(auftrag):
    _, teile = G.rechne(auftrag)
    daten = E.lade()
    for name, werte in teile.items():
        assert np.abs(werte - daten[name]).max() < 1e-5, name


@pytest.mark.parametrize("k,q", ALLE)
def test_an_sicheren_griffen_ist_die_faustregel_nach_6000_nur_in_zwei_faellen_hinten(k, q):
    abstand = E.sicher("p(1-p)", k, q, MITTE) - E.sicher("gleich", k, q, MITTE)
    if (k, q) in ((15, 0.9), (20, 0.9)):
        assert abstand < -0.01
    else:
        assert abstand >= -5e-3


@pytest.mark.parametrize("k,q", ALLE)
def test_frueh_liegt_mal_so_mal_so_vorn(k, q):
    assert w("p(1-p)", k, q, FRUEH) > w("gleich", k, q, FRUEH)


@pytest.mark.parametrize("k,q", MIT_MUENZEN)
def test_mit_muenzwuerfen_liegt_es_in_der_mitte_hinten(k, q):
    assert w("p(1-p)", k, q, MITTE) < w("gleich", k, q, MITTE)


@pytest.mark.parametrize("k,q", ALLE)
def test_am_ende_ist_es_nirgends_vorn_und_rueckstand_nie_schlechter_als_gleich_oft(k, q):
    assert w("p(1-p)", k, q, ENDE) <= w("gleich", k, q, ENDE) + 5e-4
    assert w("rueckstand", k, q, ENDE) >= w("gleich", k, q, ENDE) - 5e-4


def test_ohne_muenzwuerfe_schadet_die_regel_wenig():
    assert 0 < w("gleich", 0, 1.0, MITTE) - w("p(1-p)", 0, 1.0, MITTE) < 0.03
    assert abs(w("gleich", 0, 1.0, ENDE) - w("p(1-p)", 0, 1.0, ENDE)) < 0.005


@pytest.mark.parametrize("k,q", MIT_MUENZEN)
def test_merksatz_mehr_uebungen_an_gekonnten_muenzwuerfen(k, q):
    assert E.glueck("p(1-p)", k, q, ENDE) > E.glueck("gleich", k, q, ENDE)


def test_gegenproben():
    # immer das Höchste bleibt an den Münzwürfen hängen
    assert w("p(1-p)", 10, 0.5, ENDE, "gierig") < 0.4 and E.glueck("p(1-p)", 10, 0.5, ENDE, "gierig") > 0.9
    # gleich schwer: Schaden fast weg; weiter gestreut: größer
    def schaden(probe):
        return w("gleich", 10, 0.5, MITTE, probe) - w("p(1-p)", 10, 0.5, MITTE, probe)
    assert 0 <= schaden("gleich_schwer") < 0.02 < schaden("haupt")
    assert w("gleich", 10, 0.5, ENDE, "weit") - w("p(1-p)", 10, 0.5, ENDE, "weit") > 0.1
    # Q-Lerner: der Schaden verschwindet fast
    assert abs(schaden("q")) < 0.01 < schaden("haupt")
    # geschätzte Erfolgsquote: kaum ein Unterschied
    assert abs(w("p(1-p) geschaetzt", 10, 0.5, MITTE, "fach") - w("p(1-p)", 10, 0.5, MITTE)) < 0.02


def _paar(probe, t, regel="p(1-p)"):
    """(gleich oft, mal klappt’s) bei 10 Münzwürfen."""
    return w("gleich", 10, 0.5, t, probe), w(regel, 10, 0.5, t, probe)


def test_voraussetzung_ganz_schwere_griffe():
    gleich, pq = _paar("ohne_schwere", FRUEH)
    assert pq - gleich < 0.01 < 0.04 < w("p(1-p)", 10, 0.5, FRUEH) - w("gleich", 10, 0.5, FRUEH)


def test_voraussetzung_lage_der_muenzwuerfe():
    gleich, pq = _paar("schwer", MITTE)
    assert 0 < gleich - pq < 0.6 * (w("gleich", 10, 0.5, MITTE) - w("p(1-p)", 10, 0.5, MITTE))
    gleich, pq = _paar("schwer", ENDE)
    assert gleich - pq > w("gleich", 10, 0.5, ENDE) - w("p(1-p)", 10, 0.5, ENDE) + 0.02


def test_voraussetzung_lerntempo():
    gleich, pq = _paar("langsam", MITTE)
    assert pq > gleich          # länger vorn
    gleich, pq = _paar("langsam", ENDE)
    assert pq < gleich          # später doch zurück
    gleich, pq = _paar("schnell", 500)
    assert pq < gleich          # kein Vorsprung am Anfang
    gleich, pq = _paar("schnell", ENDE)
    assert pq < gleich


def test_oft_geuebtes_seltener_waehlen_holt_am_ende_fast_auf():
    rabatt = [w("p(1-p) rabattiert", 10, 0.5, t, "rabatt") for t in (MITTE, ENDE)]
    assert rabatt[0] < w("gleich", 10, 0.5, MITTE) - 0.02
    assert w("gleich", 10, 0.5, ENDE) - rabatt[1] < 0.01


def test_seeds_weichen_wenig_ab():
    for probe in ("seed2", "seed3"):
        for k in (0, 10):
            for regel in C.REGELN:
                assert abs(w(regel, k, 0.5, MITTE, probe) - w(regel, k, 0.5, MITTE)) < 0.015


def test_die_tabellen_der_readme_stammen_aus_den_daten():
    readme = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    for zeile in T.tabellen().splitlines():
        assert zeile in readme, zeile


def test_gleich_schwere_griffe_schwer_und_sehr_schwer():
    for t in (MITTE, ENDE):
        gleich, pq = _paar("gleich_schwer", t)
        assert abs(gleich - pq) < 0.01
    gleich, pq = _paar("sehr_schwer", ENDE)
    assert gleich - pq > 0.15


def test_schnelles_lernen_hat_einen_kurzen_vorsprung():
    pstern, d0 = aufgaben(10)
    kurven = [laufen(r, pstern, d0, T=600, eta=1.0, punkte=6)["kurve"] for r in ("gleich", "p(1-p)")]
    diff = kurven[1] - kurven[0]
    assert diff[0] > 0.02 and diff[-1] < -0.05   # nach 100 Übungen vorn, nach 600 hinten


def test_mit_q_werten_ist_der_vorsprung_nach_500_ein_rueckstand():
    assert w("p(1-p)", 10, 0.5, 500, "q") < w("gleich", 10, 0.5, 500, "q") - 0.05


def test_ohne_schwere_griffe_ist_der_vorsprung_viel_kleiner_und_frueher_vorbei():
    mit = w("p(1-p)", 10, 0.5, 500) - w("gleich", 10, 0.5, 500)
    ohne = w("p(1-p)", 10, 0.5, 500, "ohne_schwere") - w("gleich", 10, 0.5, 500, "ohne_schwere")
    assert 0 < ohne < 0.5 * mit
    assert w("p(1-p)", 10, 0.5, FRUEH, "ohne_schwere") <= w("gleich", 10, 0.5, FRUEH, "ohne_schwere")


@pytest.mark.parametrize("k,q", T.SICHER_FAELLE)
def test_an_sicheren_griffen_gemessen_kommt_der_rueckstand_spaeter(k, q):
    assert E.sicher("p(1-p)", k, q, MITTE) >= E.sicher("gleich", k, q, MITTE) - 5e-3
    assert E.sicher("p(1-p)", k, q, ENDE) <= E.sicher("gleich", k, q, ENDE) + 5e-3


@pytest.mark.parametrize("k,q", ALLE)
def test_der_warum_satz_passt_zum_fall(k, q):
    satz = T.fall_satz(E.Settings(k, q))
    if k == C.GRIFFE:
        assert satz.startswith("**Alle 20 Griffe sind Münzwürfe.**")
        assert ("wenig aus" in satz) == (q == 0.9)
    elif k:
        assert E.glueck("p(1-p)", k, q, ENDE) > E.glueck("gleich", k, q, ENDE) + 0.1 and satz.startswith("**Warum:**")
    else:
        assert satz.startswith("**Ohne Münzwurf-Griffe**")


def test_die_regel_der_ersten_arbeit_liegt_auch_hinten():
    assert w("p(p*-p)", 10, 0.5, MITTE, "arbeit") < w("gleich", 10, 0.5, MITTE)
