"""Rendered drills in the capture runner's disposable PIE profile only."""
import math
import unreal as u
from expedition_run import ExpeditionRun
from room_catalog import CATALOG


def views(s):
    def view(x,y,yaw,pitch=-7):
        s.place_depth(x,y,0)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))

    def fitting(key):
        s.operator.handle(s,{key},set(),0)

    def press(key):
        assert s.panel_input(None,{key})

    def check(test,name):
        if not test:
            raise AssertionError(name)
        u.log("LD: DRILL "+name)

    for index,role in enumerate(("Patrol","Worker","Scout")):
        fitting("O" if not index else "E")
        if not index:
            fitting("Q")
        for key in ("Down","K","Down","K","Down","K","Down","K"):
            fitting(key)
        yield "PORTRAIT_"+role
        fitting("Down")
    for _ in range(5):
        fitting("K")
    fitting("Q")
    check(s.run.look.height==75,"upper height")
    yield "TALL"
    for _ in range(10):
        fitting("J")
    check(s.run.look.height==65 and ExpeditionRun(s.run._path).look==s.run.look,"lower height and saved fit")
    yield "SHORT"
    fitting("O")
    s.until = 0
    view(-.31,-236.82,-3,-4)
    yield "COURT_ENTRY"
    view(1.64,-237.58,6,-5)
    yield "COURT"
    s.run.pouch["paint"] = 1
    view(-.25,-234.5,0,0)
    yield "WALL"
    result = s.home.spray()
    check(bool(s.home.marks),result)
    yield "MARK"
    s.time += 2100
    s.home.tick()
    check(not s.home.marks,"temporary tag expires")
    view(-10.,-72,180)
    dest = u.Vector(-1350,-7200,158)
    s.pawn.set_actor_location(dest,True,True)
    check(s.pawn.get_actor_location().x < -1300,"walkable room threshold")
    view(-13.4,-72.2,180)
    press("C")
    press("E")
    press("Down")
    press("E")
    press("Down")
    press("E")
    check(s.run.home.bonus_slots==4 and s.run.home.meals==2,"room panel, cooker, storage and meals")
    yield "WORKBENCH"
    press("C")
    # Stage the end of a long collection, not an ordinary starting inventory.
    s.run.home.stock = dict.fromkeys(s.run.home.stock,25)
    for key in ("storage","cooker")*3:
        s.run.craft(key)
    for kind in ("bedding","coat","sweater","hat","print","lights","lamp","curio"):
        key = next(k for k,v in CATALOG.items() if v.kind==kind)
        if kind=="print":
            s.run.home.claim({},[key])
        s.run.craft(key)
    s.home.refresh()
    check(len(s.run.home.equipped)==8 and ExpeditionRun(s.run._path).home==s.run.home,"furnished room persists")
    yield "QUARTERS"
    view(-18.5,-70.7,-53,-9)
    yield "KITCHEN"
    view(-16,-73,52,-10)
    yield "VAULT"
    s.interact(next(p for p in s.places if p.action=="deploy"))
    s.party.start(("meg",3), seed=6)
    person = s.party.party.members[1]
    dx,dy = s.party.party._axis
    view(person.x-3*dy,person.y+3*dx,math.degrees(math.atan2(-dx,dy)))
    check(s.party.shot(s.party.cores[0]) and s.party.party.members[0].alive,"friendly protection")
    yield "SURVEY"
    s.party.start(("clippers",1), seed=4)
    person = s.party.party.members[0]
    dx,dy = s.party.party._axis
    x,y = person.x-1.85*dy,person.y+1.85*dx
    view(x,y,math.degrees(math.atan2(-dx,dy)),-13)
    yield "CONTACT"
    check("Pistol contact" in s.party.warning and s.combat.trace()==s.party.cores[0],"patrol tell and sightline")
    s.run._inventory.carried.add_item(s.run._registry,"weapon_service_pistol")
    s.run._inventory.carried.add_item(s.run._registry,"ammo_9mm_crude",2)
    s.combat.field.reload()
    s.combat.field.tick(1.)
    s.combat.fire(x,y)
    check(not person.alive,"opposing surveyor hit")
    view(x,y,math.degrees(math.atan2(-dx,dy)),-32)
    yield "FALL"
    check(person.fall==1 and s.party.nearby(x,y)==0,"fallen body within reach")
    result = s.party.search(0)
    check(person.looted and s.party.nearby(x,y) is None and result.startswith("Looted"),"patrol loot")
    s.party.stop()
