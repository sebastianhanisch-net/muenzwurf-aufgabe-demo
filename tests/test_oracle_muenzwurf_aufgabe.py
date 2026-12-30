"""Zweiter Rechenweg: der Kern (viele Läufe gleichzeitig, numpy) gegen eine schlichte Fassung mit einem Lauf und Listen.
Beide ziehen dieselben Zufallszahlen in derselben Reihenfolge."""

import math

import numpy as np
import pytest

from mwa_kern import Strom, aufgaben, laufen


def sig(x):
    return 1.0 / (1.0 + math.exp(-x))


def schlicht(regel, pstern, d0, lerner, T, seed, punkte=6):
    s = Strom(seed)
    N = len(pstern)
    d = list(d0)
    b = [0.0] * N
    Q = [[0.0, -x / 5.0] for x in d0]
    anzahl = [0] * N
    kurve = []
    for t in range(T):
        pi = [sig(5.0 * (a - c)) for a, c in Q] if lerner == "q" else [sig(x) for x in d]
        p = [ps * x for ps, x in zip(pstern, pi)]
        if regel == "gleich":
            w = [1.0] * N
        elif regel == "p(1-p)":
            w = [x * (1 - x) for x in p]
        elif regel == "zuwachs":
            w = [x * (1 - y) for x, y in zip(p, pi)]
        else:
            w = [ps - x for ps, x in zip(pstern, p)]
        u0, u1, u2 = (float(x) for x in s.u(3))
        summe, c = 0.0, []
        for x in w:
            summe += x
            c.append(summe)
        i = min(sum(1 for x in c if x < u0 * c[-1]), N - 1)
        eins = u1 < pi[i]
        r = 1.0 if eins and u2 < pstern[i] else 0.0
        anzahl[i] += 1
        if lerner == "reinforce":
            d[i] += 2 * 0.1 * (1 - pi[i]) * r
        elif lerner == "grundlinie":
            d[i] += 2 * 0.1 * (r - b[i]) * ((1 - pi[i]) if eins else -pi[i])
            b[i] += 0.05 * (r - b[i])
        else:
            a = 0 if eins else 1
            Q[i][a] += 0.1 * (r - Q[i][a])
        if (t + 1) % (T // punkte) == 0:
            jetzt = [sig(5.0 * (a - c)) for a, c in Q] if lerner == "q" else [sig(x) for x in d]
            kurve.append(sum(jetzt) / N)
    return np.array(kurve), np.array(anzahl)


@pytest.mark.parametrize("lerner", ["reinforce", "grundlinie", "q"])
@pytest.mark.parametrize("regel", ["gleich", "p(1-p)", "rueckstand", "zuwachs"])
@pytest.mark.parametrize("k", [0, 10])
def test_kern_gleich_schlichter_fassung(lerner, regel, k):
    pstern, d0 = aufgaben(k)
    kurve, anzahl = schlicht(regel, pstern.tolist(), d0.tolist(), lerner, 1800, seed=11 + k)
    R = laufen(regel, pstern, d0, T=1800, M=1, lerner=lerner, seed=11 + k, punkte=6)
    assert np.abs(kurve - R["kurve"]).max() < 1e-9
    assert (R["anzahl"][-1] == anzahl).all()
