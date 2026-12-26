"""Original service ladder kit. Rail midpoint at X=0, climb from +X. Metres."""
from math import cos, sin, tau
from expedition_mesh import Model, bpy


def ladder(height, count):
    m = Model()
    for side in (-1, 1):
        y = side * .34
        m.rod((0,y,.015),(0,y,height-.025),.031,"steel",n=24)
        m.rod((0,y,height-.026),(0,y,height),.032,"gunmetal",r2=.024,n=24)
        # Bolted foot, stand-off cleat and a pair of pressed saddle straps.
        m.box((0,y,.011),(.18,.146,.022),"gunmetal",.004)
        for x in (-.063,.063):
            m.rod((x,y,.021),(x,y,.032),.013,"steel",n=6)
        for z in (height-.82,height-.17):
            m.box((-.124,y,z),(.012,.15,.19),"gunmetal",.004)
            m.box((-.064,y,z),(.127,.047,.068),"steel",.006)
            m.rod((0,y,z-.042),(0,y,z+.042),.038,"gunmetal",n=20)
            for k in (-1,1):
                m.rod((-.12,y+k*.049,z+k*.062),(-.105,y+k*.049,z+k*.062),.015,"steel",n=6)
            m.rod((.034,y,z),(.048,y,z),.012,"steel",n=6)
        for z in (.07,height-.69,height-.52,height-.35):
            m.rod((0,y,z),(0,y,z+.112),.0318,"amber",n=24)
            m.rod((0,y,z+.112),(0,y,z+.13),.032,"black",n=24)
    for step in range(count):
        z = .234+step*.3
        m.rod((0,-.34,z),(0,.34,z),.019,"steel",n=18)
        # Dark ferrules and raised longitudinal anti-slip ribs catch highlights.
        for side in (-1,1):
            m.rod((0,side*.303,z),(0,side*.33,z),.025,"gunmetal",r2=.029,n=16)
            m.rod((0,side*.367,z),(0,side*.379,z),.015,"gunmetal",n=6)
        for j in range(5):
            a = tau*j/12
            dx,dz = .019*cos(a),.019*sin(a)
            m.rod((dx,-.26,z+dz),(dx,.26,z+dz),.00165,"gunmetal",n=6)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ladder(5.,16).export("SM_LD_ServiceLadder")
    ladder(3.26,8).export("SM_LD_LoftLadder")
