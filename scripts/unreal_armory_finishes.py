"""Editor only. Call build() once, then apply(mesh) after import_field_mesh()."""
import unreal as u

from unreal_expedition_models import ASSETS, FINISHES, FOLDER, TOOLS


_PREFIX = "M_LD_Armory_"
_SURFACES = "/Game/Expedition/Surfaces/"
# UV0 repeats per axis, roughness span, tangent relief, edge deposit.
_LOOKS = {
    "gunmetal": (1.65, 6.5, .17, .32, .085),
    "steel":    (1.35, 8.0, .15, .24, .065),
    "black":    (2.30, 5.2, .11, .17, .050),
    "rubber":   (3.80, 4.6, .09, .11, .035),
    "leather":  (2.15, 3.0, .15, .18, .060),
    "glove":    (2.65, 3.2, .10, .26, .045),
}
_BOUND = {}


def _material(key, maps):
    name = _PREFIX + key
    path = FOLDER + "/" + name
    lib = u.MaterialEditingLibrary
    if ASSETS.does_asset_exist(path):
        mat = ASSETS.load_asset(path)
    else:
        mat = TOOLS.create_asset(name, FOLDER, u.Material, u.MaterialFactoryNew())
    if not isinstance(mat, u.Material):
        raise RuntimeError("Invalid armory material: " + path)
    lib.delete_all_material_expressions(mat)
    mat.set_editor_property("shading_model", u.MaterialShadingModel.MSM_DEFAULT_LIT)

    def node(cls, x, y, **props):
        expr = lib.create_material_expression(mat, cls, x, y)
        if props:
            expr.set_editor_properties(props)
        return expr

    def link(src, dst, pin="", output=""):
        if not lib.connect_material_expressions(src, output, dst, pin):
            raise RuntimeError(f"{name}: cannot connect {dst.get_name()}:{pin}")
        return dst

    def op(cls, a, b, x, y):
        expr = node(cls, x, y)
        link(a, expr, "A")
        if isinstance(b, float):
            expr.set_editor_property("const_b", b)
        else:
            link(b, expr, "B")
        return expr

    def texture(source, uv, sampler, x, y):
        return link(uv, node(u.MaterialExpressionTextureSample, x, y,
                             texture=maps[source], sampler_type=sampler), "UVs")

    rgb, roughness, metal = FINISHES[key]
    across, along, span, strength, grime = _LOOKS[key]
    mul, add = u.MaterialExpressionMultiply, u.MaterialExpressionAdd
    st = u.MaterialSamplerType
    # expedition_mesh UV0 is metric. Mirror a continuous interior of one
    # plate (pixels 205..410 on both axes), excluding its grid and seams.
    coord = node(u.MaterialExpressionTextureCoordinate, -2240, -240,
                 u_tiling=across, v_tiling=along)
    tile = link(coord, node(u.MaterialExpressionFrac, -2020, -240))
    fold = link(op(add, tile, -.5, -1850, -240), node(u.MaterialExpressionAbs, -1680, -240))
    uv = op(add, op(mul, fold, .40, -1510, -240), .20, -1350, -240)
    stain = texture("diff", uv, st.SAMPLERTYPE_COLOR, -1130, -560)
    brush = texture("rough", uv, st.SAMPLERTYPE_MASKS, -1130, -210)

    # Use just the luminance variation, never the plate's baked colour.
    dye = node(u.MaterialExpressionConstant3Vector, -560, -680, constant=u.LinearColor(*rgb, 1))
    value = node(u.MaterialExpressionLinearInterpolate, -850, -520, const_a=.94, const_b=1.54)
    link(stain, value, "Alpha", "R")
    satin = node(u.MaterialExpressionLinearInterpolate, -850, -170,
                 const_a=roughness-.66*span, const_b=roughness+.34*span)
    link(brush, satin, "Alpha", "R")

    # Curvature proxy from the unperturbed tangent frame. No light-facing
    # rim, screen texture or additional weathering sample.
    flat = node(u.MaterialExpressionConstant3Vector, -1860, 330, constant=u.LinearColor(0, 0, 1, 1))
    axis = link(flat, node(u.MaterialExpressionTransform, -1640, 300))
    dx = link(axis, node(u.MaterialExpressionDDX, -1430, 160))
    dy = link(axis, node(u.MaterialExpressionDDY, -1430, 350))
    xx = op(u.MaterialExpressionDotProduct, dx, dx, -1240, 160)
    yy = op(u.MaterialExpressionDotProduct, dy, dy, -1240, 350)
    change = op(add, xx, yy, -1040, 260)
    edge = link(op(mul, change, 7., -870, 260), node(u.MaterialExpressionSaturate, -690, 260))
    dirt = op(mul, edge, grime, -520, 260)
    shade = op(u.MaterialExpressionSubtract, value, dirt, -540, -380)
    base = op(mul, dye, shade, -280, -480)
    rough = op(add, satin, dirt, -280, -40)

    # Rubber and soft surfaces use the fine seamless grain, not plate relief.
    if key in ("rubber", "glove", "leather"):
        relief = texture("grain", coord, st.SAMPLERTYPE_NORMAL, -1120, 670)
    else:
        relief = texture("nor_dx", uv, st.SAMPLERTYPE_NORMAL, -1120, 670)
    normal = node(u.MaterialExpressionLinearInterpolate, -540, 630, const_alpha=strength)
    link(flat, normal, "A")
    link(relief, normal, "B", "RGB")
    p = u.MaterialProperty
    for prop, expr in ((p.MP_BASE_COLOR, base), (p.MP_ROUGHNESS, rough),
                       (p.MP_METALLIC, node(u.MaterialExpressionConstant, -280, -225, r=metal)),
                       (p.MP_NORMAL, link(normal, node(u.MaterialExpressionNormalize, -280, 630)))):
        if not lib.connect_material_property(expr, "", prop):
            raise RuntimeError(f"{name}: missing output {prop}")
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat, False):
        raise RuntimeError("Could not save " + path)
    return mat


