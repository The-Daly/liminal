"""Editor bake for a single soft, double-sided smoke card. No texture dependencies."""
import unreal as u
from unreal_threshold_well import _unlit
from unreal_expedition_media import ASSETS, LIB


def build():
    mat = _unlit("M_LD_MuzzleSmoke")
    mat.set_editor_properties(dict(two_sided=True, blend_mode=u.BlendMode.BLEND_TRANSLUCENT))

    def node(cls, x, y, **props):
        result = LIB.create_material_expression(mat, cls, x, y)
        result.set_editor_properties(props)
        return result

    pins = []
    sources = {"CardUV": node(u.MaterialExpressionTextureCoordinate,-800,0),
               "Age": node(u.MaterialExpressionScalarParameter,-800,200,parameter_name="Age",default_value=.3),
               "Density": node(u.MaterialExpressionScalarParameter,-800,400,parameter_name="Density",default_value=.2)}
    for key in sources:
        pin = u.CustomInput()
        pin.set_editor_property("input_name",key)
        pins.append(pin)
    opacity = node(u.MaterialExpressionCustom,-390,100,inputs=pins,
                   output_type=u.CustomMaterialOutputType.CMOT_FLOAT1,code="""
        float2 p = CardUV*2-1;
        float2 q = p;
        q.x += .18*sin(6*p.y+Age*5)+.05*sin(16*p.y-Age*4);
        q.y += .12*sin(8*p.x-Age*3);
        float billow = .7+.18*sin(13*q.x+5*q.y)+.12*sin(19*q.y-7*q.x+Age*8);
        return Density*billow*exp(-3*dot(q,q))*saturate(2-2*dot(p,p));
    """)
    for key, src in sources.items():
        if not LIB.connect_material_expressions(src,"",opacity,key):
            raise RuntimeError(key)
    tint = node(u.MaterialExpressionVectorParameter,-390,-140,parameter_name="Tint",
                default_value=u.LinearColor(.39,.415,.42,1))
    for expr, prop in ((opacity,u.MaterialProperty.MP_OPACITY),(tint,u.MaterialProperty.MP_EMISSIVE_COLOR)):
        if not LIB.connect_material_property(expr,"",prop):
            raise RuntimeError(str(prop))
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError("Cannot save smoke material")
    u.log("LD: SMOKE READY "+mat.get_path_name())


if __name__ == "__main__":
    build()
