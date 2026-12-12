# DEAD AIR player v2 — detailed worker + cosmetics (same mesh names as v1)
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
from mathutils import Vector
H.show_all(); random.seed(3)
M=H.mat
def humanoid(hip=1.0,chest=1.35,neck=1.5,head=1.75,sh=0.22,hipw=0.11,armlen=(0.32,0.3),fwd=0.0,legs=True):
    b=[('root',(0,0,0),(0,0,0.25),None),('hips',(0,0,hip),(0,0,hip+0.12),'root'),('spine',(0,0,hip+0.12),(0,0,chest),'hips'),('chest',(0,0,chest),(0,fwd,neck),'spine'),('neck',(0,fwd,neck),(0,fwd,neck+0.08),'chest'),('head',(0,fwd,neck+0.08),(0,fwd,head+0.2),'neck')]
    for s,sg in ((1,'L'),(-1,'R')):
        b+=[('upperarm.'+sg,(s*sh,fwd,neck-0.05),(s*(sh+0.03),fwd,neck-0.05-armlen[0]),'chest'),('forearm.'+sg,(s*(sh+0.03),fwd,neck-0.05-armlen[0]),(s*(sh+0.05),fwd,neck-0.05-armlen[0]-armlen[1]),'upperarm.'+sg),('hand.'+sg,(s*(sh+0.05),fwd,neck-0.05-armlen[0]-armlen[1]),(s*(sh+0.06),fwd,neck-0.05-armlen[0]-armlen[1]-0.18),'forearm.'+sg)]
        if legs: b+=[('thigh.'+sg,(s*hipw,0,hip),(s*hipw,0,hip*0.52),'hips'),('shin.'+sg,(s*hipw,0,hip*0.52),(s*hipw,0,0.08),'thigh.'+sg),('foot.'+sg,(s*hipw,0,0.08),(s*hipw,-0.2,0.03),'shin.'+sg)]
    return b
