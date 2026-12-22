"""A conservative, offline checker for short English policy statements."""

import argparse
import json
import re


# Only split a conjunction if the next clause appears to have its own subject.
JOIN = re.compile(
    r",?\s+(?:and|but|yet)\s+"
    r"(?=(?:[\w'-]+\s+){1,5}(?:is|are|can|must|will|may|costs?|takes?|requires?)\b)",
    re.I,
)
QUANTITY = re.compile(r"(?:(?<=costs [$£€])|(?<=takes ))\d+(?:\.\d+)?(?![\w.,-])")
CONDITION = re.compile(r"\b(if|unless|when|provided|except|only|until)\b", re.I)


def claims(text):
    for sentence in re.split(r"[;\n]+|(?<=[.!?])\s+", text):
        sentence = sentence.strip(" \t•")
        if sentence.endswith("?"):
            continue
        sentence = sentence.rstrip(".!")
        if not sentence:
            continue
        # Keep shared conditions attached to the entire statement.
        if CONDITION.search(sentence):
            yield sentence
        else:
            yield from JOIN.split(sentence)


def normalize(text):
    text = text.casefold().replace("’", "'")
    for short, full in {"can't": "can not", "cannot": "can not",
                        "isn't": "is not", "aren't": "are not",
                        "won't": "will not"}.items():
        text = re.sub(r"\b" + short + r"\b", full, text)
    text = re.sub(r"\bfree of charge\b", "free", text)
    text = re.sub(r"\bbusiness days?\b", "working days", text)
    text = " ".join(text.split())
    return QUANTITY.sub(trim_decimal, text)


def trim_decimal(match):
    value = match.group()
    return value.rstrip("0").rstrip(".") if "." in value else value


def conflict(left, right):
    """Detect one changed detail in otherwise identical statements."""
    for positive, negative in ((left, right), (right, left)):
        if negative.count(" not ") == 1 and negative.replace(" not ", " ") == positive:
            return "opposite negation"

    # A different exact price or duration is stronger evidence than a
    # different upper bound, which may still be consistent with the policy.
    a, b = QUANTITY.search(left), QUANTITY.search(right)
    if (a and b and a.group() != b.group()
            and QUANTITY.sub("#", left, count=1) == QUANTITY.sub("#", right, count=1)):
        return "different price or duration"
    return None


def judge(claim, facts):
    key = normalize(claim)
    if key in facts:
        return dict(claim=claim, verdict="supported", evidence=facts[key],
                    reason="normalized match")

    for fact, source in facts.items():
        reason = conflict(key, fact)
        if reason:
            return dict(claim=claim, verdict="contradicted", evidence=source, reason=reason)

    return dict(claim=claim, verdict="unsupported", evidence=None,
                reason="no matching policy statement")


def check(reference, answer):
    """Return one JSON-compatible verdict per detected claim, in answer order."""
    facts = {normalize(line): line for line in claims(reference)}
    return [judge(claim, facts) for claim in claims(answer)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="policy text")
    parser.add_argument("answer", help="answer to check")
    args = parser.parse_args()
    print(json.dumps(check(args.reference, args.answer), indent=2, ensure_ascii=False))
