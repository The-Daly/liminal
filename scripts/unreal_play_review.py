"""Shared viewport input, frame waits and PNG capture for rendered PIE drills."""
from time import monotonic
from pathlib import Path
from tempfile import mkdtemp

import unreal as u


def controls(s, command, label):
    root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    review = Path(mkdtemp(prefix=label.title()+"Review-", dir=root))
    u.log(f"LD: {label} REVIEW " + str(review))

    def settle(seconds=.3):
        end = s.time + seconds
        while s.time < end:
            yield

    def input_state(key, down):
        # Slate can tick repeatedly before the next PIE input sample.
        command(f"Input.+key {key} 1" if down else f"Input.-key {key}")
        deadline = monotonic() + 4
        while (key in s.held) != down:
            if monotonic() >= deadline:
                raise AssertionError(f"Input timeout: {key}, down={down}, held={s.held}, depth={s.layer}")
            yield

    def press(key):
        yield from input_state(key, True)
        yield from input_state(key, False)
        # Keep successive clicks outside the editor's double-click window.
        yield from settle(.38)

    def photo(name, *, show_ui=True, immediate=False):
        # Cold mesh and shader builds can consume the entire settle interval
        # in one tick. Let the camera and temporal history advance as well.
        if not immediate:
            for _ in range(8):
                yield
            yield from settle(.45)
        shots = root / "Screenshots" / "WindowsEditor"
        before = set(shots.glob("ScreenShot*.png"))
        command("Shot ShowUI" if show_ui else "Shot")
        for _ in range(150):
            yield
            latest = set(shots.glob("ScreenShot*.png")) - before
            if not latest:
                continue
            assert len(latest) == 1
            try:
                data = latest.pop().read_bytes()
            except PermissionError:
                continue
            if data.endswith(b"IEND\xaeB`\x82"):
                (review / (name+".png")).write_bytes(data)
                u.log(f"LD: {label} CAPTURE " + name)
                return
        raise TimeoutError("Missing " + name)

    return settle, input_state, press, photo


def warmup(s, command, check):
    command("r.ScreenPercentage 100")
    # During PIE startup a single Slate tick can span the whole warmup time.
    for _ in range(45):
        yield
    if "-AudioMixer" in u.SystemLibrary.get_command_line():
        check(s.combat.sound.office and s.combat.sound.office.is_playing(), "audio mixer playing hum")
