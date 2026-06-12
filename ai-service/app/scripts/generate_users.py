from app.services.user_data_service import generate_and_save_users


def main() -> None:
    users = generate_and_save_users()
    print(f"Saved {len(users)} users")


if __name__ == "__main__":
    main()
