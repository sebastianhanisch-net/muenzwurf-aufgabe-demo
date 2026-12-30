"""Konstanten: Regler, Messgrößen, Namen, Farben und Presets."""

from mwa_erzeugen import MUENZEN, QUOTEN

GRIFFE = 20
LAEUFE = 100
UEBUNGEN = 30_000
ZEITEN = (1_500, 6_000, 30_000)   # früh, Mitte (groß angezeigt), Ende
GEKONNT = 0.95

REGELN = ("gleich", "p(1-p)", "rueckstand")
NAME = {"gleich": "Gleich oft", "p(1-p)": "Was mal klappt, mal nicht", "rueckstand": "Nach Rückstand"}
FARBE = {"gleich": "#4c78a8", "p(1-p)": "#d1661c", "rueckstand": "#1b7f6b"}
STRICH = {"gleich": "solid", "p(1-p)": "solid", "rueckstand": "dash"}
BALKEN_REGELN = ("gleich", "p(1-p)")
FARBE_SICHER = "#4c78a8"
FARBE_GLUECK = "#d1661c"

QUOTE_NAME = {0.2: "2 von 10", 0.5: "5 von 10", 0.9: "9 von 10"}
DEFAULT_MUENZEN, DEFAULT_QUOTE = 10, 0.5

PRESETS = {
    "Halb Glückssache": {"muenzen": 10, "quote": 0.5},
    "Alle Griffe sicher": {"muenzen": 0, "quote": 0.5},
    "Nur zwei Münzwürfe": {"muenzen": 2, "quote": 0.5},
    "Fast sicher": {"muenzen": 10, "quote": 0.9},
}
PRESET_HELP = {
    "Halb Glückssache": "Zehn der 20 Griffe rutschen auch richtig ausgeführt jedes zweite Mal ab.",
    "Alle Griffe sicher": "Richtig gegriffen hält das Teil immer: der Fall, für den die Regel gedacht ist.",
    "Nur zwei Münzwürfe": "Schon zwei Glücksgriffe unter 20 ändern das Bild.",
    "Fast sicher": "Richtig gegriffen hält das Teil 9 von 10 Mal.",
}

assert all(p["muenzen"] in MUENZEN and p["quote"] in QUOTEN for p in PRESETS.values())
