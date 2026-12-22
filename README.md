# Grounded or not?

An offline checker for short English support answers. Run the six examples with Python 3.9+ from this folder. No installation or API key is required.

```sh
python examples.py
```

## Check your own answer

Pass the policy first and the answer second. The CLI prints JSON.

```sh
python checker.py "Pickup is free of charge." "Pickup is free, but delivery is free."
```

| Claim | Verdict | Policy evidence |
| --- | --- | --- |
| Pickup is free | supported | Pickup is free of charge |
| delivery is free | unsupported | None |

In Python, import `check` from `checker` and call `check(reference, answer)` with two strings. Each result includes the claim, verdict, evidence and reason. An empty answer returns an empty list.

## How it decides

1. Split both texts at sentence boundaries, newlines and semicolons. Skip questions. Split some joined clauses when the second part looks like a new statement. Keep sentences with markers such as “if” intact so a condition stays attached.
2. Normalize case, spacing, common contractions, a few phrases and some decimal amounts. A full match earns **supported**. This prevents “Returns are free” from matching “Returns are free if the item is damaged.”
3. Look for a narrow **contradicted** case. The wording must otherwise match and either flip a negation or change an amount after “costs $” or a duration after “takes”.
4. Return **unsupported** for everything else. This means the checker found insufficient evidence. A true statement about the moon gets this verdict against a shipping policy.

## Tests

```sh
python -m unittest -v
```

The tests run the six cases in examples.py and check evidence, claim order, negation, amounts, shared conditions and empty inputs.

## Where it fails

“Pickup costs nothing” misses “Pickup is free.” A compound subject like “Shipping and pickup are free” can also confuse the splitter. Separate policy lines can lose context from headings. The checker assumes a consistent policy and does not assess omitted facts.

I would improve clause splitting first. I would add paired examples of compound subjects and independent clauses, then test that a new splitter preserves the scope of conditions before expanding paraphrase matching.
