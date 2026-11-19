import unittest

from src.outreach_scoring import (
    calculate_business_strength,
    calculate_digital_need,
    calculate_opportunity,
)


class BusinessStrengthTests(unittest.TestCase):
    def test_scores_strong_privacy_safe_business_features(self):
        score, reasons = calculate_business_strength(
            {
                "rating": "4.8",
                "review_count": "250",
                "category": "restaurant",
                "city": "Tetovo",
                "has_hours": "1",
                "source": "maps_manual",
                "collected_on": "2026-10-28",
            }
        )

        self.assertEqual(score, 100)
        self.assertIn("excellent rating (4.8)", reasons)
        self.assertIn("strong local review count (250)", reasons)
        self.assertIn("strong category fit for website services", reasons)

    def test_opportunity_combines_business_strength_and_digital_need(self):
        result = calculate_opportunity(business_strength=80, digital_need=90)

        self.assertEqual(result["opportunity_score"], 84)
        self.assertEqual(result["priority"], "high")

    def test_digital_need_rewards_missing_owned_website(self):
        score, reasons = calculate_digital_need(
            {"has_website": "0", "social_only": "1"}
        )

        self.assertEqual(score, 85)
        self.assertIn("social presence but no owned website", reasons)

    def test_digital_need_flags_weak_existing_website(self):
        score, reasons = calculate_digital_need(
            {
                "has_website": "1",
                "https": "0",
                "mobile_friendly": "0",
                "pagespeed_mobile": "35",
                "has_menu_or_booking": "0",
            }
        )

        self.assertEqual(score, 75)
        self.assertEqual(len(reasons), 4)


if __name__ == "__main__":
    unittest.main()
