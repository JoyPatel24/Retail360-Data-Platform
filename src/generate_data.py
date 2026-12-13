
"""
Retail360 synthetic source-data generator.
Uses only Python's standard library. Generates CSV and JSONL source extracts.
Run from repository root:
    python src/generate_data.py
    python src/generate_data.py --customers 1000 --products 100 --orders 10000 --seed 42
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

CITIES = ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar", "Mumbai", "Pune", "Jaipur"]
STATES = ["Gujarat", "Gujarat", "Gujarat", "Gujarat", "Gujarat", "Maharashtra", "Maharashtra", "Rajasthan"]
SEGMENTS = ["Consumer", "Corporate", "Small Business"]
CATEGORIES = {
    "Electronics": ["Wireless Mouse", "Keyboard", "Headphones", "Monitor", "Webcam"],
    "Home": ["Storage Box", "Desk Lamp", "Water Bottle", "Bedsheet", "Organizer"],
    "Fashion": ["T-Shirt", "Jeans", "Backpack", "Sneakers", "Jacket"],
    "Grocery": ["Coffee", "Rice", "Cooking Oil", "Tea", "Snacks"],
}
PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Net Banking", "Wallet"]
PAYMENT_STATUSES = ["SUCCESS", "SUCCESS", "SUCCESS", "PENDING", "FAILED", "REFUNDED"]
ORDER_STATUSES = ["DELIVERED", "DELIVERED", "DELIVERED", "SHIPPED", "PROCESSING", "CANCELLED"]
CARRIERS = ["BlueDart", "Delhivery", "DTDC", "Ecom Express"]


def iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def generate(customers_n: int, products_n: int, orders_n: int, seed: int) -> dict[str, int]:
    rng = random.Random(seed)
    RAW.mkdir(parents=True, exist_ok=True)
    today = date.today()
    start_date = today - timedelta(days=365)

    customers = []
    for i in range(1, customers_n + 1):
        city_idx = rng.randrange(len(CITIES))
        created = start_date + timedelta(days=rng.randint(0, 330))
        customers.append({
            "customer_id": f"C{i:06d}",
            "customer_name": f"Customer {i:06d}",
            "email": f"customer{i:06d}@example.test",
            "city": CITIES[city_idx] if rng.random() > 0.025 else "",
            "state": STATES[city_idx],
            "customer_segment": rng.choice(SEGMENTS),
            "created_at": iso(datetime.combine(created, datetime.min.time(), tzinfo=timezone.utc)),
            "updated_at": iso(datetime.combine(created + timedelta(days=rng.randint(0, 30)), datetime.min.time(), tzinfo=timezone.utc)),
        })

    products = []
    product_ids = []
    for i in range(1, products_n + 1):
        category = rng.choice(list(CATEGORIES))
        price = round(rng.uniform(150, 25000), 2)
        cost = round(price * rng.uniform(0.45, 0.82), 2)
        pid = f"P{i:05d}"
        product_ids.append(pid)
        products.append({
            "product_id": pid,
            "product_name": rng.choice(CATEGORIES[category]) + f" {i:03d}",
            "category": category,
            "brand": f"Brand-{rng.randint(1, 15):02d}",
            "unit_price": price,
            "unit_cost": cost,
            "is_active": rng.choice([True, True, True, False]),
            "updated_at": iso(datetime.now(timezone.utc) - timedelta(days=rng.randint(0, 90))),
        })

    customer_ids = [c["customer_id"] for c in customers]
    orders, order_items, payments, shipments = [], [], [], []
    inventory = []
    order_id_num = 1
    item_id_num = 1
    payment_id_num = 1
    shipment_id_num = 1

    for _ in range(orders_n):
        customer_id = rng.choice(customer_ids)
        order_dt = datetime.combine(
            start_date + timedelta(days=rng.randint(0, 364)),
            datetime.min.time(),
            tzinfo=timezone.utc
        ) + timedelta(hours=rng.randint(7, 22), minutes=rng.randint(0, 59))
        status = rng.choice(ORDER_STATUSES)
        order_id = f"O{order_id_num:08d}"
        order_id_num += 1

        item_count = rng.randint(1, 4)
        order_total = 0.0
        chosen_products = rng.sample(product_ids, k=min(item_count, len(product_ids)))
        for pid in chosen_products:
            product = products[int(pid[1:]) - 1]
            qty = rng.randint(1, 3)
            unit_price = float(product["unit_price"])
            discount_pct = rng.choice([0, 0, 0.05, 0.10, 0.15])
            line_total = round(qty * unit_price * (1 - discount_pct), 2)
            order_total += line_total
            order_items.append({
                "order_item_id": f"OI{item_id_num:09d}",
                "order_id": order_id,
                "product_id": pid,
                "quantity": qty,
                "unit_price": unit_price,
                "discount_pct": discount_pct,
                "line_amount": line_total,
            })
            item_id_num += 1

        order_total = round(order_total, 2)
        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_timestamp": iso(order_dt),
            "order_status": status,
            "currency": "INR",
            "order_amount": order_total,
            "source_updated_at": iso(order_dt + timedelta(hours=rng.randint(0, 48))),
        })

        payment_status = rng.choice(PAYMENT_STATUSES)
        payments.append({
            "payment_id": f"PAY{payment_id_num:09d}",
            "order_id": order_id,
            "payment_timestamp": iso(order_dt + timedelta(minutes=rng.randint(1, 120))),
            "payment_method": rng.choice(PAYMENT_METHODS),
            "payment_status": payment_status,
            "payment_amount": order_total if payment_status != "FAILED" else 0.0,
            "currency": "INR",
        })
        payment_id_num += 1

        if status in ("DELIVERED", "SHIPPED"):
            dispatch = order_dt + timedelta(days=rng.randint(0, 3))
            delivered = dispatch + timedelta(days=rng.randint(1, 8)) if status == "DELIVERED" else None
            shipments.append({
                "shipment_id": f"SH{shipment_id_num:08d}",
                "order_id": order_id,
                "carrier": rng.choice(CARRIERS),
                "dispatch_timestamp": iso(dispatch),
                "delivery_timestamp": iso(delivered) if delivered else "",
                "shipment_status": "DELIVERED" if delivered else "IN_TRANSIT",
            })
            shipment_id_num += 1

    # Daily inventory snapshot per product and warehouse (three warehouses).
    warehouses = ["WH-AHM", "WH-SUR", "WH-MUM"]
    for day_offset in (0, 1, 2, 3, 4, 5, 6):
        snapshot_date = today - timedelta(days=day_offset)
        for product in products:
            for warehouse in warehouses:
                qty = rng.randint(0, 500)
                # A small number of intentionally invalid source rows for quarantine testing.
                if rng.random() < 0.002:
                    qty = -rng.randint(1, 10)
                inventory.append({
                    "snapshot_date": snapshot_date.isoformat(),
                    "product_id": product["product_id"],
                    "warehouse_id": warehouse,
                    "available_quantity": qty,
                    "reserved_quantity": rng.randint(0, 30),
                })

    # Controlled source imperfections: duplicate one order row and leave some customer cities blank.
    if orders and rng.random() < 1.0:
        orders.append(dict(orders[0]))

    write_csv(RAW / "customers" / "customers.csv", customers, list(customers[0].keys()))
    write_csv(RAW / "products" / "products.csv", products, list(products[0].keys()))
    write_jsonl(RAW / "orders" / "orders.jsonl", orders)
    write_csv(RAW / "order_items" / "order_items.csv", order_items, list(order_items[0].keys()))
    write_csv(RAW / "payments" / "payments.csv", payments, list(payments[0].keys()))
    write_csv(RAW / "inventory" / "inventory_snapshots.csv", inventory, list(inventory[0].keys()))
    write_csv(RAW / "shipments" / "shipments.csv", shipments, list(shipments[0].keys()))

    return {
        "customers": len(customers),
        "products": len(products),
        "orders_including_controlled_duplicate": len(orders),
        "order_items": len(order_items),
        "payments": len(payments),
        "inventory_snapshots": len(inventory),
        "shipments": len(shipments),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Retail360 synthetic source datasets.")
    parser.add_argument("--customers", type=int, default=1000)
    parser.add_argument("--products", type=int, default=100)
    parser.add_argument("--orders", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if min(args.customers, args.products, args.orders) <= 0:
        parser.error("customers, products and orders must all be greater than zero")

    counts = generate(args.customers, args.products, args.orders, args.seed)
    print("Retail360 source data generated successfully.")
    for name, count in counts.items():
        print(f"{name:40s} {count:>10,}")
    print(f"\nOutput directory: {RAW}")


if __name__ == "__main__":
    main()
