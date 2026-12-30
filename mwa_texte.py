"""Alle Anzeigetexte. Zahlen, die aus der Vorberechnung stammen, werden hier aus den Daten eingesetzt."""

import mwa_constants as C
import mwa_evaluation as E
from mwa_erzeugen import faelle

EINLEITUNG = """
Ein Roboterarm übt **20 Griffe**. Was soll er als Nächstes üben? Eine beliebte Antwort: **das, was mal klappt und mal nicht**. Was immer gelingt, kann er
schon; was nie gelingt, ist noch zu schwer. Aber was, wenn bei manchen Griffen das Teil **auch beim richtigen Griff** manchmal abrutscht?

Unten: **✏️ Rechnen von Hand**, **🔬 Fachteil**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""

ABLAUF = """
Bei jedem Griff gibt es eine **richtige** und eine falsche Art. Am Anfang wählt der Arm je nach Griff selten bis jedes zweite Mal die richtige. **Gelingt**
eine Übung, wählt er die richtige Art künftig häufiger; misslingt sie, ändert sich nichts. Jeder Griff wird für sich gelernt. Bei manchen Griffen hält das
Teil auch richtig gegriffen nur manchmal: die **Münzwurf-Griffe**.

Verglichen wird nur, **wie der nächste Übungsgriff gewählt wird**:

* **Gleich oft:** jeder Griff mit derselben Wahrscheinlichkeit.
* **Was mal klappt, mal nicht:** im Verhältnis p · (1 − p), wobei p die Erfolgsquote ist. Am häufigsten also Griffe mit p nahe einer Hälfte, fast nie
  solche, die immer oder nie gelingen.
* **Nach Rückstand:** im Verhältnis dessen, was noch fehlt: bestmögliche Erfolgsquote minus heutige. Diese Regel **muss wissen**, wie gut ein Griff
  überhaupt werden kann.
"""

MERKSATZ = (
    "**Merksatz für diese Griffe und diesen Lerner:** „Was mal klappt, mal nicht“ bringt anfangs schneller voran. Ist ein Griff aber von Natur aus Glückssache, wird er "
    "weitergeübt, obwohl der Arm ihn längst kann, und das Übrige bleibt liegen."
)


def fall_satz(s):
    mitte, ende = C.ZEITEN[1], C.ZEITEN[2]
    if s.muenzen == 0:
        return (f"**Ohne Münzwurf-Griffe** schadet die Regel wenig: nach {E.tausend(mitte)} Übungen {E.prozent(E.wert('p(1-p)', 0, s.quote, mitte))} gegen "
                f"{E.prozent(E.wert('gleich', 0, s.quote, mitte))} bei „gleich oft“, nach {E.tausend(ende)} {E.prozent(E.wert('p(1-p)', 0, s.quote, ende))} "
                f"gegen {E.prozent(E.wert('gleich', 0, s.quote, ende))}.")
    if s.muenzen == C.GRIFFE:
        mit, ohne = (E.sicher(r, s.muenzen, s.quote, ende) for r in ("p(1-p)", "gleich"))
        satz = (f"**Alle {C.GRIFFE} Griffe sind Münzwürfe.** Nach {E.tausend(ende)} Übungen sitzen mit „{C.NAME['p(1-p)']}“ "
                f"**{E.prozent(mit)}** der Griffe sicher (richtige Art in mindestens {E.prozent(C.GEKONNT)} der Fälle), mit „gleich oft“ {E.prozent(ohne)}.")
        return satz + (" Hier macht die Regel also wenig aus." if ohne - mit < 0.05 else "")
    return (f"**Warum:** Mit „{C.NAME['p(1-p)']}“ gingen **{E.prozent(E.glueck('p(1-p)', s.muenzen, s.quote, ende))}** aller {E.tausend(ende)} Übungen an "
            f"Münzwurf-Griffe, die der Arm schon konnte (in mindestens {E.prozent(C.GEKONNT)} der Fälle richtig), mit „gleich oft“ "
            f"{E.prozent(E.glueck('gleich', s.muenzen, s.quote, ende))}.")


def griffe_satz(pstern, anzahl):
    muenz = pstern < 1
    if not muenz.any():
        return f"{E.tausend(anzahl.sum())} Übungen, keine Münzwurf-Griffe."
    anteil = float(anzahl[muenz].sum() / anzahl.sum())
    return f"{E.prozent(anteil)} der Übungen gingen an die Münzwurf-Griffe (sie sind {int(muenz.sum())} von 20)."


GRIFFE_ERKLAERUNG = (
    "Oben je Griff, wie oft der Arm die richtige Art wählt; unten, wie oft der Griff schon geübt wurde. **Orange** sind die Münzwurf-Griffe. "
    "Links stehen die anfangs schweren Griffe. Mittel über 100 Läufe."
)

VON_HAND = """
Drei Griffe, gewählt nach „was mal klappt, mal nicht“:

