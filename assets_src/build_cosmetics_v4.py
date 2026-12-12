# DEAD AIR cosmetics v4 — adds detailed wearables to the existing PLAYER rig (run after build_player_v3 in dead_air_assets.blend), re-exports player.glb
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(21)
M=H.mat
C='PLAYER'
arm=bpy.data.objects['player_rig']
def part(name):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    return H.B(name,C)
def finish(names):
    for n in names:
        ob=bpy.data.objects.get(n)
        if not ob or ob.type!='MESH': continue
        if not any(m.type=='BEVEL' for m in ob.modifiers):
            m=ob.modifiers.new('Bevel','BEVEL'); m.width=0.008; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=_m.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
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
black=M('c4_black',(0.03,0.03,0.035),rough=0.6); white=M('c4_white',(0.92,0.92,0.9),rough=0.6); gold=M('c4_gold',(0.9,0.7,0.25),metal=0.9,rough=0.25); silver=M('c4_silver',(0.75,0.77,0.8),metal=0.9,rough=0.3)
red=M('c4_red',(0.75,0.1,0.1),rough=0.6); pink=M('c4_pink',(0.95,0.55,0.7),rough=0.7); brown=M('c4_brown',(0.35,0.22,0.12),rough=0.9); hairm=M('player_hair_v4',(0.2,0.13,0.08),rough=0.95)
skin=M('c4_skin',(0.87,0.7,0.58),rough=0.6); glass=M('c4_glass',(0.6,0.8,1.0),rough=0.05,alpha=0.35); flame=M('c4_flame',(1.0,0.6,0.2),emit=(1.0,0.5,0.1),estr=3.0); halo=M('c4_halo',(1.0,0.95,0.6),emit=(1.0,0.9,0.4),estr=2.5)
gem=M('c4_gem',(0.9,0.2,0.3),emit=(0.6,0.1,0.15),estr=0.8,rough=0.2); navy=M('c4_navy',(0.1,0.12,0.25),rough=0.85); green=M('c4_green',(0.15,0.45,0.2),rough=0.8); purple=M('c4_purple',(0.4,0.15,0.55),rough=0.8)
teal=M('c4_teal',(0.15,0.5,0.5),rough=0.7); olive=M('c4_olive',(0.35,0.36,0.2),rough=0.9); lens=M('c4_lens',(0.2,0.3,0.25),rough=0.1,metal=0.3); rope=M('c4_rope',(0.6,0.5,0.35),rough=1.0)
made=[]
HZ=1.76   # head sphere centre (radius 0.3)

# ================= HAIR =================
p=part('Hair_Afro'); p.add('sph',(0.62,0.62,0.56),(0,0.02,HZ+0.14),hairm,bone='head',seg=14,smooth=True)
for i in range(18):
    a=random.uniform(0,2*_m.pi); e=random.uniform(-0.2,1.1); r=0.3
    p.add('sph',(0.12,0.12,0.12),(_m.cos(a)*_m.cos(e)*r,0.02+_m.sin(a)*_m.cos(e)*r,HZ+0.14+_m.sin(e)*0.26),hairm,bone='head',seg=8,smooth=True)
