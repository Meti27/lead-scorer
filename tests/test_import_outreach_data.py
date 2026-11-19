import unittest

from src.import_outreach_data import convert_packets


class ConvertPacketsTests(unittest.TestCase):
    def test_removes_identifiers_and_keeps_course_relevant_features(self):
        packets = [
            {
                "source": {"type": "google_maps_scraper", "google_maps_url": "secret-url"},
                "business": {
                    "name": "Private Business",
                    "address": "Private Address",
                    "phone": "+123456789",
                    "city": "Munich",
                    "country": "DE",
                    "category": "Barber shop",
                    "niche": "barber shops",
                    "rating": 4.9,
                    "reviews_count": 120,
                },
                "raw_lead": {"website": "https://private.example"},
                "online_presence": {
                    "presence_type": "official_website_found_unknown_quality"
                },
                "scores": {
                    "business_strength_score": 95,
                    "digital_need_score": 55,
                    "opportunity_score": 77,
                    "final_priority_score": 75,
                    "priority": "medium",
                },
            }
        ]

        rows = convert_packets(packets)

        self.assertEqual(rows[0]["sample_id"], "O001")
        self.assertEqual(rows[0]["review_count"], 120)
        self.assertEqual(rows[0]["has_website"], 1)
        self.assertNotIn("name", rows[0])
        self.assertNotIn("address", rows[0])
        self.assertNotIn("phone", rows[0])
        self.assertNotIn("website", rows[0])
        self.assertNotIn("google_maps_url", rows[0])


if __name__ == "__main__":
    unittest.main()
