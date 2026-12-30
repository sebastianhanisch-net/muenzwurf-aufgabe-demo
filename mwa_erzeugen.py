"""Rechnet daten/mwa_daten.npz aus: die 16 Fälle der Regler mit je drei Regeln (Kurve, je Aufgabe pi und Übungen) und die
Gegenproben für den Fachteil.

Aufruf: python mwa_erzeugen.py [--prozesse 2]"""

import argparse
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from mwa_kern import aufgaben, laufen

DATEI = Path(__file__).resolve().parent / "daten" / "mwa_daten.npz"
MUENZEN = (0, 2, 5, 10, 15, 20)
QUOTEN = (0.2, 0.5, 0.9)
DREI = ("gleich", "p(1-p)", "rueckstand")

# Gegenproben (Fachteil): Name -> (Regeln, Zusatz für aufgaben, Zusatz für laufen); je ohne und mit 10 Münzwürfen
PROBEN = {
    "seed2": (DREI, {}, {"seed": 2}),
    "seed3": (DREI, {}, {"seed": 3}),
    "grundlinie": (DREI, {}, {"lerner": "grundlinie"}),
    "q": (DREI, {}, {"lerner": "q"}),
    "gleich_schwer": (DREI, {"von": -2.0, "bis": -2.0}, {}),
    "weit": (DREI, {"von": -6.0, "bis": 2.0}, {}),
    "fach": (("zuwachs", "p(1-p) geschaetzt"), {}, {}),
    "halb": (("gleich", "p(1-p)"), {}, {"halb": True}),
    "gierig": (("gleich", "p(1-p)"), {}, {"gierig": True}),
    "ohne_schwere": (("gleich", "p(1-p)"), {"von": -2.0, "bis": 0.0}, {}),
    "schwer": (("gleich", "p(1-p)"), {"lage": "schwer"}, {}),
    "langsam": (("gleich", "p(1-p)"), {}, {"eta": 0.02}),
    "schnell": (("gleich", "p(1-p)"), {}, {"eta": 1.0}),
    "rabatt": (("p(1-p) rabattiert",), {}, {}),
    "sehr_schwer": (("gleich", "p(1-p)"), {"von": -4.0, "bis": -4.0}, {}),
    "arbeit": (("p(p*-p)",), {}, {}),
}


def faelle():
    return [(0, 1.0)] + [(k, q) for k in MUENZEN[1:] for q in QUOTEN]


def schluessel(probe, regel, k, q):
    return f"{probe}|{regel}|{k}|{q if k else 1.0}"


def auftraege():
    aus = [("haupt", regel, k, q) for k, q in faelle() for regel in DREI]
    aus += [(name, regel, k, 0.5 if k else 1.0) for name, (regeln, _, _) in PROBEN.items() for k in (0, 10) for regel in regeln]
    return aus


def rechne(auftrag):
    probe, regel, k, q = auftrag
    _, wie, kw = PROBEN.get(probe, ((), {}, {}))
    pstern, d0 = aufgaben(k, q, **wie)
    R = laufen(regel, pstern, d0, **kw)
    s = schluessel(probe, regel, k, q)
    teile = {s + "|kurve": R["kurve"].astype(np.float32), s + "|glueck": R["an_gelerntem_glueck"].astype(np.float32)}
    if probe == "haupt":
        teile[s + "|pi"] = R["pi"].astype(np.float32)
        teile[s + "|sicher"] = R["sicher"].astype(np.float32)
        teile[s + "|anzahl"] = R["anzahl"].astype(np.float32)
    return auftrag, teile


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prozesse", type=int, default=2)
    args = p.parse_args()
    daten = dict(np.load(DATEI)) if DATEI.exists() else {}
    offen = [a for a in auftraege() if schluessel(*a) + "|kurve" not in daten]
    print(f"{len(offen)} von {len(auftraege())} Aufträgen offen", flush=True)
    DATEI.parent.mkdir(exist_ok=True)
    with Pool(args.prozesse) as pool:
        for i, (auftrag, teile) in enumerate(pool.imap_unordered(rechne, offen), 1):
            daten.update(teile)
            np.savez_compressed(DATEI, **daten)
            print(i, *auftrag, flush=True)
    print("FERTIG")


if __name__ == "__main__":
    main()
