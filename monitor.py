"""Informational check of a synthetic meter capture."""
from meter import review_meter

SAMPLES = ((0, "A", 250), (1, "A", 4), (30, "A", 14))
EXPECTED = (("ok", 10), ("ambiguous", None))

if __name__ == "__main__":
    actual = review_meter(SAMPLES, bits=8, max_per_tick=10)
    print("Observed:", actual)
    print("Expected:", EXPECTED)
    print("MATCH" if actual == EXPECTED else "MISMATCH: preview reported a definite reading")
