# DEAD AIR creatures v4: mimic, swarm, burrower, twin  (run inside dead_air_assets.blend via the MCP socket)
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(44)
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
tooth=M('v4_teeth',(0.85,0.8,0.7),rough=0.5)
def finish(cname):
    # bevel + cavity dirt like the rest of the set
    for ob in bpy.data.collections[cname].all_objects:
        if ob.type!='MESH': continue
        if not any(m.type=='BEVEL' for m in ob.modifiers):
            m=ob.modifiers.new('Bevel','BEVEL'); m.width=0.012; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=_m.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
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

WHICH=globals().get('WHICH','mimic swarm burrower twin').split()

# ================= MIMIC (strongbox with a jaw and crab legs) =================
if 'mimic' in WHICH:
    C='CR_mimic'; H.clear_coll(C)
    wood=M('mi_wood',(0.32,0.2,0.1),rough=0.75); brass=M('mi_brass',(0.75,0.6,0.25),rough=0.35,metal=0.8); flesh=M('mi_flesh',(0.45,0.08,0.08),rough=0.4)
    chit=M('mi_chitin',(0.12,0.09,0.07),rough=0.5,metal=0.2); eye=M('mi_eye',(0.9,0.75,0.2),emit=(0.9,0.6,0.1),estr=1.5,rough=0.3)
    bones=[('root',(0,0,0),(0,0,0.1),None),('body',(0,0,0.1),(0,0,0.5),'root'),('lid',(0,0.29,0.5),(0,-0.29,0.5),'body')]
    for s,sg in ((1,'L'),(-1,'R')):
        for i,yy in enumerate((0.18,0.0,-0.18)):
            bones+=[('leg.'+sg+str(i),(s*0.3,yy,0.18),(s*0.62,yy,0.18),'body'),('shin.'+sg+str(i),(s*0.62,yy,0.18),(s*0.7,yy,0.0),'leg.'+sg+str(i))]
    arm=H.armature('mimic_rig',C,bones); b=H.B('mimic',C)
    b.add('box',(0.72,0.58,0.36),(0,0,0.3),wood,bone='body')
    for yy in (-0.2,0.2): b.add('box',(0.74,0.06,0.38),(0,yy,0.3),brass,bone='body')
    b.add('box',(0.1,0.08,0.14),(0,-0.3,0.3),brass,bone='body')                      # lock plate
    b.add('box',(0.74,0.62,0.13),(0,0,0.545),wood,bone='lid'); b.add('box',(0.76,0.08,0.15),(0,0.0,0.545),brass,bone='lid')
    for yy in (-0.22,0.22): b.add('box',(0.76,0.05,0.15),(0,yy,0.545),brass,bone='lid')
    b.add('sph',(0.5,0.4,0.16),(0,0,0.48),flesh,bone='body',seg=10,smooth=True)         # gums
    b.add('sph',(0.3,0.26,0.1),(0,-0.05,0.5),M('mi_tongue',(0.55,0.12,0.15),rough=0.35),bone='body',seg=8,smooth=True)
    teeth_row(b,-0.3,0.3,-0.26,0.5,'body',tooth,n=9,h=0.09,up=False)
    teeth_row(b,-0.3,0.3,-0.27,0.49,'lid',tooth,n=9,h=0.09,up=True)
    for s in (1,-1): teeth_row(b,s*0.33,s*0.33,0.0,0.5,'body',tooth,n=1,h=0.08,up=False)
    for i,ex in enumerate((-0.2,0,0.2)): b.add('sph',(0.07,0.05,0.07),(ex,-0.31,0.42),eye,bone='body',seg=8)
    for s,sg in ((1,'L'),(-1,'R')):
        for i,yy in enumerate((0.18,0.0,-0.18)):
            b.add('cyl',(0.055,0.055,0.34),(s*0.46,yy,0.18),chit,rot=(0,s*90,0),bone='leg.'+sg+str(i),seg=6)
            b.add('sph',(0.08,0.08,0.08),(s*0.62,yy,0.18),chit,bone='leg.'+sg+str(i),seg=6)
            b.add('cone',(0.06,0.06,0.26),(s*0.66,yy,0.06),chit,rot=(180,s*25,0),bone='shin.'+sg+str(i),seg=5)
    b.build(arm)
    def mpose(lid,legs,phase=0,fold=1.0):
        d={'lid':{'rot':(-lid,0,0)},'body':{'loc':(0,0.02*_m.sin(phase)+0.1*(1-fold),0)}}
        for s,sg in ((1,'L'),(-1,'R')):
            for i in range(3):
                sw=legs*(1 if (i+(0 if s>0 else 1))%2==0 else -1)
                d['leg.'+sg+str(i)]={'rot':(38*fold-14*(1-fold)+abs(sw)*10,0,sw*22*(1-fold))}; d['shin.'+sg+str(i)]={'rot':(-15*fold,0,0)}
        return d
    H.anim(arm,'idle',[(1,mpose(0,0,0)),(25,mpose(1.5,0,_m.pi/2)),(49,mpose(0,0,_m.pi)),(73,mpose(-1,0,1.5*_m.pi)),(97,mpose(0,0,0))])
    H.anim(arm,'reveal',[(1,mpose(0,0,0,1)),(5,mpose(-115,0,0,0.6)),(9,mpose(-100,1,0,0)),(13,mpose(-110,0,0,0))],loop=False)
    H.anim(arm,'run',[(1,mpose(-105,1,0,0)),(5,mpose(-100,0,0,0)),(9,mpose(-105,-1,0,0)),(13,mpose(-100,0,0,0)),(17,mpose(-105,1,0,0))])
    H.anim(arm,'bite',[(1,mpose(-110,0,0,0)),(3,mpose(-8,0,0,0)),(7,mpose(-8,0,0,0)),(12,mpose(-110,0,0,0))],loop=False)
    finish(C); print(H.export(C,'mimic.glb'))

