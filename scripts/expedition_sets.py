"""Static decorative sets. Original metre plans still own collision and route clearance."""
from expedition_dressing import scenery
from expedition_posts import scenery as post
from expedition_wings import scenery as wing

SETS = {
    "hub": "Quarters",
    "meg_archive_office": "ReadingRoom",
    "bntg_broken_trader_kiosk": "Exchange",
    "clippers_route_wall": "Mezzanine",
    "main_service_spine": "Gantry",
    "utility_room_cluster": "Utilities",
    "abandoned_theater_corner": "Projection",
    "fogged_storage_bay": "Freight",
    "crawlspace_route": "Ducts",
    "Sump Gallery": "Sump",
    "Lost Parcel Bay": "Sorting",
    "Relay Choir": "Relay",
    "Condensate Court": "Condenser",
    "range": "Range",
}


def plans(zone):
    if zone == "range":
        from expedition_range import scenery as training
        from service_halls_plan import RANGE, CELL
        return [(x-RANGE[0]*CELL, y-RANGE[1]*CELL, *part) for x,y,*part in training()]
    return post(zone) + scenery(zone) + wing(zone)


def placements(zone):
    yield SETS[zone], 0, 0, 0
    if zone == "hub":
        for i in range(5):
            yield "Locker", 10.30, -6.02 + i*.86, 0
        yield "MedicalLocker", 10.21, 2.82, 0
        yield "Cot", 9.80, 5.08, 0
    elif zone == "meg_archive_office":
        yield "Archive", 8.08, -5.30, 0
        yield "Cart", 5.965, -6.02, 0
    elif zone == "utility_room_cluster":
        yield "Switchboard", 7, 8, 0
        yield "Switchboard", -8, -7, -90
    elif zone == "abandoned_theater_corner":
        yield "Cinema", 7, -7, 180
