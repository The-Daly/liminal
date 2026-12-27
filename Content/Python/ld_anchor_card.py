"""The Convergence: optional Level 0 dispatch. The session owns M and daily state."""
from textwrap import fill

import unreal as u


_DESKS = {
    "meg": ("M.E.G.", "Survey note: the street ends in Records.\nThe kerb continues under the carpet."),
    "bntg": ("B.N.T.G.", "A loading bay opened in Payroll.\nRain got through. The truck didn't."),
    "clippers": ("CLIPPERS", "We chalked a line across the pavement.\nIt came out on the break room ceiling."),
}
_STAGES = {
    "assigned": "ASSIGNED",
    "calibrate": "CALIBRATE",
    "return": "RETURN",
    "paid": "PAID",
}


class AnchorCard:
    """A non-interactive field slip. Reuse one instance for all three factions."""

    def __init__(self, hud):
        self.hud = hud
        self._last = None
        self._lines = []
        amber, paper, faded = (1., .64, .18), (.96, .94, .83), (.68, .75, .69)
        ink, cloth, seam = (.009, .014, .013), (.025, .04, .035), (.058, .063, .045)

        def line(x, y, w, h, size, color, base=ink):
            # Offsets are Slate units from the top-right, not physical pixels.
            index = hud.line(hud.pc, x-508, y+32, w, h, size, color, (1, 0))
            panel, _ = hud.widgets[index]
            panel.set_padding(u.Margin(left=14, right=10))
            panel.set_brush_color(u.LinearColor(*base, .93))
            hud.set(index, "")
            self._lines.append(index)
            return index

        self.banner = line(0, 0, 274, 34, 13, amber, cloth)
        self.desk = line(274, 0, 114, 34, 12, paper, cloth)
        self.key = line(388, 0, 88, 34, 12, faded, cloth)
        self.title = line(0, 36, 476, 39, 18, paper)
        self.site = line(0, 75, 348, 32, 14, amber)
        self.stage = line(348, 75, 128, 32, 12, ink, amber)
        self.order = line(0, 107, 476, 54, 15, paper)
        self.route = line(0, 161, 476, 52, 13, faded, cloth)
        self.note = line(0, 213, 476, 54, 13, faded)
        self.payment = line(0, 269, 176, 34, 12, amber, seam)
        self.stability = line(176, 269, 136, 34, 12, paper, seam)
        self.reset = line(312, 269, 164, 34, 12, faded, seam)

    def draw(self, team, title, site, order, reward, stability, route, stage):
        state = team, title, site, order, reward, stability, route, stage
        if self._last == state:
            return
        desk, note = _DESKS[team]
        stamp = _STAGES[stage]
        show = self.hud.set
        show(self.banner, "00   /   THE CONVERGENCE")
        show(self.desk, desk)
        show(self.key, "[M] Hide")
        show(self.title, title)
        show(self.site, site)
        show(self.stage, stamp)
        show(self.order, fill(order, 38) or " ")
        show(self.route, fill("On foot: " + route, 45) if route else " ")
        show(self.note, note)
        show(self.payment, f"{reward} Movie Tickets")
        show(self.stability, f"Stability  {stability}")
        show(self.reset, "Reset 00:00 UTC")
        self._last = state

    def hide(self):
        if self._last is not None:
            for index in self._lines:
                self.hud.set(index, "")
            self._last = None
