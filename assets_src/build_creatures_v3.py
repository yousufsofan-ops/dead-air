# DEAD AIR creatures v3 additions: mourner, hanger, collector, sleeper
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(11)
M=H.mat
def jit(verts,a):
    for v in verts: v.co+=Vector((random.uniform(-a,a),random.uniform(-a,a),random.uniform(-a,a)))
    return verts
def fingers(b,x,y,z,bone,m,n=4,length=0.28,s=1,spread=0.028,thick=0.016,curl=0):
    for i in range(n):
        fx=x+s*(i-(n-1)/2)*spread
        b.add('box',(thick,thick*1.2,length),(fx,y+i*0.006,z-length/2),m,rot=(curl+random.uniform(-6,6),0,random.uniform(-4,4)),bone=bone)
        b.add('box',(thick*0.8,thick,length*0.5),(fx,y-0.01,z-length-length*0.22),m,rot=(curl*1.6+random.uniform(-8,8),0,0),bone=bone)
def teeth_row(b,x0,x1,y,z,bone,m,n=8,h=0.1,up=True,jitter=0.02):
    for i in range(n):
        t=i/(n-1) if n>1 else 0.5; x=x0+(x1-x0)*t
        b.add('cone',(0.035+random.uniform(0,0.02),0.03,h+random.uniform(-jitter,jitter)),(x,y,z),m,rot=(180 if up else 0,0,random.uniform(-10,10)),bone=bone,seg=4)
tooth=M('le_teeth',(0.85,0.8,0.7),rough=0.5)

# ================= MOURNER (kneeling, veiled, sobbing) =================
C='CR_mourner'; H.clear_coll(C)
veil=M('mo_veil',(0.12,0.1,0.12),rough=1.0); pale=M('mo_skin',(0.8,0.78,0.74),rough=0.45); hair=M('mo_hair',(0.05,0.04,0.04),rough=1.0); tear=M('mo_tear',(0.1,0.1,0.12),rough=0.2)
bones=[('root',(0,0,0),(0,0,0.2),None),('hips',(0,0,0.55),(0,0,0.7),'root'),('spine',(0,0,0.7),(0,-0.05,1.15),'hips'),('chest',(0,-0.05,1.15),(0,-0.15,1.5),'spine'),('neck',(0,-0.15,1.5),(0,-0.2,1.62),'chest'),('head',(0,-0.2,1.62),(0,-0.22,1.95),'neck')]
for s,sg in ((1,'L'),(-1,'R')):
    bones+=[('upperarm.'+sg,(s*0.22,-0.1,1.45),(s*0.24,-0.25,1.05),'chest'),('forearm.'+sg,(s*0.24,-0.25,1.05),(s*0.16,-0.4,0.75),'upperarm.'+sg),('hand.'+sg,(s*0.16,-0.4,0.75),(s*0.1,-0.45,0.55),'forearm.'+sg),('thigh.'+sg,(s*0.14,0,0.55),(s*0.14,-0.5,0.5),'hips'),('shin.'+sg,(s*0.14,-0.5,0.5),(s*0.14,0.1,0.05),'thigh.'+sg)]
arm=H.armature('mourner_rig',C,bones); b=H.B('mourner',C)
jit(b.add('sph',(0.42,0.34,0.32),(0,0,0.6),veil,bone='hips',seg=10,smooth=True),0.02)
jit(b.add('tcone',(0.5,0.42,0.5),(0,-0.03,0.92),veil,weights=(('hips','spine'),(0.7,1.15)),seg=10,smooth=True),0.02)
jit(b.add('tcone',(0.44,0.3,0.4),(0,-0.1,1.33),veil,rot=(10,0,0),bone='chest',seg=10,smooth=True),0.02)
# veil drapes
for i in range(7):
    a=i/6*_m.pi-_m.pi/2; b.add('box',(0.06,0.03,0.9),(_m.sin(a)*0.34,0.02+_m.cos(a)*0.2,1.15),veil,rot=(random.uniform(-6,6),0,random.uniform(-6,6)),weights=(('hips','chest'),(0.7,1.5)))
