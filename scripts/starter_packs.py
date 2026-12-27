"""Issued gear is the carried container, not an item inside itself."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StarterPack:
    faction: str
    label: str
    role: str
    rows: int = 6
    comfort: int = 25
    limit: int = 40
    price: int = 0
    key: str = ""

    def speed_factor(self, kg: float) -> float:
        """Full walk/sprint below comfort, down to 60% at the hard limit."""
        fraction = (kg - self.comfort) / (self.limit - self.comfort)
        return 1.0 - .4 * min(1.0, max(0.0, fraction))


ISSUE = {
    "meg": StarterPack("M.E.G.", "Military rucksack", "Patrol"),
    "bntg": StarterPack("B.N.T.G.", "Standard backpack", "Worker"),
    "clippers": StarterPack("Clippers", "Small sack pack", "Scout"),
}

# Price, comfortable load, maximum kg. Faction models differ, capacity does not.
GRADES = ((20, 28, 45), (45, 31, 50), (80, 35, 55),
          (125, 40, 60), (190, 45, 70), (280, 50, 80))
_MODELS = {
    "meg": ("Relay Satchel", "Transect Rig", "Beacon Frame", "Surveyor Mk IV",
            "Outpost Hauler", "Atlas Expedition"),
    "bntg": ("Parcel Runner", "Ledger Roll", "Porter Frame", "Exchange Pannier",
             "Freight Harness", "Longshore Carrier"),
    "clippers": ("Patchwork Sling", "Cutaway Sack", "Latchkey Roll", "Threadbare Mule",
                 "Hideaway Harness", "Wayward House"),
}
CATALOG = {
    team: tuple(StarterPack(issue.faction, label, issue.role, issue.rows+tier, comfort,
                            limit, price, f"pack_{team}_{tier}")
                for tier, (label, (price, comfort, limit)) in
                enumerate(zip(_MODELS[team], GRADES, strict=True), 1))
    for team, issue in ISSUE.items()
}


def find_pack(team, key):
    return next((pack for pack in CATALOG[team] if pack.key == key), None)
