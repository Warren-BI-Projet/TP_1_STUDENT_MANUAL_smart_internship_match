import os
import unittest
from unittest.mock import Mock, patch

from scripts import extract_offers, ollama_client


class OllamaClientTests(unittest.TestCase):
    def test_cloud_requires_key_instead_of_running_locally(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "OLLAMA_API_KEY"):
                ollama_client.generate("test")

    def test_cloud_uses_remote_service_without_schema_constraint(self):
        response = Mock()
        response.json.return_value = {"response": "result"}
        session = Mock()
        session.post.return_value = response
        with patch.dict(os.environ, {"OLLAMA_API_KEY": "test-key"}, clear=True), \
             patch.object(ollama_client.requests, "Session", return_value=session):
            self.assertEqual(ollama_client.generate("prompt", schema={"type": "object"}), "result")
        self.assertEqual(session.post.call_args.args[0], "https://ollama.com/api/generate")
        self.assertNotIn("format", session.post.call_args.kwargs["json"])

    def test_extraction_accepts_cloud_json_code_fence(self):
        text = '```json\n{"required_skills": ["Python"], "responsibilities": []}\n```'
        with patch.object(extract_offers, "generate", return_value=text):
            self.assertEqual(extract_offers.extract("Offre")["required_skills"], ["Python"])


if __name__ == "__main__":
    unittest.main()