b.add('cyl',(0.08,0.08,0.16),(0,-0.18,1.56),pale,bone='neck',seg=6)
jit(b.add('sph',(0.24,0.26,0.3),(0,-0.22,1.78),pale,bone='head',seg=12,smooth=True),0.006)
b.add('sph',(0.3,0.32,0.26),(0,-0.18,1.88),hair,bone='head',seg=10,smooth=True)
for i in range(9): b.add('box',(0.05,0.04,0.7),(-0.12+i*0.03,0.02+random.uniform(-0.04,0.04),1.5),hair,rot=(random.uniform(-8,8),0,random.uniform(-8,8)),bone='head')
b.mirror('sph',(0.07,0.05,0.09),(0.065,-0.35,1.8),tear,bone='head',seg=7)
b.mirror('box',(0.02,0.02,0.22),(0.065,-0.35,1.66),tear,bone='head')   # tear streaks
b.add('sph',(0.08,0.04,0.1),(0,-0.37,1.68),tear,bone='head',seg=6)      # open mouth
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.09,0.09,0.42),(s*0.23,-0.17,1.25),veil,rot=(-20,0,0),bone='upperarm.'+sg,seg=7)
    b.add('cyl',(0.075,0.075,0.36),(s*0.2,-0.33,0.9),pale,rot=(-25,0,s*15),bone='forearm.'+sg,seg=7)
    b.add('box',(0.07,0.1,0.14),(s*0.13,-0.43,0.66),pale,bone='hand.'+sg)
    fingers(b,s*0.13,-0.45,0.6,'hand.'+sg,pale,n=4,length=0.16,s=s,spread=0.024,thick=0.013,curl=10)
    b.add('cyl',(0.15,0.15,0.5),(s*0.14,-0.25,0.52),veil,rot=(90,0,0),bone='thigh.'+sg,seg=7)
    b.add('cyl',(0.13,0.13,0.55),(s*0.14,-0.2,0.15),veil,rot=(-95,0,0),bone='shin.'+sg,seg=7)
b.build(arm)
kneel=lambda a,j=0:{'chest':{'rot':(12+3*a,0,0)},'head':{'rot':(25+4*a,0,6*j)},'upperarm.L':{'rot':(2*a,0,0)},'upperarm.R':{'rot':(-2*a,0,0)},'spine':{'rot':(2*a,0,0)}}
H.anim(arm,'idle',[(1,kneel(0)),(9,kneel(1,1)),(13,kneel(1,-1)),(17,kneel(0.5,1)),(25,kneel(0)),(49,kneel(-1)),(73,kneel(0))])
rise=lambda t:{'hips':{'loc':(0,0,0.55*t)},'thigh.L':{'rot':(-90*t,0,0)},'thigh.R':{'rot':(-90*t,0,0)},'shin.L':{'rot':(95*t,0,0)},'shin.R':{'rot':(95*t,0,0)},'chest':{'rot':(12-14*t,0,0)},'head':{'rot':(25-30*t,0,0)}}
H.anim(arm,'rise',[(1,rise(0)),(25,rise(1)),(31,rise(1))],loop=False)
def scream(t):
    d=rise(1); d['head']={'rot':(-45*t,0,0)}; d['neck']={'rot':(-15*t,0,0)}; d['chest']={'rot':(-10*t,0,0)}; d['upperarm.L']={'rot':(-40*t,0,-70*t)}; d['upperarm.R']={'rot':(-40*t,0,70*t)}; d['forearm.L']={'rot':(-60*t,0,0)}; d['forearm.R']={'rot':(-60*t,0,0)}; return d
H.anim(arm,'scream',[(1,scream(0)),(7,scream(1)),(37,scream(1))],loop=False)
print(H.export(C,'mourner.glb'))

