# DEAD AIR player v4 — rebuilt body (rounded anatomy, real face, harness, radio, gloves with jointed fingers, laced boots) and richer animations.
# Keeps the existing armature 'player_rig' and every cosmetic part; only 'Body' + 'Flashlight' meshes and the NLA clips are replaced.
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(12)
M=H.mat
C='PLAYER'
arm=bpy.data.objects['player_rig']
def part(name):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    return H.B(name,C)
def jit(verts,a):
    for v in verts: v.co+=Vector((random.uniform(-a,a),random.uniform(-a,a),random.uniform(-a,a)))
    return verts
def finish(names,width=0.006):
    for n in names:
        ob=bpy.data.objects.get(n)
        if not ob or ob.type!='MESH': continue
        if not any(m.type=='BEVEL' for m in ob.modifiers):
            m=ob.modifiers.new('Bevel','BEVEL'); m.width=width; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=_m.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
        me=ob.data
        if not me.color_attributes.get('Col'): me.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        me.color_attributes.active_color=me.color_attributes['Col']
        for o in bpy.context.view_layer.objects: o.select_set(False)
        ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active=ob
        try:
            bpy.ops.object.mode_set(mode='VERTEX_PAINT')
            bpy.ops.paint.vertex_color_dirt(blur_strength=1.0,blur_iterations=1,clean_angle=_m.radians(180),dirt_angle=0.0,dirt_only=False,normalize=True)
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception as e:
            try: bpy.ops.object.mode_set(mode='OBJECT')
            except Exception: pass
            print('dirt failed',ob.name,e)
# materials — 'player_outfit' must keep its name (the game recolours it per suit colour)
outfit=bpy.data.materials.get('player_outfit') or M('player_outfit',(0.85,0.64,0.25),rough=0.85)
trim=M('p4_trim',(0.16,0.14,0.12),rough=0.9); strap=M('p4_strap',(0.1,0.09,0.08),rough=0.95); skin=M('p4_skin',(0.87,0.7,0.58),rough=0.55); skin2=M('p4_skin2',(0.8,0.6,0.5),rough=0.6)
metal=M('p4_metal',(0.55,0.57,0.6),metal=0.85,rough=0.35); brass=M('p4_brass',(0.75,0.6,0.28),metal=0.85,rough=0.3); white=M('p4_white',(0.9,0.9,0.85),rough=0.6); red=M('p4_red',(0.75,0.12,0.1),rough=0.6)
refl=M('p4_refl',(0.85,0.85,0.65),emit=(0.45,0.45,0.3),estr=0.5,rough=0.4); boot=M('p4_boot',(0.12,0.1,0.09),rough=0.8); sole=M('p4_sole',(0.05,0.05,0.05),rough=1.0); lace=M('p4_lace',(0.8,0.75,0.6),rough=0.9)
eyew=M('p4_eyew',(0.95,0.95,0.93),rough=0.25); iris=M('p4_iris',(0.25,0.4,0.3),rough=0.2); pupil=M('p4_pupil',(0.03,0.03,0.03),rough=0.2); lips=M('p4_lips',(0.6,0.35,0.32),rough=0.6); dark=M('p4_dark',(0.04,0.04,0.045),rough=0.8)
screen=M('p4_screen',(0.2,0.8,0.5),emit=(0.1,0.6,0.35),estr=1.2); led=M('p4_led',(1.0,0.3,0.2),emit=(1.0,0.2,0.1),estr=2.0); lens=M('player_lens_v4',(1.0,0.95,0.7),emit=(1.0,0.9,0.5),estr=2.5)

