"""Build tintable fitted hair and an iris material using the crew's own texture."""
import unreal as u
from unreal_expedition_models import ASSETS, FOLDER, TOOLS, import_mesh

ROOT = "/Game/Expedition/Crew"


def surface(name, eye=False, invisible=False):
    lib = u.MaterialEditingLibrary
    path = ROOT + "/" + name
    if ASSETS.does_asset_exist(path):
        mat = ASSETS.load_asset(path)
        lib.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
    lib.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    def node(kind,x,y,**props):
        e = lib.create_material_expression(mat,kind,x,y)
        e.set_editor_properties(props)
        return e
    def link(a,b,port,out=""):
        if not lib.connect_material_expressions(a,out,b,port):
            raise RuntimeError(f"{name}: {port}")
    prop = u.MaterialProperty
    if invisible:
        mat.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
        zero = node(u.MaterialExpressionConstant,-240,0,r=0.)
        lib.connect_material_property(zero,"",prop.MP_OPACITY_MASK)
    else:
        color = node(u.MaterialExpressionVectorParameter,-850,240,parameter_name="Tint",
                     default_value=u.LinearColor(.053,.027,.017,1.))
        if eye:
            # Preserve the sclera, pupil and catch lights. Tint only brown chroma.
            tex = node(u.MaterialExpressionTextureSample,-1200,-240,
                       texture=ASSETS.load_asset(ROOT+"/brown_eye"))
            chroma = node(u.MaterialExpressionSubtract,-890,-80)
            link(tex,chroma,"A","R")
            link(tex,chroma,"B","B")
            mask = node(u.MaterialExpressionMultiply,-650,20,const_b=12.)
            link(chroma,mask,"A")
            alpha = node(u.MaterialExpressionSaturate,-430,50)
            link(mask,alpha,"")
            detail = node(u.MaterialExpressionMultiply,-620,-160)
            link(tex,detail,"A","R")
            link(color,detail,"B")
            result = node(u.MaterialExpressionLinearInterpolate,-180,-180)
            link(tex,result,"A","RGB")
            link(detail,result,"B")
            link(alpha,result,"Alpha")
            color = result
        if not eye:
            strand = node(u.MaterialExpressionTextureCoordinate,-850,20)
            value = node(u.MaterialExpressionComponentMask,-670,20,r=True,g=False,b=False,a=False)
            link(strand,value,"")
            yarn = node(u.MaterialExpressionMultiply,-430,140)
            link(color,yarn,"A")
            link(value,yarn,"B")
            color = yarn
            # Break the waxy highlight along the hand-combed strand normals.
            sheen = node(u.MaterialExpressionConstant,-200,460,r=.23)
            lib.connect_material_property(sheen,"",prop.MP_SPECULAR)
        rough = node(u.MaterialExpressionConstant,-200,340,r=.19 if eye else .76)
        lib.connect_material_property(rough,"",prop.MP_ROUGHNESS)
        lib.connect_material_property(color,"",prop.MP_BASE_COLOR)
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(name)
    return mat


def prepare():
    hair = surface("M_LD_Fibre")
    surface("M_LD_EyeTint",eye=True)
    surface("M_LD_Cut",invisible=True)
    for role in ("Patrol","Worker","Scout"):
        for family,count in (("Hair",3),("Mark",2)):
            for n in range(1,count+1):
                source = f"SM_LD_Portrait{role}{n}" if family == "Hair" else None
                mesh,slots = import_mesh(f"SM_LD_{family}{role}{n}", source_name=source)
                for i,key in enumerate(slots):
                    mat = hair if key=="fabric" else ASSETS.load_asset(FOLDER+"/M_Field_"+key)
                    if not mat:
                        raise RuntimeError(key)
                    mesh.set_material(i,mat)
                if not slots or not ASSETS.save_loaded_asset(mesh,False):
                    raise RuntimeError(mesh.get_name())


if __name__=="__main__":
    if "-LDHairOnly" in u.SystemLibrary.get_command_line():
        surface("M_LD_Fibre")
    elif "-LDPortraitMaterials" in u.SystemLibrary.get_command_line():
        from unreal_expedition_cast import portrait
        surface("M_LD_Fibre")
        for index in range(3):
            portrait("Face"+str(index))
    else:
        prepare()
    u.log("LD: OPERATOR ASSETS READY")
