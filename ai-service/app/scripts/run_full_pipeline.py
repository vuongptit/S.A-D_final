from app.services.behavior_generator_service import generate_user_behavior_dataset
from app.services.graph_service import build_graph
from app.services.product_data_service import fetch_and_save_products
from app.services.session_generator_service import generate_session_shopping_dataset
from app.services.training_service import train_model
from app.services.user_data_service import generate_and_save_users
from app.services.vector_service import build_faiss_index
from app.services.reporting_service import generate_professional_report


def main() -> None:
    print("[1/11] Fetching products...")
    fetch_and_save_products()
    print("[2/11] Generating users...")
    generate_and_save_users()
    print("[3/11] Generating User Behavior Dataset...")
    generate_user_behavior_dataset()
    print("[4/11] Generating Session Shopping Dataset...")
    generate_session_shopping_dataset()
    print("[5/11] Training LSTM on User Behavior Dataset...")
    train_model("user_behavior", "lstm", epochs=20)
    print("[6/11] Training BiLSTM on User Behavior Dataset...")
    train_model("user_behavior", "bilstm", epochs=20)
    print("[7/11] Training LSTM on Session Shopping Dataset...")
    train_model("session_shopping", "lstm", epochs=10)
    print("[8/11] Training BiLSTM on Session Shopping Dataset...")
    train_model("session_shopping", "bilstm", epochs=10)
    print("[9/11] Building FAISS index...")
    build_faiss_index(force=True)
    print("[10/11] Building Neo4j graph...")
    graph_result = build_graph()
    if graph_result.get("status") == "warning":
        print(f"Warning: {graph_result.get('warning')}")
    print("[11/11] Generating professional report...")
    result = generate_professional_report()
    print(f"Report saved: {result['report']}")


if __name__ == "__main__":
    main()
