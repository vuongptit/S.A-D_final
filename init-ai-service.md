Bạn là senior backend engineer + AI engineer. Tôi sẽ cung cấp repo hiện tại của một hệ thống microservice bán hàng. Trong repo đã có các service:

- user-service: Django
- product-service: Django
- cart-service: Django
- order-service: Django
- payment-service: Django
- shipping-service: Django
- frontend: React
- gateway: Nginx
- ai-service: FastAPI skeleton

Nhiệm vụ của bạn là nâng cấp ai-service hiện tại thành AI microservice hoàn chỉnh cho:

1. Recommendation sản phẩm.
2. RAG chatbot tư vấn sản phẩm.
3. Knowledge Graph bằng Neo4j.
4. Vector Search bằng FAISS.
5. Huấn luyện và so sánh 2 model: LSTM và BiLSTM.
6. Sinh ít nhất 2 tập dữ liệu:
   - User Behavior Dataset
   - Session Shopping Dataset

LƯU Ý QUAN TRỌNG:

- Không tạo lại toàn bộ repo.
- Không phá cấu trúc các service hiện có.
- Chỉ thêm/sửa code trong thư mục ai-service, và nếu cần thì sửa docker-compose root để thêm Neo4j/AI route.
- ai-service hiện tại đã có:
  - ai-service/app/main.py
  - ai-service/app/config.py
  - ai-service/app/db.py
  - ai-service/requirements.txt
  - ai-service/Dockerfile
  - ai-service/docker-compose.yml
  - ai-service/.env.example
  - ai-service/README.md
- Hãy mở rộng từ skeleton này.
- Không viết pseudo-code.
- Code phải chạy được.
- Có fallback khi thiếu model/artifact.
- Có README hướng dẫn chạy.

====================================================
I. HIỆN TRẠNG AI-SERVICE
====================================================

Hiện tại ai-service rất tối giản:

- FastAPI app nằm ở:
  ai-service/app/main.py

- Config nằm ở:
  ai-service/app/config.py

- DB engine nằm ở:
  ai-service/app/db.py

- requirements.txt hiện chỉ có:
  fastapi
  uvicorn
  pydantic-settings
  SQLAlchemy
  psycopg

Cần giữ lại các endpoint health hiện tại:

- GET /health
- GET /health/db

Sau đó bổ sung các router mới.

====================================================
II. MỤC TIÊU AI-SERVICE
====================================================

AI-service cần có các chức năng:

1. Sinh dữ liệu sản phẩm demo thật/gần thật:
   - Product có tên thật hoặc gần thật.
   - Product có ảnh thật từ URL public.
   - Product có category, brand, price, rating, stock, description, tags, specifications.

2. Sinh dữ liệu user demo đầy đủ:
   - User có profile, persona, sở thích, mức thu nhập, độ nhạy giá.

3. Sinh 2 dataset:
   - Dataset 1: User Behavior Dataset
   - Dataset 2: Session Shopping Dataset

4. Train 2 model:
   - LSTM
   - BiLSTM

5. Có 4 thí nghiệm:
   - LSTM trên User Behavior Dataset
   - BiLSTM trên User Behavior Dataset
   - LSTM trên Session Shopping Dataset
   - BiLSTM trên Session Shopping Dataset

6. Có metrics:
   - loss
   - accuracy
   - precision@5
   - recall@5
   - hitrate@5
   - ndcg@5

7. Có API recommendation:
   - Recommend bằng LSTM hoặc BiLSTM.
   - Recommend hybrid bằng LSTM/BiLSTM + Graph + RAG score.

8. Có FAISS vector search:
   - Tạo embedding từ mô tả sản phẩm.
   - Search sản phẩm theo query text.

9. Có Neo4j Knowledge Graph:
   - User, Product, Category, Brand.
   - Quan hệ VIEW, CLICK, ADD_TO_CART, BUY, SIMILAR_TO.

10. Có RAG chatbot:
    - Nhận message.
    - Classify intent.
    - Retrieve bằng FAISS.
    - Retrieve bằng Neo4j nếu có user_id.
    - Generate answer bằng template local.
    - Không bắt buộc gọi OpenAI API.
    - Nếu có OPENAI_API_KEY thì cho phép dùng LLM thật, nhưng phải có fallback template.

====================================================
III. TECH STACK
====================================================

Dùng:

