"""Small world-space wisps, reused across the entire field kit."""
from math import sin
import unreal as u
from ld_office_traces import _spawn
from shot_motion import smoke_profile


class Smoke:
    def __init__(self, world):
        self.world = world
        self.pool = []
        self.cursor = 0
        self.pending = False

    def _card(self, at):
        obj = _spawn(self.world, at)
        mesh = obj.get_component_by_class(u.StaticMeshComponent)
        mesh.set_mobility(u.ComponentMobility.MOVABLE)
        mesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        mesh.set_cast_shadow(False)
        mesh.set_static_mesh(u.load_asset("/Engine/BasicShapes/Plane"))
        mat = mesh.create_dynamic_material_instance(0,u.load_asset("/Game/Expedition/M_LD_MuzzleSmoke"))
        mat.set_vector_parameter_value("Tint",u.LinearColor(10.,10.5,11.,1.))
        return obj, mat, None

    def emit(self, at, rotation, quiet, shot, item, aim):
        lifetime, density = smoke_profile(item, quiet, aim)
        forward = u.MathLibrary.get_forward_vector(rotation)
        lateral = u.MathLibrary.get_right_vector(rotation)
        for i in range(2):
            if self.cursor == len(self.pool):
                self.pool.append(self._card(at))
            obj, mat, _ = self.pool[self.cursor]
            obj.set_actor_hidden_in_game(False)
            drift = forward*(9+6*i)+lateral*(4*sin(shot+i*3))
            # The faster strand disperses first; leave a faint trailing curl.
            state = (at, drift, 0., lifetime + .08*(1-i), density*(.68 if not i else 1.))
            self.pool[self.cursor] = obj,mat,state
            self.cursor = (self.cursor+1)%10

    def tick(self, dt, camera):
        for index,(obj,mat,state) in enumerate(self.pool):
            if state is None:
                continue
            at, drift, age, duration, density = state
            age += dt
            t = age/duration
            if t >= 1:
                obj.set_actor_hidden_in_game(True)
                self.pool[index] = obj,mat,None
                continue
            pos = at+drift*(t*(2-t))+u.Vector(0,0,28*t+4*t*t)
            facing = u.MathLibrary.make_rot_from_z(camera.get_camera_location()-pos)
            obj.set_actor_location_and_rotation(pos,facing,False,True)
            size = .078+.29*t
            obj.set_actor_scale3d(u.Vector(size,size*1.2,1))
            mat.set_scalar_parameter_value("Age",t)
            mat.set_scalar_parameter_value("Density",density*(1-t)**1.5)
            self.pool[index] = obj,mat,(at,drift,age,duration,density)
