"""Endspiel-Tablebase: König+Turm gegen König, vollständig vorab gelöst per
Retrograde-Analyse (399.112 Stellungen, einmalig berechnet, siehe
tools/build_tablebase.py) - Vehikel-Wechsel zu einem echten Schach-Endspiel,
im Unterschied zum Mini-Vier-Gewinnt-Vehikel der übrigen Linie.

Kind-Stück von evaluation-function-demo (Adversarische-Suche-Linie).
"""

from __future__ import annotations

import streamlit as st

import eg_constants as C
from eg_chess import BLACK, WHITE, Position, is_terminal, legal_moves
from eg_evaluation import dtm_verdict, format_de_number, heuristic_move, move_destination
from eg_pdf_export import build_pdf
from eg_presets import (
    PRESET_HELP,
    PRESETS,
    apply_preset,
    init_session_state_defaults,
    load_permalink_settings,
    square_name,
    sync_query_params,
)
from eg_tablebase import best_moves, lookup
from eg_visualization import board_svg, dtm_histogram

_de = format_de_number

st.set_page_config(page_title="Endspiel-Tablebase – Sebastian Hanisch", layout="wide")

st.title("♟️ Endspiel-Tablebase: König+Turm gegen König, vollständig gelöst")
st.markdown(
    """
    **Vehikel-Wechsel:** statt Mini-Vier-Gewinnt diesmal ein echtes Schach-Endspiel – König und Turm gegen
    König, das klassische Beispiel für **Retrograde-Analyse** (Ströhlein löste KTK 1970 per
    Retrograde-Analyse; Ken Thompson beschrieb das Verfahren 1986 für weitere Endspiele). Statt vorwärts zu suchen, wird **rückwärts von jeder Matt-/Patt-Stellung aus**
    propagiert, bis jede der 399.112 legalen Stellungen einen exakten Matt-Abstand hat – dieselbe
    Bellman-Rückwärtsrechnung wie in `value-iteration-demo` (Reinforcement-Learning-Linie), hier für ein
    Nullsummenspiel statt eines Erwartungswerts. Am Ende der Seite: die 📐 Mathematische Formulierung.
    """
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/jede-stellung-geloest-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Im Endspiel König und Turm gegen König kann man für jede erlaubte Stellung ausrechnen, ob Weiß gewinnt und wie schnell. Der Rechner beginnt dafür beim Matt und geht **rückwärts**: Zuerst bekommen die Matt-Stellungen eine Null. Dann die Stellungen, aus denen Weiß in eine solche ziehen kann, und jene, aus denen Schwarz nur noch in bereits gelöste Stellungen ziehen kann. So geht es weiter, bis nichts Neues hinzukommt. Was dann ohne Zahl bleibt, ist unentschieden.

Die Demo schlägt die fertige Tabelle nur noch nach und zeigt, dass die Faustregel „König heranführen“ den schnellsten Weg oft verfehlt und manchmal den Gewinn verschenkt.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/jede-stellung-geloest-erklaert.html)
        """
    )
# erklaerseite:einfach:end

st.caption("🎯 Schnellstart")
preset_cols = st.columns(len(PRESETS))
for col, name in zip(preset_cols, PRESETS):
    col.button(name, use_container_width=True, on_click=apply_preset, args=(name,), help=PRESET_HELP[name])
st.caption("🔗 Die URL merkt sich die aktuelle Stellung (Permalink).")

load_permalink_settings()
init_session_state_defaults()

pos: Position = st.session_state["position"]
sync_query_params(pos)

with st.sidebar:
    st.header("⚙️ Einstellungen")
    st.caption(f"{C.TOTAL_POSITIONS:,} Stellungen vorab gelöst.".replace(",", "."))
    if st.button("↺ Zum Lehrbuch-Start zurück", use_container_width=True):
        apply_preset("Lehrbuch-Start (weit weg, Weiß gewinnt)")
        st.rerun()

terminal, result = is_terminal(pos)
outcome = lookup(pos)

st.subheader("Stellung")
board_col, info_col = st.columns([2, 1])

with board_col:
    optimal_targets = {move_destination(pos, m) for m in (best_moves(pos) if not terminal else [])}
    st.image(board_svg(pos.white_king, pos.white_rook, pos.black_king, optimal_targets), width=520)
    if optimal_targets:
        st.caption("Punkte markieren die Zielfelder der laut Tablebase optimalen Züge (Ring = Schlagzug).")

with info_col:
    if terminal:
        if result == "matt":
            st.success("Matt! Weiß hat gewonnen.")
        elif result == "patt":
            st.info("Patt - Remis.")
        else:
            st.info("Turm geschlagen - totes Remis (nur noch zwei Könige).")
    else:
        st.metric("Am Zug", "Weiß" if pos.side_to_move == WHITE else "Schwarz")
        if outcome.result == "win":
            st.metric("Exakter Matt-Abstand", f"{outcome.dtm} Halbzüge")
        else:
            st.metric("Exaktes Ergebnis", "Remis")
        st.info(dtm_verdict(pos))

        h_move = heuristic_move(pos)
        h_is_optimal = h_move in best_moves(pos)
        st.caption(
            ("✅ " if h_is_optimal else "⚠️ ")
            + "Naive Faustregel (Königsabstand verkleinern) "
            + ("wählt hier ebenfalls optimal." if h_is_optimal else "würde hier NICHT optimal spielen (siehe Experiment unten).")
        )

        pdf_bytes = build_pdf(pos)
        st.download_button("📄 Analyse als PDF", data=pdf_bytes, file_name="tablebase_analyse.pdf", mime="application/pdf")

if not terminal:
    st.markdown("**Zug wählen:**")
    children = legal_moves(pos)
    optimal_set = set(best_moves(pos))

    def _describe(child: Position) -> str:
        dest = move_destination(pos, child)
        if pos.side_to_move == WHITE:
            if dest == child.white_king:
                moved = f"König {square_name(pos.white_king)}→{square_name(dest)}"
            else:
                moved = f"Turm {square_name(pos.white_rook)}→{square_name(dest)}"
        else:
            captured = " (Turm geschlagen!)" if child.white_rook is None else ""
            moved = f"König {square_name(pos.black_king)}→{square_name(dest)}{captured}"
        star = " ★" if child in optimal_set else ""
        return moved + star

    options = {_describe(c): c for c in children}
    choice = st.selectbox("Legale Züge (★ = optimal laut Tablebase)", options=list(options.keys()), key="move_select")
    if st.button("Zug ausführen", type="primary"):
        st.session_state["position"] = options[choice]
        st.session_state.pop("move_select", None)
        st.rerun()

st.markdown("---")
st.subheader("🔬 Wie gut ist eine einfache Faustregel wirklich?")
st.markdown(
    """
    Eine naheliegende Heuristik: **den eigenen König an den gegnerischen heranführen** (Königsabstand
    minimieren), den Turm dabei ignorieren. Gemessen an 2.000 zufälligen Gewinnstellungen für Weiß
    (`tests/test_claims.py`):
    """
)
st.plotly_chart(
    {
        "data": [
            {
                "type": "bar",
                "x": ["Optimal (schnellstes Matt)", "Gewinnt noch, aber langsamer", "Verschenkt den Sieg (Remis!)"],
                "y": [627, 1254, 119],
                "marker": {"color": ["#2ca02c", "#ff7f0e", "#d62728"]},
                "text": ["31,4 %", "62,7 %", "6,0 %"],
                "textposition": "outside",
            }
        ],
        "layout": {"height": 380, "margin": {"l": 10, "r": 10, "t": 20, "b": 10}, "yaxis": {"title": "Stellungen (von 2.000)", "fixedrange": True}, "xaxis": {"fixedrange": True}},
    },
    use_container_width=True,
    key="heuristic_chart",
)
st.warning(
    "**Ehrlicher Befund:** die Faustregel findet den schnellsten Weg nur in 31,4 % der Fälle - "
    "und in 6,0 % der Fälle (119 Stellungen) verschenkt sie den bewiesenen Sieg komplett (der Zug führt in eine "
    "Remis-Stellung). In 117 dieser 119 Fälle stand der Turm schon vor dem Zug ungedeckt neben dem schwarzen König, "
    "und die Regel hat ihn stehen lassen; einmal verlässt der König die Deckung des Turms, einmal ist es Patt. "
    "Königsabstand allein ist keine verlässliche Heuristik für dieses Endspiel - der Turm muss aktiv mitgedacht werden."
)
st.caption(
    "Diese Anteile hängen an der Gleichstandsregel: Unter Zügen mit gleichem Königsabstand nimmt die Faustregel den "
    "ersten der Liste, und Königszüge stehen vorn (den Turm zieht sie in keiner der 2.000 Stellungen). Je nach Wahl "
    "unter diesen Zügen wären 14,75 bis 63,75 % optimal und 5,1 bis 11,15 % verschenkt."
)

st.subheader("🔬 Wie verteilen sich die Matt-Abstände?")


@st.cache_data(show_spinner=False)
def _dtm_histogram():
    import array

    table = array.array("H")
    with open(C.DATA_PATH, "rb") as f:
        table.frombytes(f.read())
    hist: dict[int, int] = {}
    for raw in table:
        if raw > 0:
            hist[raw - 1] = hist.get(raw - 1, 0) + 1
    return hist


hist = _dtm_histogram()
st.plotly_chart(dtm_histogram(hist), use_container_width=True, key="dtm_hist_chart")
st.info(
    f"Von {_de(C.TOTAL_POSITIONS)} legalen Stellungen sind {_de(C.TOTAL_WINS)} ({C.TOTAL_WINS / C.TOTAL_POSITIONS:.1%}) "
    f"ein bewiesener Sieg für Weiß, {_de(C.TOTAL_DRAWS)} ({C.TOTAL_DRAWS / C.TOTAL_POSITIONS:.1%}) ein Remis. "
    f"Der längste erzwungene Weg zum Matt: {C.MAX_DTM_PLIES} Halbzüge (Schwarz am Zug); mit Weiß am Zug höchstens {C.MAX_DTM_PLIES - 1} Halbzüge, also Matt in 16 Zügen."
)

st.markdown("---")
st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
    - **Nur dieses eine Endspiel.** König+Turm gegen König hat genau 3 Figuren - eine vollständige
      Schach-Tablebase (mit Bauern, mehr Figuren) ist um viele Größenordnungen größer; die realen
      7-Steine-Tablebases brauchen Terabytes, nicht 1 MB.
    - **Die Heuristik oben ist bewusst naiv.** Reale Schachprogramme nutzen deutlich bessere KRK-Faustregeln
      (z. B. das Feld des schwarzen Königs mit dem Turm systematisch verkleinern) - hier bewusst ein
      einfaches, leicht widerlegbares Beispiel gewählt.
    - **Die Tablebase liegt vollständig im Arbeitsspeicher** (1 MB) - bei mehr Figuren wäre das nicht mehr
      möglich, echte Tablebases werden von der Festplatte nachgeladen.
    - **Rochade und 50-Züge-Regel sind nicht modelliert** - ausgewertet wird nur die Stellung, ohne Vorgeschichte.
    """
)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/jede-stellung-geloest-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist eine Stellung $s$ im Endspiel König und Turm gegen König samt der Seite, die am Zug ist. Gesucht ist, ob Weiß das Matt erzwingen kann, und wenn ja, in wie vielen Halbzügen bei bestem Spiel beider Seiten.

