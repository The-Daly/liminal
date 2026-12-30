"""Run in a rendered editor after bake_drop_contact.py, without -immersive."""
import unreal as u
from unreal_expedition_media import ASSETS, ROOT, SAVED, TOOLS
from drop_contact import COLS, ROWS, verify_contacts


def build(texture_only=False):
    verify_contacts(SAVED)
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(SAVED/"T_LD_DropContact.png"),
                                    destination_path=ROOT, automated=True,
                                    replace_existing=True, save=True))
    TOOLS.import_asset_tasks([task])
    if not task.get_editor_property("imported_object_paths"):
        raise RuntimeError("Contact atlas import failed")
    texture = ASSETS.load_asset(ROOT+"/T_LD_DropContact")
    texture.set_editor_properties(dict(srgb=False, never_stream=True,
                                       mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
                                       compression_settings=u.TextureCompressionSettings.TC_MASKS))
    if not ASSETS.save_loaded_asset(texture,False):
        raise RuntimeError("Contact atlas save failed")
    if texture_only:
        u.log("LD: CONTACT TEXTURE READY")
        return
    lib = u.MaterialEditingLibrary
    name = "M_LD_DropContact"
    path = ROOT+"/"+name
    mat = (ASSETS.load_asset(path) if ASSETS.does_asset_exist(path) else
           TOOLS.create_asset(name,ROOT,u.Material,u.MaterialFactoryNew()))
    lib.delete_all_material_expressions(mat)
    mat.set_editor_properties(dict(material_domain=u.MaterialDomain.MD_DEFERRED_DECAL,
                                   blend_mode=u.BlendMode.BLEND_TRANSLUCENT))

    def node(kind,x,y,**props):
        n = lib.create_material_expression(mat,kind,x,y)
        if props:
            n.set_editor_properties(props)
        return n

    def link(src,dst,pin,channel=""):
        if not lib.connect_material_expressions(src,channel,dst,pin):
            raise RuntimeError(pin)

    uv = node(u.MaterialExpressionTextureCoordinate,-1100,0,u_tiling=1/COLS,v_tiling=1/ROWS)
    tile = node(u.MaterialExpressionVectorParameter,-1100,220,parameter_name="Tile")
    offset = node(u.MaterialExpressionComponentMask,-880,220,r=True,g=True,b=False,a=False)
    link(tile,offset,"")
    add = node(u.MaterialExpressionAdd,-700,0)
    link(uv,add,"A")
    link(offset,add,"B")
    mask = node(u.MaterialExpressionTextureSample,-490,0,texture=texture,
                sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
    link(add,mask,"UVs")
    opacity = node(u.MaterialExpressionMultiply,-180,0,const_b=.74)
    link(mask,opacity,"A","R")
    black = node(u.MaterialExpressionConstant,-180,-170,r=.002)
    if not (lib.connect_material_property(black,"",u.MaterialProperty.MP_BASE_COLOR)
            and lib.connect_material_property(opacity,"",u.MaterialProperty.MP_OPACITY)):
        raise RuntimeError("Contact material outputs")
    lib.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(path)
    u.log("LD: CONTACT READY")


if __name__ == "__main__":
    build(texture_only="-LDContactTextureOnly" in u.SystemLibrary.get_command_line())
