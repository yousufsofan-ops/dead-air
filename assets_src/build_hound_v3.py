# DEAD AIR — Hollow Hound v3: fuller anatomy (skull, muscle, ribs, paws), richer idle/run/bite. Same bone + clip names as v2.
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(31)
M=H.mat
def jit(verts,a):
    for v in verts: v.co+=Vector((random.uniform(-a,a),random.uniform(-a,a),random.uniform(-a,a)))
    return verts
def teeth_row(b,x0,x1,y,z,bone,m,n=8,h=0.1,up=True,jitter=0.02):
    for i in range(n):
        t=i/(n-1) if n>1 else 0.5; x=x0+(x1-x0)*t
        b.add('cone',(0.03+random.uniform(0,0.015),0.025,h+random.uniform(-jitter,jitter)),(x,y,z),m,rot=(180 if up else 0,0,random.uniform(-10,10)),bone=bone,seg=4)
def finish(cname):
    for ob in bpy.data.collections[cname].all_objects:
        if ob.type!='MESH': continue
        if not any(m.type=='BEVEL' for m in ob.modifiers):
            m=ob.modifiers.new('Bevel','BEVEL'); m.width=0.01; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=_m.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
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

C='CR_hound'; H.clear_coll(C)
bone_m=M('hound_bone',(0.78,0.72,0.6),rough=0.55); hide=M('hound_hide',(0.16,0.12,0.1),rough=0.9); glow=M('hound_glow',(0.4,0.95,0.5),emit=(0.3,1.0,0.4),estr=3.0)
raw=M('hound_raw',(0.5,0.09,0.09),rough=0.4); sinew=M('hound_sinew',(0.62,0.32,0.3),rough=0.5); dark=M('hound_dark',(0.05,0.04,0.04),rough=1.0); claw=M('hound_claw',(0.2,0.17,0.14),rough=0.45)
bones=[('root',(0,0,0),(0,0,0.2),None),('spine',(0,0.5,0.78),(0,-0.5,0.82),'root'),('neck',(0,-0.5,0.82),(0,-0.85,1.0),'spine'),('head',(0,-0.85,1.0),(0,-1.25,0.92),'neck'),('jaw',(0,-0.9,0.88),(0,-1.25,0.78),'head'),('tail',(0,0.55,0.78),(0,1.0,0.9),'spine'),('tail2',(0,1.0,0.9),(0,1.45,0.8),'tail')]
LG=[('fl',0.17,-0.4),('fr',-0.17,-0.4),('bl',0.18,0.45),('br',-0.18,0.45)]
for nm,x,y in LG: bones+=[('up'+nm,(x,y,0.78),(x,y+0.05,0.42),'spine'),('lo'+nm,(x,y+0.05,0.42),(x,y-0.02,0.0),'up'+nm)]
arm=H.armature('hound_rig',C,bones); b=H.B('hound',C)
# ---- torso: chest cage + belly, spine ridge, ribs, hide patches, sinew ----
jit(b.add('tcone',(0.5,0.42,0.55),(0,-0.2,0.72),hide,rot=(90,0,0),bone='spine',seg=10,smooth=True),0.015)          # chest (front)
jit(b.add('tcone',(0.36,0.46,0.5),(0,0.35,0.7),hide,rot=(90,0,0),bone='spine',seg=10,smooth=True),0.015)           # belly/haunch (back)
b.add('cyl',(0.1,0.1,1.15),(0,0.0,0.94),bone_m,rot=(90,0,0),bone='spine',seg=7)                                     # spine
for i in range(8):
    y=-0.5+i*0.15
    b.add('box',(0.07,0.06,0.09),(0,y,0.99),bone_m,rot=(0,0,45),bone='spine')                                        # vertebra
    b.add('cone',(0.05,0.05,0.16),(0,y+0.04,1.06),bone_m,rot=(-25,0,0),bone='spine',seg=4)                           # dorsal spike
for i in range(6):                                                                                                    # exposed ribs (3-segment curve each side)
    y=-0.42+i*0.13
    for s in (1,-1):
        b.add('box',(0.028,0.045,0.2),(s*0.2,y,0.86),bone_m,rot=(0,s*-8,0),bone='spine')
        b.add('box',(0.028,0.045,0.2),(s*0.25,y,0.68),bone_m,rot=(0,s*-30,0),bone='spine')
        b.add('box',(0.028,0.045,0.18),(s*0.18,y,0.53),bone_m,rot=(0,s*-70,0),bone='spine')