- Python 3.12 hoặc 3.11
- FastAPI
- Uvicorn
- Pydantic
- pydantic-settings
- SQLAlchemy
- PostgreSQL hoặc SQLite fallback
- PyTorch
- pandas
- numpy
- scikit-learn
- Faker
- requests
- faiss-cpu
- sentence-transformers
- neo4j
- joblib
- python-dotenv

Không dùng TensorFlow.

====================================================
IV. CẤU TRÚC THƯ MỤC CẦN THÊM VÀO ai-service
====================================================

Giữ các file cũ, sau đó thêm cấu trúc sau:

ai-service/
├── app/
│ ├── main.py # sửa để include routers
│ ├── config.py # mở rộng config
│ ├── db.py # giữ và có thể mở rộng
│ ├── **init**.py
│ │
│ ├── models/
│ │ ├── **init**.py
│ │ ├── schemas.py
│ │ ├── lstm_model.py
│ │ └── bilstm_model.py
│ │
│ ├── routers/
│ │ ├── **init**.py
│ │ ├── health_router.py
│ │ ├── data_router.py
│ │ ├── events_router.py
│ │ ├── recommendation_router.py
│ │ ├── chatbot_router.py
│ │ └── training_router.py
│ │
│ ├── services/
│ │ ├── **init**.py
│ │ ├── path_service.py
│ │ ├── product_data_service.py
│ │ ├── user_data_service.py
│ │ ├── behavior_generator_service.py
│ │ ├── session_generator_service.py
│ │ ├── dataset_builder_service.py
│ │ ├── training_service.py
│ │ ├── recommendation_service.py
│ │ ├── vector_service.py
│ │ ├── graph_service.py
│ │ ├── rag_service.py
│ │ ├── llm_service.py
│ │ └── hybrid_service.py
│ │
│ ├── scripts/
│ │ ├── **init**.py
│ │ ├── fetch_products.py
│ │ ├── generate_users.py
│ │ ├── generate_behavior_dataset.py
│ │ ├── generate_session_dataset.py
│ │ ├── train_lstm.py
│ │ ├── train_bilstm.py
│ │ ├── build_faiss.py
│ │ ├── build_neo4j.py
│ │ └── run_full_pipeline.py
│ │
│ └── utils/
│ ├── **init**.py
│ ├── file_utils.py
│ ├── text_utils.py
│ ├── metrics.py
│ └── scoring_utils.py
│
├── data/
│ ├── raw/
│ ├── processed/
│ ├── dataset_1_user_behavior/
│ ├── dataset_2_session_shopping/
│ └── kb/
│
├── artifacts/
│ ├── mappings/
│ ├── models/
│ ├── faiss/
│ ├── metrics/
│ └── graph/
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md

====================================================
V. CONFIG
====================================================

Mở rộng ai-service/app/config.py.

Settings cần có:

- service_name
- debug
- database_url
- product_service_url
- user_service_url
- cart_service_url
- order_service_url
- payment_service_url
- shipping_service_url
- neo4j_uri
- neo4j_username
- neo4j_password
- embedding_model
- max_sequence_len
- default_recommend_limit
- hybrid_w_lstm
- hybrid_w_graph
- hybrid_w_rag
- openai_api_key
- local_llm_url

Cập nhật .env.example:

SERVICE_NAME=ai-service
DEBUG=True
DATABASE_URL=postgresql+psycopg://user:userpassword@ai-db:5432/ai_db

PRODUCT_SERVICE_URL=http://product-service:8000
USER_SERVICE_URL=http://user-service:8000
CART_SERVICE_URL=http://cart-service:8000
ORDER_SERVICE_URL=http://order-service:8000
PAYMENT_SERVICE_URL=http://payment-service:8000
SHIPPING_SERVICE_URL=http://shipping-service:8000

NEO4J_URI=bolt://neo4j:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

MAX_SEQUENCE_LEN=10
DEFAULT_RECOMMEND_LIMIT=10

HYBRID_W_LSTM=0.5
HYBRID_W_GRAPH=0.3
HYBRID_W_RAG=0.2

OPENAI_API_KEY=
LOCAL_LLM_URL=

====================================================
VI. SINH PRODUCT THẬT/GẦN THẬT CÓ ẢNH THẬT
====================================================

Tạo service:
app/services/product_data_service.py

Tạo script:
app/scripts/fetch_products.py

Yêu cầu rất quan trọng:

- Product không được là "Product 1", "Product 2".
- Product phải có tên thật hoặc gần thật.
- Product phải có ảnh thật từ URL public.
- Ưu tiên lấy từ public API:
  1. https://dummyjson.com/products
  2. https://fakestoreapi.com/products
