

"""
Model Test Scaffold for new Thinkr modules.

Copy this file into:
    thinkr/tests/<module_name>/test_models.py

Then replace placeholders:
    {{module}}   → module name (e.g., thoughts)
    {{Model}}    → model class name (e.g., Thought)

This file is intentionally generic and should be customized for each module.
"""

from django.test import TestCase
from thinkr.models import User, {{Model}}

class {{Model}}ModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="modeltester@example.com",
            password="pass123"
        )

    def test_create_{{module}}_minimal(self):
        """
        Create a new {{Model}} with minimal required fields.
        """
        obj = {{Model}}.objects.create(
            user=self.user,
            # Add required fields here
        )
        self.assertIsNotNone(obj.id)

    def test_create_{{module}}_with_all_fields(self):
        """
        Create a new {{Model}} with full field set.
        """
        obj = {{Model}}.objects.create(
            user=self.user,
            # Add all fields here
        )
        self.assertIsNotNone(obj.id)

    def test_string_representation(self):
        """
        Verify __str__ returns a meaningful string.
        Replace according to your model's __str__.
        """
        obj = {{Model}}.objects.create(
            user=self.user,
            # Add enough fields for __str__
        )
        self.assertIsInstance(str(obj), str)

    def test_field_defaults(self):
        """
        Ensure default values are correctly applied.
        Modify based on your model fields.
        """
        obj = {{Model}}.objects.create(
            user=self.user,
            # Minimal fields
        )
        # Example assertion:
        # self.assertEqual(obj.status, "active")
        self.assertTrue(hasattr(obj, "id"))