"""Issued gear is the carried container, not an item inside itself."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StarterPack:
    faction: str
    label: str
    role: str


ISSUE = {
    "meg": StarterPack("M.E.G.", "Military rucksack", "Patrol"),
    "bntg": StarterPack("B.N.T.G.", "Standard backpack", "Worker"),
    "clippers": StarterPack("Clippers", "Small sack pack", "Scout"),
}
