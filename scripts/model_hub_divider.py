"""Blender: salvaged partition, cable riser and task strip for the Level 0 bay.

The floor pivot is shared with the bench. Local -Y faces the public aisle.
Run py -3.13 -B scripts/model_hub_divider.py.
"""
from expedition_mesh import Model, bpy


def build():
    m = Model()
    # Paint and the narrow identification stripe are overridden per profile.
    for i in range(6):
        x = (i-2.5)*.68
        m.box((x,.692,2.19),(.678,.133,4.38),"neutral",.008)
        for y in (.622,.762):
            m.box((x,y,.584),(.672,.019,1.15),"meg",.005)
            m.box((x,y,1.207),(.675,.019,.073),"meg_trim",.003)
            m.box((x,y,3.548),(.675,.019,.091),"meg_trim",.003)
    for i in range(-3,4):
        x = .68*i
        m.box((x,.692,2.2),(.055,.19,4.4),"gunmetal",.005)
        for y in (.594,.79):
            m.box((x,y,2.196),(.021,.012,4.385),"steel",.002)
            for z in (.23,1.36,2.46,3.46,4.23):
                m.rod((x,y-.012,z),(x,y+.012,z),.009,"brass",n=6)
    for z,h in ((.062,.124),(3.84,.14),(4.352,.096)):
        m.box((0,.692,z),(4.18,.214,h),"gunmetal",.008)
    # Structural returns, narrow enough to leave the two cross passages open.
    for side in (-1,1):
        x = side*1.972
        m.box((x,.304,1.91),(.112,.69,3.82),"meg",.012)
        m.box((x,-.043,1.915),(.121,.039,3.83),"gunmetal",.007)
        m.box((x,.294,.083),(.151,.766,.166),"rubber",.006)
        m.box((x,-.068,1.21),(.123,.02,.083),"meg_trim",.004)
        for y in (.089,.184):
            m.rod((side*2.059,y,.12),(side*2.059,y,3.79),.021,"steel")
        for z in (.23,1.31,2.19,3.61):
            m.box((side*2.06,.137,z),(.067,.182,.027),"gunmetal",.004)
        m.box((side*2.062,.155,1.72),(.1,.253,.34),"neutral_trim",.012)
        m.box((side*2.118,.155,1.72),(.02,.214,.313),"steel",.004)
        for i in range(6):
            m.box((side*2.13,.155,1.636+i*.027),(.008,.136,.011),"black",.001)
    # Cantilevered twin tube fitting fed from the service rail.
    for x in (-1.2,1.2):
        m.box((x,-.166,3.884),(.069,1.657,.085),"gunmetal",.005)
        m.rod((x,.619,4.305),(x,-.789,3.91),.022,"steel")
        m.box((x,.581,4.275),(.13,.089,.158),"gunmetal",.006)
    m.tube([(-1.15,.61,3.87),(-1.15,-.38,3.87),(-1.1,-.58,3.86),
            (-1.02,-.703,3.81)],.014,"rubber")
    m.box((0,-.818,3.793),(2.694,.41,.1),"neutral_trim",.011)
    m.box((0,-.818,3.737),(2.527,.367,.019),"reflect",.004)
    for side in (-1,1):
        m.box((1.293*side,-.818,3.709),(.114,.403,.125),"meg",.013)
        for y in (-.906,-.73):
            m.rod((side*1.18,y,3.682),(side*1.24,y,3.682),.038,"steel")
    for y in (-.906,-.73):
        m.rod((-1.182,y,3.682),(1.182,y,3.682),.028,"white",n=24)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export("SM_LD_HubDivider")
