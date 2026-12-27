"""Build a world-aligned carpet with short pile, directional wear and grazing sheen."""
from unreal_expedition_media import ASSETS, LIB, ROOT, SAVED, TOOLS, imported, u


def build():
    maps = {}
    for name in ("diff","mask","nor_dx","wear"):
        path = SAVED/"LevelSurfaces"/f"ld_weave_{name}_1k.png"
        tex = imported("Surfaces",path)
        c = u.TextureCompressionSettings
        tex.set_editor_properties(dict(srgb=name=="diff",compression_settings={
            "nor_dx":c.TC_NORMALMAP,"diff":c.TC_DEFAULT}.get(name,c.TC_MASKS)))
        if not ASSETS.save_loaded_asset(tex,False):
            raise RuntimeError(str(path))
        maps[name] = tex
    return weave(maps, ROOT+"/Surfaces", "M_Halls_carpet")


def build_return(layer):
    maps = {name:ASSETS.load_asset(ROOT+"/Surfaces/ld_weave_"+name+"_1k")
            for name in ("diff","mask","nor_dx","wear")}
    if not all(maps.values()):
        raise RuntimeError("Import the Level 0 carpet before building the map")
    return weave(maps, ROOT, "M_Threshold_Depth"+(str(layer) if layer else ""), layer)


