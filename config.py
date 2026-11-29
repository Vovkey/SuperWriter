import functools
import shutil
import sys
import tomllib
from pathlib import Path


def app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent

def _bundled(name):
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) /name


@functools.cache
def load(path=None):
    path = Path(path) if path else app_dir() / "config.toml"
    if not path.exists():
        default = _bundled("config.toml")
        if not default.exists():
            raise SystemExit(f"No config found ad {path}")
        shutil.copy(default, path)
        print(f"Created {path}. Set your printer in [printer] before plotting")
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    validate(cfg)
    return cfg

def validate(cfg):
    pen, pr, d = cfg["pen"], cfg["printer"], cfg["drawing"]

    if pen["z_down"] > pen["z_up"]:
        raise ValueError("z_down must not be above z_up")
    if pen["z_down"] == pen["z_up"]:
        print("NOTE: z_down == z_up, so the pen never touches the paper (air run),")

    for key in ("feed_draw", "feed_travel", "feed_z"):
        if pen[key] <= 0:
            raise ValueError(f"pen.{key} must be positive")

    if not (0 <= d["origin_x"] <= pr["bed_x"] and 0 <= d["origin_y"] <= pr["bed_y"]):
        raise ValueError("drawing origin is outside the bed")
    if not (0 <= pr["park_x"] <= pr["bed_x"] and 0 <= pr["park_y"] <= pr["bed_y"]):
        raise ValueError("park position is outside the bed")


def require_printer(cfg):
    if cfg["printer"]["name"].strip().lower() in ("", "unset", "unknown"):
        raise SystemExit(
            "Set the printer name and bed size in config.toml first."
        )

def library_path(cfg):
    return str(app_dir() / cfg["library"]["path"])
