"""Die Münzwurf-Aufgabe – Auswahl der Übungsaufgaben beim Reinforcement Learning
Sebastian Hanisch - Operations Research und Machine Learning

Ein Roboterarm übt 20 Griffe. Verglichen wird, wie der nächste Übungsgriff gewählt wird. Alle Kurven sind vorgerechnet (mwa_erzeugen.py).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import mwa_constants as C
import mwa_evaluation as E
import mwa_texte as T
from mwa_erzeugen import MUENZEN, QUOTEN
from mwa_layout import dunkles_design, kopf_css
from mwa_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from mwa_visualization import bild_griffe, bild_kurven

st.set_page_config(page_title="Die Münzwurf-Aufgabe – Sebastian Hanisch", layout="wide")

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🪙 Die Münzwurf-Aufgabe")
st.markdown(T.EINLEITUNG)
st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Einstellungen")
    muenzen = st.select_slider("Münzwurf-Griffe (von 20)", MUENZEN, key="muenzen_slider",
                               help="Bei diesen Griffen rutscht das Teil auch richtig ausgeführt manchmal ab.")
    quote = st.radio("Richtig gegriffen hält das Teil bei ihnen", QUOTEN, key="quote_radio", format_func=C.QUOTE_NAME.get, horizontal=True,
                     help="Gilt nur für die Münzwurf-Griffe; die übrigen halten immer, wenn richtig gegriffen wird.")

sync_query_params({"muenzen_slider": int(muenzen), "quote_radio": float(quote)})

fall = E.fall(E.Settings(int(muenzen), float(quote)))

with st.expander("So funktioniert es", expanded=True):
    st.markdown(T.ABLAUF)

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
for spalte, regel in zip(st.columns(3), C.REGELN):
    frueh, mitte, ende = (float(fall.kurven[regel][E.stelle(t)]) for t in C.ZEITEN)
    spalte.metric(C.NAME[regel], E.prozent(mitte), delta=f"{E.prozent(frueh)} früh, {E.prozent(ende)} am Ende", delta_color="off", delta_arrow="off",
                  help=f"Groß: nach {E.tausend(C.ZEITEN[1])} Übungen. Klein: nach {E.tausend(C.ZEITEN[0])} und nach {E.tausend(C.ZEITEN[2])}.")
st.caption(f"So oft wählt der Arm den **richtigen Griff** (Mittel über alle 20 Griffe) nach {E.tausend(C.ZEITEN[1])} Übungen; darunter nach "
           f"{E.tausend(C.ZEITEN[0])} und nach {E.tausend(C.ZEITEN[2])}. Größer ist besser.")
st.plotly_chart(bild_kurven(fall), width="stretch", key="kurven")
st.caption(f"Mittel über {C.LAEUFE} Läufe. Die senkrechte Linie markiert {E.tausend(C.ZEITEN[1])} Übungen.")
meldung, satz = E.urteil(fall)
getattr(st, meldung)(satz)
st.markdown(T.fall_satz(fall.settings))
st.markdown(T.MERKSATZ)

# --- Die 20 Griffe -------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🤖 Wohin gehen die Übungen?")
zeiten = [int(t) for t in fall.schritte]
wann = st.select_slider("Nach wie vielen Übungen?", zeiten, value=C.ZEITEN[1], format_func=E.tausend, key="wann")
k = zeiten.index(wann)
pstern, _ = E.griffe(fall.settings.muenzen, fall.settings.quote)
anzahlen = {r: E.reihe(r, fall.settings.muenzen, fall.settings.quote, "anzahl")[k] for r in C.BALKEN_REGELN}
hoechste = max(float(a.max()) for a in anzahlen.values())
for spalte, regel in zip(st.columns(2), C.BALKEN_REGELN):
    pi = E.reihe(regel, fall.settings.muenzen, fall.settings.quote, "pi")[k]
    with spalte:
        st.markdown(f"**{C.NAME[regel]}**")
        st.plotly_chart(bild_griffe(pstern, pi, anzahlen[regel], hoechste), width="stretch", key=f"griffe_{regel}")
        st.caption(T.griffe_satz(pstern, anzahlen[regel]))
st.caption(T.GRIFFE_ERKLAERUNG)

# --- Von Hand, Fachteil, Grenzen ------------------------------------------------------------------------------------------------------------

with st.expander("✏️ Rechnen von Hand: drei Griffe"):
    st.markdown(T.VON_HAND)

with st.expander("🔬 Fachteil: Messung, Voraussetzungen, Literatur"):
    st.markdown(T.tabellen().replace(" %", "\u00a0%"))   # sonst bricht das %-Zeichen allein um
    st.markdown(T.FACHTEIL)

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.FORMELN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
