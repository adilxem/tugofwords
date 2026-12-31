"""Wire message protocol for tugofwords WebSockets
All JSON encoding, decoding, and Pydantic validation live in this module so rooms.py and game.py stay isolated with and never import json or pydantic directly
this is the only module to touch for later benchmarking JSON against protobuf
"""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter, ValidationError

Side = Literal["left", "right"]

class ProtocolError(ValueError):
    """Raised when an incoming WebSocket payload is invalid JSON or schema."""

class JoinMessage(BaseModel):
    type: Literal["join"] = "join"
    player_id: str = Field(min_length=1, max_length=64)
    
class KeyMessage(BaseModel):
    type: Literal["key"] = "key"
    char: str = Field(min_length=1, max_length=1)

# Discriminated union: Pydantic inspects `type` first to pick the exact model.
ClientMessage = Annotated[JoinMessage | KeyMessage, Field(discriminator="type")]
_client_adapter = TypeAdapter(ClientMessage)

class PlayerSnapshot(BaseModel):
    progress: int
    streak: int
    errors: int


class StartMessage(BaseModel):
    type: Literal["start"] = "start"
    text: str
    countdown: int
    side: Side


class StateMessage(BaseModel):
    type: Literal["state"] = "state"
    rope: int
    players: dict[Side, PlayerSnapshot]


class EndMessage(BaseModel):
    type: Literal["end"] = "end"
    winner: Side


class ErrorMessage(BaseModel):
    type: Literal["error"] = "error"
    detail: str


ServerMessage = StartMessage | StateMessage | EndMessage | ErrorMessage

def decode_client_message(raw: str) -> JoinMessage | KeyMessage:
    """Parse and validate raw JSON from a client; raises ProtocolError if bad."""
    try:
        return _client_adapter.validate_json(raw)
    except ValidationError as exc:
        raise ProtocolError(f"invalid message: {exc.error_count()} error(s)") from exc

def encode_server_message(msg: ServerMessage) -> str:
    """Serialize a typed server message into a JSON string for sending."""
    return msg.model_dump_json()