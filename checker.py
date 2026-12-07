"""A deterministic word-overlap checker for claims in a plain-text answer."""

import argparse
import json
from pathlib import Path
import re


SUPPORTED_THRESHOLD = 0.75
PARTIAL_THRESHOLD = 0.40
CONTRADICTION_THRESHOLD = 0.75
NUMBER_WEIGHT = 3

STOP_WORDS = frozenset("""
    a an and are as at be been being by can could for from get gets got had has
    have he her his i in is it its may me might my of on or our she should that
    the their them they this to us was we were will with would you your
""".split())
NEGATIONS = frozenset({"no", "not", "never", "without", "cannot", "cant"})
NUMBER = re.compile(r"[+-]?\d+(?:,\d{3})*(?:\.\d+)?%?")
TOKEN = re.compile(rf"{NUMBER.pattern}|[^\W\d_]+")


def sentences(text: str) -> list[str]:
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+|\n+", text.strip())
        if sentence.strip()
    ]


def important_tokens(text: str) -> set[str]:
    text = text.lower().replace("’", "'")
    text = re.sub(r"\bcan't\b", "cannot", text)
    text = re.sub(r"n't\b", " not", text)
    text = re.sub(r"'(?:ll|re|ve|d|m|s)\b", "", text)
    tokens = set()
    for token in TOKEN.findall(text):
        if token in STOP_WORDS:
            continue
        if token in NEGATIONS:
            token = "not"
        elif NUMBER.fullmatch(token):
            token = token.replace(",", "").removeprefix("+")
        elif len(token) > 3 and token.endswith("s") and not token.endswith(("ss", "us", "is")):
            token = token[:-1]
        # Keep at least four letters when stripping a regular verb ending.
        tokens.add(re.sub(r"^([^\W\d_]{4,})(?:ed|ing)$", r"\1", token))
    return tokens


def claim_verdict(tokens: set[str], numbers: set[str], source: set[str], score: float) -> str:
    source_numbers = {token for token in source if NUMBER.fullmatch(token)}
    negation_mismatch = ("not" in tokens) != ("not" in source)
    number_mismatch = bool(numbers - source_numbers) and bool(source_numbers - numbers)
    if negation_mismatch or number_mismatch:
        words = tokens - numbers - {"not"}
        source_words = source - source_numbers - {"not"}
        if words and len(words & source_words) / len(words) >= CONTRADICTION_THRESHOLD:
            return "contradicted"

    if score < PARTIAL_THRESHOLD or negation_mismatch:
        return "not_supported"
    if score >= SUPPORTED_THRESHOLD and numbers <= source_numbers:
        return "supported"
    return "partially_supported"


def check_answer(reference: str, answer: str) -> list[dict]:
    """Return a list of claim verdicts with overlap scores and evidence."""
    source = [(sentence, important_tokens(sentence)) for sentence in sentences(reference)]

    results = []
    for claim in sentences(answer):
        tokens = important_tokens(claim)
        numbers = {token for token in tokens if NUMBER.fullmatch(token)}
        total_weight = len(tokens - numbers) + NUMBER_WEIGHT * len(numbers)
        score = 0.0
        evidence = []
        best_tokens = set()
        for sentence, source_tokens in source:
            shared_weight = len((tokens - numbers) & source_tokens)
            shared_weight += NUMBER_WEIGHT * len(numbers & source_tokens)
            overlap = shared_weight / total_weight if total_weight else 0.0
            if overlap > score:
                score = overlap
                evidence = [sentence]
                best_tokens = source_tokens

        verdict = claim_verdict(tokens, numbers, best_tokens, score)
        results.append({
            "claim": claim,
            "verdict": verdict,
            "evidence": [] if verdict == "not_supported" else evidence,
            "score": round(score, 2),
        })

    return results


def missing_facts(answer: str, required: list[str]) -> list[str]:
    """Return required phrases absent from the answer, in input order."""
    answer_phrases = [
        " " + " ".join(TOKEN.findall(claim.casefold())) + " "
        for claim in sentences(answer)
    ]
    missing_required = []
    for fact in required:
        words = TOKEN.findall(fact.casefold())
        phrase = " " + " ".join(words) + " "
        if not words or not any(phrase in claim for claim in answer_phrases):
            missing_required.append(fact)

    return missing_required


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
