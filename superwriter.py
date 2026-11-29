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
    ax.set_aspect("equal")
    fig.savefig("gcode_preview.png", dpi=150)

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

    args = p.parse_args()
    args.fn(args, cfg)

if __name__ == "__main__":
    main()