p.build(arm); made.append('Hair_Afro')
p=part('Hair_Bun'); p.add('sph',(0.32,0.32,0.22),(0,0.01,HZ+0.1),hairm,bone='head',seg=12,smooth=True); p.add('sph',(0.16,0.16,0.14),(0,0.14,HZ+0.26),hairm,bone='head',seg=10,smooth=True); p.add('cyl',(0.17,0.17,0.03),(0,0.14,HZ+0.19),red,rot=(20,0,0),bone='head',seg=10); p.add('box',(0.3,0.01,0.06),(0,-0.14,HZ+0.08),hairm,bone='head'); p.build(arm); made.append('Hair_Bun')
p=part('Hair_Long'); p.add('sph',(0.34,0.34,0.26),(0,0.02,HZ+0.1),hairm,bone='head',seg=12,smooth=True); p.add('box',(0.3,0.1,0.55),(0,0.17,HZ-0.2),hairm,bone='head'); p.mirror('box',(0.08,0.2,0.5),(0.16,0.0,HZ-0.15),hairm,bone='head'); [p.add('box',(0.05,0.03,0.12),(-0.12+i*0.06,-0.15,HZ+0.12),hairm,rot=(0,0,random.uniform(-10,10)),bone='head') for i in range(5)]; p.build(arm); made.append('Hair_Long')
p=part('Hair_Braids'); p.add('sph',(0.32,0.32,0.22),(0,0.01,HZ+0.1),hairm,bone='head',seg=12,smooth=True)
for s in (1,-1):
    for i in range(6): p.add('sph',(0.07,0.07,0.08),(s*0.2,0.02+i*0.01,HZ-0.02-i*0.075),hairm,rot=(0,0,0),bone='head',seg=7,smooth=True)
    p.add('cyl',(0.05,0.05,0.03),(s*0.2,0.05,HZ-0.46),red,bone='head',seg=6)
p.build(arm); made.append('Hair_Braids')

# ================= FACES =================
p=part('Face_GasMask'); p.add('sph',(0.3,0.26,0.26),(0,-0.08,HZ-0.02),olive,bone='head',seg=12,smooth=True); p.mirror('cyl',(0.11,0.11,0.06),(0.07,-0.3,HZ+0.02),lens,rot=(90,0,0),bone='head',seg=10); p.mirror('cyl',(0.13,0.13,0.02),(0.07,-0.315,HZ+0.02),silver,rot=(90,0,0),bone='head',seg=10)
p.mirror('cyl',(0.09,0.09,0.09),(0.13,-0.24,HZ-0.14),olive,rot=(90,30,0),bone='head',seg=8); p.mirror('cyl',(0.07,0.07,0.02),(0.16,-0.28,HZ-0.16),black,rot=(90,30,0),bone='head',seg=8); [p.add('box',(0.02,0.02,0.36),(0.0,0.05+i*0.0,HZ+0.02),black,rot=(0,90,0),bone='head') for i in range(1)]; p.add('box',(0.36,0.02,0.02),(0,0.1,HZ+0.06),black,bone='head'); p.build(arm); made.append('Face_GasMask')
p=part('Face_Hockey'); p.add('sph',(0.3,0.16,0.34),(0,-0.2,HZ+0.02),white,bone='head',seg=12,smooth=True); [p.add('sph',(0.025,0.02,0.025),(x,-0.335,z),black,bone='head',seg=4) for (x,z) in [(-0.06,HZ+0.06),(0.06,HZ+0.06),(-0.1,HZ-0.04),(0,HZ-0.06),(0.1,HZ-0.04),(-0.06,HZ-0.13),(0.06,HZ-0.13),(0,HZ+0.14)]]; p.mirror('box',(0.05,0.02,0.02),(0.06,-0.34,HZ+0.06),black,bone='head'); p.add('box',(0.36,0.02,0.02),(0,0.08,HZ+0.04),black,bone='head'); p.build(arm); made.append('Face_Hockey')
p=part('Face_Shades'); p.mirror('box',(0.11,0.03,0.07),(0.075,-0.29,HZ+0.03),black,bone='head'); p.add('box',(0.04,0.02,0.02),(0,-0.29,HZ+0.04),black,bone='head'); p.mirror('box',(0.02,0.24,0.015),(0.15,-0.17,HZ+0.05),black,bone='head'); p.build(arm); made.append('Face_Shades')
p=part('Face_Monocle'); p.add('cyl',(0.09,0.09,0.02),(0.07,-0.3,HZ+0.03),gold,rot=(90,0,0),bone='head',seg=12); p.add('cyl',(0.075,0.075,0.01),(0.07,-0.3,HZ+0.03),glass,rot=(90,0,0),bone='head',seg=12); [p.add('sph',(0.012,0.012,0.012),(0.12+i*0.02,-0.27,HZ-0.05-i*0.05),gold,bone='head',seg=4) for i in range(6)]; p.add('box',(0.16,0.05,0.03),(0,-0.27,HZ-0.1),brown,bone='head'); p.build(arm); made.append('Face_Monocle')
p=part('Face_Clown'); p.add('sph',(0.09,0.09,0.09),(0,-0.31,HZ-0.02),red,bone='head',seg=10,smooth=True); p.mirror('sph',(0.07,0.02,0.07),(0.1,-0.29,HZ-0.06),red,bone='head',seg=8); p.mirror('sph',(0.05,0.02,0.07),(0.06,-0.3,HZ+0.06),white,bone='head',seg=8); p.add('box',(0.16,0.02,0.02),(0,-0.31,HZ-0.13),red,bone='head'); p.build(arm); made.append('Face_Clown')
p=part('Face_Eyepatch'); p.add('box',(0.09,0.02,0.07),(-0.06,-0.29,HZ+0.03),black,bone='head'); p.add('box',(0.02,0.6,0.015),(-0.01,0.0,HZ+0.1),black,rot=(0,0,-20),bone='head'); p.build(arm); made.append('Face_Eyepatch')
p=part('Face_Beard'); p.add('sph',(0.3,0.2,0.2),(0,-0.14,HZ-0.2),brown,bone='head',seg=10,smooth=True); [p.add('box',(0.05,0.05,0.14),(-0.1+i*0.05,-0.22,HZ-0.3),brown,rot=(random.uniform(-10,10),0,random.uniform(-10,10)),bone='head') for i in range(5)]; p.add('box',(0.2,0.04,0.04),(0,-0.29,HZ-0.06),brown,bone='head'); p.build(arm); made.append('Face_Beard')

