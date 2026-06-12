from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    service_name: str = "ai-service"
    debug: bool = False
    database_url: str = "postgresql+psycopg://user:userpassword@ai-db:5432/ai_db"
    product_service_url: str = "http://product-service:8000"
    user_service_url: str = "http://user-service:8000"
    cart_service_url: str = "http://cart-service:8000"
    order_service_url: str = "http://order-service:8000"
    payment_service_url: str = "http://payment-service:8000"
    shipping_service_url: str = "http://shipping-service:8000"
    internal_api_key: str = "dev-internal-key"
    neo4j_uri: str = "bolt://neo4j:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = "password"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_sequence_len: int = 10
    default_recommend_limit: int = 10
    hybrid_w_lstm: float = 0.5
    hybrid_w_graph: float = 0.3
    hybrid_w_rag: float = 0.2
    openai_api_key: str = ""
    local_llm_url: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