C='PLAYER'; H.clear_coll(C)
outfit=M('player_outfit',(0.85,0.64,0.25),rough=0.85); skin=M('player_skin',(0.85,0.66,0.52),rough=0.6); boot=M('player_boot',(0.12,0.1,0.09),rough=0.8)
hairm=M('player_hair',(0.22,0.14,0.08),rough=0.9); eye=M('player_eye',(0.05,0.05,0.06)); white=M('cos_white',(0.9,0.9,0.88),rough=0.7); metal=M('player_metal',(0.35,0.36,0.38),rough=0.4,metal=0.7)
lens=M('player_lens',(1.0,0.95,0.7),emit=(1.0,0.9,0.6),estr=2.0); orange=M('cos_orange',(0.95,0.45,0.1)); yellow=M('cos_yellow',(0.95,0.8,0.15)); strap=M('player_strap',(0.16,0.15,0.14),rough=0.95)
glow=M('cos_glow',(0.4,1.0,0.5),emit=(0.3,1.0,0.4),estr=2.0); red=M('cos_red',(0.8,0.15,0.1)); green=M('cos_green',(0.2,0.5,0.25)); blue=M('cos_blue',(0.2,0.3,0.6)); grey=M('cos_grey',(0.5,0.5,0.5)); duck=M('cos_duck',(1.0,0.85,0.1)); khaki=M('cos_khaki',(0.55,0.5,0.35)); pink=M('cos_pink',(0.9,0.5,0.6)); led=M('l_led',(0.2,1,0.3),emit=(0.2,1,0.3),estr=3)
hb=humanoid(hip=0.95,chest=1.32,neck=1.52,head=1.7,sh=0.24,hipw=0.12,armlen=(0.3,0.28))
arm=H.armature('player_rig',C,hb)
b=H.B('Body',C)
# torso
b.add('box',(0.4,0.26,0.24),(0,0,1.0),outfit,bone='hips')
b.add('box',(0.44,0.3,0.06),(0,0,1.08),strap,bone='hips'); b.add('box',(0.08,0.03,0.07),(0,-0.16,1.08),metal,bone='hips')       # belt + buckle
b.mirror('box',(0.1,0.07,0.1),(0.16,-0.15,1.0),strap,bone='hips')                                                            # belt pouches
b.add('box',(0.42,0.27,0.34),(0,0,1.27),outfit,weights=(('hips','spine'),(1.1,1.32)))
b.add('box',(0.02,0.01,0.5),(0,-0.14,1.25),strap,weights=(('hips','chest'),(1.05,1.45)))                                  # zipper
b.add('box',(0.46,0.28,0.22),(0,0,1.44),outfit,bone='chest')
b.mirror('box',(0.05,0.3,0.03),(0.15,0,1.5),strap,rot=(0,0,0),bone='chest')                                                # shoulder straps
b.add('box',(0.1,0.01,0.06),(-0.14,-0.145,1.44),white,bone='chest')                                                        # name patch
b.add('box',(0.1,0.06,0.14),(0.14,-0.16,1.4),metal,bone='chest'); b.add('cyl',(0.01,0.01,0.2),(0.17,-0.16,1.55),metal,bone='chest',seg=4); b.add('sph',(0.02,0.02,0.02),(0.11,-0.19,1.45),led,bone='chest',seg=4)  # radio
b.add('box',(0.3,0.2,0.05),(0,-0.02,1.55),outfit,bone='chest')                                                             # collar
b.add('cyl',(0.1,0.1,0.1),(0,0,1.55),skin,bone='neck',seg=7)
# head + face
b.add('sph',(0.3,0.3,0.32),(0,0,1.76),skin,bone='head',seg=12,smooth=True)
b.mirror('sph',(0.07,0.05,0.07),(0.06,-0.13,1.79),white,bone='head',seg=7)
b.mirror('sph',(0.035,0.03,0.035),(0.06,-0.155,1.79),eye,bone='head',seg=6)
b.mirror('box',(0.07,0.02,0.015),(0.06,-0.15,1.85),hairm,rot=(0,0,8),bone='head')                                        # brows
b.add('box',(0.03,0.04,0.05),(0,-0.155,1.74),skin,bone='head')                                                             # nose
b.add('box',(0.08,0.015,0.012),(0,-0.15,1.68),M('player_mouth',(0.45,0.2,0.2)),bone='head')
b.mirror('box',(0.03,0.04,0.06),(0.15,0,1.76),skin,bone='head')                                                            # ears
for s,sg in ((1,'L'),(-1,'R')):
    b.add('cyl',(0.12,0.12,0.3),(s*0.27,0,1.32),outfit,bone='upperarm.'+sg,seg=7)
    b.add('cyl',(0.13,0.13,0.06),(s*0.27,0,1.45),outfit,bone='upperarm.'+sg,seg=7)                                       # shoulder seam
    b.add('cyl',(0.1,0.1,0.28),(s*0.28,0,1.03),outfit,bone='forearm.'+sg,seg=7)
    b.add('cyl',(0.11,0.11,0.05),(s*0.28,0,0.9),outfit,bone='forearm.'+sg,seg=7)                                         # cuff
    b.add('box',(0.09,0.1,0.14),(s*0.29,0,0.82),strap,bone='hand.'+sg)                                                    # glove
    for i in range(3): b.add('box',(0.022,0.03,0.08),(s*0.29+(i-1)*0.028,-0.01,0.72),strap,bone='hand.'+sg)
    b.add('box',(0.025,0.03,0.06),(s*0.335,-0.02,0.8),strap,rot=(0,0,s*-25),bone='hand.'+sg)                            # thumb
    b.add('cyl',(0.16,0.16,0.46),(s*0.12,0,0.72),outfit,bone='thigh.'+sg,seg=7)
    b.add('box',(0.12,0.08,0.08),(s*0.12,-0.13,0.76),strap,bone='thigh.'+sg)                                              # thigh pocket
    b.add('cyl',(0.14,0.14,0.42),(s*0.12,0,0.29),outfit,bone='shin.'+sg,seg=7)
    b.add('box',(0.15,0.07,0.12),(s*0.12,-0.1,0.47),strap,bone='shin.'+sg)                                                # knee pad
    b.add('box',(0.15,0.3,0.1),(s*0.12,-0.06,0.05),boot,bone='foot.'+sg)
    b.add('box',(0.16,0.14,0.12),(s*0.12,0.02,0.14),boot,bone='foot.'+sg)                                                 # boot shaft
    for i in range(3): b.add('box',(0.1,0.01,0.012),(s*0.12,-0.06,0.1+i*0.035),white,bone='foot.'+sg)                     # laces
