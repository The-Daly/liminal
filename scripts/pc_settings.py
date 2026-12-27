"""PC preferences and frame statistics, independent of Unreal and player progress."""
from decimal import Decimal, InvalidOperation
import json
from math import ceil, isfinite
from pathlib import Path
from tempfile import TemporaryDirectory


GRAPHICS = {
    "View distance": "sg.ViewDistanceQuality",
    "Anti-aliasing": "sg.AntiAliasingQuality",
    "Shadows": "sg.ShadowQuality",
    "Global illumination": "sg.GlobalIlluminationQuality",
    "Reflections": "sg.ReflectionQuality",
    "Post processing": "sg.PostProcessQuality",
    "Textures": "sg.TextureQuality",
    "Effects": "sg.EffectsQuality",
    "Foliage": "sg.FoliageQuality",
    "Shading": "sg.ShadingQuality",
    "Landscape": "sg.LandscapeQuality",
}
QUALITY = ("Low", "Medium", "High", "Epic")
INHERIT = "Session default"
SENSITIVITY = "Look sensitivity"
SAFE, FPS, MS = "Center HUD", "Show FPS", "Show frame time"
BENCH = "60 second benchmark"
ROWS = (SENSITIVITY, SAFE, FPS, MS, *GRAPHICS, BENCH)
MIN_LOOK, MAX_LOOK = Decimal("0.050"), Decimal("5.000")


def defaults():
    return {SENSITIVITY: "1.000", SAFE: False, FPS: False, MS: False,
            **dict.fromkeys(GRAPHICS, INHERIT)}


def validate(data):
    if not isinstance(data, dict) or data.keys() != defaults().keys():
        raise ValueError("Incomplete or unknown PC settings")
    out = dict(data)
    if not all(type(data[k]) is bool for k in (SAFE, FPS, MS)):
        raise ValueError("Expected true or false")
    if any(data[k] not in (INHERIT, *QUALITY) for k in GRAPHICS):
        raise ValueError("Unknown graphics quality")
    try:
        value = Decimal(str(data[SENSITIVITY]))
        if not value.is_finite() or not MIN_LOOK <= value <= MAX_LOOK or value != round(value, 3):
            raise ValueError("Sensitivity must be 0.050 to 5.000 in thousandths")
    except InvalidOperation as exc:
        raise ValueError("Invalid sensitivity") from exc
    out[SENSITIVITY] = format(value, ".3f")
    return out


def load(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return defaults()
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unknown PC settings version")
    return validate(data.get("preferences"))


def save(path, prefs):
    path = Path(path)
    data = {"version": 1, "preferences": validate(prefs)}
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        pending = Path(tmp) / path.name
        pending.write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
        pending.replace(path)


def adjust(prefs, key, direction, fine=False):
    if key == SENSITIVITY:
        step = Decimal(".001" if fine else ".010")
        value = Decimal(prefs[key]) + step*direction
        prefs[key] = format(max(MIN_LOOK, min(MAX_LOOK, value)), ".3f")
    elif key in GRAPHICS:
        levels = (INHERIT, *QUALITY)
        i = levels.index(prefs[key]) + direction
        prefs[key] = levels[max(0, min(len(levels)-1, i))]
    elif key in (SAFE, FPS, MS):
        prefs[key] = not prefs[key]


def safe_inset(width, height, scale):
    """Inset the outer HUD rails in logical units, leaving the aim axis alone."""
    if min(width, height, scale) <= 0:
        return 0.
    return max(0., min((width-1360*scale)/2, max(width*.035, (width-height*16/9)/2))) / scale


class Benchmark:
    def __init__(self):
        self.frames = []
        self.elapsed = 0.
        self.result = None

    def sample(self, dt):
        if self.result is not None or not isfinite(dt) or dt <= 0:
            return
        self.frames.append(dt)
        self.elapsed += dt
        if self.elapsed < 60. - 1e-9:
            return
        slowest = sorted(self.frames, reverse=True)
        n = len(slowest)

        def low(fraction):
            k = ceil(n*fraction)
            return k / sum(slowest[:k])

        self.result = {"frames": n, "seconds": self.elapsed, "average": n/self.elapsed,
                       "low_1": low(.01), "low_01": low(.001)}
        self.frames.clear()