| Griff | richtig gewählt | Erfolgsquote p | p · (1 − p) | Anteil der Übungen | Zuwachs je Übung |
|---|---|---|---|---|---|
| A: neu, hält sicher | 10 % | 0,10 | 0,0900 | 25 % | 0,00174 |
| B: gekonnt, hält sicher | 98 % | 0,98 | 0,0196 | 5 % | 0,000077 |
| C: gekonnt, Münzwurf | 98 % | 0,49 | 0,2499 | **70 %** | 0,000038 |

**Anteil:** 0,2499 von zusammen 0,3595 sind rund 70 %. **Zuwachs:** um so viel steigt im Mittel die Wahrscheinlichkeit für die richtige Art durch eine
Übung. C bekommt die meisten Übungen, obwohl eine Übung an A das **45-Fache** bringt.
"""


SICHER_FAELLE = ((0, 0.5), (2, 0.5), (10, 0.5), (10, 0.9), (10, 0.2), (20, 0.5))


def _sicher_tabelle():
    zeiten = C.ZEITEN[1:]
    zeilen = ["| Münzwurf-Griffe | hält richtig | " + " | ".join(f"nach {E.tausend(t)}" for t in zeiten) + " |", "|---|---|" + "---|" * len(zeiten)]
    for k, q in SICHER_FAELLE:
        zellen = [f"{E.prozent(E.sicher('gleich', k, q, t))} · {E.prozent(E.sicher('p(1-p)', k, q, t))}" for t in zeiten]
        zeilen.append(f"| {k} | {C.QUOTE_NAME[q] if k else '–'} | " + " | ".join(zellen) + " |")
    return "\n".join(zeilen)


def _zelle(k, q, t, probe="haupt", regeln=C.REGELN):
    return " · ".join(E.prozent(E.wert(r, k, q, t, probe)) for r in regeln)


def tabellen():
    zeilen = ["| Münzwurf-Griffe | hält richtig | " + " | ".join(f"nach {E.tausend(t)}" for t in C.ZEITEN) + " |", "|---|---|" + "---|" * len(C.ZEITEN)]
    for k, q in faelle():
        zeilen.append(f"| {k} | {C.QUOTE_NAME[q] if k else '–'} | " + " | ".join(_zelle(k, q, t) for t in C.ZEITEN) + " |")
    proben = ["| Geändert | " + " | ".join(f"nach {E.tausend(t)}" for t in C.ZEITEN) + " |", "|---|" + "---|" * len(C.ZEITEN)]
    for name, regel, text in PROBEN_TEXT:
        zellen = []
        for t in C.ZEITEN:
            # "rabatt" und "arbeit" haben nur die andere Regel; „gleich oft“ ist dort das aus der Hauptmessung
            gleich = E.wert("gleich", 10, 0.5, t, "haupt" if name in ("rabatt", "arbeit") else name)
            zellen.append(f"{E.prozent(gleich)} · {E.prozent(E.wert(regel, 10, 0.5, t, name))}")
        proben.append(f"| {text} | " + " | ".join(zellen) + " |")
    return (
        "**So oft wählt der Arm den richtigen Griff** (Mittel über 20 Griffe und 100 Läufe). Je Zelle: gleich oft · was mal klappt, mal nicht · nach "
        "Rückstand.\n\n" + "\n".join(zeilen)
        + "\n\n**Gegenproben** mit 10 Münzwürfen (5 von 10). Je Zelle: gleich oft · was mal klappt, mal nicht (bei den letzten Zeilen ist die "
        "zweite Zahl die dort genannte Regel).\n\n" + "\n".join(proben)
        + "\n\n**Anderes Maß: Anteil der Griffe, die schon sicher sitzen** (richtige Art in mindestens 95 % der Fälle). Je Zelle: gleich oft · was "
        "mal klappt, mal nicht.\n\n" + _sicher_tabelle()
    )


PROBEN_TEXT = (
    ("haupt", "p(1-p)", "nichts (zum Vergleich)"),
    ("grundlinie", "p(1-p)", "Lerner, bei dem auch Misserfolge etwas ändern (im Mittel derselbe Lernschritt)"),
    ("q", "p(1-p)", "Lerner mit je einem Schätzwert pro Art (Q-Werte)"),
    ("gleich_schwer", "p(1-p)", "alle Griffe anfangs gleich (12 % richtig)"),
    ("sehr_schwer", "p(1-p)", "alle Griffe anfangs gleich und sehr schwer (2 % richtig)"),
    ("ohne_schwere", "p(1-p)", "keine ganz schweren Griffe dabei"),
    ("weit", "p(1-p)", "Griffe anfangs noch verschiedener schwer"),
    ("schwer", "p(1-p)", "die Münzwürfe sind gerade die schwersten Griffe"),
    ("langsam", "p(1-p)", "je Erfolg ein Fünftel so viel gelernt"),
    ("schnell", "p(1-p)", "je Erfolg zehnmal so viel gelernt"),
    ("halb", "p(1-p)", "jede zweite Übung (im Mittel) zufällig"),
    ("rabatt", "p(1-p) rabattiert", "oft Geübtes wird seltener gewählt: p · (1 − p) / (1 + bisherige Übungen)"),
    ("gierig", "p(1-p)", "immer der höchste Wert statt im Verhältnis"),
    ("arbeit", "p(p*-p)", "Regel der ersten Arbeit: p · (p* − p), braucht p*"),
)


FACHTEIL = """
**Aufbau.** 20 Griffe, je zwei Arten. π ist die Wahrscheinlichkeit für die richtige, π = 1/(1 + e^(−d)); die Startwerte von d liegen gleichmäßig zwischen −4
und 0 (π zwischen 2 % und 50 %), die Münzwurf-Griffe sind gleichmäßig über die Schwierigkeiten verteilt
(bei k Stück die Plätze ⌊(j + ½) · 20/k⌋ mit j = 0 … k−1, von schwer nach leicht gezählt ab 0). Nur ein Erfolg ändert etwas: d += 0,2 · (1 − π).
Die Regeln bekommen die **wahre** Erfolgsquote p = p* · π.

