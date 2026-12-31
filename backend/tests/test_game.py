"""Unit tests for the pure tugofwords game engine (game.py).

Uses fixed text strings and explicit `now` timestamps so tests never depend on
texts.py, randomness, sleep(), or FastAPI. Run locally via `pytest` and on
every push in GitHub Actions (Milestone 3).
"""

from backend.game import GameState, calculate_pull


def test_calculate_pull_tiers() -> None:
    assert calculate_pull(0) == 1
    assert calculate_pull(9) == 1
    assert calculate_pull(10) == 2
    assert calculate_pull(25) == 3
    assert calculate_pull(30) == 4
    assert calculate_pull(100) == 4


def test_right_player_wins_and_rope_clamps() -> None:
    game = GameState.create("a" * 50, "l", "r")
    # Space keys 0.1s apart (10 keys/sec) so we stay under the 20/sec limit.
    for i in range(40):
        assert game.apply_key("right", "a", i * 0.1) is True

    # Pull sums to 103 (9*1 + 10*2 + 10*3 + 10*4 + 4), clamped to +100.
    assert game.players["right"].pull == 103
    assert game.rope_offset == 100
    assert game.winner == "right"
    # Post-win keystrokes must be ignored so finished matches never mutate.
    assert game.apply_key("left", "a", 10.0) is False
    assert game.players["left"].progress == 0


def test_left_player_wins_at_negative_offset() -> None:
    game = GameState.create("a" * 50, "l", "r")
    for i in range(40):
        assert game.apply_key("left", "a", i * 0.1) is True

    assert game.rope_offset == -100
    assert game.winner == "left"


def test_rate_limit_sliding_window() -> None:
    game = GameState.create("a" * 30, "l", "r")
    results = [game.apply_key("left", "a", 0.0) for _ in range(21)]
    assert results[:20] == [True] * 20
    assert results[20] is False
    assert game.apply_key("left", "a", 0.99) is False
    assert game.apply_key("left", "a", 1.0) is True
    assert game.players["left"].progress == 21


def test_invalid_char_and_end_of_text_guards() -> None:
    game = GameState.create("ab", "l", "r")
    assert game.apply_key("left", "", 0.0) is False
    assert game.apply_key("left", "ab", 0.1) is False
    assert game.apply_key("left", "a", 0.2) is True
    assert game.apply_key("left", "b", 0.3) is True
    assert game.apply_key("left", "c", 0.4) is False
    assert game.players["left"].progress == 2


def test_snapshot_matches_protocol() -> None:
    game = GameState.create("abc", "p1", "p2")
    assert game.apply_key("right", "a", 0.0) is True
    assert game.snapshot() == {
        "rope": 1,
        "players": {
            "p1": {"progress": 0, "streak": 0, "errors": 0},
            "p2": {"progress": 1, "streak": 1, "errors": 0},
        },
    }

def test_wrong_char_resets_streak_without_moving_rope() -> None:
    game = GameState.create("abcde", "l", "r")
    assert game.apply_key("left", "a", 0.0) is True
    assert game.apply_key("left", "b", 0.1) is True
    assert game.apply_key("left", "c", 0.2) is True
    assert game.players["left"].progress == 3 and game.players["left"].streak == 3

    offset_before = game.rope_offset
    assert game.apply_key("left", "f", 0.6) is True
    assert game.players["left"].progress != 4 and game.players["left"].streak != 3
    assert game.players["left"].streak == 0
    assert game.players["left"].longest_streak == 3
    assert game.players["left"].errors == 1
    assert game.rope_offset != -4
    assert game.rope_offset == -3
    assert offset_before == game.rope_offset