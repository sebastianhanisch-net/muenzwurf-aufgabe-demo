"""Kern der Demo: Übungsaufgaben mit zwei Griffen (einer richtig), die Wahl der nächsten Aufgabe und das Lernen daraus.
Viele Läufe gleichzeitig, SplitMix64, nur numpy.

Aufgabe i gelingt mit dem richtigen Griff mit Wahrscheinlichkeit pstern[i], mit dem falschen nie. pi ist die
Wahrscheinlichkeit, den richtigen zu wählen, p = pstern * pi die beobachtbare Erfolgsquote.

Lerner: 'reinforce'  (Modell aus Tzannetos u. a. 2023: nur ein Erfolg ändert etwas, d += 2 eta (1 - pi))
        'grundlinie' (mit laufendem Mittel je Aufgabe als Grundlinie; auch Misserfolge ändern etwas)
        'q'          (je Griff eine Schätzung Q, pi = sigma(beta (Q1 - Q2)))"""

import numpy as np

_GAMMA, _M1, _M2 = 0x9E3779B97F4A7C15, 0xBF58476D1CE4E5B9, 0x94D049BB133111EB
_MASK = (1 << 64) - 1
REGELN = ("gleich", "p(1-p)", "rueckstand", "zuwachs", "p(1-p) geschaetzt", "p(1-p) rabattiert", "p(p*-p)")
LERNER = ("reinforce", "grundlinie", "q")
BETA, ALPHA_Q, ALPHA_B = 5.0, 0.1, 0.05


class Strom:
    """Die Gleichverteilten von SplitMix64(seed), blockweise und in fester Reihenfolge."""

    def __init__(self, seed):
        self.seed, self.zaehler = seed & _MASK, 0

    def u(self, n):
        k = np.arange(self.zaehler + 1, self.zaehler + n + 1, dtype=np.uint64)
        self.zaehler += n
        with np.errstate(over="ignore"):
            z = np.uint64(self.seed) + k * np.uint64(_GAMMA)
            z = (z ^ (z >> np.uint64(30))) * np.uint64(_M1)
            z = (z ^ (z >> np.uint64(27))) * np.uint64(_M2)
            z = z ^ (z >> np.uint64(31))
        return (z >> np.uint64(11)).astype(np.float64) * (1.0 / (1 << 53))


def sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def aufgaben(k, q=0.5, n=20, von=-4.0, bis=0.0, lage="verteilt"):
    """n Aufgaben, Startwert d gleichmäßig von `von` bis `bis`; k davon sind Münzwürfe mit Erfolgsquote q, gleichmäßig
    über die Schwierigkeiten verteilt (`lage="verteilt"`) oder die k schwersten (`lage="schwer"`)."""
    pstern = np.ones(n)
    if lage == "schwer":
        pstern[:k] = q
    elif lage == "verteilt":
        for j in range(k):
            pstern[int((j + 0.5) * n / k)] = q
    else:
        raise ValueError(lage)
    return pstern, np.linspace(von, bis, n)


def gewichte(regel, pstern, pi, schaetz=None, geuebt=None):
    """Gewicht jeder Aufgabe bei der Wahl der nächsten (Läufe x Aufgaben); gewählt wird im Verhältnis dazu."""
    p = pstern * pi
    if regel == "gleich":
        w = np.ones_like(pi)
    elif regel == "p(1-p)":
        w = p * (1 - p)
    elif regel == "p(1-p) geschaetzt":
        w = schaetz * (1 - schaetz)
    elif regel == "zuwachs":
        w = p * (1 - pi)          # = p (1 - p / p*), erwarteter Zuwachs je Übung (bis auf 2 eta); kennt p*
    elif regel == "p(p*-p)":
        w = p * (pstern - p)      # Gl. 1 bei Tzannetos u. a. 2023; kennt p*
    elif regel == "rueckstand":
        w = pstern - p            # kennt p*
    elif regel == "p(1-p) rabattiert":
        w = p * (1 - p) / (1 + geuebt)   # oft Geübtes wird seltener gewählt
    else:
        raise ValueError(regel)
    w = w + 0.0
    w[w.sum(1) <= 1e-12] = 1.0    # ist nirgends etwas zu holen, wird gleich oft geübt
    return w