| Symbol | Bedeutung |
|---|---|
| $s$ | Stellung: die Felder der Figuren und die Seite am Zug |
| $s'$ | Nachfolger von $s$, also eine Stellung nach einem erlaubten Zug |
| $\text{Züge}(s)$ | Menge aller Nachfolger von $s$ |
| $\text{DTM}(s)$ | Zahl der Halbzüge bis zum Matt bei bestem Spiel (nur bei Sieg) |
| $k$ | Ebene: alle Stellungen mit DTM gleich $k$ |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/jede-stellung-geloest-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
        Retrograde-Analyse ebenenweise (siehe `eg_retrograde.py`; Ebene $k$ = alle Stellungen mit DTM $k$): für jede Stellung $s$ mit
        Nachfolgern $s' \in \text{Züge}(s)$,

        $$
        \text{DTM}(s) =
        \begin{cases}
        0 & s \text{ ist Matt} \\
        1 + \min_{s' \text{ Sieg}} \text{DTM}(s') & \text{Weiß am Zug, mindestens ein } s' \text{ ist Sieg} \\
        1 + \max_{s'} \text{DTM}(s') & \text{Schwarz am Zug, es gibt ein } s' \text{ und ALLE } s' \text{ sind Sieg für Weiß} \\
        \text{Remis} & \text{sonst (Patt, Turm geschlagen, oder Schwarz kann ausweichen)}
        \end{cases}
        $$

        Strukturell identisch zur Bellman-Gleichung aus `value-iteration-demo` (dort Erwartungswert über
        stochastische Übergänge statt Minimax über einen Gegner) und zur Kürzeste-Wege-Bellman-Ford-DP
        (dort eine additive Kostenfunktion statt eines Sieg/Verlust-Werts). Auch verwandt mit
        Pattern-Database-Heuristiken in der Heuristischen-Baumsuche/A*-Linie: eine kleine, vorab exakt
        gelöste Teilproblem-Tabelle liefert eine zulässige Heuristik für größere Suchen (klassisch:
        15-Puzzle-Pattern-Databases).
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Adversarische Suche: Minimax bis Selbstspiel](https://sebastianhanisch.net/konzepte-adversarische-suche.html)."
)
