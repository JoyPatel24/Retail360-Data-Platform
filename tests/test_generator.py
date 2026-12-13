
import csv
import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import generate_data


class Retail360GeneratorTests(unittest.TestCase):
    def test_small_dataset_generation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            original_raw = generate_data.RAW
            generate_data.RAW = Path(temp_dir)
            try:
                counts = generate_data.generate(
                    customers_n=20, products_n=10, orders_n=50, seed=7
                )
                self.assertEqual(counts["customers"], 20)
                self.assertEqual(counts["products"], 10)
                self.assertGreater(counts["order_items"], 0)

                with (Path(temp_dir) / "orders" / "orders.jsonl").open(encoding="utf-8") as f:
                    orders = [json.loads(line) for line in f if line.strip()]
                self.assertEqual(len(orders), 51)  # 50 orders + one intentional duplicate
                self.assertEqual(orders[0]["order_id"], orders[-1]["order_id"])
            finally:
                generate_data.RAW = original_raw


if __name__ == "__main__":
    unittest.main()
