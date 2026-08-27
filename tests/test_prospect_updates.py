import json
import os
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service
from gtm_agent import gtm_agent


class ProspectUpdateTests(unittest.TestCase):
    prospect_id = "LEAD-71001"

    def setUp(self):
        self.original_tech_stack = list(
            data_service.PROSPECTS[self.prospect_id]["tech_stack"]
        )
        data_service._PROFILES.pop(self.prospect_id, None)

    def tearDown(self):
        data_service.PROSPECTS[self.prospect_id]["tech_stack"] = self.original_tech_stack
        data_service._PROFILES.pop(self.prospect_id, None)

    def test_update_persists_to_fetch_tech_stack(self):
        result = data_service.update_prospect_info(self.prospect_id, "Kafka")

        self.assertTrue(result["updated"])
        self.assertIn("Kafka", data_service.fetch_tech_stack(self.prospect_id))
        self.assertEqual(result["tech_stack"], data_service.fetch_tech_stack(self.prospect_id))

    def test_update_then_score_uses_added_technology(self):
        profile = gtm_agent.build_prospect_profile.invoke({"prospect_id": self.prospect_id})
        data_service.update_prospect_info(self.prospect_id, "Kafka")
        offering = data_service.get_offering("OFFER-10005")
        scoring_result = gtm_agent.ProspectScore(
            score=100,
            justification="All required technologies are present.",
            rubric_breakdown={
                "revenue_fit": 100,
                "tech_stack_match": 100,
                "segment_fit": 100,
            },
        )

        scoring_llm = Mock()
        scoring_llm.invoke.return_value = scoring_result
        with patch.object(gtm_agent, "_scoring_llm", scoring_llm):
            gtm_agent.score_prospect.invoke(
                {"prospect_profile": profile["prospect_profile"], "offering": offering}
            )

        scoring_input = scoring_llm.invoke.call_args.args[0][1]["content"]
        prospect_input = json.loads(scoring_input.split("\n\nProspect profile:\n", 1)[1])
        self.assertIn("Kafka", prospect_input["tech_stack"])


if __name__ == "__main__":
    unittest.main()
