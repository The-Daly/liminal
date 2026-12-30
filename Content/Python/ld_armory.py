"""Inventory weapon turntable. No spawned preview is a world pickup."""
import math
from time import monotonic
import unreal as u

from armory_catalog import PORTABLE, RACK_MODELS, browse_rack
from interaction_sight import entry
from ld_focus import Sight
from armory_models import MESHES, PARTS, RACK, cradle_pose, fitting_offset
from rack_seats import SEATS
from armory_layout import (CENTER_Y, HEIGHT, MOUNTS, WIDTH, choices, selector_positions, socket_effect,
                           assembly_span, detail_pan, leader_elbow, stage_layout,
                           assembly_label, combined_bounds, contains, framing, mount_effect, pin_at, preview_parts,
                           far_side, project, rotate_local, scale_bar, sockets, view_width)
from long_gun_view import PROFILES, muzzle_offset
from field_attachments import fit_identity, fit_key, slot_for
from ld_anchor_signal import _point
from ld_pack_view import AMBER as BRASS, INK as COAL, LINER as DARK, PAPER, WEBBING as STEEL
from ld_office_traces import _blocker, _scenery

STAGE = u.Vector(0, 0, -25000)
PART_SLOTS = {mesh: slot_for(part) for part, mesh in PARTS.items()}
MINT = (.53,.81,.68)


def _rack_bounds(item):
    """Bare body and magazine share a pivot; rack yaw reverses X and Y."""
    boxes = []
    for name in MESHES[item]:
        bounds = u.load_asset("/Game/Expedition/Models/SM_LD_"+name).get_bounds()
        c, h = bounds.origin, bounds.box_extent
        boxes.append(((-c.x,-c.y,c.z), (h.x,h.y,h.z)))
    return combined_bounds(boxes)


class RackSupports:
    """Move only the two upper hangers in the shared HQ instance batches."""

    def __init__(self, actors, center):
        self.pieces = []
        if center is None:
            return
        # Match the existing meg_west hardware before reshaping it. The rear
        # block stops behind the body; the front lip rises just above the shelf.
        # Finish, authored Y/Z, installed Y, height from contact, mesh scale.
        hardware = (
            ("metal", -522.1, 6.3, -525.7, 0., (.024,.096,.028)),
            ("ink", -516., 3., -516., -.85, (.025,.117,.017)),
            ("ochre", -510., 5., -510., -.4, (.023,.015,.026)),
        )
        for finish, old_y, old_z, y, dz, scale in hardware:
            actor = actors.get("LD_HQ_"+finish)
            if not actor:
                continue
            batch = actor.get_component_by_class(u.InstancedStaticMeshComponent)
            for side in (-1, 1):
                anchor = u.Vector(center.x-side*23, old_y, RACK[0][2]*100+old_z)
                for index in batch.get_instances_overlapping_sphere(anchor, 4., True):
                    pose = batch.get_instance_transform(index, True)
                    if (pose.translation-anchor).length() < .5:
                        pose = u.Transform(scale=list(scale))
                        self.pieces.append((batch,index,pose,side,y,dz))
                        break

    def seat(self, item, actor):
        if len(self.pieces) != 6:
            return
        center, half = _rack_bounds(item)
        transform = actor.get_actor_transform()
        for batch,index,pose,side,y,dz in self.pieces:
            x,z = SEATS[item][int(side > 0)]
            point = u.MathLibrary.transform_location(transform, u.Vector(
                -center[0]+2*x*half[0], -center[1], center[2]+2*z*half[2]))
            pose.translation = u.Vector(point.x,y,point.z+dz)
            batch.update_instance_transform(index, pose, True, side > 0, True)