b=part('Body')
# ---------- hips / belt ----------
jit(b.add('sph',(0.42,0.3,0.3),(0,0,1.0),outfit,bone='hips',seg=14,smooth=True),0.004)
b.add('cyl',(0.44,0.32,0.06),(0,0,1.08),strap,bone='hips',seg=16)                                      # belt
b.add('box',(0.08,0.03,0.07),(0,-0.165,1.08),metal,bone='hips'); b.add('box',(0.05,0.035,0.05),(0,-0.17,1.08),brass,bone='hips')   # buckle
b.mirror('box',(0.1,0.07,0.11),(0.15,-0.14,0.99),strap,bone='hips'); b.mirror('box',(0.1,0.012,0.035),(0.15,-0.18,1.035),strap,bone='hips'); b.mirror('sph',(0.02,0.02,0.02),(0.15,-0.185,0.995),metal,bone='hips',seg=5)   # pouches
b.add('box',(0.06,0.1,0.07),(0.21,0.05,0.99),strap,bone='hips'); b.add('cyl',(0.045,0.045,0.16),(0.23,0.06,0.9),metal,bone='hips',seg=8)           # holster + spare torch
b.add('cyl',(0.05,0.05,0.012),(-0.21,-0.02,0.95),metal,rot=(90,0,0),seg=10,bone='hips'); b.add('box',(0.03,0.01,0.05),(-0.21,-0.02,1.0),metal,bone='hips')   # carabiner
b.add('box',(0.42,0.01,0.05),(0,-0.15,1.13),trim,bone='hips')                                            # waist seam
# ---------- spine / chest ----------
jit(b.add('tcone',(0.4,0.46,0.3),(0,0,1.26),outfit,weights=(('hips','spine'),(1.1,1.4)),seg=14,smooth=True),0.004)
jit(b.add('tcone',(0.46,0.5,0.24),(0,0,1.46),outfit,bone='chest',seg=14,smooth=True),0.004)
b.mirror('sph',(0.2,0.12,0.14),(0.11,-0.1,1.47),outfit,bone='chest',seg=10,smooth=True)                   # chest
b.mirror('sph',(0.17,0.17,0.15),(0.25,0,1.55),outfit,bone='chest',seg=10,smooth=True)                     # shoulders
b.add('box',(0.02,0.012,0.5),(0,-0.17,1.28),trim,weights=(('hips','chest'),(1.05,1.5)))                    # zipper
for i in range(9): b.add('box',(0.03,0.006,0.02),(0,-0.176,1.06+i*0.055),metal,weights=(('hips','chest'),(1.05,1.5)))   # zipper teeth
b.add('box',(0.03,0.012,0.03),(0,-0.18,1.52),metal,bone='chest')                                          # zipper pull
b.mirror('box',(0.012,0.01,0.34),(0.13,-0.17,1.27),trim,bone='spine')                                    # seams
b.mirror('box',(0.06,0.3,0.03),(0.14,0,1.5),strap,rot=(0,0,0),bone='chest'); b.mirror('box',(0.06,0.02,0.05),(0.14,-0.19,1.36),metal,bone='chest')   # harness straps + buckles
b.add('box',(0.32,0.02,0.05),(0,-0.19,1.34),strap,bone='chest')                                           # chest strap
b.add('box',(0.11,0.06,0.15),(0.15,-0.2,1.42),metal,bone='chest'); b.add('box',(0.07,0.01,0.03),(0.15,-0.235,1.46),screen,bone='chest'); b.add('cyl',(0.01,0.01,0.22),(0.19,-0.2,1.58),metal,bone='chest',seg=5); b.add('sph',(0.018,0.018,0.018),(0.11,-0.235,1.47),led,bone='chest',seg=5)   # radio + antenna + LED
b.add('box',(0.1,0.01,0.06),(-0.14,-0.19,1.45),white,bone='chest'); b.add('box',(0.07,0.005,0.008),(-0.14,-0.196,1.455),dark,bone='chest'); b.add('box',(0.05,0.005,0.008),(-0.14,-0.196,1.44),dark,bone='chest')   # name patch
b.add('cyl',(0.05,0.05,0.01),(-0.14,-0.19,1.53),red,rot=(90,0,0),bone='chest',seg=10); b.add('cyl',(0.03,0.03,0.012),(-0.14,-0.191,1.53),white,rot=(90,0,0),bone='chest',seg=10)   # roundel
b.add('box',(0.3,0.2,0.05),(0,-0.02,1.56),outfit,bone='chest'); b.mirror('box',(0.1,0.03,0.05),(0.1,-0.14,1.57),trim,rot=(0,0,-25),bone='chest')   # collar
b.add('box',(0.4,0.02,0.34),(0,0.2,1.3),trim,weights=(('hips','chest'),(1.1,1.5)))                         # back panel
b.add('cyl',(0.1,0.1,0.12),(0,0,1.56),skin,bone='neck',seg=10); b.mirror('box',(0.05,0.08,0.06),(0.11,0.02,1.55),skin2,rot=(0,0,-30),bone='neck')   # neck + trapezius
# ---------- head + face ----------
jit(b.add('sph',(0.3,0.31,0.33),(0,0,1.77),skin,bone='head',seg=18,smooth=True),0.003)
b.add('tcone',(0.24,0.16,0.12),(0,-0.04,1.62),skin,bone='head',seg=12,smooth=True)                         # jaw
b.mirror('sph',(0.08,0.06,0.06),(0.1,-0.1,1.72),skin2,bone='head',seg=8,smooth=True)                      # cheekbones
b.mirror('sph',(0.075,0.05,0.07),(0.06,-0.135,1.79),dark,bone='head',seg=8)                               # eye sockets (shadow)
b.mirror('sph',(0.065,0.05,0.065),(0.06,-0.14,1.79),eyew,bone='head',seg=10,smooth=True)                  # eyeballs
b.mirror('sph',(0.036,0.02,0.036),(0.06,-0.165,1.79),iris,bone='head',seg=8); b.mirror('sph',(0.018,0.016,0.018),(0.06,-0.174,1.79),pupil,bone='head',seg=6); b.mirror('sph',(0.008,0.008,0.008),(0.052,-0.18,1.8),eyew,bone='head',seg=4)   # iris/pupil/highlight
b.mirror('box',(0.08,0.035,0.014),(0.06,-0.145,1.83),skin,bone='head'); b.mirror('box',(0.08,0.035,0.012),(0.06,-0.145,1.757),skin,bone='head')   # eyelids
b.mirror('box',(0.075,0.02,0.016),(0.06,-0.155,1.855),trim,rot=(0,0,8),bone='head')                       # brows
b.add('tcone',(0.05,0.03,0.08),(0,-0.16,1.77),skin,rot=(-70,0,0),bone='head',seg=8,smooth=True); b.add('sph',(0.05,0.045,0.04),(0,-0.185,1.735),skin,bone='head',seg=8,smooth=True); b.mirror('sph',(0.012,0.01,0.01),(0.014,-0.19,1.72),dark,bone='head',seg=4)   # nose
b.add('box',(0.085,0.016,0.012),(0,-0.158,1.688),lips,bone='head'); b.add('box',(0.075,0.016,0.013),(0,-0.156,1.673),lips,bone='head'); b.mirror('sph',(0.01,0.01,0.01),(0.045,-0.158,1.68),skin2,bone='head',seg=4)   # lips + corners
b.mirror('sph',(0.035,0.05,0.07),(0.15,0,1.77),skin,bone='head',seg=8,smooth=True); b.mirror('sph',(0.018,0.02,0.035),(0.16,0,1.77),lips,bone='head',seg=6)   # ears
for i in range(28): b.add('box',(0.006,0.006,0.012),(random.uniform(-0.12,0.12),-0.05-random.uniform(0,0.12),1.63+random.uniform(0,0.05)),trim,rot=(random.uniform(-30,30),0,random.uniform(-30,30)),bone='head')   # stubble
# ---------- arms ----------
for s,sg in ((1,'L'),(-1,'R')):
    b.add('tcone',(0.24,0.2,0.3),(s*0.27,0,1.32),outfit,bone='upperarm.'+sg,seg=10,smooth=True)
    b.add('cyl',(0.13,0.13,0.06),(s*0.27,0,1.45),trim,bone='upperarm.'+sg,seg=10)
    b.add('box',(0.06,0.01,0.05),(s*0.27,-0.12,1.36),white,bone='upperarm.'+sg); b.add('box',(0.04,0.005,0.02),(s*0.27,-0.126,1.36),red,bone='upperarm.'+sg)   # sleeve patch
    b.add('cyl',(0.125,0.125,0.03),(s*0.27,0,1.24),refl,bone='upperarm.'+sg,seg=10)                    # reflective band
    b.add('sph',(0.11,0.11,0.11),(s*0.275,0,1.17),outfit,bone='upperarm.'+sg,seg=8,smooth=True); b.add('box',(0.1,0.1,0.1),(s*0.275,-0.04,1.17),strap,bone='upperarm.'+sg)   # elbow + pad
    b.add('tcone',(0.2,0.16,0.28),(s*0.28,0,1.03),outfit,bone='forearm.'+sg,seg=10,smooth=True)
    b.add('cyl',(0.11,0.11,0.05),(s*0.28,0,0.9),trim,bone='forearm.'+sg,seg=10); b.add('cyl',(0.108,0.108,0.02),(s*0.28,0,0.95),refl,bone='forearm.'+sg,seg=10)   # cuff + tape
    if s<0: b.add('box',(0.05,0.11,0.03),(s*0.28,0,0.92),strap,bone='forearm.'+sg); b.add('cyl',(0.03,0.03,0.012),(s*0.28,-0.055,0.92),metal,rot=(90,0,0),bone='forearm.'+sg,seg=10)   # watch
    b.add('sph',(0.1,0.11,0.15),(s*0.29,0,0.82),strap,bone='hand.'+sg,seg=10,smooth=True); b.add('box',(0.075,0.04,0.05),(s*0.29,-0.045,0.86),trim,bone='hand.'+sg)   # glove palm + knuckle guard
    for i in range(4):
        fx=s*0.29+(i-1.5)*0.023
        b.add('box',(0.02,0.026,0.05),(fx,-0.012,0.74),strap,bone='hand.'+sg); b.add('box',(0.018,0.024,0.04),(fx,-0.02,0.7),strap,rot=(12,0,0),bone='hand.'+sg); b.add('box',(0.016,0.022,0.03),(fx,-0.03,0.668),strap,rot=(24,0,0),bone='hand.'+sg)
    b.add('box',(0.025,0.03,0.05),(s*0.345,-0.02,0.81),strap,rot=(0,0,s*-25),bone='hand.'+sg); b.add('box',(0.022,0.026,0.04),(s*0.365,-0.03,0.775),strap,rot=(0,0,s*-40),bone='hand.'+sg)   # thumb
