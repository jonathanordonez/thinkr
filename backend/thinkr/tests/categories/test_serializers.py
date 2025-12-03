from django.test import TestCase
from thinkr.models import Category
from thinkr.api.categories.serializers import (
    serialize_category,
    serialize_categories
)

class CategorySerializerTests(TestCase):

    def test_serialize_single_category(self):
        category = Category.objects.create(
            name="Mindfulness",
            description="Awareness and presence"
        )

        data = serialize_category(category)

        self.assertEqual(data["id"], category.id)
        self.assertEqual(data["name"], "Mindfulness")
        self.assertEqual(data["description"], "Awareness and presence")

    def test_serialize_category_list(self):
        cat1 = Category.objects.create(name="Work")
        cat2 = Category.objects.create(name="Health")

        data = serialize_categories([cat1, cat2])

        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["name"], "Work")
        self.assertEqual(data[1]["name"], "Health")

    def test_serialize_trims_whitespace(self):
        category = Category.objects.create(
            name="  Focus  ",
            description="  Staying on track  "
        )

        data = serialize_category(category)

        # The serializer should trim whitespace
        self.assertEqual(data["name"], "Focus")
        self.assertEqual(data["description"], "Staying on track")
