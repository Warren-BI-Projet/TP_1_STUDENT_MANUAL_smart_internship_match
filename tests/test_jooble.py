import unittest
from unittest.mock import Mock, patch

import requests
from scripts import fetch_jooble


class JoobleTests(unittest.TestCase):
    def test_selects_stages_cleans_snippets_and_uses_french_endpoint(self):
        response = Mock(ok=True)
        response.json.return_value = {"jobs": [
            {"id": 12, "title": "Stage Python", "company": "Société", "location": "Paris",
             "snippet": "<b>Python</b> &amp; SQL", "link": "https://fr.jooble.org/job/12"},
            {"id": 13, "title": "Alternance développeur", "type": "Apprentissage", "snippet": "stage"},
            {"id": 14, "title": "Développeur CDI", "type": "CDI", "snippet": "stage"},
        ]}
        with patch.object(fetch_jooble.requests, "post", return_value=response) as post:
            result = fetch_jooble.collect("secret-key", "stage Python", "Paris", 5)
        self.assertEqual(post.call_args.args[0], "https://fr.jooble.org/api/secret-key")
        self.assertEqual(post.call_args.kwargs["json"]["location"], "Paris")
        self.assertEqual(len(result["offers"]), 1)
        self.assertEqual(result["offers"][0]["description"], "Python & SQL")
        self.assertTrue(result["offers"][0]["description_is_excerpt"])
        self.assertNotIn("secret-key", str(result))

    def test_network_errors_do_not_reveal_api_key(self):
        with patch.object(fetch_jooble.requests, "post", side_effect=requests.ConnectionError("https://fr.jooble.org/api/secret-key")):
            with self.assertRaises(RuntimeError) as error:
                fetch_jooble.collect("secret-key")
        self.assertNotIn("secret-key", str(error.exception))

    def test_never_returns_api_key_in_offer_link(self):
        response = Mock(ok=True)
        response.json.return_value = {"jobs": [{"id": 1, "title": "Stage Python", "link": "https://fr.jooble.org/api/secret-key"}]}
        with patch.object(fetch_jooble.requests, "post", return_value=response):
            self.assertEqual(fetch_jooble.collect("secret-key")["offers"][0]["url"], "")


if __name__ == "__main__":
    unittest.main()
