import json
from pathlib import Path
import unittest

from checker import check_answer


class CheckerTests(unittest.TestCase):
    def test_claims_and_evidence(self):
        self.assertEqual(
            check_answer(
                "The studio opens at nine. The studio has no parking.",
                "The studio opens at nine. The studio has parking. "
                "The studio opens at nine; the studio closes at five.",
            ),
            [
                {
                    "claim": "The studio opens at nine.",
                    "verdict": "supported",
                    "evidence": ["The studio opens at nine."],
                },
                {
                    "claim": "The studio has parking.",
                    "verdict": "not_supported",
                    "evidence": [],
                },
                {
                    "claim": "The studio opens at nine; the studio closes at five.",
                    "verdict": "partially_supported",
                    "evidence": ["The studio opens at nine."],
                },
            ],
        )

    def test_user_examples(self):
        path = Path(__file__).with_name("examples.json")
        cases = json.loads(path.read_text(encoding="utf-8"))
        for name, case in cases.items():
            with self.subTest(case=name):
                if not case["answer"].strip():
                    self.skipTest("Waiting for your example in examples.json")
                results = check_answer(case["reference"], case["answer"])
                self.assertEqual(
                    [result["verdict"] for result in results], case["expected"]
                )


if __name__ == "__main__":
    unittest.main()
