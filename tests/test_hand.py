"""Die drei Griffe aus „Rechnen von Hand“."""

import numpy as np
import pytest

from mwa_kern import gewichte, sig

# Griff: (pi, Erfolgsquote bei richtigem Griff)
GRIFFE = {"A": (0.10, 1.0), "B": (0.98, 1.0), "C": (0.98, 0.5)}


def zuwachs(pi, pstern, eta=0.1):
    """Mittlerer Zuwachs von pi durch eine Übung: mit Wahrscheinlichkeit p gelingt sie, sonst ändert sich nichts."""
    d = np.log(pi / (1 - pi))
    return pstern * pi * (sig(d + 2 * eta * (1 - pi)) - pi)


def test_gewichte_und_anteile():
    pi = np.array([[g[0] for g in GRIFFE.values()]])
    pstern = np.array([g[1] for g in GRIFFE.values()])
    w = gewichte("p(1-p)", pstern, pi)[0]
    assert np.round(w, 4).tolist() == [0.09, 0.0196, 0.2499]
    assert [int(round(100 * x)) for x in w / w.sum()] == [25, 5, 70]


def test_zuwachs_je_uebung():
    a, b, c = (zuwachs(*GRIFFE[k]) for k in "ABC")
    assert a == pytest.approx(0.00174, abs=5e-6)
    assert b == pytest.approx(0.000077, abs=5e-7)
    assert c == pytest.approx(0.000038, abs=5e-7)
    assert int(round(a / c)) == 45
