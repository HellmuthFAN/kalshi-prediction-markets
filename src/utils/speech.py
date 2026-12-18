"""Estimate when a speech started from how its word markets traded."""

SETTLED = 0.99


def settled_at(seq):
    """First time the price reached SETTLED and stayed there, or None.

    seq is a time-sorted list of [unix time, price]. A market already settled at its first
    price gives None, because the moment it got there was not observed.
    """
    start, seen_below = None, False
    for ts, price in seq:
        if price < SETTLED:
            start, seen_below = None, True
        elif start is None and seen_below:
            start = ts
    return start


def speech_start(words):
    """Earliest time a winning word in the event settled, or None if none did."""
    times = [settled_at(w['seq']) for w in words if w['win'] == 1]
    return min((t for t in times if t is not None), default=None)
