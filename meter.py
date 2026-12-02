"""Classify observable differences in a frozen counter sample batch."""
from contract import validate


def review_meter(samples, *, bits, max_per_tick):
    modulus = validate(samples, bits, max_per_tick)
    results = []
    for i in range(1, len(samples)):
        t0, g0, r0 = samples[i - 1]
        t1, g1, r1 = samples[i]
        if g0 != g1:
            results.append(("reset", None))
            continue
        minimum = (r1 - r0) % modulus
        bound = (t1 - t0) * max_per_tick
        if minimum > bound:
            results.append(("impossible", None))
        else:
            results.append(("ok", minimum))
    return tuple(results)
