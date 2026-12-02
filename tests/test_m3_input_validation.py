import unittest
from unittest.mock import patch

from ai_service import analyze_incident, IncidentAnalysisError


class InputValidationTests(unittest.TestCase):
    def assert_invalid_without_gemini(self, **kwargs):
        with patch("ai_service._get_client") as get_client:
            with self.assertRaises(IncidentAnalysisError):
                analyze_incident(**kwargs)
            get_client.assert_not_called()

    def test_empty_description(self):
        self.assert_invalid_without_gemini(
            description="", location="El Warraq", people_affected=10
        )

    def test_missing_description(self):
        self.assert_invalid_without_gemini(
            description=None, location="El Warraq", people_affected=10
        )

    def test_whitespace_description(self):
        self.assert_invalid_without_gemini(
            description="   ", location="El Warraq", people_affected=10
        )

    def test_invalid_location_type(self):
        self.assert_invalid_without_gemini(
            description="Truck fire", location=12345, people_affected=10
        )

    def test_negative_people_count(self):
        self.assert_invalid_without_gemini(
            description="Truck fire", location="El Warraq", people_affected=-10
        )

    def test_boolean_people_count(self):
        self.assert_invalid_without_gemini(
            description="Truck fire", location="El Warraq", people_affected=True
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
