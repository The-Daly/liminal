"""Local field settings. No Unreal imports or changes to expedition saves."""
from dataclasses import asdict, dataclass, replace
import json
from math import atan, degrees, radians, tan
from pathlib import Path
from tempfile import TemporaryDirectory


@dataclass(frozen=True)
class Settings:
    fov: int = 59
    health: str = "Always"
    palette: str = "Field"
    highlight: bool = True
    postfx: bool = True
    saturation: int = 100
    brightness: int = 100
    grade: str = "Neutral"
    vision: str = "Off"
    volume: int = 100

    def step(self, key, direction):
        choices = OPTIONS[key]
        index = choices.index(getattr(self, key)) + direction
        if isinstance(choices, range):
            index = max(0, min(len(choices)-1, index))
        return replace(self, **{key: choices[index % len(choices)]})


OPTIONS = {
    "fov": range(50, 76),
    "health": ("Always", "Auto", "Hidden"),
    "palette": ("Field", "Paper", "Ice", "Amber"),
    "highlight": (False, True),
    "postfx": (False, True),
    "saturation": range(0, 151, 5),
    "brightness": range(70, 131, 5),
    "grade": ("Neutral", "Warm", "Cool", "Monochrome"),
    "vision": ("Off", "Deuteranope", "Protanope", "Tritanope"),
    "volume": range(0, 101, 5),
}


def load(path):
    defaults = Settings()
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defaults
    if not isinstance(data, dict):
        return defaults
    valid = {key: data[key] for key, choices in OPTIONS.items()
             if type(data.get(key)) is type(getattr(defaults, key)) and data[key] in choices}
    return replace(defaults, **valid)


def save(path, settings):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as temp:
        staged = Path(temp) / path.name
        staged.write_text(json.dumps(asdict(settings), indent=2) + "\n", encoding="utf-8")
        staged.replace(path)


def horizontal_fov(vertical, aspect, aim=0., zoom=1.):
    """Blend sight magnification in tangent space, retaining the chosen vertical FOV."""
    scale = 1. - (1. - .85/max(1., zoom)) * max(0., min(1., aim))
    return degrees(2 * atan(tan(radians(vertical)/2) * aspect * scale))


def health_text(mode, text, hp, maximum):
    if mode == "Hidden" or (mode == "Auto" and all(hp[k] >= v for k,v in maximum.items())):
        return ""
    return text


def color_grade(settings):
    """Relative to the map's authored grade. Off bypasses only the user's grade."""
    if not settings.postfx:
        return 1., (1., 1., 1.)
    rgb = {"Warm": (1.06, 1., .87), "Cool": (.87, .98, 1.08)}.get(settings.grade, (1.,)*3)
    sat = 0. if settings.grade == "Monochrome" else settings.saturation/100
    return sat, tuple(v*settings.brightness/100 for v in rgb)
