"""Validate the complete frozen sample batch."""


def validate(samples, bits, max_per_tick):
    if type(bits) is not int or not 1 <= bits <= 64:
        raise ValueError("bits must be an exact int from 1 to 64")
    if type(max_per_tick) is not int or max_per_tick < 0:
        raise ValueError("max_per_tick must be an exact nonnegative int")
    if type(samples) is not tuple:
        raise ValueError("samples must be an exact tuple")
    limit = 1 << bits
    last_tick = -1
    for sample in samples:
        if type(sample) is not tuple or len(sample) != 3:
            raise ValueError("sample must be an exact triple")
        tick, generation, reading = sample
        if type(tick) is not int or tick <= last_tick:
            raise ValueError("ticks must be exact nonnegative ints in increasing order")
        if type(generation) is not str or not generation:
            raise ValueError("generation must be an exact nonempty str")
        if type(reading) is not int or not 0 <= reading < limit:
            raise ValueError("reading out of range or type invalid")
        last_tick = tick
    return limit