def build():
    """Create or refresh the six study finishes without modifying M_Field_ assets."""
    maps = {kind: ASSETS.load_asset(_SURFACES + f"metal_plate_02_{kind}_1k")
            for kind in ("diff", "rough", "nor_dx")}
    maps["grain"] = ASSETS.load_asset(_SURFACES + "ld_weave_nor_dx_1k")
    for key, texture in maps.items():
        if not isinstance(texture, u.Texture2D):
            raise RuntimeError("Missing armory texture: " + key)
    _BOUND.clear()
    _BOUND.update({key: _material(key, maps) for key in _LOOKS})
    return dict(_BOUND)


def apply(mesh):
    """Bind supported imported slots only. No automatic import or material build."""
    if not isinstance(mesh, u.StaticMesh) or not mesh.get_name().startswith("SM_LD_Study_"):
        raise ValueError("Expected an SM_LD_Study_ static mesh")
    slots = mesh.get_editor_property("static_materials")
    expected = [slot.get_editor_property("material_interface") for slot in slots]
    replacements = {}
    for i, slot in enumerate(slots):
        key = str(slot.get_editor_property("imported_material_slot_name"))
        if key in ("", "None"):
            key = str(slot.get_editor_property("material_slot_name"))
        key = key.lower()
        if key not in _LOOKS:
            continue
        if key not in _BOUND:
            target = ASSETS.load_asset(FOLDER + "/" + _PREFIX + key)
            if not isinstance(target, u.Material):
                raise RuntimeError("Run armory build() before applying " + key)
            _BOUND[key] = target
        replacements[i] = expected[i] = _BOUND[key]
    if not replacements:
        raise ValueError(mesh.get_name() + ": no supported armory slots")
    for i, mat in replacements.items():
        mesh.set_material(i, mat)
    actual = [slot.get_editor_property("material_interface")
              for slot in mesh.get_editor_property("static_materials")]
    if actual != expected:
        raise RuntimeError("Armory slot validation failed: " + mesh.get_name())
    if not ASSETS.save_loaded_asset(mesh, False):
        raise RuntimeError("Could not save " + mesh.get_name())
    return mesh
