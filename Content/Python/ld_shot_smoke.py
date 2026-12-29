"""Small world-space wisps, reused across the entire field kit."""
from math import sin
import unreal as u
from ld_office_traces import _spawn
from shot_motion import smoke_curl, smoke_profile, wisp


class Smoke:
    def __init__(self, world):
        self.world = world
        # Register the fixed pool before combat, not during the first shot.
        self.plane = u.load_asset("/Engine/BasicShapes/Plane")
        self.material = u.load_asset("/Game/Expedition/M_LD_MuzzleSmoke")
        self.pool = [self._card() for _ in range(10)]
        self.cursor = 0
        self.pending = False

    def _card(self):
        obj = _spawn(self.world, u.Vector())
        obj.set_actor_hidden_in_game(True)
        mesh = obj.get_component_by_class(u.StaticMeshComponent)
        mesh.set_mobility(u.ComponentMobility.MOVABLE)
        mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        mesh.set_cast_shadow(False)
        mesh.set_static_mesh(self.plane)
        mat = mesh.create_dynamic_material_instance(0,self.material)
        mat.set_vector_parameter_value("Tint",u.LinearColor(21.,23.,25.,1.))
        return obj, mat, None

    def emit(self, at, rotation, quiet, shot, item, aim):
        lifetime, density = smoke_profile(item, quiet, aim)
        forward = u.MathLibrary.get_forward_vector(rotation)
        lateral = u.MathLibrary.get_right_vector(rotation)
        for i in range(2):
            obj, mat, _ = self.pool[self.cursor]
            obj.set_actor_hidden_in_game(False)
            drift = forward*(6+11*i)+lateral*(5*sin(shot+i*3))
            # The faster strand disperses first; leave a faint trailing curl.
            state = (at, drift, lateral, 0., lifetime + .08*(1-i), i == 0, density*(.68 if not i else 1.))
            self.pool[self.cursor] = obj,mat,state
            self.cursor = (self.cursor+1)%len(self.pool)

    def tick(self, dt, camera):
        for index,(obj,mat,state) in enumerate(self.pool):
            if state is None:
                continue
            at, drift, lateral, age, duration, trailing, density = state
            age += dt
            t = age/duration
            if t >= 1:
                obj.set_actor_hidden_in_game(True)
                self.pool[index] = obj,mat,None
                continue
            travel, rise, size, opacity = wisp(t, trailing)
            pos = at + drift*travel + lateral*smoke_curl(t,trailing) + u.Vector(0,0,rise)
            facing = u.MathLibrary.make_rot_from_z(camera.get_camera_location()-pos)
            obj.set_actor_location_and_rotation(pos,facing,False,True)
            obj.set_actor_scale3d(u.Vector(size,size*1.2,1))
            mat.set_scalar_parameter_value("Age",t)
            mat.set_scalar_parameter_value("Density",density*opacity)
            self.pool[index] = obj,mat,(at,drift,lateral,age,duration,trailing,density)