# ---------- legs ----------
for s,sg in ((1,'L'),(-1,'R')):
    b.add('tcone',(0.3,0.24,0.46),(s*0.12,0,0.72),outfit,bone='thigh.'+sg,seg=12,smooth=True)
    b.add('box',(0.12,0.08,0.09),(s*0.12,-0.13,0.74),strap,bone='thigh.'+sg); b.add('box',(0.12,0.012,0.03),(s*0.12,-0.175,0.78),strap,bone='thigh.'+sg)   # cargo pocket + flap
    b.add('box',(0.012,0.012,0.44),(s*0.21,0,0.72),trim,bone='thigh.'+sg)                              # leg seam
    b.add('sph',(0.15,0.15,0.15),(s*0.12,0,0.5),outfit,bone='shin.'+sg,seg=10,smooth=True)               # knee
    b.add('box',(0.15,0.07,0.12),(s*0.12,-0.1,0.48),strap,bone='shin.'+sg); b.add('box',(0.16,0.15,0.02),(s*0.12,-0.02,0.53),strap,bone='shin.'+sg); b.add('box',(0.16,0.15,0.02),(s*0.12,-0.02,0.43),strap,bone='shin.'+sg)   # kneepad + straps
    b.add('tcone',(0.26,0.2,0.4),(s*0.12,0,0.28),outfit,bone='shin.'+sg,seg=12,smooth=True)
    b.add('cyl',(0.14,0.14,0.03),(s*0.12,0,0.16),refl,bone='shin.'+sg,seg=10)
    b.add('box',(0.15,0.3,0.1),(s*0.12,-0.06,0.05),boot,bone='foot.'+sg); b.add('box',(0.16,0.32,0.03),(s*0.12,-0.06,0.015),sole,bone='foot.'+sg); b.add('sph',(0.15,0.12,0.09),(s*0.12,-0.2,0.06),sole,bone='foot.'+sg,seg=8,smooth=True)   # boot + sole + toe cap
    for i in range(4): b.add('box',(0.14,0.02,0.01),(s*0.12,-0.16+i*0.06,0.005),boot,bone='foot.'+sg)   # tread
    b.add('box',(0.16,0.14,0.13),(s*0.12,0.02,0.14),boot,bone='foot.'+sg); b.add('box',(0.1,0.06,0.12),(s*0.12,-0.07,0.14),trim,bone='foot.'+sg)   # ankle + tongue
    for i in range(3): b.add('box',(0.11,0.012,0.012),(s*0.12,-0.1,0.09+i*0.035),lace,rot=(0,0,12*(i%2*2-1)),bone='foot.'+sg); b.mirror('sph',(0.012,0.012,0.012),(s*0.12+0.05,-0.102,0.09+i*0.035),metal,bone='foot.'+sg,seg=3)   # laces + eyelets
