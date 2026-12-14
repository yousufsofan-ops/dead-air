# THE STACK - a heap of salvage that is alive. Slatted crate with loot piled on its roof: dented flight case, camera, cable coil, tins, a brass lamp.
# How it opens is dictated by the clips: the `lid` bone swings its front edge 55 deg DOWN into the crate (it never lifts). So the roof and the
# loot stay put (weighted to `crate`) and the `lid` bone carries what falls away: the upper three front slats and, tucked flat under the roof,
# the back of the throat with two mismatched eyes and the tongue. They drop like a jaw and the whole front of the crate becomes a mouth.
# Arms and legs are scaled to nothing in idle by their bones; the crate never rises in the clips, so the legs show as knees at the corners.
import math
from mathutils import Vector
from cr_lib import *

C = 0.44                                             # crate half size (outer face of the slats)
BANDS = [(0.09, 0.24), (0.26, 0.41), (0.43, 0.58), (0.6, 0.75)]

def build(K):
    s = K.S(); J = K.J; M = K.M
    wood = M('wood', (0.56, 0.44, 0.3), rough=0.9); wood2 = M('wood_dark', (0.38, 0.29, 0.19), rough=0.95); dark = M('dark', (0.03, 0.025, 0.02), rough=1.0)
    alu = M('alu', (0.66, 0.68, 0.7), rough=0.4, metal=0.7); steel = M('steel', (0.36, 0.37, 0.4), rough=0.4, metal=0.8); rubber = M('rubber', (0.07, 0.07, 0.08), rough=0.8)
    cam = M('camera', (0.1, 0.1, 0.11), rough=0.5); tin = M('tin', (0.66, 0.65, 0.6), rough=0.35, metal=0.7); label = M('label', (0.62, 0.22, 0.14), rough=0.7)
    brass = M('brass', (0.86, 0.66, 0.28), rough=0.35, metal=0.7); glass = M('glass', (0.75, 0.85, 0.8), rough=0.1, alpha=0.35); olive = M('olive', (0.3, 0.34, 0.2), rough=0.6, metal=0.3)
    flesh = M('flesh', (0.74, 0.22, 0.22), rough=0.3); gum = M('gum', (0.84, 0.4, 0.4), rough=0.3); tongue = M('tongue', (0.8, 0.3, 0.36), rough=0.3); teeth = M('teeth', (0.9, 0.86, 0.68), rough=0.3)
    skin = M('skin', (0.7, 0.56, 0.5), rough=0.6); bone = M('bone', (0.84, 0.78, 0.64), rough=0.5); claw = M('claw', (0.16, 0.13, 0.11), rough=0.4)
    eye1 = M('glow_eye', (1.0, 0.82, 0.3), emit=(1.0, 0.75, 0.2), estr=4.0); eye2 = M('glow_eye2', (0.8, 1.0, 0.85), emit=(0.6, 1.0, 0.75), estr=3.0)
    CR = 'crate'; LD = 'lid'
    def plank(a, b, hw, ht, upv, wd, m=wood, seed=0.0, rings=5):
        a = Vector(a); b = Vector(b); rr = []
        for i in range(rings):
            t = i / (rings - 1); h = noise.noise(Vector((seed * 3.1 + i * 1.7, seed, 0.3)))
            rr.append((a.lerp(b, t) + Vector(upv) * h * 0.003, hw * (1 + 0.03 * h), ht, wd, 20))
        s.sweep(rr, m, n=8, caps=(0.001, 0.001), up=upv, smooth=False)
    def lathe(base, prof, m, wd=CR, n=10): s.tube([((base[0], base[1], base[2] + z), r, r, wd) for z, r in prof], m, n=n, ax='z', caps=(0.001, 0.001))
    # ================= the crate =================
    for i, (z0, z1) in enumerate(BANDS):
        z = (z0 + z1) / 2; hh = (z1 - z0) / 2; o = 0.004 * math.sin(i * 1.9)
        plank((-C, -C + 0.015, z), (C, -C + 0.015, z + o), 0.015, hh, (0, 0, 1), CR if i == 0 else LD, seed=1 + i)                  # front: the bottom slat is the lip, the rest fall away
        plank((-C, C - 0.015, z + o), (C, C - 0.015, z), 0.015, hh, (0, 0, 1), CR, seed=6 + i)
        for sx in (1, -1): plank((sx * (C - 0.015), -C, z - o * sx), (sx * (C - 0.015), C, z), 0.015, hh, (0, 0, 1), CR, seed=11 + i + sx)
    for sx in (1, -1):
        for sy in (1, -1): s.box((0.072, 0.072, 0.72), (sx * (C - 0.031), sy * (C - 0.031), 0.42), wood2, CR, bev=0.006)             # corner posts
        s.box((0.008, 0.8, 0.68), (sx * 0.404, 0, 0.42), dark, CR, bev=0)                                                          # black behind the slat gaps
        s.box((0.09, 2 * C, 0.06), (sx * 0.28, 0, 0.045), wood2, CR, bev=0.006)                                                    # battens underneath
    s.box((0.8, 0.008, 0.68), (0, 0.404, 0.42), dark, CR, bev=0); s.box((0.8, 0.008, 0.175), (0, -0.404, 0.167), dark, CR, bev=0)
    s.box((0.8, 0.008, 0.5), (0, -0.404, 0.505), dark, LD, bev=0)
    s.box((0.82, 0.82, 0.03), (0, 0, 0.082), wood2, CR, bev=0)
    # roof: five boards and two battens; it never opens
    s.box((0.86, 0.86, 0.01), (0, 0, 0.779), dark, CR, bev=0)
    for i in range(5):
        y = -0.36 + i * 0.18; sk = 0.02 if i == 3 else 0.0
        plank((-C - 0.02, y - sk, 0.807), (C + 0.02, y + sk, 0.807 + (0.008 if i == 3 else 0)), 0.086, 0.022, (0, 0, 1), CR, seed=20 + i)
    for sx in (1, -1): plank((sx * 0.33, -C - 0.02, 0.84), (sx * 0.33, C + 0.02, 0.84), 0.04, 0.012, (0, 0, 1), CR, m=wood2, seed=30 + sx)
    TOP = 0.829
    # ================= the loot on top =================
    # dented flight case
    ca = math.radians(14); cd = Vector((math.cos(ca), math.sin(ca), 0)); cc = Vector((-0.13, 0.1, TOP + 0.092)); cn = Vector((-cd.y, cd.x, 0))
    CS = [(-0.215, 0.152, 0.09, 0), (-0.2, 0.158, 0.096, 0), (-0.185, 0.15, 0.088, 0), (-0.02, 0.15, 0.088, 0), (-0.005, 0.158, 0.096, 0), (0.01, 0.15, 0.088, 0), (0.07, 0.15, 0.07, -0.018), (0.12, 0.15, 0.076, -0.012),
          (0.185, 0.15, 0.088, 0), (0.2, 0.158, 0.096, 0), (0.215, 0.152, 0.09, 0)]
    s.sweep([(cc + cd * t + Vector((0, 0, dz)), ra, rb, CR, 12) for t, ra, rb, dz in CS], alu, n=12, caps=(0.004, 0.004))
    for t in (-0.2, 0.2):
        for a in (1, -1):
            for b in (1, -1): s.sph((0.045, 0.045, 0.045), cc + cd * t + cn * (a * 0.14) + Vector((0, 0, b * 0.078)), steel, CR, seed_ := 6) if False else s.sph((0.045, 0.045, 0.045), cc + cd * t + cn * (a * 0.14) + Vector((0, 0, b * 0.078)), steel, CR, seg=6)
    fr = cc - cn * 0.156                                                                                                            # front face: handle and two latches
    s.sweep([(fr + cd * -0.06, 0.008, 0.008, CR), (fr + cd * -0.055 - cn * 0.03 + Vector((0, 0, -0.02)), 0.008, 0.008, CR), (fr + cd * 0.055 - cn * 0.03 + Vector((0, 0, -0.02)), 0.008, 0.008, CR), (fr + cd * 0.06, 0.008, 0.008, CR)], rubber, n=6, caps=(None, None))
    for t in (-0.14, 0.14): s.box((0.035, 0.012, 0.05), fr + cd * t - cn * 0.003 + Vector((0, 0, 0.01)), steel, CR, rot=(0, 0, 14), bev=0.003)
    # camera on the case
    ky = -28; kr = math.radians(ky); kf = Vector((math.sin(kr), -math.cos(kr), 0)); kc = Vector((-0.2, 0.08, TOP + 0.184 + 0.05))
    s.box((0.15, 0.065, 0.095), kc, cam, CR, rot=(0, 0, ky), bev=0.006); s.box((0.152, 0.067, 0.022), kc + Vector((0, 0, 0.04)), steel, CR, rot=(0, 0, ky), bev=0.004)
    s.box((0.05, 0.05, 0.03), kc + Vector((0, 0, 0.06)), cam, CR, rot=(0, 0, ky), bev=0.004)                                         # prism hump
    s.cyl((0.078, 0.078, 0.07), kc + kf * 0.065, cam, CR, seg=10, rot=(90, 0, ky)); s.cyl((0.085, 0.085, 0.014), kc + kf * 0.1, steel, CR, seg=10, rot=(90, 0, ky))
    s.sph((0.06, 0.06, 0.02), kc + kf * 0.102, dark, CR, seg=8, rot=(90, 0, ky)); s.cyl((0.016, 0.016, 0.012), kc + Vector((0.05 * math.cos(kr), 0.05 * math.sin(kr), 0.057)), steel, CR, seg=6)
    st = [kc + Vector((0.07 * math.cos(kr), 0.07 * math.sin(kr), 0.03)), kc + Vector((0.16, -0.02, -0.02)), Vector((0.02, 0.0, TOP + 0.19)), Vector((0.12, 0.12, TOP + 0.03)), Vector((0.04, 0.3, TOP + 0.02)), Vector((-0.2, 0.33, TOP + 0.02)), kc + Vector((-0.07 * math.cos(kr), -0.07 * math.sin(kr) + 0.02, 0.03))]
    s.sweep([(p, 0.012, 0.004, CR) for p in st], rubber, n=6, caps=(None, None))                                                    # strap
    # coil of cable, one end trailing down over the mouth
    cz = TOP + 0.02; cx, cy = 0.21, -0.2; rr = []
    for k in range(0, 3 * 14 + 1):
        a = 2 * math.pi * k / 14; r = 0.125 + 0.014 * math.sin(k * 0.9) + 0.004 * k / 14
        rr.append(((cx + math.cos(a) * r, cy + math.sin(a) * r, cz + 0.013 * k / 14 + 0.006 * math.sin(k * 1.3)), 0.014, 0.014, CR))
    s.sweep(rr, rubber, n=6, caps=('round', None))
    last = Vector(rr[-1][0])
    s.sweep([(last, 0.014, 0.014, CR), ((0.33, -0.36, TOP + 0.05), 0.014, 0.014, CR), ((0.31, -C - 0.03, TOP + 0.01), 0.014, 0.014, CR), ((0.3, -C - 0.045, 0.68), 0.014, 0.014, CR), ((0.31, -C - 0.035, 0.52), 0.014, 0.014, CR), ((0.3, -C - 0.03, 0.44), 0.014, 0.014, CR)], rubber, n=6, caps=(None, None))
    s.cyl((0.036, 0.036, 0.07), (0.3, -C - 0.03, 0.4), steel, CR, seg=8); s.cyl((0.012, 0.012, 0.03), (0.3, -C - 0.03, 0.355), brass, CR, seg=6)   # plug
    # tins
    def can(p, rot=(0, 0, 0), d=0.085, h=0.115, lab=label):
        s.cyl((d, d, h), p, tin, CR, seg=10, rot=rot); s.cyl((d * 1.03, d * 1.03, h * 0.62), p, lab, CR, seg=10, rot=rot)
        ax = Vector((0, 0, 1)); ax.rotate(Euler([math.radians(a) for a in rot]))
        for e in (1, -1): s.cyl((d * 1.07, d * 1.07, 0.008), Vector(p) + ax * (e * h * 0.5), tin, CR, seg=10, rot=rot)
    can((-0.33, -0.31, TOP + 0.058)); can((0.0, -0.34, TOP + 0.043), rot=(0, 90, 12), lab=olive); can((-0.21, -0.25, TOP + 0.058), d=0.075, h=0.1)
    can((-0.58, -0.34, 0.058), lab=olive); can((-0.62, -0.15, 0.043), rot=(0, 90, 70)); can((-0.55, -0.52, 0.05), d=0.075, h=0.1)
    # brass hurricane lamp on the back corner
    lb = (0.27, 0.27, TOP)
    lathe(lb, [(0.0, 0.066), (0.012, 0.07), (0.028, 0.05), (0.04, 0.036), (0.05, 0.062), (0.075, 0.076), (0.1, 0.062), (0.112, 0.032), (0.13, 0.03), (0.134, 0.04), (0.146, 0.04)], brass)
    lathe(lb, [(0.146, 0.036), (0.175, 0.054), (0.215, 0.052), (0.255, 0.032), (0.275, 0.03)], glass)
    lathe(lb, [(0.275, 0.042), (0.29, 0.045), (0.305, 0.024), (0.325, 0.014), (0.335, 0.02)], brass)
    s.cyl((0.012, 0.012, 0.05), (lb[0], lb[1], TOP + 0.17), dark, CR, seg=6)                                                         # wick
    for e in (1, -1): s.sweep([((lb[0] + e * 0.066, lb[1], TOP + 0.1), 0.004, 0.004, CR), ((lb[0] + e * 0.07, lb[1], TOP + 0.2), 0.004, 0.004, CR), ((lb[0] + e * 0.046, lb[1], TOP + 0.285), 0.004, 0.004, CR)], steel, n=5)
    s.sweep([((lb[0] - 0.068, lb[1], TOP + 0.2), 0.004, 0.004, CR), ((lb[0] - 0.075, lb[1] + 0.02, TOP + 0.31), 0.004, 0.004, CR), ((lb[0], lb[1] + 0.035, TOP + 0.385), 0.004, 0.004, CR), ((lb[0] + 0.075, lb[1] + 0.02, TOP + 0.31), 0.004, 0.004, CR), ((lb[0] + 0.068, lb[1], TOP + 0.2), 0.004, 0.004, CR)], steel, n=5)
    # an ammo box on the floor against the back corner
    s.box((0.26, 0.15, 0.17), (0.6, 0.33, 0.086), olive, CR, rot=(0, 0, -18), bev=0.008); s.box((0.27, 0.16, 0.02), (0.6, 0.33, 0.178), olive, CR, rot=(0, 0, -18), bev=0.004)
    s.sweep([((0.55, 0.345, 0.19), 0.006, 0.006, CR), ((0.56, 0.342, 0.215), 0.006, 0.006, CR), ((0.64, 0.316, 0.215), 0.006, 0.006, CR), ((0.65, 0.313, 0.19), 0.006, 0.006, CR)], steel, n=5)
    # ================= the mouth (hidden until the front falls away) =================
    ZC = 0.43
    s.tube([((0, 0.372, ZC), 0.355, 0.3, CR, 6), ((0, 0.25, ZC), 0.368, 0.31, CR, 8), ((0, 0.05, ZC), 0.372, 0.312, CR, 8), ((0, -0.15, ZC), 0.372, 0.312, CR, 8), ((0, -0.3, ZC), 0.37, 0.31, CR, 8), ((0, -0.388, ZC), 0.366, 0.306, CR, 8),
            ((0, -0.394, ZC), 0.397, 0.338, CR, 10), ((0, 0.398, ZC), 0.397, 0.338, CR, 10)], flesh, n=24, ax='y', caps=(0.03, 0.002))
    FL = ZC - 0.31; CL = ZC + 0.31                                                                                                  # mouth floor, mouth ceiling
    s.sweep([((-0.34, -0.355, FL + 0.01), 0.04, 0.04, CR), ((-0.17, -0.36, FL + 0.02), 0.045, 0.048, CR), ((0.0, -0.362, FL + 0.016), 0.042, 0.044, CR), ((0.17, -0.36, FL + 0.022), 0.046, 0.05, CR), ((0.34, -0.355, FL + 0.01), 0.04, 0.04, CR)], gum, n=8)   # lower gum
    s.sweep([((-0.34, -0.36, CL - 0.006), 0.036, 0.034, CR), ((-0.15, -0.365, CL - 0.012), 0.04, 0.04, CR), ((0.05, -0.365, CL - 0.008), 0.038, 0.036, CR), ((0.2, -0.365, CL - 0.014), 0.04, 0.042, CR), ((0.34, -0.36, CL - 0.006), 0.036, 0.034, CR)], gum, n=8)  # upper gum
    for i in range(12):                                                                                                             # lower teeth: behind the lip slat
        x = -0.33 + i * 0.06; h = noise.noise(Vector((i * 2.9, 1.0, 5.0))); ln = 0.14 + 0.07 * h + (0.06 if i in (2, 9) else 0)
        s.spike((x, -0.365, FL + 0.03), (x + 0.02 * h, -0.372, FL + 0.03 + ln), 0.022 + 0.005 * h, teeth, CR, n=5, bend=(0, 0.012, 0))
    for i in range(13):                                                                                                             # upper teeth
        x = -0.335 + i * 0.056; h = noise.noise(Vector((i * 3.7, 7.0, 2.0))); ln = 0.13 + 0.08 * h + (0.07 if i in (3, 10) else 0)
        if i == 6: ln = 0.05                                                                                                        # one snapped off
        s.spike((x, -0.368, CL - 0.03), (x + 0.02 * h, -0.376, CL - 0.03 - ln), 0.021 + 0.005 * h, teeth, CR, n=5, bend=(0, 0.012, 0))
    for sx in (1, -1):                                                                                                              # a few more down each side
        for i in range(4):
            y = -0.27 + i * 0.1; h = noise.noise(Vector((i * 1.7, sx * 3.0, 8.0)))
            s.spike((sx * 0.35, y, CL - 0.02), (sx * 0.335, y, CL - 0.11 - 0.04 * h), 0.017, teeth, CR, n=5)
            if i < 3: s.spike((sx * 0.35, y, FL + 0.02), (sx * 0.335, y, FL + 0.1 + 0.04 * h), 0.017, teeth, CR, n=5)
    # ---- on the lid bone: back of the throat (lies flat under the roof, swings down to a ramp), eyes, tongue
    RZ = 0.705
    s.sweep([((0, 0.28, RZ), 0.3, 0.022, LD, 5), ((0, 0.12, RZ), 0.31, 0.028, LD, 4), ((0, -0.05, RZ), 0.3, 0.028, LD, 4), ((0, -0.2, RZ), 0.27, 0.026, LD, 3), ((0, -0.31, RZ), 0.2, 0.022, LD, 2.5)], flesh, n=16, caps=(0.004, 'round'))
    def eyeball(p, d, m, up):
        p = Vector(p); s.sph((d * 1.5, d * 1.5, d * 0.7), p - Vector((0, 0, d * 0.22)), gum, LD, seg=10)                              # swollen socket
        s.sph((d, d, d), p, m, LD, seg=12); s.sph((d * 0.42, d * 0.42, d * 0.3), p + Vector((0.0, -d * 0.1, d * 0.4)), dark, LD, seg=8)   # pupil looks up = out of the mouth once it drops
        for e in (1, -1): s.sweep([(p + Vector((-d * 0.62, e * d * 0.2, d * 0.02)), d * 0.1, d * 0.1, LD), (p + Vector((0, e * d * 0.52, d * 0.2)), d * 0.14, d * 0.14, LD), (p + Vector((d * 0.62, e * d * 0.2, d * 0.02)), d * 0.1, d * 0.1, LD)], gum, n=6)
    eyeball((-0.12, 0.13, RZ + 0.012), 0.125, eye1, 1); eyeball((0.14, 0.03, RZ + 0.02), 0.08, eye2, 1)
    s.sweep([((0.01, -0.02, RZ + 0.02), 0.07, 0.022, LD), ((0.0, -0.12, RZ + 0.028), 0.1, 0.026, LD), ((-0.01, -0.23, RZ + 0.026), 0.105, 0.026, LD), ((-0.02, -0.32, RZ + 0.022), 0.085, 0.022, LD), ((-0.02, -0.37, RZ + 0.016), 0.05, 0.016, LD)], tongue, n=10, caps=(None, 'round'))
    for x, y in ((-0.2, -0.1), (0.21, -0.18), (0.02, 0.2), (0.24, 0.16)):                                                           # ropes of spit, ceiling to throat
        s.sweep([((x, y, CL + 0.004), 0.008, 0.008, CR), ((x, y, (CL + RZ) / 2 + 0.01), 0.004, 0.004, {CR: 0.5, LD: 0.5}), ((x, y, RZ + 0.02), 0.008, 0.008, LD)], gum, n=5, caps=(None, None))
    # ================= arms: long, bony, out through the side slats =================
    for sx, sg in ((1, 'L'), (-1, 'R')):
        AR = 'arm.' + sg; S0 = J[AR][0]; E = Vector((sx * 0.76, 0.07, 0.69)); Wr = Vector((sx * 0.97, -0.37, 0.36)); d1 = (E - S0).normalized(); d2 = (Wr - E).normalized()
        s.sweep([(S0 - d1 * 0.03, 0.05, 0.05, AR), (S0 + d1 * 0.07, 0.062, 0.058, AR), (S0.lerp(E, 0.4), 0.036, 0.04, AR), (S0.lerp(E, 0.8), 0.03, 0.032, AR), (E - d1 * 0.03, 0.048, 0.05, AR)], skin, n=8, caps=(None, 'round'))
        s.sph((0.115, 0.1, 0.11), E + Vector((sx * 0.01, 0.02, 0.02)), bone, AR, seg=8)                                              # elbow: bare bone
        s.spike(E, E + Vector((sx * 0.04, 0.1, 0.07)), 0.03, bone, AR, n=5)
        s.sweep([(E + d2 * 0.02, 0.045, 0.04, AR), (E.lerp(Wr, 0.3), 0.04, 0.03, AR), (E.lerp(Wr, 0.7), 0.03, 0.024, AR), (Wr - d2 * 0.03, 0.036, 0.026, AR), (Wr, 0.042, 0.03, AR)], skin, n=8, caps=('round', 'round'))
        for o in (0.018, -0.018):                                                                                                   # the two forearm bones standing out of the skin
            s.sweep([(E.lerp(Wr, 0.12) + Vector((0, 0, o * 1.6)), 0.014, 0.014, AR), (E.lerp(Wr, 0.5) + Vector((sx * o * 0.6, 0, o * 1.4)), 0.012, 0.012, AR), (E.lerp(Wr, 0.92) + Vector((0, 0, o * 1.3)), 0.014, 0.014, AR)], bone, n=5)
        hand(s, Wr, (sx * 0.12, -0.72, -0.62), 0.125, skin, AR, nail=claw, fingers=4, spread=30, curl=(0, 0.1, -0.5), thumb=True, palm_up=(sx * 0.3, -0.5, 0.8), claw=0.55)
    # ================= legs: thigh out through the corner to a high knee, shin down through the floor =================
    for i in range(4):
        LG = 'leg%d' % i; h0, tl = J[LG]; sx = 1 if h0.x > 0 else -1; sy = 1 if h0.y > 0 else -1
        kn = Vector((sx * 0.6, sy * 0.6, 0.35)); st0 = Vector((sx * 0.37, sy * 0.37, 0.23)); an = Vector((sx * 0.57, sy * 0.57, 0.0)); ft = Vector((sx * 0.5, sy * 0.5, -0.31)); d1 = (kn - st0).normalized(); d2 = (an - kn).normalized()
        s.sweep([(st0, 0.085, 0.085, LG), (st0.lerp(kn, 0.35), 0.092, 0.1, LG), (st0.lerp(kn, 0.75), 0.07, 0.076, LG), (kn - d1 * 0.02, 0.066, 0.07, LG)], skin, n=9, caps=(None, 'round'), up=(0, 0, 1))
        s.sph((0.15, 0.15, 0.14), kn + Vector((sx * 0.012, sy * 0.012, 0.02)), bone, LG, seg=8)                                      # kneecap
        s.sweep([(kn + d2 * 0.03, 0.062, 0.066, LG), (kn.lerp(an, 0.35), 0.064, 0.074, LG), (kn.lerp(an, 0.8), 0.04, 0.044, LG), (an, 0.038, 0.04, LG), (an.lerp(ft, 0.6), 0.034, 0.036, LG), (ft, 0.05, 0.05, LG)], skin, n=9, caps=('round', 'round'), up=(sx, sy, 0))
        s.sweep([(kn.lerp(an, 0.1) + Vector((sx * 0.045, sy * 0.045, 0)), 0.014, 0.014, LG), (kn.lerp(an, 0.5) + Vector((sx * 0.04, sy * 0.04, 0)), 0.012, 0.012, LG), (an + Vector((sx * 0.028, sy * 0.028, 0)), 0.012, 0.012, LG)], bone, n=5)   # shin bone ridge
        for k in (-1, 0, 1):                                                                                                        # three-toed foot (only seen if the crate is ever lifted)
            td = Vector((sx * 0.7 + k * -sy * 0.5, sy * 0.7 + k * sx * 0.5, -0.25)).normalized()
            s.sweep([(ft, 0.026, 0.024, LG), (ft + td * 0.07 + Vector((0, 0, 0.01)), 0.022, 0.02, LG), (ft + td * 0.12, 0.016, 0.015, LG)], skin, n=6, caps=(None, 'round'))
            s.spike(ft + td * 0.11, ft + td * 0.18 + Vector((0, 0, -0.03)), 0.012, claw, LG, n=5)
    s.rough(0.009, 8.0, mats=[flesh, gum, tongue]); s.rough(0.005, 12.0, mats=[skin])
    IN = 3.6                                              # the mouth is baked shut (AO floor 0.22): paint multiplies it back up
    def paint(co, no, mn):
        if mn in ('wood', 'wood_dark'):
            roof = co.z > 0.78; side = abs(no.x) > 0.75 and not roof
            band = int((co.y + 0.45) / 0.18) + 20 if roof else sum(1 for b in BANDS if co.z > b[1] + 0.01)
            tone = 0.72 + 0.28 * (noise.noise(Vector((band * 3.7 + (5.0 if side else 0.0) + (9.0 if co.y > 0 else 0.0) + (2.0 if co.x > 0 else 0.0), 0.2, 0.7))) * 1.5 + 0.5)
            g = 0.78 + 0.22 * (noise.noise(Vector(((co.y if side else co.x) * 2.5, co.z * 30.0, 0.0 if side else co.y * 26.0))) + 0.5); st_ = fade(mottle(co, 4.0, 0, 1, 9), 0.6, 0.85)   # damp stains
            dirt = 0.62 + 0.38 * fade(co.z, 0.0, 0.25); t = max(0.5, min(1.05, tone)) * g * dirt * (1 - 0.3 * st_)
            return (t, t * 0.97, t * 0.93)
        if mn in ('flesh', 'gum', 'tongue'):
            g = mottle(co, 12.0, 0.7, 1.0) * mottle(co, 4.5, 0.8, 1.0, 3) * IN
            if mn == 'flesh' and co.z < 0.69: g *= 0.3 + 0.7 * fade(co.y, 0.36, -0.25)                                               # darker toward the back of the box
            if mn == 'tongue': g *= 1 - 0.3 * (1 - fade(abs(co.x + 0.005), 0.0, 0.02))
            return (g, g * 0.88, g * 0.88)
        if mn == 'teeth':
            root = min(fade(co.z, FL + 0.03, FL + 0.1), fade(co.z, CL - 0.03, CL - 0.1)); return (IN * (0.68 + 0.32 * root), IN * (0.54 + 0.46 * root), IN * (0.36 + 0.64 * root))
        if mn == 'skin':
            g = mottle(co, 9.0, 0.68, 1.0); v = 1 - fade(abs(noise.noise(co * 12.0 + Vector((3, 1, 4)))), 0.0, 0.05); red = fade(mottle(co, 3.5, 0, 1, 6), 0.6, 0.8)
            return (g * (1 - 0.25 * v), g * (1 - 0.3 * v) * (1 - 0.35 * red), g * (1 - 0.2 * v) * (1 - 0.4 * red))
        if mn == 'bone': g = mottle(co, 14.0, 0.75, 1.0); return (g, g * 0.95, g * 0.85)
        if mn in ('alu', 'steel', 'tin'):
            g = mottle(co, 18.0, 0.7, 1.0); sc = 1 - 0.3 * (1 - fade(abs(noise.noise(Vector((co.x * 40.0, co.y * 5.0, co.z * 40.0)))), 0.0, 0.08)); rust = fade(mottle(co, 6.0, 0, 1, 4), 0.62, 0.85) * (0.6 if mn == 'alu' else 1.0)
            return (g * sc * (1 - 0.2 * rust), g * sc * (1 - 0.5 * rust), g * sc * (1 - 0.7 * rust))
        if mn == 'brass': g = mottle(co, 16.0, 0.62, 1.0); t = fade(mottle(co, 7.0, 0, 1, 5), 0.55, 0.8); return (g * (1 - 0.5 * t), g * (1 - 0.3 * t), g * (1 - 0.25 * t))
        if mn in ('label', 'olive'): g = mottle(co, 20.0, 0.6, 1.0) * mottle(co, 6.0, 0.75, 1.0, 2); return (g, g, g)
        return None
    K.paint = paint
    K.views = [('idle front', 'idle', 77, 12, 16, None, None), ('idle player', 'idle', 77, 35, 38, 4.2, (0, 0, 0.55)), ('loot', 'idle', 77, 25, 42, 1.9, (0, 0, 0.95)), ('maw', 'reveal', 20, 0, 14, 2.7, (0, -0.45, 0.5)),
               ('maw above', 'reveal', 20, 15, 40, 3.2, (0, -0.4, 0.5)), ('run side', 'run', 6, 90, 8, None, None)]
    return s
