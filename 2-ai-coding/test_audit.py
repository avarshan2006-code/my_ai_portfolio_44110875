"""Unit tests demonstrating the bug in audit_buggy.py and verifying the fix in audit_fixed.py."""

import unittest

from audit_buggy import audit_generated_output as buggy_audit
from audit_fixed import audit_generated_output as fixed_audit


SAMPLE_ROW = {
    "product_id": "P001",
    "category": "Electronics",
    "brand": "Samsung",
    "material": "Aluminium and glass",
    "color": "Graphite",
    "size": "6.5-inch display",
    "price": "24999",
    "features": "AMOLED display; 128GB storage; 5G connectivity; 5000mAh battery",
}

HALLUCINATED_COPY = {
    "title": "Samsung Graphite 5G 256GB AMOLED",  # 256GB is fabricated (row says 128GB)
    "description": (
        "Samsung Electronics features a 6.5-inch display crafted with Aluminium and glass "
        "in Graphite color. This product offers AMOLED display, 256GB storage, 5G connectivity, "
        "and a 10000mAh battery designed for everyday use. Built with quality materials, "
        "this Samsung item features reliable performance and connectivity for your everyday "
        "use at INR 24999."
    ),
    "keywords": ["Samsung", "AMOLED", "5G", "Graphite", "5000mAh", "ExtraKeyword"],
}


class TestAuditBugAndFix(unittest.TestCase):
    def test_buggy_version_misses_hallucinated_numbers_and_extra_keyword(self) -> None:
        result = buggy_audit(SAMPLE_ROW, HALLUCINATED_COPY)
        # Buggy version ignores digits, so 256gb and 10000mah are missed!
        self.assertNotIn("10000mah", result["unverified_terms"])
        self.assertNotIn("256gb", result["unverified_terms"])
        # Buggy version silently truncates 6 keywords to 5!
        self.assertEqual(result["keywords_count"], 5)

    def test_fixed_version_catches_hallucinated_specs_and_keyword_count(self) -> None:
        result = fixed_audit(SAMPLE_ROW, HALLUCINATED_COPY)
        self.assertIn("256gb", result["unverified_terms"])
        self.assertIn("10000mah", result["unverified_terms"])
        self.assertEqual(result["keywords_count"], 6)
        self.assertFalse(result["keywords_valid_==5"])

    def test_fixed_version_passes_faithful_output(self) -> None:
        faithful = {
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
        result = fixed_audit(SAMPLE_ROW, faithful)
        self.assertTrue(result["keywords_valid_==5"])
        self.assertEqual(result["unverified_terms"], "None")
        self.assertEqual(result["banned_claims_found"], "None")


if __name__ == "__main__":
    unittest.main()