# ================= HELMETS / HATS =================
p=part('Helmet_TopHat'); p.add('cyl',(0.44,0.44,0.03),(0,0,HZ+0.12),black,bone='head',seg=16); p.add('cyl',(0.28,0.3,0.4),(0,0,HZ+0.33),black,bone='head',seg=14); p.add('cyl',(0.31,0.31,0.05),(0,0,HZ+0.17),red,bone='head',seg=14); p.build(arm); made.append('Helmet_TopHat')
p=part('Helmet_Crown'); p.add('cyl',(0.36,0.36,0.1),(0,0,HZ+0.2),gold,bone='head',seg=16); p.add('cyl',(0.3,0.3,0.1),(0,0,HZ+0.2),red,bone='head',seg=16)
for i in range(8):
    a=i/8*2*_m.pi; p.add('cone',(0.08,0.08,0.16),(_m.sin(a)*0.17,_m.cos(a)*0.17,HZ+0.32),gold,bone='head',seg=4); p.add('sph',(0.035,0.035,0.035),(_m.sin(a)*0.185,_m.cos(a)*0.185,HZ+0.2),gem,bone='head',seg=5)
p.build(arm); made.append('Helmet_Crown')
p=part('Helmet_CatEars'); p.add('cyl',(0.34,0.34,0.03),(0,0,HZ+0.2),black,bone='head',seg=14); p.mirror('cone',(0.14,0.06,0.18),(0.13,0.0,HZ+0.33),black,bone='head',seg=4); p.mirror('cone',(0.08,0.03,0.12),(0.13,-0.02,HZ+0.32),pink,bone='head',seg=4); p.build(arm); made.append('Helmet_CatEars')
p=part('Helmet_Horns'); p.add('cyl',(0.34,0.34,0.03),(0,0,HZ+0.2),red,bone='head',seg=14); p.mirror('tcone',(0.1,0.06,0.16),(0.14,0.0,HZ+0.3),red,rot=(0,20,0),bone='head',seg=7); p.mirror('tcone',(0.06,0.01,0.16),(0.2,0.0,HZ+0.43),red,rot=(0,40,0),bone='head',seg=6); p.build(arm); made.append('Helmet_Horns')
p=part('Helmet_Halo'); [p.add('box',(0.07,0.04,0.02),(_m.sin(a/12*2*_m.pi)*0.2,_m.cos(a/12*2*_m.pi)*0.2,HZ+0.42),halo,rot=(0,0,-a*30),bone='head') for a in range(12)]; p.build(arm); made.append('Helmet_Halo')
p=part('Helmet_Party'); p.add('cone',(0.26,0.26,0.44),(0,0,HZ+0.42),purple,bone='head',seg=12); [p.add('cyl',(0.2-i*0.04,0.2-i*0.04,0.03),(0,0,HZ+0.28+i*0.08),(white if i%2==0 else teal),bone='head',seg=12) for i in range(4)]; p.add('sph',(0.08,0.08,0.08),(0,0,HZ+0.66),pink,bone='head',seg=8); p.add('box',(0.01,0.34,0.01),(0,0,HZ+0.08),white,rot=(0,90,0),bone='head'); p.build(arm); made.append('Helmet_Party')
p=part('Helmet_Astro'); p.add('sph',(0.62,0.62,0.62),(0,0,HZ+0.02),glass,bone='head',seg=16,smooth=True); p.add('cyl',(0.4,0.4,0.08),(0,0,HZ-0.28),white,bone='head',seg=16); p.add('cyl',(0.44,0.44,0.03),(0,0,HZ-0.23),silver,bone='head',seg=16); p.add('box',(0.1,0.05,0.06),(0.28,-0.1,HZ-0.26),red,bone='head'); p.build(arm); made.append('Helmet_Astro')
p=part('Helmet_Viking'); p.add('sph',(0.4,0.4,0.3),(0,0,HZ+0.1),silver,bone='head',seg=14,smooth=True); p.add('cyl',(0.42,0.42,0.04),(0,0,HZ+0.06),brown,bone='head',seg=16); p.add('box',(0.05,0.03,0.2),(0,-0.19,HZ-0.02),silver,bone='head'); p.mirror('tcone',(0.09,0.03,0.3),(0.2,0.0,HZ+0.3),white,rot=(0,-35,0),bone='head',seg=7); p.mirror('cyl',(0.1,0.1,0.06),(0.19,0.0,HZ+0.15),gold,rot=(0,-35,0),bone='head',seg=8); p.build(arm); made.append('Helmet_Viking')
p=part('Helmet_Chef'); p.add('cyl',(0.34,0.34,0.14),(0,0,HZ+0.18),white,bone='head',seg=14); p.add('sph',(0.46,0.46,0.34),(0,0,HZ+0.4),white,bone='head',seg=14,smooth=True); [p.add('sph',(0.16,0.16,0.14),(_m.sin(a)*0.2,_m.cos(a)*0.2,HZ+0.42),white,bone='head',seg=8,smooth=True) for a in [0,1.05,2.1,3.14,4.19,5.24]]; p.build(arm); made.append('Helmet_Chef')
p=part('Helmet_Bucket'); p.add('tcone',(0.42,0.5,0.22),(0,0,HZ+0.2),olive,bone='head',seg=14); p.add('cyl',(0.56,0.56,0.03),(0,0,HZ+0.08),olive,bone='head',seg=16); p.add('cyl',(0.44,0.44,0.03),(0,0,HZ+0.17),brown,bone='head',seg=14); p.build(arm); made.append('Helmet_Bucket')