- Nếu API lỗi, dùng fallback seed data local trong code, nhưng fallback cũng phải có tên sản phẩm, category, brand, image_url thật/gần thật.
- Không tải ảnh về local, chỉ lưu image_url.

Product schema:

{
"product_id": "P00001",
"external_id": "dummyjson_1",
"name": "iPhone 9",
"brand": "Apple",
"category": "smartphones",
"price": 549.0,
"discount_percentage": 12.96,
"rating": 4.69,
"stock": 94,
"description": "An apple mobile which is nothing like apple",
"tags": ["iphone", "apple", "smartphone", "ios", "premium"],
"image_url": "https://...",
"thumbnail_url": "https://...",
"specifications": {
"brand": "Apple",
"category": "smartphones",
"price_segment": "premium",
"rating_level": "high"
},
"created_at": "2026-05-25T00:00:00"
}

Cần normalize category về các category chuẩn:

- smartphones
- laptops
- tablets
- accessories
- mens_fashion
- womens_fashion
- beauty
- home_decoration
- furniture
- groceries
- electronics
- watches
- shoes
- bags
- sports
- automotive

Cần suy luận brand nếu thiếu:

- iPhone -> Apple
- MacBook -> Apple
- Galaxy -> Samsung
- ThinkPad -> Lenovo
- Aspire -> Acer
- Redmi -> Xiaomi
- Pixel -> Google
- PlayStation -> Sony
- Xbox -> Microsoft
- Nike -> Nike
- Adidas -> Adidas

Nếu không suy luận được thì brand = "Generic".

Cần tạo tags tự động từ:

- name
- brand
- category
- description
- price_segment
- rating_level

Price segment:

- budget
- mid_range
- premium
- luxury

Rating level:

- low
- medium
- high
- excellent

Output bắt buộc:

- data/raw/products_raw.json
- data/processed/products.json
- data/processed/products.csv

Tạo API:
GET /api/data/products

Trả danh sách product đã sinh/fetch.

====================================================
VII. SINH USER ĐẦY ĐỦ
====================================================

Tạo service:
app/services/user_data_service.py

Tạo script:
app/scripts/generate_users.py

Sinh ít nhất 500 users.

User schema:

{
"user_id": "U00001",
"full_name": "Nguyen Van A",
"email": "user1@example.com",
"gender": "male",
"age": 28,
"city": "Hanoi",
"country": "Vietnam",
"income_level": "middle",
"preferred_categories": ["smartphones", "laptops"],
"preferred_brands": ["Apple", "Samsung"],
"price_sensitivity": "medium",
"shopping_persona": "tech_enthusiast",
"created_at": "2026-05-25T00:00:00"
}

Dùng Faker để sinh tên/email/city.

shopping_persona gồm:

- budget_hunter
- premium_buyer
- brand_loyalist
- casual_browser
- tech_enthusiast
- fashion_lover
- home_maker
- impulse_buyer
- researcher
- gift_buyer

income_level:

- low
- middle
- upper_middle
- high

price_sensitivity:

- low
- medium
- high

Logic sinh phải hợp lý:

- tech_enthusiast thích smartphones, laptops, electronics.
- fashion_lover thích mens_fashion, womens_fashion, shoes, bags, watches.
- home_maker thích furniture, home_decoration, groceries.
- premium_buyer thường income_level high hoặc upper_middle, price_sensitivity low.
- budget_hunter thường price_sensitivity high.
- brand_loyalist có 1-3 preferred_brands rõ ràng.

Output:

- data/processed/users.json
- data/processed/users.csv

Tạo API:
GET /api/data/users

====================================================
VIII. DATASET 1 - USER BEHAVIOR DATASET
====================================================

Tạo service:
app/services/behavior_generator_service.py

Tạo script:
app/scripts/generate_behavior_dataset.py

Dataset này mô phỏng hành vi dài hạn của user.

Sinh ít nhất:

- 50,000 behavior events

Action:

- view
- click
- search
- add_to_cart
- remove_from_cart
- wishlist
- purchase
- rate

Action weight:

- view: 1
- click: 1
- search: 1
- add_to_cart: 3
- remove_from_cart: 2
- wishlist: 4
- purchase: 5
- rate: 5

Event schema:

{
"event_id": "E000001",
"user_id": "U00001",
"session_id": "S000001",
"product_id": "P00012",
"action": "add_to_cart",
"action_weight": 3,
"category": "smartphones",
"brand": "Apple",
"price": 549.0,
"timestamp": "2026-05-25T10:30:00",
"metadata": {
"source": "synthetic",
"persona": "tech_enthusiast"
}
}

Logic sinh phải có xác suất hợp lý:

- User thích category nào thì chọn product category đó nhiều hơn.
- User thích brand nào thì chọn brand đó nhiều hơn.
- budget_hunter thích discount cao, giá thấp.
- premium_buyer thích rating cao, giá cao.
- tech_enthusiast hay xem smartphones, laptops, electronics.
- fashion_lover hay xem fashion, shoes, bags, watches.
- Nếu user vừa view/click nhiều sản phẩm cùng category, event tiếp theo có xác suất cao cùng category.
- purchase thường xuất hiện sau view/click/add_to_cart.
- remove_from_cart dễ xảy ra khi price cao và user price_sensitivity high.

Output:

- data/dataset_1_user_behavior/events.json
- data/dataset_1_user_behavior/events.csv

Sau đó build sequence:

- Group event theo user_id.
- Sort theo timestamp.
- Bỏ event không có product_id nếu có.
- Tạo sliding window.
- max_len = config.MAX_SEQUENCE_LEN, mặc định 10.
- Split train/val/test = 70/15/15.

Sequence sample schema:

{
"user_id": "U00001",
"input_sequence": ["P00001", "P00005", "P00009"],
"target_product": "P00011"
}

Output:

- data/dataset_1_user_behavior/train_sequences.json
- data/dataset_1_user_behavior/val_sequences.json
- data/dataset_1_user_behavior/test_sequences.json
- data/dataset_1_user_behavior/train_sequences.csv
- data/dataset_1_user_behavior/val_sequences.csv
- data/dataset_1_user_behavior/test_sequences.csv

Tạo API:
POST /api/data/generate/user-behavior

====================================================
IX. DATASET 2 - SESSION SHOPPING DATASET
====================================================

Tạo service:
app/services/session_generator_service.py

Tạo script:
app/scripts/generate_session_dataset.py

Dataset này mô phỏng hành vi trong một phiên mua sắm realtime.

Sinh ít nhất:

- 10,000 sessions
- 30,000 session events

Intent:

- buy_smartphone
- buy_laptop
- buy_fashion_item
- buy_home_item
- compare_products
- discount_hunting
- gift_shopping
- casual_browsing
- buy_accessory
- buy_beauty_product

Session schema:

{
"session_id": "SS000001",
"user_id": "U00008",
"intent": "buy_laptop",
"budget": "medium",
"started_at": "2026-05-25T10:00:00",
"ended_at": "2026-05-25T10:20:00",
"target_product": "P00044"
}

Session event schema:

{
"event_id": "SE000001",
"session_id": "SS000001",
"user_id": "U00008",
"action": "search",
"query": "laptop gaming",
"product_id": null,
"timestamp": "2026-05-25T10:01:00"
}

Action:

- search
- view
- click
- compare
- add_to_cart
- purchase

Logic sinh:

- Mỗi session có 1 intent chính.
- buy_laptop ưu tiên category laptops.
- buy_smartphone ưu tiên category smartphones.
- discount_hunting ưu tiên product discount cao.
- compare_products thường có action compare với 2-3 product cùng category.
- add_to_cart/purchase thường là product đã view/click trước đó.
- target_product thường là product add_to_cart hoặc purchase cuối session.

Output:

- data/dataset_2_session_shopping/sessions.json
- data/dataset_2_session_shopping/sessions.csv
- data/dataset_2_session_shopping/session_events.json
- data/dataset_2_session_shopping/session_events.csv

Build sequence:

- Group theo session_id.
- Sort theo timestamp.
- Lấy product_id từ view/click/compare/add_to_cart/purchase.
- Tạo input_sequence -> target_product.
- max_len = 10.
- Split train/val/test = 70/15/15.

Output:

- data/dataset_2_session_shopping/train_sequences.json
- data/dataset_2_session_shopping/val_sequences.json
- data/dataset_2_session_shopping/test_sequences.json
- data/dataset_2_session_shopping/train_sequences.csv
- data/dataset_2_session_shopping/val_sequences.csv
- data/dataset_2_session_shopping/test_sequences.csv

Tạo API:
POST /api/data/generate/session-shopping

====================================================
X. LSTM MODEL
====================================================

