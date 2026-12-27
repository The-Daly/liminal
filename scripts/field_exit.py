"""Only the actual station footprint and personal quarters are safe to sign out in."""
from expedition_scene import DOOR_Y, HUB, CELL
from threshold import EDGE
import meg_plan


def shelter(x, y, *, active, layer, private_room):
    if active or layer:
        return ""
    if private_room:
        return "Private quarters"
    if meg_plan.inside(x,y) or (abs(x - HUB[0]) <= 1.5 * CELL and EDGE <= y <= DOOR_Y):
        return "Field station"
    return ""


def exit_notice(location, active):
    if location:
        return f"Safe at {location.lower()}. Your carried gear and locker will be saved."
    consequence = "This counts as a raid death." if active else "Your unsecured pack will be lost."
    return ("Outside shelter. Logging out here can get you killed.\n"
            + consequence + " Stored gear stays safe.\n"
            + "Return to base or your room to keep carried loot.")
