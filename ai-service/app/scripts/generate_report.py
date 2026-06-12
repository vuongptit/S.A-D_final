from app.services.reporting_service import generate_professional_report


def main() -> None:
    result = generate_professional_report()
    print(result["report"])
    print("Charts:", ", ".join(result["charts"]))


if __name__ == "__main__":
    main()
