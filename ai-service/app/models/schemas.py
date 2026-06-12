from typing import Any, Literal

from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    dataset: Literal[
        "auto",
        "user_behavior",
        "session_shopping",
        "lstm_user_behavior",
        "bilstm_user_behavior",
        "rnn_user_behavior",
    ] = "auto"
    model: Literal["lstm", "bilstm", "rnn"]
    epochs: int = 10
    batch_size: int = 64
    lr: float = 0.001


class BuildRequest(BaseModel):
    force: bool = False


class ChatRequest(BaseModel):
    user_id: str | None = None
    message: str


class EventRequest(BaseModel):
    user_id: str
    session_id: str
    product_id: str | None = None
    action: str
    timestamp: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
