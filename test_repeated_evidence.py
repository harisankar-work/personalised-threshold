import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import repeated_evidence as evidence


class RepeatedEvidenceTest(unittest.TestCase):
    def setUp(self):
        storage = TemporaryDirectory()
        self.addCleanup(storage.cleanup)
        path = Path(storage.name) / "artifact.json"
        rating = {"mean": 4, "interval": [3,5], "family_means": [3,5]}
        risk = {"count": 0, "share": 0, "interval": [0,.025], "family_shares": [0,0]}
        row = {"n": 148, "families": 5, "intrusion": rating, "discomfort": rating,
               "relevance": rating, "high_intrusion": risk, "high_discomfort": risk}
        artifact = {"status": "user_reported_provenance", "levels": [row]*5, "relevance_model": {
            "features": list(evidence.FEATURES), "intercept": 4,
            "ranges": {key: [2,7] for key in evidence.FEATURES},
            "coefficients": [.1,.2,.3,.4,.5,.1,.2,.25,.3],
        }}
        path.write_text(json.dumps(artifact), encoding="utf-8")
        self.enterContext(patch.object(evidence, "ARTIFACT", path))
        self.payload = {
            "comparable": True, "headroom": 5, "costs": [8,8,2,3,8],
            "permissions": {"purchase": "yes"},
            "limits": {"intrusion": 5, "discomfort": 5, "relevance": 3,
                       "high_intrusion": .05, "high_discomfort": .05},
            "profile": dict.fromkeys(evidence.FEATURES, 4),
        }

    def test_limits_permissions_and_budget_select_later_condition(self):
        result = evidence.evaluate(self.payload)
        self.assertEqual(result["exploratory_option"], "L3")
        self.assertFalse(result["levels"][2]["permission_eligible"])
        self.assertFalse(result["levels"][1]["budget_feasible"])
        self.assertEqual(result["real_threshold_status"], "insufficient_evidence")
        self.payload["headroom"] = 2
        self.assertIsNone(evidence.evaluate(self.payload)["exploratory_option"])

    def test_actual_ridge_mapping_and_missing_or_unsupported_fallback(self):
        rows = evidence.evaluate(self.payload)["levels"]
        self.assertAlmostEqual(rows[3]["exploratory_relevance"], 4.3)
        self.payload["profile"]["product_interest"] = 6
        self.assertAlmostEqual(evidence.evaluate(self.payload)["levels"][3]["exploratory_relevance"], 4.8)
        for invalid in (None, 1, 3.5, "5", True):
            with self.subTest(invalid=invalid):
                self.payload["profile"]["product_interest"] = invalid
                row = evidence.evaluate(self.payload)["levels"][3]
                self.assertIsNone(row["exploratory_relevance"])
                self.assertEqual(row["relevance"]["mean"], 4)

    def test_zero_observed_events_do_not_clear_zero_risk_limit(self):
        self.payload["limits"]["high_intrusion"] = 0
        result = evidence.evaluate(self.payload)
        self.assertIsNone(result["exploratory_option"])
        self.assertTrue(any("high-intrusion" in reason for reason in result["levels"][3]["reasons"]))

    def test_incomplete_or_incomparable_scenario_abstains(self):
        self.payload["comparable"] = False
        result = evidence.evaluate(self.payload)
        self.assertIsNone(result["exploratory_option"])
        self.assertIsNone(result["levels"][3]["exploratory_relevance"])
        self.payload["comparable"] = True
        self.payload["limits"].pop("relevance")
        self.assertIsNone(evidence.evaluate(self.payload)["exploratory_option"])

    def test_reported_provenance_is_exposed(self):
        self.assertEqual(evidence.evaluate(self.payload)["status"], "user_reported_provenance")
