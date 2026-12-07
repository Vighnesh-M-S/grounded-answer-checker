"""A deterministic, literal checker for claims in a plain-text answer."""

import argparse
import json
from pathlib import Path
import re


def sentences(text: str) -> list[str]:
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
        if sentence.strip()
    ]


def normalize(text: str) -> str:
    return " ".join(text.rstrip(".!?").lower().split())


def check_answer(reference: str, answer: str) -> list[dict]:
    """Return each answer claim, its verdict, and the matching source sentences."""
    source = {}
    for sentence in sentences(reference):
        source.setdefault(normalize(sentence), sentence)

    results = []
    for claim in sentences(answer):
        key = normalize(claim)
        if key in source:
            verdict = "supported"
            evidence = [source[key]]
        else:
            # A whole matching component can support part of a compound claim.
            parts = re.split(r"\s+and\s+|\s*;\s*", key)
            evidence = list(dict.fromkeys(source[part] for part in parts if part in source))
            if not evidence:
                verdict = "not_supported"
            elif all(part in source for part in parts):
                verdict = "supported"
            else:
                verdict = "partially_supported"

        results.append({"claim": claim, "verdict": verdict, "evidence": evidence})

    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="UTF-8 reference text file")
    parser.add_argument("answer", type=Path, help="UTF-8 answer text file")
    args = parser.parse_args()
    try:
        reference = args.reference.read_text(encoding="utf-8")
        answer = args.answer.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    print(json.dumps(check_answer(reference, answer), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
