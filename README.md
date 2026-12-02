# The Meter That Lost a Reading

An offline transfer report assigns a definite amount to each interval of a synthetic meter capture. The second amount isn't supported by the readings and the configured maximum rate. Repair the preview without changing the samples.

Edit only `review_meter` in `meter.py`. Preserve the validator, monitor and tests. Python 3.11+ standard library only.

```sh
python monitor.py
python -m unittest discover -v
```

The monitor is informational; the tests are the local acceptance gate. Open a PR against main with the before/after output and regression evidence.

## Exact contract

`review_meter(samples, *, bits, max_per_tick) -> tuple[tuple[str, int | None], ...]`

- `bits` is an exact built-in int from 1 to 64. `max_per_tick` is an exact nonnegative built-in int. The counter has modulus `2 ** bits`.
- `samples` is an exact built-in tuple of exact built-in triples `(tick, generation, reading)`. Ticks are exact nonnegative built-in ints in strictly increasing order throughout the batch, including across generation changes. Generation is a nonempty exact built-in str, compared literally and case-sensitively. It is an opaque label and may recur. Readings are exact built-in ints from 0 through modulus minus 1.
- Validate all arguments and samples before classification, including empty/single batches and late rows after a non-ok interval. No coercion, booleans or subclasses. Invalid input raises `ValueError`; text and precedence are unspecified.
- Return one exact two-tuple in input order per adjacent pair. If the generations differ, emit `("reset", None)` without estimating usage across the change.
- Otherwise feasible usage amounts are nonnegative integers no greater than `max_per_tick * (new_tick - old_tick)` that advance the previous reading to the new one, with the counter wrapping back to zero as necessary.
  - Exactly one feasible amount: `("ok", amount)`, including zero if uniquely justified.
  - No feasible amount: `("impossible", None)`.
  - More than one: `("ambiguous", None)`.
- Zero or one sample yields an empty tuple after validation. Preserve exact int deltas and exact string labels. Never pick an amount for a non-ok interval. An interval's label does not suppress later intervals.

Use exact integer arithmetic and a constant number of arithmetic operations per interval, rather than enumerating elapsed ticks or possible wraps. No mutation, wall clock, external services, cross-batch state, generation recovery or production telemetry handling is in scope.
