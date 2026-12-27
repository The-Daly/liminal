"""L188. Centimetres, +X towards far facade, Z=0 paving. No UE dependency."""
from math import sin, cos, radians, log

MAP = "/Game/Expedition/Levels/L188/L188_Courtyard"
WARM = {(0,4), (3,2), (2,1)}
# Surface waypoints, starting at the sole PlayerStart.
APPROACH = [(-2280,0,360),(-1870,0,360),(-1870,-265,360),
            (-1410,-265,360),(-1410,0,360),(-1410,-265,360),
            (-875,-265,360),(-875,40,360),(140,40,360)]
LOOP = [(140,-1060,360),(1150,-1060,0),(1610,-1060,0),
        (1610,0,0),(2460,0,0),(2460,1060,0),(1150,1060,0),(140,1060,360)]
ROUTE = APPROACH + LOOP + APPROACH[::-1]
LIGHTS = [(-2160,0,602,105,540),(-1400,-245,599,62,420),
          (-875,-120,595,68,420),(-325,42,595,65,460)]
LIGHTS += [(x,y,1280,1460,2120) for x in (725,2225) for y in (-610,610)]
LIGHTS += [(630,y,525,72,670) for y in (-1040,1040)]

def layout():
    pieces = []
    def box(m,x,y,z,w,d,h,solid=False,yaw=0,pitch=0):
        assert min(w,d,h)>0
        pieces.append((m,x,y,z,w,d,h,solid,yaw,pitch))

    p, b, t = 'hotel_plaster','hotel_black','hotel_tile'
    # Offices and offset linen corridor
    for x,y,w,d,m in [(-1800,0,1200,840,'carpet'),(-600,-120,1200,560,'hotel_wood_dark')]:
        box(m,x,y,350,w,d,20,True)
        box('acoustic',x,y,650,w,d,20,True)
        for side in (-1,1):
            edge = y+side*d/2
            box('wallpaper' if x<-1200 else p,x,edge+side*10,500,w,20,280,True)
            box('skirting',x,edge-side*2,368,w,4,16)
            if x>-1200:
                box('hotel_wood',x,edge-side*3,452,w,6,9)
    box('wallpaper',-2410,0,500,20,840,280,True)
    box('wallpaper',-1200,135,500,20,570,280,True)
    box('skirting',-1200,-397,500,20,46,280,True)
    box(p,-660,-240,500,24,320,280,True)
    for x in (-520,-195):
        box('hotel_wood_dark',x,150,477,122,16,234,True)
        box('hotel_wood',x,140,472,103,5,222)
        box('metal',x-38,135,456,6,6,27)
        box('hotel_silver',x-29,129,460,24,6,4)
        for i in range(9):
            box('metal',x,136,383+i*3,58,3,1.7)
    for x,y,z,_,_ in LIGHTS[:4]:
        box('metal',x,y,636,126,52,8)
        for j in (-1,1):
            box('glow',x,y+j*11,631,116,19,3)
    for x in range(-2380,0,60):
        box('hotel_joint',x,0 if x<-1200 else -120,639,1,840 if x<-1200 else 560,2)
    # The borrowed hall. Successive door reveals collapse into 24 cm.
    box('wallpaper',-1620,0,500,10,334,280,True)
    box('skirting',-1613,0,367,5,334,14)
    box(b,-1627,0,517,4,314,204)
    for i in range(120):
        s = 1-i/123
        x = -1653+i*.2
        step = round(10*log(s))
        for side in (-1,1):
            shade = 'hotel_wood_dark' if step%4==2 else 'bone'
            box(shade,x,side*136*s,517,.2,4,182*s)
            box('hotel_joint',x,0,517+side*90*s,.2,274*s,2)
        box('hotel_green',x-.11,0,517-90*s,.1,140*s,2)
        if step%4==0:
            box('glow',x-.11,0,517+90*s,.1,65*s,2)
    box('hotel_wood_dark',-1650,0,413,22,326,6)
    for side in (-1,1):
        box(b,-1640,side*150,517,28,14,204)
    # Solid envelope with an opening only at the gallery.
    box('hotel_green',1500,0,-11,3000,2400,20,True)
    box('hotel_ceiling',1500,0,1810,3000,2400,20,True)
    for x in range(0,3001,100):
        box('hotel_joint',x,0,1799,1.5,2400,2)
    for y in range(-1200,1201,100):
        box('hotel_joint',1500,y,1799,3000,1.5,2)
    box(p,-10,0,175,20,2400,350,True)
    box(p,-10,0,680,20,2400,80,True)
    for x in (-22,3022):
        for y in (-1222,1222):
            box(p,x,y,900,44,44,1800,True)
    for y,d in [(-645,1110),(680,1040)]:
        box(p,-10,y,495,20,d,290,True)
    box('hotel_tile',150,0,348,300,2400,24,True)
    box(p,290,0,407,20,1820,94,True)
    box('hotel_wood_dark',290,0,457,29,1820,6)
    # Both stairs use actual 15 cm risers, no invisible ramps.
    for side in (-1,1):
        for i in range(24):
            x,h = 315+30*i,360-15*i
            box(t,x,1060*side,h/2,30,280,h,True)
            box('hotel_joint',x+12,1060*side,h+.4,5,280,.8)
            box(p,x,915*side,(h+94)/2,30,18,h+94,True)
        # Sloping cap covers the full stepped parapet.
        box('hotel_wood_dark',660,915*side,283,805,25,16,pitch=-26.56505)
        if side==1:
            box(p,660,1060,601,720,280,22,True)
            for x in (410,630,850):
                box(p,x,915,365,54,22,436,True)
            box('hotel_wood_dark',660,907,555,720,6,14)
        for x in (590,930):
            box(p,x,1060*side,587,32,280,30)
            box('glow',x,1060*side,570,14,215,5)
        box(p,660,915*side,585,720,20,34)
        for x in (310,1010):
            box(p,x,915*side,290,25,26,580,True)

    # Real recesses. Local x points into the room, y follows its wall.
    def facade(cx,cy,angle,count,pitch,first=0):
        a = radians(angle)
        def part(m,x,y,z,w,d,h,solid=False):
            box(m,cx+x*cos(a)-y*sin(a),cy+x*sin(a)+y*cos(a),z,w,d,h,solid,angle)
        length = count*pitch
        part(p,-34,0,900+180*first,20,length,1800-360*first,True)
        for z in (1750,1780):
            part('hotel_cove',8,0,z,30,length,13)
        for row in range(first,5):
            base = row*360
            part(p,-12,0,base+41,24,length,82,True)
            part(p,-12,0,base+316,24,length,88,True)
            part('hotel_seam',1,0,base+3,3,length,3)
            for col in range(count):
                y = (col-(count-1)/2)*pitch
                lit = angle==180 and (count-1-col,row) in WARM
                for side in (-1,1):
                    part(p,-12,y+side*(pitch+254)/4,base+177,24,(pitch-254)/2,190,True)
                    part(b,-6,y+side*123,base+177,12,8,190)
                    part(b,-6,y,base+177+side*91,12,240,8)
                part('void',-22,y,base+177,4,254,190)
                part('hotel_silver',2,y,base+80,17,269,5)
                part(b,-3,y,base+177,9,8,180)
                part(b,-3,y,base+230,9,240,5)
                if lit:
                    for j in range(30):
                        part('hotel_lit' if j%3 else 'hotel_wood',-16,y-116+j*8,base+177,5,8,177)
                else:
                    for j in range(4+(col+2*row)%6):
                        part('hotel_curtain',-16,(y-114+j*8) if (row+col)%2 else (y+114-j*8),base+177,5,6,177)
    facade(3000,0,180,4,600)
    facade(1500,-1200,90,6,500)
    facade(1500,1200,-90,6,500)
    facade(0,0,0,4,600,2)
    # Gallery piers and inset timber panels below the gallery.
    for y in range(-900,901,300):
        box(p,264,y,167,68,32,338,True)
        box('hotel_joint',264,y,14,73,37,30)
        box('hotel_cove',264,y,314,78,42,40)
        if y<900:
            box('hotel_wood_dark',3,y+150,150,6,265,298)
            for j in range(20):
                box('hotel_wood',9,y+26+j*13,150,6,9,296)
    # Twin condenser in the back right corner.
    box('hotel_silver',2964,645,49,68,198,100,True)
    for y in (598,692):
        box('metal',2928,y,49,6,84,84)
        for j in range(19):
            box('hotel_silver',2924,y,13+j*4,3,81,1.4)
        for j in range(7):
            box('hotel_silver',2922,y-36+j*12,49,3,2,81)
    # Flush radial inlay and crossing paths
    for y in (-1060,1060):
        box(t,2010,y,-.8,1980,260,1)
    for x in (1610,2460):
        box(t,x,0,-.6,200,1860,1)
    box(t,1650,0,-.4,2700,190,1)
    for angle in (45,-45):
        box(t,1610,0,-.2 if angle>0 else 0,2800,120,1,False,angle)
    for i in range(72):
        a = radians(i*5)
        for r,w,m in [(413,26,'hotel_joint'),(375,50,t),(225,216,'hotel_wood')]:
            box(m,1610+r*cos(a),r*sin(a),0.3+i*.005,w,2*(r+w/2)*.044,1,False,i*5)
    box('hotel_wood_dark',1610,0,1,235,235,1)
    return pieces
