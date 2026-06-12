import argparse

from app.services.session_generator_service import generate_session_shopping_dataset


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sessions", type=int, default=30000)
    args = parser.parse_args()
    print(generate_session_shopping_dataset(session_count=args.sessions))


if __name__ == "__main__":
    main()
