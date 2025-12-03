from django.test import TestCase
from thinkr.models import Category

class CategoryModelTests(TestCase):

    def test_create_category_minimal(self):
        category = Category.objects.create(name="Focus")
        self.assertIsNotNone(category.id)
        self.assertEqual(category.name, "Focus")
        self.assertIsNone(category.description)

    def test_create_category_full(self):
        category = Category.objects.create(
            name="Mindfulness",
            description="Awareness and presence"
        )
        self.assertIsNotNone(category.id)
        self.assertEqual(category.name, "Mindfulness")
        self.assertEqual(category.description, "Awareness and presence")

    def test_name_is_unique(self):
        Category.objects.create(name="Sleep")
        with self.assertRaises(Exception):
            Category.objects.create(name="Sleep")

    def test_string_representation(self):
        category = Category.objects.create(name="Anxiety")
        self.assertEqual(str(category), "Anxiety")

    def test_default_ordering_by_name(self):
        cat_b = Category.objects.create(name="B")
        cat_a = Category.objects.create(name="A")

        categories = list(Category.objects.all())
        self.assertEqual(categories[0].name, "A")
        self.assertEqual(categories[1].name, "B")
