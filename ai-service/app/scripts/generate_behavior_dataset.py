import argparse

from app.services.behavior_generator_service import generate_user_behavior_dataset


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events", type=int, default=150000)
    args = parser.parse_args()
    print(generate_user_behavior_dataset(event_count=args.events))


if __name__ == "__main__":
    main()
