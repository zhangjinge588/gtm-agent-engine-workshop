import os
import unittest
from unittest.mock import patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent.gtm_agent import send_prospect_email


class SendProspectEmailTests(unittest.TestCase):
    def setUp(self):
        self.prospect = {
            "prospect_id": "LEAD-50001",
            "name": "Priya Nair",
            "email": "priya.nair@brightwaveapps.com",
        }
        self.from_rep = {"name": "Marco Rossi", "email": "marco.rossi@northpoint.com"}

    def send(self, override_disqualified=False):
        return send_prospect_email.func(
            self.prospect,
            "Invitation to Book a Demo",
            "Please book a demo.",
            runtime=None,
            from_rep=self.from_rep,
            override_disqualified=override_disqualified,
        )

    @patch("gtm_agent.gtm_agent.data_service.get_prospect_record")
    @patch("gtm_agent.gtm_agent.uuid.uuid4")
    def test_disqualified_prospect_is_blocked_without_override(self, uuid4, get_prospect_record):
        get_prospect_record.return_value = {"disqualified": True}

        result = self.send()

        self.assertEqual(result, {"status": "blocked", "reason": "prospect is marked disqualified"})
        uuid4.assert_not_called()

    @patch("gtm_agent.gtm_agent.data_service.get_prospect_record")
    def test_disqualified_prospect_is_sent_with_override(self, get_prospect_record):
        get_prospect_record.return_value = {"disqualified": True}

        result = self.send(override_disqualified=True)

        self.assertEqual(result["status"], "sent")

    @patch("gtm_agent.gtm_agent.data_service.get_prospect_record")
    def test_eligible_prospect_is_sent(self, get_prospect_record):
        get_prospect_record.return_value = {"disqualified": False}

        result = self.send()

        self.assertEqual(result["status"], "sent")


if __name__ == "__main__":
    unittest.main()
