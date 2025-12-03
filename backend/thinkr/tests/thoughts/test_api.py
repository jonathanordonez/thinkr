

from django.test import TestCase, Client
from django.urls import reverse
from unittest.mock import patch
from thinkr.models import User, Thought

class ThoughtAPITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(email="api@test.com", password="pass123")
        self.list_url = "/api/thoughts/"
    
    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_create_thought_api(self, mock_ai):
        # Mock AI to return empty list
        mock_ai.return_value = []

        data = {
            "user_id": self.user.id,
            "content": "API thought content",
            "title": "API Test Title"
        }
        response = self.client.post(self.list_url, data, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["content"], "API thought content")

    @patch("thinkr.services.ai_categorizer.categorize_thought_content")
    def test_create_invalid_thought(self, mock_ai):
        # Mock AI to return empty list (though this test fails validation before AI is called)
        mock_ai.return_value = []

        data = {
            "user_id": self.user.id,
            "title": "Missing content"
        }
        response = self.client.post(self.list_url, data, content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_get_thoughts_for_user(self):
        Thought.objects.create(user=self.user, content="Thought A")
        Thought.objects.create(user=self.user, content="Thought B")

        response = self.client.get(self.list_url + f"?user_id={self.user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)

    def test_get_single_thought(self):
        thought = Thought.objects.create(user=self.user, content="Single thought")
        url = f"/api/thoughts/{thought.id}/"
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["content"], "Single thought")

    def test_delete_thought(self):
        thought = Thought.objects.create(user=self.user, content="Delete me")
        url = f"/api/thoughts/{thought.id}/"
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Thought.objects.filter(id=thought.id).exists())