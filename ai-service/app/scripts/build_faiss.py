from app.services.vector_service import build_faiss_index


def main() -> None:
    print(build_faiss_index(force=True))


if __name__ == "__main__":
    main()