# ================= SWARM (cloud of gnats around a sick green core) =================
if 'swarm' in WHICH:
    C='CR_swarm'; H.clear_coll(C)
    gnat=M('sw_gnat',(0.04,0.05,0.03),rough=0.9); big=M('sw_big',(0.12,0.16,0.06),rough=0.7); core=M('sw_core',(0.2,0.5,0.15),emit=(0.35,1.0,0.3),estr=1.6,rough=0.6,alpha=0.85)
    bones=[('root',(0,0,1.0),(0,0,1.2),None),('a',(0.25,0,1.2),(0.25,0,1.4),'root'),('b',(-0.2,0.2,1.1),(-0.2,0.2,1.3),'root'),('c',(0,-0.25,1.3),(0,-0.25,1.5),'root')]
    arm=H.armature('swarm_rig',C,bones); b=H.B('swarm',C)
    b.add('sph',(0.34,0.34,0.3),(0,0,1.22),core,bone='root',seg=10,smooth=True)
    centers={'a':(0.25,0,1.28),'b':(-0.2,0.2,1.18),'c':(0,-0.25,1.38)}
    for bn,cen in centers.items():
        for i in range(34):
            r=random.uniform(0.05,0.55); th=random.uniform(0,2*_m.pi); ph=random.uniform(-1.2,1.2)
            p=(cen[0]+r*_m.cos(th)*_m.cos(ph),cen[1]+r*_m.sin(th)*_m.cos(ph),cen[2]+r*_m.sin(ph)*0.8)
            sz=random.uniform(0.03,0.07)
            b.add('box',(sz,sz*0.5,sz*0.35),p,gnat,rot=(random.uniform(0,360),random.uniform(0,360),random.uniform(0,360)),bone=bn)
        for i in range(5):
            r=random.uniform(0.15,0.5); th=random.uniform(0,2*_m.pi)
            b.add('ico',(0.12,0.08,0.06),(cen[0]+r*_m.cos(th),cen[1]+r*_m.sin(th),cen[2]+random.uniform(-0.3,0.3)),big,rot=(random.uniform(0,360),0,random.uniform(0,360)),bone=bn)
    b.build(arm)
    def spose(t,amp=0.12):
        return {'a':{'loc':(amp*_m.sin(t),amp*_m.cos(t*1.3),amp*0.6*_m.sin(t*2.1))},'b':{'loc':(amp*_m.cos(t*0.9),amp*_m.sin(t*1.7),amp*0.6*_m.cos(t*1.4))},'c':{'loc':(amp*_m.sin(t*1.1+1),amp*_m.cos(t*0.8),amp*0.6*_m.sin(t*1.9+2))},'root':{'loc':(0,0.05*_m.sin(t),0)}}
    H.anim(arm,'idle',[(1+i*8,spose(i*0.9)) for i in range(9)]+[(73,spose(0))])
    H.anim(arm,'attack',[(1+i*4,spose(i*1.7,0.22)) for i in range(9)]+[(37,spose(0,0.22))])
    finish(C); print(H.export(C,'swarm.glb'))

