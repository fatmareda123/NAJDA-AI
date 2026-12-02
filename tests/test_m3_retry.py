import unittest

import httpx2
from google import genai
from google.genai import errors, types


class RetryTests(unittest.TestCase):
    def run_mock_status(self, status_code):
        counter = {"count": 0}

        def handler(request):
            counter["count"] += 1
            return httpx2.Response(
                status_code,
                json={"error": {"code": status_code, "message": "simulated"}},
                request=request,
            )

        client = genai.Client(
            api_key="MOCK_TEST_KEY",
            http_options=types.HttpOptions(
                timeout=5000,
                retry_options=types.HttpRetryOptions(
                    attempts=3,
                    initial_delay=0.01,
                    max_delay=0.01,
                    jitter=0,
                    http_status_codes=[408, 429, 500, 502, 503, 504],
                ),
                client_args={"transport": httpx2.MockTransport(handler)},
            ),
        )

        try:
            with self.assertRaises(errors.APIError):
                client.models.generate_content(
                    model="mock-model", contents="Retry test"
                )
        finally:
            client.close()

        return counter["count"]

    def test_503_retries_three_total_attempts(self):
        self.assertEqual(self.run_mock_status(503), 3)

    def test_429_retries_three_total_attempts(self):
        self.assertEqual(self.run_mock_status(429), 3)

    def test_400_does_not_retry(self):
        self.assertEqual(self.run_mock_status(400), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