b.add('sph',(0.3,0.5,0.28),(0,-0.18,0.72),raw,bone='spine',seg=10,smooth=True)                                       # innards visible between ribs
b.add('sph',(0.14,0.18,0.12),(0.03,0.02,0.5),raw,bone='spine',seg=8,smooth=True)                                     # dangling organ
for i in range(5): b.add('cyl',(0.02,0.02,random.uniform(0.25,0.4)),(random.uniform(-0.2,0.2),random.uniform(-0.45,0.2),0.58),sinew,rot=(random.uniform(-30,30),random.uniform(-25,25),0),bone='spine',seg=5)
for i in range(7): b.add('box',(random.uniform(0.1,0.18),random.uniform(0.12,0.2),0.025),(random.uniform(-0.24,0.24),random.uniform(0.1,0.6),random.uniform(0.62,0.96)),hide,rot=(random.uniform(-50,50),random.uniform(-50,50),0),bone='spine')
b.mirror('sph',(0.22,0.26,0.24),(0.17,0.42,0.7),hide,bone='spine',seg=8,smooth=True)                                 # haunch muscle
b.mirror('sph',(0.17,0.2,0.2),(0.17,-0.42,0.76),hide,bone='spine',seg=8,smooth=True)                                 # shoulder
# ---- neck + skull ----
b.add('tcone',(0.3,0.2,0.48),(0,-0.68,0.92),hide,rot=(62,0,0),bone='neck',seg=8,smooth=True)
for i in range(3): b.add('box',(0.06,0.05,0.08),(0,-0.6-i*0.1,0.98+i*0.04),bone_m,rot=(0,0,45),bone='neck')
jit(b.add('sph',(0.26,0.3,0.24),(0,-0.98,1.02),bone_m,bone='head',seg=10,smooth=True),0.01)                          # cranium
b.add('tcone',(0.24,0.14,0.34),(0,-1.24,0.95),bone_m,rot=(90,0,0),bone='head',seg=8,smooth=True)                     # snout (tapers)
b.add('box',(0.26,0.12,0.06),(0,-1.02,1.12),bone_m,bone='head')                                                      # brow ridge
b.mirror('sph',(0.09,0.08,0.09),(0.085,-1.1,1.04),dark,bone='head',seg=7)                                            # eye sockets
b.mirror('sph',(0.06,0.06,0.06),(0.085,-1.12,1.04),glow,bone='head',seg=7)                                           # eyes
b.mirror('sph',(0.03,0.03,0.03),(0.05,-1.4,0.98),dark,bone='head',seg=5)                                             # nostrils
b.mirror('cone',(0.07,0.05,0.2),(0.11,-0.9,1.15),hide,rot=(-20,0,0),bone='head',seg=4)                              # ears
b.add('tcone',(0.2,0.12,0.36),(0,-1.2,0.83),bone_m,rot=(90,0,0),bone='jaw',seg=7,smooth=True)                        # lower jaw
b.add('sph',(0.1,0.18,0.05),(0,-1.18,0.85),raw,bone='jaw',seg=6,smooth=True)                                         # tongue
teeth_row(b,-0.08,0.08,-1.36,0.9,'head',bone_m,n=6,h=0.09,up=True)
teeth_row(b,-0.07,0.07,-1.36,0.86,'jaw',bone_m,n=5,h=0.07,up=False)
b.mirror('cone',(0.04,0.04,0.14),(0.1,-1.3,0.92),bone_m,rot=(180,0,0),bone='head',seg=4)                            # fangs
b.mirror('cone',(0.035,0.035,0.11),(0.09,-1.3,0.84),bone_m,rot=(0,0,0),bone='jaw',seg=4)
# ---- tail (two bones) ----
b.add('tcone',(0.1,0.06,0.5),(0,0.78,0.86),hide,rot=(-75,0,0),bone='tail',seg=6)
for i in range(3): b.add('box',(0.05,0.04,0.05),(0,0.7+i*0.12,0.92-i*0.005),bone_m,rot=(0,0,45),bone='tail')
b.add('tcone',(0.06,0.02,0.5),(0,1.22,0.84),bone_m,rot=(-100,0,0),bone='tail2',seg=5)
for i in range(4): b.add('box',(0.045,0.035,0.045),(0,1.02+i*0.12,0.9-i*0.03),bone_m,rot=(0,0,45),bone='tail2')
# ---- legs: muscled thigh, bone shin, paw with pad and claws ----
for nm,x,y in LG:
    s=1 if x>0 else -1; back=y>0
    b.add('tcone',(0.2,0.12,0.4),(x,y+0.02,0.6),hide,bone='up'+nm,seg=7,smooth=True)                                # thigh muscle
    b.add('cyl',(0.05,0.05,0.34),(x,y+0.02,0.6),bone_m,bone='up'+nm,seg=5)                                            # femur peeking
    b.add('sph',(0.11,0.11,0.11),(x,y+0.03,0.42),bone_m,bone='lo'+nm,seg=6)                                          # knee/hock
    b.add('tcone',(0.08,0.05,0.38),(x,y+0.01,0.22),bone_m,bone='lo'+nm,seg=5)                                          # shin
    b.add('cyl',(0.02,0.02,0.3),(x+s*0.04,y+0.04,0.22),sinew,rot=(4,0,0),bone='lo'+nm,seg=4)                          # tendon
    b.add('box',(0.11,0.16,0.06),(x,y-0.05,0.04),hide,bone='lo'+nm)                                                  # paw
    for k in range(3): b.add('cone',(0.03,0.03,0.1),(x+(k-1)*0.04,y-0.13,0.03),claw,rot=(-80,0,0),bone='lo'+nm,seg=4)
