import unittest

from src.prepare_maps_data import prepare_rows


class PrepareMapsDataTests(unittest.TestCase):
    def test_separates_public_features_from_private_identity_map(self):
        items = [
            {
                "title": "Private Cafe",
                "categories": ["Coffee shop"],
                "city": "Tetovo",
                "countryCode": "MK",
                "totalScore": 4.7,
                "reviewsCount": 88,
                "website": "",
                "openingHours": ["Monday: 08:00-20:00"],
                "url": "https://maps.example/private",
            }
        ]

        public_rows, private_rows = prepare_rows(items, start_id=1, collected_on="2026-11-19")

        self.assertEqual(public_rows[0]["id"], "B001")
        self.assertEqual(public_rows[0]["category"], "cafe")
        self.assertEqual(public_rows[0]["has_website"], "0")
        self.assertNotIn("name", public_rows[0])
        self.assertNotIn("maps_link", public_rows[0])
        self.assertEqual(private_rows[0]["name"], "Private Cafe")
        self.assertEqual(private_rows[0]["maps_link"], "https://maps.example/private")


if __name__ == "__main__":
    unittest.main()
