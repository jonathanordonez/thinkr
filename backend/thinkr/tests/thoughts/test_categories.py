from django.test import TestCase, Client
from thinkr.models import User, Thought, Category

class ThoughtCategoryAPITests(TestCase):
    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            email="api@test.com",
            password="pass123"
        )

        self.cat1 = Category.objects.create(name="Mindset")
        self.cat2 = Category.objects.create(name="Work")
        self.cat3 = Category.objects.create(name="Habits")

        self.list_url = "/api/thoughts/"

    # -------------------------------------------------------------
    # CREATE
    # -------------------------------------------------------------
    def test_create_thought_with_categories(self):
        payload = {
            "user_id": self.user.id,
            "content": "A categorized thought",
            "category_ids": [self.cat1.id, self.cat3.id]
        }

        response = self.client.post(
            self.list_url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        data = response.json()

        self.assertEqual(data["category_ids"], [self.cat1.id, self.cat3.id])

        thought = Thought.objects.get(id=data["id"])
        self.assertEqual(
            sorted(list(thought.categories.values_list("id", flat=True))),
            sorted([self.cat1.id, self.cat3.id])
        )

    def test_create_thought_rejects_invalid_category_ids(self):
        payload = {
            "user_id": self.user.id,
            "content": "Bad categories",
            "category_ids": [999, self.cat1.id]
        }

        response = self.client.post(
            self.list_url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("category_ids", response.json())

    # -------------------------------------------------------------
    # RETRIEVE
    # -------------------------------------------------------------
    def test_retrieve_thought_includes_category_ids(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Retrieve me"
        )
        thought.categories.add(self.cat1, self.cat2)

        url = f"/api/thoughts/{thought.id}/"
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(
            sorted(data["category_ids"]),
            sorted([self.cat1.id, self.cat2.id])
        )

    # -------------------------------------------------------------
    # UPDATE
    # -------------------------------------------------------------
    def test_update_thought_categories(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Updating categories"
        )
        thought.categories.add(self.cat1)

        url = f"/api/thoughts/{thought.id}/"

        payload = {"category_ids": [self.cat2.id, self.cat3.id]}

        response = self.client.put(
            url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()

        self.assertEqual(
            sorted(data["category_ids"]),
            sorted([self.cat2.id, self.cat3.id])
        )

        thought.refresh_from_db()
        self.assertEqual(
            sorted(list(thought.categories.values_list("id", flat=True))),
            sorted([self.cat2.id, self.cat3.id])
        )

    def test_update_rejects_invalid_category_ids(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Invalid update"
        )
        url = f"/api/thoughts/{thought.id}/"

        payload = {"category_ids": [777]}

        response = self.client.put(
            url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("category_ids", response.json())

    # -------------------------------------------------------------
    # DELETE — category relationship should not break deletion
    # -------------------------------------------------------------
    def test_delete_thought_with_categories(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Delete me"
        )
        thought.categories.add(self.cat1, self.cat2)

        url = f"/api/thoughts/{thought.id}/"

        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)

        self.assertFalse(Thought.objects.filter(id=thought.id).exists())