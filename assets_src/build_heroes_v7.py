# DEAD AIR heroes v7: anatomy bodies for the remaining 12 creatures on their EXISTING rigs (bones + NLA clips untouched).
# Headless: run_v7.py opens the .blend, exec()s this with WHICH=[...], saves. Reuses v6 helpers (seg/ball/spike/autoweight/rebuild).
import bpy, math, random
from mathutils import Vector
_w7 = globals().get('WHICH', None)
globals()['WHICH'] = []
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\build_heroes_v6.py").read())
random.seed(7)
M = H.mat
def ring(b, c, r, n, rad, m, dz=0.0, s=(1, 1, 1)):
    for i in range(n):
        a = i * 2 * math.pi / n; ball(b, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + dz), rad, m, s=s, seg_n=8)
def plank(b, size, loc, m, rot=(0, 0, 0)): b.add('box', size, loc, m, rot=rot, smooth=False)
def fingers(b, p, d, n, L, r, m, spread=0.03, side=1):
    p = Vector(p); d = Vector(d).normalized(); perp = Vector((side, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    for i in range(n): spike(b, tuple(p + perp * ((i - (n - 1) / 2) * spread)), tuple(d), L * (1.0 if 0 < i < n - 1 else 0.8), r, m, seg_n=5)
def human(b, bones, skin, cloth, hands=None, head_r=0.13, head_s=(0.9, 1.0, 1.25), fat=1.0):
    """generic gaunt humanoid on hips/spine/chest/neck/head + .L/.R limbs; bones = dict name -> (head, tail)"""
    H_, T_ = lambda n: Vector(bones[n][0]), lambda n: Vector(bones[n][1])
    ball(b, H_('spine'), 0.14 * fat, cloth, s=(1.5, 0.9, 0.7))                           # pelvis
    seg(b, H_('spine'), T_('spine'), 0.11 * fat, 0.12 * fat, cloth)                         # waist
    ball(b, (T_('spine') + T_('chest')) * 0.5, 0.19 * fat, cloth, s=(1.0, 0.72, 1.0))     # ribcage
    seg(b, H_('neck'), T_('neck'), 0.055, 0.05, skin)
    hd = H_('head'); ball(b, hd + Vector((0, 0, (T_('head') - hd).length * 0.55)), head_r, skin, s=head_s)
    for sd in ('L', 'R'):
        s = 1 if sd == 'L' else -1
        ball(b, H_('upperarm.' + sd), 0.07 * fat, cloth)
        seg(b, H_('upperarm.' + sd), T_('upperarm.' + sd), 0.055 * fat, 0.045 * fat, cloth)
        ball(b, T_('upperarm.' + sd), 0.045, cloth)
        seg(b, H_('forearm.' + sd), T_('forearm.' + sd), 0.045 * fat, 0.035, skin if hands else cloth)
        hp = T_('forearm.' + sd); hv = (T_('hand.' + sd) - hp) if ('hand.' + sd) in bones else Vector((0, 0, -0.2))
        b.add('box', (0.08, 0.04, hv.length * 0.6), tuple(hp + hv * 0.3), skin, smooth=True)
        if hands: hands(b, s, hp + hv * 0.6, hv.normalized())
        seg(b, H_('thigh.' + sd), T_('thigh.' + sd), 0.085 * fat, 0.06 * fat, cloth)
        ball(b, T_('thigh.' + sd), 0.06, cloth)
        seg(b, H_('shin.' + sd), T_('shin.' + sd), 0.055 * fat, 0.045, cloth)
        f = T_('shin.' + sd); b.add('box', (0.1, 0.28, 0.07), (f.x, f.y - 0.08, max(0.035, f.z)), cloth, smooth=True)
def bones_of(kind):
    arm = [o for o in bpy.data.collections['CR_' + kind].all_objects if o.type == 'ARMATURE'][0]
    return {bn.name: (tuple(bn.head_local), tuple(bn.tail_local)) for bn in arm.data.bones}

# ============================== THE LIGHT-EATER ==============================
def build_lighteater(b):
    black = M('v7_le_velvet', (0.02, 0.02, 0.025), rough=0.95); slit = M('v7_le_slit', (0.08, 0.02, 0.1), rough=0.4)
    throat = M('v7_le_throat_eye', (0.25, 0.05, 0.3), emit=(0.5, 0.1, 0.7), estr=1.2, rough=0.4); tongue = M('v7_le_tongue', (0.35, 0.08, 0.12), rough=0.3)
    teeth = M('v7_le_teeth', (0.7, 0.68, 0.6), rough=0.5); sucker = M('v7_le_sucker', (0.1, 0.04, 0.08), rough=0.5)
    ball(b, (0, 0, 1.35), 0.55, black, s=(1.0, 0.95, 1.1))                                   # the mass
    ball(b, (0, 0.1, 1.75), 0.38, black, s=(1.1, 1.0, 0.8))                                   # crown lobe
    for i in range(14): ball(b, (0.5 * math.cos(i * 0.45) * (0.8 + 0.3 * (i % 2)), 0.5 * math.sin(i * 0.45) * 0.8, 1.1 + 0.08 * (i % 5)), 0.09 + 0.03 * (i % 3), black, seg_n=8)  # lumpy skin
    b.add('box', (0.14, 0.5, 0.75), (0, -0.52, 1.0), slit, rot=(12, 0, 0), smooth=True)      # vertical slit mouth
    b.add('box', (0.07, 0.4, 0.6), (0, -0.55, 1.0), throat, rot=(12, 0, 0), smooth=True)     # throat glow (the eaten light)
    seg(b, (0, -0.55, 1.05), (0, -1.05, 0.95), 0.05, 0.02, tongue)                            # tongue
    for i in range(9):                                                                           # teeth lining the slit, both sides
        z = 0.7 + i * 0.075
        for s in (-1, 1): spike(b, (s * 0.07, -0.72 - 0.02 * (i % 2), z), (-s * 1, -0.2, 0), 0.08, 0.012, teeth)
    ball(b, (0, -0.55, 1.5), 0.12, black, s=(1.8, 0.7, 0.5))                                  # brow
    for i in range(8):                                                                           # tentacles with suckers
        a = i * math.pi / 4; dx, dy = math.sin(a), math.cos(a)
        seg(b, (dx * 0.45, dy * 0.45, 0.65), (dx * 0.62, dy * 0.62, 0.3), 0.09, 0.06, black); seg(b, (dx * 0.62, dy * 0.62, 0.3), (dx * 0.78, dy * 0.78, 0.03), 0.06, 0.02, black)
        for j in range(3): ball(b, (dx * (0.5 + j * 0.09) * 0.92, dy * (0.5 + j * 0.09) * 0.92, 0.55 - j * 0.17), 0.028, sucker, seg_n=6)

# ============================== THE MAN IN THE WINDOW ==============================
def build_window(b):
    suit = M('v7_mw_suit', (0.06, 0.06, 0.08), rough=0.6); face = M('v7_mw_face', (0.82, 0.78, 0.74), rough=0.45); shirt = M('v7_mw_shirt', (0.75, 0.73, 0.68), rough=0.6)
    thread = M('v7_mw_thread', (0.1, 0.05, 0.05), rough=0.6); pit = M('v7_mw_pit_eye', (0.02, 0.02, 0.02), rough=0.9); glint = M('v7_mw_glint_eye', (0.9, 0.9, 1.0), emit=(0.8, 0.85, 1.0), estr=2.5, rough=0.2)
    hair = M('v7_mw_hair', (0.05, 0.04, 0.04), rough=0.35); vein = M('v7_mw_vein', (0.4, 0.3, 0.42), rough=0.4); stain = M('v7_mw_stain', (0.3, 0.08, 0.06), rough=0.3)
    bn = bones_of('window')
    def hands(b, s, p, d): fingers(b, p, (0, -0.15, -1), 5, 0.26, 0.011, face, spread=0.022, side=1)
    human(b, bn, face, suit, hands, head_r=0.12, head_s=(0.85, 0.95, 1.55), fat=0.85)
    b.add('box', (0.2, 0.06, 0.5), (0, -0.14, 1.6), shirt, smooth=True)                      # shirt front
    b.add('box', (0.08, 0.05, 0.45), (0, -0.17, 1.55), suit)                                  # tie, too long
    ball(b, (0.05, -0.16, 1.45), 0.06, stain, s=(1.2, 0.3, 1.0))                              # something spilled
    for s in (-1, 1): b.add('box', (0.1, 0.09, 0.08), (s * 0.2, -0.04, 1.8), suit, rot=(0, 0, s * 20), smooth=True)   # pads
    b.add('box', (0.14, 0.015, 0.012), (0, -0.115, 2.08), thread)                              # stitched mouth
    for i in range(6): b.add('box', (0.006, 0.02, 0.05), (-0.055 + i * 0.022, -0.12, 2.08), thread)
    for s in (-1, 1): ball(b, (s * 0.045, -0.105, 2.2), 0.028, pit, s=(1.0, 0.7, 1.3)); ball(b, (s * 0.045, -0.118, 2.2), 0.008, glint)
    ball(b, (0, 0.03, 2.33), 0.11, hair, s=(0.9, 0.95, 0.75)); b.add('box', (0.2, 0.1, 0.03), (0, -0.07, 2.36), hair, smooth=True)   # slicked hair
    for i in range(5): seg(b, (0.04 * (i - 2), -0.045, 1.86), (0.05 * (i - 2), -0.05, 1.95), 0.006, 0.004, vein)       # neck veins

# ============================== THE STACK ==============================
def build_stack(b):
    wood = M('v7_st_wood', (0.42, 0.3, 0.16), rough=0.75); wood2 = M('v7_st_wood2', (0.32, 0.22, 0.1), rough=0.8); nail = M('v7_st_nail', (0.35, 0.33, 0.3), rough=0.4, metal=0.7)
    flesh = M('v7_st_flesh', (0.5, 0.2, 0.2), rough=0.3); eye = M('v7_st_eye', (0.9, 0.85, 0.6), emit=(0.9, 0.8, 0.4), estr=1.6, rough=0.3); pupil = M('v7_st_pupil_eye', (0.02, 0.02, 0.02), rough=0.9)
    teeth = M('v7_st_teeth', (0.75, 0.72, 0.62), rough=0.5); bone = M('v7_st_bone', (0.7, 0.66, 0.55), rough=0.6)
    ball(b, (0, 0, 0.62), 0.33, flesh, s=(1.0, 1.0, 0.9))                                     # the thing inside
    for z in (0.44, 0.62, 0.8):                                                                 # planks, 3 per side, gaps between
        for s in (-1, 1): plank(b, (0.78, 0.055, 0.13), (0, s * 0.4, z), wood if z != 0.62 else wood2); plank(b, (0.055, 0.78, 0.13), (s * 0.4, 0, z), wood2 if z != 0.62 else wood)
    for s in (-1, 1):
        for t in (-1, 1): plank(b, (0.07, 0.07, 0.56), (s * 0.4, t * 0.4, 0.64), wood); ring(b, (s * 0.37, t * 0.37, 0.64), 0.0, 1, 0.012, nail)
    plank(b, (0.86, 0.86, 0.06), (0, 0.0, 0.93), wood, rot=(6, 0, 0))                           # lid, lifted at the front
    for i in range(7): spike(b, (-0.3 + i * 0.1, -0.4, 0.9), (0, 0, -1), 0.06, 0.013, teeth)   # teeth in the lid gap
    ball(b, (0.08, -0.43, 0.62), 0.07, eye, s=(1.0, 0.5, 1.0)); ball(b, (0.08, -0.47, 0.62), 0.03, pupil)   # eye through the gap
    for s in (-1, 1):
        seg(b, (s * 0.4, 0, 0.5), (s * 0.7, 0, 0.35), 0.06, 0.045, flesh); seg(b, (s * 0.7, 0, 0.35), (s * 0.9, 0, 0.2), 0.045, 0.03, flesh)
        fingers(b, (s * 0.9, 0, 0.2), (s * 0.4, 0, -1), 3, 0.16, 0.012, bone, spread=0.035)
        for t in (-1, 1):
            hip = (s * 0.3, t * 0.3, 0.2); knee = (s * 0.5, t * 0.5, 0.05); foot = (s * 0.39, t * 0.39, -0.35)
            seg(b, hip, knee, 0.045, 0.035, flesh); ball(b, knee, 0.045, bone); seg(b, knee, foot, 0.035, 0.015, bone)
            spike(b, foot, (s * 0.3, t * 0.3, -1), 0.06, 0.012, nail)

# ============================== THE MOURNER ==============================
def build_mourner(b):
    veil = M('v7_mo_shroud', (0.07, 0.06, 0.07), rough=0.95); skin = M('v7_mo_skin', (0.72, 0.68, 0.66), rough=0.4)
    hair = M('v7_mo_hair', (0.06, 0.05, 0.05), rough=0.35); tear = M('v7_mo_tear_eye', (0.6, 0.7, 0.8), emit=(0.5, 0.7, 0.9), estr=1.8, rough=0.1); dress = M('v7_mo_dress', (0.1, 0.09, 0.1), rough=0.85)
    bn = bones_of('mourner')
    def hands(b, s, p, d): fingers(b, p, (-s * 0.3, -0.3, 0.9), 5, 0.12, 0.009, skin, spread=0.018)
    human(b, bn, skin, dress, hands, head_r=0.12, head_s=(0.9, 1.0, 1.3), fat=0.9)
    hd = Vector(bn['head'][0]) + Vector((0, 0, 0.18))
    ball(b, hd, 0.19, veil, s=(1.2, 1.15, 1.05))                                                # veil over the head
    b.add('tcone', (1.25, 0.34, 1.95), (0, -0.02, 0.975), veil, seg=18, smooth=True)             # one shroud, head to floor
    for i in range(7):                                                                           # folds: ridges lying on the cone surface
        a = i * 0.9 + 0.3; z0, z1 = 1.75, 0.15; r0, r1 = 0.17 + 0.455 * (1.95 - z0) / 1.95, 0.17 + 0.455 * (1.95 - z1) / 1.95
        seg(b, (r0 * math.cos(a), r0 * math.sin(a) - 0.02, z0), (r1 * math.cos(a), r1 * math.sin(a) - 0.02, z1), 0.04, 0.07, veil)
    ball(b, (0, -0.05, 0.08), 0.62, dress, s=(1.0, 1.0, 0.18))                                  # hem pooling on the floor
    for i in range(7): seg(b, (0.1 * math.cos(i), -0.05 + 0.1 * math.sin(i) * 0.5, 1.75), (0.14 * math.cos(i) + 0.03, -0.3 + 0.1 * math.sin(i), 1.2 - 0.05 * i), 0.02, 0.012, hair)   # hair spilling from the veil
    for s in (-1, 1):
        ball(b, (s * 0.045, -0.3, 1.78), 0.022, tear, s=(1.0, 0.6, 1.0))                        # wet eyes under the veil
        seg(b, (s * 0.045, -0.31, 1.76), (s * 0.05, -0.32, 1.62), 0.008, 0.004, tear)           # tear tracks
    b.add('box', (0.06, 0.02, 0.02), (0, -0.33, 1.68), hair)                                    # open mouth, dark

# ============================== THE HANGER ==============================
def build_hanger(b):
    rope = M('v7_ha_rope', (0.45, 0.38, 0.25), rough=0.9); sack = M('v7_ha_sack', (0.3, 0.26, 0.2), rough=0.7); wet = M('v7_ha_wet', (0.2, 0.1, 0.1), rough=0.2)
    grey = M('v7_ha_grey', (0.45, 0.45, 0.42), rough=0.4); teeth = M('v7_ha_teeth', (0.7, 0.68, 0.6), rough=0.5); eye = M('v7_ha_eye', (0.95, 0.9, 0.7), emit=(0.9, 0.8, 0.5), estr=2.0, rough=0.3); bone = M('v7_ha_bone', (0.65, 0.6, 0.5), rough=0.6)
    seg(b, (0, 0, 0.05), (0, 0, -0.5), 0.035, 0.035, rope)
    for i in range(10): ball(b, (0.02 * (i % 2), 0, -0.05 - i * 0.05), 0.04, rope, s=(1.0, 1.0, 0.6), seg_n=8)   # rope twist
    ball(b, (0, 0, -0.55), 0.09, rope, s=(1.5, 1.5, 0.6))                                       # knot
    ball(b, (0, 0, -0.95), 0.33, sack, s=(0.9, 0.8, 1.3))                                       # sack body (a torso in a bag)
    ball(b, (0, 0, -1.55), 0.28, sack, s=(0.95, 0.85, 1.2))
    for i in range(5): b.add('box', (0.4 - i * 0.02, 0.1, 0.03), (0, -0.2, -0.8 - i * 0.13), bone, smooth=True)   # ribs pressing through
    for i in range(6): ball(b, (0.2 * math.cos(i * 1.1), 0.2 * math.sin(i * 1.1), -1.2 - 0.1 * i), 0.07, wet, s=(1.0, 1.0, 0.5), seg_n=8)   # wet patches
    ball(b, (0, 0, -2.15), 0.18, grey, s=(0.9, 1.0, 1.2))                                       # the head hangs lowest, upside down
    b.add('box', (0.16, 0.08, 0.05), (0, -0.14, -2.28), wet)                                   # mouth (at the bottom now)
    for i in range(6): spike(b, (-0.05 + i * 0.02, -0.14, -2.3), (0, 0, 1), 0.05, 0.008, teeth, seg_n=4)
    ball(b, (0, -0.17, -2.1), 0.045, eye); ball(b, (0, -0.2, -2.1), 0.02, bone)                # one eye, wide
    for s in (-1, 1):
        seg(b, (s * 0.25, 0, -1.0), (s * 0.4, -0.1, -1.7), 0.065, 0.05, grey); ball(b, (s * 0.4, -0.1, -1.7), 0.05, bone)
        seg(b, (s * 0.4, -0.1, -1.7), (s * 0.45, -0.2, -2.2), 0.045, 0.03, grey)
        fingers(b, (s * 0.45, -0.2, -2.2), (s * 0.1, -0.3, -1), 4, 0.3, 0.013, bone, spread=0.03)

# ============================== THE COLLECTOR ==============================
def build_collector(b):
    skin = M('v7_co_skin', (0.5, 0.45, 0.38), rough=0.45); sack = M('v7_co_sack', (0.35, 0.28, 0.18), rough=0.85); shiny = M('v7_co_shiny', (0.9, 0.75, 0.3), rough=0.2, metal=0.9)
    eye = M('v7_co_eye', (0.95, 0.95, 0.8), emit=(0.9, 0.9, 0.6), estr=2.2, rough=0.3); pupil = M('v7_co_pupil_eye', (0.02, 0.02, 0.02), rough=0.9); teeth = M('v7_co_teeth', (0.8, 0.78, 0.7), rough=0.5); rag = M('v7_co_rag', (0.2, 0.15, 0.12), rough=0.9)
    ball(b, (0, 0.05, 0.7), 0.17, skin, s=(1.3, 0.9, 0.8))                                      # pelvis
    seg(b, (0, 0.0, 0.75), (0, -0.2, 1.05), 0.13, 0.15, skin)                                    # hunched spine
    ball(b, (0, -0.15, 1.05), 0.2, rag, s=(1.1, 0.8, 0.8))                                       # ragged chest wrap
    for i in range(6): ball(b, (0, 0.05 + i * 0.03, 0.8 + i * 0.06), 0.03, skin)                # spine knobs through the skin
    ball(b, (0, 0.4, 1.2), 0.38, sack, s=(1.0, 1.1, 1.0))                                        # the loot sack
    for i in range(7): ball(b, (0.25 * math.cos(i * 0.9), 0.4 + 0.25 * math.sin(i * 0.9), 1.1 + 0.12 * (i % 3)), 0.09, sack, seg_n=8)   # lumps of stolen things
    for i in range(3): b.add('box', (0.06, 0.06, 0.06), (0.1 * (i - 1), 0.72, 1.25 + 0.05 * i), shiny, rot=(20 * i, 30, 0))   # loot poking out
    seg(b, (0, 0.15, 1.3), (0, 0.1, 1.42), 0.08, 0.04, rag)                                      # sack neck tied
    ball(b, (0, -0.4, 1.05), 0.16, skin, s=(1.0, 1.2, 0.95))                                     # head: forward, low
    ball(b, (0, -0.52, 0.95), 0.09, skin, s=(1.1, 0.8, 0.6))                                     # jaw
    b.add('box', (0.14, 0.08, 0.03), (0, -0.56, 0.98), pupil)                                    # grin gap
    for i in range(8):
        x = -0.06 + i * 0.017; spike(b, (x, -0.58, 0.995), (0, 0, -1), 0.035, 0.006, teeth, seg_n=4); spike(b, (x, -0.58, 0.965), (0, 0, 1), 0.03, 0.006, teeth, seg_n=4)
    for s in (-1, 1):
        ball(b, (s * 0.08, -0.52, 1.1), 0.055, eye); ball(b, (s * 0.085, -0.565, 1.1), 0.022, pupil)   # huge eyes
        spike(b, (s * 0.14, -0.4, 1.12), (s * 1, 0.1, 0.5), 0.14, 0.03, skin, seg_n=5)             # pointed ears
        seg(b, (s * 0.2, -0.15, 1.0), (s * 0.32, -0.45, 0.7), 0.055, 0.045, skin); ball(b, (s * 0.32, -0.45, 0.7), 0.04, skin)
        seg(b, (s * 0.32, -0.45, 0.7), (s * 0.36, -0.6, 0.5), 0.04, 0.03, skin); fingers(b, (s * 0.36, -0.6, 0.5), (s * 0.1, -0.5, -0.8), 4, 0.18, 0.01, skin, spread=0.028)
        seg(b, (s * 0.18, 0.0, 0.85), (s * 0.3, -0.2, 0.55), 0.04, 0.03, skin); fingers(b, (s * 0.3, -0.2, 0.55), (s * 0.2, -0.6, -0.5), 3, 0.1, 0.008, skin, spread=0.02)   # second, smaller arms
        seg(b, (s * 0.12, 0.0, 0.6), (s * 0.15, -0.05, 0.3), 0.07, 0.05, skin); ball(b, (s * 0.15, -0.05, 0.3), 0.05, skin)
        seg(b, (s * 0.15, -0.05, 0.3), (s * 0.16, 0.1, 0.0), 0.045, 0.04, skin); b.add('box', (0.09, 0.24, 0.05), (s * 0.16, -0.02, 0.03), skin, smooth=True)
        fingers(b, (s * 0.16, -0.14, 0.03), (0, -1, -0.1), 3, 0.07, 0.009, teeth, spread=0.03)

# ============================== THE SLEEPER ==============================
def build_sleeper(b):
    hide = M('v7_sl_hide', (0.22, 0.2, 0.17), rough=0.6); belly = M('v7_sl_belly', (0.45, 0.4, 0.34), rough=0.5); spine = M('v7_sl_spine_bone', (0.5, 0.46, 0.38), rough=0.6)
    teeth = M('v7_sl_teeth', (0.75, 0.72, 0.62), rough=0.5); eye = M('v7_sl_eye', (0.9, 0.6, 0.2), emit=(1.0, 0.6, 0.15), estr=2.5, rough=0.2); lid = M('v7_sl_lid', (0.18, 0.16, 0.14), rough=0.6); pad = M('v7_sl_pad', (0.12, 0.1, 0.1), rough=0.7)
    ball(b, (0, 0.0, 1.05), 0.75, hide, s=(1.0, 1.5, 0.95))                                      # barrel body
    ball(b, (0, 1.3, 0.95), 0.6, hide, s=(1.0, 1.3, 0.9))                                        # rear
    ball(b, (0, 0.3, 0.75), 0.6, belly, s=(0.9, 1.9, 0.6))                                       # belly sagging
    for i in range(9): spike(b, (0, -0.6 + i * 0.3, 1.75 - 0.03 * abs(i - 4)), (0, 0.3, 1), 0.2, 0.05, spine, seg_n=6)   # spine ridge
    for i in range(6): b.add('box', (1.1, 0.08, 0.5), (0, -0.4 + i * 0.22, 1.35), spine, smooth=True)    # rib shadows
    seg(b, (0, -0.6, 1.1), (0, -1.4, 1.2), 0.42, 0.33, hide)                                     # neck
    ball(b, (0, -1.75, 1.15), 0.42, hide, s=(0.95, 1.2, 0.85))                                   # head
    b.add('box', (0.55, 0.7, 0.2), (0, -1.9, 0.88), hide, smooth=True)                           # lower jaw
    b.add('box', (0.5, 0.65, 0.04), (0, -1.9, 0.99), pad)                                        # mouth line
    for i in range(7):
        for s in (-1, 1): spike(b, (s * 0.2, -1.65 - i * 0.08, 1.0), (0, 0, -1), 0.1, 0.018, teeth); spike(b, (s * 0.18, -1.68 - i * 0.08, 0.98), (0, 0, 1), 0.08, 0.016, teeth)
    for x in (-0.25, 0.0, 0.25):                                                                  # three eyes, lids heavy
        ball(b, (x, -1.9, 1.33), 0.07, eye); ball(b, (x, -1.9, 1.37), 0.085, lid, s=(1.1, 0.9, 0.6))
    for s in (-1, 1): spike(b, (s * 0.3, -1.5, 1.5), (s * 0.4, 0.2, 1), 0.3, 0.06, hide, seg_n=6)   # horns
    for (hx, hy), (kx, ky), (fx, fy) in (((0.56, 1.3), (0.8, 1.3), (0.88, 1.2)), ((0.52, -0.7), (0.75, -0.7), (0.82, -0.8))):
        for s in (-1, 1):
            seg(b, (s * hx, hy, 1.0), (s * kx, ky, 0.5), 0.22, 0.16, hide); ball(b, (s * kx, ky, 0.5), 0.17, hide)
            seg(b, (s * kx, ky, 0.5), (s * fx, fy, 0.05), 0.15, 0.17, hide); ball(b, (s * fx, fy - 0.05, 0.08), 0.2, pad, s=(1.1, 1.3, 0.5))
            for i in range(3): spike(b, (s * (fx + (i - 1) * 0.1), fy - 0.22, 0.06), (0, -1, -0.3), 0.14, 0.03, teeth)
    seg(b, (0, 1.8, 0.9), (0, 2.5, 1.05), 0.2, 0.12, hide); seg(b, (0, 2.5, 1.05), (0, 2.95, 0.95), 0.12, 0.04, hide)   # tail

# ============================== THE MIMIC ==============================
def build_mimic(b):
    wood = M('v7_mi_wood', (0.38, 0.25, 0.12), rough=0.7); brass = M('v7_mi_brass', (0.7, 0.55, 0.25), rough=0.3, metal=0.9); flesh = M('v7_mi_flesh', (0.55, 0.18, 0.2), rough=0.3)
    tongue = M('v7_mi_tongue', (0.6, 0.25, 0.3), rough=0.25); teeth = M('v7_mi_teeth', (0.85, 0.8, 0.7), rough=0.5); eye = M('v7_mi_eye', (0.9, 0.3, 0.1), emit=(1.0, 0.3, 0.05), estr=2.5, rough=0.2); chitin = M('v7_mi_chitin', (0.15, 0.12, 0.1), rough=0.5)
    b.add('box', (1.2, 0.74, 0.44), (0, 0, 0.3), wood, smooth=True)                              # chest body
    for x in (-0.45, 0, 0.45): plank(b, (0.06, 0.78, 0.48), (x, 0, 0.3), brass)                  # brass straps
    for s in (-1, 1): plank(b, (1.24, 0.06, 0.48), (0, s * 0.37, 0.3), brass)
    b.add('box', (1.2, 0.74, 0.2), (0, 0.2, 0.68), wood, rot=(35, 0, 0), smooth=True)            # lid, half open
    ring(b, (0, 0.5, 0.7), 0.0, 1, 0.07, brass)                                                   # lid hinge
    ball(b, (0, 0.05, 0.52), 0.33, flesh, s=(1.6, 0.9, 0.5))                                     # the inside: throat
    seg(b, (0, -0.1, 0.55), (0, -0.6, 0.35), 0.08, 0.03, tongue)                                 # tongue lolling over the front
    for i in range(10):
        x = -0.45 + i * 0.1; spike(b, (x, -0.33, 0.55), (0, 0.1, 1), 0.12, 0.02, teeth); spike(b, (x + 0.05, 0.1, 0.72), (0, -0.2, -1), 0.12, 0.02, teeth)
    b.add('box', (0.1, 0.03, 0.14), (0, -0.38, 0.3), brass); ball(b, (0, -0.4, 0.3), 0.035, eye)   # eye in the keyhole plate
    for s in (-1, 1):
        for y in (0.18, 0.0, -0.18):
            seg(b, (s * 0.3, y, 0.18), (s * 0.62, y, 0.28), 0.045, 0.035, chitin); ball(b, (s * 0.62, y, 0.28), 0.04, chitin)
            seg(b, (s * 0.62, y, 0.28), (s * 0.7, y, 0.0), 0.03, 0.012, chitin); spike(b, (s * 0.7, y, 0.0), (s * 0.5, 0, -1), 0.05, 0.01, teeth)

# ============================== THE BURROWER ==============================
def build_burrower(b):
    dirt = M('v7_bu_dirt', (0.22, 0.17, 0.12), rough=0.95); crack = M('v7_bu_crack', (0.1, 0.08, 0.06), rough=0.9); skin = M('v7_bu_skin', (0.6, 0.5, 0.42), rough=0.4)
    maw = M('v7_bu_maw', (0.3, 0.05, 0.05), rough=0.3); teeth = M('v7_bu_teeth', (0.8, 0.75, 0.65), rough=0.5); nail = M('v7_bu_nail', (0.3, 0.25, 0.2), rough=0.4); eye = M('v7_bu_eye', (0.7, 0.75, 0.6), emit=(0.6, 0.8, 0.5), estr=1.5, rough=0.3)
    ball(b, (0, 0, -0.1), 0.95, dirt, s=(1.0, 0.75, 0.2))                                        # the mound of broken floor
    for i in range(9): b.add('box', (0.3 + 0.1 * (i % 3), 0.25, 0.06), (0.7 * math.cos(i * 0.7), 0.5 * math.sin(i * 0.7), -0.04 + 0.03 * (i % 2)), crack, rot=(10 * (i % 3) - 10, 0, i * 40))   # tilted tiles
    seg(b, (0, 0, -0.95), (0, 0, -0.35), 0.3, 0.26, skin)                                        # neck rising out
    ball(b, (0, 0, -0.3), 0.3, skin, s=(1.0, 1.0, 0.9))                                           # head: no face, all mouth
    ball(b, (0, 0, -0.05), 0.24, maw, s=(1.0, 1.0, 0.45))                                         # maw opening upward
    for i in range(16):
        a = i * math.pi / 8; spike(b, (0.25 * math.cos(a), 0.25 * math.sin(a), -0.08), (-math.cos(a) * 0.3, -math.sin(a) * 0.3, 1), 0.11, 0.018, teeth)   # ring of teeth
    for i in range(4):
        a = i * math.pi / 2 + 0.4; ball(b, (0.26 * math.cos(a), 0.26 * math.sin(a), -0.3), 0.03, eye)   # eyes around the head, not on a face
    for s in (-1, 1):
        seg(b, (s * 0.28, 0.1, -2.3), (s * 0.5, 0.05, -1.5), 0.1, 0.085, skin); ball(b, (s * 0.5, 0.05, -1.5), 0.09, skin)
        seg(b, (s * 0.5, 0.05, -1.5), (s * 0.55, 0.0, -0.75), 0.08, 0.065, skin)
        b.add('box', (0.14, 0.07, 0.22), (s * 0.55, 0.0, -0.6), skin, smooth=True)              # palm
        fingers(b, (s * 0.55, 0.0, -0.48), (0, 0, 1), 5, 0.3, 0.016, skin, spread=0.03)          # fingers up through the floor
        for i in range(5): spike(b, (s * 0.55 + (i - 2) * 0.03, 0.0, -0.2), (0, -0.1, 1), 0.07, 0.01, nail, seg_n=4)

# ============================== THE DRIFTER ==============================
def build_drifter(b):
    bell = M('v7_dr_bell', (0.5, 0.7, 0.8), rough=0.1, alpha=0.35); core = M('v7_dr_core_eye', (0.6, 0.9, 1.0), emit=(0.5, 0.9, 1.0), estr=3.0, rough=0.2)
    vein = M('v7_dr_vein', (0.3, 0.6, 0.8), emit=(0.2, 0.5, 0.8), estr=0.8, rough=0.3, alpha=0.7); bead = M('v7_dr_bead', (0.4, 0.7, 0.9), rough=0.2, alpha=0.6)
    ball(b, (0, 0, 0.95), 0.42, bell, s=(1.0, 1.0, 0.8))                                          # bell
    ball(b, (0, 0, 0.75), 0.36, bell, s=(1.0, 1.0, 0.35))                                         # skirt
    ball(b, (0, 0, 0.98), 0.14, core)                                                              # core
    for i in range(4): ball(b, (0.08 * math.cos(i * 1.57), 0.08 * math.sin(i * 1.57), 0.9), 0.05, core, seg_n=8)   # gonads glowing
    for i in range(8):
        a = i * math.pi / 4; seg(b, (0, 0, 1.25), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.72), 0.012, 0.02, vein)   # radial veins
    for i in range(9):
        a = i * 2 * math.pi / 9; dx, dy = math.sin(a) * 0.25, math.cos(a) * 0.25
        seg(b, (dx, dy, 0.6), (dx * 1.4, dy * 1.4, 0.0), 0.02, 0.006, vein)
        for j in range(4): ball(b, (dx * (1 + 0.1 * j), dy * (1 + 0.1 * j), 0.5 - j * 0.14), 0.02, bead, seg_n=6)
    for i in range(4): seg(b, (0.05 * (i - 1.5), 0.05, 0.7), (0.1 * (i - 1.5), 0.1, 0.1), 0.03, 0.01, bead)   # oral arms, frilled

# ============================== THE SWARM ==============================
def build_swarm(b):
    core = M('v7_sw_core', (0.05, 0.04, 0.03), rough=0.8); gnat = M('v7_sw_gnat', (0.08, 0.07, 0.05), rough=0.7); big = M('v7_sw_big', (0.12, 0.1, 0.06), rough=0.6); eye = M('v7_sw_eye', (0.8, 0.2, 0.1), emit=(0.9, 0.2, 0.05), estr=2.0, rough=0.3)
    ball(b, (0, 0, 1.1), 0.22, core, s=(1.0, 1.0, 0.9), seg_n=10)                                 # dense core (a body underneath?)
    for i in range(70):
        r = 0.3 + 0.35 * random.random(); th = random.random() * 6.283; ph = random.random() * 3.14
        p = (r * math.sin(ph) * math.cos(th), r * math.sin(ph) * math.sin(th), 1.1 + r * math.cos(ph) * 0.8)
        b.add('ico', (0.04, 0.025, 0.02), p, gnat, rot=(random.random() * 180, random.random() * 180, 0))
    for p in ((0.25, 0, 1.3), (-0.2, 0.2, 1.2), (0, -0.25, 1.4)):                                 # three big ones on the bones
        ball(b, p, 0.07, big, s=(1.0, 1.4, 0.7), seg_n=8); ball(b, (p[0], p[1] - 0.09, p[2] + 0.02), 0.02, eye, seg_n=6)
        for s in (-1, 1): b.add('box', (0.14, 0.05, 0.004), (p[0] + s * 0.1, p[1], p[2] + 0.04), gnat, rot=(0, 0, s * 25))

# ============================== THE TWIN ==============================
def build_twin(b):
    suit = M('v7_tw_suit', (0.85, 0.64, 0.25), rough=0.7); strip = M('v7_tw_strip', (0.8, 0.8, 0.75), rough=0.2, metal=0.3); tag = M('v7_tw_tag', (0.9, 0.9, 0.85), rough=0.6)
    skin = M('v7_tw_skin', (0.78, 0.7, 0.64), rough=0.45); seam = M('v7_tw_seam', (0.35, 0.12, 0.12), rough=0.4); hair = M('v7_tw_hair', (0.2, 0.14, 0.1), rough=0.6); boot = M('v7_tw_boot', (0.08, 0.08, 0.08), rough=0.5)
    eye = M('v7_tw_eye', (0.2, 0.2, 0.22), rough=0.3); white = M('v7_tw_white_eye', (0.9, 0.9, 0.9), rough=0.3)
    bn = bones_of('twin')
    def hands(b, s, p, d): fingers(b, p, (0, -0.1, -1), 5, 0.1, 0.011, skin, spread=0.02)
    human(b, bn, skin, suit, hands, head_r=0.125, head_s=(0.95, 1.0, 1.2), fat=1.05)
    for z in (1.5, 1.2): b.add('box', (0.46, 0.3, 0.03), (0, 0.0, z), strip, smooth=True)          # reflective strips (chest, waist)
    for s in (-1, 1):
        b.add('box', (0.04, 0.15, 0.03), (s * 0.32, 0.0, 1.3), strip)                            # arm strips
        f = bn['shin.' + ('L' if s > 0 else 'R')][1]; b.add('box', (0.12, 0.3, 0.14), (f[0], f[1] - 0.08, 0.1), boot, smooth=True)   # boots
        ball(b, (s * 0.04, -0.115, 1.98), 0.018, white); ball(b, (s * 0.04, -0.13, 1.98), 0.008, eye)
    b.add('box', (0.1, 0.01, 0.05), (0.14, -0.14, 1.55), tag)                                     # name tag... blank
    ball(b, (0, 0.02, 2.05), 0.125, hair, s=(1.0, 1.0, 0.7)); b.add('box', (0.22, 0.14, 0.03), (0, -0.05, 2.1), hair, smooth=True)
    seg(b, (-0.1, -0.12, 2.06), (0.1, -0.12, 1.9), 0.006, 0.004, seam)                           # the seam across the face
    seg(b, (0, -0.1, 1.86), (0, -0.05, 1.7), 0.006, 0.005, seam)                                   # and down the throat
    b.add('box', (0.06, 0.01, 0.012), (0, -0.125, 1.92), seam)                                     # mouth, too straight

BUILD = {'lighteater': (build_lighteater, 2, 0.04), 'window': (build_window, 2, 0.02), 'stack': (build_stack, 0, 0.0), 'mourner': (build_mourner, 2, 0.02),
         'hanger': (build_hanger, 2, 0.04), 'collector': (build_collector, 2, 0.03), 'sleeper': (build_sleeper, 2, 0.06), 'mimic': (build_mimic, 1, 0.015),
         'burrower': (build_burrower, 2, 0.04), 'drifter': (build_drifter, 2, 0.0), 'swarm': (build_swarm, 0, 0.0), 'twin': (build_twin, 2, 0.015)}
which7 = _w7 if _w7 is not None else list(BUILD)
for w in which7:
    fn, lv, dp = BUILD[w]; rebuild(w, fn, levels=lv, disp=dp)
print('DONE v7', which7)
