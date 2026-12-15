"""Unit tests for AI-44 dataset integrity and Responsible AI output auditing."""

import csv
import os
import unittest

from catalogue_validator import (
    REQUIRED_COLUMNS,
    audit_generated_output,
    clean_str,
    find_missing_attributes,
)

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "products.csv")


class TestProductDatasetAndAudit(unittest.TestCase):
    def test_products_csv_meets_schema_and_minimum_rows(self) -> None:
        with open(DATA_PATH, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

        self.assertGreaterEqual(len(rows), 60)
        for col in REQUIRED_COLUMNS:
            self.assertIn(col, rows[0])

        for row in rows:
            self.assertEqual(find_missing_attributes(row), [], f"Missing attrs in {row.get('product_id')}")

    def test_missing_attribute_detection(self) -> None:
        incomplete = {
            "product_id": "P999",
            "category": "Electronics",
            "brand": "",
            "material": "Plastic",
            "color": "Black",
            "size": "Standard",
            "price": "",
            "features": "USB",
        }
        self.assertEqual(find_missing_attributes(incomplete), ["brand", "price"])

    def test_audit_accepts_faithful_output(self) -> None:
        with open(DATA_PATH, encoding="utf-8", newline="") as handle:
            first_row = next(csv.DictReader(handle))

        generated = {
            "product_id": first_row["product_id"],
            "title": "Samsung Graphite 6.5-inch AMOLED 128GB 5G",
            "description": (
                "Samsung Electronics in Graphite features a 6.5-inch display with Aluminium and glass "
                "material. This product is designed with AMOLED display, 128GB storage, 5G connectivity, "
                "and a 5000mAh battery for everyday use. With price INR 24999, this Samsung Electronics "
                "item is crafted for everyday use with Aluminium and glass material, Graphite color, "
                "6.5-inch display size, 128GB storage, 5G connectivity, and 5000mAh battery features."
            ),
            "keywords": ["Samsung", "AMOLED", "128GB", "5G", "Graphite"],
        }
        audit = audit_generated_output(first_row, generated)
        self.assertTrue(audit["title_valid_<=70"])
        self.assertTrue(audit["word_count_valid_60_90"])
        self.assertTrue(audit["keywords_valid_==5"])
        self.assertEqual(audit["unverified_terms"], "None")
        self.assertEqual(audit["banned_claims_found"], "None")

    def test_audit_flags_banned_claims_and_hallucinated_specs(self) -> None:
        sample = {
            "product_id": "P001",
            "category": "Electronics",
            "brand": "Samsung",
            "material": "Aluminium and glass",
            "color": "Graphite",
            "size": "6.5-inch display",
            "price": "24999",
            "features": "AMOLED display; 128GB storage; 5G connectivity; 5000mAh battery",
        }
        bad = {
            "title": "Best in India Samsung 256GB",
            "description": "Samsung 256GB device with 10000mAh battery.",
            "keywords": ["Samsung", "5G"],
        }
        audit = audit_generated_output(sample, bad)
        self.assertFalse(audit["word_count_valid_60_90"])
        self.assertFalse(audit["keywords_valid_==5"])
        self.assertIn("256gb", audit["unverified_terms"])
        self.assertIn("10000mah", audit["unverified_terms"])
        self.assertIn("best in india", audit["banned_claims_found"])

    def test_clean_str_handles_none_and_nan(self) -> None:
        self.assertEqual(clean_str(None), "")
        self.assertEqual(clean_str(float("nan")), "")
        self.assertEqual(clean_str("  Nike  "), "Nike")


if __name__ == "__main__":
    unittest.main()
