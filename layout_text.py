import random

import numpy as np


def layout_text(text, lib, t, seed=None):
    rng = random.Random(seed)
    scale = t["scale"]
    gap, space = t["gap"] * scale, t["space"] * scale
    max_w = t.get("max_width_mm")

    def advance(ch):
        return max(g["width"] for g in lib[ch]) * scale + gap if ch in lib else 0.0

    out, line = [], 0
    for paragraph in text.split("\n"):
        x = 0.0
        for word in paragraph.split(" "):
            word_w = sum(advance(ch) for ch in word)
            if max_w and x > 0 and x + word_w > max_w:
                line += 1
                x = 0.0
            for ch in word:
                if ch not in lib:
                    print(f"warning: no glyph for {ch!r}, skipping")
                    continue
                glyph = rng.choice(lib[ch])
                base = -line * t["line_height"] * scale + rng.uniform(-t["jitter"], t["jitter"])
                for stroke in glyph["strokes"]:
                    out.append(np.array(stroke) * scale + np.array([x, base]))
                x += glyph["width"] * scale + gap
            x += space
        line += 1

    if out:
        ymin = min(s[:, 1].min() for s in out)
        out = [s - np.array([0.0, ymin]) for s in out]
    return out
