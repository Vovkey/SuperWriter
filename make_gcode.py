import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from config import load
from gcode import strokes_to_gcode
from glyphs import load_library
from layout_text import layout_text


def main(text, out="out.gcode", seed=None):
    cfg = load()
    lib = load_library()

    strokes = layout_text(text, lib, cfg["text"], seed)
    if not strokes:
        raise SystemExit("Nothing to draw. No known characters in the text")

    xs = [p for s in strokes for p in s[:, 0]]
    ys = [p for s in strokes for p in s[:, 1]]
    print(f"Drawing is {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} mm")

    gcode = strokes_to_gcode(strokes, cfg)
    with open(out, "w") as f:
        f.write(gcode)
    print(f"Wrote {out} ({gcode.count(chr(10))} lines)")

    d, pr = cfg["drawing"], cfg["printer"]
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.add_patch(Rectangle((0, 0), pr["bed_x"], pr["bed_y"], fill=False, color="0.6"))
    for s in strokes:
        ax.plot(s[:, 0] + d["origin_x"], s[:, 1] + d["origin_y"], "k-", lw=1)
    ax.set_aspect("equal")
    fig.savefig("gcode_preview.png", dpi=150)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Test set", seed=1)