b.build(arm)
f=H.B('Flashlight',C); f.add('cyl',(0.06,0.06,0.24),(-0.29,-0.12,0.82),metal,rot=(90,0,0),bone='hand.R',seg=8); f.add('cyl',(0.085,0.085,0.06),(-0.29,-0.255,0.82),metal,rot=(90,0,0),bone='hand.R',seg=8); f.add('cyl',(0.07,0.07,0.02),(-0.29,-0.29,0.82),lens,rot=(90,0,0),bone='hand.R',seg=8); f.add('box',(0.02,0.04,0.015),(-0.29,-0.1,0.86),red,bone='hand.R'); f.build(arm)
def part(name): return H.B(name,C)
# hair
p=part('Hair_Buzz'); p.add('sph',(0.31,0.31,0.2),(0,0.01,1.86),hairm,bone='head',seg=10,smooth=True); p.build(arm)
p=part('Hair_Mop'); p.add('sph',(0.36,0.36,0.3),(0,0.02,1.87),hairm,bone='head',seg=10,smooth=True); [p.add('box',(0.08,0.1,0.12),(-0.14+i*0.07,-0.14,1.9),hairm,rot=(0,0,random.uniform(-15,15)),bone='head') for i in range(5)]; p.build(arm)
p=part('Hair_Ponytail'); p.add('sph',(0.32,0.32,0.22),(0,0.01,1.86),hairm,bone='head',seg=10,smooth=True); p.add('cyl',(0.09,0.09,0.2),(0,0.17,1.78),hairm,rot=(-25,0,0),bone='head',seg=6); p.add('tcone',(0.08,0.04,0.28),(0,0.22,1.58),hairm,rot=(-8,0,0),bone='head',seg=6); p.add('cyl',(0.1,0.1,0.03),(0,0.16,1.84),red,rot=(-25,0,0),bone='head',seg=6); p.build(arm)
p=part('Hair_Mohawk'); [p.add('cone',(0.06,0.12,0.2+0.03*(2-abs(i-2))),(0,-0.1+i*0.05,1.98),red,rot=(-10+i*5,0,0),bone='head',seg=5) for i in range(5)]; p.build(arm)
p=part('Hair_Beanie'); p.add('sph',(0.34,0.34,0.3),(0,0,1.85),blue,bone='head',seg=10,smooth=True); p.add('cyl',(0.35,0.35,0.07),(0,0,1.78),blue,bone='head',seg=12); p.add('sph',(0.09,0.09,0.09),(0,0,2.0),white,bone='head',seg=6); p.build(arm)
# faces
p=part('Face_Grin'); p.add('box',(0.15,0.02,0.04),(0,-0.152,1.68),eye,bone='head'); [p.add('box',(0.022,0.01,0.02),(-0.05+i*0.025,-0.158,1.69),white,bone='head') for i in range(5)]; p.build(arm)
p=part('Face_Worried'); p.mirror('box',(0.07,0.02,0.02),(0.06,-0.152,1.87),hairm,rot=(0,0,-22),bone='head'); p.add('box',(0.07,0.02,0.015),(0,-0.153,1.67),eye,rot=(0,0,0),bone='head'); p.mirror('box',(0.03,0.01,0.03),(0.09,-0.152,1.76),M('cos_sweat',(0.6,0.8,1.0),alpha=0.7),bone='head'); p.build(arm)
p=part('Face_Mustache'); p.mirror('box',(0.08,0.03,0.035),(0.045,-0.155,1.715),hairm,rot=(0,0,-15),bone='head'); p.build(arm)
p=part('Face_Goggles'); p.mirror('cyl',(0.12,0.12,0.05),(0.065,-0.15,1.79),metal,rot=(90,0,0),bone='head',seg=10); p.mirror('cyl',(0.09,0.09,0.02),(0.065,-0.17,1.79),M('cos_goggleglass',(0.3,0.6,0.5),alpha=0.5),rot=(90,0,0),bone='head',seg=10); p.add('cyl',(0.32,0.32,0.035),(0,0,1.79),strap,bone='head',seg=14); p.add('box',(0.04,0.02,0.02),(0,-0.15,1.79),metal,bone='head'); p.build(arm)
p=part('Face_Bandana'); p.add('box',(0.31,0.31,0.13),(0,0,1.66),red,bone='head'); p.add('box',(0.32,0.32,0.03),(0,0,1.72),red,bone='head'); p.mirror('tcone',(0.05,0.02,0.16),(0.03,0.17,1.6),red,rot=(20,0,0),bone='head',seg=4); p.build(arm)
# outfits
p=part('Outfit_Explorer'); p.add('box',(0.48,0.3,0.34),(0,0,1.36),khaki,bone='chest'); p.mirror('box',(0.1,0.02,0.1),(0.13,-0.16,1.3),khaki,bone='chest'); p.mirror('box',(0.02,0.02,0.34),(0.06,-0.16,1.36),strap,bone='chest'); p.add('cyl',(0.5,0.5,0.03),(0,0,1.9),khaki,bone='head',seg=14); p.add('cyl',(0.3,0.3,0.16),(0,0,1.97),khaki,bone='head',seg=12); p.add('cyl',(0.31,0.31,0.03),(0,0,1.92),strap,bone='head',seg=12); p.build(arm)
p=part('Outfit_Hazmat'); p.add('sph',(0.4,0.4,0.42),(0,0,1.78),yellow,bone='head',seg=12,smooth=True); p.add('box',(0.28,0.06,0.18),(0,-0.19,1.79),M('cos_visor',(0.3,0.5,0.6),alpha=0.6),bone='head'); p.add('box',(0.3,0.02,0.2),(0,-0.17,1.79),strap,bone='head'); p.add('box',(0.5,0.32,0.36),(0,0,1.36),yellow,bone='chest'); p.mirror('cyl',(0.08,0.08,0.3),(0.1,0.19,1.35),grey,bone='chest',seg=7); p.add('cyl',(0.06,0.06,0.25),(0,-0.15,1.62),grey,rot=(90,0,0),bone='neck',seg=6); p.build(arm)
p=part('Outfit_Expedition'); p.add('box',(0.48,0.3,0.3),(0,0,1.38),green,bone='chest'); p.mirror('box',(0.1,0.08,0.1),(0.14,-0.17,1.28),grey,bone='chest'); p.mirror('box',(0.08,0.06,0.07),(0.15,-0.17,1.45),grey,bone='chest'); [p.add('cyl',(0.22,0.22,0.02),(0.22,0.14,1.2+i*0.02),M('cos_rope',(0.7,0.6,0.4)),rot=(0,90,0),bone='chest',seg=10) for i in range(3)]; p.build(arm)
p=part('Outfit_Office'); p.add('box',(0.06,0.02,0.32),(0,-0.15,1.3),red,bone='chest'); p.add('box',(0.08,0.02,0.05),(0,-0.15,1.49),red,bone='chest'); p.add('box',(0.44,0.29,0.06),(0,0,1.53),white,bone='chest'); p.mirror('box',(0.1,0.03,0.08),(0.08,-0.15,1.5),white,rot=(0,0,-20),bone='chest'); p.mirror('cyl',(0.12,0.12,0.05),(0.28,0,0.92),white,bone='forearm.%s',seg=7); p.build(arm)
p=part('Outfit_Pajamas'); p.add('box',(0.44,0.28,0.06),(0,0,1.02),blue,bone='hips'); [p.add('box',(0.02,0.29,0.3),(-0.15+i*0.1,0,1.27),blue,weights=(('hips','spine'),(1.1,1.32))) for i in range(4)]; p.mirror('box',(0.17,0.32,0.06),(0.12,-0.06,0.03),pink,bone='foot.%s'); p.mirror('sph',(0.1,0.1,0.08),(0.12,-0.18,0.08),pink,bone='foot.%s',seg=6); p.build(arm)
# helmets
p=part('Helmet_HardHat'); p.add('sph',(0.36,0.36,0.26),(0,0,1.86),yellow,bone='head',seg=12,smooth=True); p.add('cyl',(0.42,0.42,0.03),(0,0,1.8),yellow,bone='head',seg=14); p.add('box',(0.04,0.34,0.03),(0,0,1.98),yellow,bone='head'); p.add('box',(0.4,0.12,0.03),(0,-0.2,1.79),yellow,bone='head'); p.build(arm)
p=part('Helmet_Oversized'); p.add('sph',(0.64,0.64,0.46),(0,0,1.9),orange,bone='head',seg=14,smooth=True); p.add('cyl',(0.74,0.74,0.04),(0,0,1.8),orange,bone='head',seg=16); p.add('box',(0.05,0.6,0.04),(0,0,2.12),orange,bone='head'); p.add('cyl',(0.3,0.3,0.02),(0,0,1.62),strap,rot=(90,0,0),bone='head',seg=12); p.build(arm)
p=part('Helmet_MinerLamp'); p.add('sph',(0.36,0.36,0.26),(0,0,1.86),grey,bone='head',seg=12,smooth=True); p.add('cyl',(0.42,0.42,0.03),(0,0,1.8),grey,bone='head',seg=14); p.add('cyl',(0.1,0.1,0.07),(0,-0.17,1.9),metal,rot=(90,0,0),bone='head',seg=8); p.add('cyl',(0.08,0.08,0.02),(0,-0.205,1.9),lens,rot=(90,0,0),bone='head',seg=8); p.add('cyl',(0.012,0.012,0.3),(0.1,0.0,1.9),strap,rot=(90,0,0),bone='head',seg=4); p.build(arm)
p=part('Helmet_Colander'); p.add('sph',(0.4,0.4,0.3),(0,0,1.86),metal,bone='head',seg=12,smooth=True); [p.add('sph',(0.035,0.035,0.035),(_m.sin(i*0.7)*0.17,_m.cos(i*0.7)*0.17,1.96),eye,bone='head',seg=4) for i in range(9)]; [p.add('sph',(0.03,0.03,0.03),(_m.sin(i*0.9)*0.1,_m.cos(i*0.9)*0.1,2.0),eye,bone='head',seg=4) for i in range(5)]; p.mirror('box',(0.1,0.04,0.02),(0.24,0,1.88),metal,bone='head'); p.build(arm)
p=part('Helmet_Cone'); p.add('cone',(0.34,0.34,0.52),(0,0,2.08),orange,bone='head',seg=12); p.add('box',(0.38,0.38,0.03),(0,0,1.83),orange,bone='head'); p.add('cyl',(0.25,0.25,0.07),(0,0,2.05),white,bone='head',seg=12); p.add('cyl',(0.19,0.19,0.05),(0,0,2.2),white,bone='head',seg=10); p.build(arm)
# packs
pk=M('cos_pack',(0.25,0.28,0.3))
p=part('Pack_Standard'); p.add('box',(0.32,0.16,0.36),(0,0.2,1.3),pk,bone='chest'); p.add('box',(0.26,0.06,0.16),(0,0.31,1.22),pk,bone='chest'); p.mirror('box',(0.05,0.3,0.03),(0.12,0.02,1.5),strap,bone='chest'); p.add('box',(0.14,0.08,0.1),(0.2,0.2,1.2),grey,bone='chest'); p.build(arm)
p=part('Pack_Ridiculous'); p.add('box',(0.6,0.45,0.8),(0,0.36,1.45),red,bone='chest'); p.add('box',(0.4,0.3,0.3),(0,0.4,2.0),blue,bone='chest'); p.add('box',(0.3,0.25,0.2),(0,0.42,2.25),green,bone='chest'); p.add('cyl',(0.08,0.08,0.5),(0.25,0.3,1.6),metal,bone='chest',seg=6); p.add('cyl',(0.24,0.24,0.03),(-0.2,0.6,1.7),metal,rot=(0,90,0),bone='chest',seg=10); [p.add('cyl',(0.02,0.02,0.62),(0,0.36,1.05+i*0.45),strap,rot=(0,90,0),bone='chest',seg=4) for i in range(2)]; p.build(arm)
p=part('Pack_Duffel'); p.add('cyl',(0.28,0.28,0.6),(0,0.24,1.3),green,bone='chest',seg=10); p.add('box',(0.03,0.08,0.7),(0,0.24,1.3),strap,rot=(0,25,0),bone='chest'); p.add('box',(0.1,0.03,0.05),(0,0.1,1.32),strap,bone='chest'); p.build(arm)
p=part('Pack_Purse'); p.add('box',(0.14,0.08,0.12),(0.26,0.06,1.0),pink,bone='hips'); p.add('box',(0.14,0.02,0.06),(0.26,0.01,1.06),M('cos_gold',(0.85,0.65,0.25),metal=0.8,rough=0.3),bone='hips'); p.add('box',(0.01,0.01,0.5),(0.2,0,1.25),pink,rot=(0,20,0),bone='chest'); p.build(arm)
p=part('Pack_Propane'); p.add('cyl',(0.3,0.3,0.6),(0,0.25,1.3),white,bone='chest',seg=12); p.add('cyl',(0.12,0.12,0.08),(0,0.25,1.64),metal,bone='chest',seg=8); p.add('cyl',(0.06,0.06,0.04),(0,0.25,1.7),red,bone='chest',seg=8); p.add('cyl',(0.08,0.08,0.02),(0.1,0.25,1.66),metal,rot=(0,90,0),bone='chest',seg=8); p.mirror('box',(0.05,0.3,0.03),(0.12,0.02,1.5),strap,bone='chest'); p.build(arm)
# accessories
p=part('Acc_Glow'); [p.add('box',(0.05,0.05,0.07),(_m.sin(_m.radians(a))*0.18,_m.cos(_m.radians(a))*0.16,1.5),glow,rot=(0,0,-a),bone='chest') for a in range(-150,151,30)]; p.add('cyl',(0.36,0.36,0.01),(0,0,1.53),strap,bone='chest',seg=14); p.build(arm)
p=part('Acc_Lanyard'); p.add('box',(0.02,0.02,0.3),(0.08,-0.15,1.36),blue,rot=(0,0,10),bone='chest'); p.add('box',(0.02,0.02,0.3),(-0.08,-0.15,1.36),blue,rot=(0,0,-10),bone='chest'); p.add('box',(0.08,0.01,0.1),(0,-0.16,1.2),white,bone='chest'); p.add('box',(0.03,0.012,0.03),(-0.02,-0.165,1.22),M('l_photo',(0.5,0.4,0.35)),bone='chest'); p.build(arm)
p=part('Acc_Fanny'); p.add('box',(0.22,0.1,0.12),(0,-0.14,1.0),M('cos_purple',(0.5,0.2,0.6)),bone='hips'); p.add('box',(0.44,0.3,0.03),(0,0,1.05),eye,bone='hips'); p.add('box',(0.16,0.02,0.02),(0,-0.19,1.03),metal,bone='hips'); p.build(arm)
p=part('Acc_Scarf'); p.add('box',(0.36,0.34,0.1),(0,0,1.55),red,bone='neck'); p.add('box',(0.1,0.03,0.4),(0.1,0.17,1.3),red,bone='chest'); p.add('box',(0.1,0.03,0.25),(-0.08,0.17,1.38),red,bone='chest'); [p.add('box',(0.1,0.035,0.02),(0.1,0.17,1.12+i*0.05),white,bone='chest') for i in range(3)]; p.build(arm)
p=part('Acc_Duck'); p.add('sph',(0.12,0.16,0.1),(0.27,0,1.6),duck,bone='chest',seg=8,smooth=True); p.add('sph',(0.08,0.08,0.08),(0.27,-0.06,1.68),duck,bone='chest',seg=8); p.add('box',(0.04,0.06,0.02),(0.27,-0.11,1.67),orange,bone='chest'); p.mirror('sph',(0.015,0.015,0.015),(0.29,-0.09,1.7),eye,bone='chest',seg=4); p.build(arm)
# animations (same names as v1)
pidle=lambda a:{'chest':{'rot':(1.5*a,0,0)},'head':{'rot':(0,0,3*a)},'upperarm.L':{'rot':(0,0,3+2*a)},'upperarm.R':{'rot':(0,0,-3-2*a)},'forearm.R':{'rot':(-25,0,0)},'hips':{'loc':(0,0,-0.005*a)}}
H.anim(arm,'idle',[(1,pidle(0)),(25,pidle(1)),(49,pidle(0)),(73,pidle(-1)),(97,pidle(0))])
def pwalk(p,amp=30,bob=0.03,arms=25):
    return {'thigh.L':{'rot':(amp*p,0,0)},'thigh.R':{'rot':(-amp*p,0,0)},'shin.L':{'rot':(-amp*0.8*max(0,-p),0,0)},'shin.R':{'rot':(-amp*0.8*max(0,p),0,0)},'upperarm.L':{'rot':(-arms*p,0,4)},'upperarm.R':{'rot':(arms*p,0,-4)},'forearm.R':{'rot':(-25,0,0)},'forearm.L':{'rot':(-10,0,0)},'hips':{'loc':(0,0,bob*abs(p)-bob)},'chest':{'rot':(4,0,3*p)},'head':{'rot':(0,0,-3*p)}}
