"""Local cosmetic choices, never authority for faction, hitboxes or reach."""
from dataclasses import dataclass, replace

EYES = {"Umber": (1.,.52,.21), "Hazel": (1.,.79,.32), "Moss": (.42,.84,.49),
        "Slate blue": (.37,.72,1.18), "Smoke": (.67,.74,.77)}
HAIR = {"Ebony": (.016,.011,.009), "Walnut": (.064,.032,.018),
        "Copper": (.145,.046,.019), "Flax": (.258,.162,.084), "Ash": (.155,.135,.123)}
STYLES = ("Crop", "Tied knot", "Side part")
MARKS = ("None", "Cheek strokes", "Brow bars")
OPTIONS = {"height": tuple(range(65,76)), "eyes": tuple(EYES), "style": STYLES,
           "hair": tuple(HAIR), "mark": MARKS}


@dataclass(frozen=True)
class Look:
    height: int = 70
    eyes: str = "Umber"
    style: str = "Crop"
    hair: str = "Walnut"
    mark: str = "None"

    @classmethod
    def load(cls, values):
        if not isinstance(values,dict):
            return cls()
        return cls(**{k: values[k] for k, options in OPTIONS.items()
                      if type(values.get(k)) is type(options[0]) and values[k] in options})

    @property
    def scale(self):
        return self.height * 2.54 / 177.8

    def changed(self, key, delta):
        options = OPTIONS[key]
        idx = options.index(getattr(self,key)) + delta
        if key == "height":
            idx = max(0,min(idx,len(options)-1))
        return replace(self, **{key: options[idx%len(options)]})

    def describe(self, key):
        if key == "height":
            return f"{self.height//12}'{self.height%12} in   /   {self.height*2.54:.1f} cm"
        return getattr(self,key)
