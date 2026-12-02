import unittest

from pydantic import ValidationError

from ai_service import IncidentAnalysis


class StrictSchemaTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "incident_type": "Fire",
            "severity": "Critical",
            "risk_factors": [],
            "required_resource_types": [],
            "missing_information": [],
            "response_plan": [],
            "public_safety_advice": [],
        }

    def test_extra_field_is_rejected(self):
        payload = self.valid_payload()
        payload["debug_info"] = "unexpected"
        with self.assertRaises(ValidationError):
            IncidentAnalysis.model_validate(payload)

    def test_schema_disallows_additional_properties(self):
        schema = IncidentAnalysis.model_json_schema()
        self.assertIs(schema.get("additionalProperties"), False)

    def test_all_seven_fields_are_required(self):
        expected = {
            "incident_type",
            "severity",
            "risk_factors",
            "required_resource_types",
            "missing_information",
            "response_plan",
            "public_safety_advice",
        }
        schema = IncidentAnalysis.model_json_schema()
        self.assertEqual(set(schema["required"]), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