# ================= HANGER (ceiling sack with folded limbs) =================
C='CR_hanger'; H.clear_coll(C)
sack=M('ha_sack',(0.32,0.28,0.24),rough=0.9); wet=M('ha_wet',(0.25,0.12,0.12),rough=0.2); rope=M('ha_rope',(0.35,0.3,0.22),rough=1.0); hgrey=M('ha_grey',(0.5,0.48,0.45),rough=0.5)
# built hanging from origin (origin = ceiling anchor), body extends downward (negative z)
bones=[('root',(0,0,0),(0,0,-0.1),None),('rope',(0,0,0),(0,0,-0.5),'root'),('body',(0,0,-0.5),(0,0,-1.4),'rope'),('lower',(0,0,-1.4),(0,0,-2.0),'body'),('head',(0,0,-2.0),(0,0,-2.35),'lower')]
for s,sg in ((1,'L'),(-1,'R')):
    bones+=[('arm.'+sg,(s*0.25,0,-1.0),(s*0.4,-0.1,-1.7),'body'),('claw.'+sg,(s*0.4,-0.1,-1.7),(s*0.45,-0.2,-2.2),'arm.'+sg)]
arm=H.armature('hanger_rig',C,bones); b=H.B('hanger',C)
b.add('cyl',(0.06,0.06,0.5),(0,0,-0.25),rope,bone='rope',seg=6)
for i in range(4): b.add('box',(0.14,0.14,0.05),(0,0,-0.1-i*0.12),rope,rot=(0,0,45*i),bone='rope')
jit(b.add('sph',(0.62,0.5,1.0),(0,0,-0.95),sack,bone='body',seg=12,smooth=True),0.03)
jit(b.add('sph',(0.5,0.42,0.7),(0,0,-1.7),sack,bone='lower',seg=12,smooth=True),0.03)
for i in range(6): b.add('box',(0.08,0.02,0.3),(random.uniform(-0.25,0.25),-0.24+random.uniform(-0.03,0.03),-0.6-i*0.25),rope,rot=(0,0,random.uniform(-20,20)),bone='body' if i<3 else 'lower')  # stitches
b.add('sph',(0.3,0.2,0.35),(0,-0.2,-1.55),wet,bone='lower',seg=8,smooth=True)   # wet stain
jit(b.add('sph',(0.3,0.32,0.36),(0,-0.05,-2.15),hgrey,bone='head',seg=10,smooth=True),0.01)
b.add('box',(0.16,0.06,0.03),(0,-0.2,-2.1),wet,bone='head')
teeth_row(b,-0.06,0.06,-0.22,-2.08,'head',tooth,n=5,h=0.06,up=False,jitter=0.01)
b.mirror('sph',(0.05,0.03,0.05),(0.07,-0.2,-2.22),M('ha_eye',(0.9,0.9,0.85),emit=(0.8,0.8,0.6),estr=1.2),bone='head',seg=6)
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.08,0.08,0.7),(s*0.33,-0.05,-1.35),hgrey,rot=(8,s*-12,0),bone='arm.'+sg,seg=6)
    b.add('tcone',(0.08,0.03,0.5),(s*0.43,-0.15,-1.95),hgrey,rot=(10,s*-6,0),bone='claw.'+sg,seg=6)
    fingers(b,s*0.45,-0.2,-2.2,'claw.'+sg,hgrey,n=4,length=0.22,s=s,spread=0.03,thick=0.014,curl=20)
