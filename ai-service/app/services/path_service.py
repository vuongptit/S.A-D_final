from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = BASE_DIR.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DATASET1_DIR = DATA_DIR / "dataset_1_user_behavior"
DATASET2_DIR = DATA_DIR / "dataset_2_session_shopping"
LSTM_DATASET_DIR = DATA_DIR / "dataset_lstm_user_behavior"
BILSTM_DATASET_DIR = DATA_DIR / "dataset_bilstm_user_behavior"
RNN_DATASET_DIR = DATA_DIR / "dataset_rnn_user_behavior"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MAPPINGS_DIR = ARTIFACTS_DIR / "mappings"
MODELS_DIR = ARTIFACTS_DIR / "models"
FAISS_DIR = ARTIFACTS_DIR / "faiss"
METRICS_DIR = ARTIFACTS_DIR / "metrics"
GRAPH_DIR = ARTIFACTS_DIR / "graph"
REPORTS_DIR = ARTIFACTS_DIR / "reports"


def ensure_ai_dirs() -> None:
    for path in [
        RAW_DIR,
        PROCESSED_DIR,
        DATASET1_DIR,
        DATASET2_DIR,
        LSTM_DATASET_DIR,
        BILSTM_DATASET_DIR,
        RNN_DATASET_DIR,
        DATA_DIR / "kb",
        MAPPINGS_DIR,
        MODELS_DIR,
        FAISS_DIR,
        METRICS_DIR,
        GRAPH_DIR,
        REPORTS_DIR,
    ]:
        path.mkdir(parents=True, exist_ok=True)
