import tempfile
import unittest
from pathlib import Path

import database


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = Path(self.temp_dir.name) / "test_najda.db"
        database.init_db()
        database.seed_resources()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self.temp_dir.cleanup()

    def test_seed_resources_no_duplicates_on_repeat(self):
        database.seed_resources()
        stats = database.get_dashboard_stats()
        self.assertEqual(stats["available_resources"], 5)

    def test_save_and_get_recent_incidents(self):
        analysis = {
            "incident_type": "Fire",
            "severity": "Critical",
            "risk_factors": ["Active fire"],
            "required_resource_types": ["Fire Truck", "Ambulance"],
        }
        inc_id = database.save_incident(
            "Fuel truck fire", "El Warraq", 10, analysis, False, None
        )
        self.assertIsInstance(inc_id, int)

        recent = database.get_recent_incidents(limit=10)
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0]["incident_type"], "Fire")
        self.assertFalse(recent[0]["is_possible_duplicate"])

    def test_find_available_resources_excludes_busy(self):
        warraq = database.find_available_resources("El Warraq", ["Fire Truck", "Ambulance"])
        self.assertEqual(len(warraq), 3)

        # Fire Truck F2 in Giza is seeded as 'Busy'
        giza = database.find_available_resources("Giza", ["Fire Truck"])
        self.assertEqual(giza, [])


if __name__ == "__main__":
    unittest.main()