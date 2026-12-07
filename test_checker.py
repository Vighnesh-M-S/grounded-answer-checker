import json
from pathlib import Path
import unittest

from checker import check_answer, missing_facts


class CheckerTests(unittest.TestCase):
    def test_claims_and_evidence(self):
        reference = (
            "Refunds are issued within 14 days. Returns and exchanges are free. "
            "The studio has no parking."
        )
        results = check_answer(
            reference,
            "You'll get your refund within 14 days. You'll get your refund within 30 days. "
            "Returns and exchanges are free. The studio has parking. "
            "Returns and exchanges are free; delivery costs extra. Pets are welcome. "
            "Free parking includes overnight access.",
        )
        self.assertEqual(
            results,
            [
                {
                    "claim": "You'll get your refund within 14 days.",
                    "verdict": "supported",
                    "evidence": ["Refunds are issued within 14 days."],
                    "score": 1.0,
                },
                {
                    "claim": "You'll get your refund within 30 days.",
                    "verdict": "contradicted",
                    "evidence": ["Refunds are issued within 14 days."],
                    "score": 0.5,
                },
                {
                    "claim": "Returns and exchanges are free.",
                    "verdict": "supported",
                    "evidence": ["Returns and exchanges are free."],
                    "score": 1.0,
                },
                {
                    "claim": "The studio has parking.",
                    "verdict": "contradicted",
                    "evidence": ["The studio has no parking."],
                    "score": 1.0,
                },
                {
                    "claim": "Returns and exchanges are free; delivery costs extra.",
                    "verdict": "partially_supported",
                    "evidence": ["Returns and exchanges are free."],
                    "score": 0.5,
                },
                {
                    "claim": "Pets are welcome.",
                    "verdict": "not_supported",
                    "evidence": [],
                    "score": 0.0,
                },
                {
                    "claim": "Free parking includes overnight access.",
                    "verdict": "not_supported",
                    "evidence": [],
                    "score": 0.2,
                },
            ],
        )

    def test_contradictions(self):
        cases = [
            ("Sale items can be returned.", "You can't return sale items.", 0.75),
            ("Refunds arrive within 14 days.", "Refunds arrive within 7 days.", 0.57),
            (
                "Refunds are issued to the original payment method within 14 days "
                "of us receiving the return.",
                "Refunds are issued within 7 days of us receiving the return.",
                0.67,
            ),
        ]
        for reference, answer, score in cases:
            with self.subTest(answer=answer):
                result, = check_answer(reference, answer)
                self.assertEqual(result["verdict"], "contradicted")
                self.assertEqual(result["evidence"], [reference])
                self.assertEqual(result["score"], score)

        result, = check_answer(
            "Refunds arrive within days.", "Refunds arrive within 7 days."
        )
        self.assertEqual(result["verdict"], "partially_supported")

    def test_equivalent_negation_and_return_forms(self):
        reference = "Sale items are final and cannot be returned."
        for answer in ("You can't return sale items.", "You can’t return sale items."):
            with self.subTest(answer=answer):
                result, = check_answer(reference, answer)
                self.assertEqual(result["verdict"], "supported")
                self.assertEqual(result["evidence"], [reference])
                self.assertEqual(result["score"], 1.0)

    def test_user_examples(self):
        path = Path(__file__).with_name("examples.json")
        cases = json.loads(path.read_text(encoding="utf-8"))
        for name, case in cases.items():
            with self.subTest(case=name):
                self.assertTrue(case["answer"].strip(), "Example answer is empty")
                results = check_answer(case["reference"], case["answer"])
                if "required" in case:
                    self.assertEqual(
                        missing_facts(case["answer"], case["required"]),
                        case["expected_missing"],
                    )
                self.assertEqual(
                    [result["verdict"] for result in results], case["expected"]
                )


if __name__ == "__main__":
    unittest.main()