b.build(arm)
hang=lambda a:{'rope':{'rot':(2*a,0,3*a)},'body':{'rot':(1.5*a,0,-2*a)},'lower':{'rot':(0,0,2*a)},'arm.L':{'rot':(3*a,0,0)},'arm.R':{'rot':(-3*a,0,0)}}
H.anim(arm,'idle',[(1,hang(0)),(37,hang(1)),(73,hang(0)),(109,hang(-1)),(145,hang(0))])
drop=lambda t:{'rope':{'scale':(1,1,1+2.2*t)},'body':{'loc':(0,0,-1.1*t)},'arm.L':{'rot':(-90*t,0,-60*t)},'arm.R':{'rot':(-90*t,0,60*t)},'claw.L':{'rot':(-40*t,0,0)},'claw.R':{'rot':(-40*t,0,0)},'head':{'rot':(-30*t,0,0)}}
H.anim(arm,'drop',[(1,drop(0)),(5,drop(1)),(13,drop(1))],loop=False)
grab=lambda a:{'rope':{'scale':(1,1,3.2)},'body':{'loc':(0,0,-1.1),'rot':(4*a,0,0)},'arm.L':{'rot':(-100,0,-40+8*a)},'arm.R':{'rot':(-100,0,40-8*a)},'claw.L':{'rot':(-70,0,0)},'claw.R':{'rot':(-70,0,0)},'head':{'rot':(-25,0,10*a)}}
H.anim(arm,'grab',[(1,grab(1)),(5,grab(-1)),(9,grab(1)),(13,grab(-1)),(17,grab(1))])
print(H.export(C,'hanger.glb'))

# ================= COLLECTOR (hunched thief with sack and many arms) =================
C='CR_collector'; H.clear_coll(C)
cskin=M('co_skin',(0.45,0.4,0.36),rough=0.5); csack=M('co_sack',(0.35,0.28,0.18),rough=1.0); ceye=M('co_eye',(1,0.75,0.2),emit=(1,0.7,0.15),estr=2.5); cshiny=M('co_shiny',(0.85,0.7,0.3),metal=0.8,rough=0.3)
bones=[('root',(0,0,0),(0,0,0.2),None),('hips',(0,0,0.6),(0,0,0.75),'root'),('spine',(0,0,0.75),(0,-0.2,1.05),'hips'),('head',(0,-0.2,1.05),(0,-0.5,1.05),'spine'),('sack',(0,0.15,1.0),(0,0.55,1.3),'spine')]
for s,sg in ((1,'L'),(-1,'R')):
    bones+=[('arm.'+sg,(s*0.2,-0.15,1.0),(s*0.32,-0.45,0.7),'spine'),('hand.'+sg,(s*0.32,-0.45,0.7),(s*0.36,-0.6,0.5),'arm.'+sg),('arm2.'+sg,(s*0.18,0.0,0.85),(s*0.3,-0.2,0.55),'spine'),('thigh.'+sg,(s*0.12,0,0.6),(s*0.15,-0.05,0.3),'hips'),('shin.'+sg,(s*0.15,-0.05,0.3),(s*0.16,0.1,0.0),'thigh.'+sg)]