Tạo file:
app/models/lstm_model.py

Dùng PyTorch.

Model class:

LSTMRecommender

Yêu cầu:

- Input là tensor [batch_size, sequence_len]
- Dùng nn.Embedding, không dùng one-hot.
- Dùng padding_idx=0.
- Dùng nn.LSTM(batch_first=True).
- Dùng Dropout.
- Dùng Linear output ra num_products + 1.
- Output logits shape [batch_size, num_products + 1].

Constructor:

class LSTMRecommender(nn.Module):
def **init**(
self,
num_products: int,
embedding_dim: int = 128,
hidden_dim: int = 128,
num_layers: int = 1,
dropout: float = 0.2,
):
...

====================================================
XI. BiLSTM MODEL
====================================================

Tạo file:
app/models/bilstm_model.py

Dùng PyTorch.

Model class:

BiLSTMRecommender

Yêu cầu:

- Input là tensor [batch_size, sequence_len]
- Dùng nn.Embedding padding_idx=0.
- Dùng nn.LSTM(batch_first=True, bidirectional=True).
- Dùng Dropout.
- Linear input size phải là hidden_dim \* 2.
- Output logits shape [batch_size, num_products + 1].

Constructor tương tự LSTM.

====================================================
XII. TRAINING SERVICE
====================================================

Tạo:
app/services/training_service.py
app/utils/metrics.py
app/scripts/train_lstm.py
app/scripts/train_bilstm.py

Yêu cầu:

- Train được cả Dataset 1 và Dataset 2.
- CLI args:
  --dataset user_behavior hoặc session_shopping
  --epochs default 10
  --batch-size default 64
  --lr default 0.001

Lệnh chạy:

python -m app.scripts.train_lstm --dataset user_behavior --epochs 10
python -m app.scripts.train_bilstm --dataset user_behavior --epochs 10
python -m app.scripts.train_lstm --dataset session_shopping --epochs 10
python -m app.scripts.train_bilstm --dataset session_shopping --epochs 10

Cần tạo product2idx và idx2product:

- artifacts/mappings/product2idx.json
- artifacts/mappings/idx2product.json

Padding:

- PAD = 0
- Product index bắt đầu từ 1.

Loss:

- CrossEntropyLoss

Optimizer:

- Adam

Metrics:

- accuracy
- precision@5
- recall@5
- hitrate@5
- ndcg@5

Lưu model:

- artifacts/models/user_behavior_lstm.pt
- artifacts/models/user_behavior_bilstm.pt
- artifacts/models/session_shopping_lstm.pt
- artifacts/models/session_shopping_bilstm.pt

Lưu metrics:

- artifacts/metrics/user_behavior_lstm_metrics.json
- artifacts/metrics/user_behavior_bilstm_metrics.json
- artifacts/metrics/session_shopping_lstm_metrics.json
- artifacts/metrics/session_shopping_bilstm_metrics.json

Lưu comparison:

- artifacts/metrics/comparison.json

comparison.json phải gồm 4 kết quả.

Tạo API:
POST /api/training/train

Request:
{
"dataset": "user_behavior",
"model": "lstm",
"epochs": 5,
"batch_size": 64,
"lr": 0.001
}

Response:
{
"status": "ok",
"dataset": "user_behavior",
"model": "lstm",
"metrics": {...}
}

Tạo API:
GET /api/training/metrics

====================================================
XIII. RECOMMENDATION SERVICE
====================================================

Tạo:
app/services/recommendation_service.py
app/routers/recommendation_router.py

API:
GET /api/recommendations

Query params:

- user_id optional
- session_id optional
- model: lstm hoặc bilstm
- dataset: user_behavior hoặc session_shopping
- limit default 10

Ví dụ:
GET /api/recommendations?user_id=U00001&model=lstm&dataset=user_behavior&limit=10

Logic:

1. Load events/sequences tương ứng.
2. Lấy lịch sử product gần nhất của user hoặc session.
3. Load mapping product2idx/idx2product.
4. Load model tương ứng.
5. Encode + padding.
6. Predict top-k.
7. Loại sản phẩm đã purchase nếu có dữ liệu.
8. Join product info từ data/processed/products.json.
9. Trả product đầy đủ, có image_url.

Nếu model chưa train:

- Không được crash.
- Fallback sang rule-based recommendation:
  - popular products
  - preferred category products
  - graph results nếu có

Response:

{
"user_id": "U00001",
"session_id": null,
"dataset": "user_behavior",
"model": "lstm",
"fallback": false,
"recommendations": [
{
"product_id": "P00012",
"name": "iPhone 9",
"brand": "Apple",
"category": "smartphones",
"price": 549.0,
"rating": 4.69,
"image_url": "https://...",
"score": 0.91,
"reason": "Phù hợp với lịch sử xem sản phẩm smartphones và thương hiệu Apple của bạn"
}
]
}

====================================================
XIV. FAISS VECTOR SEARCH
====================================================

Tạo:
app/services/vector_service.py
app/scripts/build_faiss.py

Build documents từ products.json.

Document text:

Product ID: P00012
Name: iPhone 9
Brand: Apple
Category: smartphones
Price: 549
Rating: 4.69
Description: ...
Tags: iphone, apple, smartphone, ios, premium
Specifications: ...

Embedding:

- Dùng sentence-transformers.
- Model từ config EMBEDDING_MODEL.
- Default: sentence-transformers/all-MiniLM-L6-v2

Lưu:

- artifacts/faiss/products.index
- artifacts/faiss/product_documents.json
- artifacts/faiss/product_metadata.json

Tạo service function:
search_products_by_text(query: str, top_k: int = 10)

Trả:

- product_id
- similarity_score
- product info
- matched_text

Tạo API:
POST /api/training/build-faiss

Request:
{
"force": true
}

Tạo API:
GET /api/search/vector?query=laptop gaming&limit=10

====================================================
XV. NEO4J KNOWLEDGE GRAPH
====================================================

Tạo:
app/services/graph_service.py
app/scripts/build_neo4j.py

Cập nhật docker-compose của ai-service để có neo4j.

Neo4j nodes:

- User
- Product
- Category
- Brand

Relationships:

- (:User)-[:VIEWED]->(:Product)
- (:User)-[:CLICKED]->(:Product)
- (:User)-[:ADDED_TO_CART]->(:Product)
- (:User)-[:BOUGHT]->(:Product)
- (:Product)-[:BELONGS_TO]->(:Category)
- (:Product)-[:MADE_BY]->(:Brand)
- (:Product)-[:SIMILAR_TO]->(:Product)

Build graph từ:

- data/processed/users.json
- data/processed/products.json
- data/dataset_1_user_behavior/events.json

SIMILAR_TO logic:

- cùng category
- cùng brand
- price_segment giống nhau
- rating_level giống nhau
- tag overlap

Graph service cần có fallback:

- Nếu Neo4j không chạy, không crash API.
- Trả empty graph recommendations và warning.

Tạo API:
POST /api/training/build-graph

Graph recommendation logic:
Với user_id:

- Lấy product user đã VIEWED/CLICKED/ADDED_TO_CART/BOUGHT.
- Tìm product SIMILAR_TO.
- Loại product đã BOUGHT.
- Trả top-k.

Tạo API:
GET /api/search/graph?user_id=U00001&limit=10

====================================================
XVI. RAG CHATBOT
====================================================

Tạo:
app/services/rag_service.py
app/services/llm_service.py
app/routers/chatbot_router.py

API:
POST /api/chatbot

Request:
{
"user_id": "U00001",
"message": "Tôi cần laptop gaming giá rẻ"
}

Intent classifier rule-based:

- greeting: "hello", "hi", "xin chào", "chào"
- product_advice: "nên mua", "tư vấn", "cần", "gợi ý", "recommend"
- product_compare: "so sánh", "khác nhau", "compare"
- recommendation: "đề xuất cho tôi", "phù hợp với tôi"
- policy_question: "đổi trả", "bảo hành", "giao hàng", "thanh toán"
- unknown

Pipeline:

1. Classify intent.
2. Nếu product_advice:
   - FAISS search theo message.
   - Graph search theo user_id nếu có.
   - Merge product.
   - Generate answer template.
3. Nếu recommendation:
   - Gọi recommendation_service hoặc hybrid_service.
4. Nếu product_compare:
   - Tìm 2-3 product liên quan bằng FAISS.
   - Generate comparison answer.
5. Nếu policy_question:
   - Trả lời bằng policy template local.
6. Nếu greeting:
   - Trả lời chào.
7. Nếu unknown:
   - Gợi ý user hỏi về sản phẩm.

Không bắt buộc dùng OpenAI.
llm_service.py cần có:

- generate_template_answer(...)
- optional generate_with_openai(...) nếu OPENAI_API_KEY có giá trị
- fallback template nếu gọi LLM lỗi.

