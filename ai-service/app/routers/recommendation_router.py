from fastapi import APIRouter

from app.services.hybrid_service import hybrid_recommendations
from app.services.recommendation_service import recommend_products

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("")
def recommendations(
    user_id: str | None = None,
    session_id: str | None = None,
    model: str = "rnn",
    dataset: str = "auto",
    limit: int = 10,
):
    return recommend_products(user_id=user_id, session_id=session_id, model=model, dataset=dataset, limit=limit)


@router.get("/hybrid")
def hybrid(
    user_id: str,
    query: str | None = None,
    model: str = "rnn",
    dataset: str = "auto",
    limit: int = 10,
    current_product_id: str | None = None,
):
    return hybrid_recommendations(
        user_id=user_id,
        query=query,
        model=model,
        dataset=dataset,
        limit=limit,
        current_product_id=current_product_id,
    )
