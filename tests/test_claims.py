"""Jede Zahl aus dem README wird hier gegen den tatsächlichen Code
nachgerechnet."""

import random

import pytest

import eg_constants as C
from eg_chess import WHITE, Position, is_legal_position, is_terminal, kings_adjacent, legal_moves
from eg_evaluation import chebyshev_distance, heuristic_move
from eg_tablebase import best_moves, lookup


def test_readme_total_position_counts():
    # Echter, vom User gefundener Bug: die Stellungsliste enthielt zunaechst
    # auch Stellungen, in denen die Seite, die NICHT am Zug ist, bereits im
    # Schach steht (unmoeglich - siehe eg_chess.is_legal_position). Nach dem
    # Fix 399.112 statt der zuvor faelschlich mit der oeffentlich
    # dokumentierten Zahl (447.888) uebereinstimmenden Menge - siehe README.
    assert C.TOTAL_POSITIONS == 399_112
    assert C.TOTAL_WINS + C.TOTAL_DRAWS == C.TOTAL_POSITIONS


def test_side_not_to_move_in_check_is_illegal():
    from eg_chess import square

    def sq(f, r):
        return square(ord(f) - ord("a"), r - 1)

    # Der urspruengliche (fehlerhafte) "Lehrbuch-Start"-Preset: Schwarz auf
    # h8 stand im Schach vom Turm auf h1, obwohl Weiss am Zug war - unmoeglich,
    # da Schwarz seinen letzten Zug dann illegal ins Schach gemacht haette.
    pos = Position(sq("a", 1), sq("h", 1), sq("h", 8), WHITE)
    assert not is_legal_position(pos)


def test_legal_positions_children_are_always_legal():
    # Bestaetigt, dass der Fix rein SUBTRAKTIV ist: kein legaler Zug aus einer
    # legalen Stellung fuehrt je in eine (jetzt ausgeschlossene) illegale
    # Stellung - die exakten Werte aller weiterhin legalen Stellungen aendern
    # sich durch den Fix also nicht (siehe README).
    from eg_chess import legal_moves

    rng = random.Random(3)
    checked = 0
    for _ in range(500):
        wk, wr, bk = rng.randrange(64), rng.randrange(64), rng.randrange(64)
        if len({wk, wr, bk}) < 3:
            continue
        pos = Position(wk, wr, bk, WHITE)
        if not is_legal_position(pos):
            continue
        for child in legal_moves(pos):
            checked += 1
            assert is_legal_position(child)
    assert checked > 1000


def _winning_sample():
    rng = random.Random(7)
    sample = []
    while len(sample) < 2000:
        wk, wr, bk = rng.randrange(64), rng.randrange(64), rng.randrange(64)
        if len({wk, wr, bk}) < 3:
            continue
        pos = Position(wk, wr, bk, WHITE)
        if not is_legal_position(pos):
            continue
        if lookup(pos).result != "win":
            continue
        sample.append(pos)
    return sample


def test_readme_heuristic_agreement_rate():
    sample = _winning_sample()
    optimal = worsened = allowed_draw = 0
    for pos in sample:
        h_move = heuristic_move(pos)
        bm = best_moves(pos)
        if h_move in bm:
            optimal += 1
        else:
            h_out = lookup(h_move)
            if h_out.result == "draw":
                allowed_draw += 1
            else:
                worsened += 1

    assert len(sample) == 2000
    assert optimal == 627
    assert worsened == 1254
    assert allowed_draw == 119


def test_readme_why_the_rule_gives_away_the_win():
    """117 von 119 Fällen: Turm stand schon vorher ungedeckt neben dem schwarzen König und blieb stehen."""
    hanging_before = king_leaves = stalemate = rook_moves = 0
    for pos in _winning_sample():
        child = heuristic_move(pos)
        rook_moves += child.white_rook != pos.white_rook
        if lookup(child).result != "draw":
            continue
        if is_terminal(child) == (True, "patt"):
            stalemate += 1
        elif kings_adjacent(pos.black_king, pos.white_rook) and not kings_adjacent(pos.white_king, pos.white_rook):
            hanging_before += child.white_rook == pos.white_rook
        else:
            assert kings_adjacent(pos.white_king, pos.white_rook) and not kings_adjacent(child.white_king, child.white_rook)
            king_leaves += 1
    assert (hanging_before, king_leaves, stalemate) == (117, 1, 1)
    assert rook_moves == 0


def test_readme_the_shares_depend_on_the_tie_rule():
    best_opt = worst_opt = fewest_draws = most_draws = 0
    for pos in _winning_sample():
        children = legal_moves(pos)
        nearest = min(chebyshev_distance(c.white_king, c.black_king) for c in children)
        ties = [c for c in children if chebyshev_distance(c.white_king, c.black_king) == nearest]
        optimal = best_moves(pos)
        draws = [lookup(c).result == "draw" for c in ties]
        best_opt += any(c in optimal for c in ties)
        worst_opt += all(c in optimal for c in ties)
        fewest_draws += all(draws)
        most_draws += any(draws)
    assert (100 * worst_opt / 2000, 100 * best_opt / 2000) == (14.75, 63.75)
    assert (100 * fewest_draws / 2000, 100 * most_draws / 2000) == (5.1, 11.15)
