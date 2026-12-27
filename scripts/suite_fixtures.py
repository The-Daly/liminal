"""Quarters C interaction volumes in the same local metres as the Blender kits."""
from dataclasses import dataclass

import meg_plan as hq


@dataclass(frozen=True)
class Fixture:
    key: str
    prompt: str
    use: str
    center: tuple
    half: tuple
    action: str = "suite"

    @property
    def x(self):
        return self.center[0]

    @property
    def y(self):
        return self.center[1]


def target(key, label, use, x,y,z,w,d,h):
    return Fixture(key,label,use,(hq.X+x,y,z),(w/2,d/2,h/2))


# The worktop stops below the loose pieces. Never target the AABB of the
# combined kit: it includes the empty space between the desk and loft.
WORKSHOP = (
    target("desk","Workbench","refine",-3.935,8.44,.403,.87,2.56,.81),
    target("stool","Workshop stool","refine",-3.374,8.09,.24,.43,.43,.48),
    target("tools","Tool roll","refine",-3.877,7.582,.858,.47,.59,.10),
    target("tray","Parts tray","storage",-4.044,9.407,.85,.34,.42,.08),
    target("cup","Enamel mug","eat",-3.83,8.88,.88,.14,.17,.14),
    target("log","Shift log","read",-3.795,8.39,.84,.51,.43,.07),
    target("task","Desk lamp","Desk",-3.91,8.66,1.16,.36,.24,.56),
    target("bins","Supply bins","locker",-3.995,10.55,.38,.73,1.55,.76),
    target("shelf","Field collection","collection",-3.995,10.55,1.36,.73,1.55,1.2),
    target("valve","Heating return","valve",-4.052,8.28,2.12,.25,.32,.32),
    target("riser","Heating riser","valve",-4.052,7.61,3.14,.25,.32,.32),
    target("pipe","Service pipes","read",-4.26,9.55,2.23,.18,3.78,.36),
    target("bend","Twin risers","read",-4.26,7.50,3.26,.17,.40,1.81),
    target("cover","Service breaker","Desk",-4.32,7.97,2.97,.15,.24,.29),
)
LOFT = (
    target("night","Reading lamp","Bedside",-2.54,11.01,3.43,.34,.34,.62),
    target("journal","Pocket journal","read",-2.238,10.90,3.16,.22,.30,.09),
    target("cabinet","Bedside chest","locker",-2.41,10.98,2.845,.72,.62,.57),
    target("books","Bookshelf","collection",-1.43,11.24,3.04,1.,.34,.97),
    target("photos","Photographs","read",-3.38,11.40,4.15,1.45,.09,.64),
    target("left","Equipment locker","locker",-.07,10.76,3.50,.66,.80,1.91),
    target("right","Clothes locker","coat",-.07,9.89,3.50,.66,.80,1.91),
    target("flow","Hot water line","read",-4.26,9.55,4.27,.19,3.78,.40),
)
NOTES = {
    "log": "Night shift / 02:17. The pipes knocked twice. I knocked back. Three this time.",
    "pipe": "Return line C. Someone has scratched six dates into the brass. All Tuesdays.",
    "bend": "Two risers, six rooms. The pipes are warm even when the station is dark.",
    "journal": "The last entry: Leave the lamp on. It helps me find the right door.",
    "photos": "A town, a lake, an empty hallway. The same handwriting on all three: Home.",
    "flow": "The supply line disappears into the wall. There is no boiler on the plans.",
}
SWITCHES = ("Desk", "Bedside", "Lamp", "Fairy")


def fixtures(home):
    yield target("bed","Bunk","bedding",-3.56,9.96 if home.loft else 9.84,
                 .44+(hq.DECK if home.loft else 0.),1.30,2.52,.88)
    if home.loft:
        yield from WORKSHOP
        yield from LOFT
    if home.storage_tier:
        yield target("store","Personal storage","locker",-.12,9.65,.9,.76,1.67,1.8)
    if home.cooker_tier:
        yield target("stove","Cook station","cook",-1.56,10.94,.55,1.40,.85,1.10)
    if "print" in home.equipped:
        yield target("frame","Wall print","print",-3.21,11.39,1.54,1.51,.10,.96)
    if "lamp" in home.equipped:
        yield target("standard","Floor lamp","Lamp",-.12,7.85,.83,.47,.47,1.66)
    if "lights" in home.equipped:
        yield target("cord","String lights","Fairy",-2.06,11.38,4.88,4.,.15,.61)
