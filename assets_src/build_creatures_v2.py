# DEAD AIR creatures v2 — scarier / more detailed
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all()
random.seed(7)
M=H.mat
def jit(verts,a):
    for v in verts: v.co+=Vector((random.uniform(-a,a),random.uniform(-a,a),random.uniform(-a,a)))
    return verts
def humanoid(hip=1.0,chest=1.35,neck=1.5,head=1.75,sh=0.22,hipw=0.11,armlen=(0.32,0.3),fwd=0.0,legs=True):
    b=[('root',(0,0,0),(0,0,0.25),None),('hips',(0,0,hip),(0,0,hip+0.12),'root'),('spine',(0,0,hip+0.12),(0,0,chest),'hips'),('chest',(0,0,chest),(0,fwd,neck),'spine'),('neck',(0,fwd,neck),(0,fwd,neck+0.08),'chest'),('head',(0,fwd,neck+0.08),(0,fwd,head+0.2),'neck')]
    for s,sg in ((1,'L'),(-1,'R')):
        b+=[('upperarm.'+sg,(s*sh,fwd,neck-0.05),(s*(sh+0.03),fwd,neck-0.05-armlen[0]),'chest'),('forearm.'+sg,(s*(sh+0.03),fwd,neck-0.05-armlen[0]),(s*(sh+0.05),fwd,neck-0.05-armlen[0]-armlen[1]),'upperarm.'+sg),('hand.'+sg,(s*(sh+0.05),fwd,neck-0.05-armlen[0]-armlen[1]),(s*(sh+0.06),fwd,neck-0.05-armlen[0]-armlen[1]-0.18),'forearm.'+sg)]
        if legs: b+=[('thigh.'+sg,(s*hipw,0,hip),(s*hipw,0,hip*0.52),'hips'),('shin.'+sg,(s*hipw,0,hip*0.52),(s*hipw,0,0.08),'thigh.'+sg),('foot.'+sg,(s*hipw,0,0.08),(s*hipw,-0.2,0.03),'shin.'+sg)]
    return b
H.humanoid=humanoid
def fingers(b,x,y,z,bone,m,n=4,length=0.28,s=1,spread=0.028,thick=0.016,curl=0):
    for i in range(n):
        fx=x+s*(i-(n-1)/2)*spread
        b.add('box',(thick,thick*1.2,length),(fx,y+i*0.006,z-length/2),m,rot=(curl+random.uniform(-6,6),0,random.uniform(-4,4)),bone=bone)
        b.add('box',(thick*0.8,thick,length*0.5),(fx,y-0.01,z-length-length*0.22),m,rot=(curl*1.6+random.uniform(-8,8),0,0),bone=bone)
def teeth_row(b,x0,x1,y,z,bone,m,n=8,h=0.1,up=True,jitter=0.02):
    for i in range(n):
        t=i/(n-1) if n>1 else 0.5
        x=x0+(x1-x0)*t
        b.add('cone',(0.035+random.uniform(0,0.02),0.03,h+random.uniform(-jitter,jitter)),(x,y,z),m,rot=(180 if up else 0,0,random.uniform(-10,10)),bone=bone,seg=4)
def vertebrae(b,pts,bone,m,size=0.06):
    for (x,y,z) in pts:
        b.add('box',(size,size*1.2,size*0.9),(x,y,z),m,rot=(random.uniform(-10,10),0,random.uniform(-10,10)),bone=bone)
        b.add('cone',(size*0.6,size*0.6,size*1.6),(x,y+size*0.7,z),m,rot=(-70,0,0),bone=bone,seg=4)

# ================= ECHO =================
C='CR_echo'; H.clear_coll(C)
skin=M('echo_skin',(0.6,0.64,0.66),rough=0.28); dark=M('echo_dark',(0.04,0.04,0.05),rough=0.9); mouth=M('echo_mouth',(0.3,0.02,0.03),emit=(0.4,0.03,0.02),estr=0.8); vein=M('echo_vein',(0.25,0.2,0.3),rough=0.4); tooth=M('le_teeth',(0.85,0.8,0.7),rough=0.5)
bones=[('root',(0,0,0),(0,0,0.3),None),('hips',(0,0,1.5),(0,0,1.7),'root'),('spine',(0,0,1.7),(0,0.05,2.15),'hips'),('chest',(0,0.05,2.15),(0,-0.12,2.55),'spine'),('neck',(0,-0.12,2.55),(0,-0.22,2.75),'chest'),('head',(0,-0.22,2.75),(0,-0.25,3.15),'neck')]
for s,sg in ((1,'L'),(-1,'R')):
    bones+=[('upperarm.'+sg,(s*0.3,-0.06,2.5),(s*0.34,-0.06,1.85),'chest'),('forearm.'+sg,(s*0.34,-0.06,1.85),(s*0.36,-0.06,1.15),'upperarm.'+sg),('hand.'+sg,(s*0.36,-0.06,1.15),(s*0.37,-0.06,0.7),'forearm.'+sg),
            ('thigh.'+sg,(s*0.14,0,1.5),(s*0.14,0,0.78),'hips'),('shin.'+sg,(s*0.14,0,0.78),(s*0.14,0,0.1),'thigh.'+sg),('foot.'+sg,(s*0.14,0,0.1),(s*0.14,-0.3,0.04),'shin.'+sg)]
arm=H.armature('echo_rig',C,bones); b=H.B('echo',C)
jit(b.add('sph',(0.38,0.28,0.3),(0,0,1.6),skin,bone='hips',seg=10,smooth=True),0.02)
jit(b.add('tcone',(0.34,0.5,0.5),(0,0.02,1.93),skin,weights=(('hips','spine'),(1.7,2.15)),seg=10,smooth=True),0.025)
jit(b.add('tcone',(0.52,0.34,0.44),(0,-0.05,2.36),skin,rot=(14,0,0),bone='chest',seg=10,smooth=True),0.025)
# ribs
for i in range(5):
    z=1.85+i*0.1; w=0.36+i*0.03
    b.add('box',(w,0.03,0.025),(0,-0.2+i*0.015,z),vein,rot=(0,0,0),weights=(('spine','chest'),(1.7,2.3)))
