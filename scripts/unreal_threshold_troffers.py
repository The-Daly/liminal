"""Author four drop-in static meshes from one original twin-lens FBX."""
import unreal as u

from unreal_expedition_models import ASSETS, TOOLS, import_mesh
from threshold_fluorescence import BANKS

LIB = u.MaterialEditingLibrary
FOLDER = "/Game/Expedition/Lighting"
FINISH = {
    "frame": ((.60,.57,.46),.53,.41,0.),
    "hardware": ((.22,.23,.20),.37,.68,0.),
    "Off": ((.24,.243,.20),.71,0.,0.),
    "On": ((1.,.985,.844),.65,0.,68.),
    "Fault": ((.97,1.,.81),.65,0.,60.),
}


def finish(key):
    color,rough,metal,energy = FINISH[key]
    name = "M_Troffer_"+key
    ref = FOLDER+"/"+name
    if ASSETS.does_asset_exist(ref):
        mat = ASSETS.load_asset(ref)
        LIB.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name,FOLDER,u.Material,u.MaterialFactoryNew())
    LIB.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)

    def node(cls,x,y,**props):
        expr = LIB.create_material_expression(mat,cls,x,y)
        if props:
            expr.set_editor_properties(props)
        return expr

    def link(src,dest,pin=""):
        if not LIB.connect_material_expressions(src,"",dest,pin):
            raise RuntimeError("Cannot connect troffer "+pin)

    def output(src,p):
        if not LIB.connect_material_property(src,"",p):
            raise RuntimeError(name)

    def op(cls,a,b,x,y):
        result = node(cls,x,y)
        link(a,result,"A")
        if isinstance(b,float):
            result.set_editor_property("const_b",b)
        else:
            link(b,result,"B")
        return result

    p = u.MaterialProperty
    mul,add = u.MaterialExpressionMultiply,u.MaterialExpressionAdd
    output(node(u.MaterialExpressionConstant3Vector,-300,-480,
                constant=u.LinearColor(*color,1)),p.MP_BASE_COLOR)
    output(node(u.MaterialExpressionConstant,-300,-240,r=rough),p.MP_ROUGHNESS)
    output(node(u.MaterialExpressionConstant,-300,-120,r=metal),p.MP_METALLIC)
    if energy:
        emission = node(u.MaterialExpressionConstant3Vector,-500,20,
                        constant=u.LinearColor(*(v*energy for v in color),1))
        if key == "Fault":
            # A slow double dropout, phased locally. Never modulate the other
            # bank, the room fill, or post exposure with this signal.
            phase = op(mul,node(u.MaterialExpressionPerInstanceRandom,-2090,420),6.4,-1910,420)
            time = op(add,node(u.MaterialExpressionTime,-1910,220),phase,-1690,260)
            def dropout(delay, y):
                offset = op(add,time,delay,-1490,y)
                wave = node(u.MaterialExpressionSine,-1300,y,period=6.4)
                link(offset,wave)
                delta = op(add,wave,-.982,-1100,y)
                amount = node(u.MaterialExpressionSaturate,-720,y)
                link(op(mul,delta,94.,-910,y),amount)
                return amount
            fail = op(add,dropout(0.,240),dropout(.69,530),-520,320)
            power = node(u.MaterialExpressionOneMinus,-340,320)
            link(fail,power)
            emission = op(mul,emission,power,-125,70)
        output(emission,p.MP_EMISSIVE_COLOR)
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(ref)
    return mat


def prepare():
    mats = {key:finish(key) for key in FINISH}
    for state, (a,b) in BANKS.items():
        name = "SM_LD_Troffer_"+state
        path = FOLDER+"/"+name
        variant, slots = import_mesh(name,FOLDER,source_name="SM_LD_Troffer")
        if set(slots) != {"bank_a","bank_b","frame","hardware"}:
            raise RuntimeError(str(slots))
        for index,slot in enumerate(slots):
            variant.set_material(index,mats[{"bank_a":a,"bank_b":b}.get(slot,slot)])
        if not ASSETS.save_loaded_asset(variant,False):
            raise RuntimeError(path)
        u.log("LD: TROFFER "+state+" "+a+" / "+b)
    u.log("LD: TROFFERS READY")


if __name__=="__main__":
    prepare()