arm=H.armature('collector_rig',C,bones); b=H.B('collector',C)
jit(b.add('sph',(0.4,0.34,0.3),(0,0,0.66),cskin,bone='hips',seg=10,smooth=True),0.015)
jit(b.add('tcone',(0.36,0.42,0.4),(0,-0.1,0.9),cskin,rot=(35,0,0),bone='spine',seg=10,smooth=True),0.015)
for i in range(5): b.add('box',(0.05,0.06,0.04),(0,0.1-i*0.03,0.8+i*0.07),cskin,bone='spine')   # spine bumps
jit(b.add('sph',(0.8,0.7,0.6),(0,0.42,1.15),csack,bone='sack',seg=12,smooth=True),0.04)
b.add('cyl',(0.14,0.14,0.2),(0,0.2,1.05),csack,rot=(60,0,0),bone='sack',seg=6)
for i in range(6): b.add('sph',(0.1,0.1,0.1),(random.uniform(-0.3,0.3),0.42+random.uniform(-0.25,0.25),1.15+random.uniform(-0.2,0.2)),cshiny,bone='sack',seg=5)  # lumps
jit(b.add('sph',(0.3,0.4,0.28),(0,-0.36,1.05),cskin,bone='head',seg=10,smooth=True),0.01)
b.add('sph',(0.2,0.2,0.2),(0,-0.55,1.02),cskin,bone='head',seg=8,smooth=True)   # snout
b.mirror('sph',(0.09,0.07,0.09),(0.1,-0.45,1.14),ceye,bone='head',seg=7)
b.mirror('sph',(0.05,0.04,0.05),(0.19,-0.35,1.18),ceye,bone='head',seg=6)        # extra eyes
teeth_row(b,-0.06,0.06,-0.62,0.98,'head',tooth,n=5,h=0.05,up=True,jitter=0.01)
b.mirror('box',(0.06,0.14,0.16),(0.14,-0.3,1.22),cskin,rot=(0,25,0),bone='head') # ears
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.07,0.07,0.45),(s*0.26,-0.3,0.85),cskin,rot=(35,0,s*-18),bone='arm.'+sg,seg=6)
    b.add('box',(0.06,0.08,0.12),(s*0.34,-0.52,0.6),cskin,bone='hand.'+sg)
    fingers(b,s*0.34,-0.54,0.55,'hand.'+sg,cskin,n=4,length=0.18,s=s,spread=0.024,thick=0.012,curl=25)
    b.add('cyl',(0.06,0.06,0.4),(s*0.24,-0.1,0.7),cskin,rot=(30,0,s*-20),bone='arm2.'+sg,seg=6)
    fingers(b,s*0.3,-0.22,0.55,'arm2.'+sg,cskin,n=3,length=0.14,s=s,spread=0.024,thick=0.011,curl=30)
    b.add('cyl',(0.11,0.11,0.32),(s*0.13,-0.02,0.45),cskin,rot=(10,0,0),bone='thigh.'+sg,seg=6)
    b.add('tcone',(0.09,0.06,0.32),(s*0.15,0.02,0.15),cskin,rot=(-25,0,0),bone='shin.'+sg,seg=6)
    for k in range(3): b.add('cone',(0.025,0.025,0.1),(s*0.16+(k-1)*0.04,-0.1,0.03),cskin,rot=(-80,0,0),bone='shin.'+sg,seg=4)
b.build(arm)
cidle=lambda a,j=0:{'head':{'rot':(4*j,0,18*a)},'spine':{'rot':(3*a,0,0)},'sack':{'rot':(0,0,3*a)},'arm.L':{'rot':(8*a,0,0)},'arm.R':{'rot':(-8*a,0,0)},'arm2.L':{'rot':(-6*a,0,0)},'arm2.R':{'rot':(6*a,0,0)}}
H.anim(arm,'idle',[(1,cidle(0)),(9,cidle(1)),(15,cidle(1,1)),(19,cidle(1,-1)),(25,cidle(0)),(37,cidle(-1)),(49,cidle(0))])
crun=lambda p:{'thigh.L':{'rot':(40*p,0,0)},'thigh.R':{'rot':(-40*p,0,0)},'shin.L':{'rot':(-25*max(0,-p),0,0)},'shin.R':{'rot':(-25*max(0,p),0,0)},'arm.L':{'rot':(-35*p,0,0)},'arm.R':{'rot':(35*p,0,0)},'arm2.L':{'rot':(30*p,0,0)},'arm2.R':{'rot':(-30*p,0,0)},'hips':{'loc':(0,0,0.06*abs(p))},'spine':{'rot':(6,0,5*p)},'sack':{'rot':(0,0,-8*p)},'head':{'rot':(0,0,-6*p)}}
H.anim(arm,'run',[(1,crun(1)),(5,crun(0)),(9,crun(-1)),(13,crun(0)),(17,crun(1))])
cgrab=lambda t:{'spine':{'rot':(30*t,0,0)},'arm.L':{'rot':(-70*t,0,-25*t)},'arm.R':{'rot':(-70*t,0,25*t)},'hand.L':{'rot':(-40*t,0,0)},'hand.R':{'rot':(-40*t,0,0)},'head':{'rot':(20*t,0,0)}}
H.anim(arm,'grab',[(1,cgrab(0)),(6,cgrab(1)),(14,cgrab(1)),(21,cgrab(0))],loop=False)
print(H.export(C,'collector.glb'))

