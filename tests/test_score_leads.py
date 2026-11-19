import unittest

from src.score_leads import score_rows


class ScoreRowsTests(unittest.TestCase):
    def test_adds_explainable_baseline_scores_without_using_label(self):
        rows = [
            {
                "id": "B001",
                "city": "Tetovo",
                "category": "restaurant",
                "source": "maps_manual",
                "collected_on": "2026-10-28",
                "rating": "4.8",
                "review_count": "250",
                "has_hours": "1",
                "has_website": "0",
                "social_only": "1",
                "label": "0",
            }
        ]

        scored = score_rows(rows)

        self.assertEqual(scored[0]["id"], "B001")
        self.assertEqual(scored[0]["business_strength_score"], 100)
        self.assertEqual(scored[0]["digital_need_score"], 85)
        self.assertEqual(scored[0]["opportunity_score"], 93)
        self.assertEqual(scored[0]["priority"], "high")
        self.assertNotIn("label", scored[0])
        self.assertTrue(scored[0]["score_reasons"])


if __name__ == "__main__":
    unittest.main()
