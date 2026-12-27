"""Offline -LDMakeCards PIE drill. No viewport sizing or HUD changes required."""
from pathlib import Path
import re
from struct import pack, unpack_from
from tempfile import TemporaryDirectory
import zlib

import unreal as u

from operator_roster import ROSTER
from unreal_play_review import controls, warmup


SIZE = 512
_PNG = b"\x89PNG\r\n\x1a\n"


def sources():
    """Use the same stable, case-insensitive asset names in both editor passes."""
    keys = [person.key for person in ROSTER]
    if (len(set(keys)) != 25 or len(keys) != 25 or
            not all(re.fullmatch(r"[a-z][a-z0-9_]*", key) for key in keys)):
        raise ValueError("Expected 25 distinct lowercase roster keys")
    saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    return [saved / "RosterCards" / f"T_LD_Card_{key}.png" for key in keys]


def _chunk(kind, data):
    return pack(">I", len(data)) + kind + data + pack(">I", zlib.crc32(kind+data))


def card_png(raw):
    """Check the render export and drop any scene-alpha channel, not its RGB."""
    if not raw.startswith(_PNG):
        raise ValueError("Missing roster PNG signature")
    offset, pixels = len(_PNG), bytearray()
    header = None
    while offset+12 <= len(raw):
        length, kind = unpack_from(">I4s", raw, offset)
        end = offset+8+length
        if end+4 > len(raw) or zlib.crc32(raw[offset+4:end]) != unpack_from(">I", raw, end)[0]:
            raise ValueError("Damaged roster PNG")
        data = raw[offset+8:end]
        offset = end+4
        if kind == b"IHDR":
            header = data
        elif kind == b"IDAT":
            pixels.extend(data)
        elif kind == b"IEND":
            break
    else:
        raise ValueError("Incomplete roster PNG")
    if header not in (pack(">IIBBBBB", SIZE, SIZE, 8, mode, 0, 0, 0) for mode in (2, 6)):
        raise ValueError("Expected a 512x512 non-interlaced RGB8 or RGBA8 card")
    rgba = header[9] == 6
    pitch = 1 + SIZE*(4 if rgba else 3)
    rows = zlib.decompress(pixels)
    if len(rows) != pitch*SIZE:
        raise ValueError("Unexpected card pixel count")
    # PNG filters reference only the same channel of neighbouring pixels.
    # Removing every fourth sample keeps Sub/Up/Average/Paeth deltas valid.
    rgb = bytearray()
    for start in range(0, len(rows), pitch):
        row = bytearray(rows[start:start+pitch])
        if row[0] > 4:
            raise ValueError("Invalid PNG scanline filter")
        if rgba:
            del row[4::4]
        rgb.extend(row)
    encoded = zlib.compress(rgb, 3)
    if len(encoded) < 8192:
        raise ValueError("Empty or featureless card; check the renderer and fitting bay")
    return (_PNG + _chunk(b"IHDR", pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + _chunk(b"IDAT", encoded) + _chunk(b"IEND", b""))


def _camera(s):
    # Like KitPortrait, capture the actual scene without viewport UI or a camera cut.
    call = u.get_default_object(u.GameplayStatics).call_method
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    at = u.Transform(location=s.operator.camera.get_actor_location())
    actor = call("BeginDeferredActorSpawnFromClass", (
        s.world, u.SceneCapture2D.static_class(), at,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
    call("FinishSpawningActor", (actor, at, scale))
    return actor


def capture(s, command, place, check):
    """Called via yield from capture(s, command, place, check) in the PIE harness."""
    paths = sources()
    directory = paths[0].parent
    directory.mkdir(parents=True, exist_ok=True)
    settle, _, press, _ = controls(s, command, "ROSTER")
    yield from warmup(s, command, check)
    view = s.operator
    check(not s.run.active and not view.active, "roster capture starts outside the fitting view")
    yield from press("O")
    check(view.active, "roster fitting view opened")
    actor = _camera(s)
    paused = {}
    try:
        camera = actor.get_component_by_class(u.SceneCaptureComponent2D)
        target = u.RenderingLibrary.create_render_target2d(
            s.world, SIZE, SIZE, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
        post = camera.get_editor_property("post_process_settings")
        post.set_editor_properties(dict(override_motion_blur_amount=True, motion_blur_amount=0.,
                                        override_film_grain_intensity=True, film_grain_intensity=0.))
        camera.set_editor_properties(dict(
            texture_target=target, post_process_settings=post,
            capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR, fov_angle=26.,
            capture_every_frame=True, capture_on_movement=False, always_persist_rendering_state=True,
            post_process_blend_weight=1.))
        with TemporaryDirectory(prefix="capture-", dir=directory) as stage:
            seen = set()
            for i, (person, path) in enumerate(zip(ROSTER, paths)):
                view.angle = -8.
                view.preview(s, i)
                # The LDR capture has an independent exposure history from the fitting camera.
                view.fill.set_intensity(390. if person.role == "Worker" else 50.)
                view.angle = -8.
                mesh = view.models[view.index].get_component_by_class(u.SkeletalMeshComponent)
                if mesh not in paused:
                    paused[mesh] = mesh.get_position(), mesh.get_play_rate()
                # Single-node idle clips start eyes-open. Keep time off both blinks.
                mesh.set_play_rate(0.)
                mesh.set_position(.12, False)
                yield from settle(.20)
                head = mesh.get_socket_location("attach_headset")
                front = mesh.get_socket_location("attach_visor")
                scale = person.look.scale
                if not view.active or (front-head).length() < 5.:
                    raise RuntimeError("Missing live head anchors: " + person.key)
                # Local camera looks along +X. Frame ~50 cm at face depth,
                # with the eyes above centre and room for the fitted groom.
                face = head + (front-head)*.60
                location = u.Vector(face.x-94*scale, face.y, head.z-5*scale)
                actor.set_actor_location(location, False, True)
                yield from settle(1.10 if not i else .55)
                staged = Path(stage) / path.name
                for _ in range(4):
                    u.RenderingLibrary.export_render_target(s.world, target, stage, path.name)
                    image = card_png(staged.read_bytes())
                    if image not in seen:
                        break
                    yield from settle(.45)
                else:
                    raise RuntimeError("Repeated roster frame: " + person.key)
                seen.add(image)
                staged.write_bytes(image)
                u.log(f"LD: ROSTER CARD {i+1:02d} {person.key} {person.name} / {person.role}")
            for path in paths:
                (Path(stage) / path.name).replace(path)
    finally:
        actor.destroy_actor()
        for mesh, (position, rate) in paused.items():
            mesh.set_position(position, False)
            mesh.set_play_rate(rate)
    yield from press("O")
    check(not view.active, "roster fitting view closed")
    u.log("LD: ROSTER CARDS READY " + str(directory))