# ================= BURROWER (maw and arms that erupt from the floor) =================
if 'burrower' in WHICH:
    C='CR_burrower'; H.clear_coll(C)
    dirt=M('bu_dirt',(0.16,0.14,0.12),rough=1.0); skin=M('bu_skin',(0.5,0.47,0.42),rough=0.7); maw=M('bu_maw',(0.35,0.06,0.07),rough=0.45); nail=M('bu_nail',(0.25,0.2,0.15),rough=0.5)
    AZ=-1.2
    bones=[('root',(0,0,-0.8),(0,0,-0.6),None),('head',(0,0,-0.9),(0,0,-0.2),'root')]
    for s,sg in ((1,'L'),(-1,'R')):
        bones+=[('upperarm.'+sg,(s*0.28,0.1,-1.1+AZ),(s*0.5,0.05,-0.3+AZ),'root'),('forearm.'+sg,(s*0.5,0.05,-0.3+AZ),(s*0.55,0,0.45+AZ),'upperarm.'+sg),('hand.'+sg,(s*0.55,0,0.45+AZ),(s*0.55,0,0.75+AZ),'forearm.'+sg)]
    arm=H.armature('burrower_rig',C,bones); b=H.B('burrower',C)
    # cracked mound (always visible)
    jit(b.add('sph',(1.5,1.4,0.26),(0,0,-0.02),dirt,bone='root',seg=12,smooth=True),0.03)
    for i in range(14):
        a=random.uniform(0,2*_m.pi); r=random.uniform(0.2,0.6)
        b.add('box',(random.uniform(0.15,0.4),random.uniform(0.04,0.08),0.05),(_m.cos(a)*r,_m.sin(a)*r,0.09),M('bu_crack',(0.05,0.04,0.04),rough=1.0),rot=(0,0,random.uniform(0,180)),bone='root')
    # maw (rises through the mound)
    jit(b.add('tcone',(0.95,0.7,0.7),(0,0,-0.55),skin,bone='head',seg=12,smooth=True),0.02)
    b.add('sph',(0.62,0.5,0.2),(0,0,-0.22),maw,bone='head',seg=10,smooth=True)
    for i in range(12):
        a=i/12*2*_m.pi
        b.add('cone',(0.07,0.07,0.16),(_m.cos(a)*0.3,_m.sin(a)*0.24,-0.18),tooth,rot=(180+_m.cos(a)*25,_m.sin(a)*25,0),bone='head',seg=4)
    for s,sg in ((1,'L'),(-1,'R')):
        b.add('cyl',(0.15,0.15,0.85),(s*0.39,0.07,-0.7+AZ),skin,rot=(0,s*-15,0),bone='upperarm.'+sg,seg=8)
        b.add('sph',(0.2,0.2,0.2),(s*0.5,0.05,-0.3+AZ),skin,bone='upperarm.'+sg,seg=8)
        b.add('cyl',(0.12,0.12,0.78),(s*0.52,0.02,0.08+AZ),skin,rot=(0,s*-4,0),bone='forearm.'+sg,seg=8)
        b.add('box',(0.14,0.2,0.24),(s*0.55,0,0.56+AZ),skin,bone='hand.'+sg)
        fingers(b,s*0.55,0.08,0.95+AZ,'hand.'+sg,nail,n=5,length=0.3,s=s,spread=0.045,thick=0.024,curl=-25)
        b.add('box',(0.03,0.03,0.2),(s*0.62,-0.1,0.78+AZ),nail,rot=(35,0,0),bone='hand.'+sg)   # thumb
    b.build(arm)
    def bpose(t,clench=0,sweep=0):
        d={'head':{'loc':(0,0.55*t,0)}}
        for s,sg in ((1,'L'),(-1,'R')):
            d['upperarm.'+sg]={'loc':(0,-AZ*t*1.04,0),'rot':(0,s*(-10+sweep*40),0)}
            d['forearm.'+sg]={'rot':(clench*20,s*sweep*-25,0)}
            d['hand.'+sg]={'rot':(clench*45,0,s*clench*-20)}
        return d
    H.anim(arm,'idle',[(1,bpose(0)),(37,bpose(0)),(73,bpose(0))])
    H.anim(arm,'surface',[(1,bpose(0)),(6,bpose(1.1)),(10,bpose(1.0,0,0.2)),(14,bpose(1.0,0,0))],loop=False)
    H.anim(arm,'grab',[(1,bpose(1,0,0)),(5,bpose(1,1,1)),(9,bpose(1,1,0.9)),(13,bpose(1,0.7,1)),(17,bpose(1,1,0.9)),(21,bpose(1,1,1))])
    H.anim(arm,'sink',[(1,bpose(1,0.5,0.5)),(13,bpose(0,0,0)),(17,bpose(0))],loop=False)
    finish(C); print(H.export(C,'burrower.glb'))

