from django.test import TestCase, Client
from thinkr.models import User, Category

class CategoryAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email="api@test.com",
            password="pass123"
        )
        self.list_url = "/api/categories/"

    def test_create_category(self):
        data = {
            "name": "Work",
            "description": "Work-related thoughts"
        }
        response = self.client.post(self.list_url, data,
                                    content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["name"], "Work")

    def test_create_invalid_category(self):
        data = {
            "description": "Missing name"
        }
        response = self.client.post(self.list_url, data,
                                    content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_list_categories(self):
        Category.objects.create(name="Health")
        Category.objects.create(name="Mindset")

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_get_single_category(self):
        category = Category.objects.create(name="Sleep")
        url = f"/api/categories/{category.id}/"

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Sleep")

    def test_update_category(self):
        category = Category.objects.create(name="Old Name")
        url = f"/api/categories/{category.id}/"

        data = {"name": "New Name"}
        response = self.client.put(url, data,
                                   content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "New Name")

    def test_delete_category(self):
        category = Category.objects.create(name="To Delete")
        url = f"/api/categories/{category.id}/"

        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Category.objects.filter(id=category.id).exists())