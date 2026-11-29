import numpy as np

from config import load
from glyphs import normalize_glyph, save_library
from pipeline import run

cfg = load()
ppm = cfg["vision"]["px_per_mm"]
strokes = run("test.jpeg", debug=True)

splits = [197, 270, 340]
names = ["T", "e", "s", "t"]

print("stroke positions (avg x, avg y, points):")
for s in sorted(strokes, key=lambda s: s[:, 0].mean()):
    print("  ", round(s[:, 0].mean()), round(s[:, 1].mean()), len(s))

strokes = [s for s in strokes if s[:, 1].mean() < 600]

groups = [[] for _ in names]
for s in strokes:
    idx = int(np.searchsorted(splits, s[:, 0].mean()))
    groups[idx].append(s)

lib = {}
for name, group in zip(names, groups):
    if not group:
        raise ValueError(f"No strokes found for {name!r} - check your splits")
    lib[name] = [normalize_glyph(group, ppm)]

save_library(lib)
print(lib["T"][0].keys())
print({k: (len(v[0]["strokes"]), v[0]["width"]) for k, v in lib.items()})
