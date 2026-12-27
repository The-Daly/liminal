"""Render the wearer's fitting-bay model without switching the player's camera."""
import unreal as u

from expedition_scene import FITTING


class KitPortrait:
    def __init__(self):
        self.capture = None
        self.open = False
        self.failed = False

    def _create(self, s):
        # Restrict the additional render pass to the time the pack is visible.
        call = u.get_default_object(u.GameplayStatics).call_method
        scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
        at = u.Transform(location=s.operator.camera.get_actor_location())
        self.actor = call("BeginDeferredActorSpawnFromClass", (
            s.world, u.SceneCapture2D.static_class(), at,
            u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
        call("FinishSpawningActor", (self.actor, at, scale))
        self.capture = self.actor.get_component_by_class(u.SceneCaptureComponent2D)
        # The small portrait needs a clean silhouette, not screen-space film grain.
        post = self.capture.get_editor_property("post_process_settings")
        post.set_editor_properties(dict(override_motion_blur_amount=True, motion_blur_amount=0.,
                                        override_film_grain_intensity=True, film_grain_intensity=0.))
        self.capture.set_editor_properties(dict(
            post_process_settings=post,
            capture_every_frame=False, capture_on_movement=False,
            capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,
            fov_angle=26., always_persist_rendering_state=False))

    def show(self, s):
        if self.failed or self.open:
            return
        try:
            if self.capture is None:
                self._create(s)
            view = s.operator
            view.index = view.equipped_index(s)
            self.open = True
            view.dress(s)
            actor = view.models[view.index]
            actor.set_actor_hidden_in_game(False)
            actor.set_actor_rotation(u.Rotator(yaw=-23), False)
            x, y = FITTING
            height = s.run.look.scale
            self.actor.set_actor_location(u.Vector(100*x-345*height, 100*y, 96*height), False, True)
            target = u.RenderingLibrary.create_render_target2d(
                s.world, 448, 640, u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
            if target is None:
                raise RuntimeError("Could not allocate kit portrait")
            s.hud.operator_portrait = target
            self.capture.set_editor_properties(dict(texture_target=target, capture_every_frame=True))
        except Exception as exc:
            self.failed = True
            self.hide(s)
            u.log_warning(f"Kit portrait unavailable: {exc}")

    def hide(self, s):
        if self.open:
            self.open = False
            # Keep the single actor, not a hidden frame history or GPU target.
            self.capture.set_editor_properties(dict(capture_every_frame=False, texture_target=None))
            target = s.hud.operator_portrait
            s.hud.clear_portrait()
            if target is not None:
                u.RenderingLibrary.release_render_target2d(target)
            s.operator.clear_parts()
            s.operator.models[s.operator.index].set_actor_hidden_in_game(True)
