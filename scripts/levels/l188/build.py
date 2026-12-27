"""Bake only the isolated map and its native walking game mode."""
from collections import defaultdict
from pathlib import Path
import sys
import unreal as u

sys.path.insert(0, str(Path(__file__).parent))
import court

root = court.MAP.rsplit('/',1)[0]
assets = u.EditorAssetLibrary
world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)

def spawn(cls, name, xyz=(0,0,0)):
    actor = actors.spawn_actor_from_class(cls,u.Vector(*xyz))
    actor.set_actor_label(name)
    return actor

mode = root+'/BP_CourtMode'
if not assets.does_asset_exist(mode):
    factory = u.BlueprintFactory()
    factory.set_editor_property('parent_class',u.GameModeBase)
    bp = u.AssetToolsHelpers.get_asset_tools().create_asset('BP_CourtMode',root,u.Blueprint,factory)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    u.get_default_object(bp.generated_class()).set_editor_property('default_pawn_class',u.Character)
    assert assets.save_loaded_asset(bp,False)
world.get_world_settings().set_editor_property('default_game_mode',assets.load_blueprint_class(mode))
spawn(u.PlayerStart,'Office',(-2280,0,455))
groups = defaultdict(list)
for m,x,y,z,w,d,h,solid,yaw,pitch in court.layout():
    groups[m,solid].append(u.Transform(location=[x,y,z],rotation=u.Rotator(yaw=yaw,pitch=pitch),
                                       scale=[w/100,d/100,h/100]))
mesh = u.load_asset('/Engine/BasicShapes/Cube')
kind = assets.load_blueprint_class('/Game/Expedition/BP_HallBatch')
for (m,solid),items in groups.items():
    prefix = 'Surfaces/M_Halls_' if m in ('carpet','wallpaper','acoustic') else 'M_Station_'
    mat = assets.load_asset('/Game/Expedition/'+prefix+m)
    assert mat,m
    actor = spawn(kind,m+('_structure' if solid else '_finish'))
    component = actor.get_component_by_class(u.InstancedStaticMeshComponent)
    component.set_static_mesh(mesh)
    component.set_material(0,mat)
    component.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    component.add_instances(items,False,True,False)
    assert component.get_instance_count()==len(items)
for x,y,z,power,radius in court.LIGHTS:
    bulb = spawn(u.PointLight,'Indirect',(x,y,z)).get_component_by_class(u.PointLightComponent)
    bulb.set_mobility(u.ComponentMobility.MOVABLE)
    bulb.set_cast_shadows(False)
    bulb.set_light_color(u.LinearColor(.89,1,.92,1) if x<0 else u.LinearColor(1,.94,.83,1))
    bulb.set_editor_properties(dict(intensity_units=u.LightUnits.CANDELAS,intensity=power,
        attenuation_radius=radius,source_radius=60,specular_scale=.1))
grade = spawn(u.PostProcessVolume,'Court exposure')
grade.set_editor_property('unbound',True)
settings = grade.get_editor_property('settings')
for key,val in dict(auto_exposure_min_brightness=3.,auto_exposure_max_brightness=3.,
                    auto_exposure_bias=0.,bloom_intensity=.45,vignette_intensity=.38).items():
    settings.set_editor_property('override_'+key,True)
    settings.set_editor_property(key,val)
grade.set_editor_property('settings',settings)
actors.set_selected_level_actors([])
assert u.EditorLoadingAndSavingUtils.save_map(world,court.MAP)
u.log(f'L188 BUILT {court.MAP} {len(court.layout())} instances')