b.build(arm)
# ---- animations ----
def hidle(a,j=0,ear=0):
    return {'spine':{'loc':(0,0,0.02*a)},'head':{'rot':(-4*a,0,12*a+18*j)},'neck':{'rot':(5*a,0,0)},'tail':{'rot':(0,0,22*a)},'tail2':{'rot':(0,0,25*a)},'jaw':{'rot':(6*j+3*a,0,0)},
            'upfl':{'rot':(2*a,0,0)},'upfr':{'rot':(-2*a,0,0)}}
H.anim(arm,'idle',[(1,hidle(0)),(19,hidle(1)),(30,hidle(1,1)),(33,hidle(1,0)),(37,hidle(0)),(55,hidle(-1)),(63,hidle(-1,-0.6)),(73,hidle(0))])
def run(p,phase=0):
    # gallop: spine flexes, front pair leads back pair by a quarter cycle, head bobs opposite to spine
    q=_m.cos(phase)
    d={'spine':{'rot':(-14*p,0,0),'loc':(0,0,0.09*abs(p))},'neck':{'rot':(10*p,0,0)},'head':{'rot':(-6*p,0,0)},'tail':{'rot':(18*p,0,0)},'tail2':{'rot':(22*p,0,0)},'jaw':{'rot':(12,0,0)}}
    d['upfl']={'rot':(52*p,0,0)}; d['upfr']={'rot':(52*p,0,0)}; d['upbl']={'rot':(-52*q,0,0)}; d['upbr']={'rot':(-52*q,0,0)}
    d['lofl']={'rot':(-40*max(0,p),0,0)}; d['lofr']={'rot':(-40*max(0,p),0,0)}; d['lobl']={'rot':(42*max(0,-q),0,0)}; d['lobr']={'rot':(42*max(0,-q),0,0)}
    return d
H.anim(arm,'run',[(1,run(1,0)),(4,run(0.5,_m.pi/4)),(7,run(0,_m.pi/2)),(10,run(-0.5,3*_m.pi/4)),(13,run(-1,_m.pi)),(16,run(-0.5,5*_m.pi/4)),(19,run(0,3*_m.pi/2)),(22,run(0.5,7*_m.pi/4)),(25,run(1,0))])
def bite(t):
    return {'neck':{'rot':(-10*t,0,0)},'head':{'rot':(-16*t,0,0)},'jaw':{'rot':(42*t,0,0)},'spine':{'rot':(-8*t,0,0),'loc':(0,-0.16*t,0.02*t)},'upfl':{'rot':(-30*t,0,0)},'upfr':{'rot':(-30*t,0,0)},'tail':{'rot':(25*t,0,0)}}
H.anim(arm,'bite',[(1,bite(0)),(5,bite(1)),(8,{'jaw':{'rot':(2,0,0)},'head':{'rot':(4,0,0)},'neck':{'rot':(-10,0,0)},'spine':{'loc':(0,-0.16,0.02)}}),(15,bite(0))],loop=False)
finish(C); print(H.export(C,'hound.glb'))
print(H.sheet(C,'hound3.png',['idle','run','bite'],[19,4,5]))
H.finish_all()
