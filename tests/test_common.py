import unittest
from src.common import parse_lead


class ParseLeadTests(unittest.TestCase):
    def test_valid_lead(self):
        result = parse_lead({
            "firstName": "Sri",
            "lastName": "Example",
            "company": "Example Co",
            "email": "sri@example.com"
        })
        self.assertEqual(result["LastName"], "Example")
        self.assertEqual(result["Company"], "Example Co")

    def test_missing_required_fields(self):
        with self.assertRaises(ValueError):
            parse_lead({"firstName": "Sri"})

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            parse_lead({
                "lastName": "Example",
                "company": "Example Co",
                "email": "not-an-email"
            })


if __name__ == "__main__":
    unittest.main()
