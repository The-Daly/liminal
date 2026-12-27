"""View-dependent returns for the underside of Level 0 drops. No geometry above the ceiling."""
from pathlib import Path

import unreal as u

import threshold
from unreal_expedition_media import ASSETS, LIB, ROOT, TOOLS


def _unlit(name):
    path = ROOT + "/" + name
    if ASSETS.does_asset_exist(path):
        mat = ASSETS.load_asset(path)
        LIB.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name, ROOT, u.Material, u.MaterialFactoryNew())
    mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_UNLIT)
    LIB.set_material_usage(mat, u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    return mat


def glazing():
    mat = _unlit("M_Threshold_Glazing")
    mat.set_editor_property("blend_mode", u.BlendMode.BLEND_TRANSLUCENT)
    tint = LIB.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -600, -100)
    tint.set_editor_property("constant", u.LinearColor(.17,.2,.185,1))
    edge = LIB.create_material_expression(mat, u.MaterialExpressionFresnel, -600, 110)
    LIB.connect_material_property(tint, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    LIB.connect_material_property(edge, "", u.MaterialProperty.MP_OPACITY)
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat, False):
        raise RuntimeError("Cannot save reception glazing")
    return mat


def material():
    mat = _unlit("M_Threshold_Well")

    def node(cls, x, y, **properties):
        result = LIB.create_material_expression(mat, cls, x, y)
        result.set_editor_properties(properties)
        return result

    sources = {
        "Surface": node(u.MaterialExpressionWorldPosition, -1050, -500),
        "ToEye": node(u.MaterialExpressionCameraVectorWS, -1050, -310),
        "Tile": node(u.MaterialExpressionTextureObject, -1050, -95,
                     texture=ASSETS.load_asset(ROOT + "/Surfaces/ld_tile_diff_1k"),
                     sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR),
    }
    # Each cap has a different position and size. Transfer its rectangle to
    # the pixel shader rather than searching the layout in every fragment.
    for index, key in enumerate(("MidX", "MidY", "HalfX", "HalfY")):
        y = 205 + index * 165
        datum = node(u.MaterialExpressionPerInstanceCustomData, -1050, y, data_index=index)
        varying = node(u.MaterialExpressionVertexInterpolator, -720, y)
        if not LIB.connect_material_expressions(datum, "", varying, ""):
            raise RuntimeError("Missing well vertex input " + key)
        sources[key] = varying
    pins = []
    for key in sources:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", key)
        pins.append(pin)
    project = node(u.MaterialExpressionCustom, -370, -200,
                   description="Tile return / view from below", inputs=pins,
                   code=Path(__file__).with_name("threshold_well.ush").read_text(encoding="utf-8"),
                   output_type=u.CustomMaterialOutputType.CMOT_FLOAT3)
    for key, source in sources.items():
        if not LIB.connect_material_expressions(source, "", project, key):
            raise RuntimeError("Missing well input " + key)
    if not LIB.connect_material_property(project, "", u.MaterialProperty.MP_EMISSIVE_COLOR):
        raise RuntimeError("Missing well projection")
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat, False):
        raise RuntimeError("Cannot save ceiling well")
    return mat


def configure(component):
    rects = [(x, y, (w-.04)/2, (d-.04)/2)
             for layer in (1, 2, 3) for x, y, _, w, d, _ in threshold.soffits(layer)]
    if component.get_instance_count() != len(rects):
        raise RuntimeError("Ceiling apertures and material data disagree")
    component.set_num_custom_data_floats(4)
    for i, rect in enumerate(rects):
        for j, value in enumerate(rect):
            if not component.set_custom_data_value(i, j, value, i == len(rects)-1 and j == 3):
                raise RuntimeError(f"Cannot set ceiling aperture {i}, field {j}")
    component.set_collision_profile_name("NoCollision")
    component.set_cast_shadow(False)
    component.get_owner().tags = ["LD_CeilingVoids"]