class RangeDisplay:
    """Preview portable weapons without issuing new items."""

    def __init__(self, actors):
        self.original = [actors.get("LD_Rack_"+name) for name in MESHES[RACK[0][0]]]
        self.lower = {key: actors["LD_Rack_"+MESHES[key][0]] for key, *_ in RACK[1:]
                      if "LD_Rack_"+MESHES[key][0] in actors}
        self.upper_focus = True
        self.center = self.original[0].get_actor_bounds(False)[0] if all(self.original) else None
        self.supports = RackSupports(actors, self.center)
        self.model = None
        self.item = None
        self.last_fit_key = None
        self.cradle_shadows = ()
        self.lower_shadows = ()
        self.near = False
        self.fittings = ()
        self.preview = None
        self.bare = False

    def focus(self, s):
        if self.center is None or s.run.active or (s.pawn.get_actor_location()-self.center).length()>260:
            return None
        sight = Sight(s)
        self.upper_focus = True
        if self.item in self.lower:
            center, half = self.model.get_actor_bounds(False)
            hit = entry(sight.eye, sight.forward, (center.x/100,center.y/100,center.z/100),
                        (half.x/100+.02,.1,half.z/100+.02))
            self.upper_focus = not (hit <= 2.25 and sight.clear(hit))
        c = self.center
        distance = entry(sight.eye, sight.forward, (c.x/100,c.y/100,c.z/100), (.76,.16,.19))
        if not self.upper_focus or (distance <= 2.25 and sight.clear(distance)):
            if self.preview:
                entry_data = PORTABLE[self.preview]
                models = RACK_MODELS[entry_data.family]
                return f"{entry_data.label} / {entry_data.family}  {models.index(self.preview)+1}/{len(models)}"
            if self.item in self.lower and self.upper_focus:
                return "Range collection"
            if self.item:
                label = s.run._registry.item(self.item)["display_name"]
                if s.run._inventory.carried.quantity(self.item) > 1:
                    label += f" #{fit_identity(self.last_fit_key)[1]+1}"
                return label + (" / Bare preview" if self.bare else " / Your kit")
            return "Range collection"

    def show_prompt(self, s, title):
        if self.item in self.lower and self.upper_focus:
            s.hud.context.show("F) Browse", title, raised=True, fitted=())
            return
        action = "F) Back" if self.preview else "F) Browse"
        if self.fittings or self.bare:
            action += "    V) Fitted" if self.bare else "    V) Bare"
        else:
            action += "    ,.) Gun    []) Set"
        rows = tuple((slot_for(p), s.run._registry.item(p)["display_name"]) for p in self.fittings)
        s.hud.context.show(action, title, raised=True, fitted=rows)

    def advance(self, s, key="F"):
        if key == "V":
            if self.bare or self.fittings:
                self.bare = not self.bare
                self.sync(s)
            return
        self.bare = False
        if key == "F":
            self.preview = None if self.preview else browse_rack(None, "Right")
        else:
            self.preview = browse_rack(self.preview, key)
        self.sync(s)

    def inspect_owned(self, s, key):
        """Follow the bench copy at HQ without equipping or issuing a weapon."""
        if not s.combat.field.controls and not s.run.active:
            self.last_fit_key = key
            self.preview = None
            self.bare = False
            self.sync(s)

    def sync(self, s):
        if self.center is None:
            return
        gun = s.combat.field
        # HQ stows the field weapon. Remember it without keeping combat enabled.
        if gun.controls:
            self.last_fit_key = gun.fit_key if gun.item_id in MESHES else None
        item, index = fit_identity(self.last_fit_key) if self.last_fit_key else (None, 0)
        if item and not 0 <= index < s.run._inventory.carried.quantity(item):
            self.last_fit_key = item = None
        distance = (s.pawn.get_actor_location()-self.center).length()
        if distance > 300 or gun.controls:
            self.preview = None
            self.bare = False
        near = distance <= 1600
        if item and not near:
            item = None
        # A bare catalog sample never borrows parts from the player's copy.
        fittings = s.run.fittings.get(self.last_fit_key, ()) if item else ()
        if self.preview:
            item, fittings = self.preview, ()
        if not fittings:
            self.bare = False
        elif self.bare:
            fittings = ()
        if self.item == item and self.fittings == fittings and self.near == near:
            return
        from ld_ground_loot import assembly_contacts, equipment_model
        lower_key = item if item in self.lower else None
        previous = self.item if self.item in self.lower else None
        if near != self.near or lower_key != previous:
            self.near = near
            for shadow in self.lower_shadows:
                shadow.destroy_component(shadow)
            self.lower_shadows = tuple(
                shadow for key, actor in self.lower.items() if key != lower_key
                for shadow in assembly_contacts(s.world, actor, key)
            ) if near else ()
            for key, actor in self.lower.items():
                actor.set_actor_hidden_in_game(key == lower_key)
        for shadow in self.cradle_shadows:
            shadow.destroy_component(shadow)
        self.cradle_shadows = ()
        # Compare in the same cradle position even when a scope changes the bounds.
        fixed_pose = self.model.get_actor_transform() if self.model and self.bare and item == self.item else None
        if self.model:
            self.model.destroy_actor()
            self.model = None
        if item:
            self.model = equipment_model(s.world, item, self.center, fittings)
            self.model.set_actor_rotation(u.Rotator(yaw=180), False)
            if lower_key:
                # Preserve the authored support spacing and the off-centre pistol pivot.
                self.model.set_actor_transform(self.lower[lower_key].get_actor_transform(), False, True)
            elif fixed_pose is not None:
                self.model.set_actor_transform(fixed_pose, False, True)
            else:
                center, half = self.model.get_actor_bounds(False)
                relative = center-self.center
                assembled = (relative.x, relative.y, relative.z)
                body = assembled
                if fittings:
                    body, _ = _rack_bounds(item)
                scale, shift = cradle_pose(body, assembled, (half.x,half.y,half.z))
                self.model.set_actor_scale3d(u.Vector(scale,scale,scale))
                self.model.set_actor_location(self.center+u.Vector(*shift), False, True)
        if item and not lower_key:
            self.supports.seat(item, self.model)
        else:
            self.supports.seat(RACK[0][0], self.original[0])
        if near:
            self.cradle_shadows = tuple(assembly_contacts(
                s.world, self.model or self.original[0], item or RACK[0][0], fittings))
            if lower_key:
                self.cradle_shadows += tuple(assembly_contacts(s.world, self.original[0], RACK[0][0]))
        for actor in self.original:
            actor.set_actor_hidden_in_game(item is not None and not lower_key)
        self.item = item
        self.fittings = fittings


