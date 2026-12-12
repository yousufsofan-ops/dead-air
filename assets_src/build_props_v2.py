# DEAD AIR props v2 — detailed van + environment props (same names/pivots as v1)
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(5)
def pick(a): return random.choice(a)
M=H.mat
metal=M('p_metal',(0.42,0.44,0.46),rough=0.45,metal=0.6); dmetal=M('p_dmetal',(0.2,0.21,0.22),rough=0.6,metal=0.5); wood=M('p_wood',(0.5,0.36,0.2),rough=0.9); wood2=M('p_wood2',(0.36,0.25,0.13),rough=0.9)
rust=M('p_rust',(0.4,0.22,0.12),rough=0.95); paint=M('p_paint',(0.3,0.45,0.42),rough=0.7); cloth=M('p_cloth',(0.55,0.55,0.5),rough=1.0); black=M('p_black',(0.03,0.03,0.03),rough=0.8)
screen=M('p_screen',(0.2,0.8,0.7),emit=(0.2,0.9,0.7),estr=2.0); tube=M('p_tube',(1.0,0.95,0.85),emit=(1.0,0.95,0.8),estr=3.0); redl=M('p_redlight',(1,0.1,0.05),emit=(1,0.1,0.05),estr=4); amber=M('p_amber',(1.0,0.65,0.15),emit=(1.0,0.6,0.1),estr=3)
hazard=M('p_hazard',(0.9,0.7,0.1),rough=0.7); glass=M('p_glass',(0.3,0.45,0.5),alpha=0.35,rough=0.1); white=M('p_white',(0.85,0.85,0.82),rough=0.7); yellow=M('p_yellow',(0.9,0.75,0.1),rough=0.7)
paper=M('p_paper',(0.85,0.8,0.65),rough=1.0); grime=M('p_grime',(0.12,0.11,0.1),rough=1.0); green=M('p_green',(0.2,0.45,0.25),rough=0.7); blue=M('p_blue',(0.2,0.3,0.55),rough=0.7); brass=M('p_brass',(0.75,0.6,0.3),rough=0.35,metal=0.8); ledg=M('p_ledg',(0.2,1,0.3),emit=(0.2,1,0.3),estr=3); concrete=M('p_concrete',(0.45,0.45,0.42),rough=1.0)
def rivets(p,pts,m=None,r=0.03,bone=None):
    for (x,y,z) in pts: p.add('sph',(r*2,r*2,r*2),(x,y,z),m or metal,bone=bone,seg=5)
def scuffs(p,n,box,m=None):
    (x0,x1),(y0,y1),(z0,z1)=box
    for i in range(n): p.add('box',(random.uniform(0.05,0.2),0.01,random.uniform(0.02,0.08)),(random.uniform(x0,x1),y0,random.uniform(z0,z1)),m or grime,rot=(0,0,random.uniform(-30,30)))

# ================= VAN =================
C='VAN'; H.clear_coll(C)
vp=M('van_paint',(0.13,0.24,0.25),rough=0.5,metal=0.2); stripe=M('van_stripe',(1.0,0.7,0.25),rough=0.6); tire=M('van_tire',(0.06,0.06,0.06),rough=0.95); vin=M('van_interior',(0.32,0.3,0.28),rough=0.9)
hl=M('van_head',(1,0.95,0.8),emit=(1,0.95,0.8),estr=4); vbeacon=M('van_beacon',(1,0.6,0.1),emit=(1,0.55,0.1),estr=5); vlamp=M('van_lamp',(1,0.85,0.6),emit=(1,0.85,0.6),estr=2.5); seat=M('van_seat',(0.25,0.22,0.2),rough=0.9); chrome=M('van_chrome',(0.8,0.8,0.82),rough=0.2,metal=0.9); mud=M('van_mud',(0.22,0.18,0.12),rough=1.0)
v=H.B('Van',C)
v.add('box',(2.3,3.6,0.08),(0,1.15,0.49),vin); v.add('box',(2.3,3.6,0.08),(0,1.15,2.36),vp)
v.add('box',(0.08,3.6,1.95),(1.11,1.15,1.42),vp); v.add('box',(0.08,3.6,1.95),(-1.11,1.15,1.42),vp); v.add('box',(2.3,0.08,1.95),(0,-0.62,1.42),vp)
for s in (1,-1):
    v.add('box',(0.02,3.6,0.22),(s*1.16,1.15,1.3),stripe); v.add('box',(0.02,3.6,0.05),(s*1.16,1.15,1.55),stripe)
    v.add('box',(0.03,0.9,0.5),(s*1.165,0.6,1.0),white)                      # company badge panel
    v.add('box',(0.04,0.5,0.06),(s*1.18,0.6,1.1),black); v.add('box',(0.04,0.3,0.06),(s*1.18,0.55,0.95),black)
    for i in range(5): v.add('box',(0.02,0.1,0.35),(s*1.16,-0.4+i*0.75,1.42),dmetal)  # panel ribs
    v.add('box',(0.02,0.6,0.25),(s*1.16,2.2,0.7),mud)
    v.add('box',(0.06,0.5,0.14),(s*1.14,-0.2,0.62),dmetal)                   # side step
# cab
v.add('box',(2.2,2.0,1.0),(0,-1.7,0.95),vp); v.add('box',(2.1,1.3,0.9),(0,-1.35,1.85),vp)
v.add('box',(2.0,0.06,0.8),(0,-2.05,1.85),glass,rot=(25,0,0)); v.add('box',(2.02,0.04,0.06),(0,-2.03,2.2),dmetal,rot=(25,0,0))
for s in (1,-1):
    v.add('box',(0.06,1.0,0.6),(s*1.06,-1.3,1.85),glass); v.add('box',(0.02,1.02,0.05),(s*1.08,-1.3,1.55),dmetal)
    v.add('box',(0.08,0.55,0.04),(s*1.1,-1.3,1.2),chrome)                        # door handle bar
    v.add('box',(0.14,0.22,0.18),(s*1.22,-1.9,1.75),black); v.add('box',(0.02,0.16,0.12),(s*1.3,-1.9,1.75),chrome)  # mirrors
    v.add('box',(0.05,0.04,0.35),(s*1.09,-1.05,1.5),dmetal)                      # door seam
    v.add('cyl',(0.6,0.6,0.32),(s*1.0,-1.8,0.75),vp,rot=(0,90,0),seg=14)         # wheel arches
    v.add('cyl',(0.6,0.6,0.32),(s*1.0,2.0,0.75),vp,rot=(0,90,0),seg=14)
