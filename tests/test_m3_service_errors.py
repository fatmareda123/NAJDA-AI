import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import httpx2
from google.genai import errors

from ai_service import analyze_incident, IncidentAnalysisError


class ServiceErrorTests(unittest.TestCase):
    def run_with_fake_client(self, *, response_text=None, side_effect=None):
        fake_client = Mock()
        if side_effect is not None:
            fake_client.models.generate_content.side_effect = side_effect
        else:
            fake_client.models.generate_content.return_value = SimpleNamespace(
                text=response_text
            )

        with patch("ai_service._get_model_name", return_value="mock-model"), \
             patch("ai_service._get_client", return_value=fake_client):
            with self.assertRaises(IncidentAnalysisError) as context:
                analyze_incident(
                    description="Test emergency incident",
                    location="Test location",
                    people_affected=10,
                )
        return context.exception

    def test_api_error_is_wrapped(self):
        original = errors.APIError(
            503,
            {"error": {"message": "Simulated server unavailable", "status": "UNAVAILABLE"}},
        )
        wrapped = self.run_with_fake_client(side_effect=original)
        self.assertIs(wrapped.__cause__, original)
        self.assertIn("503", str(wrapped))

    def test_timeout_is_wrapped(self):
        original = httpx2.ReadTimeout(
            "Simulated read timeout",
            request=httpx2.Request("POST", "https://example.invalid"),
        )
        wrapped = self.run_with_fake_client(side_effect=original)
        self.assertIs(wrapped.__cause__, original)
        self.assertIn("timed out", str(wrapped).lower())

    def test_empty_response_is_rejected(self):
        wrapped = self.run_with_fake_client(response_text="")
        self.assertIn("empty response", str(wrapped).lower())

    def test_invalid_json_is_rejected(self):
        wrapped = self.run_with_fake_client(response_text="This is not JSON")
        self.assertIsNotNone(wrapped.__cause__)
        self.assertIn("schema", str(wrapped).lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