# vertebrae down the back
vertebrae(b,[(0,0.2,1.95),(0,0.21,2.05),(0,0.2,2.15)],'spine',skin,0.055)
vertebrae(b,[(0,0.16,2.25),(0,0.13,2.35),(0,0.1,2.45)],'chest',skin,0.055)
b.add('cyl',(0.09,0.1,0.32),(0,-0.17,2.65),skin,rot=(15,0,0),bone='neck',seg=7,smooth=True)
for i in range(4): b.add('box',(0.025,0.05,0.03),(0.03*(i%2)-0.015,-0.1,2.55+i*0.06),vein,bone='neck')
# head: long backwards skull, vertical mouth, ear flaps
jit(b.add('sph',(0.26,0.4,0.42),(0,-0.18,2.97),skin,rot=(-25,0,0),bone='head',seg=12,smooth=True),0.015)
b.add('sph',(0.16,0.3,0.2),(0,0.08,3.08),skin,rot=(-35,0,0),bone='head',seg=8,smooth=True)
b.add('box',(0.05,0.04,0.3),(0,-0.36,2.92),mouth,bone='head')  # vertical mouth slit
teeth_row(b,0,0,-0.365,3.03,'head',tooth,n=1,h=0.06)
for i in range(6):
    z=2.79+i*0.055
    b.add('cone',(0.025,0.02,0.05),(0.035,-0.37,z),tooth,rot=(0,0,90),bone='head',seg=4)
    b.add('cone',(0.025,0.02,0.05),(-0.035,-0.37,z),tooth,rot=(0,0,-90),bone='head',seg=4)
for j,(dy,dz,sz) in enumerate([(-0.12,2.98,0.28),(-0.02,2.9,0.22),(0.08,2.82,0.16)]):
    b.mirror('box',(0.04,0.14,sz),(0.16,dy,dz),skin,rot=(0,25,0),bone='head')
for s,sg in ((1,'L'),(-1,'R')):
    jit(b.add('cyl',(0.1,0.1,0.65),(s*0.32,-0.06,2.175),skin,bone='upperarm.'+sg,seg=7,smooth=True),0.015)
    b.add('sph',(0.14,0.14,0.14),(s*0.34,-0.06,1.85),skin,bone='forearm.'+sg,seg=7,smooth=True)
    jit(b.add('tcone',(0.09,0.06,0.7),(s*0.35,-0.06,1.5),skin,bone='forearm.'+sg,seg=7,smooth=True),0.012)
    b.add('box',(0.08,0.12,0.2),(s*0.365,-0.07,1.06),skin,bone='hand.'+sg)
    fingers(b,s*0.365,-0.08,0.96,'hand.'+sg,skin,n=4,length=0.34,s=s,spread=0.03,curl=12)
    jit(b.add('cyl',(0.15,0.15,0.72),(s*0.14,0,1.14),skin,bone='thigh.'+sg,seg=7,smooth=True),0.015)
    b.add('sph',(0.15,0.16,0.15),(s*0.14,0,0.78),skin,bone='shin.'+sg,seg=7,smooth=True)
    jit(b.add('tcone',(0.12,0.08,0.68),(s*0.14,0,0.44),skin,bone='shin.'+sg,seg=7,smooth=True),0.012)
    b.add('box',(0.12,0.38,0.06),(s*0.14,-0.14,0.03),dark,bone='foot.'+sg)
    for i in range(3): b.add('box',(0.02,0.14,0.02),(s*0.14+(i-1)*0.04,-0.38,0.02),dark,bone='foot.'+sg)
b.build(arm)
def idle(a,j=0):
    return {'spine':{'rot':(0,0,3*a)},'head':{'rot':(-4*j,12*a+20*j,-8+8*j)},'neck':{'rot':(6*j,0,0)},'chest':{'rot':(3*a,0,0)},'upperarm.L':{'rot':(0,0,5*a)},'upperarm.R':{'rot':(0,0,-5*a)},'hand.L':{'rot':(-10*a,0,0)},'hand.R':{'rot':(10*a,0,0)}}
H.anim(arm,'idle',[(1,idle(0)),(25,idle(1)),(40,idle(1,1)),(43,idle(1,-1)),(46,idle(1,1)),(49,idle(0)),(73,idle(-1)),(97,idle(0))])
walk=lambda p:{'thigh.L':{'rot':(32*p,0,0)},'thigh.R':{'rot':(-32*p,0,0)},'shin.L':{'rot':(-20*abs(p)+10,0,0)},'shin.R':{'rot':(-20*abs(p)+10,0,0)},'upperarm.L':{'rot':(-26*p,0,0)},'upperarm.R':{'rot':(26*p,0,0)},'forearm.L':{'rot':(-14,0,0)},'forearm.R':{'rot':(-14,0,0)},'hips':{'loc':(0,0,0.04*abs(p)-0.03)},'head':{'rot':(0,14,-10*p)},'chest':{'rot':(10,0,5*p)},'hand.L':{'rot':(-15*p,0,0)},'hand.R':{'rot':(15*p,0,0)}}
H.anim(arm,'walk',[(1,walk(1)),(9,walk(0)),(17,walk(-1)),(25,walk(0)),(33,walk(1))])
listen=lambda t:{'head':{'rot':(-6*t,44*t,-12*t)},'neck':{'rot':(0,12*t,0)},'chest':{'rot':(-8*t,0,14*t)},'upperarm.L':{'rot':(-70*t,0,-60*t)},'forearm.L':{'rot':(-125*t,0,0)},'hand.L':{'rot':(-30*t,0,0)},'upperarm.R':{'rot':(10*t,0,10*t)}}
H.anim(arm,'listen',[(1,listen(0)),(13,listen(1)),(37,listen(1)),(49,listen(0))])
lunge=lambda t:{'chest':{'rot':(34*t,0,0)},'spine':{'rot':(16*t,0,0)},'head':{'rot':(-40*t,0,0)},'neck':{'rot':(-10*t,0,0)},'upperarm.L':{'rot':(-125*t,0,-18*t)},'upperarm.R':{'rot':(-125*t,0,18*t)},'forearm.L':{'rot':(-22*t,0,0)},'forearm.R':{'rot':(-22*t,0,0)},'hand.L':{'rot':(-45*t,0,0)},'hand.R':{'rot':(-45*t,0,0)},'hips':{'loc':(0,-0.25*t,-0.12*t)},'thigh.L':{'rot':(38*t,0,0)},'thigh.R':{'rot':(-12*t,0,0)}}
H.anim(arm,'lunge',[(1,lunge(0)),(6,lunge(1)),(17,lunge(1)),(25,lunge(0))],loop=False)
print(H.export(C,'echo.glb'))

