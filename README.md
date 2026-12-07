# grounded-answer-checker
Deterministic checker that tells which claims in an AI answer a reference document supports.

## Run the checker

```sh
python3 checker.py reference.txt answer.txt
```

From Python, call `check_answer(reference, answer)` from `checker`. It returns
one result per sentence or line in the answer, in order, with the original
claim, its verdict, and the matching reference sentences.

| Verdict | Rule |
| --- | --- |
| `supported` | A reference sentence matches the claim, or reference sentences match all components joined by “and” or a semicolon. |
| `partially_supported` | Reference sentences match some components of a compound claim. |
| `not_supported` | No reference sentence matches the claim or any component. |

Matching ignores case, extra whitespace, and terminal punctuation. Reworded
claims and claims that require inference can be marked unsupported. Sentence
splitting is punctuation-based and can split text at abbreviations.

## Write and run your examples

Fill in the `reference` and `answer` strings in `examples.json`. Each case
starts with one expected verdict. If your answer has several claims, list the
expected verdicts in answer order. For a single partially supported claim, use
two clauses joined by a semicolon and include exactly one clause verbatim as a
sentence in the reference.

```sh
python3 -m unittest -v
```

The suite runs a built-in smoke test and checks each example once its answer
is filled in.