# ================= SLEEPER (huge curled beast) =================
C='CR_sleeper'; H.clear_coll(C)
shide=M('sl_hide',(0.28,0.22,0.2),rough=0.7); sbelly=M('sl_belly',(0.55,0.45,0.42),rough=0.5); sspine=M('sl_spine',(0.6,0.55,0.45),rough=0.6); seye=M('sl_eye',(1,0.4,0.1),emit=(1,0.35,0.05),estr=3); slid=M('sl_lid',(0.22,0.17,0.15),rough=0.8)
bones=[('root',(0,0,0),(0,0,0.2),None),('body',(0,0.6,1.0),(0,-0.6,1.1),'root'),('rear',(0,0.6,1.0),(0,1.8,0.9),'body'),('neck',(0,-0.6,1.1),(0,-1.4,1.2),'body'),('head',(0,-1.4,1.2),(0,-2.2,1.1),'neck'),('jaw',(0,-1.5,1.0),(0,-2.2,0.85),'head'),('tail',(0,1.8,0.9),(0,2.9,1.0),'rear')]
LG=[('fl',0.75,-0.7),('fr',-0.75,-0.7),('bl',0.8,1.3),('br',-0.8,1.3)]
for nm,x,y in LG: bones+=[('up'+nm,(x*0.7,y,1.0),(x,y,0.5),'body' if 'f' in nm else 'rear'),('lo'+nm,(x,y,0.5),(x*1.1,y-0.1,0.0),'up'+nm)]
for i in range(3): bones+=[('lid%d'%i,(0.25-i*0.25,-1.85,1.4),(0.25-i*0.25,-1.95,1.25),'head')]
arm=H.armature('sleeper_rig',C,bones); b=H.B('sleeper',C)
jit(b.add('sph',(2.0,2.4,1.7),(0,0.1,1.0),shide,bone='body',seg=16,smooth=True),0.05)
jit(b.add('sph',(1.8,1.9,1.4),(0,1.6,0.9),shide,bone='rear',seg=14,smooth=True),0.05)
b.add('sph',(1.4,2.2,0.7),(0,0.5,0.45),sbelly,bone='body',seg=12,smooth=True)
for i in range(12):
    y=-0.9+i*0.3; h=0.35+0.25*_m.sin(i/11*_m.pi)
    b.add('cone',(0.16,0.16,h),(random.uniform(-0.08,0.08),y,1.75+0.25*_m.sin(i/11*_m.pi)),sspine,rot=(-25,0,0),bone='body' if i<6 else 'rear',seg=5)
for i in range(30):
    a=random.uniform(0,6.28); r=random.uniform(0.1,0.3)
    b.add('sph',(r,r,r*0.7),(_m.sin(a)*0.9,0.1+_m.cos(a)*1.1,1.0+random.uniform(-0.5,0.6)),shide,bone='body',seg=6,smooth=True)
b.add('cyl',(0.7,0.7,0.9),(0,-1.0,1.15),shide,rot=(80,0,0),bone='neck',seg=10,smooth=True)
jit(b.add('sph',(1.1,1.3,0.9),(0,-1.8,1.2),shide,bone='head',seg=12,smooth=True),0.03)
b.add('box',(0.9,1.0,0.35),(0,-2.05,0.85),shide,bone='jaw')
teeth_row(b,-0.38,0.38,-2.45,1.0,'head',tooth,n=9,h=0.22,up=True,jitter=0.05)
teeth_row(b,-0.34,0.34,-2.45,0.92,'jaw',tooth,n=8,h=0.18,up=False,jitter=0.05)
for i in range(3):
    x=0.25-i*0.25
    b.add('sph',(0.22,0.18,0.22),(x,-2.02,1.4),seye,bone='head',seg=8,smooth=True)
    b.add('sph',(0.26,0.2,0.16),(x,-2.03,1.47),slid,bone='lid%d'%i,seg=8,smooth=True)   # eyelids (closed when rotated down)