# ================= CRAWLER =================
C='CR_crawler'; H.clear_coll(C)
chit=M('crawler_chitin',(0.1,0.09,0.11),rough=0.25); pale=M('crawler_pale',(0.62,0.56,0.52),rough=0.35); eye=M('crawler_eye',(0.95,0.92,0.6),emit=(1.0,0.95,0.5),estr=2.5); gum=M('crawler_gum',(0.35,0.08,0.1),rough=0.3)
bones=[('root',(0,0,0),(0,0,0.2),None),('body',(0,0.5,0.5),(0,-0.45,0.55),'root'),('neck',(0,-0.45,0.55),(0,-0.85,0.6),'body'),('head',(0,-0.85,0.6),(0,-1.2,0.55),'neck'),('abd',(0,0.5,0.5),(0,1.25,0.45),'body'),('abd2',(0,1.25,0.45),(0,1.8,0.4),'abd')]
LEGS=[('f',-0.4,1.0),('m1',-0.05,1.1),('m2',0.3,1.1),('b',0.7,1.0)]
for s,sg in ((1,'L'),(-1,'R')):
    for nm,y,ext in LEGS:
        bones+=[('hip%s.%s'%(nm,sg),(s*0.22,y,0.55),(s*0.65,y,0.95),'body'),('knee%s.%s'%(nm,sg),(s*0.65,y,0.95),(s*ext,y,0.0),'hip%s.%s'%(nm,sg))]
    bones+=[('arm.'+sg,(s*0.2,-0.55,0.55),(s*0.38,-1.05,0.38),'neck'),('claw.'+sg,(s*0.38,-1.05,0.38),(s*0.44,-1.4,0.05),'arm.'+sg)]
arm=H.armature('crawler_rig',C,bones); b=H.B('crawler',C)
jit(b.add('sph',(0.55,1.05,0.46),(0,0.05,0.53),chit,bone='body',seg=12,smooth=True),0.02)
jit(b.add('sph',(0.62,0.85,0.52),(0,0.9,0.47),chit,bone='abd',seg=12,smooth=True),0.02)
jit(b.add('sph',(0.5,0.7,0.42),(0,1.5,0.42),chit,bone='abd2',seg=10,smooth=True),0.02)
for i in range(6): b.add('cone',(0.06,0.06,0.18),(random.uniform(-0.15,0.15),0.3+i*0.22,0.72+ (0.03 if i<3 else -0.02*i)),chit,rot=(random.uniform(-20,20),random.uniform(-20,20),0),bone='body' if i<2 else ('abd' if i<5 else 'abd2'),seg=4)
b.add('cyl',(0.2,0.2,0.45),(0,-0.65,0.58),pale,rot=(90,0,0),bone='neck',seg=8,smooth=True)
for i in range(4): b.add('box',(0.14,0.03,0.04),(0,-0.5-i*0.1,0.66),gum,bone='neck')
jit(b.add('sph',(0.42,0.48,0.36),(0,-1.02,0.58),pale,bone='head',seg=12,smooth=True),0.012)
# human-ish face: many eyes, wide grin
for (x,y,z,r) in [(-0.12,-1.22,0.65,0.08),(0.12,-1.22,0.65,0.08),(-0.19,-1.14,0.72,0.06),(0.19,-1.14,0.72,0.06),(0,-1.25,0.72,0.05),(-0.06,-1.2,0.78,0.045),(0.06,-1.2,0.78,0.045),(0,-1.18,0.5,0.04),(-0.15,-1.18,0.55,0.04)]:
    b.add('sph',(r,r,r),(x,y,z),eye,bone='head',seg=6,smooth=True)
b.add('box',(0.3,0.06,0.03),(0,-1.24,0.47),gum,bone='head')
teeth_row(b,-0.13,0.13,-1.26,0.5,'head',tooth,n=7,h=0.05,up=True,jitter=0.01)
teeth_row(b,-0.11,0.11,-1.26,0.44,'head',tooth,n=6,h=0.05,up=False,jitter=0.01)
for s,sg in ((1,'L'),(-1,'R')):
    for nm,y,ext in LEGS:
        jit(b.add('cyl',(0.09,0.09,0.6),(s*0.43,y,0.75),chit,rot=(0,s*-48,0),bone='hip%s.%s'%(nm,sg),seg=7),0.008)
        b.add('sph',(0.12,0.12,0.12),(s*0.65,y,0.95),chit,bone='knee%s.%s'%(nm,sg),seg=6,smooth=True)
        b.add('tcone',(0.09,0.02,1.02),(s*(0.65+ext)/2,y,0.47),chit,rot=(0,s*-24,0),bone='knee%s.%s'%(nm,sg),seg=6)
        for k in range(3): b.add('cone',(0.03,0.03,0.08),(s*(0.65+ext)/2+random.uniform(-0.05,0.05),y+random.uniform(-0.03,0.03),0.3+k*0.2),chit,rot=(0,s*-24,90),bone='knee%s.%s'%(nm,sg),seg=4)
    b.add('cyl',(0.08,0.08,0.55),(s*0.29,-0.8,0.46),pale,rot=(-70,0,s*-20),bone='arm.'+sg,seg=7)
    b.add('tcone',(0.08,0.02,0.45),(s*0.41,-1.22,0.2),pale,rot=(-45,0,s*-10),bone='claw.'+sg,seg=6)
    fingers(b,s*0.44,-1.38,0.12,'claw.'+sg,pale,n=3,length=0.16,s=s,spread=0.03,thick=0.014,curl=30)
b.build(arm)
def cidle(a,j=0): return {'body':{'loc':(0,0,0.02*a)},'head':{'rot':(0,0,9*a+25*j)},'neck':{'rot':(6*a,0,0)},'abd':{'rot':(4*a,0,0)},'abd2':{'rot':(6*a,0,0)},'arm.L':{'rot':(7*a,0,0)},'arm.R':{'rot':(-7*a,0,0)}}
H.anim(arm,'idle',[(1,cidle(0)),(13,cidle(1)),(20,cidle(1,1)),(23,cidle(1,-1)),(25,cidle(0)),(37,cidle(-1)),(49,cidle(0))])
def crawl(p):
    d={'body':{'loc':(0,0,0.03*abs(p))},'head':{'rot':(0,0,7*p)},'abd':{'rot':(0,0,5*p)},'abd2':{'rot':(0,0,-8*p)}}
    for s,sg in ((1,'L'),(-1,'R')):
        for i,(nm,y,ext) in enumerate(LEGS):
            ph=p if (i%2==0)==(sg=='L') else -p
            d['hip%s.%s'%(nm,sg)]={'rot':(0,0,36*ph)}; d['knee%s.%s'%(nm,sg)]={'rot':(0,26*max(0,ph)*s*-1,0)}
        d['arm.'+sg]={'rot':(22*(p if sg=='L' else -p),0,0)}
    return d
H.anim(arm,'crawl',[(1,crawl(1)),(6,crawl(0)),(11,crawl(-1)),(16,crawl(0)),(21,crawl(1))])
def pounce(t):
    d={'body':{'rot':(-25*t,0,0),'loc':(0,-0.3*t,0.35*t)},'neck':{'rot':(-22*t,0,0)},'head':{'rot':(-15*t,0,0)},'arm.L':{'rot':(-95*t,0,-22*t)},'arm.R':{'rot':(-95*t,0,22*t)},'claw.L':{'rot':(-30*t,0,0)},'claw.R':{'rot':(-30*t,0,0)},'abd':{'rot':(20*t,0,0)}}
    for s,sg in ((1,'L'),(-1,'R')):
        for nm,y,ext in LEGS: d['hip%s.%s'%(nm,sg)]={'rot':(0,0,-32*t)}
    return d
