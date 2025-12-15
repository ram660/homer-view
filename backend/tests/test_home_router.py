import asyncio
import os
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Minimal env required by `backend/config.py`.
os.environ.setdefault("GCP_PROJECT_ID", "test-project")
os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")

from services.home_router import HomeRouter, RouteDecision


class TestHomeRouter(unittest.TestCase):
    def test_parse_decision_plain_json(self):
        router = HomeRouter(gemini_client=Mock())
        decision = router._parse_decision(
            '{"domain":"electrical","task_type":"diagnosis_troubleshooting","safety_risk":"high","wants_image_generation":false,"needs_clarification":true,"clarifying_questions":["Is the breaker tripping?"],"thinking_budget":1024,"should_use_grounding":true}'
        )
        self.assertIsInstance(decision, RouteDecision)
        self.assertEqual(decision.domain, "electrical")
        self.assertEqual(decision.task_type, "diagnosis_troubleshooting")
        self.assertEqual(decision.safety_risk, "high")
        self.assertTrue(decision.needs_clarification)
        self.assertEqual(decision.clarifying_questions, ["Is the breaker tripping?"])
        self.assertEqual(decision.thinking_budget, 1024)
        self.assertTrue(decision.should_use_grounding)

    def test_parse_decision_markdown_wrapped(self):
        router = HomeRouter(gemini_client=Mock())
        decision = router._parse_decision(
            """```json
            {"domain":"plumbing","task_type":"how_to_diy","safety_risk":"medium","wants_image_generation":false,"needs_clarification":false,"clarifying_questions":[],"thinking_budget":512,"should_use_grounding":false}
            ```"""
        )
        self.assertEqual(decision.domain, "plumbing")
        self.assertEqual(decision.task_type, "how_to_diy")
        self.assertEqual(decision.thinking_budget, 512)

    def test_route_falls_back_on_error(self):
        client = Mock()
        client.models.generate_content.side_effect = RuntimeError("boom")
        router = HomeRouter(gemini_client=client)

        decision = asyncio.run(router.route(message="hello", has_images=False))
        self.assertEqual(decision.domain, "general")
        self.assertEqual(decision.task_type, "general_qa")


if __name__ == "__main__":
    unittest.main()
