import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import load
from glyphs import load_library
from layout_text import layout_text

cfg = load()
lib = load_library()
strokes = layout_text("Test set\nTess sets", lib, cfg["text"], seed=1)

for s in strokes:
    plt.plot(s[:, 0], s[:, 1], "k-", lw=1)
plt.gca().set_aspect("equal")
plt.savefig("layout_check.png", dpi=200)
print(len(strokes), "strokes")
