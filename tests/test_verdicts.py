"""Verdikt an von Hand gesetzten Werten."""

import pytest

import mwa_evaluation as E


@pytest.mark.parametrize("frueh,mitte,ende,art,worte", [
    ((0.40, 0.50), (0.80, 0.70), (0.99, 0.92), "warning", ["**vorn** (50 % gegen 40 %)", "**hinten** (70 % gegen 80 %)", "**hinten** (92 % gegen 99 %)"]),
    ((0.40, 0.50), (0.80, 0.85), (0.99, 0.99), "success", ["**vorn**", "**gleichauf** (99 % gegen 99 %)"]),
    ((0.40, 0.404), (0.80, 0.801), (0.99, 0.989), "info", ["**gleichauf** (40 % gegen 40 %)"]),
])
def test_verdikt(frueh, mitte, ende, art, worte):
    gefunden, satz = E.verdict_fall(frueh, mitte, ende)
    assert gefunden == art
    for wort in worte:
        assert wort in satz


def test_zahlen():
    assert E.prozent(0.826) == "83 %"
    assert E.tausend(30000) == "30.000"
