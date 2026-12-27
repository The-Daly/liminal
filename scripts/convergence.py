"""Local Level 0 dispatch. Immutable transitions can be saved with the locker."""
from dataclasses import dataclass, replace
from datetime import date, datetime, timezone

from convergence_sites import SITES


@dataclass(frozen=True)
class Order:
    title: str
    action: str
    tickets: int
    delta: int


ORDERS = {
    "meg": Order("Hold the Line", "Deploy", 180, 26),
    "bntg": Order("Establish Control", "Install", 220, 32),
    "clippers": Order("Broken Signal", "Destroy", 160, -33),
}


def utc_day():
    return datetime.now(timezone.utc).date()


@dataclass(frozen=True)
class Dispatch:
    team: str
    day: date
    stage: str = "assigned"

    @classmethod
    def load(cls, team, record, today=None):
        today = today or utc_day()
        if record is None:
            return cls(team, today)
        # Fail closed on corrupt or cross-profile claims instead of paying twice.
        if not isinstance(record, dict) or record.get("team") != team:
            raise ValueError("Invalid Convergence profile")
        valid = {"assigned", "return", "paid"}
        if team == "bntg":
            valid.add("calibrate")
        if record.get("stage") not in valid:
            raise ValueError("Invalid Convergence stage")
        return cls(team, date.fromisoformat(record["day"]), record["stage"]).refresh(today)

    def record(self):
        return {"team": self.team, "day": self.day.isoformat(), "stage": self.stage}

    def refresh(self, today):
        # Never reopen a paid assignment on a backwards clock change.
        return type(self)(self.team, today) if today > self.day else self

    @property
    def site(self):
        return SITES[self.day.toordinal() % len(SITES)]

    @property
    def order(self):
        return ORDERS[self.team]

    @property
    def reward(self):
        return self.order.tickets

    @property
    def action(self):
        return "Calibrate" if self.stage == "calibrate" else self.order.action

    @property
    def state(self):
        if self.team == "clippers":
            return "active" if self.stage == "assigned" else "broken"
        return "packed" if self.stage == "assigned" else "active"

    @property
    def stability(self):
        baseline = 60 if self.team == "clippers" else 46
        return baseline + (self.order.delta if self.stage in ("return", "paid") else 0)

    @property
    def instruction(self):
        if self.stage == "paid":
            return "Movie Tickets deposited in your personal locker."
        if self.stage == "return":
            return "Return to the field station threshold to extract."
        return f"{self.action} the spatial anchor at the marked site."

    def interact(self):
        if self.stage not in ("assigned", "calibrate"):
            return self
        install = self.team == "bntg" and self.stage == "assigned"
        return replace(self, stage="calibrate" if install else "return")

    def failed(self):
        return self if self.stage == "paid" else replace(self, stage="assigned")
