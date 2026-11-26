from app.db.seeds.seed_all import seed_all


def main() -> None:
    summary = seed_all()
    print(
        "Seed complete: "
        f"{summary['tenants']} tenants, "
        f"{summary['users']} users, "
        f"{summary['documents']} documents, "
        f"{summary['sales_records']} sales records"
    )


if __name__ == "__main__":
    main()
