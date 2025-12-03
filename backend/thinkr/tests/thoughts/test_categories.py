from django.test import TestCase, Client
from unittest.mock import patch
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
    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_create_thought_with_categories(self, mock_ai):
        # Mock AI to return empty list so it doesn't interfere with this test
        mock_ai.return_value = []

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

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_create_thought_rejects_invalid_category_ids(self, mock_ai):
        # Mock AI to return empty list
        mock_ai.return_value = []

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

    # -------------------------------------------------------------
    # CATEGORY APPEND / REMOVE
    # -------------------------------------------------------------
    def test_append_category_to_thought(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Append category test"
        )
        thought.categories.add(self.cat1)

        url = f"/api/thoughts/{thought.id}/categories/add/"
        payload = {"category_id": self.cat2.id}

        response = self.client.post(
            url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()

        expected_ids = [self.cat1.id, self.cat2.id]
        self.assertEqual(sorted(data["category_ids"]), sorted(expected_ids))

        thought.refresh_from_db()
        self.assertEqual(
            sorted(list(thought.categories.values_list("id", flat=True))),
            sorted(expected_ids)
        )

    def test_append_category_rejects_invalid_id(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Invalid append"
        )

        url = f"/api/thoughts/{thought.id}/categories/add/"
        payload = {"category_id": 999}

        response = self.client.post(
            url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("category_id", response.json())

    def test_remove_category_from_thought(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Remove category test"
        )
        thought.categories.add(self.cat1, self.cat2)

        url = f"/api/thoughts/{thought.id}/categories/remove/"
        payload = {"category_id": self.cat2.id}

        response = self.client.post(
            url,
            payload,
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        data = response.json()

        expected_ids = [self.cat1.id]
        self.assertEqual(sorted(data["category_ids"]), sorted(expected_ids))

        thought.refresh_from_db()
        self.assertEqual(
            sorted(list(thought.categories.values_list("id", flat=True))),
            sorted(expected_ids)
        )

    def test_remove_category_idempotent(self):
        thought = Thought.objects.create(
            user=self.user,
            content="Idempotent remove"
        )
        thought.categories.add(self.cat1)

        url = f"/api/thoughts/{thought.id}/categories/remove/"
        payload = {"category_id": self.cat2.id}  # cat2 is NOT assigned

        response = self.client.post(
            url,
            payload,
            content_type="application/json"
        )

        # Should still return 200 and leave category_ids unchanged
        self.assertEqual(response.status_code, 200)
        data = response.json()

        expected_ids = [self.cat1.id]
        self.assertEqual(sorted(data["category_ids"]), sorted(expected_ids))

        thought.refresh_from_db()
        self.assertEqual(
            sorted(list(thought.categories.values_list("id", flat=True))),
            sorted(expected_ids)
        )