import os
import unittest

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect


def _keys(result):
    if isinstance(result, dict):
        return set(result) | {key for value in result.values() for key in _keys(value)}
    if isinstance(result, list):
        return {key for value in result for key in _keys(value)}
    return set()


class ProspectDataBoundaryTests(unittest.TestCase):
    def setUp(self):
        data_service._PROFILES.clear()

    def test_prospect_tools_exclude_billing_identifiers(self):
        tools = (get_prospect, build_prospect_profile)
        for prospect_tool in tools:
            result = prospect_tool.invoke({"prospect_id": "LEAD-12853"})
            self.assertTrue(
                {"billing_qualification", "tax_id", "date_of_birth", "card_on_file"}
                .isdisjoint(_keys(result))
            )


if __name__ == "__main__":
    unittest.main()
