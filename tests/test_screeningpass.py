import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from scripts import fetch_screeningpass, match_offers


class ScreeningpassTests(unittest.TestCase):
    def test_collect_fetches_details_and_keeps_offers_private(self):
        job_id = "8aa37a57-840c-41cd-ab34-32c851092140"
        search = Mock()
        search.json.return_value = {"jobs": [{"id": job_id, "title": "Stage", "company": "Exemple", "url": "https://example.org/offer"}]}
        detail = Mock()
        detail.json.return_value = {"id": job_id, "description": "Python et SQL"}
        with patch.object(fetch_screeningpass.requests, "get", side_effect=[search, detail]) as get:
            data = fetch_screeningpass.collect("python", "Paris", 1)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[0].kwargs["params"]["countries"], "FR")
        self.assertEqual(get.call_args_list[0].kwargs["params"]["contract_type"], "internship")
        self.assertEqual(data["offers"][0]["description"], "Python et SQL")
        self.assertEqual(data["offers"][0]["company"], "Exemple")
        self.assertFalse(data["offers"][0]["publishable"])

    def test_local_dashboard_does_not_replace_public_france_travail_data(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source, local, public = root / "structured.json", root / "local.json", root / "public.json"
            source.write_text(json.dumps({"offers": [{"id": "sp_1", "source": "screeningpass", "publishable": False,
                                                     "required_skills": ["Python"]}]}), encoding="utf-8")
            public.write_text("existing public data", encoding="utf-8")
            with patch.multiple(match_offers, SOURCE=source, LOCAL=local, PUBLIC=public,
                                LOCAL_DASHBOARD=root / "dashboard"), patch.object(match_offers, "load_profile", return_value={}):
                match_offers.main()
            data = json.loads((root / "dashboard/data/matches.json").read_text(encoding="utf-8"))
            self.assertEqual(data["offers"][0]["source"], "screeningpass")
            self.assertTrue(data["profile_empty"])
            self.assertEqual(public.read_text(encoding="utf-8"), "existing public data")


if __name__ == "__main__":
    unittest.main()