H.anim(arm,'pounce',[(1,pounce(0)),(6,pounce(1)),(14,pounce(1)),(21,pounce(0))],loop=False)
print(H.export(C,'crawler.glb'))

# ================= LIGHT EATER =================
C='CR_lighteater'; H.clear_coll(C)
blk=M('le_black',(0.02,0.02,0.025),rough=0.2); throat=M('le_throat',(0.95,0.4,0.05),emit=(1.0,0.45,0.05),estr=3.5); tongue=M('le_tongue',(0.6,0.12,0.1),rough=0.3); slit=M('le_slit',(0.15,0.12,0.1),rough=0.6)
bones=[('root',(0,0,0),(0,0,0.2),None),('body',(0,0,1.0),(0,0,1.9),'root'),('jaw',(0,-0.45,0.95),(0,-1.05,0.65),'body'),('brow',(0,-0.45,1.45),(0,-1.05,1.6),'body'),('tongue',(0,-0.5,1.05),(0,-1.1,0.95),'body')]
TP=[(_m.sin(_m.radians(i*45))*0.45,_m.cos(_m.radians(i*45))*0.45) for i in range(8)]
for i,(x,y) in enumerate(TP): bones+=[('tent%d'%i,(x,y,0.6),(x*1.7,y*1.7,0.05),'body')]
arm=H.armature('lighteater_rig',C,bones); b=H.B('lighteater',C)
jit(b.add('sph',(1.7,1.55,1.3),(0,0.05,1.3),blk,bone='body',seg=14,smooth=True),0.03)
for i in range(14):
    a=random.uniform(0,6.28); zz=random.uniform(0.9,1.9); r=random.uniform(0.12,0.32)
    b.add('sph',(r,r,r*0.8),(_m.sin(a)*0.75,0.05+_m.cos(a)*0.7,zz),blk,bone='body',seg=7,smooth=True)
for i in range(9):
    a=random.uniform(-1.2,1.2)
    b.add('box',(0.14,0.02,0.03),(_m.sin(a)*0.6,-0.55*_m.cos(a)+0.05,1.72+random.uniform(-0.05,0.1)),slit,rot=(0,0,random.uniform(-25,25)),bone='body')
b.add('sph',(1.1,0.6,0.75),(0,-0.68,1.2),throat,bone='body',seg=12,smooth=True)
b.add('sph',(0.3,0.5,0.15),(0,-0.85,1.0),tongue,bone='tongue',seg=8,smooth=True)
jit(b.add('sph',(1.2,0.7,0.42),(0,-0.7,1.62),blk,bone='brow',seg=12,smooth=True),0.02)
jit(b.add('sph',(1.2,0.75,0.48),(0,-0.7,0.8),blk,bone='jaw',seg=12,smooth=True),0.02)
teeth_row(b,-0.48,0.48,-0.98,1.46,'brow',tooth,n=11,h=0.2,up=True,jitter=0.05)
teeth_row(b,-0.36,0.36,-0.9,1.38,'brow',tooth,n=7,h=0.12,up=True,jitter=0.03)
teeth_row(b,-0.5,0.5,-0.98,0.98,'jaw',tooth,n=10,h=0.18,up=False,jitter=0.05)
teeth_row(b,-0.38,0.38,-0.88,1.02,'jaw',tooth,n=6,h=0.11,up=False,jitter=0.03)
for i,(x,y) in enumerate(TP):
    b.add('tcone',(0.16,0.03,0.7),(x*1.35,y*1.35,0.35),blk,rot=(-35*_m.cos(_m.radians(i*45)),35*_m.sin(_m.radians(i*45)),0),bone='tent%d'%i,seg=6)
    b.add('sph',(0.09,0.09,0.09),(x*1.6,y*1.6,0.12),throat,bone='tent%d'%i,seg=5)
b.build(arm)
def lidle(a):
    d={'body':{'loc':(0,0,0.08*a),'scale':(1+0.04*a,1+0.04*a,1-0.03*a)},'jaw':{'rot':(-7*a-7,0,0)},'brow':{'rot':(4*a,0,0)},'tongue':{'rot':(10*a,0,0)}}
    for i in range(8): d['tent%d'%i]={'rot':(11*a*(1 if i%2 else -1),0,0)}
    return d
H.anim(arm,'idle',[(1,lidle(0)),(19,lidle(1)),(37,lidle(0)),(55,lidle(-1)),(73,lidle(0))])
def lmove(p):
    d={'body':{'loc':(0,0,0.12*abs(p)),'rot':(8*p,0,0)},'jaw':{'rot':(-12,0,0)},'tongue':{'rot':(8*p,0,0)}}
    for i in range(8): d['tent%d'%i]={'rot':(26*p*(1 if i%2 else -1),10*p,0)}
    return d
H.anim(arm,'move',[(1,lmove(1)),(11,lmove(0)),(21,lmove(-1)),(31,lmove(0)),(41,lmove(1))])
def leat(t):
    d={'jaw':{'rot':(-60*t-7,0,0)},'brow':{'rot':(28*t,0,0)},'body':{'scale':(1+0.15*t,1+0.15*t,1+0.1*t),'loc':(0,-0.25*t,0)},'tongue':{'rot':(-40*t,0,0),'loc':(0,-0.3*t,0)}}
    for i in range(8): d['tent%d'%i]={'rot':(-30*t,0,0)}
    return d
H.anim(arm,'eat',[(1,leat(0)),(6,leat(1)),(18,leat(1)),(28,leat(0))],loop=False)
print(H.export(C,'lighteater.glb'))

