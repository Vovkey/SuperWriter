import cv2

from glyphs import normalize_glyph
from layout import BASELINE_FRAC, COLS, PAGES, cell_box
from page import find_page, flatten_page
from preprocess import make_ink_mask
from strokes import extract_strokes

USE_PRINTED_BASELINE = set("gjpqy,;()'-+=/&@%")

def ingest_page(photo, page_no, cfg):
    v, paper = cfg["vision"], cfg["paper"]
    ppm = v["px_per_mm"]
    inset = cfg["library"]["cell_inset_mm"]
    letters = PAGES[page_no -1]

    img = cv2.imread(photo)
    if img is None:
        raise FileNotFoundError(photo)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    corners = find_page(gray)
    blue = img[:, :, 0]
    flat = flatten_page(blue, corners,
        (paper["width_mm"], paper["height_mm"]), ppm)
    ink = make_ink_mask(flat, v["blur_sigma"], v["ink_threshold"], v["close_gaps"])
    cv2.imwrite("ink_page.png", ink)

    lib = {}
    for row, ch in enumerate(letters):
        variants = []
        for col in range(COLS):
            x0, y0, x1, y1 = cell_box(row, col, len(letters))
            cx0, cy0, cx1, cy1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset

            crop = ink[int(cy0 * ppm):int(cy1 * ppm), int(cx0 * ppm):int(cx1 * ppm)]
            strokes = extract_strokes(crop, v["spacing_px"], v["smoothing"],
                v["min_stroke_points"])

            if not strokes:
                print(f"  {ch!r} variant {col + 1}: empty, skipped")
                continue
            if ch in USE_PRINTED_BASELINE:
                baseline_px = (y0 + (y1 - y0) * BASELINE_FRAC - cy0) * ppm
            else:
                baseline_px = None
            variants.append(normalize_glyph(strokes, ppm, baseline_px))

        if variants:
             lib[ch] = variants
        print(f"{ch}: {len(variants)} variants")
    return lib
