import json

import numpy as np
from numpy.ma.core import fabs
from skimage.filters.edges import farid_edge


def normalize_glyph(strokes_px, px_per_mm, baseline_px=None):

    pts = np.vstack(strokes_px)
    x_min = pts[:, 0].min()
    if baseline_px is None:
        baseline_px = pts[:, 1].max()

    out = []
    for s in strokes_px:
        x = (s[:, 0] - x_min) / px_per_mm
        y = (baseline_px - s[:, 1]) / px_per_mm
        out.append(np.column_stack([x, y]).round(3).tolist())

    width = (pts[:, 0].max() - x_min) / px_per_mm
    return {"strokes": out, "width": round(float(width), 3)}

def save_library(lib, path="glyphs.json"):
    with open(path, "w") as f:
        json.dump(lib, f)


def load_library(path="glyphs.json"):
    with open(path) as f:
        return json.load(f)