# ================= MAN IN THE WINDOW =================
C='CR_window'; H.clear_coll(C)
suit=M('mw_suit',(0.07,0.07,0.09),rough=0.95); face=M('mw_face',(0.88,0.86,0.82),rough=0.35); pit=M('mw_pit',(0.0,0.0,0.0)); thread=M('mw_thread',(0.3,0.05,0.05),rough=0.8); shirt=M('mw_shirt',(0.75,0.72,0.65),rough=0.9)
hb=humanoid(hip=1.1,chest=1.55,neck=1.82,head=2.05,sh=0.2,hipw=0.1,armlen=(0.45,0.42))
arm=H.armature('window_rig',C,hb); b=H.B('window',C)
b.add('box',(0.36,0.2,0.26),(0,0,1.18),suit,bone='hips')
b.add('box',(0.4,0.22,0.5),(0,0,1.55),suit,weights=(('hips','spine'),(1.22,1.55)))
b.add('box',(0.14,0.03,0.5),(0,-0.12,1.55),shirt,weights=(('hips','spine'),(1.22,1.55)))
b.add('box',(0.44,0.24,0.28),(0,0,1.72),suit,bone='chest')
b.add('box',(0.1,0.03,0.24),(0,-0.13,1.72),shirt,bone='chest')
b.add('box',(0.05,0.02,0.36),(0,-0.14,1.6),thread,weights=(('spine','chest'),(1.4,1.7)))  # tie
for i in range(5): b.add('box',(0.06,0.03,0.06),(random.uniform(-0.15,0.15),-0.12,random.uniform(1.25,1.7)),M('mw_stain',(0.02,0.02,0.02)),weights=(('hips','chest'),(1.2,1.7)))
b.add('cyl',(0.08,0.08,0.16),(0,0,1.86),face,bone='neck',seg=7)
jit(b.add('sph',(0.22,0.25,0.32),(0,0,2.06),face,bone='head',seg=12,smooth=True),0.006)
b.mirror('sph',(0.07,0.05,0.09),(0.065,-0.11,2.1),pit,bone='head',seg=7)
b.add('box',(0.02,0.04,0.05),(0,-0.13,2.02),face,bone='head')
b.add('box',(0.16,0.02,0.012),(0,-0.125,1.95),pit,bone='head')  # sewn mouth
for i in range(7): b.add('box',(0.006,0.03,0.03),(-0.075+i*0.025,-0.13,1.95),thread,rot=(0,random.uniform(-15,15),0),bone='head')
b.add('sph',(0.24,0.26,0.16),(0,0.02,2.2),M('mw_hair',(0.08,0.07,0.06),rough=0.9),bone='head',seg=10,smooth=True)
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.1,0.1,0.45),(s*0.215,0,1.545),suit,bone='upperarm.'+sg,seg=7)
    b.add('cyl',(0.085,0.085,0.42),(s*0.24,0,1.11),suit,bone='forearm.'+sg,seg=7)
    b.add('cyl',(0.09,0.09,0.03),(s*0.24,0,0.9),shirt,bone='forearm.'+sg,seg=7)
    b.add('box',(0.07,0.09,0.16),(s*0.26,0,0.82),face,bone='hand.'+sg)
    fingers(b,s*0.26,-0.01,0.74,'hand.'+sg,face,n=4,length=0.26,s=s,spread=0.024,thick=0.014,curl=4)
    b.add('cyl',(0.13,0.13,0.55),(s*0.1,0,0.83),suit,bone='thigh.'+sg,seg=7)
    b.add('cyl',(0.11,0.11,0.5),(s*0.1,0,0.33),suit,bone='shin.'+sg,seg=7)
    b.add('box',(0.11,0.3,0.06),(s*0.1,-0.09,0.03),pit,bone='foot.'+sg)
b.build(arm)
H.anim(arm,'idle',[(1,{}),(37,{'chest':{'rot':(1.5,0,0)},'head':{'rot':(2,0,3)}}),(73,{})])
reach=lambda t:{'upperarm.L':{'rot':(-98*t,0,-12*t)},'upperarm.R':{'rot':(-98*t,0,12*t)},'forearm.L':{'rot':(-12*t,0,0)},'forearm.R':{'rot':(-12*t,0,0)},'hand.L':{'rot':(-20*t,0,0)},'hand.R':{'rot':(-20*t,0,0)},'head':{'rot':(-22*t,0,12*t)},'chest':{'rot':(8*t,0,0)}}
H.anim(arm,'reach',[(1,reach(0)),(41,reach(1)),(61,reach(1))],loop=False)
print(H.export(C,'window.glb'))

# ================= HOLLOW HOUND =================
C='CR_hound'; H.clear_coll(C)
bone_m=M('hound_bone',(0.75,0.7,0.6),rough=0.6); hide=M('hound_hide',(0.18,0.13,0.11),rough=0.85); glow=M('hound_glow',(0.4,0.95,0.5),emit=(0.3,1.0,0.4),estr=3.0); raw=M('hound_raw',(0.45,0.1,0.1),rough=0.35)
bones=[('root',(0,0,0),(0,0,0.2),None),('spine',(0,0.5,0.78),(0,-0.5,0.82),'root'),('neck',(0,-0.5,0.82),(0,-0.85,1.0),'spine'),('head',(0,-0.85,1.0),(0,-1.25,0.92),'neck'),('jaw',(0,-0.9,0.88),(0,-1.25,0.78),'head'),('tail',(0,0.55,0.78),(0,1.0,0.9),'spine'),('tail2',(0,1.0,0.9),(0,1.45,0.8),'tail')]
LG=[('fl',0.16,-0.4),('fr',-0.16,-0.4),('bl',0.16,0.45),('br',-0.16,0.45)]
for nm,x,y in LG: bones+=[('up'+nm,(x,y,0.78),(x,y+0.05,0.42),'spine'),('lo'+nm,(x,y+0.05,0.42),(x,y-0.02,0.0),'up'+nm)]
arm=H.armature('hound_rig',C,bones); b=H.B('hound',C)
b.add('cyl',(0.11,0.11,1.1),(0,0.0,0.9),bone_m,rot=(90,0,0),bone='spine',seg=7)
vertebrae(b,[(0,-0.4+i*0.16,0.96) for i in range(7)],'spine',bone_m,0.06)
for i in range(7):
    y=-0.4+i*0.14
    b.add('box',(0.03,0.04,0.42),(0.19,y,0.7),bone_m,rot=(0,-14,0),bone='spine'); b.add('box',(0.03,0.04,0.42),(-0.19,y,0.7),bone_m,rot=(0,14,0),bone='spine')
    b.add('box',(0.4,0.04,0.03),(0,y,0.5),bone_m,bone='spine')
