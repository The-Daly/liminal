"""Authored fitting-room identities. A role selects a mesh, never an issue kit."""
from dataclasses import dataclass

from operator_appearance import Look


@dataclass(frozen=True)
class Persona:
    key: str
    name: str
    role: str
    look: Look
    morphs: dict[str, float]
    tone: tuple[float, float, float]


def _face(jaw, cheek, chin, nose):
    return {"jaw_width": jaw, "cheek_width": cheek, "chin_length": chin, "nose_shape": nose}


# Keys are save IDs, independent of presentation order or display-name edits.
# Tone multiplies the role's own complexion texture rather than replacing it.
ROSTER = (
    Persona("calder", "Evan Calder", "Patrol",
            Look(72, "Smoke", "Crop", "Ash", "None"),
            _face(.82, .27, .47, .68), (1.02, .98, .95)),
    Persona("okoro", "Tobi Okoro", "Worker",
            Look(70, "Umber", "Tied knot", "Ebony", "Cheek strokes"),
            _face(.31, .81, .20, .44), (.94, .91, .90)),
    Persona("sorel", "Mae Sorel", "Scout",
            Look(67, "Hazel", "Side part", "Copper", "Brow bars"),
            _face(.12, .63, .73, .24), (1.05, 1.02, 1.01)),
    Persona("navarro", "Inez Navarro", "Scout",
            Look(69, "Umber", "Tied knot", "Ebony", "None"),
            _face(.59, .34, .17, .71), (.91, .86, .82)),
    Persona("dacre", "Silas Dacre", "Patrol",
            Look(74, "Moss", "Side part", "Walnut", "Brow bars"),
            _face(.21, .72, .83, .37), (.92, .90, .87)),
    Persona("baptiste", "Remy Baptiste", "Worker",
            Look(73, "Hazel", "Crop", "Walnut", "None"),
            _face(.87, .38, .55, .14), (1.11, 1.07, 1.03)),
    Persona("renshaw", "Owen Renshaw", "Patrol",
            Look(68, "Hazel", "Tied knot", "Copper", "Cheek strokes"),
            _face(.51, .48, .11, .83), (1.06, 1.02, .98)),
    Persona("kerrin", "Vera Kerrin", "Scout",
            Look(65, "Slate blue", "Crop", "Flax", "None"),
            _face(.29, .89, .37, .55), (1.08, 1.07, 1.06)),
    Persona("danso", "Kofi Danso", "Worker",
            Look(67, "Umber", "Side part", "Ebony", "Brow bars"),
            _face(.53, .18, .89, .69), (.86, .85, .87)),
    Persona("reedon", "Joel Reedon", "Worker",
            Look(75, "Smoke", "Crop", "Ash", "Cheek strokes"),
            _face(.68, .71, .32, .51), (1.03, 1.05, 1.07)),
    Persona("halvik", "Nils Halvik", "Patrol",
            Look(71, "Slate blue", "Side part", "Flax", "None"),
            _face(.64, .19, .72, .12), (1.08, 1.07, 1.04)),
    Persona("tanaka", "Emi Tanaka", "Scout",
            Look(68, "Umber", "Crop", "Ebony", "Cheek strokes"),
            _face(.43, .75, .08, .36), (.99, .97, .91)),
    Persona("marlet", "Lena Marlet", "Scout",
            Look(71, "Moss", "Tied knot", "Ash", "Brow bars"),
            _face(.74, .13, .61, .19), (.96, .97, .99)),
    Persona("adeleke", "Dele Adeleke", "Worker",
            Look(72, "Umber", "Tied knot", "Walnut", "None"),
            _face(.16, .52, .66, .88), (1.06, 1.00, .96)),
    Persona("torres", "Luis Torres", "Patrol",
            Look(69, "Umber", "Crop", "Ebony", "Cheek strokes"),
            _face(.91, .58, .23, .45), (.89, .84, .80)),
    Persona("varga", "Ansel Varga", "Patrol",
            Look(75, "Hazel", "Tied knot", "Walnut", "None"),
            _face(.35, .86, .46, .61), (1.00, .96, .91)),
    Persona("saye", "Ruth Saye", "Scout",
            Look(66, "Smoke", "Side part", "Walnut", "None"),
            _face(.22, .42, .85, .76), (1.03, 1.01, 1.04)),
    Persona("morrow", "Isaac Morrow", "Worker",
            Look(69, "Hazel", "Side part", "Walnut", "Cheek strokes"),
            _face(.77, .26, .13, .75), (1.08, 1.02, .99)),
    Persona("abebe", "Natnael Abebe", "Worker",
            Look(71, "Umber", "Crop", "Ebony", "None"),
            _face(.09, .67, .75, .32), (.92, .94, .93)),
    Persona("orlov", "Marek Orlov", "Patrol",
            Look(73, "Smoke", "Side part", "Ash", "Cheek strokes"),
            _face(.48, .09, .90, .78), (.97, .98, 1.00)),
    Persona("santos", "Clara Santos", "Scout",
            Look(70, "Hazel", "Crop", "Walnut", "Brow bars"),
            _face(.83, .59, .26, .48), (.94, .89, .84)),
    Persona("keel", "Nadia Keel", "Scout",
            Look(72, "Slate blue", "Tied knot", "Copper", "Cheek strokes"),
            _face(.38, .21, .52, .91), (1.07, 1.03, 1.00)),
    Persona("baines", "Theo Baines", "Patrol",
            Look(70, "Moss", "Crop", "Walnut", "Brow bars"),
            _face(.17, .46, .35, .21), (1.01, 1.00, .98)),
    Persona("mendy", "Idris Mendy", "Worker",
            Look(74, "Umber", "Side part", "Ash", "Brow bars"),
            _face(.61, .91, .45, .09), (.99, .96, .95)),
    Persona("darzi", "Rami Darzi", "Patrol",
            Look(67, "Umber", "Tied knot", "Ebony", "None"),
            _face(.78, .33, .68, .54), (.93, .87, .83)),
)

_BY_KEY = {person.key: person for person in ROSTER}


def by_key(key: object) -> Persona | None:
    """Unknown or malformed save keys do not opt a player into a preset."""
    return _BY_KEY.get(key) if isinstance(key, str) else None
