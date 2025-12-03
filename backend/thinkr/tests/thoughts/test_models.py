

from django.test import TestCase, Client
from django.urls import reverse
from thinkr.models import User, Thought

class ThoughtModelTests(TestCase):
    def test_create_thought(self):
        user = User.objects.create_user(email="user@test.com", password="pass123")
        thought = Thought.objects.create(
            user=user,
            content="This is a test thought.",
            title="Test Title",
        )
        self.assertIsNotNone(thought.id)
        self.assertEqual(thought.content, "This is a test thought.")
        self.assertEqual(thought.user, user)

    def test_optional_fields_can_be_blank(self):
        user = User.objects.create_user(email="user2@test.com", password="pass123")
        thought = Thought.objects.create(user=user, content="Only content")
        self.assertIsNone(thought.title)
        self.assertIsNone(thought.category)