def weave(maps, folder, name, layer=None, *, pigment=None):
    ref = folder+"/"+name
    if ASSETS.does_asset_exist(ref):
        mat = ASSETS.load_asset(ref)
        LIB.delete_all_material_expressions(mat)
    else:
        mat = TOOLS.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property("shading_model",u.MaterialShadingModel.MSM_DEFAULT_LIT)
    LIB.set_material_usage(mat,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)

    def node(cls,x,y,**props):
        expr = LIB.create_material_expression(mat,cls,x,y)
        if props:
            expr.set_editor_properties(props)
        return expr

    def link(src,dst,pin):
        if not LIB.connect_material_expressions(src,"",dst,pin):
            raise RuntimeError(f"Missing carpet input {dst.get_name()}:{pin}")

    def output(src,property_name):
        if not LIB.connect_material_property(src,"",getattr(u.MaterialProperty,"MP_"+property_name)):
            raise RuntimeError(property_name)

    def channel(src,mask,x,y):
        expr = node(u.MaterialExpressionComponentMask,x,y,r="r" in mask,g="g" in mask,b="b" in mask,a=False)
        link(src,expr,"")
        return expr

    def combine(a,b,x,y,cls=u.MaterialExpressionMultiply):
        op = node(cls,x,y)
        link(a,op,"A")
        if isinstance(b,float):
            op.set_editor_property("const_b",b)
        else:
            link(b,op,"B")
        return op

    def sample(name,uv,x,y):
        sampler = u.MaterialSamplerType
        tex = node(u.MaterialExpressionTextureSample,x,y,texture=maps[name],
                   sampler_type={"nor_dx":sampler.SAMPLERTYPE_NORMAL,
                                 "diff":sampler.SAMPLERTYPE_COLOR}.get(name,sampler.SAMPLERTYPE_MASKS))
        link(uv,tex,"UVs")
        return tex

    pos = node(u.MaterialExpressionWorldPosition,-2350,0)
    xy = channel(pos,"rg",-2150,0)
    fade = None
    if layer is not None:
        import threshold
        # Bend the same world projection into the opening along its inward
        # face normal. At the rim depth=0, so both yarn and wear UVs coincide.
        z = channel(pos,"b",-2150,-370)
        local_z = combine(z,layer*threshold.DEPTH*100,-1940,-410,u.MaterialExpressionAdd)
        axis = node(u.MaterialExpressionTransform,-2450,-800)
        link(node(u.MaterialExpressionConstant3Vector,-2700,-800,
                  constant=u.LinearColor(0,0,1,1)),axis,"")
        inward = channel(axis,"rg",-2240,-740)
        turn = combine(inward,local_z,-1960,-685)
        xy = combine(xy,turn,-1720,-615,u.MaterialExpressionSubtract)
        depth = combine(local_z,1./(100*threshold.FADE_DEPTH),-1740,-990)
        ramp = node(u.MaterialExpressionSaturate,-1310,-1000)
        link(combine(depth,1.,-1510,-990,u.MaterialExpressionAdd),ramp,"")
        fade = combine(ramp,ramp,-1050,-1050)
    macro_uv = combine(xy,1./640,-1970,450)
    wear = sample("wear",macro_uv,-1650,520)

    # Rotate the 173 cm pass by a fixed 3:4:5 triangle. Use the folded XY
    # above, not mesh UVs: every slab and shaft lining shares the same phase.
    wx = channel(xy,"r",-2050,1460)
    wy = channel(xy,"g",-2050,1700)
    across = combine(combine(wx,.8/173,-1850,1360),combine(wy,.6/173,-1850,1520),
                     -1630,1430,u.MaterialExpressionAdd)
    along = combine(combine(wy,.8/173,-1850,1680),combine(wx,.6/173,-1850,1840),
                    -1630,1750,u.MaterialExpressionSubtract)
    medium_uv = combine(across,along,-1420,1510,u.MaterialExpressionAppendVector)
    medium = sample("wear",medium_uv,-1210,1480)
    # Vary yarn phase continuously, never jump or mirror at a tile boundary.
    # Keep height, normal, colour and mask registered through BumpOffset.
    drift = combine(channel(wear,"gb",-1480,260),.085,-1270,260)
    nap = combine(channel(medium,"gb",-940,1350),.019,-740,1350)
    offset = combine(drift,nap,-2030,-170,u.MaterialExpressionAdd)
    uv = combine(combine(xy,1./48,-2210,-10),offset,-1970,0,u.MaterialExpressionAdd)
    base = sample("mask",uv,-1750,-360)
    pile = channel(base,"b",-1460,-380)
    # Single offset, not a ray march. The 2.4 mm relief cannot move the pit silhouette.
    shift = node(u.MaterialExpressionBumpOffset,-1250,-210,height_ratio=.005,reference_plane=.5)
    link(uv,shift,"Coordinate")
    link(pile,shift,"Height")
    normal = sample("nor_dx",shift,-950,-760)
    albedo = sample("diff",shift,-950,-430)
    details = sample("mask",shift,-950,-80)
    stain = channel(wear,"r",-1240,490)
    # Compression changes light response rather than painting on a shadow.
    flat = node(u.MaterialExpressionLinearInterpolate,-920,690,const_alpha=.36)
    link(channel(wear,"g",-1240,690),flat,"A")
    link(channel(medium,"g",-960,1550),flat,"B")
    brush = node(u.MaterialExpressionLinearInterpolate,-920,890,const_alpha=.32)
    link(channel(wear,"b",-1240,890),brush,"A")
    link(channel(medium,"b",-960,1740),brush,"B")
    output(channel(details,"r",-540,-15),"AMBIENT_OCCLUSION")
    rough = channel(details,"g",-560,160)
    crushed = node(u.MaterialExpressionLinearInterpolate,-310,260,const_b=.865)
    link(rough,crushed,"A")
    link(flat,crushed,"Alpha")
    output(crushed,"ROUGHNESS")
    bent = node(u.MaterialExpressionLinearInterpolate,-610,-720)
    link(normal,bent,"A")
    link(node(u.MaterialExpressionConstant3Vector,-870,-960,constant=u.LinearColor(0,0,1,1)),bent,"B")
    link(combine(flat,.62,-1050,860),bent,"Alpha")
    output(bent,"NORMAL")
    # Opposing nap changes the brightness slightly as the camera turns.
    view = channel(node(u.MaterialExpressionCameraVectorWS,-1390,1110),"g",-1190,1110)
    signed = combine(brush,-.5,-995,1040,u.MaterialExpressionAdd)
    direction = combine(view,signed,-805,1060)
    response = combine(combine(direction,.30,-620,1060),.93,-420,1060,u.MaterialExpressionAdd)
    # At standing distance the 3 mm loops average away. Let groups of fibres
    # share a dye lot (roughly 12 mm), without enlarging normals or parallax.
    clump_uv = combine(medium_uv,drift,-800,-1450,u.MaterialExpressionAdd)
    clump = channel(sample("diff",clump_uv,-570,-1450),"r",-340,-1450)
    lot = combine(combine(clump,1.86,-140,-1450),.32,80,-1450,u.MaterialExpressionAdd)
    # Preserve broken seams of compressed pile and old damp patches between
    # the light pools. Reuse the two wear samples, including on the returns.
    worn = combine(combine(stain,.88,-600,400),.12,-385,400,u.MaterialExpressionAdd)
    track = combine(combine(flat,-.28,-335,830),1.085,-125,830,u.MaterialExpressionAdd)
    local = combine(channel(medium,"r",-620,1510),.55,-400,1510)
    patch = combine(local,.45,-190,1510,u.MaterialExpressionAdd)
    # Break up the regular cleaning passes with a broad diagonal veil of old wear.
    broad = sample("wear",combine(medium_uv,.126,-1330,2050),-1100,2080)
    crush = channel(broad,"g",-865,2090)
    matte = combine(combine(crush,-.20,-660,2100),1.05,-455,2100,u.MaterialExpressionAdd)
    nap_color = combine(combine(track,patch,80,1120),combine(worn,matte,110,1280),290,1040)
    tinted = combine(combine(albedo,lot,-340,-530),nap_color,-105,-570)
    fibers = combine(tinted,response,-280,-440)
    if pigment:
        dye = node(u.MaterialExpressionConstant3Vector,-125,-1150,constant=u.LinearColor(*pigment,1))
        fibers = combine(fibers,dye,90,-930)
    if fade is not None:
        fibers = combine(fibers,fade,0,-410)
    output(fibers,"BASE_COLOR")
    spec = node(u.MaterialExpressionConstant,-185,680,r=.14)
    output(combine(spec,fade,0,680) if fade is not None else spec,"SPECULAR")
    rim = node(u.MaterialExpressionFresnel,-750,580)
    lift = combine(combine(rim,.064,-480,580),.018,-280,570,u.MaterialExpressionAdd)
    output(combine(fibers,lift,220,480),"EMISSIVE_COLOR")
    LIB.recompile_material(mat)
    if not ASSETS.save_loaded_asset(mat,False):
        raise RuntimeError(ref)
    u.log("LD: CARPET READY "+ref)
    return mat


if __name__=="__main__":
    build()
    for layer in range(3):
        build_return(layer)
