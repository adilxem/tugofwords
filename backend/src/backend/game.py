from collections import deque
from dataclasses import dataclass, field
from typing import Literal

Side = Literal["left", "right"]

WIN_OFFSET = 100
MAX_KEYS_PER_SECOND = 20
STREAK_STEP = 10
MAX_STREAK_BONUX = 3

def calculate_pull(streak: int) -> int:
    # pull added by one correct keystroke after incremental streak
    bonus = min(streak // STREAK_STEP, MAX_STREAK_BONUX)
    return 1 + bonus

@dataclass
class PlayerState:
    player_id: str
    side: Side
    progress: int = 0
    streak: int = 0
    longest_streak: int = 0
    errors: int = 0
    pull: int = 0
    key_times: deque[float] = field(default_factory = deque)

@dataclass
class GameState:
    text: str
    players: dict[Side, PlayerState]
    winner: Side | None = None

    @classmethod
    def create(cls, text: str, left_id: str, right_id: str) -> "GameState":
        return cls (
            text = text,
            players = {
                "left": PlayerState(player_id=left_id, side="left"),
                "right": PlayerState(player_id=right_id, side="right")
            }
        )

    # determines the position of the rope
    @property
    def rope_offset(self) -> int:

        # raw calculates which player is winning; if raw > 0 right is winning
        raw = self.players["right"].pull - self.players["left"].pull

        # this ensures the returned rope_offset always remains [-100, 100]
        # This operation is commonly called clamping: keeping a value within a minimum and maximum
        return max(-WIN_OFFSET, min(WIN_OFFSET, raw))

    # determines if a valid key stroke is within the rate limit
    # Drop timestamps outside the trailing 1s window; rejected keys are NOT appended so a burst can't permanently lock out a real typist
    def _allow_key(self, player: PlayerState, now: float) -> bool:

        while player.key_times and now - player.key_times[0] >= 1.0:
            _ = player.key_times.popleft()

        if len(player.key_times) >= MAX_KEYS_PER_SECOND:
            return False

        player.key_times.append(now)
        return True

    # process one keystroke. returns true if visible game state changed
    def apply_key(self, side: Side, char: str, now: float) -> bool:

        # check game status. is there already a winner?
        if self.winner is not None:
            return False

        # get the player who typed the key
        # self.players["right"] retrieves the right player's object
        player = self.players[side]
        
        # check rate limit
        if not self._allow_key(player, now):
            return False

        # validate input. is the typed char exactly one character? has the player finished?
        if len(char) != 1 or player.progress >= len(self.text):
            return False

        if char == self.text[player.progress]:
            player.progress += 1
            player.streak += 1
            player.longest_streak = max(player.longest_streak, player.streak)

            # calculate pull for a valid key
            player.pull += calculate_pull(player.streak)

            offset = self.rope_offset
            if offset >= WIN_OFFSET:
                self.winner = "right"

            elif offset <= -WIN_OFFSET:
                self.winner = "left"

        else:
            player.errors += 1
            player.streak = 0

        return True

    # return the rope's position and the stats of both players
    def snapshot(self) -> dict[str, object]:

        return {
            "rope": self.rope_offset,
            "players": {
                player.player_id: {
                    "progress": player.progress,
                    "streak": player.streak,
                    "errors": player.errors,
                }
                for player in self.players.values()
            }
        }

    # def snapshot(self) -> dict:
    #     players_data = {}
    
    #     for player in self.players.values():
    #         players_data[player.player_id] = {
    #             "progress": player.progress,
    #             "streak": player.streak,
    #             "errors": player.errors,
    #         }
    
    #     return {
    #         "rope": self.rope_offset,
    #         "players": players_data,
    #     }