def laufen(regel, pstern, d0, T=30_000, eta=0.1, M=100, lerner="reinforce", halb=False, gierig=False, proben=10,
           takt=100, seed=1, punkte=60):
    """M Läufe zu je T Übungen. Gibt an `punkte` Messpunkten: Schritte, Kurve (mittleres pi über die Aufgaben, Mittel
    über die Läufe), Übungen und pi je Aufgabe (Mittel über die Läufe), den Anteil sicher sitzender Aufgaben
    (pi >= 0,95) und den Anteil aller bisherigen Übungen an schon gekonnten Münzwürfen (pi >= 0,95)."""
    if lerner not in LERNER:
        raise ValueError(lerner)
    s = Strom(seed)
    N = len(pstern)
    idx = np.arange(M)
    d = np.tile(d0, (M, 1))
    grund = np.zeros((M, N))
    q1 = np.zeros((M, N))
    q2 = np.tile(-d0 / BETA, (M, 1))
    schaetz = np.zeros((M, N))
    anzahl = np.zeros(N)
    geuebt = np.zeros((M, N))
    gelernt_glueck = 0.0
    schritte, kurve, je_anzahl, je_pi, sicher, glueck = [], [], [], [], [], []
    for t in range(T):
        pi = sig(BETA * (q1 - q2)) if lerner == "q" else sig(d)
        if regel == "p(1-p) geschaetzt" and t % takt == 0:  # aus `proben` Versuchen ohne Lernen
            schaetz = (s.u(M * N * proben).reshape(proben, M, N) < pstern * pi).mean(0)
        w = gewichte(regel, pstern, pi, schaetz, geuebt)
        u = s.u(3 * M).reshape(3, M)
        if gierig:
            gleich = w >= w.max(1, keepdims=True) - 1e-15
            i = np.argmax(gleich.cumsum(1) > (u[0] * gleich.sum(1))[:, None], axis=1)
        else:
            c = np.cumsum(w, 1)
            i = np.minimum((c < (u[0] * c[:, -1])[:, None]).sum(1), N - 1)
        if halb:  # jede zweite Übung im Mittel zufällig
            muenze, zufall = s.u(M), s.u(M)
            i = np.where(muenze < 0.5, (zufall * N).astype(int), i)
        wahl = pi[idx, i]
        eins = u[1] < wahl
        r = (eins & (u[2] < pstern[i])).astype(float)
        anzahl += np.bincount(i, minlength=N)
        geuebt[idx, i] += 1
        gelernt_glueck += ((wahl >= 0.95) & (pstern[i] < 0.999)).sum()
        if lerner == "reinforce":
            d[idx, i] += 2 * eta * (1 - wahl) * r
        elif lerner == "grundlinie":
            b = grund[idx, i]
            d[idx, i] += 2 * eta * (r - b) * np.where(eins, 1 - wahl, -wahl)
            grund[idx, i] = b + ALPHA_B * (r - b)
        else:
            a1, a2 = q1[idx, i], q2[idx, i]
            q1[idx, i] = np.where(eins, a1 + ALPHA_Q * (r - a1), a1)
            q2[idx, i] = np.where(eins, a2, a2 + ALPHA_Q * (r - a2))
        if (t + 1) % (T // punkte) == 0:
            jetzt = sig(BETA * (q1 - q2)) if lerner == "q" else sig(d)
            schritte.append(t + 1)
            kurve.append(jetzt.mean())
            je_anzahl.append(anzahl / M)
            je_pi.append(jetzt.mean(0))
            sicher.append((jetzt >= 0.95).mean())
            glueck.append(gelernt_glueck / ((t + 1) * M))
    return dict(schritte=np.array(schritte), kurve=np.array(kurve), anzahl=np.array(je_anzahl), pi=np.array(je_pi),
                sicher=np.array(sicher), an_gelerntem_glueck=np.array(glueck))