Response:

{
"answer": "Bạn có thể tham khảo các sản phẩm sau...",
"intent": "product_advice",
"products": [
{
"product_id": "P00033",
"name": "...",
"price": 799.0,
"rating": 4.6,
"image_url": "https://...",
"reason": "Phù hợp với nhu cầu laptop gaming giá rẻ"
}
],
"sources": [
{
"type": "faiss",
"product_id": "P00033"
},
{
"type": "neo4j",
"product_id": "P00044"
}
]
}

====================================================
XVII. HYBRID RECOMMENDATION
====================================================

Tạo:
app/services/hybrid_service.py

API:
GET /api/recommendations/hybrid

Query params:

- user_id required
- query optional
- model lstm hoặc bilstm, default bilstm
- dataset user_behavior hoặc session_shopping, default user_behavior
- limit default 10

Hybrid score:

final_score = w_lstm _ model_score + w_graph _ graph_score + w_rag \* rag_score

Weights lấy từ config:

- HYBRID_W_LSTM
- HYBRID_W_GRAPH
- HYBRID_W_RAG

Logic:

1. Lấy top product từ LSTM/BiLSTM.
2. Lấy top product từ Neo4j.
3. Nếu có query, lấy top product từ FAISS.
4. Normalize score về 0-1.
5. Merge theo product_id.
6. Tính final_score.
7. Join product info.
8. Sort giảm dần.

Response:

{
"user_id": "U00001",
"query": "laptop gaming",
"dataset": "user_behavior",
"model": "bilstm",
"weights": {
"model": 0.5,
"graph": 0.3,
"rag": 0.2
},
"recommendations": [
{
"product_id": "P00044",
"name": "...",
"brand": "...",
"category": "laptops",
"price": 799.0,
"image_url": "https://...",
"model_score": 0.81,
"graph_score": 0.70,
"rag_score": 0.92,
"final_score": 0.805,
"reason": "Sản phẩm phù hợp với lịch sử hành vi, quan hệ sản phẩm và truy vấn hiện tại"
}
]
}

====================================================
XVIII. EVENTS API ĐỂ TÍCH HỢP SERVICE KHÁC
====================================================

Tạo:
app/routers/events_router.py

API:
POST /api/events

Request:
{
"user_id": "1",
"session_id": "S123",
"product_id": "101",
"action": "add_to_cart",
"timestamp": "2026-05-25T10:30:00",
"metadata": {
"source_service": "cart-service"
}
}

Lưu event append vào:

- data/dataset_1_user_behavior/live_events.jsonl

Nếu sau này có DB thì có thể lưu DB, nhưng hiện tại append file là đủ.

Không crash nếu file chưa tồn tại.

====================================================
XIX. MAIN.PY
====================================================

Sửa ai-service/app/main.py:

- Giữ app FastAPI hiện tại.
- Include routers:
  - health_router
  - data_router
  - events_router
  - recommendation_router
  - chatbot_router
  - training_router

Endpoint prefix:

- /api/data
- /api/events
- /api/recommendations
- /api/chatbot
- /api/training

Giữ:

- GET /health
- GET /health/db

====================================================
XX. DOCKER COMPOSE
====================================================

Sửa ai-service/docker-compose.yml:

Services:

- ai-db
- neo4j
- ai-service

Port:

- ai-service: "5007:8000"
- ai-db: "5437:5432"
- neo4j browser: "7474:7474"
- neo4j bolt: "7687:7687"

Neo4j env:
NEO4J_AUTH=neo4j/password

ai-service depends_on:

- ai-db
- neo4j

Cần chú ý PyTorch, sentence-transformers, faiss có thể làm Docker image nặng. Nhưng vẫn phải viết requirements đúng.

====================================================
XXI. REQUIREMENTS.TXT
====================================================

Cập nhật ai-service/requirements.txt thêm:

fastapi
uvicorn[standard]
pydantic-settings
SQLAlchemy
psycopg[binary]
requests
pandas
numpy
scikit-learn
faker
torch
faiss-cpu
sentence-transformers
neo4j
joblib
python-dotenv

Không pin version quá cứng nếu có nguy cơ conflict, nhưng ưu tiên version ổn định.

====================================================
XXII. FULL PIPELINE
====================================================

Tạo script:
app/scripts/run_full_pipeline.py

Chạy:

python -m app.scripts.run_full_pipeline

Nó thực hiện:

