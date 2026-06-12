from datetime import datetime, timezone

from fastapi import APIRouter

from app.models.schemas import EventRequest
from app.services.path_service import BILSTM_DATASET_DIR, DATASET1_DIR, LSTM_DATASET_DIR, RNN_DATASET_DIR
from app.utils.file_utils import write_jsonl

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("")
def ingest_event(event: EventRequest):
    payload = event.model_dump()
    payload["timestamp"] = payload["timestamp"] or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    for dataset_dir in [DATASET1_DIR, LSTM_DATASET_DIR, BILSTM_DATASET_DIR, RNN_DATASET_DIR]:
        write_jsonl(dataset_dir / "live_events.jsonl", payload)
    return {"status": "ok", "event": payload}