**Literatur.** Das Lernmodell stammt aus Tzannetos, Ribeiro, Kamalaruban und Singla (2023),
[Proximal Curriculum for Reinforcement Learning Agents](https://arxiv.org/abs/2304.12877). Ihre Regel ist p · (p* − p) und braucht p*. Weil man p* meist
nicht kennt, setzen sie in den Versuchen p* = 1; dann ist es p · (1 − p). Der erwartete Zuwachs in diesem Lernmodell ist 2η · p · (1 − p/p*).
Rutherford u. a. (2024), [No Regrets](https://arxiv.org/abs/2408.15099), wählen nach p · (1 − p) und beschränken das **selbst** auf Aufgaben ohne Zufall mit
Erfolg oder Misserfolg. Beide wählen schärfer als diese Demo: die erste Arbeit per Softmax, die zweite gleichverteilt aus den besten K, gemischt mit neuen
Aufgaben. Hier wird im Verhältnis zum Wert gewählt. Die Demo zeigt an einem kleinen Modell, warum die Einschränkung auf Aufgaben ohne Zufall zählt. Die
Verfahren beider Arbeiten beurteilt sie nicht.
"""

GRENZEN = """
| Annahme | Was passiert, wenn sie nicht gilt |
|---|---|
| **Gewählt wird im Verhältnis zum Wert** | Wer immer den höchsten Wert nimmt, steht viel schlechter da: bei 10 Münzwürfen bleibt er an ihnen hängen. Andere Arten zu wählen (Softmax, die besten K) geben andere Zahlen und sind hier nicht gemessen. |
| **Griffe anfangs verschieden schwer, darunter sehr schwere** | Starten alle bei 12 % richtig, ist der Schaden fast weg; starten alle bei 2 %, bleibt er. Fehlen die ganz schweren, ist der Vorsprung am Anfang viel kleiner und früher vorbei (Tabelle im Fachteil). |
| **Münzwürfe über die Schwierigkeiten verteilt** | Sind es gerade die schwersten Griffe, ist der Rückstand nach 6.000 Übungen kleiner, nach 30.000 größer (Tabelle im Fachteil). |
| **Dieses Lerntempo** | Lernt der Arm je Erfolg viel weniger, liegt „was mal klappt, mal nicht“ länger vorn; lernt er viel mehr, ist der Vorsprung schon nach wenigen hundert Übungen vorbei. Zurück fällt es in beiden Fällen später doch. |
| **Gemessen wird das Mittel über alle Griffe** | Zählt man nur die schon sicher sitzenden Griffe (ab 95 %), liegt „was mal klappt, mal nicht“ nach 6.000 Übungen meist noch vorn oder gleichauf; bei 15 und 20 Münzwürfen, die 9 von 10 Mal halten, schon knapp dahinter (Tabelle im Fachteil für ausgewählte Fälle). |
| **Gewählt wird nur nach dem Wert** | Wird oft Geübtes zusätzlich seltener gewählt, ist am Ende fast alles aufgeholt, unterwegs bleibt ein Rückstand. |
| **Dieses Lernmodell** | Ein Lerner, der für jede Art einen Wert schätzt (Q-Werte), kann die Griffe hier so schnell, dass der Schaden fast verschwindet; der Vorsprung am Anfang ist bei ihm schon nach 500 Übungen ein Rückstand. Wie groß beides ist, gehört zum Lerner. |
| **Jeder Griff für sich** | Ob Üben an einem Griff bei anderen hilft, ist nicht Teil des Modells. |
| **Die Erfolgsquote ist bekannt** | Schätzt man p aus 10 Extra-Versuchen je Griff, die nicht als Übung zählen und alle 100 Übungen erneuert werden, ändert sich wenig. Ohne solche Gratis-Versuche kann es anders aussehen. |
| **„Nach Rückstand“ kennt die bestmögliche Quote** | Diese weiß man oft nicht; die Regel ist der Vergleich, kein Rezept. |
"""

FORMELN = r"""
| Symbol | Bedeutung |
|---|---|
| $\pi_i$ | Wahrscheinlichkeit, bei Griff $i$ die richtige Art zu wählen; $\pi_i = 1/(1 + e^{-d_i})$ |
| $p_i^*$ | Erfolgsquote bei richtiger Art (1 oder der Münzwurf-Wert) |
| $p_i = p_i^* \pi_i$ | beobachtbare Erfolgsquote |

**Lernen** (REINFORCE mit Belohnung 1 nur bei Erfolg, $\eta = 0{,}1$): nach einem Erfolg an Griff $i$ ist $d_i \leftarrow d_i + 2\eta(1 - \pi_i)$, sonst bleibt
alles.

**Wahl.** Griff $i$ mit Wahrscheinlichkeit $w_i / \sum_j w_j$:

$$w_i = 1 \quad\text{(gleich oft)}, \qquad w_i = p_i(1 - p_i) \quad\text{(mal klappt’s, mal nicht)}, \qquad w_i = p_i^* - p_i \quad\text{(Rückstand)}.$$

**Kennzahl.** $\frac{1}{20}\sum_i \pi_i$, Mittel über 100 Läufe.
"""
