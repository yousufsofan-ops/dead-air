# THE MIMIC - a brass-bound strongbox on two skids. Shut, it is a chest: plank walls, barrel lid, straps, rivets, padlock, drop handles.
# The lid is the upper jaw: wet palate and a horseshoe of teeth; the box is the lower jaw: gum rim, fangs, tongue, one orange eye down the throat.
# Six crab legs fold up against the sides when it sits and stab down when it stands.
import math
from mathutils import Vector
from cr_lib import *

W, D, Z0, ZS = 0.34, 0.29, 0.1, 0.5            # half width, half depth, underside of the box, lid seam
LA, LB = 0.302, 0.2                            # barrel lid: half depth, rise

def arch(s, outer, inner, x0, x1, m_out, m_in, m_rim, wd, smooth=False):
    """closed thick shell extruded along x: outer and inner are equal-length lists of (y, z)"""
    bm = s.bm; k = len(outer); V4 = []
    for x in (x0, x1):
        for arc in (outer, inner):
            vs = [bm.verts.new((x, y, z)) for y, z in arc]
            for v in vs: s.w(v, wd)
            V4.append(vs)
    o0, i0, o1, i1 = V4
    def F(vs, m, sm):
        f = bm.faces.new(vs); f.material_index = s.mi(m); f.smooth = sm
    for j in range(k - 1):
        F((o0[j], o0[j + 1], o1[j + 1], o1[j]), m_out, smooth); F((i0[j + 1], i0[j], i1[j], i1[j + 1]), m_in, smooth)
        F((o0[j + 1], o0[j], i0[j], i0[j + 1]), m_rim, False); F((o1[j], o1[j + 1], i1[j + 1], i1[j]), m_rim, False)
    F((o0[0], o1[0], i1[0], i0[0]), m_rim, False); F((o1[k - 1], o0[k - 1], i0[k - 1], i1[k - 1]), m_rim, False)

def prism(s, loop, x0, x1, m, wd):
    """closed extruded convex polygon; loop = [(y, z), ...]"""
    bm = s.bm; A = [bm.verts.new((x0, y, z)) for y, z in loop]; B = [bm.verts.new((x1, y, z)) for y, z in loop]; n = len(loop)
    for v in A + B: s.w(v, wd)
    fs = [bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])) for j in range(n)] + [bm.faces.new(A[::-1]), bm.faces.new(B)]
    for f in fs: f.material_index = s.mi(m); f.smooth = False