# ================= PACKS =================
p=part('Pack_Jetpack'); p.mirror('cyl',(0.16,0.16,0.5),(0.11,0.24,1.32),silver,bone='chest',seg=12); p.mirror('sph',(0.16,0.16,0.1),(0.11,0.24,1.58),silver,bone='chest',seg=10); p.mirror('tcone',(0.1,0.16,0.12),(0.11,0.24,1.04),black,bone='chest',seg=10); p.mirror('cone',(0.12,0.12,0.22),(0.11,0.24,0.92),flame,rot=(180,0,0),bone='chest',seg=8); p.add('box',(0.36,0.06,0.2),(0,0.18,1.32),black,bone='chest'); p.add('box',(0.03,0.02,0.4),(0,0.34,1.3),red,bone='chest'); p.build(arm); made.append('Pack_Jetpack')
p=part('Pack_Coffin'); p.add('box',(0.36,0.14,0.8),(0,0.22,1.3),brown,bone='chest'); p.add('box',(0.42,0.16,0.3),(0,0.22,1.45),brown,bone='chest'); p.add('box',(0.04,0.02,0.3),(0,0.305,1.4),gold,bone='chest'); p.add('box',(0.16,0.02,0.04),(0,0.305,1.5),gold,bone='chest'); [p.add('box',(0.02,0.02,0.02),(x,0.3,z),silver,bone='chest') for (x,z) in [(-0.15,1.0),(0.15,1.0),(-0.18,1.55),(0.18,1.55)]]; p.build(arm); made.append('Pack_Coffin')
p=part('Pack_Teddy'); p.add('sph',(0.3,0.26,0.34),(0,0.26,1.22),brown,bone='chest',seg=12,smooth=True); p.add('sph',(0.24,0.22,0.22),(0,0.28,1.5),brown,bone='chest',seg=12,smooth=True); p.mirror('sph',(0.09,0.09,0.09),(0.1,0.3,1.61),brown,bone='chest',seg=8); p.mirror('sph',(0.05,0.05,0.05),(0.1,0.33,1.61),pink,bone='chest',seg=6); p.mirror('sph',(0.03,0.03,0.03),(0.05,0.39,1.52),black,bone='chest',seg=5); p.add('sph',(0.05,0.04,0.04),(0,0.39,1.46),black,bone='chest',seg=6); p.mirror('sph',(0.1,0.1,0.1),(0.16,0.26,1.35),brown,bone='chest',seg=8); p.mirror('sph',(0.1,0.1,0.1),(0.12,0.26,1.05),brown,bone='chest',seg=8); p.add('box',(0.02,0.02,0.4),(-0.18,0.1,1.3),rope,rot=(0,0,10),bone='chest'); p.build(arm); made.append('Pack_Teddy')
p=part('Pack_Rocket'); p.add('cyl',(0.22,0.22,0.6),(0,0.25,1.3),red,bone='chest',seg=12); p.add('cone',(0.22,0.22,0.24),(0,0.25,1.72),white,bone='chest',seg=12); p.add('cyl',(0.23,0.23,0.06),(0,0.25,1.15),white,bone='chest',seg=12); [p.add('box',(0.02,0.14,0.16),(_m.sin(a)*0.2,0.25+_m.cos(a)*0.2,1.06),white,rot=(0,0,-_m.degrees(a)),bone='chest') for a in (0,2.09,4.19)]; p.add('cone',(0.12,0.12,0.2),(0,0.25,0.9),flame,rot=(180,0,0),bone='chest',seg=8); p.add('box',(0.36,0.06,0.12),(0,0.16,1.32),black,bone='chest'); p.build(arm); made.append('Pack_Rocket')