b.mirror('sph',(0.25,0.2,0.25),(0.55,-1.9,1.35),seye,bone='head',seg=8,smooth=True)
b.mirror('sph',(0.28,0.22,0.18),(0.55,-1.91,1.43),slid,bone='head',seg=8,smooth=True)
b.mirror('cone',(0.2,0.2,0.6),(0.5,-1.5,1.7),sspine,rot=(-30,0,0),bone='head',seg=5)
b.add('tcone',(0.5,0.12,1.4),(0,2.4,0.95),shide,rot=(-85,0,0),bone='tail',seg=7)
for nm,x,y in LG:
    b.add('cyl',(0.45,0.45,0.7),(x*0.85,y,0.75),shide,rot=(0,x*-18,0),bone='up'+nm,seg=8)
    b.add('tcone',(0.36,0.28,0.55),(x*1.05,y-0.05,0.27),shide,bone='lo'+nm,seg=8)
    for k in range(3): b.add('cone',(0.1,0.1,0.28),(x*1.05+(k-1)*0.14,y-0.35,0.06),sspine,rot=(-80,0,0),bone='lo'+nm,seg=4)
b.build(arm)
def sleep(a):
    d={'body':{'scale':(1+0.025*a,1+0.03*a,1+0.04*a)},'rear':{'scale':(1+0.02*a,1+0.02*a,1+0.03*a)},'neck':{'rot':(2*a,0,0)},'tail':{'rot':(0,0,3*a)}}
    for i in range(3): d['lid%d'%i]={'rot':(0,0,0)}
    return d
H.anim(arm,'idle',[(1,sleep(0)),(37,sleep(1)),(73,sleep(0)),(109,sleep(-1)),(145,sleep(0))])
def wake(t):
    d={'neck':{'rot':(-25*t,0,0)},'head':{'rot':(-20*t,0,12*_m.sin(t*6.28))},'jaw':{'rot':(45*t,0,0)},'body':{'loc':(0,0,0.25*t)},'tail':{'rot':(0,0,25*_m.sin(t*6.28))}}
    for i in range(3): d['lid%d'%i]={'rot':(-95*t,0,0)}
    return d
H.anim(arm,'wake',[(1,wake(0)),(13,wake(0.5)),(25,wake(1)),(49,wake(1))],loop=False)
def swalk(p):
    d={'body':{'loc':(0,0,0.25+0.08*abs(p)),'rot':(-5*p,0,0)},'neck':{'rot':(-20,0,4*p)},'head':{'rot':(-15,0,-4*p)},'jaw':{'rot':(25,0,0)},'tail':{'rot':(0,0,18*p)}}
    for i in range(3): d['lid%d'%i]={'rot':(-95,0,0)}
    d['upfl']={'rot':(35*p,0,0)}; d['upfr']={'rot':(-35*p,0,0)}; d['upbl']={'rot':(-35*p,0,0)}; d['upbr']={'rot':(35*p,0,0)}
    d['lofl']={'rot':(-25*max(0,-p),0,0)}; d['lofr']={'rot':(-25*max(0,p),0,0)}; d['lobl']={'rot':(25*max(0,p),0,0)}; d['lobr']={'rot':(25*max(0,-p),0,0)}
    return d
H.anim(arm,'walk',[(1,swalk(1)),(11,swalk(0)),(21,swalk(-1)),(31,swalk(0)),(41,swalk(1))])
print(H.export(C,'sleeper.glb'))
for c,n,tr,fr in [('CR_mourner','mourner',[None,'scream'],[1,20]),('CR_hanger','hanger',[None,'grab'],[1,5]),('CR_collector','collector',[None,'grab'],[1,8]),('CR_sleeper','sleeper',[None,'wake'],[1,30])]:
    print(H.sheet(c,n,tr,fr,size=380))
H.finish_all()
