"""Kennzahlen aus daten/mwa_daten.npz und das Verdikt. Reine Funktionen (außer dem Laden)."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np

import mwa_constants as C
from mwa_erzeugen import DATEI, schluessel
from mwa_kern import aufgaben

PUNKTE = 60


@dataclass(frozen=True)
class Settings:
    muenzen: int = C.DEFAULT_MUENZEN
    quote: float = C.DEFAULT_QUOTE


@lru_cache(maxsize=1)
def lade():
    with np.load(DATEI) as d:
        return {k: d[k] for k in d.files}


def schritte():
    return np.arange(1, PUNKTE + 1) * (C.UEBUNGEN // PUNKTE)


def stelle(t):
    """Index des Messpunkts nach t Übungen."""
    return int(np.flatnonzero(schritte() == t)[0])


def reihe(regel, muenzen, quote, teil="kurve", probe="haupt"):
    return lade()[schluessel(probe, regel, muenzen, quote) + "|" + teil]


def wert(regel, muenzen, quote, t, probe="haupt"):
    """Mittleres pi nach t Übungen."""
    return float(reihe(regel, muenzen, quote, probe=probe)[stelle(t)])


def glueck(regel, muenzen, quote, t, probe="haupt"):
    """Anteil aller Übungen bis t an schon gekonnten Münzwürfen."""
    return float(reihe(regel, muenzen, quote, "glueck", probe)[stelle(t)])


def sicher(regel, muenzen, quote, t):
    """Anteil der Griffe, die nach t Übungen sicher sitzen (pi >= 0,95), Mittel über die Läufe."""
    return float(reihe(regel, muenzen, quote, "sicher")[stelle(t)])


def griffe(muenzen, quote):
    """(Erfolgsquote bei richtigem Griff, Startwert d) der 20 Griffe."""
    return aufgaben(muenzen, quote if muenzen else 1.0, n=C.GRIFFE)


@dataclass(frozen=True)
class Fall:
    settings: Settings
    schritte: np.ndarray
    kurven: dict   # Regel -> (Messpunkte,)


def fall(s):
    return Fall(s, schritte(), {r: reihe(r, s.muenzen, s.quote) for r in C.REGELN})


def zahl(x, stellen=0):
    return f"{x:.{stellen}f}".replace(".", ",")


def prozent(x):
    return f"{int(round(100 * x))} %"


def tausend(x):
    return f"{int(x):,}".replace(",", ".")


def verdict_fall(frueh, mitte, ende):
    """(Art, Text) aus den Werten (gleich oft, p(1-p)) bei früh, Mitte und Ende; verglichen wird auf ganze Prozent."""
    def v(paar):
        a, b = (int(round(100 * x)) for x in paar)
        return (b > a) - (b < a), a, b

    worte = {1: "vorn", 0: "gleichauf", -1: "hinten"}
    teile = []
    for t, paar in zip(C.ZEITEN, (frueh, mitte, ende)):
        richtung, a, b = v(paar)
        teile.append((t, richtung, a, b))
    satz = "„Was mal klappt, mal nicht“ liegt " + ", ".join(
        f"nach {tausend(t)} Übungen **{worte[r]}** ({b} % gegen {a} %)" for t, r, a, b in teile) + "."
    richtungen = [r for _, r, _, _ in teile]
    if richtungen[1] < 0 or richtungen[2] < 0:
        art = "warning"
    elif richtungen[1] > 0 or richtungen[2] > 0:
        art = "success"
    else:
        art = "info"
    return art, satz


def urteil(f):
    paare = [(float(f.kurven["gleich"][stelle(t)]), float(f.kurven["p(1-p)"][stelle(t)])) for t in C.ZEITEN]
    return verdict_fall(*paare)