H.anim(arm,'walk',[(1,pwalk(1)),(7,pwalk(0)),(13,pwalk(-1)),(19,pwalk(0)),(25,pwalk(1))])
H.anim(arm,'run',[(1,pwalk(1,45,0.06,45)),(5,pwalk(0,45,0.06,45)),(9,pwalk(-1,45,0.06,45)),(13,pwalk(0,45,0.06,45)),(17,pwalk(1,45,0.06,45))])
def pcrouch(p):
    d=pwalk(p,22,0.02,10); d['hips']={'loc':(0,0.05,-0.42),'rot':(0,0,0)}; d['thigh.L']={'rot':(-50+22*p,0,0)}; d['thigh.R']={'rot':(-50-22*p,0,0)}; d['shin.L']={'rot':(80,0,0)}; d['shin.R']={'rot':(80,0,0)}; d['chest']={'rot':(30,0,0)}; d['head']={'rot':(-20,0,0)}; d['foot.L']={'rot':(-30,0,0)}; d['foot.R']={'rot':(-30,0,0)}; return d
H.anim(arm,'crouch',[(1,pcrouch(1)),(9,pcrouch(0)),(17,pcrouch(-1)),(25,pcrouch(0)),(33,pcrouch(1))])
def pcarry(p):
    d=pwalk(p,26,0.03,0); d['upperarm.L']={'rot':(-60,0,-8)}; d['upperarm.R']={'rot':(-60,0,8)}; d['forearm.L']={'rot':(-40,0,0)}; d['forearm.R']={'rot':(-40,0,0)}; d['chest']={'rot':(-4,0,0)}; return d