1. Fetch real products.
2. Generate users.
3. Generate User Behavior Dataset.
4. Generate Session Shopping Dataset.
5. Train LSTM trên User Behavior Dataset.
6. Train BiLSTM trên User Behavior Dataset.
7. Train LSTM trên Session Shopping Dataset.
8. Train BiLSTM trên Session Shopping Dataset.
9. Build FAISS index.
10. Build Neo4j graph.
11. Save comparison metrics.

Có log rõ ràng:

[1/11] Fetching products...
[2/11] Generating users...
...

Nếu Neo4j chưa chạy:

- Bỏ qua build graph.
- In warning.
- Không làm fail toàn bộ pipeline.

====================================================
XXIII. README
====================================================

Cập nhật ai-service/README.md.

README phải có:

1. Mục tiêu AI-service.
2. Kiến trúc.
3. Cách cài thư viện local.
4. Cách chạy Docker.
5. Cách chạy full pipeline.
6. Mô tả product data.
7. Mô tả user data.
8. Mô tả 2 dataset.
9. Mô tả LSTM/BiLSTM.
10. Mô tả metrics.
11. Mô tả FAISS.
12. Mô tả Neo4j.
13. Mô tả RAG chatbot.
14. Mô tả hybrid recommendation.
15. Danh sách API.
16. Ví dụ curl.

Lệnh mẫu:

cd ai-service
cp .env.example .env
pip install -r requirements.txt
python -m app.scripts.run_full_pipeline
uvicorn app.main:app --reload --port 8007

Docker:

cd ai-service
docker compose up --build

Test:

curl http://localhost:5007/health
curl http://localhost:5007/api/data/products
curl "http://localhost:5007/api/recommendations?user_id=U00001&model=lstm&dataset=user_behavior&limit=5"

====================================================
XXIV. API BẮT BUỘC
====================================================

Phải có các endpoint sau:

Health:

- GET /health
- GET /health/db

Data:

- GET /api/data/products
- GET /api/data/users
- POST /api/data/fetch-products
- POST /api/data/generate-users
- POST /api/data/generate/user-behavior
- POST /api/data/generate/session-shopping

Events:

- POST /api/events

Training:

- POST /api/training/train
- POST /api/training/build-faiss
- POST /api/training/build-graph
- GET /api/training/metrics

Search:

- GET /api/search/vector?query=...&limit=10
- GET /api/search/graph?user_id=...&limit=10

Recommendation:

- GET /api/recommendations
- GET /api/recommendations/hybrid

Chatbot:

- POST /api/chatbot

Nếu route organization khác một chút thì vẫn được, nhưng README phải ghi rõ.

====================================================
XXV. FRONTEND TÍCH HỢP SAU NÀY
====================================================

Chưa cần sửa frontend trong task này.

Nhưng API response phải đủ thông tin để frontend hiển thị product card:

- product_id
- name
- brand
- category
- price
- rating
- image_url
- score
- reason

====================================================
XXVI. YÊU CẦU CHẤT LƯỢNG
====================================================

- Code chạy được.
- Không để hàm rỗng.
- Không viết pseudo-code.
- Không tạo lại repo.
- Không động vào các service khác nếu không cần.
- Không phá health check hiện tại.
- Có xử lý lỗi file không tồn tại.
- Có fallback khi model chưa train.
- Có fallback khi FAISS index chưa build.
- Có fallback khi Neo4j chưa chạy.
- Có comment ở các logic quan trọng.
- Tách logic vào services, router chỉ gọi service.
- Dữ liệu product phải nhìn thật.
- Product phải có ảnh thật.
- User profile phải hợp lý.
- 2 dataset phải khác nhau rõ ràng.
- LSTM/BiLSTM dùng cho recommendation, không dùng để chat.
- RAG dùng FAISS + Neo4j + template/LLM.
- Metrics phải có comparison 4 thí nghiệm.

====================================================
XXVII. CÁCH TRẢ LỜI
====================================================

Hãy tạo code theo từng file. Với mỗi file, ghi rõ path.

Ưu tiên làm theo thứ tự:

1. Update requirements, config, path utilities.
2. Product data service.
3. User data service.
4. Dataset generators.
5. LSTM/BiLSTM models.
6. Training service.
7. Recommendation service.
8. FAISS service.
9. Neo4j service.
10. RAG chatbot.
11. Routers.
12. main.py.
13. docker-compose.yml.
14. README.md.

Bây giờ hãy code phần nâng cấp ai-service theo đúng repo hiện tại.