class Turntable:
    """A single off-map camera with model-relative framing for different pivots."""

    STREAM_SECONDS = 1.5

    def __init__(self):
        self.pending_capture = 0
        self.detail_refresh = self.final_refresh = None
        self.actors = []
        self.models = []
        # One inspection owns one weapon and only the alternatives actually viewed.
        self.preview_meshes = {}
        self.names = ()
        self.target = None
        self.capture = None
        self.yaw = -90
        self.roll = 0
        self.zoom = False
        self.pan = (0., 0.)
        self.clean = False
        self.rows = 0
        self.mesh_bounds = {}
        self.alternates = ()
        self.focus = None

    def build(self, world):
        scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
        call = u.get_default_object(u.GameplayStatics).call_method
        at = u.Transform(location=STAGE-u.Vector(180,0,0))
        camera = call("BeginDeferredActorSpawnFromClass", (
            world, u.SceneCapture2D.static_class(), at,
            u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
        self.actors.append(camera)
        call("FinishSpawningActor", (camera, at, scale))
        self.capture = camera.get_component_by_class(u.SceneCaptureComponent2D)
        post = self.capture.get_editor_property("post_process_settings")
        post.set_editor_properties(dict(override_motion_blur_amount=True, motion_blur_amount=0.,
                                        override_auto_exposure_bias=True, auto_exposure_bias=-.6,
                                        override_film_grain_intensity=True, film_grain_intensity=0.,
                                        override_vignette_intensity=True, vignette_intensity=.4))
        self.target = u.RenderingLibrary.create_render_target2d(
            world, WIDTH, HEIGHT, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        if not self.target:
            raise RuntimeError("No render target for inspection")
        self.capture.set_editor_properties(dict(
            post_process_settings=post, capture_every_frame=False, capture_on_movement=False,
            texture_target=self.target, capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR))

        backdrop = _blocker(world)
        self.actors.append(backdrop)
        backdrop.set_actor_enable_collision(False)
        backdrop.set_actor_location(STAGE+u.Vector(130,0,0), False, True)
        backdrop.set_actor_scale3d(u.Vector(.05,3.5,2.5))
        surface = backdrop.get_component_by_class(u.StaticMeshComponent)
        surface.set_material(0, u.load_asset("/Game/Expedition/Models/M_Field_black"))
        surface.set_visibility(True)
        backdrop.set_actor_hidden_in_game(False)
        # Broad neutral fill keeps short stocks out of the blue hotspot.
        for x,y,z,rgb,intensity,radius in (
            (-.62,-.49,.68,(1.,.91,.80), 13, 220.),
            (-.76,.73,-.12,(.84,.91,1.), 5, 220.),
            (.36,.08,.74,(.88,.94,1.), 11, 220.),
            # Grazing fill on the board keeps dark trigger guards readable.
            (.84,.04,-.09,(.96,.95,1.), 7., 109.),
        ):
            light = _point(world, x,y,z+STAGE.z/100, rgb, radius, 23.)
            self.actors.append(light.get_owner())
            light.set_editor_property("specular_scale", .04 if x > 0 and z < 0 else .58)
            light.set_intensity(intensity)
            light.set_visibility(True)

    def load(self, world, names, profile, alternates=(), *, clean=False, rows=0):
        layout_changed = (clean, rows) != (self.clean, self.rows)
        self.clean, self.rows = clean, rows
        if tuple(names) == self.names and alternates == self.alternates:
            if layout_changed:
                self.render()
            return
        self.alternates = alternates
        for name in set(self.names) - set(names):
            self.preview_meshes[name].set_actor_hidden_in_game(True)
        self.names = tuple(names)
        self.models = []
        self.offsets = []
        self.anchors = {}
        if profile:
            self.anchors = {"optic": (profile.optic_x-5.5, 0, 3.4+profile.rise),
                            "muzzle": muzzle_offset(profile), "light": (22.3,-3.2,-.3)}
        for name in names:
            offset = u.Vector(*fitting_offset(profile, name))
            self.offsets.append(offset)
            actor = self.preview_meshes.get(name)
            if actor is None:
                actor = _scenery(world, name, STAGE+offset)
                self.preview_meshes[name] = actor
                # The inspection stage is far outside the player camera's streaming
                # range. Request full detail only on these temporary components.
                mesh = actor.get_component_by_class(u.StaticMeshComponent)
                mesh.set_editor_property("force_mip_streaming", True,
                                         notify_mode=u.PropertyAccessChangeNotifyMode.NEVER)
                # Request sharp maps before the first settled frame, not every turn.
                actor.call_method("PrestreamTextures", (self.STREAM_SECONDS, True, 0))
                # A cold timber or metal map can miss the first settled capture.
                # Coalesce new parts, but don't extend the timer on cached swaps.
                self.final_refresh = monotonic() + self.STREAM_SECONDS - .1
            else:
                # Measure bounds in the original pose, not the last inspection angle.
                actor.set_actor_location_and_rotation(STAGE+offset,u.Rotator(),False,True)
                actor.set_actor_hidden_in_game(False)
            self.models.append(actor)
        bounds = [model.get_actor_bounds(False) for model in self.models]
        # Fitted and hovered parts have different pivots and lengths. Measure
        # their visible centres before rotation; empty sockets use the profile.
        self.part_extents = {}
        for name, (center, half) in zip(names, bounds):
            local = center - STAGE
            self.mesh_bounds[name] = ((local.x, local.y, local.z), (half.x, half.y, half.z))
            slot = PART_SLOTS.get(name)
            if slot:
                self.anchors[slot] = (local.x, local.y, local.z)
                self.part_extents[slot] = (half.x, half.y, half.z)
        # Include the hidden alternative in framing, never in the visible pins.
        self.frame_names = self.names + alternates
        self.frame_boxes = [self.mesh_bounds[n] for n in self.frame_names]
        center, _ = combined_bounds(self.frame_boxes)
        self.pivot = u.Vector(*center)
        self.render()
        # Refresh after proxy registration, then after texture streaming has
        # had time to catch up. Leave a stationary bench idle thereafter.
        self.pending_capture = 3
        self.detail_refresh = monotonic() + .5

    def settle(self):
        if self.pending_capture:
            self.pending_capture -= 1
            if not self.pending_capture:
                self.capture.capture_scene()
        elif self.final_refresh and monotonic() >= self.final_refresh:
            self.final_refresh = self.detail_refresh = None
            self.capture.capture_scene()
        elif self.detail_refresh and monotonic() >= self.detail_refresh:
            self.detail_refresh = None
            self.capture.capture_scene()

    def anchor(self, mount):
        return project(self.anchors[mount.key], self.center, self.yaw, self.span, self.zoom, self.roll,
                       clean=self.clean, rows=self.rows)

    def select(self, mount):
        if self.focus != mount:
            self.focus = mount
            if self.zoom:
                self.render()

    def render(self):
        rotation = u.Rotator(yaw=self.yaw, roll=self.roll)
        p = self.pivot
        target = self.anchors[self.focus.key] if self.zoom and self.focus else None
        half = self.part_extents.get(self.focus.key) if target else None
        if target and self.alternates:
            parts = [self.mesh_bounds[n] for n in self.frame_names if PART_SLOTS.get(n) == self.focus.key]
            if parts:
                target, half = combined_bounds(parts)
        pivot = (p.x,p.y,p.z)
        width = assembly_span(self.frame_boxes, pivot, self.yaw, self.roll, self.clean and not self.zoom, self.rows)
        self.center, self.span = framing(pivot, width, target, half)
        detail = self.clean and self.zoom and not self.focus
        if detail:
            # The scale bar, FOV and drag all use the same effective field width.
            self.span = assembly_span(self.frame_boxes, pivot, self.yaw, self.roll, True) * 1.55 / 3
            self.pan = detail_pan(self.frame_boxes, pivot, self.yaw, self.roll, self.span, self.pan)
        else:
            self.pan = (0., 0.)
        if self.rows and half:
            # Zoom keeps the selected part, rather than the entire rifle, below the list.
            minimum = assembly_span([(target, half)], target, self.yaw, self.roll, False, self.rows)
            self.span = max(self.span, minimum * 1.55)
        origin = STAGE - u.Vector(*rotate_local(self.center, self.yaw, self.roll))
        if detail:
            origin += u.Vector(0, self.pan[0], -self.pan[1]) * (view_width(self.span, True)/WIDTH)
        if not self.zoom or self.rows:
            origin.z -= stage_layout(self.clean, self.rows)[0]*view_width(self.span, self.zoom)/WIDTH
        for actor, offset in zip(self.models,self.offsets):
            rotated = u.Vector(*rotate_local((offset.x,offset.y,offset.z), self.yaw, self.roll))
            actor.set_actor_location_and_rotation(origin+rotated,rotation,False,True)
        angle = math.degrees(2*math.atan(view_width(self.span, self.zoom)/360))
        self.capture.set_editor_property("fov_angle", angle)
        self.capture.capture_scene()

    def release(self):
        if self.capture:
            self.capture.set_editor_property("texture_target", None)
        if self.target:
            u.RenderingLibrary.release_render_target2d(self.target)
        for actor in self.preview_meshes.values():
            actor.destroy_actor()
        self.preview_meshes.clear()
        self.models.clear()
        for actor in self.actors:
            actor.destroy_actor()


class Workbench:
    """Reusable UMG controls. Only a changed loadout rebuilds the preview actors."""

    BACK = (535, 352, 305, 76)
    COPY_SELECTOR = (-840, -428, 260, 66)

    def __init__(self):
        self.active = False
        self.cells = {}
        self.icons = {}
        self.sizes = {}

    def _create(self, hud):
        def cell(key, x,y,w,h, size=16, ink=PAPER, base=DARK):
            index = hud.line(hud.pc,x,y,w,h,size,ink,(.5,.5))
            panel = hud.widgets[index][0]
            hud._pack_centres.append((panel, x+w/2,y+h/2))
            hud._shade(index, base)
            self.cells[key] = index
            self.sizes[key] = w,h
            return panel

        def mobile(key, w=80, h=80, size=1, ink=PAPER):
            panel = cell(key, -w/2,-h/2,w,h,size,ink)
            panel.set_padding(u.Margin())
            panel.set_horizontal_alignment(u.HorizontalAlignment.H_ALIGN_CENTER)

        cell("mat", -858,-444,1716,888,base=COAL)
        cell("id", *self.COPY_SELECTOR,20,COAL,BRASS)
        cell("title", -580,-428,906,66,25,COAL,PAPER)
        hud._surface(self.cells["id"], "Stub")
        hud._surface(self.cells["title"], "Record")
        cell("weight", 332,-428,508,66,17,MINT,STEEL)
        self.image = hud._image(-WIDTH/2,CENTER_Y-HEIGHT/2,WIDTH,HEIGHT)
        cell("turn", -840,352,1369,76,16,PAPER,DARK)
        cell("back", *self.BACK,17,COAL,PAPER)
        cell("message", -840,286,830,58,16,MINT,STEEL)
        cell("effect", 310,286,530,58,16,PAPER,STEEL)
        for key in ("turn", "back", "weight", "message", "effect"):
            hud._surface(self.cells[key], "Record")
        mobile(("scale","label"),310,58,15,PAPER)
        for i in range(10):
            mobile(("scale",i),20,8)
        for state in ("installed", "preview"):
            mobile((state,"bar"),6,58)
            mobile((state,"status"),166,58,15,COAL)
            mobile((state,"name"),256,58,17)
            mobile((state,"effect"),266,58,15)
        for m in MOUNTS:
            mobile((m,"lead_border"),100,6)
            mobile((m,"stem_border"),6,100)
            mobile((m,"lead"),100,4)
            mobile((m,"stem"),4,100)
            mobile((m,"point"))
            mobile((m,"pin"))
        for m in MOUNTS:
            mobile((m,"frame"))
            mobile((m,"socket"),80,80,28)
            hud._surface(self.cells[m,"socket"], "Tray")
            self.icons[m] = hud._image(-128,-90,256,180)
            mobile((m,"label"),240,29,15,BRASS)
            mobile((m,"part"),240,44,19)
            mobile((m,"arrow"),40,62,18,BRASS)
            for key in ("label","part","arrow"):
                hud._surface(self.cells[m,key], "Record")
        # Build the longest dropdown once. It floats above all leader lines.
        mobile("menu_back",354,124)
        for i in range(max(sum(slot_for(p)==m.key for p in PARTS) for m in MOUNTS)):
            mobile(("row",i),354,60)
            self.icons[i] = hud._image(-128,-90,256,180)
            mobile(("name",i),196,30,16)
            mobile(("tag",i),90,30,13,MINT)
            mobile(("effect",i),196,30,14,BRASS)
            mobile(("mass",i),90,30,14,PAPER)

    def open(self, s, item, copy_index=0):
        self.copy_index = copy_index
        self.fit_key = fit_key(item, copy_index)
        self.item = item
        self.mounts = sockets(item)
        self.selected = self.mounts[0] if self.mounts else None
        self.menu = False
        self.clean = False
        self.comparing = False
        self.cursor = 0
        self.message = ""
        self.active = True
        hud = s.hud
        self.table = Turntable()
        self.drag_point = None
        try:
            if not self.cells:
                self._create(hud)
            hud._fit_panel(hud.pack_fit())
            self.edge = hud.CELL_W-hud.CELL_GAP
            self.table.build(s.world)
            brush = u.SlateBrush()
            brush.set_editor_property("resource_object", self.table.target)
            self.image.set_brush(brush)
            self.image.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
            self.draw(s)
            s.range_display.inspect_owned(s, self.fit_key)
        except Exception as exc:
            self.close(s)
            s.portrait.show(s)
            hud.show_terminal(s.terminal)
            s.notify("Inspection unavailable. Gear retained.")
            u.log_error(f"Armory inspection: {exc}")

    def _place(self, hud, key, x, y, w, h, base, text=" ", angle=0):
        """Move a centred widget to a logical rectangle, applying kit DPI just once."""
        index = self.cells[key]
        panel = hud.widgets[index][0]
        bw, bh = self.sizes[key]
        scale = hud._fit
        panel.set_render_scale(u.Vector2D(scale*w/bw, scale*h/bh))
        panel.set_render_translation(u.Vector2D(x*scale, y*scale))
        panel.set_render_transform_angle(angle)
        hud._shade(index, base)
        hud.set(index, text)

    def _icon(self, hud, key, part, x, y, edge):
        icon = self.icons[key]
        scale = hud._fit * (edge-6) / 256
        icon.set_render_scale(u.Vector2D(scale,scale))
        icon.set_render_translation(u.Vector2D(x*hud._fit, y*hud._fit))
        hud.picture(icon, part)

    def _draw_mount(self, s, mount, fitted, preview=False):
        hud, edge = s.hud, self.edge
        x,y = self.positions[mount].x,mount.y
        active = self.selected == mount
        color = BRASS if active else MINT if fitted else (.51,.57,.56)
        px, py = self.table.anchor(mount)
        # At high zoom a socket can leave the view. Don't pin a line to empty space.
        behind = far_side(mount, self.table.yaw, self.table.roll)
        if not behind and abs(px) < WIDTH/2-14 and CENTER_Y-HEIGHT/2+14 < py < 270:
            self.pins[mount] = (px, py)
            start = leader_elbow(self.positions[mount], edge, self.table.rows)
            dy, dx = py-start, px-x
            angle = math.degrees(math.atan2(dy,dx))
            width = 3.2 if active else 2.2
            # Dark keyline keeps the thin mint stroke visible over brushed metal.
            for suffix, ink, thickness in (("_border", COAL, width+3), ("", color, width)):
                self._place(hud,(mount,"stem"+suffix),x,(y+start)/2,thickness,start-y+thickness,ink)
                self._place(hud,(mount,"lead"+suffix),(x+px)/2,(start+py)/2,
                            math.hypot(dx,dy)+thickness,thickness,ink,angle=angle)
            self._place(hud,(mount,"point"),px,py,19,19,COAL,angle=45.)
            self._place(hud,(mount,"pin"),px,py,12,12,color,angle=45.)
        self._place(hud,(mount,"frame"),x,y,edge,edge,color)
        self._place(hud,(mount,"socket"),x,y,edge-5,edge-5,STEEL," " if fitted else "+")
        if fitted:
            self._icon(hud, mount, fitted, x,y,edge)
        name = s.run._registry.item(fitted)["display_name"] if fitted else "Empty"
        bg = STEEL if active else DARK
        left = x+edge/2+4
        title_h = edge*.44
        label = mount.key.upper() + (" / FAR SIDE" if behind else "")
        if preview:
            label += " / PREVIEW"
        self._place(hud,(mount,"label"),left+120,y+(title_h-edge)/2,240,title_h,bg,label)
        self._place(hud,(mount,"part"),left+120,y+title_h/2,240,edge-title_h,bg,name)
        self._place(hud,(mount,"arrow"),left+261,y,40,edge,(.15,.074,.018) if active else STEEL,
                    "^" if self.menu and active else "v")

    def _draw_menu(self, s, fitted):
        run, hud = s.run, s.hud
        anchor = self.positions[self.selected]
        x,y,w,_ = anchor.row(self.edge,0)
        bottom = anchor.row(self.edge,max(1,len(self.options)))[1]
        self._place(hud,"menu_back",x+w/2,(y+bottom)/2,w,bottom-y,COAL)
        for i, part in enumerate(self.options or (None,)):
            x, y, w, h = anchor.row(self.edge, i)
            y += h/2
            base = (.135,.077,.022) if self.cursor == i else DARK
            self._place(hud,("row",i),x+w/2,y,w,h,base)
            if part is None:
                self._place(hud,("name",i),x+w/2,y,218,h/2,base,"No parts in pack")
                continue
            self._icon(hud,i,part,x+33,y,56)
            info = run._registry.item(part)
            free = run._inventory.carried.quantity(part)-run.fitted_count(part)
            if part in fitted:
                tag = "REMOVE" if self.preview and self.cursor == i and not self.comparing else "FITTED"
            else:
                tag = f"{free} FREE" if free else "IN USE"
            top, bottom = y-h/4, y+h/4
            self._place(hud,("name",i),x+162,top,196,h/2,base,info["display_name"])
            self._place(hud,("tag",i),x+308,top,90,h/2,base,tag)
            self._place(hud,("effect",i),x+162,bottom,196,h/2,base,socket_effect(self.selected,(part,)))
            self._place(hud,("mass",i),x+308,bottom,90,h/2,base,f"{info['weight']*1000:.0f} g")

    def _draw_scale(self, hud, comparing_parts=False):
        label, width = scale_bar(self.table.span, self.table.zoom)
        center = 0 if comparing_parts else 150
        self._place(hud,("scale","label"),center,315,300 if comparing_parts else 312,58,DARK,label)
        for i in range(10):
            x = center + (i-4.5)*width/10
            self._place(hud,("scale",i),x,334,width/10,6,BRASS if i%2 else STEEL)

    def _comparison_strip(self, s, fitted, proposed):
        for state, left, parts, accent, visible in (
                ("installed", -840, fitted, MINT, self.comparing),
                ("preview", 154, proposed, BRASS, not self.comparing)):
            part = next((p for p in parts if slot_for(p)==self.selected.key), None)
            name = s.run._registry.item(part)["display_name"] if part else "Empty mount"
            base = STEEL if visible else DARK
            self._place(s.hud,(state,"bar"),left+3,315,6,58,accent)
            self._place(s.hud,(state,"status"),left+89,315,166,58,
                        accent if visible else (.24,.26,.25),state.upper())
            self._place(s.hud,(state,"name"),left+300,315,256,58,base,name)
            self._place(s.hud,(state,"effect"),left+553,315,266,58,base,
                        socket_effect(self.selected,parts))

    def draw(self, s):
        run, hud = s.run, s.hud
        fitted = run.fittings.get(self.fit_key, ())
        candidate = self.options[self.cursor] if self.menu and self.options and self.preview else None
        proposed = preview_parts(run, fitted, candidate)
        self.comparing = proposed != fitted and "SpaceBar" in s.held
        comparing = self.comparing
        shown = fitted if comparing else proposed
        other = proposed if comparing else fitted
        alternates = tuple(PARTS[p] for p in other if p not in shown and PARTS[p] in self.table.mesh_bounds)
        models = list(MESHES[self.item]) + [PARTS[p] for p in shown]
        rows = max(1, len(self.options)) if self.menu and not self.clean else 0
        self.table.load(s.world, models, PROFILES.get(self.item), alternates,
                        clean=self.clean or not self.mounts, rows=rows)
        self.table.select(None if self.clean and not self.menu else self.selected)
        self.positions = selector_positions(self.mounts, self.table.yaw)
        info = run._registry.item(self.item)
        for key,index in self.cells.items():
            if isinstance(key, tuple):
                hud.set(index,"")
        for icon in self.icons.values():
            hud.picture(icon,None)
        hud.set(self.cells["mat"], " ")
        copies = run._inventory.carried.quantity(self.item)
        selector = f"J  <   {self.copy_index+1} / {copies}   >  K"
        hud.set(self.cells["id"], selector if copies > 1 else "FIELD   /   FITTING")
        self._draw_scale(hud, proposed != fitted)
        title = info["display_name"].upper()
        if copies > 1:
            title += f"   /   #{self.copy_index+1}"
        hud.set(self.cells["title"], title)
        hud.set(self.cells["weight"], assembly_label(run._registry,self.item,fitted,shown,len(self.mounts)))
        self.pins = {}
        if not self.clean:
            for m in self.mounts:
                part = next((p for p in shown if slot_for(p)==m.key), None)
                self._draw_mount(s,m,part,shown != fitted and m == self.selected)
        if self.menu and not self.clean:
            self._draw_menu(s,fitted)
        else:
            hud.set(self.cells["menu_back"],"")
        zoom = "Full view" if self.table.zoom else "Zoom to mount" if self.mounts else "Zoom"
        keys = f"Drag to turn    [ ] Tilt    V Flip    RMB {zoom}"
        if self.mounts:
            keys += ("        UP / DOWN   Select        F   Preview        ESC   Cancel" if self.menu
                     else "        UP / DOWN   Mount        F or click diamond   Parts")
            if self.menu and not self.options:
                keys = "No compatible parts in pack        ESC   Close"
        hint = ""
        if not self.mounts:
            hint = "Fixed equipment. No available mounts."
        elif s.combat.field.reloading:
            hint = "Wait for reload."
        elif run._inventory.carried.quantity(self.item)>1:
            hint = f"Copy #{self.copy_index+1} / Changes apply only to this weapon."
        elif not (run.active or run.in_office):
            hint = "Station workbench   /   Confirm to save to your kit."
        if proposed != fitted:
            if comparing:
                keys = f"Release {s.jump_key} to resume fitting        ESC   Cancel"
            else:
                action = "Remove" if candidate in fitted else "Fit"
                keys = f"Hold {s.jump_key}   Compare        Up / Down   Select        F   {action}        ESC   Cancel"
        elif self.menu and self.options and not s.combat.field.reloading:
            focused = self.options[self.cursor]
            if focused not in fitted and run.fitted_count(focused) >= run._inventory.carried.quantity(focused):
                owners = list(run.attachment_owners(focused).values())
                if owners:
                    extra = f" +{len(owners)-1}" if len(owners)>1 else ""
                    hint = f"IN USE   /   {owners[0]}{extra}   /   Remove there first"
                    keys = "UP / DOWN   Select        ESC   Cancel"
        if not hint and self.selected:
            part = next((p for p in shown if slot_for(p)==self.selected.key), None)
            name = run._registry.item(part)["display_name"] if part else "Empty mount"
            hint = f"{self.selected.key.upper()}   /   {name}"
        if proposed != fitted:
            hud.set(self.cells["message"], "")
            hud.set(self.cells["effect"], "")
            self._comparison_strip(s, fitted, proposed)
        else:
            hud.set(self.cells["message"],self.message or hint)
            effect = mount_effect(self.selected,fitted,shown) if self.selected else "Fixed assembly"
            hud.set(self.cells["effect"], effect)
        if self.clean:
            keys = "H   Show mounts      Drag to turn      [ ] Tilt      V Flip      RMB " + zoom
            if comparing:
                keys = f"H   Show mounts      Release {s.jump_key} to resume fitting"
            elif proposed != fitted:
                keys += f"      Hold {s.jump_key}   Compare"
        if self.table.clean and not self.menu:
            keys = "Drag to turn    [ ] Tilt    V Flip    RMB "
            keys += "Full view    Shift + drag to pan" if self.table.zoom else "3x detail"
            if self.mounts:
                keys += "    H Show mounts"
        elif self.mounts:
            keys += "      H   Hide mounts"
        hud.set(self.cells["turn"],keys)
        hud.set(self.cells["back"],"Q     /     BACK TO PACK")

    def _toggle(self, s, mount):
        self.menu = not (self.menu and self.selected == mount)
        self.selected = mount
        self.options = choices(s.run,self.item,mount)
        self.preview = False
        self.last_mouse = s.hud._mouse()
        self.cursor = 0
        self.message = ""
        self.draw(s)

    def _choose(self, s, row, *, keyboard=False):
        if not self.options or self.comparing:
            return
        part = self.options[row]
        fitted = part in s.run.fittings.get(self.fit_key, ())
        if s.combat.field.reloading:
            self.message = "Wait for reload."
        elif ((keyboard and not self.preview) or
              (not fitted and s.run.fitted_count(part) >= s.run._inventory.carried.quantity(part))):
            # Pointer exit restores the installed model but retains the row.
            # Reveal that row's effect before accepting a keyboard commit.
            self.cursor = row
            self.preview = True
            self.draw(s)
            return
        else:
            self.message = s.run.fit_at_bench(self.fit_key,part,not fitted)
        self.menu = False
        self.draw(s)

    def _cycle_copy(self, s, step):
        """Change the inspected pack row, never the active firearm or its reservations."""
        count = s.run._inventory.carried.quantity(self.item)
        if count < 2:
            return
        number = (self.copy_index + step) % count
        grid = s.terminal.layout
        index = next((i for i, row in enumerate(grid.cells)
                      if row and row.key == self.item and row.copy_index == number), None)
        if index is None:
            return
        grid.select(index)
        self.copy_index = s.terminal.inspect_copy = number
        self.fit_key = fit_key(self.item, number)
        self.menu = self.preview = False
        self.drag_point = None
        self.message = ""
        self.draw(s)
        s.range_display.inspect_owned(s, self.fit_key)

    def click(self, s, point):
        if contains(self.BACK,point):
            return False
        if self.comparing:
            return True
        if contains(self.COPY_SELECTOR, point):
            x, _, width, _ = self.COPY_SELECTOR
            self._cycle_copy(s, -1 if point[0] < x+width/2 else 1)
            return True
        if self.clean:
            if not self.comparing and contains((-WIDTH/2,CENTER_Y-HEIGHT/2,WIDTH,HEIGHT),point):
                self.drag_point = point
            return True
        if self.menu:
            for i in range(len(self.options)):
                if contains(self.positions[self.selected].row(self.edge,i),point):
                    self._choose(s,i)
                    return True
        for m in self.mounts:
            if contains(self.positions[m].selector(self.edge),point):
                self._toggle(s,m)
                return True
        if mount := pin_at(self.pins, point):
            self._toggle(s, mount)
            return True
        if not self.comparing and contains((-WIDTH/2, CENTER_Y-HEIGHT/2, WIDTH, HEIGHT), point):
            self.drag_point = point
        self.menu = False
        self.draw(s)
        return True

    def update(self, s, pressed):
        hud = s.hud
        self.table.settle()
        if hud.pack_fit() != hud._fit:
            hud._fit_panel(hud.pack_fit())
            self.draw(s)
        if "Q" in pressed:
            return False
        if self.mounts and ("H" in pressed or (self.clean and pressed.intersection(("Escape","BackSpace")))):
            # Freeze the proposed assembly; never apply an invisible menu action.
            self.clean = not self.clean
            if not self.menu:
                self.table.zoom = False
            self.drag_point = None
            self.last_mouse = hud._mouse()
            self.draw(s)
            return True
        if pressed.intersection(("Escape","BackSpace")):
            if not self.menu:
                return False
            self.menu = False
            self.draw(s)
        # Only redraw on the key edges. Never commit a hidden preview.
        if self.menu and ("SpaceBar" in pressed or (self.comparing and "SpaceBar" not in s.held)):
            # Ignore pointer travel during comparison, including the release frame.
            self.last_mouse = hud._mouse()
            self.drag_point = None
            self.draw(s)
        if self.comparing:
            return True
        step = ("K" in pressed) - ("J" in pressed)
        if step:
            self._cycle_copy(s, step)
            return True
        if "LeftMouseButton" in pressed and (point := hud._mouse()):
            return self.click(s,point)
        if self.drag_point is not None:
            point = hud._mouse()
            if "LeftMouseButton" not in s.held or not point:
                self.drag_point = None
            elif point != self.drag_point:
                x, y = self.drag_point
                self.drag_point = point
                self._drag(s, point[0]-x, point[1]-y)
                return True
        if self.menu and not self.clean and (point := hud._mouse()) and point != self.last_mouse:
            self.last_mouse = point
            hovered = next((i for i in range(len(self.options))
                            if contains(self.positions[self.selected].row(self.edge,i),point)), None)
            if self.preview != (hovered is not None) or (hovered is not None and hovered != self.cursor):
                self.preview = hovered is not None
                if self.preview:
                    self.cursor = hovered
                self.draw(s)
        delta = ("Down" in pressed) - ("Up" in pressed)
        if self.mounts and not self.clean and delta:
            if self.menu:
                self.preview = True
                self.cursor = (self.cursor+delta) % max(1,len(self.options))
            else:
                self.selected = self.mounts[(self.mounts.index(self.selected)+delta)%len(self.mounts)]
                self.message = ""
            self.draw(s)
        if self.mounts and not self.clean and pressed.intersection(("F","Enter")):
            if self.menu:
                self._choose(s,self.cursor,keyboard=True)
            else:
                self._toggle(s,self.selected)
        turn = ("Right" in pressed) - ("Left" in pressed)
        tilt = ("RightBracket" in pressed) - ("LeftBracket" in pressed)
        if not self.comparing and "V" in pressed:
            # Snap to the opposite broadside, even after a tilted free rotation.
            opposite = 90 if self.table.yaw % 360 >= 180 else 270
            self.drag_point = None
            self.table.zoom = False
            self._turn(s, opposite-self.table.yaw, -self.table.roll)
        elif (not self.comparing and "RightMouseButton" in pressed and not self.table.zoom
              and far_side(self.table.focus, self.table.yaw, self.table.roll)):
            self.table.zoom = True
            self._turn(s, 270-self.table.yaw, -self.table.roll)
        elif not self.comparing and (turn or tilt or "RightMouseButton" in pressed):
            self.table.zoom ^= "RightMouseButton" in pressed
            self._turn(s, turn*15, tilt*15)
        return True

    def _drag(self, s, dx, dy):
        if self.table.clean and self.table.zoom and not self.menu and s.held.intersection(("LeftShift","RightShift")):
            x, y = self.table.pan
            self.table.pan = (x+dx, y+dy)
            self.table.render()
            self.draw(s)
        else:
            self._turn(s, dx*.32, dy*.32)

    def _turn(self, s, yaw, roll):
        self.table.yaw = (self.table.yaw + yaw) % 360
        self.table.roll = max(-90, min(90, self.table.roll + roll))
        self.table.render()
        self.draw(s)

    def close(self, s):
        if not self.active:
            return
        self.active = False
        for index in self.cells.values():
            s.hud.set(index, "")
        for icon in self.icons.values():
            s.hud.picture(icon,None)
        if hasattr(self, "image"):
            self.image.set_visibility(u.SlateVisibility.COLLAPSED)
            self.image.set_brush(u.SlateBrush())
        self.table.release()
        self.table = None