v.add('box',(1.9,0.1,0.35),(0,-2.7,1.2),dmetal)                                   # grille
for i in range(5): v.add('box',(1.8,0.03,0.03),(0,-2.76,1.05+i*0.07),chrome)
v.add('box',(2.3,0.3,0.4),(0,-2.75,0.75),dmetal); v.add('box',(0.5,0.02,0.16),(0,-2.91,0.62),white); v.add('box',(0.4,0.01,0.1),(0,-2.92,0.62),black)  # bumper + plate
v.mirror('box',(0.32,0.06,0.2),(0.75,-2.88,1.05),hl); v.mirror('box',(0.36,0.02,0.24),(0.75,-2.87,1.05),chrome)
v.mirror('box',(0.16,0.06,0.08),(0.95,-2.9,0.78),amber)                            # fog lights
v.mirror('box',(0.22,0.06,0.12),(0.85,2.96,1.0),redl); v.mirror('box',(0.26,0.02,0.16),(0.85,2.95,1.0),dmetal)
v.add('box',(2.3,0.25,0.3),(0,2.98,0.55),dmetal); v.add('box',(0.5,0.02,0.16),(0,3.1,0.55),white)   # rear bumper + plate
v.add('cyl',(0.08,0.08,0.4),(0.8,2.9,0.3),dmetal,rot=(90,0,0),seg=8)                              # exhaust
for x,y in ((1.0,-1.8),(-1.0,-1.8),(1.0,2.0),(-1.0,2.0)):
    v.add('cyl',(0.84,0.84,0.3),(x,y,0.42),tire,rot=(0,90,0),seg=16); v.add('cyl',(0.44,0.44,0.32),(x,y,0.42),chrome,rot=(0,90,0),seg=8)
    for k in range(6): v.add('sph',(0.05,0.05,0.05),(x+(0.17 if x>0 else -0.17),y+_m.sin(k)*0.25,0.42+_m.cos(k)*0.25),dmetal,seg=4)
    for k in range(8): v.add('box',(0.32,0.08,0.06),(x,y+_m.sin(k*0.785)*0.8,0.42+_m.cos(k*0.785)*0.8),black,rot=(k*45,0,0))  # tread
    v.add('box',(0.3,0.25,0.35),(x,y+0.55,0.3),mud)                                                  # mud flaps
# roof rack, ladder, beacon, antenna, spare tyre
v.add('box',(1.8,2.6,0.08),(0,1.0,2.46),dmetal)
for i in range(4): v.add('box',(1.8,0.05,0.12),(0,-0.2+i*0.8,2.5),dmetal)
v.add('box',(0.5,0.3,0.2),(0,-0.9,2.5),vbeacon); v.add('box',(0.56,0.36,0.04),(0,-0.9,2.42),chrome); v.add('cyl',(0.03,0.03,1.2),(0.9,2.0,3.0),metal,seg=5); v.add('sph',(0.06,0.06,0.06),(0.9,2.0,3.6),redl,seg=5)
v.add('cyl',(0.84,0.84,0.22),(-0.5,1.0,2.6),tire,seg=16)                                   # spare tyre on roof
v.add('box',(0.5,0.5,0.4),(0.5,1.6,2.7),green); v.add('box',(0.52,0.52,0.03),(0.5,1.6,2.9),dmetal)  # jerry can / crate
for i in range(5): v.add('box',(0.4,0.04,0.04),(1.19,2.6,0.6+i*0.4),dmetal)            # rear ladder
v.add('box',(0.04,0.04,2.0),(1.0,2.6,1.6),dmetal); v.add('box',(0.04,0.04,2.0),(1.38,2.6,1.6),dmetal)
# interior: shelves with gear, seats, dash, console
for s in (1,-1):
    for z in (0.95,1.5): v.add('box',(0.4,3.0,0.04),(s*0.88,1.2,z),dmetal)
    for i in range(4): v.add('box',(0.3,0.3,0.25),(s*0.88,0.0+i*0.7,1.08),pick([green,blue,paper,dmetal]))
    v.add('cyl',(0.14,0.14,0.4),(s*0.88,2.2,1.7),redl if s>0 else dmetal,seg=8)      # fire extinguisher / bottle
    v.add('box',(0.3,0.2,0.08),(s*0.88,-0.3,1.54),white); v.add('box',(0.1,0.02,0.05),(s*0.88,-0.41,1.54),redl)  # first aid
v.add('box',(1.2,1.6,0.06),(0,1.2,2.3),vlamp); v.add('box',(1.3,1.7,0.03),(0,1.2,2.34),dmetal)
v.add('box',(1.4,0.35,0.9),(0,-0.4,0.98),dmetal); v.add('box',(1.0,0.05,0.5),(0,-0.25,1.7),screen,rot=(-15,0,0)); v.add('box',(1.3,0.4,0.05),(0,-0.4,1.44),dmetal)
for i in range(6): v.add('box',(0.08,0.06,0.04),(-0.5+i*0.2,-0.3,1.47),pick([redl,amber,ledg,black]))     # console buttons
v.add('cyl',(0.12,0.12,0.03),(0.5,-0.32,1.47),black,seg=8)                                            # dial
v.add('box',(0.6,0.14,0.18),(-0.4,-0.3,1.6),black); v.add('cyl',(0.02,0.02,0.6),(-0.4,-0.3,1.95),metal,seg=4)  # radio set
for s in (1,-1):
    v.add('box',(0.55,0.55,0.15),(s*0.55,-1.5,1.05),seat); v.add('box',(0.55,0.15,0.6),(s*0.55,-1.25,1.4),seat); v.add('box',(0.45,0.1,0.2),(s*0.55,-1.22,1.78),seat)