b.add('sph',(0.16,0.2,0.14),(0,0.0,0.62),raw,bone='spine',seg=8,smooth=True)  # dangling organ
jit(b.add('box',(0.34,0.34,0.3),(0,0.5,0.78),hide,bone='spine'),0.02)
jit(b.add('box',(0.3,0.24,0.26),(0,-0.5,0.84),hide,bone='spine'),0.02)
for i in range(6): b.add('box',(0.08,0.14,0.02),(random.uniform(-0.18,0.18),random.uniform(-0.55,0.6),random.uniform(0.6,0.95)),hide,rot=(random.uniform(-40,40),random.uniform(-40,40),0),bone='spine')
b.add('cyl',(0.13,0.13,0.42),(0,-0.67,0.92),hide,rot=(62,0,0),bone='neck',seg=7)
jit(b.add('box',(0.22,0.46,0.2),(0,-1.05,1.0),bone_m,bone='head'),0.01)
b.add('box',(0.18,0.2,0.1),(0,-0.85,1.12),bone_m,bone='head')
b.add('box',(0.18,0.34,0.07),(0,-1.1,0.84),bone_m,bone='jaw')
b.mirror('sph',(0.07,0.07,0.07),(0.08,-1.18,1.05),glow,bone='head',seg=7)
b.mirror('box',(0.06,0.08,0.03),(0.08,-1.2,1.1),bone_m,rot=(0,0,20),bone='head')
teeth_row(b,-0.08,0.08,-1.28,0.9,'head',bone_m,n=6,h=0.09,up=True,jitter=0.02)
teeth_row(b,-0.07,0.07,-1.28,0.86,'jaw',bone_m,n=5,h=0.07,up=False,jitter=0.02)
b.mirror('cone',(0.05,0.05,0.14),(0.09,-1.24,0.94),bone_m,rot=(180,0,0),bone='head',seg=4)
b.add('tcone',(0.09,0.05,0.5),(0,0.78,0.86),hide,rot=(-75,0,0),bone='tail',seg=5)
vertebrae(b,[(0,1.0+i*0.12,0.88-i*0.03) for i in range(4)],'tail2',bone_m,0.04)
for nm,x,y in LG:
    b.add('cyl',(0.09,0.09,0.36),(x,y+0.02,0.6),hide,bone='up'+nm,seg=7)
    b.add('sph',(0.1,0.1,0.1),(x,y+0.03,0.42),bone_m,bone='lo'+nm,seg=6)
    b.add('tcone',(0.065,0.045,0.42),(x,y+0.02,0.21),bone_m,bone='lo'+nm,seg=5)
    for k in range(3): b.add('cone',(0.03,0.03,0.09),(x+(k-1)*0.035,y-0.06,0.03),bone_m,rot=(-70,0,0),bone='lo'+nm,seg=4)
b.build(arm)
hidle=lambda a,j=0:{'spine':{'loc':(0,0,0.02*a)},'head':{'rot':(0,0,12*a+18*j)},'neck':{'rot':(5*a,0,0)},'tail':{'rot':(0,0,22*a)},'tail2':{'rot':(0,0,25*a)},'jaw':{'rot':(6*j,0,0)}}
H.anim(arm,'idle',[(1,hidle(0)),(19,hidle(1)),(30,hidle(1,1)),(33,hidle(1,0)),(37,hidle(0)),(55,hidle(-1)),(73,hidle(0))])
def run(p):
    d={'spine':{'rot':(-11*p,0,0),'loc':(0,0,0.08*abs(p))},'neck':{'rot':(9*p,0,0)},'tail':{'rot':(16*p,0,0)},'tail2':{'rot':(20*p,0,0)},'jaw':{'rot':(10,0,0)}}
    d['upfl']={'rot':(46*p,0,0)}; d['upfr']={'rot':(46*p,0,0)}; d['upbl']={'rot':(-46*p,0,0)}; d['upbr']={'rot':(-46*p,0,0)}
    d['lofl']={'rot':(-32*max(0,p),0,0)}; d['lofr']={'rot':(-32*max(0,p),0,0)}; d['lobl']={'rot':(36*max(0,-p),0,0)}; d['lobr']={'rot':(36*max(0,-p),0,0)}
    return d
H.anim(arm,'run',[(1,run(1)),(5,run(0)),(9,run(-1)),(13,run(0)),(17,run(1))])
bite=lambda t:{'neck':{'rot':(-26*t,0,0)},'head':{'rot':(-12*t,0,0)},'jaw':{'rot':(40*t,0,0)},'spine':{'loc':(0,-0.32*t,0)}}
H.anim(arm,'bite',[(1,bite(0)),(5,bite(1)),(11,bite(1)),(17,bite(0))],loop=False)
print(H.export(C,'hound.glb'))

# ================= THE STACK =================
C='CR_stack'; H.clear_coll(C)
wood=M('stack_wood',(0.5,0.36,0.2),rough=0.9); wood2=M('stack_wood2',(0.36,0.25,0.14),rough=0.9); flesh=M('stack_flesh',(0.62,0.4,0.38),rough=0.3); inner=M('stack_inner',(0.35,0.06,0.08),rough=0.25); seye=M('stack_eye',(0.9,0.85,0.4),emit=(1,0.9,0.3),estr=2)
bones=[('root',(0,0,0),(0,0,0.2),None),('crate',(0,0,0.4),(0,0,0.9),'root'),('lid',(0,0.4,0.8),(0,-0.4,0.8),'crate'),('arm.L',(0.4,0,0.5),(0.9,0,0.2),'crate'),('arm.R',(-0.4,0,0.5),(-0.9,0,0.2),'crate')]
for i,(x,y) in enumerate([(0.3,-0.3),(-0.3,-0.3),(0.3,0.3),(-0.3,0.3)]): bones+=[('leg%d'%i,(x,y,0.2),(x*1.3,y*1.3,-0.35),'crate')]
arm=H.armature('stack_rig',C,bones); b=H.B('stack',C)
b.add('box',(0.76,0.76,0.66),(0,0,0.42),inner,bone='crate')  # fleshy interior seen through slat gaps
for s in range(3):
    for (x,y,rot) in [(0.41,0,0),(-0.41,0,0),(0,0.41,90),(0,-0.41,90)]:
        b.add('box',(0.06,0.84,0.18) if x else (0.84,0.06,0.18),(x,y,0.18+s*0.24),wood if s%2 else wood2,bone='crate')
for (x,y) in [(0.41,0.41),(-0.41,0.41),(0.41,-0.41),(-0.41,-0.41)]: b.add('box',(0.07,0.07,0.74),(x,y,0.42),wood2,bone='crate')
b.add('box',(0.82,0.82,0.06),(0,0,0.8),wood,bone='lid'); b.add('box',(0.6,0.6,0.03),(0,0,0.76),inner,bone='lid')
for i in range(4):
    a=i*1.57+0.4; b.add('sph',(0.07,0.07,0.07),(_m.sin(a)*0.38,_m.cos(a)*0.38,0.3+i*0.12),seye,bone='crate',seg=6)
teeth_row(b,-0.3,0.3,-0.36,0.74,'crate',tooth,n=7,h=0.12,up=False)
teeth_row(b,-0.3,0.3,0.36,0.74,'crate',tooth,n=7,h=0.12,up=False)
teeth_row(b,-0.3,0.3,-0.3,0.78,'lid',tooth,n=6,h=0.1,up=True)
b.add('sph',(0.2,0.36,0.1),(0,0,0.72),inner,bone='crate',seg=8,smooth=True)  # tongue
for s,sg in ((1,'L'),(-1,'R')):
    b.add('tcone',(0.1,0.05,0.64),(s*0.68,0,0.36),flesh,rot=(0,s*-60,0),bone='arm.'+sg,seg=7)
    fingers(b,s*0.97,0,0.22,'arm.'+sg,flesh,n=4,length=0.2,s=s,spread=0.03,thick=0.016,curl=25)
