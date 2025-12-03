"""
API Test Scaffold for new Thinkr modules.

Copy this file into:
    thinkr/tests/<module_name>/test_api.py

Then replace all placeholders:
    {{module}}         → name of the module (e.g., thoughts, audio)
    {{Model}}          → name of the model class
    {{endpoint}}       → API endpoint path, e.g. "/api/thoughts/"
    {{detail_endpoint}}→ "/api/thoughts/<id>/"

This file is intentionally generic and should be customized for each module.
"""

from django.test import TestCase, Client
from thinkr.models import User, {{Model}}

class {{Model}}APITests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            email="testuser@example.com",
            password="pass123"
        )
        self.list_url = "{{endpoint}}"

    def test_create_{{module}}(self):
        data = {
            "user_id": self.user.id,
            # Add payload fields here
        }
        response = self.client.post(self.list_url, data,
                                    content_type="application/json")
        self.assertEqual(response.status_code, 201)
        # Add additional assertions here

    def test_create_invalid_{{module}}(self):
        data = {
            "user_id": self.user.id,
            # Missing required fields
        }
        response = self.client.post(self.list_url, data,
                                    content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_list_{{module}}(self):
        # Pre-create multiple objects
        {{Model}}.objects.create(user=self.user)
        {{Model}}.objects.create(user=self.user)

        response = self.client.get(self.list_url + f"?user_id={self.user.id}")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_get_single_{{module}}(self):
        obj = {{Model}}.objects.create(user=self.user)
        url = "{{detail_endpoint}}".replace("<id>", str(obj.id))

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Add content assertions here

    def test_update_{{module}}(self):
        obj = {{Model}}.objects.create(user=self.user)
        url = "{{detail_endpoint}}".replace("<id>", str(obj.id))
        data = {
            # fields to update
        }

        response = self.client.put(url, data,
                                   content_type="application/json")
        self.assertEqual(response.status_code, 200)
        # Add additional assertions here

    def test_delete_{{module}}(self):
        obj = {{Model}}.objects.create(user=self.user)
        url = "{{detail_endpoint}}".replace("<id>", str(obj.id))

        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
