import random

import numpy as np


def layout_text(text, lib, t, seed=None):
    rng = random.Random(seed)
    out = []
    x = 0.0
    line = 0

    for ch in text:
        if ch == "\n":
            x = 0.0
            line += 1
            continue
        if ch == " ":
            x += t["space"]
            continue
        if ch not in lib:
            print(f"warning: no glyph for {ch!r}, skipping")
            continue

        glyph = rng.choice(lib[ch])
        baseline = -line * t["line_height"] * t["scale"] + rng.uniform(-t["jitter"], t["jitter"])
        for stroke in glyph["strokes"]:
            pts = np.array(stroke) * t["scale"] + np.array([x, baseline])
            out.append(pts)
        x += glyph["width"] * t["scale"] + t["gap"]

    if out:
        ymin = min(s[:, 1].min() for s in out)
        out = [s - np.array([0.0, ymin]) for s in out]
    return out
