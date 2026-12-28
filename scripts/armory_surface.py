"""Bake seamless, original field finishes. Run with the project's Blender Python dependencies."""
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Saved/ModelTools"))
import numpy as np

SIZE = 2048


def png(path, rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data))+kind+data+struct.pack(">I", zlib.crc32(kind+data))
    pixels = (np.clip(rgb,0,1)*255+.5).astype("uint8")
    rows = b"".join(b"\0"+row.tobytes() for row in pixels)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",SIZE,SIZE,8,2,0,0,0))
                     +chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b""))


def bake(soft, timber=False):
    rng = np.random.default_rng(1950 if timber else 1948+soft)
    def noise(nx, ny=None):
        ny = ny or nx
        src = rng.standard_normal((ny,nx),dtype=np.float32)
        for axis,n in enumerate((nx,ny)):
            t = np.arange(SIZE,dtype=np.float32)*n/SIZE
            i = t.astype(int)
            f = t-i
            f = (f*f*(3-2*f)).astype("f")
            src = src.T[i]*(1-f[:,None])+src.T[(i+1)%n]*f[:,None]
        return src

    # One repeat per 25 cm on the project's metric UV unwrap.
    bloom = .57*noise(6)+.36*noise(18)+.23*noise(63)
    stipple = noise(483 if soft else 897)
    brush = noise(1230,34)
    grain = noise(SIZE)
    scuffs = np.zeros((SIZE,SIZE),dtype="f")
    for _ in range(75 if soft else 255):
        x,y = rng.uniform(0,SIZE,2)
        angle = rng.normal(0,.38) if rng.random()<.76 else rng.uniform(0,np.pi)
        length = int(12+rng.exponential(58))
        t = np.arange(length*2)*.5
        pressure = np.sin(np.pi*t/length)*rng.uniform(.33,1)
        for d in range(rng.integers(1,5)):
            dist = d*rng.uniform(2,8)+.02*t*rng.normal()+.4*np.sin(t*.08)
            u = (x+t*np.sin(angle)+dist*np.cos(angle)).astype(int)%SIZE
            v = (y+t*np.cos(angle)-dist*np.sin(angle)).astype(int)%SIZE
            np.maximum.at(scuffs,(v,u),pressure*rng.uniform(.55,1,len(t)))
    # Feather across tile boundaries to keep the score visible through mip filtering.
    marks = scuffs + sum(np.roll(scuffs,d,axis)*.37 for axis in (0,1) for d in (-1,1))
    wear = np.clip(marks,0,1)
    height = stipple*(.27 if soft else .095)+grain*.045-wear*.7
    if not soft:
        height += brush*.065
    def slope(axis):
        return np.roll(height,1,axis)-np.roll(height,-1,axis)
    normal = np.stack((slope(1),-slope(0),np.ones_like(height)),axis=2)
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    tint = .45+.155*bloom+.07*stipple+.04*grain
    sheen = .50+.23*bloom+.11*stipple+.06*grain-wear*.65
    if timber:
        # Bend the longitudinal fibres around broad, irregular growth rings.
        # Sample periodic fields so the grain crosses every tile boundary.
        y = np.arange(SIZE,dtype="f")[:,None]
        x = np.arange(SIZE,dtype="f")[None,:]
        bend = 30*noise(3,3)+12*noise(6,6)+2*noise(15,18)
        # Elliptical whorls part the fibres around a few dark inclusions.
        # Wrapped distances keep both derivatives continuous at the tile edges.
        knots = np.zeros_like(bend)
        for cx,cy,rx,ry in ((.39,.91,132,56),(.83,.51,91,49),(.18,.32,178,74),
                             (.64,.98,105,47),(.6,.19,155,63)):
            dx = ((x-SIZE*cx+SIZE/2)%SIZE-SIZE/2)/rx
            dy = ((y-SIZE*cy+SIZE/2)%SIZE-SIZE/2)/ry + .22*dx
            radius = dx*dx+dy*dy
            bend -= 1.38*ry*dy*np.exp(-radius*.57)
            knots += np.exp(-radius*14)+.27*np.exp(-radius*2)*np.cos(20*radius)
        rows = (y+bend+.36*noise(65,180))%SIZE
        lo = rows.astype(int)%SIZE
        frac = (rows-np.floor(rows)).astype("f")
        def fibre(nx,ny):
            field = noise(nx,ny)
            cols = np.arange(SIZE)
            return field[lo,cols]*(1-frac)+field[(lo+1)%SIZE,cols]*frac
        rings = np.clip(fibre(5,88)-.76,0,1)*(.66+.18*noise(12,32))
        sap = fibre(9,59)
        threads = fibre(27,585)
        vessels = np.clip(fibre(76,952)-1.05,0,1)
        tint = .53+.082*sap+.055*threads-.16*rings-.22*vessels+.046*grain
        tint += .052*bloom-.34*knots+.024*noise(118,217)
        sheen = .48+.13*bloom+.26*vessels+.10*rings-.22*wear+.08*knots
        height = .04*grain+.038*threads-.16*vessels-.05*rings-.22*wear
        normal = np.stack((slope(1),-slope(0),np.ones_like(height)),axis=2)
        normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    if not soft:
        sheen += brush*.082
    return np.stack((tint,sheen,wear),axis=2),normal*.5+.5


if __name__ == "__main__":
    folder = ROOT / "Saved/LevelSurfaces"
    folder.mkdir(exist_ok=True,parents=True)
    for kind in (("timber",) if "--timber" in sys.argv else ("alloy","grip","timber")):
        masks,normal = bake(kind!="alloy",kind=="timber")
        png(folder/f"ld_armory_{kind}_mask.png",masks)
        png(folder/f"ld_armory_{kind}_normal.png",normal)
