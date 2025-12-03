from django.test import TestCase
from thinkr.api.categories.validators import validate_category_payload

class CategoryValidatorTests(TestCase):

    def test_name_is_required(self):
        valid, errors = validate_category_payload({
            "description": "something"
        })
        self.assertFalse(valid)
        self.assertIn("name", errors)

    def test_name_must_not_be_empty(self):
        valid, errors = validate_category_payload({"name": "   "})
        self.assertFalse(valid)
        self.assertIn("name", errors)

    def test_name_is_trimmed(self):
        valid, data = validate_category_payload({
            "name": "  Focus  "
        })
        self.assertTrue(valid)
        self.assertEqual(data["name"], "Focus")

    def test_description_is_trimmed(self):
        valid, data = validate_category_payload({
            "name": "Focus",
            "description": "  staying alert  "
        })
        self.assertTrue(valid)
        self.assertEqual(data["description"], "staying alert")

    def test_name_max_length(self):
        long_name = "a" * 101
        valid, errors = validate_category_payload({
            "name": long_name
        })
        self.assertFalse(valid)
        self.assertIn("name", errors)

    def test_valid_payload_passes(self):
        valid, data = validate_category_payload({
            "name": "Mindset",
            "description": "Internal patterns"
        })
        self.assertTrue(valid)
        self.assertEqual(data["name"], "Mindset")
        self.assertEqual(data["description"], "Internal patterns")
