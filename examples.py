"""Original examples, shared by the demo and the tests."""
from checker import check

POLICY = """Standard delivery is free of charge.
Express delivery costs $8.
Delivery takes 3 business days.
Gift cards are not refundable.
Returns are free if the item is damaged."""

CASES = [
    ("Supported", "Standard delivery is free. Delivery takes 3 working days.",
     ["supported", "supported"]),
    ("Invented benefit", "Customers can request free gift wrapping.", ["unsupported"]),
    ("Mixed", "Standard delivery is free, but Saturday delivery is available.",
     ["supported", "unsupported"]),
    ("Contradiction", "Express delivery costs $5. Gift cards are refundable.",
     ["contradicted", "contradicted"]),
    ("Off topic", "The moon orbits Earth.", ["unsupported"]),
    ("Missing condition", "Returns are free.", ["unsupported"]),
]

if __name__ == "__main__":
    print("POLICY", POLICY, sep="\n")
    for name, answer, _ in CASES:
        print(f"\n{name} — {answer}")
        for result in check(POLICY, answer):
            print(f"  {result['verdict']:13} {result['claim']}")
            if result["evidence"]:
                print(f"                Policy: {result['evidence']}")
