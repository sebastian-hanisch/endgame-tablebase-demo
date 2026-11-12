"""Schachbrett als SVG im Lichess-Stil (braune Felder, Figurensatz „cburnett“,
Koordinaten in den Randfeldern, Zielpunkte der optimalen Züge) und das
Matt-Abstands-Histogramm."""

from __future__ import annotations

import plotly.graph_objects as go

from eg_chess import file_of, rank_of
from eg_constants import DARK_SQUARE, FILES, LIGHT_SQUARE
from eg_pieces import PIECE_SIZE, PIECE_SVG

_SQ = PIECE_SIZE  # Feldgröße in SVG-Einheiten: eine Figur füllt genau ein Feld
_MOVE_HINT = "rgba(20, 85, 30, 0.5)"  # Lichess-Farbe der Zielpunkte
_PIECE_NAME = {
    "wK": "weißer König",
    "wR": "weißer Turm",
    "bK": "schwarzer König",
}


def _corner(sq_file: int, sq_rank: int) -> tuple[int, int]:
    """Oberer linker Eckpunkt des Feldes (Rang 8 oben)."""
    return sq_file * _SQ, (7 - sq_rank) * _SQ


def board_svg(
    white_king: int,
    white_rook: int | None,
    black_king: int,
    highlight_squares: set[int] | None = None,
) -> str:
    """SVG-Text des Bretts. `highlight_squares`: Zielfelder (Punkt auf leerem Feld,
    Ring auf besetztem Feld, wie bei Lichess)."""
    highlight_squares = highlight_squares or set()
    pieces = [("wK", white_king), ("bK", black_king)]
    if white_rook is not None:
        pieces.insert(1, ("wR", white_rook))
    occupied = {sq for _, sq in pieces}

    size = 8 * _SQ
    parts: list[str] = []

    for r in range(8):
        for f in range(8):
            x, y = _corner(f, r)
            light = (f + r) % 2 == 1  # a1 ist ein dunkles Feld
            parts.append(
                f'<rect class="square" x="{x}" y="{y}" width="{_SQ}" height="{_SQ}" '
                f'fill="{LIGHT_SQUARE if light else DARK_SQUARE}"/>'
            )

    # Koordinaten in den Randfeldern, in der Farbe des jeweils anderen Feldtyps.
    for r in range(8):
        x, y = _corner(0, r)
        colour = LIGHT_SQUARE if r % 2 == 0 else DARK_SQUARE
        parts.append(
            f'<text x="{x + 2}" y="{y + 10}" font-size="10" font-weight="bold" '
            f'font-family="sans-serif" fill="{colour}">{r + 1}</text>'
        )
    for f in range(8):
        x, y = _corner(f, 0)
        colour = LIGHT_SQUARE if f % 2 == 0 else DARK_SQUARE
        parts.append(
            f'<text x="{x + _SQ - 2}" y="{y + _SQ - 3}" font-size="10" font-weight="bold" '
            f'font-family="sans-serif" text-anchor="end" fill="{colour}">{FILES[f]}</text>'
        )

    for sq in sorted(highlight_squares):
        x, y = _corner(file_of(sq), rank_of(sq))
        cx, cy = x + _SQ / 2, y + _SQ / 2
        if sq in occupied:
            parts.append(
                f'<circle class="hint-capture" cx="{cx}" cy="{cy}" r="{_SQ * 0.42}" fill="none" '
                f'stroke="{_MOVE_HINT}" stroke-width="{_SQ * 0.1}"/>'
            )
        else:
            parts.append(f'<circle class="hint" cx="{cx}" cy="{cy}" r="{_SQ * 0.16}" fill="{_MOVE_HINT}"/>')

    for key, sq in pieces:
        x, y = _corner(file_of(sq), rank_of(sq))
        parts.append(f'<g class="piece" data-piece="{key}" transform="translate({x} {y})">{PIECE_SVG[key]}</g>')

    label = "Schachbrett: " + ", ".join(f"{_PIECE_NAME[key]} {FILES[file_of(sq)]}{rank_of(sq) + 1}" for key, sq in pieces)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" role="img" '
        f'aria-label="{label}"><title>{label}</title>' + "".join(parts) + "</svg>"
    )


def dtm_histogram(histogram: dict[int, int]) -> go.Figure:
    dtms = sorted(histogram.keys())
    counts = [histogram[d] for d in dtms]
    fig = go.Figure(go.Bar(x=dtms, y=counts, marker_color="#6a4c93"))
    fig.update_xaxes(title="Matt-Abstand (Halbzüge)", fixedrange=True)
    fig.update_yaxes(title="Anzahl Stellungen", fixedrange=True)
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=20, b=10))
    return fig
