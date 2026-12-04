from storage import load_data, save_data, load_spare_stock

from scripts.seed import (
    create_assets,
    create_technicians,
    create_spare_stock
)


def main():

    (
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records
    ) = load_data()

    spare_stock = load_spare_stock()

    if requests or work_orders or part_issues or repair_records:
        raise ValueError(
            "Demo data file is not empty. "
            "Use a fresh demo_data.json file."
        )

    create_assets(assets)
    create_technicians(technicians)
    create_spare_stock(spare_stock)

    save_data(
        assets,
        requests,
        work_orders,
        technicians,
        part_issues,
        repair_records,
        spare_stock=spare_stock
    )

    print("\nClean demo data created successfully!")
    print("Assets:", len(assets))
    print("Technicians:", len(technicians))
    print("Breakdown Requests:", len(requests))
    print("Work Orders:", len(work_orders))
    print("Spare Parts:", len(spare_stock))


if __name__ == "__main__":
    main()