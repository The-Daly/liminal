"""Cosmetic repair tape for the station's prop collection."""
from math import cos, sin, tau

from mathutils import Vector


def cloth_wrap(model, start, end, radius, colors):
    """Layer skewed fabric turns around a sloping tube with a sewn overlap."""
    origin = Vector((start[0], 0, start[1]))
    axis = Vector((end[0], 0, end[1])) - origin
    up = axis.normalized().cross(Vector((0, 1, 0)))

    def point(t, angle, lift):
        ripple = .32*sin(5*angle+7*t) + .19*cos(9*angle-4*t)
        radial = up*sin(angle) + Vector((0,cos(angle),0))
        return tuple(origin+axis*t+radial*(radius+lift+ripple))

    steps = 24
    for i, color in enumerate(colors):
        vertices, faces = [], []
        for along, lift in ((0,-1.2),(.06,1.3),(.86,1.7),(1.05,1.1),(1.06,-1.2)):
            for j in range(steps):
                angle = tau*j/steps
                vertices.append(point((i+along+.19*sin(angle+i*.31))/len(colors),angle,lift))
        for row in range(5):
            next_row = (row+1)%5
            for j in range(steps):
                k = (j+1)%steps
                faces.append((row*steps+j,row*steps+k,next_row*steps+k,next_row*steps+j))
        model._surface(color,vertices,faces)
    for side in (0,tau/2):
        for i in range(7):
            t = .08+.125*i
            model.rod(point(t,side-.08,1.65),point(t+.07,side+.08,1.65),.68,"khaki",n=5)
