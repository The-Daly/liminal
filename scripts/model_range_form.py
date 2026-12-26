"""Build the training instrument directly from the same local volumes used by shots."""
from character_coverage import VOLUMES as PANELS
from character_regions import VOLUMES as BODY
from character_health import ZONE_TO_POOL
from character_lab import HARD
from expedition_dummy import Dummy
from expedition_mesh import Model, bpy


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body = Model()
    for label, sections in BODY.items():
        pool = ZONE_TO_POOL[label]
        color = {"thorax":"white","head":"reflect","stomach":"khaki"}.get(pool,"neutral")
        if label.startswith(("arm_","leg_")):
            # Fit a smooth tapered shell between the discrete contact stations.
            for a,b in zip(sections,sections[1:]):
                if a.center != b.center:
                    body.rod(a.center,b.center,a.radii[1],color,r2=b.radii[1],n=20)
            sections = (sections[0],sections[-1])
        for shape in sections:
            body.ell(shape.center,shape.radii,color,n=16)
    body.loft([(0,0,z,rx,ry) for z,rx,ry in (
        (.84,.093,.136),(.91,.115,.162),(1.08,.119,.15),(1.28,.126,.183),
        (1.35,.106,.198),(1.40,.08,.17),(1.448,.059,.076))],"white")
    body.rod((.01,0,1.43),(.01,0,1.60),.052,"neutral")
    body.rod((.01,0,1.477),(.01,0,1.49),.055,"gunmetal")
    body.export("SM_LD_Calibration")
    dummy = Dummy()
    for kind, rigid in (("Hard",True),("Soft",False)):
        mesh = Model()
        for label in sorted(dummy.equipped):
            if (label in HARD) != rigid:
                continue
            for prism in PANELS[label]:
                a,b = prism.rings()
                n = len(a)
                faces = [tuple(range(n)),tuple(range(n,2*n))]
                faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
                mesh._surface("meg_trim" if rigid else "clippers_trim",a+b,faces,.001,False)
        mesh.export("SM_LD_Calibration"+kind)


if __name__ == "__main__":
    main()
