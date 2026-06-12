from fastapi import APIRouter

from app.models.schemas import BuildRequest, TrainRequest
from app.services.graph_service import build_graph, graph_recommendations
from app.services.training_service import load_all_metrics, train_model
from app.services.vector_service import build_faiss_index, search_products_by_text

router = APIRouter(tags=["training-search"])


@router.post("/api/training/train")
def train(request: TrainRequest):
    metrics = train_model(request.dataset, request.model, request.epochs, request.batch_size, request.lr)
    return {"status": "ok", "dataset": request.dataset, "model": request.model, "metrics": metrics}


@router.get("/api/training/metrics")
def metrics():
    return load_all_metrics()


@router.post("/api/training/build-faiss")
def build_faiss(request: BuildRequest):
    return build_faiss_index(force=request.force)


@router.post("/api/training/build-graph")
def build_neo4j_graph():
    return build_graph()


@router.get("/api/search/vector")
def vector_search(query: str, limit: int = 10):
    return {"query": query, "results": search_products_by_text(query, limit)}


@router.get("/api/search/graph")
def graph_search(user_id: str, limit: int = 10):
    return graph_recommendations(user_id, limit)
