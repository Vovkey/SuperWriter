import numpy as np


def travel_length(strokes):
    pos = np.array([0.0, 0.0])
    total = 0.0
    for s in strokes:
        total += np.linalg.norm(s[0] - pos)
        pos = s[-1]
    return total

def order_strokes(strokes):
    remaining = list(strokes)
    ordered = []
    pos = np.array([0.0, 0.0])

    while remaining:
        best_d = float("inf")
        best_i = 0
        best_rev = False
        for i, s in enumerate(remaining):
            d_start = np.linalg.norm(s[0] - pos)
            d_end = np.linalg.norm(s[-1] - pos)
            if d_start < best_d:
                best_d, best_i, best_rev = d_start, i, False
            if d_end < best_d:
                best_d, best_i, best_rev = d_end, i, True

        s = remaining.pop(best_i)
        if best_rev:
            s = s[::-1]

        ordered.append(s)
        pos = s[-1]

    return ordered
