"""Rauchtest mit Streamlits AppTest: Start, jedes Preset, jeder Reglerwert, Permalink."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import mwa_constants as C
import mwa_evaluation as E
from mwa_erzeugen import MUENZEN, QUOTEN

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_start_zeigt_die_drei_kennzahlen_des_standardfalls():
    at = _app()
    s = E.Settings()
    assert [m.value for m in at.metric] == [E.prozent(E.wert(r, s.muenzen, s.quote, C.ZEITEN[1])) for r in C.REGELN]


def test_jeder_knopf():
    labels = [b.label for b in _app().button]
    assert labels == list(C.PRESETS)
    for i, label in enumerate(labels):
        at = _app()
        at.button[i].click().run()
        assert not at.exception, label


@pytest.mark.parametrize("muenzen", MUENZEN)
@pytest.mark.parametrize("quote", QUOTEN)
def test_jeder_fall_per_permalink(muenzen, quote):
    at = _app(muenzen=str(muenzen), quote=str(quote))
    assert at.sidebar.select_slider(key="muenzen_slider").value == muenzen
    assert at.sidebar.radio(key="quote_radio").value == quote


def test_unsinn_im_permalink_wird_uebergangen():
    at = _app(muenzen="3", quote="halb")
    assert at.sidebar.select_slider(key="muenzen_slider").value == C.DEFAULT_MUENZEN
    assert at.sidebar.radio(key="quote_radio").value == C.DEFAULT_QUOTE


def test_balkenschieber_an_beiden_raendern():
    for i in (0, -1):
        at = _app()
        at.main.select_slider[0].set_value(int(E.schritte()[i])).run()
        assert not at.exception
