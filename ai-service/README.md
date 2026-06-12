# AI Service

FastAPI AI microservice for product recommendations, RAG chatbot, FAISS vector search, Neo4j knowledge graph, and LSTM/BiLSTM sequence recommendation experiments.

## Architecture

- `app/services`: product/user generation, dataset builders, training, recommendation, FAISS, Neo4j, RAG, hybrid scoring.
- `app/routers`: thin HTTP API layer.
- `data`: raw products, processed products/users, User Behavior Dataset, Session Shopping Dataset.
- `artifacts`: model checkpoints, mappings, FAISS index, graph fallback data, metrics comparison.

## Local Setup

```bash
cd ai-service
cp .env.example .env
pip install -r requirements.txt
python -m app.scripts.run_full_pipeline
uvicorn app.main:app --reload --port 8007
```

The full pipeline fetches public product data, generates at least 500 users, builds two datasets, trains four experiments, builds FAISS, attempts to build Neo4j, and writes a professional HTML report to `artifacts/reports/index.html`. If Neo4j is unavailable, graph fallback files are still written.

## Docker

```bash
cd ai-service
docker compose up --build
```

Ports:

- AI service: `http://localhost:5007`
- Postgres: `localhost:5437`
- Neo4j browser: `http://localhost:7474`
- Neo4j bolt: `localhost:7687`

## Data

Products are synced from `product-service` through `GET /api/products/internal/ai-products`. Seed the product-service database first with `python manage.py seed_products --reset` or `docker compose exec product-service python manage.py seed_products --reset`. Output files:

- `data/raw/products_raw.json`
- `data/processed/products.json`
- `data/processed/products.csv`

Users are synced from `user-service` through `GET /api/users/internal/ai-users`. Seed the user-service database first with `python manage.py seed_users --customers 500 --reset-customers` or the equivalent Docker command. Customer AI preferences are stored in profile metadata and exported to AI-service. Output files:

- `data/processed/users.json`
- `data/processed/users.csv`

Dataset 1, User Behavior Dataset, simulates long-term user behavior and writes events plus train/val/test sequence splits under `data/dataset_1_user_behavior`.

Dataset 2, Session Shopping Dataset, simulates realtime shopping sessions and writes sessions, session events, and train/val/test sequence splits under `data/dataset_2_session_shopping`.

## Models And Metrics

Training uses PyTorch `LSTMRecommender` and `BiLSTMRecommender` with embedding, padding index `0`, LSTM/BiLSTM, dropout, and linear output over `num_products + 1`.

Metrics:

- loss
- accuracy
- precision@5
- recall@5
- hitrate@5
- ndcg@5

Artifacts:

- `artifacts/models/user_behavior_lstm.pt`
- `artifacts/models/user_behavior_bilstm.pt`
- `artifacts/models/session_shopping_lstm.pt`
- `artifacts/models/session_shopping_bilstm.pt`
- `artifacts/metrics/comparison.json`
- `artifacts/reports/index.html`
- `artifacts/reports/*.svg`

## Search And RAG

FAISS indexes product documents built from name, brand, category, price, rating, description, tags, and specifications. If FAISS or sentence-transformers is unavailable, vector search falls back to token scoring.

Neo4j graph contains User, Product, Category, and Brand nodes with behavior and similarity relationships. If Neo4j is unavailable, graph recommendation uses `artifacts/graph/similar_products.json`.

The chatbot classifies intent with rules, retrieves products through FAISS and Neo4j when useful, then answers with a local template. `OPENAI_API_KEY` or `LOCAL_LLM_URL` can be configured later, but local fallback is always available.

Hybrid recommendation combines model score, graph score, and RAG score using env weights:

```text
final_score = HYBRID_W_LSTM * model_score + HYBRID_W_GRAPH * graph_score + HYBRID_W_RAG * rag_score
```

## API

Health:

- `GET /health`
- `GET /health/db`

Data:

- `GET /api/data/products`
- `GET /api/data/users`
- `POST /api/data/fetch-products`
- `POST /api/data/generate-users`
- `POST /api/data/generate/user-behavior`
- `POST /api/data/generate/session-shopping`

Events:

- `POST /api/events`

Training:

- `POST /api/training/train`
- `POST /api/training/build-faiss`
- `POST /api/training/build-graph`
- `GET /api/training/metrics`

Search:

- `GET /api/search/vector?query=laptop gaming&limit=10`
- `GET /api/search/graph?user_id=U00001&limit=10`

Recommendation:

- `GET /api/recommendations?user_id=U00001&model=lstm&dataset=user_behavior&limit=5`
- `GET /api/recommendations/hybrid?user_id=U00001&query=laptop gaming&limit=5`

Chatbot:

- `POST /api/chatbot`

## Curl Examples

```bash
curl http://localhost:5007/health
curl http://localhost:5007/api/data/products
curl "http://localhost:5007/api/recommendations?user_id=U00001&model=lstm&dataset=user_behavior&limit=5"
curl -X POST http://localhost:5007/api/chatbot -H "Content-Type: application/json" -d "{\"user_id\":\"U00001\",\"message\":\"Tôi cần laptop gaming giá rẻ\"}"
```
