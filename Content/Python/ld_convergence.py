"""PIE presentation and proximity checks for the optional Level 0 dispatch.

The run owns persistence. This adapter has no authority over travel, the
Level 1 gate or the maze graph. All coordinates below are in metres.
"""
from math import dist

import unreal as u
import meg_plan

from convergence_sites import RETURN, route_hint
from ld_anchor_card import AnchorCard
from ld_anchor_mesh import AnchorMesh
from ld_anchor_signal import AnchorSignal

USE_RADIUS = 2.25
RETURN_RADIUS = 2.4


class AnchorView:
    def __init__(self, session):
        self.card = AnchorCard(session.hud)
        self.open = False
        self.next_check = 0.
        self.at_station = False
        self.site = None
        self.focus = None
        self.sync_site(session)

    def sync_site(self, s):
        """Move the display on UTC rollover without accumulating actors."""
        site = s.run.convergence.site
        if site == self.site:
            return
        if self.site is not None:
            self.mesh.remove()
            self.signal.remove()
        self.site = site
        self.mesh = AnchorMesh(s.world, site.x, site.y)
        self.signal = AnchorSignal(s.world, site.x, site.y)
        self.mesh.show(s.run.convergence.state)

    def hide(self):
        self.focus = None
        self.card.hide()

    def in_reach(self, s, x, y):
        site = self.site
        if dist((x, y), (site.x, site.y)) > USE_RADIUS or not s.facing(site.x-x, site.y-y, True):
            return False
        # The marker has no visibility collision. An intervening wall does.
        hit = u.SystemLibrary.line_trace_single(
            s.world, s.pawn.get_actor_location(), u.Vector(site.x*100, site.y*100, 35),
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [s.pawn], u.DrawDebugTrace.NONE, True)
        return not hit

    def tick(self, s, x, y, pressed):
        if s.time >= self.next_check:
            s.run.refresh_dispatch()
            self.sync_site(s)
            self.next_check = s.time + 1.
        mission = s.run.convergence
        self.mesh.show(mission.state)
        upper = not (s.layer or s.transit or s.run.active or s.ramp is not None)
        self.signal.tick(s.time, mission.state, mission.stability, upper)
        self.focus = None
        if not upper or s.terminal or s.inspect.active or s.operator.active:
            self.card.hide()
            return

        if "M" in pressed:
            self.open = not self.open
        at_station = dist((x, y), RETURN) <= RETURN_RADIUS or meg_plan.inside(x,y)
        if at_station and not self.at_station and mission.stage == "return":
            s.notify(s.run.extract_dispatch())
            mission = s.run.convergence
        self.at_station = at_station

        site = mission.site
        if mission.stage in ("assigned", "calibrate") and self.in_reach(s, x, y):
            if "F" in pressed:
                pressed.remove("F")
                s.notify(s.run.anchor_action())
                mission = s.run.convergence
                self.mesh.show(mission.state)
                self.open = True
            if mission.stage in ("assigned", "calibrate"):
                self.focus = ("F) " + mission.action, "Spatial Anchor  /  " + site.name)

        if self.open:
            route = "" if mission.stage == "paid" else route_hint(
                x, y, None if mission.stage == "return" else site)
            self.card.draw(mission.team, mission.order.title, site.name, mission.instruction,
                           mission.reward, mission.stability, route, mission.stage)
        else:
            self.card.hide()