# ================= ACCESSORIES =================
p=part('Acc_Cape'); p.add('box',(0.5,0.03,0.7),(0,0.19,1.12),red,weights=(('hips','chest'),(0.8,1.5))); p.add('box',(0.52,0.05,0.06),(0,0.16,1.5),gold,bone='chest'); p.mirror('box',(0.06,0.05,0.16),(0.2,-0.02,1.5),gold,bone='chest'); p.build(arm); made.append('Acc_Cape')
p=part('Acc_Wings'); p.mirror('box',(0.42,0.02,0.24),(0.32,0.18,1.42),black,rot=(0,0,25),bone='chest'); p.mirror('box',(0.24,0.02,0.16),(0.5,0.18,1.32),black,rot=(0,0,-15),bone='chest'); p.mirror('cyl',(0.03,0.03,0.4),(0.28,0.18,1.42),black,rot=(0,65,0),bone='chest',seg=5); p.build(arm); made.append('Acc_Wings')
p=part('Acc_Bowtie'); p.mirror('box',(0.1,0.03,0.07),(0.07,-0.15,1.5),red,rot=(0,0,10),bone='neck'); p.add('box',(0.04,0.035,0.04),(0,-0.155,1.5),red,bone='neck'); p.add('box',(0.14,0.06,0.03),(0,-0.05,1.5),white,bone='neck'); p.build(arm); made.append('Acc_Bowtie')
p=part('Acc_Medal'); p.add('box',(0.06,0.02,0.14),(-0.1,-0.155,1.4),red,bone='chest'); p.add('box',(0.02,0.02,0.14),(-0.1,-0.157,1.4),white,bone='chest'); p.add('cyl',(0.08,0.08,0.02),(-0.1,-0.16,1.3),gold,rot=(90,0,0),bone='chest',seg=10); p.add('cone',(0.05,0.05,0.02),(-0.1,-0.172,1.3),gem,rot=(90,0,0),bone='chest',seg=5); p.build(arm); made.append('Acc_Medal')
p=part('Acc_Chain'); [p.add('sph',(0.035,0.035,0.035),(_m.sin(_m.radians(a))*0.19,_m.cos(_m.radians(a))*0.16-0.02,1.44-abs(a)*0.0009),gold,bone='chest',seg=5) for a in range(-160,161,20)]; p.add('box',(0.1,0.03,0.1),(0,-0.19,1.28),gold,rot=(0,0,45),bone='chest'); p.add('box',(0.05,0.01,0.05),(0,-0.21,1.28),gem,rot=(0,0,45),bone='chest'); p.build(arm); made.append('Acc_Chain')
p=part('Acc_Tail'); p.add('tcone',(0.06,0.03,0.5),(0,0.35,0.85),red,rot=(-55,0,0),bone='hips',seg=6); p.add('cone',(0.1,0.1,0.14),(0,0.62,1.02),red,rot=(-40,0,0),bone='hips',seg=3); p.build(arm); made.append('Acc_Tail')

