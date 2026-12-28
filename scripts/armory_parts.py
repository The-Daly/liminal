"""Blender prop assemblies. Keep the body and moving shell on one art pivot."""
from armory_catalog import MAG_CONTACTS
from expedition_mesh import Model


class Assembly(Model):
    def __init__(self):
        super().__init__()
        self.magazine = Model()

    def finish(self, center=True):
        xs = [v.co.x for v in self.bm.verts]
        pivot = (min(xs)+max(xs))*.5 if center else 0.
        for part in (self, self.magazine):
            for vertex in part.bm.verts:
                vertex.co.x -= pivot
                vertex.co *= .001
        return self

    def contact(self):
        # Sample the midline below the receiver, away from the rolled bottom lip.
        verts = self.magazine.bm.verts
        if not verts:
            return None
        low, high = min(v.co.z for v in verts), max(v.co.z for v in verts)
        z = low + (high-low)*.35
        xs = []
        for edge in self.magazine.bm.edges:
            a, b = (v.co for v in edge.verts)
            if min(a.z,b.z) <= z < max(a.z,b.z):
                xs.append(a.x+(b.x-a.x)*(z-a.z)/(b.z-a.z))
        return round(50*(min(xs)+max(xs)),2), round(100*z,2)

    def parts(self, key):
        contact = self.contact()
        if contact != MAG_CONTACTS.get(key):
            raise ValueError(f"Update MAG_CONTACTS for {key} to {contact}")
        yield self, key
        if contact:
            yield self.magazine, key+"_Mag"
