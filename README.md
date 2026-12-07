# Grounded Answer Checker

Check an AI answer against a policy document. The demo uses the refund and returns example.

```sh
python3 checker.py examples/policy.txt examples/answer.txt
```

Run the tests with `python3 -m unittest`.

## How it works

The checker compares each answer sentence with the closest policy sentence by important-word overlap. Numbers count more than words. From Python, `check_answer(reference, answer)` returns a list of claim verdicts, and `missing_facts(answer, required)` lists key phrases the answer omits.

| Verdict | Meaning |
| --- | --- |
| `supported` | Strong overlap, with the claim's numbers and negation accounted for. |
| `partially_supported` | Some of the claim matches the policy. |
| `contradicted` | A close match gives a conflicting number or reverses a negation. |
| `not_supported` | Too little matching support. Evidence is empty. |

## Where it gets it wrong

- Synonyms like “money back” and “refund,” or related forms like “delivered” and “delivery,” can score as different words.
- The thresholds are hand-picked. Small wording changes can flip borderline verdicts.
- A claim may need two policy sentences together. The checker scores one at a time.
- Missing facts uses exact phrase matching apart from case and punctuation. “Two weeks” won't match “14 days.”

## What I'd change

Normalize common policy synonyms and equivalent durations, check whether two policy sentences jointly support a claim, and tune the thresholds against more labeled examples.

## How I used Codex