def build(K):
    s = K.S(); J = K.J; M = K.M
    wood = M('wood', (0.4, 0.255, 0.135), rough=0.8); wood2 = M('wood_dark', (0.25, 0.16, 0.09), rough=0.9); brass = M('brass', (0.86, 0.68, 0.3), rough=0.35, metal=0.7)
    iron = M('iron', (0.24, 0.24, 0.26), rough=0.45, metal=0.7); flesh = M('flesh', (0.72, 0.2, 0.2), rough=0.3); gum = M('gum', (0.82, 0.36, 0.36), rough=0.3)
    tongue = M('tongue', (0.78, 0.3, 0.34), rough=0.3); teeth = M('teeth', (0.93, 0.88, 0.72), rough=0.3); dark = M('dark', (0.03, 0.02, 0.02), rough=1.0)
    eye = M('glow_eye', (1.0, 0.5, 0.12), emit=(1.0, 0.42, 0.06), estr=4.0); chit = M('chitin', (0.12, 0.09, 0.075), rough=0.4, metal=0.15); joint = M('joint', (0.3, 0.2, 0.15), rough=0.5)
    BD = 'body'; LD = 'lid'
    def plank(a, b, hw, ht, upv, wd, m=wood, seed=0.0, rings=5):
        """one hewn board from a to b: hw = half width across `upv`, ht = half thickness along `upv`"""
        a = Vector(a); b = Vector(b); rr = []
        for i in range(rings):
            t = i / (rings - 1); h = noise.noise(Vector((seed * 3.1 + i * 1.7, seed, 0.3)))
            rr.append((a.lerp(b, t) + Vector(upv) * h * 0.002, hw * (1 + 0.025 * h), ht, wd, 20))
        s.sweep(rr, m, n=8, caps=(0.001, 0.001), up=upv, smooth=False)
    def rivet(p, n, wd, r=0.011, m=brass):
        p = Vector(p); n = Vector(n); s.sweep([(p - n * 0.004, r, r, wd), (p + n * 0.004, r * 0.85, r * 0.85, wd)], m, n=6, caps=(None, 0.005))
    # ================= the box (lower jaw) =================
    PH = (ZS - Z0) / 3
    for i in range(3):                                                                    # three boards a side, staggered a hair in and out
        z = Z0 + PH * (i + 0.5); o = 0.003 * math.sin(i * 2.4)
        plank((-W, -D + 0.015 + o, z), (W, -D + 0.015 + o, z), 0.015, PH / 2 - 0.002, (0, 0, 1), BD, seed=1 + i)
        plank((-W, D - 0.015 - o, z), (W, D - 0.015 - o, z), 0.015, PH / 2 - 0.002, (0, 0, 1), BD, seed=5 + i)
        for sx in (1, -1): plank((sx * (W - 0.015 - o), -D + 0.03, z), (sx * (W - 0.015 - o), D - 0.03, z), 0.015, PH / 2 - 0.002, (0, 0, 1), BD, seed=9 + i + sx)
    s.box((2 * W - 0.05, 2 * D - 0.05, 0.03), (0, 0, Z0 + 0.012), wood2, BD, bev=0)        # floor
    s.box((2 * W - 0.055, 2 * D - 0.055, 0.34), (0, 0, 0.285), dark, BD, bev=0)            # liner behind the board gaps
    for sx in (1, -1): s.box((0.085, 2 * D + 0.03, 0.125), (sx * 0.22, 0, 0.04), wood2, BD, bev=0.008)   # skids it sits on
    for sx in (1, -1):                                                                    # brass corner caps
        for sy in (1, -1):
            for z in (Z0 + 0.03, ZS - 0.045): s.box((0.08, 0.08, 0.08), (sx * (W - 0.0325), sy * (D - 0.0325), z), brass, BD, bev=0.006)
            for z in (Z0 + 0.03, ZS - 0.045):
                s_ = (sx * (W + 0.008), sy * (D - 0.03), z); rivet(s_, (sx, 0, 0), BD, r=0.008); rivet((sx * (W - 0.03), sy * (D + 0.008), z), (0, sy, 0), BD, r=0.008)
    for sx in (1, -1):                                                                    # straps down the front and back, riveted at every board
        for sy in (1, -1):
            s.sweep([((sx * 0.2, sy * (D + 0.004), Z0 + 0.005), 0.03, 0.005, BD, 20), ((sx * 0.2, sy * (D + 0.004), ZS - 0.03), 0.03, 0.005, BD, 20)], brass, n=8, caps=(0.001, 0.001), up=(0, sy, 0), smooth=False)
            for i in range(3): rivet((sx * 0.2, sy * (D + 0.009), Z0 + PH * (i + 0.5)), (0, sy, 0), BD)
    # lock: plate on the box, padlock through a staple; the hasp hangs from the lid
    s.box((0.13, 0.012, 0.15), (0, -D - 0.005, 0.37), brass, BD, bev=0.004)
    for x, z in ((-0.05, 0.43), (0.05, 0.43), (-0.05, 0.31), (0.05, 0.31)): rivet((x, -D - 0.011, z), (0, -1, 0), BD, r=0.007)
    s.box((0.1, 0.045, 0.085), (0, -D - 0.045, 0.325), iron, BD, bev=0.008)                 # padlock body
    sh = [(-0.028, 0.365), (-0.028, 0.4), (-0.016, 0.418), (0.016, 0.418), (0.028, 0.4), (0.028, 0.365)]
    s.sweep([((x, -D - 0.045, z), 0.008, 0.008, BD) for x, z in sh], iron, n=6, caps=(None, None))                                  # shackle
    s.sph((0.022, 0.012, 0.022), (0, -D - 0.068, 0.335), dark, BD, seg=6); s.box((0.008, 0.01, 0.03), (0, -D - 0.067, 0.315), dark, BD, bev=0)   # keyhole
    s.box((0.052, 0.01, 0.15), (0, -D - 0.022, 0.465), brass, LD, bev=0.003)                                                        # hasp
    s.cyl((0.022, 0.022, 0.07), (0, -LA - 0.008, 0.545), brass, LD, seg=6, rot=(0, 90, 0))
    # drop handles high on both ends
    for sx in (1, -1):
        for sy in (1, -1): s.box((0.02, 0.04, 0.045), (sx * (W + 0.008), sy * 0.085, 0.455), brass, BD, bev=0.004)
        hp = [(0.085, 0.455), (0.085, 0.425), (0.06, 0.408), (-0.06, 0.408), (-0.085, 0.425), (-0.085, 0.455)]
        s.sweep([((sx * (W + 0.03 + (0.012 if 0 < i < 5 else 0)), y, z), 0.008, 0.008, BD) for i, (y, z) in enumerate(hp)], iron, n=6, caps=(None, None))
    # hinges on the back
    for sx in (1, -1):
        s.cyl((0.024, 0.024, 0.11), (sx * 0.2, D + 0.012, ZS), brass, BD, seg=6, rot=(0, 90, 0))
        s.box((0.09, 0.008, 0.06), (sx * 0.2, D + 0.006, ZS - 0.04), brass, BD, bev=0.002)
    # ---- inside the box: a thick cup of gum, the throat going down
    s.tube([((0, 0, 0.4), W - 0.028, D - 0.028, BD, 8), ((0, 0, 0.486), W - 0.028, D - 0.028, BD, 8), ((0, 0, 0.492), 0.288, 0.24, BD, 6), ((0, 0, 0.468), 0.245, 0.2, BD, 4),
            ((0, 0.005, 0.4), 0.19, 0.15, BD, 3), ((0, 0.02, 0.31), 0.13, 0.105, BD, 2.5), ((0, 0.03, 0.22), 0.07, 0.06, BD, 2)], flesh, n=20, ax='z', caps=(0.01, 0.03))
    # lower teeth round the rim (none at the hinge), fangs at the front corners
    for i in range(26):
        a = math.radians(-128 + i * 256 / 25); q = 5.0; ca, sa = math.cos(a), math.sin(a)
        x = math.copysign(abs(sa) ** (2 / q), sa) * 0.272; y = -math.copysign(abs(ca) ** (2 / q), ca) * 0.222; h = noise.noise(Vector((i * 2.7, 4.0, 1.0)))
        corner = abs(abs(a) - math.radians(50)) < math.radians(7); ln = (0.13 if corner else 0.075 + 0.03 * h) * (0.6 + 0.4 * fade(y, 0.2, -0.05))
        s.spike((x, y, 0.478), (x * 0.97, y * 0.97, 0.478 + ln), 0.02 if corner else 0.014 + 0.003 * h, teeth, BD, n=5, bend=(x * 0.03, y * 0.03, 0))
    # tongue, lolling a little to one side
    s.sweep([((0.0, 0.07, 0.27), 0.055, 0.045, BD), ((0.01, 0.0, 0.37), 0.09, 0.05, BD), ((0.035, -0.08, 0.45), 0.11, 0.05, BD), ((0.06, -0.15, 0.492), 0.1, 0.042, BD), ((0.075, -0.205, 0.512), 0.068, 0.03, BD)], tongue, n=10, caps=(None, 'round'))
    # the eye, on a knot of flesh at the back of the throat, looking up and out
    ec = Vector((-0.02, 0.105, 0.43)); ed = Vector((0.05, -0.72, 0.69)).normalized()
    s.sph((0.25, 0.17, 0.17), ec + Vector((0, 0.045, -0.025)), flesh, BD, seg=10)
    s.sph((0.125, 0.125, 0.125), ec, eye, BD, seg=12)
    s.sph((0.03, 0.03, 0.085), ec + ed * 0.052, dark, BD, seg=8, rot=(46, 0, 0))                                                   # slit pupil
    for dz, r in ((0.05, 0.02), (-0.052, 0.016)):                                                                                 # lids
        s.sweep([(ec + Vector((-0.075, -0.01, dz * 0.4)), r * 0.7, r * 0.7, BD), (ec + Vector((0, -0.045, dz)) + ed * 0.012, r, r, BD), (ec + Vector((0.075, -0.01, dz * 0.4)), r * 0.7, r * 0.7, BD)], flesh, n=6)
    # ================= the lid (upper jaw) =================
    NS = 7
    def arc(a_, b_, k, z0=ZS):
        return [(a_ * math.cos(math.pi * j / k), z0 + b_ * math.sin(math.pi * j / k)) for j in range(k + 1)]          # back (+y) over the top to the front
    AO_ = arc(LA, LB, NS)
    for j in range(NS):                                                                                               # boards across the barrel top
        (y0, z0), (y1, z1) = AO_[j], AO_[j + 1]; t = Vector((0, y1 - y0, z1 - z0)); nrm = Vector((0, t.z, -t.y)).normalized(); c = Vector((0, (y0 + y1) / 2, (z0 + z1) / 2)) - nrm * 0.012
        plank(c + Vector((-W - 0.004, 0, 0)), c + Vector((W + 0.004, 0, 0)), t.length / 2 - 0.0025, 0.013, tuple(nrm), LD, seed=20 + j)
    arch(s, arc(LA - 0.014, LB - 0.014, 14), arc(LA - 0.04, LB - 0.04, 14), -W + 0.005, W - 0.005, wood2, wood2, wood2, LD)   # shell behind the boards, and the rim
    for sx in (1, -1):
        for y0, y1 in ((-LA + 0.006, -0.102), (-0.098, 0.098), (0.102, LA - 0.006)):                                    # end boards: three uprights under the arch
            top = [(y, ZS + (LB - 0.006) * math.sqrt(max(0.0, 1 - (y / (LA - 0.006)) ** 2))) for y in (y1, y1 - (y1 - y0) / 3, y0 + (y1 - y0) / 3, y0)]
            prism(s, [(y0, ZS), (y1, ZS)] + top, sx * (W - 0.03), sx * W, wood, LD)
        s.box((0.008, 0.36, 0.03), (sx * (W + 0.003), 0, ZS + 0.07), brass, LD, bev=0.002)                               # a brass tie across them
        for y in (-0.15, 0.0, 0.15): rivet((sx * (W + 0.007), y, ZS + 0.07), (sx, 0, 0), LD, r=0.008)
        s.sweep([((sx * (W + 0.002), y, z), 0.006, 0.02, LD, 20) for y, z in arc(LA + 0.001, LB + 0.001, 14)], brass, n=8, caps=(0.001, 0.001), up=(sx, 0, 0), smooth=False)   # edge band over each end
        s.box((0.014, 2 * LA, 0.05), (sx * (W + 0.009), 0, ZS), brass, LD, bev=0.003)                                    # lip along each end
        s.sweep([((sx * 0.2, y, z), 0.006, 0.03, LD, 20) for y, z in arc(LA + 0.006, LB + 0.006, 14)], brass, n=8, caps=(0.001, 0.001), up=(sx, 0, 0), smooth=False)          # straps over the top
        for j in range(NS):
            (y0, z0), (y1, z1) = AO_[j], AO_[j + 1]; t = Vector((0, y1 - y0, z1 - z0)); nrm = Vector((0, t.z, -t.y)).normalized()
            rivet(Vector((sx * 0.2, (y0 + y1) / 2, (z0 + z1) / 2)) + nrm * 0.012, nrm, LD)
            if j % 2 == 0: rivet(Vector((sx * (W + 0.002), (y0 + y1) / 2, (z0 + z1) / 2)) + nrm * 0.008, nrm, LD, r=0.008)
        s.box((0.09, 0.008, 0.06), (sx * 0.2, LA + 0.002, ZS + 0.04), brass, LD, bev=0.002)                              # hinge leaf
        s.box((0.08, 0.08, 0.06), (sx * (W - 0.03), -LA + 0.035, ZS + 0.022), brass, LD, bev=0.006)                      # front corner caps
    s.box((2 * W + 0.03, 0.014, 0.05), (0, -LA - 0.004, ZS), brass, LD, bev=0.003)                                       # lip along the front: covers the seam when it breathes
    # palate: a wet vault under the lid, ridged
    def pal(y): return ZS + 0.008 + 0.105 * math.sqrt(max(0.0, 1 - (y / 0.266) ** 2))
    PO = [(0.264 * math.cos(math.pi * j / 14), ZS + 0.004 + (LB - 0.045) * math.sin(math.pi * j / 14)) for j in range(15)]
    PI = [(y, pal(y) - 0.004) for y, _ in PO]
    arch(s, PO, PI, -W + 0.027, W - 0.027, flesh, flesh, flesh, LD, smooth=True)
    for k, y in enumerate((-0.14, -0.075, -0.01, 0.055, 0.12)):                                                      # rugae: bowed ridges either side of a midline seam
        for sx in (1, -1):
            s.sweep([((sx * x, y + 0.035 * (x / 0.25) ** 2 + 0.01 * math.sin(k * 2.1 + x * 20), pal(y + 0.035 * (x / 0.25) ** 2) - 0.004), 0.016 - 0.02 * x, 0.014, LD) for x in (0.02, 0.09, 0.17, 0.25)], gum, n=6)
    s.sweep([((0, y, pal(y) - 0.006), 0.016, 0.014, LD) for y in (-0.2, -0.1, 0.0, 0.1, 0.19)], gum, n=6)               # the seam
    for x, y, d in ((0.12, 0.17, 0.07), (-0.1, 0.19, 0.06), (0.02, 0.2, 0.085), (-0.2, 0.1, 0.05), (0.21, 0.02, 0.045)):  # swollen glands at the back
        s.sph((d, d, d * 0.8), (x, y, pal(y) - 0.004), gum, LD, seg=8)
    s.sweep([((0.01, 0.2, pal(0.2)), 0.022, 0.022, LD), ((0.012, 0.19, pal(0.19) - 0.04), 0.016, 0.016, LD), ((0.014, 0.185, pal(0.19) - 0.075), 0.02, 0.02, LD)], gum, n=6)   # uvula
    # upper gum + teeth, set just inside the lower row
    GU = [(0.238, 0.17), (0.24, 0.0), (0.236, -0.13), (0.2, -0.19), (0.1, -0.198), (0.0, -0.2), (-0.1, -0.198), (-0.2, -0.19), (-0.236, -0.13), (-0.24, 0.0), (-0.238, 0.17)]
    s.sweep([((x, y, ZS + 0.022), 0.03 + 0.006 * math.sin(i * 2.2), 0.024, LD) for i, (x, y) in enumerate(GU)], gum, n=8)
    for i in range(23):
        t = i / 22 * (len(GU) - 1); j = min(len(GU) - 2, int(t)); f = t - j; x = lerp(GU[j][0], GU[j + 1][0], f); y = lerp(GU[j][1], GU[j + 1][1], f); h = noise.noise(Vector((i * 3.3, 9.0, 2.0)))
        fang = i in (6, 16); ln = 0.13 if fang else (0.08 + 0.035 * h) * (0.55 + 0.45 * fade(y, 0.18, -0.05))
        s.spike((x, y, ZS + 0.02), (x * 0.98, y * 0.98, ZS + 0.02 - ln), 0.021 if fang else 0.015 + 0.004 * h, teeth, LD, n=5, bend=(x * 0.02, y * 0.02, 0))
    # cheek webs: skin that stretches between the jaws near the hinge (weights run lid -> body, so it opens like a fan)
    for sx in (1, -1):
        s.sweep([((sx * 0.262, 0.14, ZS + 0.02), 0.006, 0.1, LD), ((sx * 0.262, 0.14, ZS), 0.006, 0.1, {LD: 0.5, BD: 0.5}), ((sx * 0.262, 0.14, ZS - 0.02), 0.006, 0.1, BD)], gum, n=8, caps=(0.002, 0.002), up=(sx, 0, 0))
        for y in (-0.03,):                                                                                      # ropes of spit further forward
            s.sweep([((sx * 0.25, y, ZS + 0.02), 0.006, 0.006, LD), ((sx * 0.25, y, ZS), 0.004, 0.004, {LD: 0.5, BD: 0.5}), ((sx * 0.25, y, ZS - 0.02), 0.006, 0.006, BD)], gum, n=5, caps=(None, None))
    # ================= crab legs =================
    # Drawn in the STANDING pose (leg bone turned 14 deg down, box lifted 0.1) and mapped back to the bind pose, so the feet meet the floor when
    # it runs. The idle clip only swings each leg 38 deg up (it cannot hide them), so: the knee is set 28 deg above the hip, which folds the
    # upper leg flat into the wall when it sits, and the lower leg is weighted part to the box (wb) so it hangs down the side with its tip on the floor.
    HX, HZ = 0.3, 0.18; c14, s14 = math.cos(math.radians(14)), math.sin(math.radians(14))
    def A(sx, y, x, z, wb=0.0):
        dx = x - HX; dz = z - HZ; a_ = wb + (1 - wb) * c14; b_ = (1 - wb) * s14; det = a_ * a_ + b_ * b_
        return Vector((sx * (HX + (a_ * dx - b_ * dz) / det), y, HZ + (b_ * dx + a_ * dz) / det))
    for sx, sg in ((1, 'L'), (-1, 'R')):
        for i, y in enumerate((0.18, 0.0, -0.18)):
            LG = 'leg.%s%d' % (sg, i); SH = 'shin.%s%d' % (sg, i); P = lambda x, z, wb=0.0: A(sx, y, x, z, wb)
            def T(x, z, ra, rb, wb): return (P(x, z, wb), ra, rb, {SH: 1 - wb, BD: wb} if wb > 0 else SH)
            s.sweep([(P(0.29, 0.186), 0.024, 0.026, {BD: 0.5, LG: 0.5}), (P(0.35, 0.208), 0.027, 0.03, LG), (P(0.41, 0.243), 0.031, 0.032, LG), (P(0.455, 0.264), 0.023, 0.024, LG)], chit, n=8, caps=(None, 'round'), up=(0, 1, 0))   # merus
            s.sph((0.066, 0.066, 0.066), P(0.477, 0.274), joint, {LG: 0.5, SH: 0.5}, seg=8)
            s.sweep([T(0.486, 0.25, 0.025, 0.025, 0.0), T(0.497, 0.17, 0.027, 0.024, 0.12), T(0.492, 0.075, 0.02, 0.019, 0.28), T(0.478, 0.045, 0.024, 0.022, 0.33)], chit, n=8, caps=('round', 'round'), up=(0, 1, 0))   # carpus
            s.sph((0.046, 0.046, 0.046), P(0.472, 0.022, 0.36), joint, {SH: 0.64, BD: 0.36}, seg=6)
            s.sweep([T(0.466, 0.0, 0.02, 0.019, 0.4), T(0.45, -0.04, 0.015, 0.014, 0.46), T(0.428, -0.075, 0.009, 0.009, 0.5)], chit, n=7, caps=('round', 0.032), up=(0, 1, 0))                                     # dactyl: a needle
            s.spike(P(0.4, 0.26), P(0.41, 0.32), 0.009, chit, LG, n=4)
            for x, z, wb in ((0.515, 0.19, 0.1), (0.512, 0.12, 0.2)): s.spike(P(x - 0.015, z, wb), P(x + 0.04, z + 0.02, wb), 0.008, chit, {SH: 1 - wb, BD: wb}, n=4)
    s.rough(0.007, 9.0, mats=[flesh, gum, tongue])
    IN = 3.6                                              # the mouth is baked with the lid shut (AO floor 0.22): paint multiplies it back up
    def paint(co, no, mn):
        if mn in ('wood', 'wood_dark'):
            lid = co.z > ZS + 0.002; side = abs(no.x) > 0.75 and not lid
            band = int((math.atan2(co.z - ZS, co.y) / math.pi) * NS) if lid else int((co.z - Z0) / PH)
            tone = 0.74 + 0.26 * (noise.noise(Vector((band * 3.7 + (5.0 if side else 0.0) + (9.0 if co.y > 0 else 0.0), 1.3 if lid else 0.2, 0.7))) * 1.4 + 0.5)
            along = co.y if side else co.x; g = 0.8 + 0.2 * (noise.noise(Vector((along * 2.2, co.z * 34.0, co.y * (0.0 if side else 30.0)))) + 0.5)
            dirt = 0.6 + 0.4 * fade(co.z, 0.0, 0.3); tone = max(0.5, min(1.05, tone)) * g * dirt
            return (tone, tone * 0.96, tone * 0.9)
        if mn == 'brass':
            g = mottle(co, 16.0, 0.62, 1.0); t = fade(mottle(co, 7.0, 0, 1, 5), 0.55, 0.8)                             # tarnish going green-black
            return (g * (1 - 0.5 * t), g * (1 - 0.3 * t), g * (1 - 0.25 * t))
        if mn == 'iron': g = mottle(co, 20.0, 0.6, 1.0); return (g, g * 0.92, g * 0.85)
        if mn in ('flesh', 'gum', 'tongue'):
            g = mottle(co, 14.0, 0.7, 1.0) * mottle(co, 5.0, 0.8, 1.0, 3) * IN
            if mn == 'tongue': g *= 1 - 0.3 * (1 - fade(abs(co.x - 0.01 - 0.3 * max(0.0, -co.y)), 0.0, 0.022))                # midline groove
            elif co.z < ZS: g *= 0.2 + 0.8 * fade(co.z, 0.24, 0.47)                                                             # the throat goes black
            else: g *= 0.75 + 0.25 * fade(abs(co.y), 0.26, 0.1)
            return (g, g * 0.88, g * 0.88)
        if mn == 'teeth':
            root = fade(abs(co.z - ZS), 0.0, 0.07); return (IN * (0.7 + 0.3 * root), IN * (0.56 + 0.44 * root), IN * (0.38 + 0.62 * root))   # brown at the gum
        if mn in ('chitin', 'joint'): g = mottle(co, 15.0, 0.65, 1.0); return (g, g * 0.95, g * 0.9)
        return None
    K.paint = paint
    K.views = [('idle front', 'idle', 48, 8, 22, None, None), ('idle side', 'idle', 48, 78, 12, None, None), ('idle player', 'idle', 48, 30, 38, 3.2, (0, 0, 0.3)), ('maw', 'reveal', 13, 0, 36, 2.3, (0, 0.1, 0.7)), ('palate', 'reveal', 13, 0, -8, 1.7, (0, 0.3, 0.95)), ('run side', 'run', 5, 80, 8, None, None)]
    return s
