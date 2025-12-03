from django.test import TestCase
from django.urls import reverse
from unittest.mock import patch

from thinkr.models import Thought, Category, User


class AICategorizationTests(TestCase):
    """
    Tests for STORY_003:
    Automatic AI-driven categorization during Thought creation.
    """

    def setUp(self):
        self.user = User.objects.create(email="ai_user@test.com")

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_ai_categories_are_applied_on_thought_creation(self, mock_ai):
        """
        When a Thought is created, the backend should call the AI,
        receive categories, create them if necessary, and attach them.
        """
        mock_ai.return_value = ["anxiety", "work"]

        payload = {
            "user_id": self.user.id,
            "content": "I feel overwhelmed at work.",
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        data = response.json()

        # Categories should have been created
        self.assertTrue(Category.objects.filter(name="anxiety").exists())
        self.assertTrue(Category.objects.filter(name="work").exists())

        thought = Thought.objects.get(id=data["id"])
        cat_ids = list(thought.categories.values_list("name", flat=True))

        self.assertCountEqual(cat_ids, ["anxiety", "work"])

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_ai_reuses_existing_categories(self, mock_ai):
        """
        If a category already exists, the backend should reuse it,
        not create duplicates.
        """
        existing = Category.objects.create(name="anxiety")
        mock_ai.return_value = ["anxiety"]

        payload = {
            "user_id": self.user.id,
            "content": "I'm anxious about tomorrow.",
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        # No duplicate should exist
        self.assertEqual(Category.objects.filter(name="anxiety").count(), 1)

        thought = Thought.objects.get(id=response.json()["id"])
        self.assertIn(existing, thought.categories.all())

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_union_of_client_category_ids_and_ai_categories(self, mock_ai):
        """
        Client-provided category_ids and AI-provided categories must both be applied.
        """
        work = Category.objects.create(name="work")
        mock_ai.return_value = ["motivation"]

        payload = {
            "user_id": self.user.id,
            "content": "Trying to stay focused on work.",
            "category_ids": [work.id],
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        thought = Thought.objects.get(id=response.json()["id"])
        names = list(thought.categories.values_list("name", flat=True))

        self.assertCountEqual(names, ["work", "motivation"])

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_ignores_empty_or_invalid_ai_categories(self, mock_ai):
        """
        AI returning empty, whitespace, or invalid items should be ignored.
        """
        mock_ai.return_value = ["", "   ", None]

        payload = {
            "user_id": self.user.id,
            "content": "Just thinking…",
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        thought = Thought.objects.get(id=response.json()["id"])
        self.assertEqual(thought.categories.count(), 0)

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_ai_failure_does_not_block_thought_creation(self, mock_ai):
        """
        If the AI call fails, the Thought is still created normally.
        """
        mock_ai.side_effect = Exception("API timeout")

        payload = {
            "user_id": self.user.id,
            "content": "Today was long.",
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        thought = Thought.objects.get(id=response.json()["id"])
        self.assertEqual(thought.categories.count(), 0)

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_normalization_of_ai_categories(self, mock_ai):
        """
        AI categories should be normalized: trimmed + lowercase.
        """
        mock_ai.return_value = [" Work ", "Self-Doubt"]

        payload = {
            "user_id": self.user.id,
            "content": "Having doubts about work.",
        }

        response = self.client.post(
            "/api/thoughts/",
            payload,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)

        thought = Thought.objects.get(id=response.json()["id"])
        names = list(thought.categories.values_list("name", flat=True))

        self.assertCountEqual(names, ["work", "self-doubt"])
