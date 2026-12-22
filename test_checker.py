import unittest

from checker import check
from examples import CASES, POLICY


class CheckerTests(unittest.TestCase):
    def test_examples(self):
        for name, answer, expected in CASES:
            with self.subTest(name=name):
                results = check(POLICY, answer)
                self.assertEqual([r["verdict"] for r in results], expected)
                for result in results:
                    if result["verdict"] == "unsupported":
                        self.assertIsNone(result["evidence"])
                    else:
                        self.assertIn(result["evidence"], POLICY)

    def test_mixed_claims_keep_order_and_source(self):
        results = check(POLICY, "Standard delivery is free and pickup is free.")
        self.assertEqual([r["claim"] for r in results],
                         ["Standard delivery is free", "pickup is free"])
        self.assertEqual(results[0]["evidence"], "Standard delivery is free of charge")
        self.assertIsNone(results[1]["evidence"])

    def test_negation_and_case(self):
        results = check(POLICY, "Gift cards aren't refundable. Standard delivery IS NOT free.")
        self.assertEqual([r["verdict"] for r in results], ["supported", "contradicted"])

    def test_numbers(self):
        for answer, verdict in [
            ("Delivery takes 4 working days.", "contradicted"),
            ("Express delivery costs $8.50.", "contradicted"),
            ("Express delivery costs $8.00.", "supported"),
            ("Express delivery costs €8.", "unsupported"),
            ("Delivery takes 3 days.", "unsupported"),
        ]:
            with self.subTest(answer=answer):
                self.assertEqual(check(POLICY, answer)[0]["verdict"], verdict)

    def test_shared_condition(self):
        policy = "If you subscribe, shipping is free and pickup is free."
        self.assertEqual(check(policy, "Pickup is free.")[0]["verdict"], "unsupported")

    def test_empty_and_questions(self):
        self.assertEqual(check(POLICY, "  "), [])
        self.assertEqual(check(POLICY, "Is pickup free?"), [])
        self.assertEqual(check("", "Pickup is free.")[0]["verdict"], "unsupported")
