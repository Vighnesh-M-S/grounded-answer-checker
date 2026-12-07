# grounded-answer-checker
Deterministic checker that tells which claims in an AI answer a reference document supports.

## Run the checker

```sh
python3 checker.py examples/policy.txt examples/answer.txt
```

Pass any two UTF-8 text files to check a different policy and answer.
From Python, call `check_answer(reference, answer)` from `checker`. It returns
one result per sentence or line in the answer, in order, with the original
claim, verdict, overlap score, and closest reference sentence as a
single-item evidence list. With zero overlap, the evidence list is empty.
Ties use the first reference sentence.

The score is the fraction of distinct important claim words found in that
sentence, rounded to two decimal places after the verdict is calculated.
Matching ignores common words and case. It normalizes common negations and
strips simple plural endings and regular `-ed` and `-ing` endings.
Numeric tokens carry three times the weight of a word. Each sentence or line
stays intact, including text joined by “and” or a semicolon.

| Verdict | Rule |
| --- | --- |
| `contradicted` | The closest sentence covers at least 75% of the claim's important words, excluding numbers and negation, and the two differ in negation or each gives a number absent from the other. |
| `supported` | Score of 0.75 or higher, with all claim numbers present and matching negation. |
| `partially_supported` | Score of at least 0.40 with matching negation, when neither verdict above applies. |
| `not_supported` | Score below 0.40 or a negation mismatch without enough overlap for a contradiction. |

Change `SUPPORTED_THRESHOLD`, `PARTIAL_THRESHOLD`,
`CONTRADICTION_THRESHOLD`, and `NUMBER_WEIGHT` near
the top of `checker.py`. The score measures word overlap. It can miss
synonyms, and it does not determine which number goes with which unit or
condition or what a negation applies to.

## Write and run your examples

Each case in `examples.json` contains `reference` and `answer` strings and
lists the expected verdicts in answer order.

Pass a list of key phrases to check for omissions in Python:

```python
result = check_answer(reference, answer, required=["30 days", "14 days"])
print(result["missing_required"])
```

With `required`, the result contains `claims` and `missing_required`.
Each phrase is matched as consecutive tokens within an answer sentence,
ignoring case and punctuation between words. Leave out `required` to get
the claim list directly. Example cases can add `required` and
`expected_missing` to test omissions.

```sh
python3 -m unittest -v
```

The suite runs regression tests and checks every example. An empty answer
fails the example test.
