"""PIE only. Drive a possessed ACharacter with input, never move its transform."""
from pathlib import Path
import math
import sys
import time
import traceback
import unreal as u

sys.path.insert(0,str(Path(__file__).parent))
import court

level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
manual = '-CourtManual' in u.SystemLibrary.get_command_line()
saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
shots = saved/'Screenshots'/'WindowsEditor'
gallery = saved/'CourtViews'
views = {0:('office',0,0), 2:('edge',39,-4), 4:('back',180,0), 7:('service',0,-4),
         8:('balcony',0,5), 9:('descent',15,-12), 12:('court',0,27),
         13:('reverse',180,10), 16:('gallery',-72,-6), 15:('return',180,8)}

def pause(seconds):
    end = time.monotonic()+seconds
    while time.monotonic()<end:
        yield

def capture(pc,name,yaw,pitch):
    pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
    yield from pause(1.1)
    previous = set(shots.glob('*.png'))
    u.SystemLibrary.execute_console_command(pc,'Shot',pc)
    end = time.monotonic()+10
    while time.monotonic()<end:
        yield
        for file in set(shots.glob('*.png'))-previous:
            data = file.read_bytes()
            if data.endswith(b'IEND\xaeB`\x82'):
                (gallery/(name+'.png')).write_bytes(data)
                u.log(f'L188 VIEW {name} {u.GameplayStatics.get_player_camera_manager(pc,0).get_camera_location()}')
                return
    raise TimeoutError(name)

def walk():
    while not editor.get_game_world():
        yield
    world = editor.get_game_world()
    assert 'L188_Courtyard' in world.get_name()
    yield from pause(1)
    pc = u.GameplayStatics.get_player_controller(world,0)
    pawn = u.GameplayStatics.get_player_pawn(world,0)
    u.log(f'L188 pawn {pawn} at {pawn.get_actor_location()}')
    assert isinstance(pawn,u.Character)
    move = pawn.character_movement
    move.max_walk_speed = 300
    keys = []
    for name in 'WSDA':
        k = u.Key()
        k.set_editor_property('key_name',name)
        keys.append(k)
    while manual and editor.get_game_world():
        dx,dy = pc.get_input_mouse_delta()
        r = pc.get_control_rotation()
        yaw = r.yaw+dx*.15
        pitch = (r.pitch+180)%360-180
        pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=max(-85,min(85,pitch+dy*.15))))
        for key,angle in zip(keys,(0,180,90,-90)):
            if pc.is_input_key_down(key):
                a = math.radians(yaw+angle)
                pawn.add_movement_input(u.Vector(math.cos(a),math.sin(a),0),1)
        yield
    if manual:
        return
    pc.get_input_mouse_delta()
    pc.is_input_key_down(keys[0])
    gallery.mkdir(exist_ok=True)
    u.SystemLibrary.execute_console_command(pc,'r.ScreenPercentage 100',pc)
    last = pawn.get_actor_location()
    last_time = u.GameplayStatics.get_time_seconds(world)
    for lap,route in enumerate((court.ROUTE,court.ROUTE[::-1])):
        for i,(x,y,z) in enumerate(route):
            limit = time.monotonic()+18
            while True:
                pos = pawn.get_actor_location()
                now = u.GameplayStatics.get_time_seconds(world)
                # Shot can stall a frame. Bound travel by elapsed game time.
                assert math.hypot(pos.x-last.x,pos.y-last.y)<=300*(now-last_time)+10, (last,pos)
                last_time = now
                last = pos
                dx,dy = x-pos.x,y-pos.y
                distance = math.hypot(dx,dy)
                if distance<21:
                    break
                if time.monotonic()>limit:
                    raise TimeoutError(f'{lap}/{i} blocked at {pos}')
                pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(dy,dx))))
                move.max_walk_speed = min(300,max(80,distance*3))
                pawn.add_movement_input(u.Vector(dx/distance,dy/distance,0),1)
                yield
            yield from pause(.13)
            pos = pawn.get_actor_location()
            u.log(f'L188 WALK {lap}/{i} {pos} {move.movement_mode}')
            assert abs(pos.z-z-90)<10 and move.movement_mode==u.MovementMode.MOVE_WALKING
            assert math.hypot(x-pos.x,y-pos.y)<38
            if lap==0 and i in views:
                yield from capture(pc,*views[i])
                yield from pause(.25)
        u.log(f'L188 LOOP {lap} complete')
    u.log('L188 PASS both directions')

def tick(dt):
    try:
        if not manual and time.monotonic()>deadline:
            raise TimeoutError('PIE')
        next(run)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)

assert editor.get_editor_world().get_name()=='L188_Courtyard'
# The legacy menu captures move/look in ANY non-expedition PIE world.
# Detach its two callbacks in this disposable editor process only.
import ld_menu_runtime
import ld_playable_loop_runtime
for adapter in (ld_menu_runtime,ld_playable_loop_runtime):
    if adapter._callback_handle is not None:
        u.unregister_slate_post_tick_callback(adapter._callback_handle)
run = walk()
deadline = time.monotonic()+300
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
level.editor_request_begin_play()
