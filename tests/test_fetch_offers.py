import os
import unittest
from unittest.mock import patch

import requests

from scripts import fetch_offers


class FetchOfferTests(unittest.TestCase):
    def test_missing_credentials_fail_before_network_request(self):
        with patch.dict(os.environ, {"FRANCETRAVAIL_CLIENT_ID": "", "FRANCETRAVAIL_CLIENT_SECRET": ""}):
            with patch.object(fetch_offers.requests, "request") as request:
                with self.assertRaisesRegex(RuntimeError, "Missing FRANCETRAVAIL_CLIENT_ID"):
                    fetch_offers.main()
                request.assert_not_called()

    def test_authentication_error_is_not_retried(self):
        response = requests.Response()
        response.status_code = 400
        response.url = fetch_offers.TOKEN_URL
        with patch.object(fetch_offers.requests, "request", return_value=response) as request:
            with self.assertRaisesRegex(RuntimeError, "authentication failed"):
                fetch_offers.request_with_retry("POST", fetch_offers.TOKEN_URL)
            request.assert_called_once()


if __name__ == "__main__":
    unittest.main()