b.build(arm)
f=part('Flashlight'); f.add('cyl',(0.06,0.06,0.24),(-0.29,-0.12,0.82),metal,rot=(90,0,0),bone='hand.R',seg=12); f.add('tcone',(0.07,0.09,0.06),(-0.29,-0.255,0.82),metal,rot=(90,0,0),bone='hand.R',seg=12); f.add('cyl',(0.075,0.075,0.02),(-0.29,-0.29,0.82),lens,rot=(90,0,0),bone='hand.R',seg=12)
for i in range(3): f.add('cyl',(0.064,0.064,0.012),(-0.29,-0.02-i*0.04,0.82),strap,rot=(90,0,0),bone='hand.R',seg=12)
f.add('box',(0.02,0.04,0.015),(-0.29,-0.05,0.86),red,bone='hand.R'); f.build(arm)
finish(['Body','Flashlight'])

# ---------- animations (same clip names; old tracks removed first) ----------
ad=arm.animation_data
if ad:
    for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
for a in list(bpy.data.actions):
    if a.name.split('.')[0] in ('idle','walk','run','crouch','carry','crawl','dead','point','wave') and a.users==0: bpy.data.actions.remove(a)
def merge(*ds):
    out={}
    for d in ds:
        for k,v in d.items():
            cur=out.setdefault(k,{});
            for kk,vv in v.items(): cur[kk]=vv
    return out