v.add('box',(2.0,0.4,0.3),(0,-2.35,1.45),dmetal); v.add('cyl',(0.32,0.32,0.04),(0.55,-2.1,1.55),black,rot=(70,0,0),seg=12)  # dash + wheel
v.build()
for s,nm in ((1,'Door_R'),(-1,'Door_L')):
    d=H.B(nm,C); d.add('box',(1.1,0.07,1.9),(s*0.55,0.035,1.42),vp); d.add('box',(0.9,0.02,0.3),(s*0.55,0.075,1.3),stripe); d.add('box',(0.05,0.1,0.25),(s*0.15,0.1,1.2),chrome)
    d.add('box',(0.7,0.04,0.5),(s*0.55,0.08,1.9),glass); d.add('box',(0.74,0.02,0.04),(s*0.55,0.09,1.65),dmetal); d.add('box',(0.06,0.06,0.2),(s*1.08,0.0,0.8),dmetal); d.add('box',(0.06,0.06,0.2),(s*1.08,0.0,2.0),dmetal)
    ob=d.build(loc=(s*1.13,2.95,0)); ob.rotation_euler=(0,0,_m.radians(-115*s))
print(H.export(C,'van.glb',animations=False))

# ================= PROPS =================
C='PROPS'; H.clear_coll(C)
def P(name): return H.B(name,C)
p=P('crate'); p.add('box',(1.0,1.0,0.9),(0,0,0.45),wood); [p.add('box',(1.04,1.04,0.06),(0,0,z),wood2) for z in (0.1,0.45,0.8)]; p.mirror('box',(0.06,1.04,0.92),(0.49,0,0.46),wood2)
for (x,y) in [(0.5,0.5),(-0.5,0.5),(0.5,-0.5),(-0.5,-0.5)]: p.add('box',(0.08,0.08,0.92),(x,y,0.45),dmetal)
rivets(p,[(0.52,0.4,0.85),(0.52,-0.4,0.85),(0.52,0.4,0.08),(0.52,-0.4,0.08),(-0.52,0.4,0.85),(-0.52,-0.4,0.85)],r=0.025); p.add('box',(0.4,0.01,0.25),(0,-0.515,0.55),paper); p.add('box',(0.3,0.005,0.04),(0,-0.52,0.62),black); p.add('box',(0.2,0.005,0.03),(0,-0.52,0.5),black); p.build()
p=P('desk'); p.add('box',(1.6,0.8,0.06),(0,0,0.74),wood); [p.add('box',(0.06,0.06,0.72),(x,y,0.36),dmetal) for x in (-0.75,0.75) for y in (-0.35,0.35)]; p.add('box',(0.5,0.7,0.5),(0.5,0,0.45),wood2)
for z in (0.3,0.45,0.6): p.add('box',(0.44,0.02,0.1),(0.5,-0.36,z),wood); p.add('box',(0.12,0.02,0.02),(0.5,-0.375,z),brass)
p.add('box',(0.5,0.08,0.4),(-0.3,0.2,1.0),black); p.add('box',(0.44,0.02,0.3),(-0.3,0.155,1.0),screen); p.add('box',(0.1,0.1,0.2),(-0.3,0.25,0.85),black)
p.add('box',(0.45,0.16,0.03),(-0.3,-0.1,0.78),dmetal); [p.add('box',(0.03,0.03,0.01),(-0.5+i*0.05,-0.1+j*0.045,0.8),black) for i in range(9) for j in range(3)]
p.add('box',(0.3,0.22,0.02),(0.2,-0.2,0.78),paper,rot=(0,0,12)); p.add('box',(0.28,0.2,0.02),(0.25,-0.15,0.8),paper,rot=(0,0,-8)); p.add('cyl',(0.09,0.09,0.1),(0.55,0.25,0.82),white,seg=8); p.add('cyl',(0.12,0.12,0.25),(-0.65,0.3,0.9),black,seg=8); p.build()
p=P('locker'); p.add('box',(0.6,0.5,1.9),(0,0,0.95),paint); p.add('box',(0.5,0.02,1.7),(0,-0.26,0.95),dmetal); [p.add('box',(0.3,0.03,0.02),(0,-0.28,z),black) for z in (1.5,1.4,1.3,0.5,0.4)]; p.add('box',(0.04,0.04,0.12),(0.2,-0.28,0.95),metal); p.add('box',(0.03,0.03,0.3),(-0.2,-0.29,0.8),dmetal); p.add('box',(0.16,0.01,0.05),(0,-0.28,1.75),white); scuffs(p,5,((-0.25,0.25),(-0.275,-0.27),(0.1,1.8))); rivets(p,[(0.24,-0.27,1.85),(-0.24,-0.27,1.85),(0.24,-0.27,0.05),(-0.24,-0.27,0.05)],r=0.015); p.build()
p=P('shelf'); [p.add('box',(1.2,0.5,0.04),(0,0,z),metal) for z in (0.05,0.6,1.2,1.8)]; [p.add('box',(0.04,0.04,1.84),(x,y,0.92),dmetal) for x in (-0.58,0.58) for y in (-0.23,0.23)]
p.add('box',(0.4,0.3,0.3),(-0.3,0,0.8),wood2); p.add('cyl',(0.2,0.2,0.3),(0.35,0,0.2),rust,seg=8); p.add('box',(0.3,0.25,0.25),(0.3,0,1.35),paper); [p.add('cyl',(0.07,0.07,0.2),(-0.45+i*0.12,0.1,1.9),pick([white,green,redl,blue]),seg=6) for i in range(7)]; [p.add('cyl',(0.09,0.09,0.12),(-0.4+i*0.2,-0.1,0.68),pick([white,rust,dmetal]),seg=6) for i in range(4)]; p.add('box',(0.3,0.4,0.1),(0.3,0,0.65),blue); p.add('box',(0.22,0.18,0.14),(-0.3,0.1,1.27),green); p.build()
p=P('barrel'); p.add('cyl',(0.6,0.6,0.9),(0,0,0.45),rust,seg=14); [p.add('cyl',(0.63,0.63,0.04),(0,0,z),dmetal,seg=14) for z in (0.15,0.45,0.75)]; p.add('cyl',(0.58,0.58,0.02),(0,0,0.91),dmetal,seg=14); p.add('cyl',(0.08,0.08,0.03),(0.2,0,0.93),metal,seg=8); p.add('box',(0.3,0.005,0.2),(0,-0.3,0.5),hazard); p.add('box',(0.2,0.005,0.03),(0,-0.305,0.52),black); p.add('sph',(0.14,0.06,0.18),(0.25,-0.22,0.3),rust,seg=6); p.build()
p=P('chair'); p.add('box',(0.5,0.5,0.05),(0,0,0.45),wood); p.add('box',(0.46,0.46,0.04),(0,0,0.49),seat if False else M('p_cushion',(0.4,0.2,0.18),rough=0.95)); p.add('box',(0.5,0.05,0.5),(0,0.23,0.72),wood); [p.add('box',(0.05,0.03,0.4),(x,0.23,0.72),wood) for x in (-0.15,0,0.15)]; [p.add('box',(0.04,0.04,0.45),(x,y,0.22),dmetal) for x in (-0.22,0.22) for y in (-0.22,0.22)]; p.add('box',(0.44,0.04,0.04),(0,-0.22,0.25),dmetal); p.add('box',(0.44,0.04,0.04),(0,0.22,0.25),dmetal); p.build()
p=P('bed'); p.add('box',(1.0,2.0,0.25),(0,0,0.3),dmetal); p.add('box',(0.96,1.9,0.18),(0,0,0.5),cloth); p.add('box',(0.9,1.2,0.06),(0,0.3,0.62),M('p_blanket',(0.3,0.35,0.3),rough=1.0)); p.add('box',(0.5,0.3,0.12),(0,-0.75,0.65),white); p.add('box',(1.0,0.06,0.7),(0,0.98,0.5),dmetal); [p.add('box',(0.04,0.06,0.5),(-0.4+i*0.2,0.98,0.55),dmetal) for i in range(5)]; p.add('box',(1.0,0.06,0.4),(0,-0.98,0.4),dmetal); [p.add('box',(0.06,0.06,0.3),(x,y,0.15),dmetal) for x in (-0.47,0.47) for y in (-0.95,0.95)]; [p.add('cyl',(0.08,0.08,0.04),(x,y,0.03),black,rot=(0,90,0),seg=6) for x in (-0.47,0.47) for y in (-0.95,0.95)]; scuffs(p,4,((-0.4,0.4),(-0.5,-0.5),(0.3,0.6)),M('p_stain',(0.25,0.18,0.12))); p.build()
p=P('cart'); p.add('box',(0.8,0.6,0.05),(0,0,0.85),metal); p.add('box',(0.8,0.6,0.05),(0,0,0.4),metal); [p.add('box',(0.04,0.04,0.85),(x,y,0.5),dmetal) for x in (-0.38,0.38) for y in (-0.28,0.28)]; [p.add('cyl',(0.12,0.12,0.06),(x,y,0.06),black,rot=(0,90,0),seg=8) for x in (-0.3,0.3) for y in (-0.22,0.22)]; p.add('box',(0.04,0.04,0.3),(0.4,0,1.0),dmetal); p.add('box',(0.04,0.64,0.04),(0.4,0,1.15),dmetal)
p.add('box',(0.3,0.3,0.25),(0.1,0,1.0),wood2); p.add('cyl',(0.12,0.12,0.2),(-0.25,0.15,0.98),white,seg=6); p.add('box',(0.2,0.14,0.1),(-0.2,-0.15,0.93),paper); p.add('box',(0.5,0.4,0.15),(0,0,0.5),green); p.add('box',(0.2,0.4,0.12),(0.25,0,0.49),blue); p.build()
p=P('tank'); p.add('cyl',(1.0,1.0,1.8),(0,0,0.95),paint,seg=18); p.add('sph',(1.0,1.0,0.5),(0,0,1.85),paint,seg=18,smooth=True); [p.add('box',(0.15,0.15,0.1),(x,y,0.05),dmetal) for x in (-0.35,0.35) for y in (-0.35,0.35)]; [p.add('cyl',(1.03,1.03,0.04),(0,0,z),dmetal,seg=18) for z in (0.4,1.0,1.6)]
rivets(p,[(_m.sin(a)*0.51,_m.cos(a)*0.51,z) for a in [i*0.6 for i in range(11)] for z in (0.4,1.6)],r=0.02)
p.add('cyl',(0.16,0.16,1.0),(0.5,0,1.4),rust,rot=(0,90,0),seg=8); p.add('cyl',(0.28,0.28,0.06),(0,-0.5,1.2),dmetal,rot=(90,0,0),seg=12); p.add('cyl',(0.2,0.2,0.05),(0,-0.53,1.2),white,rot=(90,0,0),seg=12); p.add('box',(0.02,0.01,0.08),(0,-0.56,1.22),redl,rot=(0,0,30))
p.add('cyl',(0.3,0.3,0.06),(0.3,-0.45,0.7),brass,rot=(90,0,0),seg=10); [p.add('box',(0.28,0.04,0.03),(0.3,-0.49,0.7),brass,rot=(0,0,a)) for a in (0,60,120)]  # valve wheel
p.add('box',(0.2,0.005,0.15),(0,-0.51,1.6),hazard); scuffs(p,5,((-0.3,0.3),(-0.5,-0.5),(0.1,1.1)),rust); p.build()
p=P('pipe'); p.add('cyl',(0.3,0.3,4.0),(0,0,0),rust,rot=(0,90,0),seg=12); [p.add('cyl',(0.36,0.36,0.12),(x,0,0),dmetal,rot=(0,90,0),seg=12) for x in (-1.6,0.2,1.6)]; [p.add('box',(0.1,0.4,0.5),(x,0,0.2),dmetal) for x in (-1.0,1.0)]; p.add('cyl',(0.2,0.2,0.6),(0.9,0,-0.3),rust,seg=8); p.add('cyl',(0.26,0.26,0.05),(0.9,0,-0.6),dmetal,seg=8); p.add('cyl',(0.24,0.24,0.04),(-0.5,-0.2,0),brass,rot=(90,0,0),seg=8); [p.add('box',(0.22,0.03,0.03),(-0.5,-0.22,0),brass,rot=(0,0,a)) for a in (0,90)]
rivets(p,[(x,_m.sin(a)*0.36,_m.cos(a)*0.36) for x in (-1.6,0.2,1.6) for a in [i*1.05 for i in range(6)]],r=0.02); [p.add('sph',(0.1,0.08,0.05),(random.uniform(-1.8,1.8),-0.28,random.uniform(-0.1,0.1)),M('p_wet',(0.2,0.25,0.25),rough=0.1),seg=5) for i in range(4)]; p.build()
p=P('cabinet'); p.add('box',(0.9,0.5,1.2),(0,0,0.6),paint); [p.add('box',(0.8,0.02,0.34),(0,-0.26,z),dmetal) for z in (0.25,0.6,0.95)]; [p.add('box',(0.2,0.04,0.03),(0,-0.28,z+0.02),metal) for z in (0.25,0.6,0.95)]; [p.add('box',(0.1,0.01,0.05),(0.3,-0.28,z+0.1),paper) for z in (0.25,0.6,0.95)]; p.add('box',(0.8,0.06,0.3),(0.05,-0.42,0.6),dmetal); p.add('box',(0.3,0.2,0.02),(0.1,-0.35,0.78),paper); scuffs(p,4,((-0.4,0.4),(-0.27,-0.27),(0.05,1.15))); p.build()
p=P('pallet'); [p.add('box',(1.2,0.12,0.03),(0,y,0.14),wood) for y in (-0.42,-0.21,0,0.21,0.42)]; [p.add('box',(0.1,1.0,0.1),(x,0,0.07),wood2) for x in (-0.55,0,0.55)]; [p.add('box',(1.2,0.1,0.03),(0,y,0.015),wood2) for y in (-0.4,0,0.4)]; p.add('box',(0.5,0.4,0.35),(0.2,0.1,0.33),paper); p.add('box',(0.5,0.4,0.03),(0.2,0.1,0.52),M('p_tape',(0.6,0.5,0.3))); p.build()
p=P('cot'); p.add('box',(0.7,1.9,0.04),(0,0,0.4),cloth); p.add('box',(0.66,1.1,0.05),(0,0.3,0.44),M('p_blanket',(0.3,0.35,0.3))); p.add('box',(0.4,0.25,0.1),(0,-0.75,0.45),white); [p.add('box',(0.04,0.04,0.42),(x,y,0.2),dmetal,rot=(0,25*(1 if x>0 else -1),0)) for x in (-0.3,0.3) for y in (-0.85,0.85)]; p.add('box',(0.74,1.94,0.03),(0,0,0.42),dmetal); [p.add('box',(0.74,0.03,0.03),(0,y,0.05),dmetal) for y in (-0.85,0.85)]; p.add('box',(0.2,0.3,0.1),(0.2,0.7,0.05),black); p.build()
p=P('mascot'); mc=M('p_mascot',(0.85,0.25,0.5),rough=0.8); mc2=M('p_mascot2',(0.95,0.85,0.4),rough=0.8); p.add('box',(0.7,0.5,0.9),(0,0,0.85),mc); p.add('box',(0.5,0.52,0.3),(0,0,0.5),mc2); p.add('sph',(1.0,0.9,0.95),(0,0,1.8),mc,seg=14,smooth=True); p.mirror('sph',(0.3,0.3,0.3),(0.42,0,2.3),mc,seg=8); p.mirror('sph',(0.16,0.16,0.16),(0.42,-0.05,2.3),mc2,seg=6)
p.mirror('sph',(0.2,0.1,0.24),(0.18,-0.42,1.9),white,seg=8); p.mirror('sph',(0.09,0.06,0.11),(0.18,-0.47,1.88),black,seg=6); p.add('sph',(0.03,0.03,0.03),(-0.2,-0.5,1.95),white,seg=4)
p.add('box',(0.5,0.08,0.06),(0,-0.46,1.6),black); [p.add('box',(0.06,0.06,0.1),(-0.18+i*0.09,-0.47,1.62),white) for i in range(5)]; p.add('sph',(0.14,0.12,0.12),(0,-0.48,1.74),black,seg=6)
p.add('box',(0.4,0.1,0.14),(0,-0.26,1.35),black); p.mirror('box',(0.16,0.08,0.24),(0.2,-0.26,1.35),redl,rot=(0,0,20))   # bow tie
p.mirror('cyl',(0.16,0.16,0.7),(0.42,0,0.9),mc,seg=6); p.mirror('sph',(0.22,0.22,0.22),(0.44,-0.05,0.5),white,seg=8); p.mirror('cyl',(0.2,0.2,0.5),(0.18,0,0.25),mc,seg=6); p.mirror('box',(0.26,0.4,0.12),(0.18,-0.05,0.06),black)
for i in range(6): p.add('box',(random.uniform(0.05,0.15),0.02,random.uniform(0.05,0.15)),(random.uniform(-0.4,0.4),-0.47,random.uniform(1.4,2.2)),grime,rot=(0,0,random.uniform(0,90)))   # paint chips
p.build()
p=P('generator'); p.add('box',(1.4,0.8,0.9),(0,0,0.55),yellow); p.add('box',(1.44,0.84,0.1),(0,0,0.06),dmetal); p.add('box',(1.44,0.84,0.04),(0,0,1.0),dmetal); p.add('cyl',(0.5,0.5,0.7),(-0.3,0,0.6),dmetal,rot=(0,90,0),seg=12); [p.add('box',(0.02,0.5,0.5),(-0.62+i*0.1,0,0.6),black) for i in range(4)]
p.add('cyl',(0.12,0.12,0.5),(0.5,0.2,1.2),rust,seg=8); p.add('cyl',(0.16,0.16,0.08),(0.5,0.2,1.45),dmetal,seg=8); p.add('box',(0.3,0.2,0.3),(0.4,-0.3,1.1),dmetal); p.add('box',(0.04,0.04,0.35),(0.4,-0.42,1.3),metal,rot=(30,0,0)); p.add('sph',(0.08,0.08,0.08),(0.4,-0.5,1.42),redl,seg=6)
p.add('box',(0.5,0.06,0.25),(-0.2,-0.42,1.05),screen); [p.add('box',(0.06,0.04,0.06),(-0.4+i*0.1,-0.44,0.85),pick([redl,ledg,amber,black])) for i in range(5)]; p.add('cyl',(0.1,0.1,0.04),(0.1,-0.43,0.85),black,rot=(90,0,0),seg=8)
p.add('cyl',(0.12,0.12,0.06),(0.55,0.3,1.03),black,seg=8); [p.add('cyl',(0.03,0.03,0.6),(0.7,0.2+i*0.12,0.3),black,rot=(0,60,0),seg=4) for i in range(3)]; rivets(p,[(x,-0.41,z) for x in (-0.6,0.6) for z in (0.2,0.9)],r=0.02); scuffs(p,5,((-0.6,0.6),(-0.41,-0.41),(0.15,0.95))); p.build()
p=P('door'); p.add('box',(0.95,0.06,2.1),(0.475,0,1.05),wood2); [p.add('box',(0.6,0.02,h),(0.475,y,z),wood) for (h,z) in ((0.9,1.4),(0.6,0.45)) for y in (-0.035,0.035)]; p.add('box',(0.12,0.05,0.04),(0.8,-0.05,1.0),metal); p.add('box',(0.12,0.05,0.04),(0.8,0.05,1.0),metal); p.add('cyl',(0.06,0.06,0.02),(0.8,-0.04,1.0),brass,rot=(90,0,0),seg=8); p.add('box',(0.02,0.02,0.05),(0.8,-0.05,0.93),black)
[p.add('box',(0.04,0.08,0.12),(0.02,0,z),dmetal) for z in (0.3,1.05,1.8)]; p.add('box',(0.25,0.01,0.08),(0.475,-0.04,1.75),brass); p.add('box',(0.18,0.005,0.02),(0.475,-0.046,1.76),black); p.add('box',(0.16,0.005,0.2),(0.475,-0.04,1.15),glass); scuffs(p,4,((0.2,0.75),(-0.04,-0.04),(0.1,0.5)),grime); p.build()
p=P('doorframe'); p.add('box',(0.08,0.14,2.16),(-0.04,0,1.08),dmetal); p.add('box',(0.08,0.14,2.16),(1.0,0,1.08),dmetal); p.add('box',(1.12,0.14,0.1),(0.48,0,2.17),dmetal); p.add('box',(0.14,0.2,0.04),(0.48,0,2.24),dmetal); p.add('box',(0.5,0.02,0.08),(0.48,-0.08,2.28),white); p.add('box',(0.3,0.005,0.02),(0.48,-0.09,2.28),black); p.build()
p=P('blastdoor'); p.add('box',(2.4,0.16,2.6),(0,0,1.3),dmetal); [p.add('box',(0.25,0.02,2.5),(x,-0.09,1.3),hazard) for x in (-0.9,-0.3,0.3,0.9)]; [p.add('box',(0.25,0.02,2.5),(x,-0.09,1.3),black) for x in (-0.6,0.0,0.6)]; p.add('box',(0.6,0.06,0.3),(0,-0.11,1.5),metal); p.add('cyl',(0.5,0.5,0.1),(0,-0.13,1.5),black,rot=(90,0,0),seg=14); [p.add('box',(0.46,0.04,0.04),(0,-0.17,1.5),metal,rot=(0,0,a)) for a in (0,60,120)]
rivets(p,[(x,-0.1,z) for x in (-1.1,-0.7,-0.35,0.35,0.7,1.1) for z in (0.15,2.45)],r=0.03); p.add('box',(0.4,0.1,0.2),(0.8,-0.14,2.3),dmetal); p.add('sph',(0.14,0.14,0.14),(0.8,-0.2,2.3),redl,seg=8); p.add('box',(0.6,0.02,0.16),(-0.7,-0.11,2.25),white); p.add('box',(0.4,0.005,0.04),(-0.7,-0.125,2.27),black); p.build()
p=P('vent'); p.add('box',(0.7,0.7,0.05),(0,0,-0.02),dmetal); [p.add('box',(0.62,0.04,0.02),(0,-0.25+i*0.1,-0.03),black) for i in range(6)]; rivets(p,[(0.31,0.31,-0.045),(-0.31,0.31,-0.045),(0.31,-0.31,-0.045),(-0.31,-0.31,-0.045)],r=0.015); p.add('box',(0.2,0.04,0.01),(0.1,0.12,-0.046),grime); p.build()
p=P('lamp'); p.add('box',(1.2,0.25,0.1),(0,0,-0.05),dmetal); p.add('box',(1.1,0.16,0.04),(0,0,-0.11),tube); [p.add('box',(1.22,0.01,0.01),(0,-0.11+i*0.055,-0.13),dmetal) for i in range(5)]; [p.add('box',(0.01,0.25,0.06),(-0.5+i*0.25,0,-0.12),dmetal) for i in range(5)]; [p.add('cyl',(0.03,0.03,0.3),(x,0,0.15),dmetal,seg=5) for x in (-0.4,0.4)]; [p.add('box',(0.03,0.02,0.05),(x,0,0.05+k*0.08),metal,rot=(0,0,90*(k%2))) for x in (-0.4,0.4) for k in range(3)]; p.build()
p=P('lamp_emergency'); p.add('box',(0.3,0.2,0.15),(0,0,-0.08),dmetal); p.add('sph',(0.16,0.16,0.14),(0,0,-0.15),redl,seg=8); [p.add('box',(0.18,0.01,0.01),(0,0,-0.1-i*0.05),dmetal,rot=(0,0,a)) for i in range(3) for a in (0,90)]; p.add('box',(0.16,0.01,0.05),(0,-0.1,-0.03),white); p.build()
p=P('lamppost'); p.add('cyl',(0.14,0.14,3.5),(0,0,1.75),dmetal,seg=8); p.add('cyl',(0.3,0.3,0.15),(0,0,0.07),dmetal,seg=8); [p.add('box',(0.06,0.06,0.15),(_m.sin(a)*0.2,_m.cos(a)*0.2,0.15),dmetal) for a in (0,1.57,3.14,4.71)]; p.add('box',(0.5,0.3,0.15),(0,0.2,3.5),dmetal); p.add('box',(0.4,0.22,0.04),(0,0.2,3.42),tube); p.add('box',(0.1,0.3,0.1),(0,0.05,3.45),dmetal); p.add('box',(0.3,0.01,0.2),(0,-0.15,1.6),paper); p.add('box',(0.2,0.005,0.03),(0,-0.155,1.66),black); p.build()
p=P('terminal'); p.add('box',(0.6,0.5,0.9),(0,0,0.45),dmetal); p.add('box',(0.56,0.4,0.4),(0,-0.02,1.1),metal,rot=(-12,0,0)); p.add('box',(0.44,0.02,0.28),(0,-0.23,1.12),screen,rot=(-12,0,0)); p.add('box',(0.4,0.15,0.03),(0,-0.3,0.92),black); [p.add('box',(0.025,0.025,0.01),(-0.16+i*0.04,-0.34+j*0.04,0.94),dmetal) for i in range(9) for j in range(3)]
[p.add('box',(0.5,0.02,0.03),(0,-0.26,0.2+i*0.12),black) for i in range(4)]; [p.add('sph',(0.03,0.03,0.03),(-0.2+i*0.1,-0.27,0.7),pick([ledg,redl,amber]),seg=4) for i in range(4)]; p.add('box',(0.08,0.005,0.08),(0.22,-0.24,1.2),paper,rot=(-12,0,10)); p.add('box',(0.08,0.005,0.08),(-0.24,-0.24,1.0),yellow,rot=(-12,0,-8)); [p.add('cyl',(0.03,0.03,0.5),(0.2+i*0.06,0.28,0.3),black,rot=(20,0,0),seg=4) for i in range(3)]; p.build()
p=P('beacon'); [p.add('cyl',(0.04,0.04,1.2),(_m.sin(a)*0.35,_m.cos(a)*0.35,0.6),dmetal,rot=(_m.degrees(_m.cos(a))*0.3,-_m.degrees(_m.sin(a))*0.3,0),seg=5) for a in (0,2.09,4.19)]; p.add('box',(0.3,0.3,0.25),(0,0,1.25),dmetal); p.add('cyl',(0.03,0.03,0.9),(0,0,1.8),metal,seg=5); [p.add('cyl',(0.16-i*0.03,0.16-i*0.03,0.02),(0,0,1.5+i*0.2),metal,seg=8) for i in range(4)]; p.add('sph',(0.12,0.12,0.12),(0,0,2.28),redl,seg=6); p.add('box',(0.16,0.1,0.06),(0,-0.16,1.3),screen); [p.add('box',(0.04,0.02,0.03),(-0.06+i*0.06,-0.16,1.2),pick([ledg,amber,black])) for i in range(3)]; p.add('cyl',(0.02,0.02,0.6),(0.2,0.15,1.0),black,rot=(30,0,0),seg=4); p.add('box',(0.2,0.14,0.1),(0.35,0.35,0.05),green); p.build()
p=P('elevator'); p.add('box',(2.2,2.2,0.1),(0,0,0.05),dmetal); p.add('box',(2.2,2.2,0.1),(0,0,2.65),dmetal); p.add('box',(0.1,2.2,2.7),(1.05,0,1.35),metal); p.add('box',(0.1,2.2,2.7),(-1.05,0,1.35),metal); p.add('box',(2.2,0.1,2.7),(0,1.05,1.35),metal)
[p.add('box',(0.02,2.0,0.5),(1.0,0,0.5+i*0.9),dmetal) for i in range(3)]; [p.add('box',(0.02,2.0,0.5),(-1.0,0,0.5+i*0.9),dmetal) for i in range(3)]; p.add('box',(2.0,0.02,0.5),(0,1.0,0.95),dmetal); p.add('box',(1.9,0.06,0.06),(0,0.98,1.0),metal); p.add('box',(0.06,1.9,0.06),(0.98,0,1.0),metal); p.add('box',(0.06,1.9,0.06),(-0.98,0,1.0),metal)  # panels + handrails
p.add('box',(0.14,0.04,0.3),(0.9,-1.0,1.3),black); [p.add('box',(0.05,0.02,0.05),(0.9,-1.03,1.2+i*0.07),pick([amber,black,white])) for i in range(4)]; p.add('box',(0.4,0.04,0.1),(0,-1.0,2.4),black); p.add('box',(0.3,0.02,0.06),(0,-1.03,2.4),amber); p.add('box',(1.6,1.6,0.04),(0,0,2.62),tube); [p.add('box',(1.7,0.02,0.02),(0,-0.6+i*0.6,2.6),dmetal) for i in range(3)]; scuffs(p,6,((-0.9,0.9),(-0.9,-0.9),(0.11,0.14))); p.add('box',(0.6,0.4,0.03),(0.3,0.3,0.12),paper); p.build()
p=P('phone'); p.add('box',(0.22,0.1,0.32),(0,0,0.16),black); p.add('box',(0.06,0.06,0.28),(-0.06,-0.06,0.2),black,rot=(0,0,10)); p.add('cyl',(0.12,0.12,0.02),(0.03,-0.06,0.12),metal,rot=(90,0,0),seg=12); [p.add('cyl',(0.02,0.02,0.01),(0.03+_m.sin(a)*0.04,-0.07,0.12+_m.cos(a)*0.04),black,rot=(90,0,0),seg=5) for a in [i*0.63 for i in range(10)]]; [p.add('cyl',(0.03,0.03,0.02),(-0.1,-0.03+i*0.01,0.05-i*0.02),black,rot=(0,90,0),seg=5) for i in range(6)]; p.add('box',(0.08,0.01,0.03),(0.05,-0.055,0.26),paper); p.build()
p=P('window_frame'); p.add('box',(1.4,0.08,0.08),(0,0,1.0),dmetal); p.add('box',(1.4,0.08,0.08),(0,0,2.2),dmetal); p.add('box',(0.08,0.08,1.28),(-0.66,0,1.6),dmetal); p.add('box',(0.08,0.08,1.28),(0.66,0,1.6),dmetal); p.add('box',(1.3,0.02,1.15),(0,0,1.6),glass); p.add('box',(0.04,0.03,1.15),(0,-0.03,1.6),dmetal); p.add('box',(1.3,0.03,0.04),(0,-0.03,1.6),dmetal)
for i in range(3): p.add('box',(0.005,0.03,random.uniform(0.2,0.5)),(random.uniform(-0.5,0.5),-0.02,random.uniform(1.2,2.0)),white,rot=(0,random.uniform(-40,40),0))   # cracks
p.add('box',(1.4,0.16,0.04),(0,-0.04,0.94),dmetal); p.add('box',(0.3,0.005,0.2),(0.4,-0.02,1.3),grime); p.build()
p=P('debris'); [p.add('box',(0.5,0.4,0.25),(x,y,0.12),concrete,rot=(0,0,r)) for x,y,r in ((-0.3,0.1,20),(0.35,-0.2,-35),(0.05,0.4,60))]; p.add('box',(0.3,0.3,0.2),(0,0,0.35),concrete,rot=(0,0,15)); [p.add('cyl',(0.04,0.04,1.2),(0.2+i*0.1,0.2,0.25),rust,rot=(0,70+i*10,0),seg=5) for i in range(3)]; [p.add('box',(random.uniform(0.05,0.15),random.uniform(0.05,0.15),0.05),(random.uniform(-0.6,0.6),random.uniform(-0.6,0.6),0.02),concrete,rot=(0,0,random.uniform(0,90))) for i in range(8)]; p.add('box',(0.4,0.3,0.05),(-0.4,-0.4,0.02),paper,rot=(0,0,30)); p.build()
p=P('stairs_rail'); [p.add('cyl',(0.05,0.05,1.0),(0,y,0.5),dmetal,seg=6) for y in (-2.5,-1.25,0,1.25,2.5)]; p.add('cyl',(0.06,0.06,5.2),(0,0,1.0),dmetal,rot=(90,0,0),seg=6); p.add('cyl',(0.04,0.04,5.2),(0,0,0.5),dmetal,rot=(90,0,0),seg=6); p.add('box',(0.1,0.3,0.02),(0,1.0,1.02),hazard); p.build()
p=P('sample_station'); p.add('box',(1.2,0.6,0.9),(0,0,0.45),white); p.add('box',(1.2,0.6,0.6),(0,0,1.5),glass); p.add('box',(1.24,0.64,0.04),(0,0,1.82),dmetal); [p.add('box',(0.03,0.03,0.6),(x,y,1.5),dmetal) for x in (-0.6,0.6) for y in (-0.3,0.3)]; [p.add('cyl',(0.1,0.1,0.25),(-0.35+i*0.35,0,1.02),M('p_sample',(0.3,0.9,0.5),emit=(0.2,0.8,0.4),estr=1.5),seg=8) for i in range(3)]; [p.add('cyl',(0.11,0.11,0.03),(-0.35+i*0.35,0,1.16),black,seg=8) for i in range(3)]
p.add('box',(0.3,0.02,0.15),(0.3,-0.31,0.7),screen); [p.add('box',(0.04,0.02,0.04),(-0.4+i*0.08,-0.31,0.6),pick([ledg,redl,black])) for i in range(5)]; p.add('box',(0.5,0.02,0.4),(-0.2,-0.31,0.35),dmetal); p.add('box',(0.14,0.02,0.02),(-0.2,-0.32,0.35),metal); p.add('box',(0.2,0.14,0.16),(0.4,0.15,1.0),paper); p.build()
p=P('corpse'); coat=M('p_coat',(0.35,0.3,0.22),rough=1.0); skin=M('p_skin',(0.6,0.55,0.5)); p.add('box',(0.4,0.26,0.24),(0,0,0.12),coat,rot=(0,0,10)); p.add('box',(0.44,0.28,0.55),(0,0.4,0.14),coat,rot=(90,0,10)); p.add('box',(0.46,0.3,0.1),(0,0.15,0.2),coat,rot=(90,0,10)); p.add('sph',(0.28,0.28,0.3),(0.05,0.85,0.15),skin,seg=8,smooth=True); p.add('sph',(0.3,0.28,0.16),(0.06,0.87,0.24),black,seg=8)
p.add('cyl',(0.11,0.11,0.6),(-0.3,0.3,0.1),coat,rot=(90,0,-30),seg=6); p.add('box',(0.08,0.12,0.06),(-0.5,0.55,0.08),skin); p.add('cyl',(0.14,0.14,0.8),(0.1,-0.5,0.1),coat,rot=(90,0,15),seg=6); p.add('cyl',(0.13,0.13,0.7),(-0.15,-0.45,0.1),coat,rot=(90,0,-10),seg=6); p.mirror('box',(0.14,0.3,0.1),(0.1,-0.95,0.08),black)
p.add('cyl',(0.05,0.05,0.22),(-0.7,0.6,0.03),metal,rot=(0,90,20),seg=8); p.add('cyl',(0.07,0.07,0.02),(-0.82,0.63,0.03),tube,rot=(0,90,20),seg=8)   # dropped flashlight
p.add('box',(0.7,0.5,0.01),(0.1,0.2,0.005),M('p_blood',(0.3,0.04,0.04),rough=0.3),rot=(0,0,20)); p.add('box',(0.15,0.1,0.02),(0.3,0.6,0.01),paper); p.build()
print(H.export(C,'props.glb',animations=False))
print(H.preview('VAN','van2',azim=140,elev=20))
H.finish_all()
