# DEAD AIR — Man in the Window v3 + Crawler v3 (same bone and clip names as v2). Set WHICH='window' / 'crawler' before exec.
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(19)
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
def fingers(b,x,y,z,bone,m,n=4,length=0.28,s=1,spread=0.028,thick=0.016,curl=0):
    for i in range(n):
        fx=x+s*(i-(n-1)/2)*spread
        b.add('box',(thick,thick*1.2,length),(fx,y+i*0.006,z-length/2),m,rot=(curl+random.uniform(-6,6),0,random.uniform(-4,4)),bone=bone)
        b.add('box',(thick*0.8,thick,length*0.5),(fx,y-0.01,z-length-length*0.22),m,rot=(curl*1.6+random.uniform(-8,8),0,0),bone=bone)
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
tooth=M('v3_teeth',(0.85,0.8,0.7),rough=0.5)
WHICH=globals().get('WHICH','window crawler').split()

# ================= MAN IN THE WINDOW v3 =================
if 'window' in WHICH:
    C='CR_window'; H.clear_coll(C)
    suit=M('mw_suit',(0.07,0.07,0.09),rough=0.95); face=M('mw_face',(0.88,0.86,0.82),rough=0.35); pit=M('mw_pit',(0.0,0.0,0.0)); thread=M('mw_thread',(0.3,0.05,0.05),rough=0.8)
    shirt=M('mw_shirt',(0.75,0.72,0.65),rough=0.9); glint=M('mw_glint',(0.9,0.9,1.0),emit=(0.6,0.7,1.0),estr=1.2); hair=M('mw_hair',(0.08,0.07,0.06),rough=0.9); stain=M('mw_stain',(0.02,0.02,0.02)); vein=M('mw_vein',(0.35,0.2,0.3),rough=0.6)
    hb=humanoid(hip=1.1,chest=1.55,neck=1.84,head=2.08,sh=0.2,hipw=0.1,armlen=(0.46,0.44))
    arm=H.armature('window_rig',C,hb); b=H.B('window',C)
    # torso: gaunt, coat with tails and torn hem
    b.add('box',(0.34,0.2,0.24),(0,0,1.18),suit,bone='hips')
    b.add('tcone',(0.34,0.44,0.5),(0,0,1.55),suit,weights=(('hips','spine'),(1.22,1.55)),seg=8,smooth=True)
    b.add('box',(0.44,0.24,0.28),(0,0,1.72),suit,bone='chest')
    b.mirror('box',(0.14,0.06,0.05),(0.13,-0.05,1.84),face,rot=(0,0,-12),bone='chest')                      # clavicles showing
    b.add('box',(0.14,0.03,0.5),(0,-0.12,1.55),shirt,weights=(('hips','spine'),(1.22,1.55)))
    b.add('box',(0.1,0.03,0.24),(0,-0.13,1.72),shirt,bone='chest')
    b.mirror('box',(0.1,0.04,0.12),(0.07,-0.13,1.8),shirt,rot=(0,0,25),bone='chest')                       # collar
    b.add('box',(0.05,0.02,0.4),(0,-0.14,1.58),thread,weights=(('spine','chest'),(1.4,1.7)))                # tie
    for i in range(9): b.add('box',(0.07,0.03,random.uniform(0.25,0.45)),(-0.16+i*0.04,0.1+random.uniform(-0.02,0.02),1.0),suit,rot=(random.uniform(-8,8),0,random.uniform(-6,6)),bone='hips')   # coat tails
    for i in range(6): b.add('box',(0.06,0.03,0.06),(random.uniform(-0.15,0.15),-0.12,random.uniform(1.25,1.7)),stain,weights=(('hips','chest'),(1.2,1.7)))
    # neck: too long, with tendons
    b.add('cyl',(0.075,0.075,0.22),(0,0,1.9),face,bone='neck',seg=7)
    for s in (1,-1): b.add('cyl',(0.02,0.02,0.2),(s*0.05,-0.03,1.9),vein,rot=(0,0,0),bone='neck',seg=4)
    # head: elongated, hollow eye pits with a glint deep inside, sewn mouth, cracked skin
    jit(b.add('sph',(0.22,0.25,0.34),(0,0,2.1),face,bone='head',seg=12,smooth=True),0.006)
    b.mirror('sph',(0.08,0.06,0.1),(0.065,-0.11,2.14),pit,bone='head',seg=7)
    b.mirror('sph',(0.018,0.018,0.018),(0.065,-0.09,2.14),glint,bone='head',seg=5)
    b.add('box',(0.02,0.04,0.06),(0,-0.13,2.04),face,bone='head')                                            # nose
    b.add('box',(0.17,0.02,0.012),(0,-0.125,1.96),pit,bone='head')                                          # sewn mouth
    for i in range(8): b.add('box',(0.006,0.03,0.035),(-0.085+i*0.024,-0.13,1.96),thread,rot=(0,random.uniform(-25,25),0),bone='head')
    for i in range(3): b.add('box',(0.006,0.01,random.uniform(0.08,0.16)),(random.uniform(-0.12,0.12),-0.125,random.uniform(2.0,2.25)),pit,rot=(random.uniform(-30,30),0,random.uniform(-30,30)),bone='head')   # cracks
    b.add('sph',(0.24,0.27,0.16),(0,0.02,2.26),hair,bone='head',seg=10,smooth=True)
    for i in range(10): b.add('box',(0.02,0.02,random.uniform(0.15,0.3)),(random.uniform(-0.18,0.18),random.uniform(-0.05,0.15),2.12),hair,rot=(random.uniform(-25,25),0,random.uniform(-25,25)),bone='head')   # lank strands
    b.add('cyl',(0.3,0.3,0.03),(0,0.0,2.3),suit,bone='head',seg=12); b.add('cyl',(0.2,0.18,0.14),(0,0.0,2.38),suit,bone='head',seg=12)   # bowler hat
    for s,sg in ((1,'L'),(-1,'R')):
        b.add('cyl',(0.09,0.09,0.46),(s*0.215,0,1.55),suit,bone='upperarm.'+sg,seg=7)
        b.add('cyl',(0.075,0.075,0.44),(s*0.24,0,1.1),suit,bone='forearm.'+sg,seg=7)
        b.add('cyl',(0.085,0.085,0.03),(s*0.24,0,0.88),shirt,bone='forearm.'+sg,seg=7)
        b.add('box',(0.065,0.085,0.15),(s*0.26,0,0.8),face,bone='hand.'+sg)
        fingers(b,s*0.26,-0.01,0.72,'hand.'+sg,face,n=5,length=0.32,s=s,spread=0.022,thick=0.012,curl=6)
        b.add('cyl',(0.12,0.12,0.55),(s*0.1,0,0.83),suit,bone='thigh.'+sg,seg=7)
        b.add('cyl',(0.1,0.1,0.5),(s*0.1,0,0.33),suit,bone='shin.'+sg,seg=7)
        b.add('box',(0.11,0.3,0.06),(s*0.1,-0.09,0.03),pit,bone='foot.'+sg)
    b.build(arm)
    def widle(a,tilt=0,tw=0):
        return {'chest':{'rot':(1.5*a,0,0)},'spine':{'rot':(0,0,2*a)},'head':{'rot':(2*a+tw*6,0,3*a+tilt*14)},'neck':{'rot':(0,0,tilt*6)},'upperarm.L':{'rot':(0,0,-2*a)},'upperarm.R':{'rot':(0,0,2*a)},'hand.L':{'rot':(tw*10,0,0)},'hand.R':{'rot':(tw*10,0,0)}}
    H.anim(arm,'idle',[(1,widle(0)),(37,widle(1)),(73,widle(0)),(80,widle(0,1)),(84,widle(0,1,1)),(88,widle(0,1)),(109,widle(-1)),(145,widle(0))])
    reach=lambda t:{'upperarm.L':{'rot':(-98*t,0,-12*t)},'upperarm.R':{'rot':(-98*t,0,12*t)},'forearm.L':{'rot':(-12*t,0,0)},'forearm.R':{'rot':(-12*t,0,0)},'hand.L':{'rot':(-20*t,0,0)},'hand.R':{'rot':(-20*t,0,0)},'head':{'rot':(-22*t,0,12*t)},'chest':{'rot':(8*t,0,0)},'neck':{'rot':(-10*t,0,0)}}
    H.anim(arm,'reach',[(1,reach(0)),(25,reach(0.7)),(41,reach(1)),(61,reach(1))],loop=False)
    finish(C); print(H.export(C,'window.glb'))
    print(H.sheet(C,'window3.png',['idle','idle','reach'],[1,84,41]))