def breathe(a,look=0):
    return {'chest':{'rot':(1.5*a,0,0),'scale':(1+0.01*a,1+0.01*a,1)},'spine':{'rot':(0,0,2*a)},'head':{'rot':(2*look,0,10*look+3*a)},'neck':{'rot':(0,0,4*look)},
            'upperarm.L':{'rot':(0,0,4+2*a)},'upperarm.R':{'rot':(0,0,-4-2*a)},'forearm.R':{'rot':(-25,0,0)},'forearm.L':{'rot':(-6,0,0)},'hips':{'loc':(0,0,-0.006*a),'rot':(0,0,1.5*a)}}
H.anim(arm,'idle',[(1,breathe(0)),(25,breathe(1)),(49,breathe(0)),(61,breathe(-0.5,1)),(73,breathe(-1,1)),(85,breathe(-0.5,0.4)),(97,breathe(0)),(121,breathe(0.6,-0.8)),(145,breathe(0))])
def gait(p,q,amp=32,bob=0.03,arms=28,lean=3,sway=4):
    # p: leg phase (-1..1), q: quarter phase for knee lift/foot roll
    return {'thigh.L':{'rot':(amp*p,0,0)},'thigh.R':{'rot':(-amp*p,0,0)},
            'shin.L':{'rot':(-amp*0.9*max(0,-p)-12*max(0,q),0,0)},'shin.R':{'rot':(-amp*0.9*max(0,p)-12*max(0,-q),0,0)},
            'foot.L':{'rot':(10*p-6*max(0,q),0,0)},'foot.R':{'rot':(-10*p-6*max(0,-q),0,0)},
            'upperarm.L':{'rot':(-arms*p,0,5)},'upperarm.R':{'rot':(arms*p,0,-5)},'forearm.L':{'rot':(-12-8*max(0,-p),0,0)},'forearm.R':{'rot':(-28-8*max(0,p),0,0)},
            'hips':{'loc':(0,0,bob*abs(q)-bob),'rot':(0,0,sway*p)},'spine':{'rot':(0,0,-sway*0.5*p)},'chest':{'rot':(lean,0,-sway*0.8*p)},'head':{'rot':(-lean*0.5,0,sway*0.5*p)}}
