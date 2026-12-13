
"""Lightweight standard-library validation for generated Retail360 files."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def read_csv(relative_path):
    with (RAW / relative_path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_jsonl(relative_path):
    with (RAW / relative_path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    customers = read_csv("customers/customers.csv")
    products = read_csv("products/products.csv")
    orders = read_jsonl("orders/orders.jsonl")
    items = read_csv("order_items/order_items.csv")
    payments = read_csv("payments/payments.csv")
    inventory = read_csv("inventory/inventory_snapshots.csv")
    shipments = read_csv("shipments/shipments.csv")

    customer_ids = {r["customer_id"] for r in customers}
    product_ids = {r["product_id"] for r in products}
    order_ids = {r["order_id"] for r in orders}

    checks = {
        "customers_not_empty": len(customers) > 0,
        "products_not_empty": len(products) > 0,
        "orders_not_empty": len(orders) > 0,
        "all_order_customers_exist": all(r["customer_id"] in customer_ids for r in orders),
        "all_item_orders_exist": all(r["order_id"] in order_ids for r in items),
        "all_item_products_exist": all(r["product_id"] in product_ids for r in items),
        "one_payment_per_unique_order": len(payments) == len({r['order_id'] for r in orders}),
        "inventory_has_rows": len(inventory) > 0,
        "shipments_have_valid_orders": all(r["order_id"] in order_ids for r in shipments),
        "controlled_duplicate_present": len(orders) > len({r["order_id"] for r in orders}),
    }

    print("Retail360 Phase 1 validation")
    print("-" * 42)
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
    failed = [name for name, passed in checks.items() if not passed]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed.")
    if failed:
        raise SystemExit("Validation failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
