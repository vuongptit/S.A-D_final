from app.services.product_data_service import fetch_and_save_products


def main() -> None:
    products = fetch_and_save_products()
    print(f"Saved {len(products)} products")


if __name__ == "__main__":
    main()
