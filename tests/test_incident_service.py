import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
import incident_service
from incident_service import AIAnalysisError

VALID_AI_RESPONSE = {
    "incident_type": "Fire",
    "severity": "Critical",
    "risk_factors": ["Active fire involving a fuel truck"],
    "required_resource_types": ["Fire Truck", "Ambulance", "Hospital"],
    "missing_information": ["Is fuel leaking?"],
    "response_plan": ["Flag need for firefighting support."],
    "public_safety_advice": ["Stay away from the fire."],
}


class TestIncidentService(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test_najda.db"
        database.init_db()
        database.seed_resources()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    @patch("incident_service.analyze_incident", return_value=VALID_AI_RESPONSE)
    def test_normal_fire_incident_and_stats(self, _mock_ai):
        result = incident_service.process_incident("Fuel truck fire", "El Warraq", 10)
        self.assertEqual(result["incident_type"], "Fire")
        self.assertFalse(result["is_possible_duplicate"])
        self.assertEqual(len(result["matched_resources"]), 4)

        stats = database.get_dashboard_stats()
        self.assertEqual(stats["total_incidents"], 1)
        self.assertEqual(stats["critical_incidents"], 1)
        self.assertEqual(stats["available_resources"], 5)

    @patch("incident_service.analyze_incident", return_value=VALID_AI_RESPONSE)
    def test_missing_people_affected_none(self, _mock_ai):
        result = incident_service.process_incident("Fuel truck fire", "El Warraq", None)
        self.assertIn("Is fuel leaking?", result["missing_information"])

    @patch("incident_service.analyze_incident", return_value=VALID_AI_RESPONSE)
    def test_duplicate_incident_detection(self, _mock_ai):
        first = incident_service.process_incident("Truck fire", "El Warraq", 10)
        second = incident_service.process_incident("Same fire again", "El Warraq", 5)
        self.assertTrue(second["is_possible_duplicate"])
        self.assertEqual(second["matched_incident_id"], first["incident_id"])

    @patch("incident_service.analyze_incident", return_value=VALID_AI_RESPONSE)
    def test_no_available_resources_in_giza(self, _mock_ai):
        result = incident_service.process_incident("Fire in Giza", "Giza", 2)
        self.assertEqual(result["matched_resources"], [])

    def test_invalid_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            incident_service.process_incident("   ", "El Warraq", 5)
        with self.assertRaises(ValueError):
            incident_service.process_incident("Fire", "El Warraq", -1)
        with self.assertRaises(ValueError):
            incident_service.process_incident("Fire", "El Warraq", True)

    @patch("incident_service.analyze_incident", side_effect=RuntimeError("API down"))
    def test_gemini_failure_raises_ai_error(self, _mock_ai):
        with self.assertRaises(AIAnalysisError):
            incident_service.process_incident("Fire", "El Warraq", 2)

    @patch("incident_service.analyze_incident", return_value=VALID_AI_RESPONSE)
    @patch("incident_service.save_incident", side_effect=OSError("DB locked"))
    def test_database_failure_propagates(self, _mock_save, _mock_ai):
        with self.assertRaises(OSError):
            incident_service.process_incident("Fire", "El Warraq", 2)


if __name__ == "__main__":
    unittest.main()