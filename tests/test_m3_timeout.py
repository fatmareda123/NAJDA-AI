import unittest

import httpx2
from google import genai
from google.genai import types


class TimeoutTests(unittest.TestCase):
    def test_read_timeout_retries_three_total_attempts(self):
        counter = {"count": 0}

        def handler(request):
            counter["count"] += 1
            raise httpx2.ReadTimeout("Simulated read timeout", request=request)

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
            with self.assertRaises(httpx2.TimeoutException):
                client.models.generate_content(
                    model="mock-model", contents="Timeout test"
                )
        finally:
            client.close()

        self.assertEqual(counter["count"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
