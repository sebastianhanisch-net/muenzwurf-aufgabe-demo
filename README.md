# Die Münzwurf-Aufgabe – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-muenzwurf-aufgabe-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/muenzwurf-aufgabe-demo)

Ein Roboterarm übt 20 Griffe. Was soll er als Nächstes üben? Eine verbreitete Kennzahl dafür ist p·(1−p), p die
Erfolgsquote: groß bei dem, **was mal klappt und mal nicht**. Die Demo wählt im Verhältnis dazu. Die Demo zeigt, was passiert, wenn bei manchen Griffen das Teil **auch beim richtigen Griff** manchmal abrutscht.

* **Gleich oft:** jeder Griff gleich häufig.
* **Was mal klappt, mal nicht:** im Verhältnis p·(1−p).
* **Nach Rückstand:** im Verhältnis bestmögliche minus heutige Erfolgsquote (muss die bestmögliche kennen).

Verwandt: [Leicht zuerst?](https://github.com/sebastianhanisch-net/leicht-zuerst-demo) (wo eine Übungsfahrt beginnt).

## Merksatz

> **Für diese Griffe und diesen Lerner:** „Was mal klappt, mal nicht“ bringt anfangs schneller voran. Ist ein Griff aber von Natur aus Glückssache, wird er weitergeübt, obwohl
> der Arm ihn längst kann, und das Übrige bleibt liegen.

## Modell

* 20 Griffe, je eine richtige und eine falsche Art; π = Wahrscheinlichkeit für die richtige, π = 1/(1+e^(−d)).
* **Lernen** (REINFORCE, Modell wie bei Tzannetos u. a. 2023): nur ein Erfolg ändert etwas, d += 2·0,1·(1−π). Jeder Griff für sich.
* Startwerte d gleichmäßig von −4 bis 0; Münzwurf-Griffe (Erfolg bei richtiger Art nur mit 2, 5 oder 9 von 10) gleichmäßig über die Schwierigkeiten verteilt
  (bei k Stück die Plätze ⌊(j+½)·20/k⌋, j = 0 … k−1, ab dem schwersten Griff als Platz 0 gezählt).
* **Kennzahl:** Mittel von π über alle 20 Griffe, Mittel über 100 Läufe, nach 1.500, 6.000 und 30.000 Übungen. Die Regeln bekommen die wahre Erfolgsquote.
* Zufallsquelle SplitMix64.

## Befunde

**So oft wählt der Arm den richtigen Griff** (Mittel über 20 Griffe und 100 Läufe). Je Zelle: gleich oft · was mal klappt, mal nicht · nach Rückstand.

| Münzwurf-Griffe | hält richtig | nach 1.500 | nach 6.000 | nach 30.000 |
|---|---|---|---|---|
| 0 | – | 53 % · 58 % · 52 % | 91 % · 90 % · 97 % | 100 % · 100 % · 100 % |
| 2 | 2 von 10 | 50 % · 56 % · 51 % | 86 % · 85 % · 93 % | 99 % · 99 % · 99 % |
| 2 | 5 von 10 | 52 % · 57 % · 51 % | 90 % · 84 % · 97 % | 100 % · 99 % · 100 % |
| 2 | 9 von 10 | 53 % · 57 % · 51 % | 91 % · 88 % · 97 % | 100 % · 99 % · 100 % |
| 5 | 2 von 10 | 46 % · 52 % · 49 % | 80 % · 78 % · 86 % | 98 % · 94 % · 99 % |
| 5 | 5 von 10 | 49 % · 53 % · 48 % | 87 % · 79 % · 96 % | 100 % · 98 % · 100 % |
| 5 | 9 von 10 | 52 % · 57 % · 51 % | 91 % · 85 % · 97 % | 100 % · 99 % · 100 % |
| 10 | 2 von 10 | 39 % · 45 % · 44 % | 69 % · 67 % · 73 % | 97 % · 85 % · 99 % |
| 10 | 5 von 10 | 45 % · 49 % · 44 % | 83 % · 71 % · 94 % | 99 % · 92 % · 99 % |
| 10 | 9 von 10 | 51 % · 55 % · 50 % | 90 % · 82 % · 97 % | 100 % · 99 % · 100 % |
| 15 | 2 von 10 | 32 % · 38 % · 36 % | 58 % · 56 % · 59 % | 94 % · 76 % · 98 % |
| 15 | 5 von 10 | 41 % · 45 % · 40 % | 78 % · 65 % · 90 % | 99 % · 86 % · 99 % |
| 15 | 9 von 10 | 51 % · 55 % · 49 % | 90 % · 79 % · 97 % | 100 % · 99 % · 100 % |
| 20 | 2 von 10 | 25 % · 29 % · 23 % | 47 % · 46 % · 45 % | 92 % · 64 % · 97 % |
| 20 | 5 von 10 | 37 % · 41 % · 34 % | 73 % · 60 % · 85 % | 99 % · 79 % · 99 % |
| 20 | 9 von 10 | 50 % · 54 % · 48 % | 89 % · 78 % · 97 % | 100 % · 98 % · 100 % |

**Gegenproben** mit 10 Münzwürfen (5 von 10). Je Zelle: gleich oft · was mal klappt, mal nicht (bei den letzten Zeilen ist die zweite Zahl die dort genannte Regel).

| Geändert | nach 1.500 | nach 6.000 | nach 30.000 |
|---|---|---|---|
| nichts (zum Vergleich) | 45 % · 49 % | 83 % · 71 % | 99 % · 92 % |
| Lerner, bei dem auch Misserfolge etwas ändern (im Mittel derselbe Lernschritt) | 45 % · 49 % | 83 % · 71 % | 99 % · 92 % |
| Lerner mit je einem Schätzwert pro Art (Q-Werte) | 94 % · 93 % | 95 % · 95 % | 95 % · 95 % |
| alle Griffe anfangs gleich (12 % richtig) | 48 % · 52 % | 95 % · 94 % | 99 % · 99 % |
| alle Griffe anfangs gleich und sehr schwer (2 % richtig) | 2 % · 4 % | 22 % · 40 % | 99 % · 80 % |
| keine ganz schweren Griffe dabei | 73 % · 73 % | 96 % · 96 % | 99 % · 99 % |
| Griffe anfangs noch verschiedener schwer | 45 % · 49 % | 66 % · 61 % | 88 % · 72 % |
| die Münzwürfe sind gerade die schwersten Griffe | 47 % · 51 % | 75 % · 70 % | 99 % · 88 % |
| je Erfolg ein Fünftel so viel gelernt | 23 % · 27 % | 40 % · 46 % | 84 % · 72 % |
| je Erfolg zehnmal so viel gelernt | 91 % · 76 % | 99 % · 91 % | 100 % · 99 % |
| jede zweite Übung (im Mittel) zufällig | 45 % · 48 % | 83 % · 77 % | 99 % · 99 % |
| oft Geübtes wird seltener gewählt: p · (1 − p) / (1 + bisherige Übungen) | 45 % · 49 % | 83 % · 79 % | 99 % · 99 % |
| immer der höchste Wert statt im Verhältnis | 45 % · 26 % | 83 % · 26 % | 99 % · 26 % |
| Regel der ersten Arbeit: p · (p* − p), braucht p* | 45 % · 49 % | 83 % · 81 % | 99 % · 99 % |

**Anderes Maß: Anteil der Griffe, die schon sicher sitzen** (richtige Art in mindestens 95 % der Fälle). Je Zelle: gleich oft · was mal klappt, mal nicht.

| Münzwurf-Griffe | hält richtig | nach 6.000 | nach 30.000 |
|---|---|---|---|
| 0 | – | 81 % · 88 % | 100 % · 100 % |
| 2 | 5 von 10 | 75 % · 80 % | 100 % · 100 % |
| 10 | 5 von 10 | 55 % · 65 % | 100 % · 92 % |
| 10 | 9 von 10 | 78 % · 78 % | 100 % · 100 % |
| 10 | 2 von 10 | 39 % · 51 % | 92 % · 84 % |
| 20 | 5 von 10 | 29 % · 49 % | 100 % · 77 % |

### Was daraus folgt

* Nach 1.500 Übungen liegt „mal klappt, mal nicht“ in **allen 16 Fällen vor** „gleich oft“.
* Nach 6.000 liegt es in **allen 15 Fällen mit Münzwürfen dahinter**, ohne Münzwürfe knapp dahinter.
* Nach 30.000 ist es nirgends vorn. „Nach Rückstand“ ist dann in keinem Fall schlechter als „gleich oft“.
* Bei 10 Münzwürfen (5 von 10) gingen 74 % aller 30.000 Übungen an Münzwürfe, die der Arm schon konnte (π ab 0,95); bei „gleich oft“ 36 %,
  nach Rückstand 37 %.
* **Immer den höchsten Wert** statt im Verhältnis: nach 30.000 Übungen 26 %, 99 % der Übungen an gekonnten Münzwürfen.
* **Jede zweite Übung zufällig** mildert: 77 % nach 6.000, 99 % nach 30.000.
* **Oft Geübtes seltener wählen** (p·(1−p) geteilt durch 1 + bisherige Übungen): 79 % nach 6.000, 99 % nach 30.000.
* Die Regel der ersten Arbeit, p·(p*−p), liegt nach 6.000 bei 81 %; nach dem erwarteten Zuwachs p·(1−p/p*) gewählt sind es 81 %. Beide brauchen p*.
* Wird p aus 10 Extra-Versuchen je Griff geschätzt (keine Übung, alle 100 Übungen erneuert), liegt p·(1−p) bei 70 %.

## Ehrliche Grenzen

* Modellaufgaben mit zwei Arten und einer Entscheidung; keine Abfolgen, **kein Übertragen** zwischen Griffen.
* Der **Vorsprung am Anfang** hängt am Aufbau: Ohne ganz schwere Griffe ist er viel kleiner und früher vorbei, bei zehnfach schnellerem Lernen ist er schon nach
  wenigen hundert Übungen vorbei, und beim Lerner mit Q-Werten ist er nach 500 Übungen ein Rückstand.
* Wie groß der **spätere Schaden** ist, hängt am Lernmodell (mit Q-Werten fast null), an den Startschwierigkeiten (alle gleich bei 12 % richtig: fast weg;
  alle gleich bei 2 %: bleibt) und daran, wo die Münzwürfe liegen (als schwerste Griffe: nach 6.000 Übungen kleiner, nach 30.000 größer).
* Er hängt auch am **Maß**: Zählt man nur die schon sicher sitzenden Griffe, liegt „mal klappt, mal nicht“ nach 6.000 Übungen meist noch vorn oder gleichauf; bei 15 und 20 Münzwürfen, die 9 von 10 Mal halten, schon knapp dahinter.
* Wird oft Geübtes zusätzlich seltener gewählt, ist am Ende fast alles aufgeholt; unterwegs bleibt ein Rückstand.
* Gewählt wird im Verhältnis zum Wert. Softmax oder „die besten K“, wie in den zitierten Arbeiten, sind nicht gemessen.
* Die Regeln bekommen die wahre Erfolgsquote; „nach Rückstand“ zusätzlich die bestmögliche.
* Die Arbeiten, die p·(1−p) verwenden, beschränken es selbst bzw. arbeiten mit tiefen Netzen und weiteren Zutaten. Diese Demo beurteilt ihre Verfahren nicht.

## Literatur

Neu ist hier nichts.

* Tzannetos, Ribeiro, Kamalaruban und Singla (2023), [Proximal Curriculum for Reinforcement Learning Agents](https://arxiv.org/abs/2304.12877): Lernmodell und
  erwarteter Zuwachs p·(1−p/p*). Ihre Regel ist p·(p*−p); in den Versuchen setzen sie p* = 1, also p·(1−p), und wählen per Softmax.
* Rutherford u. a. (2024), [No Regrets: Investigating and Improving Regret Approximations for Curriculum Discovery](https://arxiv.org/abs/2408.15099): wählen
  nach p·(1−p) (gleichverteilt aus den besten K, gemischt mit neuen Aufgaben) und beschränken es auf Aufgaben ohne Zufall mit Erfolg oder Misserfolg.

## Verifikation

* **Handrechnung** an drei Griffen (`tests/test_hand.py`).
* **Zweiter Rechenweg:** eine schlichte Fassung mit einem Lauf gegen den Kern (`tests/test_oracle_muenzwurf_aufgabe.py`).
* **Eigenschaften:** nichts sinkt durch eine Übung, jede Übung wird gezählt, bei sicheren Griffen rechnen die Regel der ersten Arbeit und der erwartete Zuwachs wie p·(1−p)
  (`tests/test_kern.py`).
* **Daten und Aussagen:** zwei Zellen neu gerechnet; jede Zählung oben und die Tabellen (`tests/test_claims.py`).
* **Oberfläche:** AppTest (jedes Preset, jeder Fall, Permalink), Layout, Footer.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `mwa_kern.py` | Lernen und Auswahlregeln |
| `mwa_erzeugen.py` | Vorrechnung → `daten/mwa_daten.npz` |
| `mwa_evaluation.py`, `mwa_texte.py` | Kennzahlen, Verdikt, Anzeigetexte |
| `mwa_constants.py`, `mwa_presets.py`, `mwa_layout.py`, `mwa_visualization.py` | Regler, Presets, Oberfläche |
| `tests/` | siehe Verifikation |

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Die Daten neu rechnen: `python mwa_erzeugen.py --prozesse 2` (vorher `daten/mwa_daten.npz` löschen).

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