# ================= TWIN (wrong copy of a teammate) =================
if 'twin' in WHICH:
    C='CR_twin'; H.clear_coll(C)
    suit=M('tw_suit',(0.14,0.18,0.28),rough=0.85); strip=M('tw_strip',(0.85,0.85,0.7),emit=(0.5,0.5,0.35),estr=0.6,rough=0.5); skin=M('tw_skin',(0.86,0.78,0.72),rough=0.55)
    boot=M('tw_boot',(0.06,0.05,0.05),rough=0.9); tag=M('tw_tag',(0.95,0.95,0.95),rough=0.6); seam=M('tw_seam',(0.25,0.08,0.1),rough=0.6)
    bones=[('root',(0,0,0),(0,0,0.2),None),('hips',(0,0,0.95),(0,0,1.1),'root'),('spine',(0,0,1.1),(0,0,1.42),'hips'),('chest',(0,0,1.42),(0,0,1.68),'spine'),('neck',(0,0,1.68),(0,0,1.8),'chest'),('head',(0,0,1.8),(0,0,2.12),'neck')]
    for s,sg in ((1,'L'),(-1,'R')):
        bones+=[('upperarm.'+sg,(s*0.25,0,1.62),(s*0.3,0,1.08),'chest'),('forearm.'+sg,(s*0.3,0,1.08),(s*0.34,0,0.52),'upperarm.'+sg),('hand.'+sg,(s*0.34,0,0.52),(s*0.35,0,0.3),'forearm.'+sg),('thigh.'+sg,(s*0.12,0,0.95),(s*0.12,0,0.48),'hips'),('shin.'+sg,(s*0.12,0,0.48),(s*0.12,0,0.04),'thigh.'+sg)]
    arm=H.armature('twin_rig',C,bones); b=H.B('twin',C)
    b.add('box',(0.36,0.24,0.26),(0,0,1.03),suit,bone='hips')
    b.add('tcone',(0.36,0.42,0.36),(0,0,1.27),suit,weights=(('hips','spine'),(1.1,1.42)),seg=10,smooth=True)
    b.add('box',(0.44,0.26,0.3),(0,0,1.56),suit,bone='chest')
    b.add('box',(0.46,0.02,0.05),(0,-0.13,1.5),strip,bone='chest'); b.add('box',(0.46,0.02,0.05),(0,0.13,1.5),strip,bone='chest')
    b.add('box',(0.12,0.015,0.06),(0.1,-0.14,1.62),tag,bone='chest')                       # name tag, blank
    b.add('cyl',(0.09,0.09,0.16),(0,0,1.74),skin,bone='neck',seg=7)
    jit(b.add('sph',(0.26,0.28,0.32),(0,0,1.96),skin,bone='head',seg=12,smooth=True),0.004)   # slightly too big, featureless
    b.add('box',(0.1,0.02,0.01),(0,-0.14,1.88),seam,bone='head')                            # a seam where a mouth would go
    b.add('sph',(0.28,0.3,0.18),(0,0.02,2.06),M('tw_hair',(0.1,0.08,0.06),rough=1.0),bone='head',seg=10,smooth=True)
    for s,sg in ((1,'L'),(-1,'R')):
        b.add('cyl',(0.1,0.1,0.54),(s*0.27,0,1.35),suit,bone='upperarm.'+sg,seg=7); b.add('box',(0.11,0.11,0.04),(s*0.27,0,1.18),strip,bone='upperarm.'+sg)
        b.add('cyl',(0.085,0.085,0.56),(s*0.32,0,0.8),suit,bone='forearm.'+sg,seg=7)
        b.add('box',(0.08,0.1,0.18),(s*0.345,0,0.44),skin,bone='hand.'+sg)
        fingers(b,s*0.345,0.0,0.35,'hand.'+sg,skin,n=4,length=0.2,s=s,spread=0.024,thick=0.014,curl=4)
        b.add('cyl',(0.15,0.15,0.47),(s*0.12,0,0.71),suit,bone='thigh.'+sg,seg=8)
        b.add('cyl',(0.12,0.12,0.42),(s*0.12,0,0.27),suit,bone='shin.'+sg,seg=8)
        b.add('box',(0.13,0.26,0.09),(s*0.12,-0.04,0.05),boot,bone='shin.'+sg)
    b.build(arm)
    idle=lambda a:{'chest':{'rot':(2*a,0,0)},'head':{'rot':(0,0,7*a)},'spine':{'rot':(0,0,3*a)},'upperarm.L':{'rot':(0,0,-3*a)},'upperarm.R':{'rot':(0,0,3*a)}}
    H.anim(arm,'idle',[(1,idle(0)),(37,idle(1)),(73,idle(0)),(109,idle(-1)),(145,idle(0))])
    walk=lambda t:{'thigh.L':{'rot':(-28*t,0,0)},'thigh.R':{'rot':(28*t,0,0)},'shin.L':{'rot':(max(0,20*t),0,0)},'shin.R':{'rot':(max(0,-20*t),0,0)},'upperarm.L':{'rot':(6*t,0,0)},'upperarm.R':{'rot':(-6*t,0,0)},'head':{'rot':(0,0,4*t)},'hips':{'loc':(0,0.02*abs(t),0)}}
    H.anim(arm,'walk',[(1,walk(1)),(9,walk(0)),(17,walk(-1)),(25,walk(0)),(33,walk(1))])
    def wave(t):
        d=idle(0); d['upperarm.R']={'rot':(-165*t,0,20*t)}; d['forearm.R']={'rot':(0,0,-30*_m.sin(t*_m.pi*3))}; d['head']={'rot':(0,0,-12*t)}; return d
    H.anim(arm,'wave',[(1,wave(0)),(7,wave(0.5)),(13,wave(0.75)),(19,wave(1)),(25,wave(0.8)),(31,wave(0.3)),(37,wave(0))],loop=False)
    run=lambda t:{'thigh.L':{'rot':(-60*t,0,0)},'thigh.R':{'rot':(60*t,0,0)},'shin.L':{'rot':(max(0,50*t),0,0)},'shin.R':{'rot':(max(0,-50*t),0,0)},'upperarm.L':{'rot':(-95,0,-10)},'upperarm.R':{'rot':(-95,0,10)},'forearm.L':{'rot':(-20,0,0)},'forearm.R':{'rot':(-20,0,0)},'chest':{'rot':(22,0,0)},'head':{'rot':(-30,0,10*t)},'hips':{'loc':(0,0.05*abs(t),0)}}
    H.anim(arm,'run',[(1,run(1)),(4,run(0)),(7,run(-1)),(10,run(0)),(13,run(1))])
    finish(C); print(H.export(C,'twin.glb'))
H.finish_all()