for i,(x,y) in enumerate([(0.3,-0.3),(-0.3,-0.3),(0.3,0.3),(-0.3,0.3)]):
    b.add('tcone',(0.09,0.03,0.62),(x*1.15,y*1.15,-0.07),flesh,rot=(-_m.degrees(_m.atan2(y,1))*0.6,_m.degrees(_m.atan2(x,1))*0.6,0),bone='leg%d'%i,seg=6)
    b.add('cone',(0.05,0.05,0.12),(x*1.3,y*1.3,-0.4),tooth,rot=(180,0,0),bone='leg%d'%i,seg=4)
b.build(arm)
HID={'arm.L':{'scale':(0.05,0.05,0.05)},'arm.R':{'scale':(0.05,0.05,0.05)}}
for i in range(4): HID['leg%d'%i]={'scale':(0.05,0.05,0.05)}
def sidle(a):
    d=dict(HID); d['crate']={'rot':(0,0,1.5*a)}; d['lid']={'rot':(2*abs(a),0,0)}; return d
H.anim(arm,'idle',[(1,sidle(0)),(40,sidle(0)),(43,sidle(1)),(46,sidle(-1)),(49,sidle(0)),(97,sidle(0))])
def reveal(t):
    d={'arm.L':{'scale':(t,t,t) if t>0.05 else (0.05,0.05,0.05),'rot':(0,0,-30*(1-t))},'arm.R':{'scale':(t,t,t) if t>0.05 else (0.05,0.05,0.05),'rot':(0,0,30*(1-t))},'lid':{'rot':(-55*t,0,0)},'crate':{'loc':(0,0,0.35*t),'rot':(-8*t,0,0)}}
    for i in range(4): d['leg%d'%i]={'scale':(t,t,t) if t>0.05 else (0.05,0.05,0.05)}
    return d
H.anim(arm,'reveal',[(1,reveal(0)),(9,reveal(1)),(25,reveal(1))],loop=False)
def srun(p):
    d={'crate':{'loc':(0,0,0.35+0.06*abs(p)),'rot':(-10+4*p,0,6*p)},'lid':{'rot':(-45-10*abs(p),0,0)},'arm.L':{'rot':(-40*p,0,0)},'arm.R':{'rot':(40*p,0,0)}}
    for i in range(4): d['leg%d'%i]={'rot':(30*p*(1 if i in (0,3) else -1),0,0)}
    return d
H.anim(arm,'run',[(1,srun(1)),(6,srun(0)),(11,srun(-1)),(16,srun(0)),(21,srun(1))])
print(H.export(C,'stack.glb'))

# ================= DRIFTER =================
C='CR_drifter'; H.clear_coll(C)
bell=M('drifter_bell',(0.5,0.85,0.9),emit=(0.2,0.6,0.7),estr=0.8,alpha=0.42,rough=0.15); core=M('drifter_core',(0.9,0.95,1.0),emit=(0.6,0.9,1.0),estr=2.5); veinm=M('drifter_vein',(0.3,0.9,0.8),emit=(0.2,0.7,0.6),estr=1.2)
bones=[('root',(0,0,0),(0,0,0.2),None),('bell',(0,0,0.6),(0,0,1.2),'root')]
TP=[(_m.sin(_m.radians(i*40))*0.25,_m.cos(_m.radians(i*40))*0.25) for i in range(9)]
for i,(x,y) in enumerate(TP): bones+=[('tent%d'%i,(x,y,0.6),(x*1.4,y*1.4,0.0),'bell')]
arm=H.armature('drifter_rig',C,bones); b=H.B('drifter',C)
jit(b.add('sph',(0.95,0.95,0.75),(0,0,0.95),bell,bone='bell',seg=14,smooth=True),0.02)
b.add('sph',(0.3,0.3,0.36),(0,0,0.9),core,bone='bell',seg=8,smooth=True)
for i in range(5): b.add('sph',(0.08,0.08,0.1),(random.uniform(-0.2,0.2),random.uniform(-0.2,0.2),random.uniform(0.75,1.1)),core,bone='bell',seg=6)
for i in range(6):
    a=i*1.05; b.add('box',(0.02,0.02,0.5),(_m.sin(a)*0.22,_m.cos(a)*0.22,0.95),veinm,rot=(_m.cos(a)*35,-_m.sin(a)*35,0),bone='bell')
for i,(x,y) in enumerate(TP):
    L=0.6+random.uniform(0,0.5)
    b.add('tcone',(0.05,0.01,L),(x*1.2,y*1.2,0.6-L/2),bell,rot=(-18*_m.cos(_m.radians(i*40)),18*_m.sin(_m.radians(i*40)),0),bone='tent%d'%i,seg=4)
    for k in range(3): b.add('cone',(0.02,0.02,0.05),(x*1.2,y*1.2,0.55-k*L*0.3),veinm,rot=(0,0,random.uniform(0,180)),bone='tent%d'%i,seg=3)
b.build(arm)
def dfl(a):
    d={'bell':{'loc':(0,0,0.15*a),'scale':(1+0.08*a,1+0.08*a,1-0.1*a)}}
    for i in range(9): d['tent%d'%i]={'rot':(14*a*(1 if i%2 else -1),8*a,0)}
    return d
H.anim(arm,'float',[(1,dfl(0)),(25,dfl(1)),(49,dfl(0)),(73,dfl(-1)),(97,dfl(0))])
print(H.export(C,'drifter.glb'))