# ================= OUTFITS =================
p=part('Outfit_Tux'); p.add('box',(0.43,0.29,0.5),(0,0,1.28),black,weights=(('hips','chest'),(1.0,1.5))); p.add('box',(0.16,0.03,0.4),(0,-0.15,1.3),white,weights=(('hips','chest'),(1.0,1.5))); p.mirror('box',(0.08,0.02,0.3),(0.1,-0.16,1.35),black,rot=(0,0,-15),bone='chest'); [p.add('sph',(0.02,0.02,0.02),(0,-0.17,1.1+i*0.08),black,bone='spine',seg=4) for i in range(4)]; p.mirror('box',(0.12,0.29,0.25),(0.14,0.0,0.92),black,bone='hips'); p.build(arm); made.append('Outfit_Tux')
p=part('Outfit_Knight'); p.add('box',(0.46,0.32,0.46),(0,0,1.3),silver,weights=(('hips','chest'),(1.0,1.5))); p.add('box',(0.3,0.02,0.3),(0,-0.17,1.32),gold,bone='chest'); p.mirror('sph',(0.18,0.18,0.14),(0.25,0,1.5),silver,bone='chest',seg=10,smooth=True); p.mirror('box',(0.22,0.24,0.2),(0.14,0,0.96),silver,bone='hips'); p.add('box',(0.48,0.34,0.05),(0,0,1.02),brown,bone='hips'); p.build(arm); made.append('Outfit_Knight')
p=part('Outfit_Hoodie'); p.add('box',(0.44,0.3,0.5),(0,0,1.28),navy,weights=(('hips','chest'),(1.0,1.5))); p.add('box',(0.3,0.06,0.16),(0,-0.15,1.1),navy,bone='hips'); p.add('sph',(0.38,0.3,0.3),(0,0.16,1.62),navy,bone='chest',seg=10,smooth=True); p.mirror('box',(0.03,0.02,0.2),(0.06,-0.16,1.4),white,bone='chest'); p.build(arm); made.append('Outfit_Hoodie')

finish(made)
print('made',len(made),made)
print(H.export(C,'player.glb'))
H.finish_all()