H.anim(arm,'walk',[(1,gait(1,0)),(4,gait(0.7,1)),(7,gait(0,1)),(10,gait(-0.7,0)),(13,gait(-1,0)),(16,gait(-0.7,-1)),(19,gait(0,-1)),(22,gait(0.7,0)),(25,gait(1,0))])
R=lambda p,q:gait(p,q,50,0.07,55,14,6)
H.anim(arm,'run',[(1,R(1,0)),(3,R(0.7,1)),(5,R(0,1)),(7,R(-0.7,0)),(9,R(-1,0)),(11,R(-0.7,-1)),(13,R(0,-1)),(15,R(0.7,0)),(17,R(1,0))])
def crouch(p):
    d=gait(p,0,22,0.02,10,0,2); d['hips']={'loc':(0,0.05,-0.42),'rot':(0,0,2*p)}; d['thigh.L']={'rot':(-50+22*p,0,0)}; d['thigh.R']={'rot':(-50-22*p,0,0)}; d['shin.L']={'rot':(82,0,0)}; d['shin.R']={'rot':(82,0,0)}; d['chest']={'rot':(32,0,0)}; d['head']={'rot':(-22,0,0)}; d['foot.L']={'rot':(-30,0,0)}; d['foot.R']={'rot':(-30,0,0)}; d['upperarm.L']={'rot':(-20-8*p,0,10)}; d['upperarm.R']={'rot':(-20+8*p,0,-10)}; return d
H.anim(arm,'crouch',[(1,crouch(1)),(9,crouch(0)),(17,crouch(-1)),(25,crouch(0)),(33,crouch(1))])
def carry(p):
    d=gait(p,0,26,0.03,0,-3,3); d['upperarm.L']={'rot':(-62,0,-10)}; d['upperarm.R']={'rot':(-62,0,10)}; d['forearm.L']={'rot':(-45,0,0)}; d['forearm.R']={'rot':(-45,0,0)}; d['hand.L']={'rot':(-20,0,0)}; d['hand.R']={'rot':(-20,0,0)}; d['chest']={'rot':(-6,0,0)}; return d
H.anim(arm,'carry',[(1,carry(1)),(7,carry(0)),(13,carry(-1)),(19,carry(0)),(25,carry(1))])
def crawl(p):
    return {'hips':{'rot':(-82,0,0),'loc':(0,0,-0.7)},'chest':{'rot':(-8,0,0)},'head':{'rot':(-42,0,6*p)},'upperarm.L':{'rot':(-140+22*p,0,-12)},'upperarm.R':{'rot':(-140-22*p,0,12)},'forearm.L':{'rot':(-30,0,0)},'forearm.R':{'rot':(-30,0,0)},'thigh.L':{'rot':(10+16*p,0,0)},'thigh.R':{'rot':(10-16*p,0,0)},'shin.L':{'rot':(22,0,0)},'shin.R':{'rot':(22,0,0)}}
H.anim(arm,'crawl',[(1,crawl(1)),(13,crawl(0)),(25,crawl(-1)),(37,crawl(0)),(49,crawl(1))])
H.anim(arm,'dead',[(1,{'hips':{'rot':(-90,0,20),'loc':(0,0,-0.78)},'upperarm.L':{'rot':(-120,0,-40)},'upperarm.R':{'rot':(30,0,30)},'forearm.L':{'rot':(-20,0,0)},'head':{'rot':(0,0,40)},'thigh.L':{'rot':(-10,0,0)},'thigh.R':{'rot':(25,0,0)},'shin.R':{'rot':(30,0,0)}})],loop=False)
point=lambda t:{'upperarm.R':{'rot':(-95*t,0,10)},'forearm.R':{'rot':(-5*t-25*(1-t),0,0)},'hand.R':{'rot':(-10*t,0,0)},'head':{'rot':(0,0,-8*t)},'chest':{'rot':(0,0,-5*t)}}
H.anim(arm,'point',[(1,point(0)),(6,point(1)),(20,point(1)),(28,point(0))],loop=False)
wave=lambda t,s:{'upperarm.L':{'rot':(-160*t,0,-30*t+20*s*t)},'forearm.L':{'rot':(-30*t,0,30*s*t)},'hand.L':{'rot':(0,0,15*s*t)},'head':{'rot':(0,0,6*s*t)},'chest':{'rot':(0,0,3*s*t)}}
H.anim(arm,'wave',[(1,wave(0,0)),(6,wave(1,1)),(12,wave(1,-1)),(18,wave(1,1)),(24,wave(1,-1)),(31,wave(0,0))],loop=False)
print(H.export(C,'player.glb'))
for o in H.coll(C).all_objects:
    if o.type=='MESH' and o.name not in ('Body','Flashlight'): o.hide_render=True
print(H.sheet(C,'player4',['idle','walk','run','carry'],[1,4,3,7],size=520))
for o in H.coll(C).all_objects: o.hide_render=False
H.finish_all()
