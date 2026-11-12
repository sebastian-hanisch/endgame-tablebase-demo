"""Tests für das SVG-Brett und das Histogramm."""

import re
import xml.etree.ElementTree as ET

from eg_chess import square
from eg_visualization import board_svg, dtm_histogram

NS = {"s": "http://www.w3.org/2000/svg"}


def sq(file_letter: str, rank_number: int) -> int:
    return square(ord(file_letter) - ord("a"), rank_number - 1)


def parse(svg: str) -> ET.Element:
    return ET.fromstring(svg)  # wirft bei nicht wohlgeformtem XML


def piece_positions(root: ET.Element) -> dict[str, tuple[float, float]]:
    """Figur -> linke obere Ecke ihres Feldes aus dem transform-Attribut."""
    out = {}
    for g in root.findall(".//s:g[@class='piece']", NS):
        x, y = re.fullmatch(r"translate\((\S+) (\S+)\)", g.get("transform")).groups()
        out[g.get("data-piece")] = (float(x), float(y))
    return out


def test_board_svg_is_well_formed_with_64_squares():
    root = parse(board_svg(sq("a", 1), sq("h", 1), sq("h", 8)))
    assert len(root.findall(".//s:rect[@class='square']", NS)) == 64


def test_board_squares_alternate_and_a1_is_dark():
    root = parse(board_svg(sq("a", 1), sq("h", 1), sq("h", 8)))
    fills = {(r.get("x"), r.get("y")): r.get("fill") for r in root.findall(".//s:rect[@class='square']", NS)}
    assert len(set(fills.values())) == 2
    assert fills[("0", "315")] != fills[("45", "315")]  # a1 und b1 verschieden
    assert fills[("0", "315")] == fills[("315", "0")]  # a1 und h8 sind beide dunkel


def test_pieces_sit_on_the_right_squares():
    root = parse(board_svg(sq("e", 1), sq("a", 1), sq("e", 8)))
    pos = piece_positions(root)
    assert pos["wK"] == (4 * 45, 7 * 45)  # e1: unten
    assert pos["wR"] == (0, 7 * 45)  # a1
    assert pos["bK"] == (4 * 45, 0)  # e8: oben


def test_board_without_rook_has_only_two_kings():
    root = parse(board_svg(sq("a", 1), None, sq("h", 8)))
    assert sorted(piece_positions(root)) == ["bK", "wK"]


def test_board_with_rook_has_three_pieces():
    root = parse(board_svg(sq("a", 1), sq("d", 4), sq("h", 8)))
    assert sorted(piece_positions(root)) == ["bK", "wK", "wR"]


def test_hints_dot_on_empty_square_and_ring_on_occupied_square():
    svg = board_svg(sq("a", 1), sq("d", 4), sq("h", 8), {sq("d", 5), sq("d", 4)})
    root = parse(svg)
    assert len(root.findall(".//s:circle[@class='hint']", NS)) == 1
    assert len(root.findall(".//s:circle[@class='hint-capture']", NS)) == 1


def test_board_has_no_hints_by_default():
    root = parse(board_svg(sq("a", 1), sq("d", 4), sq("h", 8)))
    assert not root.findall(".//s:circle", NS)


def test_board_has_coordinates_and_accessible_label():
    root = parse(board_svg(sq("e", 1), sq("a", 1), sq("e", 8)))
    labels = [t.text for t in root.findall(".//s:text", NS)]
    assert labels == list("12345678") + list("abcdefgh")
    assert "weißer König e1" in root.get("{http://www.w3.org/2000/svg}aria-label", root.get("aria-label"))


def test_dtm_histogram_has_one_bar_per_dtm_value():
    hist = {0: 5, 1: 3, 2: 7}
    fig = dtm_histogram(hist)
    assert len(fig.data[0].x) == 3
