"""Sample typing passages for tugofwords.

Kept separate from game.py so we can swap in a database or difficulty-based
word bank later without touching match rules. Called by rooms.py (Phase 2)
when a match starts; tests pass fixed strings directly into GameState.
"""

import random

TEXTS: tuple[str, ...] = (
    "the quick brown fox jumps over the lazy dog near the quiet river bank",
    "typing fast is fun but steady accuracy pulls the rope across the center line",
    "clean code is easier to debug than clever code written in a late night rush",
    "every keystroke travels over one open socket straight to the authoritative server",
    "small commits with clear tests keep a growing backend calm and predictable",
)


def pick_text() -> str:
    """Return one random passage for a new match."""
    return random.choice(TEXTS)
