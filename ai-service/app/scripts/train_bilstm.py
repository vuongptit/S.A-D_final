import argparse

from app.services.training_service import train_model


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", choices=["user_behavior", "session_shopping"], required=True)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=0.001)
    args = parser.parse_args()
    print(train_model(args.dataset, "bilstm", args.epochs, args.batch_size, args.lr))


if __name__ == "__main__":
    main()
