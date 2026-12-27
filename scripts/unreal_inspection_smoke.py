"""Layer-zero input drill for -LDToolViews and its disposable PIE profile."""
import unreal as u

import expedition_scene as scene
from expedition_run import TICKET


def views(s):
    """The capture runner advances 38 frames before shooting each label."""
    down = set()

    def press(key):
        u.SystemLibrary.execute_console_command(s.world, f"Input.+key {key} 1", s.pc)
        down.add(key)

    def release():
        for key in sorted(down):
            u.SystemLibrary.execute_console_command(s.world, f"Input.-key {key}", s.pc)
        down.clear()

    def distance():
        reader = s.inspect.parts["ZoneReader"].get_actor_location()
        return (reader - s.combat.camera.get_camera_location()).length()

    def station(key):
        return next(p for p in s.places if p.key == key)

    assert s.layer == 0 and not s.run.active and not s.terminal, "Expected fresh tool session"
    s.until = 0
    s.place_depth(0., -116., 0)
    s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-5))
    try:
        press("Escape")
        yield "MENU"
        assert s.menu.page == "field"
        release()
        press("Enter")
        yield "RESUME"
        assert not s.menu.page
        release()
        s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-85))
        yield "BODY"
        assert s.body.visible, "Missing first-person pose"
        press("W")
        yield "STRIDE"
        assert s.body.visible and s.body.phase, "Missing walking pose"
        release()
        s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-5))
        press("F9")
        yield "PREFERENCES"
        assert s.preferences.is_open and not s.body.visible
        release()
        press("Right")
        yield "PREFERENCES_FOV"
        assert s.preferences.current.fov == s.preferences.saved.fov+1
        release()
        press("Enter")
        yield "PREFERENCES_APPLIED"
        assert not s.preferences.is_open and s.preferences.path.is_file()
        release()
        press("F10")
        yield "PC"
        assert s.settings.is_open
        release()
        press("Right")
        yield "PC_SENSITIVITY"
        release()
        press("Down")
        yield "PC_SAFE"
        release()
        press("Right")
        yield "PC_EDIT"
        release()
        press("Enter")
        yield "PC_APPLIED"
        assert not s.settings.is_open and s.settings.path.is_file()
        release()
        s.place_depth(0., -116., 0)
        site = s.run.convergence.site
        ax, ay = site.approach
        import math
        yaw = math.degrees(math.atan2(site.y-ay, site.x-ax))
        s.place_depth(ax, ay, 0)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=-31))
        press("E")
        yield "ANCHOR"
        assert s.run.convergence.stage == "return"
        release()
        press("M")
        yield "STOWED"
        release()
        s.place_depth(0., -116., 0)
        s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-5))
        press("Z")
        yield "READER"
        assert s.inspect.reading and "ZoneReader" in s.inspect.active, "Hold Z to read"
        normal = distance()
        press("RightMouseButton")
        yield "FOCUS"
        assert s.inspect.reading and distance() < normal-1, "RMB should bring the reader closer"
        release()

        press("U")
        yield "ARMORY"
        assert s.inspect.view and not s.inspect.reading, "U should replace the released reader"
        assert s.inspect.active == {"DisplayCarbine"}, "Expected bare display carbine"
        release()
        press("K")
        yield "REFLEX"
        assert s.inspect.active == {"DisplayCarbine", "Reflex"}, "K should mount the reflex"
        release()
        press("J")
        yield "ARMORY_BARE"
        assert s.inspect.active == {"DisplayCarbine"}, "J should remove the reflex"
        release()
        press("F")
        yield "FIELD_LIGHT"
        assert s.inspect.active == {"DisplayCarbine", "FieldLight"}, "F should fit the light"
        release()
        press("J")
        yield "SCOPE"
        assert s.inspect.active == {"DisplayCarbine", "Scope", "FieldLight"}, "J should wrap to scope"
        release()
        press("U")
        yield "TOOLS_CLOSED"
        assert not s.inspect.view and not s.inspect.active, "U should stow all display parts"
        release()

        # Use the actual arrival salvage rather than granting stock or tickets.
        s.interact(next(p for p in s.places if p.action == "deploy"))
        assert s.run.active, "Deployment failed"
        s.interact(station("arrival"))
        s.place_depth(-2., -3.5, 0)
        s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-15))
        press("I")
        yield "INVENTORY"
        assert s.hud.pack_open and s.terminal.layout
        assert s.portrait.open and s.hud.operator_portrait, "Missing operator capture"
        s.terminal.layout.select(0)
        release()
        press("RightMouseButton")
        yield "ITEM_ACTIONS"
        assert s.terminal.context_actions
        release()
        press("Q")
        yield "INSPECTED"
        release()
        press("I")
        yield "PACK_CLOSED"
        assert not s.hud.pack_open
        release()
        trader = station(scene.TRADER)
        s.place_depth(trader.x-1, trader.y, 0)
        s.pc.set_control_rotation(u.Rotator(yaw=0, pitch=-6))
        press("I")
        yield "TRADER"
        assert s.terminal and s.terminal.mode == "trade", "I should open the Turnstile"
        assert s.terminal.action == "Buy" and s.terminal.rows(), "Missing counter stock"
        release()
        press("F")
        yield "TRADER_SELL"
        assert s.terminal.action == "Sell" and s.terminal.rows(), "Missing arrival salvage"
        row = s.terminal.rows()[s.terminal.index]
        balance = s.run._inventory.carried.quantity(TICKET)
        release()
        press("E")
        yield "TRADER_SOLD"
        assert s.run._inventory.carried.quantity(TICKET) == balance + row.price, "Incorrect sale credit"
        release()
        press("I")
        yield "TRADER_CLOSED"
        assert s.terminal is None and not s.hud.trade_visible, "Turnstile did not close"
        release()
        before = s.run.sanity
        press("Escape")
        yield "RAID_MENU"
        assert s.menu.page == "field" and not s.menu._shelter()
        release()
        press("Up")
        yield "LOGOUT"
        release()
        press("Enter")
        yield "LOGOUT_WARNING"
        assert s.menu.page == "confirm" and s.menu.pending == "Log out"
        release()
        press("Escape")
        yield "CANCEL_EXIT"
        assert s.menu.page == "field" and s.run.active and s.run.sanity < before
        release()
        yield "KEY_UP"
        press("Escape")
        yield "RAID_RESUMED"
        assert not s.menu.page and s.run.active
        release()
        # Staged kit in a disposable save only. Check physical sizes, not just icon visibility.
        from expedition_run import AMMO, AMMO_BOXES
        pack = s.run._inventory.carried
        profiles = {"weapon_survey_rifle": (8,2), "weapon_pipe_shotgun": (6,1), "weapon_sawed_off": (4,1)}
        for item in (*profiles, *AMMO_BOXES, AMMO):
            pack.add_item(s.run._registry, item, 16 if item == AMMO else 1)
        s.place_depth(-2., -3.5, 0)
        press("I")
        yield "FULL_KIT"
        release()
        # Check the textures the HUD actually bound, after the kit has rendered.
        for icon in (*AMMO_BOXES, AMMO, *profiles):
            texture = s.hud.icons.get(icon)
            assert isinstance(texture, u.Texture2D), f"Missing pack texture: {icon}"
            size = texture.blueprint_get_size_x(), texture.blueprint_get_size_y()
            u.log(f"LD: PACK TEXTURE {icon} {size}")
            assert size == (512, 360), (icon, size)
        grid = s.terminal.layout
        def focus(key):
            grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key == key))
            return grid.size(grid.cursor)
        for item, dimensions in profiles.items():
            assert focus(item) == dimensions
        focus("weapon_pipe_shotgun")
        s.hud.show_terminal(s.terminal)
        yield "SHOTGUN"
        press("Enter")
        yield "SHOTGUN_ACTIONS"
        assert s.terminal.context_actions
        release()
        press("Escape")
        yield "SHOTGUN_DISMISSED"
        assert s.terminal and not s.terminal.context_actions
        release()
        yield "BACK_TO_PACK"
        # Compacting a full pack may turn these stacks to fit.
        assert sorted(focus("consumable_almond_water")) == [1, 2]
        assert sorted(focus("ammo_box_9mm_large")) == [2, 3]
        assert focus("ammo_box_9mm_small") == (2, 2)
        assert focus(AMMO) == (1, 1)
        press("E")
        yield "LOOSE_AMMO"
        release()
        grid.select(48)
        yield "POUCH_TARGET"
        press("E")
        yield "POUCH"
        release()
        assert grid.cells[48].key == AMMO
        focus("ammo_box_9mm_large")
        press("RightMouseButton")
        yield "AMMUNITION"
        release()
        s.terminal.context_index = s.terminal.context_actions.index("Unpack")
        press("Enter")
        yield "UNPACKED"
        assert s.run._inventory.carried.quantity(AMMO) == 40
        assert not s.run._inventory.carried.quantity("ammo_box_9mm_large")
        release()
        # Unpack atomically replaces carried inventory; use the live container.
        s.run._inventory.carried.add_item(s.run._registry, "weapon_service_pistol")
        s.hud.show_terminal(s.terminal)
        yield "SIDEARM"
        assert sorted(focus("weapon_service_pistol")) == [2, 3]
        assert s.hud.icons["weapon_service_pistol"].blueprint_get_size_x() == 512
        press("Escape")
        yield "KIT_EXIT"
        assert not s.terminal and not s.portrait.open
        release()
        yield "BEFORE_LEAVE"
        press("Escape")
        yield "BEFORE_HOME"
        release()
        s.menu.index = 3
        press("Enter")
        yield "MAIN_WARNING"
        release()
        assert s.menu.page == "confirm" and s.menu.pending == "Main menu"
        press("Down")
        yield "ABANDON"
        release()
        press("Enter")
        yield "MAIN"
        assert s.menu.page == "home" and not s.run.active and not s.run.pack
        assert s.menu._shelter() == "Field station"
        release()
        u.log("LD: FIELD MENU AND SPATIAL INVENTORY PASSED")
        u.log("LD: READER ARMORY TURNSTILE DRILL PASSED")
    finally:
        release()