H.anim(arm,'carry',[(1,pcarry(1)),(7,pcarry(0)),(13,pcarry(-1)),(19,pcarry(0)),(25,pcarry(1))])
def pcrawl(p):
    return {'hips':{'rot':(-80,0,0),'loc':(0,0,-0.7)},'chest':{'rot':(-6,0,0)},'head':{'rot':(-40,0,0)},'upperarm.L':{'rot':(-140+20*p,0,-10)},'upperarm.R':{'rot':(-140-20*p,0,10)},'forearm.L':{'rot':(-30,0,0)},'forearm.R':{'rot':(-30,0,0)},'thigh.L':{'rot':(10+15*p,0,0)},'thigh.R':{'rot':(10-15*p,0,0)},'shin.L':{'rot':(20,0,0)},'shin.R':{'rot':(20,0,0)}}
H.anim(arm,'crawl',[(1,pcrawl(1)),(13,pcrawl(0)),(25,pcrawl(-1)),(37,pcrawl(0)),(49,pcrawl(1))])
H.anim(arm,'dead',[(1,{'hips':{'rot':(-90,0,20),'loc':(0,0,-0.78)},'upperarm.L':{'rot':(-120,0,-40)},'upperarm.R':{'rot':(30,0,30)},'head':{'rot':(0,0,40)},'thigh.L':{'rot':(-10,0,0)},'thigh.R':{'rot':(25,0,0)},'shin.R':{'rot':(30,0,0)}})],loop=False)
ppoint=lambda t:{'upperarm.R':{'rot':(-95*t,0,10)},'forearm.R':{'rot':(-5*t-25*(1-t),0,0)},'head':{'rot':(0,0,-8*t)},'chest':{'rot':(0,0,-5*t)}}
H.anim(arm,'point',[(1,ppoint(0)),(6,ppoint(1)),(20,ppoint(1)),(28,ppoint(0))],loop=False)
pwave=lambda t,s:{'upperarm.L':{'rot':(-160*t,0,-30*t+20*s*t)},'forearm.L':{'rot':(-30*t,0,30*s*t)},'head':{'rot':(0,0,6*s*t)}}
H.anim(arm,'wave',[(1,pwave(0,0)),(6,pwave(1,1)),(12,pwave(1,-1)),(18,pwave(1,1)),(24,pwave(1,-1)),(31,pwave(0,0))],loop=False)
print(H.export(C,'player.glb'))
# preview: hide cosmetics except one set for the sheet
for o in H.coll(C).all_objects:
    if o.type=='MESH' and o.name not in ('Body','Flashlight'): o.hide_render=True
for n in ('Hair_Mop','Face_Goggles','Outfit_Expedition','Pack_Standard','Acc_Scarf'):
    o=bpy.data.objects.get(n)
    if o: o.hide_render=False
print(H.sheet(C,'player2',['idle','run','crouch'],[1,1,1],size=360))
for o in H.coll(C).all_objects: o.hide_render=False
H.finish_all()