# ================= CRAWLER v3 =================
if 'crawler' in WHICH:
    C='CR_crawler'; H.clear_coll(C)
    chit=M('crawler_chitin',(0.1,0.09,0.11),rough=0.25,metal=0.15); plate=M('crawler_plate',(0.16,0.13,0.15),rough=0.3,metal=0.2); pale=M('crawler_pale',(0.62,0.56,0.52),rough=0.35)
    eye=M('crawler_eye',(0.95,0.92,0.6),emit=(1.0,0.95,0.5),estr=2.5); gum=M('crawler_gum',(0.35,0.08,0.1),rough=0.3); hairm=M('crawler_hair',(0.05,0.04,0.04),rough=1.0); lid=M('crawler_lid',(0.5,0.42,0.4),rough=0.5)
    bones=[('root',(0,0,0),(0,0,0.2),None),('body',(0,0.5,0.5),(0,-0.45,0.55),'root'),('neck',(0,-0.45,0.55),(0,-0.85,0.6),'body'),('head',(0,-0.85,0.6),(0,-1.2,0.55),'neck'),('abd',(0,0.5,0.5),(0,1.25,0.45),'body'),('abd2',(0,1.25,0.45),(0,1.8,0.4),'abd')]
    LEGS=[('f',-0.4,1.0),('m1',-0.05,1.1),('m2',0.3,1.1),('b',0.7,1.0)]
    for s,sg in ((1,'L'),(-1,'R')):
        for nm,y,ext in LEGS:
            bones+=[('hip%s.%s'%(nm,sg),(s*0.22,y,0.55),(s*0.65,y,0.95),'body'),('knee%s.%s'%(nm,sg),(s*0.65,y,0.95),(s*ext,y,0.0),'hip%s.%s'%(nm,sg))]
        bones+=[('arm.'+sg,(s*0.2,-0.55,0.55),(s*0.38,-1.05,0.38),'neck'),('claw.'+sg,(s*0.38,-1.05,0.38),(s*0.44,-1.4,0.05),'arm.'+sg)]
    arm=H.armature('crawler_rig',C,bones); b=H.B('crawler',C)
    # cephalothorax with overlapping chitin plates
    jit(b.add('sph',(0.58,1.05,0.48),(0,0.05,0.53),chit,bone='body',seg=12,smooth=True),0.02)
    for i in range(4): b.add('box',(0.5-i*0.06,0.26,0.06),(0,-0.3+i*0.22,0.76-i*0.01),plate,rot=(-8+i*4,0,0),bone='body')
    for s in (1,-1):
        for i in range(3): b.add('box',(0.16,0.22,0.05),(s*0.27,-0.25+i*0.25,0.66),plate,rot=(0,s*35,0),bone='body')
    # abdomen: ringed segments with bristles
    jit(b.add('sph',(0.64,0.85,0.54),(0,0.9,0.47),chit,bone='abd',seg=12,smooth=True),0.02)
    for i in range(3): b.add('cyl',(0.6-i*0.05,0.6-i*0.05,0.05),(0,0.72+i*0.18,0.47),plate,rot=(90,0,0),bone='abd',seg=12)
    jit(b.add('sph',(0.5,0.72,0.42),(0,1.5,0.42),chit,bone='abd2',seg=10,smooth=True),0.02)
    for i in range(2): b.add('cyl',(0.44-i*0.06,0.44-i*0.06,0.05),(0,1.4+i*0.2,0.42),plate,rot=(90,0,0),bone='abd2',seg=10)
    b.add('cone',(0.08,0.08,0.24),(0,1.9,0.38),chit,rot=(-90,0,0),bone='abd2',seg=5)                          # spinneret
    for i in range(8): b.add('cone',(0.05,0.05,0.16),(random.uniform(-0.2,0.2),0.3+i*0.2,0.72+(0.03 if i<3 else -0.02*i)),chit,rot=(random.uniform(-20,20),random.uniform(-20,20),0),bone='body' if i<2 else ('abd' if i<5 else 'abd2'),seg=4)
    for i in range(24):                                                                                         # bristles
        y=random.uniform(0.3,1.8); bn='body' if y<0.5 else ('abd' if y<1.3 else 'abd2')
        b.add('cone',(0.012,0.012,random.uniform(0.08,0.16)),(random.uniform(-0.3,0.3),y,random.uniform(0.6,0.8)),hairm,rot=(random.uniform(-40,40),random.uniform(-40,40),0),bone=bn,seg=3)
    # neck + human-ish head
    b.add('tcone',(0.4,0.3,0.45),(0,-0.65,0.58),pale,rot=(90,0,0),bone='neck',seg=8,smooth=True)
    for i in range(4): b.add('cyl',(0.19-i*0.01,0.19-i*0.01,0.03),(0,-0.5-i*0.1,0.6),gum,rot=(90,0,0),bone='neck',seg=8)   # rings of raw flesh
    jit(b.add('sph',(0.44,0.5,0.38),(0,-1.02,0.58),pale,bone='head',seg=12,smooth=True),0.012)
    b.add('box',(0.36,0.1,0.08),(0,-1.2,0.74),pale,bone='head')                                                  # brow
    for (x,y,z,r) in [(-0.12,-1.22,0.65,0.08),(0.12,-1.22,0.65,0.08),(-0.19,-1.14,0.72,0.06),(0.19,-1.14,0.72,0.06),(0,-1.25,0.72,0.05),(-0.06,-1.2,0.78,0.045),(0.06,-1.2,0.78,0.045),(0,-1.18,0.5,0.04),(-0.15,-1.18,0.55,0.04),(0.15,-1.18,0.55,0.035)]:
        b.add('sph',(r,r,r),(x,y,z),eye,bone='head',seg=7,smooth=True)
        b.add('sph',(r*1.25,r*0.7,r*1.25),(x,y+0.02,z+r*0.55),lid,bone='head',seg=6,smooth=True)               # heavy eyelids
    b.add('box',(0.32,0.06,0.03),(0,-1.24,0.47),gum,bone='head')
    teeth_row(b,-0.14,0.14,-1.27,0.5,'head',tooth,n=8,h=0.05,up=True,jitter=0.01)
    teeth_row(b,-0.12,0.12,-1.27,0.44,'head',tooth,n=7,h=0.05,up=False,jitter=0.01)
    b.mirror('cone',(0.05,0.05,0.22),(0.19,-1.26,0.46),chit,rot=(-60,0,-25),bone='head',seg=4)                # mandibles
    for s,sg in ((1,'L'),(-1,'R')):
        for nm,y,ext in LEGS:
            b.add('sph',(0.13,0.13,0.13),(s*0.24,y,0.56),plate,bone='hip%s.%s'%(nm,sg),seg=6,smooth=True)       # coxa
            jit(b.add('tcone',(0.11,0.08,0.6),(s*0.43,y,0.75),chit,rot=(0,s*-48,0),bone='hip%s.%s'%(nm,sg),seg=7),0.008)
            b.add('sph',(0.12,0.12,0.12),(s*0.65,y,0.95),plate,bone='knee%s.%s'%(nm,sg),seg=6,smooth=True)
            b.add('tcone',(0.09,0.03,1.02),(s*(0.65+ext)/2,y,0.47),chit,rot=(0,s*-24,0),bone='knee%s.%s'%(nm,sg),seg=6)
            b.add('cone',(0.03,0.03,0.12),(s*ext,y,0.03),plate,rot=(0,s*-24,0),bone='knee%s.%s'%(nm,sg),seg=4)  # tarsal claw
            for k in range(4): b.add('cone',(0.012,0.012,0.09),(s*(0.65+ext)/2+random.uniform(-0.05,0.05),y+random.uniform(-0.03,0.03),0.25+k*0.18),hairm,rot=(0,s*-24,random.uniform(60,120)),bone='knee%s.%s'%(nm,sg),seg=3)
        b.add('cyl',(0.08,0.08,0.55),(s*0.29,-0.8,0.46),pale,rot=(-70,0,s*-20),bone='arm.'+sg,seg=7)
        b.add('tcone',(0.08,0.02,0.45),(s*0.41,-1.22,0.2),pale,rot=(-45,0,s*-10),bone='claw.'+sg,seg=6)
        fingers(b,s*0.44,-1.38,0.12,'claw.'+sg,pale,n=4,length=0.18,s=s,spread=0.03,thick=0.014,curl=30)
    b.build(arm)
    def cidle(a,j=0,tap=0):
        d={'body':{'loc':(0,0,0.02*a)},'head':{'rot':(0,0,9*a+25*j)},'neck':{'rot':(6*a,0,0)},'abd':{'rot':(4*a,0,0),'loc':(0,0.01*a,0)},'abd2':{'rot':(6*a,0,0)},'arm.L':{'rot':(7*a,0,0)},'arm.R':{'rot':(-7*a,0,0)},'hipf.L':{'rot':(0,0,-14*tap)},'kneef.L':{'rot':(0,10*tap,0)}}
        return d
    H.anim(arm,'idle',[(1,cidle(0)),(13,cidle(1)),(20,cidle(1,1)),(23,cidle(1,-1)),(25,cidle(0)),(31,cidle(0,0,1)),(34,cidle(0)),(37,cidle(-1)),(49,cidle(0))])
    def crawl(p):
        d={'body':{'loc':(0,0,0.03*abs(p)),'rot':(0,0,2*p)},'head':{'rot':(0,0,7*p)},'abd':{'rot':(0,0,5*p)},'abd2':{'rot':(0,0,-8*p)}}
        for s,sg in ((1,'L'),(-1,'R')):
            for i,(nm,y,ext) in enumerate(LEGS):
                ph=p if (i%2==0)==(sg=='L') else -p
                d['hip%s.%s'%(nm,sg)]={'rot':(0,0,36*ph),'loc':(0,0,0)}; d['knee%s.%s'%(nm,sg)]={'rot':(0,30*max(0,ph)*s*-1,0)}
            d['arm.'+sg]={'rot':(22*(p if sg=='L' else -p),0,0)}
        return d
    H.anim(arm,'crawl',[(1,crawl(1)),(6,crawl(0)),(11,crawl(-1)),(16,crawl(0)),(21,crawl(1))])
    def pounce(t,c=0):
        d={'body':{'rot':(-25*t+10*c,0,0),'loc':(0,-0.3*t,0.35*t-0.12*c)},'neck':{'rot':(-22*t+8*c,0,0)},'head':{'rot':(-15*t,0,0)},'arm.L':{'rot':(-95*t,0,-22*t)},'arm.R':{'rot':(-95*t,0,22*t)},'claw.L':{'rot':(-30*t,0,0)},'claw.R':{'rot':(-30*t,0,0)},'abd':{'rot':(20*t-10*c,0,0)}}
        for s,sg in ((1,'L'),(-1,'R')):
            for nm,y,ext in LEGS: d['hip%s.%s'%(nm,sg)]={'rot':(0,0,-32*t+18*c)}; d['knee%s.%s'%(nm,sg)]={'rot':(0,s*-20*c,0)}
        return d
    H.anim(arm,'pounce',[(1,pounce(0)),(4,pounce(0,1)),(8,pounce(1)),(14,pounce(1)),(21,pounce(0))],loop=False)
    finish(C); print(H.export(C,'crawler.glb'))
    print(H.sheet(C,'crawler3.png',['idle','crawl','pounce'],[1,6,8]))
H.finish_all()
