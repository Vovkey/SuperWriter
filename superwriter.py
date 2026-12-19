import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from cells import ingest_page
from config import load
from gcode import strokes_to_gcode
from glyphs import load_library, save_library
from layout_text import layout_text
from ordering import order_strokes, travel_length


def _library(cfg):
    path = cfg["library"]["path"]
    return load_library(path) if os.path.exists(path) else {}

def cmd_template(args, cfg):
    import make_template
    make_template.main()

def cmd_ingest(args, cfg):
    new = ingest_page(args.photo, args.page, cfg)
    lib = _library(cfg)
    lib.update(new)
    save_library(lib, cfg["library"]["path"])
    print(f"Library now has {len(lib)} characters")

def cmd_status(args, cfg):
    lib = _library(cfg)
    if not lib:
        print("Library is empty. Run: ingest <photo> <page>")
    for ch in sorted(lib):
        print(f"{ch}: {len(lib[ch])} variants")

def cmd_write(args, cfg):
    lib = _library(cfg)
    strokes = layout_text(args.text.replace("\\n", "\n"), lib, cfg["text"], args.seed)
    if not strokes:
        before = travel_length(strokes)
        strokes = order_strokes(strokes)
        print(f"Pen-up travel: {before:.0f} mm -> {travel_length(strokes):.0f} mm" )
        raise SystemExit("Nothing to draw. no known characters in the text")

    xs = [v for s in strokes for v in s[:, 0]]
    ys = [v for s in strokes for v in s[:, 1]]
    print(f"Drawing is {max(xs) - min(xs):.1f} x {max(ys) - min(ys):.1f} mm")

    gcode = strokes_to_gcode(strokes, cfg)
    with open(args.out, "w") as f:
        f.write(gcode)
    print(f"Wrote {args.out} ({len(gcode.splitlines())} lines)")

    d, pr = cfg["drawing"], cfg["printer"]
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.add_patch(Rectangle((0, 0), pr["bed_x"], pr["bed_y"], fill=False, color="0.6"))
    for s in strokes:
        ax.plot(s[:, 0] + d["origin_x"], s[:, 1] + d["origin_y"], "k-", lw=1)
    px, py = d["origin_x"], d["origin_y"]
    for s in strokes:
        sx, sy = s[0, 0] + d["origin_x"], s[0, 1] + d["origin_y"]
        ax.plot([px, sx], [py, sy], "r--", lw=0.5)
        px, py = s[-1, 0] + d["origin_x"], s[-1, 1] + d["origin_y"]

    ax.set_aspect("equal")
    fig.savefig("gcode_preview.png", dpi=150)

def cmd_calibrate(args, cfg):
    import copy

    import numpy as np

    n = args.size
    square = np.array([[0, 0], [n, 0], [n, n], [0, n], [0, 0]], dtype=float)

    air = copy.deepcopy(cfg)
    air["pen"]["z_down"] = air["pen"]["z_up"]
    with open("calibrate_air.gcode", "w") as f:
        f.write(strokes_to_gcode([square], air))

    with open("calibrate_square.gcode", "w") as f:
        f.write(strokes_to_gcode([square], cfg))

    print(f"Wrote calibrate_air.gcode and calibrate_square.gcode ({n} mm square)")

def cmd_check(args, cfg):
    import cv2

    from layout import COLS, PAGES, cell_box
    from page import find_page, flatten_page

    ppm, paper = cfg["vision"]["px_per_mm"], cfg["paper"]
    img = cv2.imread(args.photo)
    if img is None:
        raise SystemExit(f"Couldn't load {args.photo}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    flat = flatten_page(gray, find_page(gray),
                        (paper["width_mm"], paper["height_mm"]), ppm)
    vis = cv2.cvtColor(flat, cv2.COLOR_GRAY2BGR)
    letters = PAGES[args.page - 1]
    for row in range(len(letters)):
        for col in range(COLS):
            x0, y0, x1, y1 = cell_box(row, col, len(letters))
            cv2.rectangle(vis, (int(x0 * ppm), int(y0 * ppm)),
                          (int(x1 * ppm), int(y1 * ppm)), (0, 0, 255), 3)
    cv2.imwrite("grid_check.png", vis)
    print("Wrote grid_check.png")

def main():
    cfg = load()
    p = argparse.ArgumentParser(prog="superwriter")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("template").set_defaults(fn=cmd_template)

    s = sub.add_parser("ingest")
    s.add_argument("photo")
    s.add_argument("page", type=int)
    s.set_defaults(fn=cmd_ingest)

    sub.add_parser("status").set_defaults(fn=cmd_status)

    s = sub.add_parser("write")
    s.add_argument("text")
    s.add_argument("--out", default="out.gcode")
    s.add_argument("--seed", type=int, default=None)
    s.set_defaults(fn=cmd_write)

    s = sub.add_parser("check")
    s.add_argument("photo")
    s.add_argument("page", type=int)
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("calibrate")
    s.add_argument("--size", type=float, default=40)
    s.set_defaults(fn=cmd_calibrate)

    args = p.parse_args()
    args.fn(args, cfg)

if __name__ == "__main__":
    main()