# ================= WARDEN =================
C='CR_warden'; H.clear_coll(C)
iron=M('warden_iron',(0.15,0.14,0.15),rough=0.45,metal=0.6); rust=M('warden_rust',(0.36,0.17,0.09),rough=0.9); core=M('warden_core',(1.0,0.15,0.05),emit=(1.0,0.12,0.03),estr=4.5); chain=M('warden_chain',(0.32,0.32,0.34),rough=0.35,metal=0.8); cloth=M('warden_cloth',(0.12,0.1,0.09),rough=1.0); skull=M('warden_skull',(0.7,0.65,0.55),rough=0.6); rivet=M('warden_rivet',(0.5,0.48,0.45),rough=0.3,metal=0.9)
hb=humanoid(hip=1.6,chest=2.35,neck=2.8,head=3.2,sh=0.6,hipw=0.27,armlen=(0.65,0.6))
arm=H.armature('warden_rig',C,hb); b=H.B('warden',C)
b.add('box',(0.95,0.65,0.45),(0,0,1.7),iron,bone='hips')
for i in range(4): b.add('box',(0.14,0.5,0.7),(-0.42+i*0.28,0,1.35),cloth,rot=(0,0,random.uniform(-6,6)),bone='hips')
b.add('tcone',(0.95,1.4,0.75),(0,0,2.05),rust,weights=(('hips','spine'),(1.72,2.35)),seg=9)
b.add('box',(1.4,0.85,0.6),(0,0,2.55),iron,bone='chest')
b.add('box',(0.55,0.55,0.14),(0,-0.32,2.78),rust,bone='chest')
for (x,z) in [(-0.55,2.4),(0.55,2.4),(-0.55,2.7),(0.55,2.7),(-0.2,2.32),(0.2,2.32)]: b.add('sph',(0.07,0.07,0.07),(x,-0.44,z),rivet,bone='chest',seg=6)
b.mirror('sph',(0.55,0.55,0.45),(0.66,0,2.8),iron,bone='upperarm.%s',seg=9)
b.mirror('cone',(0.12,0.12,0.4),(0.75,0,3.15),iron,bone='upperarm.%s',seg=5)
b.mirror('cone',(0.1,0.1,0.3),(0.95,0.05,3.0),iron,rot=(0,60,0),bone='upperarm.%s',seg=5)
b.add('box',(0.32,0.32,0.16),(0,0,2.86),iron,bone='neck')
for (x,y) in [(0.2,0.2),(-0.2,0.2),(0.2,-0.2),(-0.2,-0.2)]: b.add('box',(0.05,0.05,0.56),(x,y,3.22),iron,bone='head')
b.add('box',(0.48,0.48,0.05),(0,0,3.5),iron,bone='head'); b.add('box',(0.48,0.48,0.05),(0,0,2.95),iron,bone='head')
b.add('cone',(0.2,0.2,0.25),(0,0,3.62),iron,bone='head',seg=6)
b.add('sph',(0.26,0.28,0.3),(0,0,3.22),skull,bone='head',seg=9,smooth=True)
b.mirror('sph',(0.07,0.05,0.08),(0.07,-0.12,3.26),core,bone='head',seg=6)
b.add('box',(0.14,0.05,0.06),(0,-0.13,3.12),skull,bone='head')
b.add('sph',(0.12,0.12,0.12),(0,0,3.18),core,bone='head',seg=6)
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.32,0.32,0.65),(s*0.63,0,2.42),rust,bone='upperarm.'+sg,seg=8)
    b.add('cyl',(0.3,0.3,0.6),(s*0.65,0,1.8),iron,bone='forearm.'+sg,seg=8)
    for k in range(3): b.add('box',(0.36,0.06,0.06),(s*0.65,-0.3,1.6+k*0.2),rivet,bone='forearm.'+sg)
    b.add('box',(0.34,0.34,0.32),(s*0.67,0,1.32),iron,bone='hand.'+sg)
    fingers(b,s*0.67,-0.05,1.16,'hand.'+sg,iron,n=4,length=0.3,s=s,spread=0.07,thick=0.05,curl=20)
    for k in range(7): b.add('box',(0.07,0.11,0.16),(s*0.67+0.3*s,0.06,1.25-k*0.14),chain,rot=(0,0,90*(k%2)),bone='hand.'+sg)
    b.add('cyl',(0.36,0.36,0.75),(s*0.27,0,1.22),rust,bone='thigh.'+sg,seg=8)
    b.add('box',(0.4,0.2,0.3),(s*0.27,-0.2,1.05),iron,bone='thigh.'+sg)
    b.add('cyl',(0.32,0.32,0.75),(s*0.27,0,0.47),iron,bone='shin.'+sg,seg=8)
    b.add('box',(0.38,0.58,0.18),(s*0.27,-0.1,0.09),iron,bone='foot.'+sg)
    for k in range(3): b.add('cone',(0.06,0.06,0.12),(s*0.27+(k-1)*0.1,-0.4,0.1),rivet,rot=(-90,0,0),bone='foot.'+sg,seg=4)
b.build(arm)
widle=lambda a:{'chest':{'rot':(3*a+2,0,0)},'head':{'rot':(0,0,9*a)},'upperarm.L':{'rot':(0,0,3*a)},'upperarm.R':{'rot':(0,0,-3*a)},'hand.L':{'rot':(8*a,0,0)},'hand.R':{'rot':(-8*a,0,0)}}
H.anim(arm,'idle',[(1,widle(0)),(25,widle(1)),(49,widle(0)),(73,widle(-1)),(97,widle(0))])
wwalk=lambda p:{'thigh.L':{'rot':(26*p,0,0)},'thigh.R':{'rot':(-26*p,0,0)},'shin.L':{'rot':(-16*max(0,p),0,0)},'shin.R':{'rot':(-16*max(0,-p),0,0)},'upperarm.L':{'rot':(-16*p,0,9)},'upperarm.R':{'rot':(16*p,0,-9)},'hips':{'loc':(0,0,0.05*abs(p)-0.03),'rot':(0,0,4*p)},'chest':{'rot':(6,0,-4*p)},'head':{'rot':(0,0,-6*p)}}
H.anim(arm,'walk',[(1,wwalk(1)),(13,wwalk(0)),(25,wwalk(-1)),(37,wwalk(0)),(49,wwalk(1))])
def smash(t,dn):
    up=-150*t if not dn else -60
    return {'upperarm.L':{'rot':(up,0,-15)},'upperarm.R':{'rot':(up,0,15)},'forearm.L':{'rot':(-30*t,0,0)},'forearm.R':{'rot':(-30*t,0,0)},'chest':{'rot':(-15*t if not dn else 35,0,0)},'hips':{'loc':(0,0,-0.15 if dn else 0)},'head':{'rot':(-10*t if not dn else 20,0,0)}}
H.anim(arm,'smash',[(1,smash(0,False)),(13,smash(1,False)),(19,smash(1,True)),(31,smash(1,True)),(43,smash(0,False))],loop=False)
print(H.export(C,'warden.glb'))
for c,n,tr,fr in [('CR_echo','echo2',[None,'listen','lunge'],[1,20,8]),('CR_crawler','crawler2',[None,'pounce'],[1,8]),('CR_lighteater','lighteater2',[None,'eat'],[1,8]),('CR_window','window2',[None,'reach'],[1,41]),('CR_hound','hound2',[None,'bite'],[1,6]),('CR_stack','stack2',[None,'reveal'],[1,20]),('CR_drifter','drifter2',[None],[1]),('CR_warden','warden2',[None,'smash'],[1,20])]:
    print(H.sheet(c,n,tr,fr,size=360))
H.finish_all()
