"""Schachfiguren als SVG-Pfade (Figurensatz „cburnett“ wie auf Lichess).

Entwurf: Colin M. L. Burnett, Wikimedia Commons (dreifach lizenziert: BSD,
GFDL, GPLv2+; hier unter der BSD-Lizenz verwendet). Quelle der Pfade:
lichess-org/lila, public/piece/cburnett/{wK,wR,bK}.svg. Jede Figur ist ein
45×45-Feld; nur die Figuren, die in dieser Demo vorkommen (weißer König,
weißer Turm, schwarzer König).
"""

from __future__ import annotations

PIECE_SIZE = 45

# Innenleben der Original-SVGs (ohne <svg>-Hülle), unverändert.
PIECE_SVG: dict[str, str] = {
    "wK": (
        '<g fill="none" fill-rule="evenodd" stroke="#000" stroke-linecap="round" '
        'stroke-linejoin="round" stroke-width="1.5">'
        '<path stroke-linejoin="miter" d="M22.5 11.63V6M20 8h5"/>'
        '<path fill="#fff" stroke-linecap="butt" stroke-linejoin="miter" '
        'd="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5"/>'
        '<path fill="#fff" d="M11.5 37c5.5 3.5 15.5 3.5 21 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5'
        'c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10z"/>'
        '<path d="M11.5 30c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0"/>'
        "</g>"
    ),
    "bK": (
        '<g fill="none" fill-rule="evenodd" stroke="#000" stroke-linecap="round" '
        'stroke-linejoin="round" stroke-width="1.5">'
        '<path stroke-linejoin="miter" d="M22.5 11.6V6"/>'
        '<path fill="#000" stroke-linecap="butt" stroke-linejoin="miter" '
        'd="M22.5 25s4.5-7.5 3-10.5c0 0-1-2.5-3-2.5s-3 2.5-3 2.5c-1.5 3 3 10.5 3 10.5"/>'
        '<path fill="#000" d="M11.5 37a22.3 22.3 0 0 0 21 0v-7s9-4.5 6-10.5c-4-6.5-13.5-3.5-16 4V27v-3.5'
        'c-3.5-7.5-13-10.5-16-4-3 6 5 10 5 10z"/>'
        '<path stroke-linejoin="miter" d="M20 8h5"/>'
        '<path stroke="#ececec" d="M32 29.5s8.5-4 6-9.7C34.1 14 25 18 22.5 24.6v2.1-2.1C20 18 9.9 14 7 19.9'
        'c-2.5 5.6 4.8 9 4.8 9"/>'
        '<path stroke="#ececec" d="M11.5 30c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0m-21 3.5c5.5-3 15.5-3 21 0"/>'
        "</g>"
    ),
    "wR": (
        '<g fill="#fff" fill-rule="evenodd" stroke="#000" stroke-linecap="round" '
        'stroke-linejoin="round" stroke-width="1.5">'
        '<path stroke-linecap="butt" d="M9 39h27v-3H9zm3-3v-4h21v4zm-1-22V9h4v2h5V9h5v2h5V9h4v5"/>'
        '<path d="m34 14-3 3H14l-3-3"/>'
        '<path stroke-linecap="butt" stroke-linejoin="miter" d="M31 17v12.5H14V17"/>'
        '<path d="m31 29.5 1.5 2.5h-20l1.5-2.5"/>'
        '<path fill="none" stroke-linejoin="miter" d="M11 14h23"/>'
        "</g>"
    ),
}
