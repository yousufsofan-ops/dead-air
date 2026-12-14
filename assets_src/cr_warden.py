# THE WARDEN - 3.4 m jailer-giant in riveted, rusted iron. Barrel torso of overlapping plates with a furnace grille and a burning
# core, huge pauldrons, segmented arms ending in sledgehammer fists, keys + chains, rotted tabard, a skull locked in a gibbet-cage helm.
import math
from mathutils import Vector
from cr_lib import *

def sup(a, ra, rb, e):
    ca, sa = math.cos(a), math.sin(a)
    return math.copysign(abs(ca) ** (2 / e), ca) * ra, math.copysign(abs(sa) ** (2 / e), sa) * rb

def rivet(s, p, nrm, r, m, wd):
    """5-triangle domed stud sitting on a surface"""
    p = Vector(p); nrm = Vector(nrm).normalized(); a = nrm.orthogonal().normalized(); b = nrm.cross(a); vs = []
    for j in range(5):
        t = 2 * math.pi * j / 5; v = s.bm.verts.new(p + (a * math.cos(t) + b * math.sin(t)) * r - nrm * r * 0.4); s.w(v, wd); vs.append(v)
    top = s.bm.verts.new(p + nrm * r * 0.75); s.w(top, wd)
    s._fin([s.bm.faces.new((vs[j], vs[(j + 1) % 5], top)) for j in range(5)], m, True)

def torus(s, c, ax1, ax2, r1, r2, th, m, wd, seg=10, n=4, smooth=False):
    """closed ring / chain link / hoop in the plane (ax1, ax2); r1, r2 = radii along the two axes; th = wire radius"""
    c = Vector(c); a1 = Vector(ax1).normalized(); a2 = Vector(ax2).normalized(); nz = a1.cross(a2).normalized(); loops = []
    for i in range(seg):
        t = 2 * math.pi * i / seg; rad = a1 * math.cos(t) * r1 + a2 * math.sin(t) * r2; out = (a1 * math.cos(t) * r2 + a2 * math.sin(t) * r1).normalized(); vs = []
        for j in range(n):
            u = 2 * math.pi * j / n + math.pi / 4; p = c + rad + out * math.cos(u) * th + nz * math.sin(u) * th
            v = s.bm.verts.new(p); s.w(v, wd(p) if callable(wd) else wd); vs.append(v)
        loops.append(vs)
    fs = []
    for i in range(seg):
        A = loops[i]; B = loops[(i + 1) % seg]
        for j in range(n): fs.append(s.bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])))
    s._fin(fs, m, smooth)

def chain(s, pts, m, wd, L=0.11, W=0.062, th=0.013):
    """chain links along a polyline, alternate links turned 90 degrees"""
    P = [Vector(p) for p in pts]; seg = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]; tot = sum(seg); step = L * 0.7; k = max(1, int(tot / step))
    for i in range(k + 1):
        d = min(tot - 1e-6, i * step); j = 0
        while d > seg[j]: d -= seg[j]; j += 1
        c = P[j].lerp(P[j + 1], d / seg[j]); t = (P[j + 1] - P[j]).normalized(); a = t.cross(Vector((0.3, 1, 0.1))).normalized(); b = t.cross(a)
        torus(s, c, t, a if i % 2 else b, L / 2, W / 2, th, m, wd, seg=6)

def build(K):
    s = K.S(); J = K.J; M = K.M
    iron = M('iron', (0.5, 0.36, 0.26), rough=0.62, metal=0.35); mail = M('mail', (0.1, 0.095, 0.1), rough=0.8, metal=0.2)
    steel = M('chain', (0.42, 0.4, 0.4), rough=0.5, metal=0.4); brass = M('key', (0.62, 0.47, 0.2), rough=0.45, metal=0.4)
    cloth = M('cloth', (0.36, 0.13, 0.1), rough=0.95); leather = M('leather', (0.2, 0.13, 0.09), rough=0.85)
    bone = M('skull', (0.84, 0.78, 0.62), rough=0.6); dark = M('dark', (0.02, 0.015, 0.015), rough=1.0); teeth = M('teeth', (0.85, 0.8, 0.62), rough=0.4)
    core = M('core', (1.0, 0.55, 0.12), emit=(1.0, 0.42, 0.06), estr=4.5); ember = M('ember', (0.8, 0.1, 0.03), emit=(1.0, 0.1, 0.02), estr=2.2)
    eye = M('eye', (1.0, 0.6, 0.2), emit=(1.0, 0.4, 0.08), estr=5.0)
    HP, SP, CH, NK, HD = 'hips', 'spine', 'chest', 'neck', 'head'
    # ------------------------------------------------------------ torso: barrel.  rows: z, half width, half depth, squareness, centre y
    TP = [(1.36, 0.42, 0.3, 2.3, 0.0), (1.5, 0.46, 0.36, 2.4, 0.0), (1.66, 0.47, 0.41, 2.5, -0.01), (1.85, 0.49, 0.46, 2.6, -0.03), (2.1, 0.515, 0.51, 2.7, -0.05),
          (2.4, 0.53, 0.52, 2.7, -0.05), (2.62, 0.54, 0.5, 2.7, -0.04), (2.8, 0.5, 0.42, 2.5, -0.02), (2.9, 0.36, 0.32, 2.3, 0.0)]
    def tor(z): return interp(TP, z)
    def wz(z):
        if z < 1.6: return HP
        if z < 1.84: t = fade(z, 1.6, 1.84); return {HP: 1 - t, SP: t}
        if z < 2.16: return SP
        if z < 2.4: t = fade(z, 2.16, 2.4); return {SP: 1 - t, CH: t}
        return CH
    def tp(z, a, off=0.0):
        """point on the torso surface at height z, angle a (0=+X, -90deg = front), pushed out by off -> (point, outward normal)"""
        ra, rb, e, yc = tor(z); x, y = sup(a, ra + off, rb + off, e)
        nx = math.copysign(abs(x / (ra + off)) ** (e - 1) / ra, x); ny = math.copysign(abs(y / (rb + off)) ** (e - 1) / rb, y)
        return Vector((x, yc + y, z)), Vector((nx, ny, 0)).normalized()
    s.tube([((0, yc, z), ra, rb, wz(z), e) for z, ra, rb, e, yc in TP], mail, n=18, ax='z', caps=(0.04, 0.04))
    def band(z1, z0, m, flare=0.05, lift=0.012, n=20, riv=14, rr=0.02):
        rings = []
        for z, off in ((z1, lift - 0.07), (z1 - 0.025, lift + 0.006), (z0 + 0.035, lift + flare * 0.86), (z0 + 0.006, lift + flare), (z0, lift + flare - 0.012), (z0 + 0.004, -0.03)):
            ra, rb, e, yc = tor(z); rings.append(((0, yc, z), ra + off, rb + off, wz(z), e))
        s.tube(rings, m, n=n, ax='z', caps=(None, None))
        for k in range(riv):
            p, nr = tp(z0 + 0.06, 2 * math.pi * (k + 0.5) / riv, lift + flare * 0.74); rivet(s, p, nr, rr, steel, wz(z0 + 0.06))
    for z1, z0 in ((2.83, 2.56), (2.6, 2.3), (2.34, 2.06), (2.1, 1.86), (1.9, 1.7)): band(z1, z0, iron)
    band(1.62, 1.38, iron, flare=0.075, riv=12)                                            # fauld over the hips
    band(1.76, 1.58, leather, flare=0.03, lift=0.07, riv=0)                               # belt
    s.box((0.24, 0.07, 0.2), (0, tp(1.66, -math.pi / 2, 0.1)[0].y, 1.66), steel, HP, bev=0.015)        # buckle
    s.box((0.13, 0.08, 0.1), (0, tp(1.66, -math.pi / 2, 0.11)[0].y, 1.66), dark, HP, bev=0.01)
    # vertical straps with rivets, front and back
    for a0 in (-52, -128, 52, 128):
        a = math.radians(a0); pts = []
        for z in (2.84, 2.6, 2.35, 2.1, 1.9, 1.74):
            p, nr = tp(z, a, 0.062); pts.append((p, 0.045, 0.014, wz(z), 3.0))
            if z < 2.8: rivet(s, tp(z + 0.1, a, 0.078)[0], nr, 0.019, steel, wz(z + 0.1))
        s.sweep(pts, iron, n=6, caps=(None, None), up=(math.cos(a), math.sin(a), 0))
    # ------------------------------------------------------------ furnace in the chest
    fz = 2.42; fy = tp(fz, -math.pi / 2)[0].y - 0.062; FW = 0.25; FH = 0.23
    s.box((FW * 2, 0.03, FH * 2), (0, fy + 0.012, fz), ember, CH, bev=0)                   # glowing back wall
    s.sph((0.34, 0.07, 0.32), (0, fy - 0.004, fz - 0.02), core, CH, seg=10)                # the core
    for i in range(6): s.sph((0.1, 0.06, 0.07), ((i - 2.5) * 0.085, fy - 0.015, fz - FH + 0.03 + 0.014 * (i % 2)), dark, CH, seg=6)     # coals
    for sx in (1, -1): s.box((0.085, 0.13, FH * 2 + 0.17), (sx * (FW + 0.04), fy - 0.02, fz), iron, CH, bev=0.012)
    for sz in (1, -1): s.box((FW * 2 + 0.17, 0.13, 0.085), (0, fy - 0.02, fz + sz * (FH + 0.04)), iron, CH, bev=0.012)
    for i in range(5): s.box((0.03, 0.03, FH * 2 + 0.02), ((i - 2) * 0.095, fy - 0.058, fz), mail, CH, rot=(0, 0, 45), bev=0)        # bars
    s.box((FW * 2 + 0.02, 0.026, 0.035), (0, fy - 0.064, fz + 0.03), mail, CH, bev=0)
    for sx in (1, -1):
        for sz in (1, -1): rivet(s, (sx * (FW + 0.04), fy - 0.085, fz + sz * (FH + 0.04)), (0, -1, 0), 0.03, steel, CH)
        rivet(s, (sx * (FW + 0.04), fy - 0.085, fz), (0, -1, 0), 0.024, steel, CH)
    for sz in (1, -1): s.cyl((0.05, 0.05, 0.12), (FW + 0.095, fy - 0.05, fz + sz * 0.13), steel, CH, seg=6)     # door hinges
    s.box((0.07, 0.05, 0.035), (-FW - 0.1, fy - 0.07, fz), steel, CH, bev=0.006)                             # latch
    # back: louvred vents glowing, two smoke stacks
    by = tp(2.42, math.pi / 2)[0].y + 0.06
    s.box((0.4, 0.03, 0.3), (0, by, 2.42), ember, CH, bev=0)
    for i in range(4): s.box((0.46, 0.05, 0.055), (0, by + 0.035, 2.53 - i * 0.075), iron, CH, rot=(-35, 0, 0), bev=0.006)
    for sx in (1, -1):
        s.box((0.05, 0.1, 0.38), (sx * 0.235, by + 0.02, 2.42), iron, CH, bev=0.008)
        s.cyl((0.17, 0.17, 0.62), (sx * 0.3, 0.42, 2.84), iron, CH, seg=10, rot=(-14, 0, 0))
        top = Vector((sx * 0.3, 0.42 + math.sin(math.radians(14)) * 0.31, 2.84 + math.cos(math.radians(14)) * 0.31))
        torus(s, top - Vector((0, 0.005, 0.02)), (1, 0, 0), (0, math.cos(math.radians(14)), -math.sin(math.radians(14))), 0.095, 0.095, 0.022, steel, CH, seg=10, smooth=True)
        s.cyl((0.13, 0.13, 0.02), top + Vector((0, 0.002, 0.004)), dark, CH, seg=10, rot=(-14, 0, 0))
    # ------------------------------------------------------------ gorget, neck
    rg = [((0, -0.01, 2.76), 0.5, 0.42, CH), ((0, -0.01, 2.8), 0.47, 0.4, CH), ((0, -0.01, 2.9), 0.32, 0.29, CH), ((0, -0.01, 2.975), 0.27, 0.265, NK), ((0, -0.01, 2.985), 0.25, 0.245, NK), ((0, -0.01, 2.94), 0.16, 0.16, NK)]
    s.tube(rg, iron, n=14, ax='z', caps=(None, None))
    for k in range(10): a = 2 * math.pi * (k + 0.5) / 10; rivet(s, (math.cos(a) * 0.3, -0.01 + math.sin(a) * 0.28, 2.93), (math.cos(a), math.sin(a), 0.4), 0.018, steel, NK)
    s.tube([((0, 0, 2.86), 0.1, 0.1, NK), ((0, 0, 3.0), 0.075, 0.08, {NK: 0.5, HD: 0.5})], mail, n=8, ax='z', caps=(None, None))
    # ------------------------------------------------------------ skull in a gibbet-cage helm
    sk = Vector((0, -0.005, 3.105))
    s.sph((0.27, 0.31, 0.27), sk, bone, HD, seg=12)                                        # cranium
    s.sweep([(sk + Vector((0, -0.085, -0.02)), 0.115, 0.085, HD, 2.5), (sk + Vector((0, -0.1, -0.09)), 0.09, 0.07, HD, 2.5), (sk + Vector((0, -0.1, -0.135)), 0.075, 0.055, HD, 2.4)], bone, n=10, caps=(None, 0.01))   # face
    for sx in (1, -1):
        s.sph((0.1, 0.07, 0.07), sk + Vector((sx * 0.06, -0.135, -0.012)), dark, HD, seg=8, rot=(0, sx * 30, 0))
        s.sph((0.03, 0.03, 0.03), sk + Vector((sx * 0.054, -0.16, -0.018)), eye, HD, seg=6)
        s.sweep([(sk + Vector((sx * 0.008, -0.158, 0.008)), 0.018, 0.02, HD), (sk + Vector((sx * 0.06, -0.166, 0.032)), 0.022, 0.02, HD), (sk + Vector((sx * 0.122, -0.115, 0.04)), 0.016, 0.016, HD)], bone, n=5)  # brow
        s.sweep([(sk + Vector((sx * 0.125, -0.06, -0.03)), 0.014, 0.022, HD), (sk + Vector((sx * 0.115, -0.125, -0.055)), 0.014, 0.02, HD), (sk + Vector((sx * 0.07, -0.155, -0.07)), 0.012, 0.016, HD)], bone, n=5)  # cheekbone
        # mandible, hanging open
        s.sweep([(sk + Vector((sx * 0.105, -0.02, -0.07)), 0.014, 0.02, HD), (sk + Vector((sx * 0.095, -0.04, -0.17)), 0.013, 0.022, HD), (sk + Vector((sx * 0.06, -0.13, -0.215)), 0.014, 0.02, HD), (sk + Vector((sx * 0.012, -0.168, -0.22)), 0.016, 0.022, HD)], bone, n=5)
    s.sph((0.035, 0.03, 0.055), sk + Vector((0, -0.172, -0.065)), dark, HD, seg=6)         # nose hole
    s.sph((0.17, 0.1, 0.075), sk + Vector((0, -0.085, -0.178)), dark, HD, seg=8)            # black of the open mouth
    jaw_teeth(s, sk + Vector((0, -0.085, -0.138)), 0.066, 0.09, teeth, HD, count=8, length=0.04, r=0.012, down=True, arc=(-70, 70), seed=3)
    jaw_teeth(s, sk + Vector((0, -0.085, -0.212)), 0.058, 0.085, teeth, HD, count=7, length=0.034, r=0.011, down=False, arc=(-65, 65), seed=6)
    cz = 2.99                                                                              # cage base
    CG = [(cz, 0.228), (cz + 0.09, 0.238), (cz + 0.2, 0.235), (cz + 0.29, 0.2), (cz + 0.36, 0.125), (cz + 0.395, 0.03)]
    for k in range(8):
        a = math.radians(-90 + 22.5 + k * 45); ca, sa = math.cos(a), math.sin(a)
        s.sweep([((ca * r, -0.005 + sa * r, z), 0.02, 0.013, HD, 3.0) for z, r in CG], iron, n=4, caps=(None, None), up=(ca, sa, 0))
        rivet(s, (ca * 0.243, -0.005 + sa * 0.243, cz + 0.2), (ca, sa, 0), 0.017, steel, HD); rivet(s, (ca * 0.25, -0.005 + sa * 0.25, cz + 0.005), (ca, sa, 0), 0.017, steel, HD)
    torus(s, (0, -0.005, cz), (1, 0, 0), (0, 1, 0), 0.228, 0.228, 0.026, iron, HD, seg=16, smooth=True)
    torus(s, (0, -0.005, cz + 0.2), (1, 0, 0), (0, 1, 0), 0.235, 0.235, 0.017, iron, HD, seg=16, smooth=True)
    s.sph((0.13, 0.13, 0.06), (0, -0.005, cz + 0.395), iron, HD, seg=8)
    torus(s, (0, -0.005, cz + 0.47), (1, 0, 0), (0, 0, 1), 0.055, 0.06, 0.014, steel, HD, seg=8)      # the ring it was hung by
    s.box((0.1, 0.045, 0.11), (0, -0.262, cz - 0.095), steel, HD, bev=0.01)                # padlock
    torus(s, (0, -0.258, cz - 0.03), (1, 0, 0), (0, 0, 1), 0.032, 0.04, 0.011, steel, HD, seg=8)
    s.sph((0.022, 0.02, 0.04), (0, -0.287, cz - 0.1), dark, HD, seg=6)
    # ------------------------------------------------------------ armour shells
    def lame(p0, p1, r0, r1, m, wd0, wd1=None, n=12, sq=2.3, flare=1.12, rbk=1.0, up=None):
        p0 = Vector(p0); p1 = Vector(p1); wd1 = wd1 or wd0; d = p1 - p0; rm = lerp(r0, r1, 0.6) * 1.03
        s.sweep([(p0, r0 * 0.78, r0 * 0.78 * rbk, wd0), (p0 + d * 0.12, r0, r0 * rbk, wd0), (p0 + d * 0.6, rm, rm * rbk, wd0), (p1, r1 * flare, r1 * flare * rbk, wd1), (p1 + d.normalized() * 0.003, r1 * 0.72, r1 * 0.72 * rbk, wd1)], m, n=n, sq=sq, caps=(None, None), up=up)
    def hoop(p, d, r, th, h, m, wd, n=12, sq=2.0, rbk=1.0, up=None):
        p = Vector(p); d = Vector(d).normalized()
        s.sweep([(p - d * h, r * 0.88, r * 0.88 * rbk, wd), (p - d * h * 0.7, r + th, (r + th) * rbk, wd), (p + d * h * 0.7, r + th, (r + th) * rbk, wd), (p + d * h, r * 0.88, r * 0.88 * rbk, wd)], m, n=n, sq=sq, caps=(None, None), up=up)
    for sx, sf in ((1, '.L'), (-1, '.R')):
        UA, FA, HN = 'upperarm' + sf, 'forearm' + sf, 'hand' + sf; a, b = J[UA]; c = J[FA][1]; dn = (b - a).normalized(); dn2 = (c - b).normalized()
        s.limb([UA, FA], [0.17, 0.14, 0.12], mail, n=8, caps=(None, None), extra={CH: 0.5, UA: 0.5})
        # pauldron: three stacked shells + neck flange
        pw = {CH: 0.55, UA: 0.45}; pc = Vector((sx * 0.7, 0.0, 2.86)); tl = math.radians(18)
        ax1 = Vector((math.cos(tl), 0, -sx * math.sin(tl))); nz = Vector((sx * math.sin(tl), 0, math.cos(tl))); dl = Vector((sx * 0.16, 0, -0.98)).normalized()
        s.sph((0.8, 0.84, 0.52), pc, iron, pw, seg=14, rot=(0, sx * 18, 0))
        torus(s, pc - nz * 0.015, ax1, (0, 1, 0), 0.4, 0.42, 0.034, iron, pw, seg=16, n=5, smooth=True)             # rolled rim
        lame(pc + dl * 0.0 + Vector((sx * 0.03, 0, 0)), pc + dl * 0.27 + Vector((sx * 0.05, 0, 0)), 0.33, 0.34, iron, {CH: 0.3, UA: 0.7}, n=14, rbk=1.1)
        lame(pc + dl * 0.2 + Vector((sx * 0.03, 0, 0)), pc + dl * 0.46 + Vector((sx * 0.03, 0, 0)), 0.27, 0.275, iron, UA, n=14, rbk=1.1)
        s.sweep([(pc + Vector((-sx * 0.25, 0.3, 0.08)), 0.03, 0.09, pw), (pc + Vector((-sx * 0.29, 0.12, 0.22)), 0.03, 0.12, pw), (pc + Vector((-sx * 0.3, -0.1, 0.23)), 0.03, 0.12, pw), (pc + Vector((-sx * 0.25, -0.3, 0.08)), 0.03, 0.09, pw)], iron, n=6, sq=3.0)   # neck flange
        s.sweep([(pc + nz * (0.265 * math.sqrt(max(0.0, 1 - (y / 0.43) ** 2)) + 0.004) + Vector((0, y, 0)), 0.034, 0.022, pw, 2.6) for y in (-0.4, -0.3, -0.15, 0.0, 0.15, 0.3, 0.4)], iron, n=6)    # crest
        for k in range(10):
            t_ = 2 * math.pi * (k + 0.5) / 10; rd = ax1 * math.cos(t_) * 0.385 + Vector((0, 1, 0)) * math.sin(t_) * 0.405
            rivet(s, pc + rd + nz * 0.075, rd.normalized() + nz * 0.3, 0.032, steel, pw)
        # upper arm lames, elbow cop
        P = lambda t: a.lerp(b, t)
        lame(P(0.3), P(0.62), 0.2, 0.2, iron, UA); lame(P(0.56), P(0.86), 0.195, 0.19, iron, UA)
        s.sph((0.36, 0.4, 0.34), b + Vector((sx * 0.02, 0.05, 0.0)), iron, {UA: 0.5, FA: 0.5}, seg=10)
        s.spike(b + Vector((sx * 0.02, 0.18, 0)), b + Vector((sx * 0.03, 0.36, 0.04)), 0.07, steel, {UA: 0.5, FA: 0.5}, n=6)
        for k in (-1, 1): rivet(s, b + Vector((sx * 0.185, 0.05 + k * 0.08, 0)), (sx, 0, 0), 0.028, steel, {UA: 0.5, FA: 0.5})
        # vambrace
        Q = lambda t: b.lerp(c, t)
        s.sweep([(Q(0.12), 0.14, 0.14, FA), (Q(0.2), 0.185, 0.195, FA), (Q(0.55), 0.185, 0.2, FA), (Q(0.86), 0.2, 0.215, FA), (Q(0.93), 0.215, 0.23, FA), (Q(0.935), 0.14, 0.14, FA)], iron, n=12, sq=2.5, caps=(None, None))
        hoop(Q(0.28), dn2, 0.19, 0.022, 0.035, iron, FA, sq=2.5); hoop(Q(0.62), dn2, 0.192, 0.022, 0.035, iron, FA, sq=2.5)
        for t in (0.28, 0.62):
            for k in range(6): an = 2 * math.pi * (k + 0.5) / 6; rivet(s, Q(t) + Vector((math.cos(an), math.sin(an), 0)) * 0.212, (math.cos(an), math.sin(an), 0), 0.02, steel, FA)
        # shackle and broken chain at the wrist
        hoop(Q(1.0) + Vector((0, 0, 0.0)), dn2, 0.215, 0.035, 0.05, steel, FA, sq=2.2)
        st = Q(1.0) + Vector((sx * 0.245, 0.03, 0)); torus(s, st, (1, 0, 0), (0, 0, 1), 0.045, 0.045, 0.014, steel, FA, seg=6)
        chain(s, [st + Vector((sx * 0.03, 0, -0.04)), st + Vector((sx * 0.06, 0.02, -0.3)), st + Vector((sx * 0.05, 0.0, -0.62 - 0.12 * (sx > 0))), ], steel, FA)
        # sledgehammer fist
        fw = {FA: 0.4, HN: 0.6}; f0 = c + Vector((sx * 0.005, -0.03, 0))
        s.sweep([(c + Vector((0, 0, 0.04)), 0.13, 0.14, fw, 2.4), (f0 + Vector((0, 0, -0.05)), 0.195, 0.225, HN, 3.2), (f0 + Vector((0, 0, -0.2)), 0.205, 0.24, HN, 3.8), (f0 + Vector((0, 0, -0.35)), 0.2, 0.235, HN, 3.8)], iron, n=12, caps=(None, 0.025))
        hoop(f0 + Vector((0, 0, -0.32)), (0, 0, -1), 0.2, 0.02, 0.035, steel, HN, sq=3.8, rbk=1.17)                   # striking band
        hoop(f0 + Vector((0, 0, -0.07)), (0, 0, -1), 0.19, 0.02, 0.03, steel, HN, sq=3.2, rbk=1.15)
        for k in range(3): s.box((0.016, 0.03, 0.19), (f0.x + (k - 1) * 0.098, f0.y - 0.238, f0.z - 0.195), dark, HN, bev=0)   # finger gaps
        for k in range(4): s.spike((f0.x + (k - 1.5) * 0.098, f0.y - 0.21, f0.z - 0.13), (f0.x + (k - 1.5) * 0.098, f0.y - 0.33, f0.z - 0.15), 0.04, steel, HN, n=6)  # knuckle studs
        s.sweep([(f0 + Vector((-sx * 0.17, -0.06, -0.1)), 0.05, 0.05, HN), (f0 + Vector((-sx * 0.2, -0.17, -0.17)), 0.052, 0.05, HN), (f0 + Vector((-sx * 0.12, -0.255, -0.24)), 0.048, 0.045, HN), (f0 + Vector((-sx * 0.03, -0.265, -0.27)), 0.04, 0.04, HN)], iron, n=6)   # thumb
        # ---- leg
        TH, SH, FT = 'thigh' + sf, 'shin' + sf, 'foot' + sf; a, b = J[TH]; c = J[SH][1]
        s.limb([TH, SH], [0.2, 0.15, 0.12], mail, n=8, caps=(None, None), extra={HP: 0.5, TH: 0.5})
        lame(a.lerp(b, 0.22), a.lerp(b, 0.6), 0.225, 0.21, iron, TH); lame(a.lerp(b, 0.54), a.lerp(b, 0.86), 0.205, 0.19, iron, TH)
        kw = {TH: 0.5, SH: 0.5}
        s.sph((0.36, 0.38, 0.34), b + Vector((0, -0.05, 0)), iron, kw, seg=10)
        s.sweep([(b + Vector((0, -0.2, 0.13)), 0.05, 0.03, kw), (b + Vector((0, -0.27, 0.0)), 0.06, 0.035, kw), (b + Vector((0, -0.2, -0.13)), 0.05, 0.03, kw)], steel, n=6, sq=2.6)       # knee ridge
        for k in (-1, 1): rivet(s, b + Vector((k * 0.17, -0.1, 0)), (k, -0.4, 0), 0.028, steel, kw)
        s.sweep([(b.lerp(c, 0.12), 0.14, 0.14, SH), (b.lerp(c, 0.2), 0.195, 0.2, SH), (b.lerp(c, 0.5), 0.175, 0.19, SH), (b.lerp(c, 0.8), 0.16, 0.165, SH), (b.lerp(c, 0.82), 0.12, 0.12, SH)], iron, n=12, sq=2.6, caps=(None, None))
        s.sweep([(b.lerp(c, 0.2) + Vector((0, -0.19, 0)), 0.028, 0.022, SH), (b.lerp(c, 0.5) + Vector((0, -0.19, 0)), 0.03, 0.024, SH), (b.lerp(c, 0.8) + Vector((0, -0.163, 0)), 0.026, 0.02, SH)], steel, n=5)   # shin keel
        lame((c.x, 0, 0.36), (c.x, 0.0, 0.17), 0.17, 0.19, iron, SH, {SH: 0.5, FT: 0.5}, flare=1.1)                # ankle cuff
        # boot
        x = c.x
        s.sweep([((x, 0.21, 0.105), 0.13, 0.09, FT, 3.0), ((x, 0.08, 0.15), 0.17, 0.14, {SH: 0.3, FT: 0.7}, 3.0), ((x, -0.1, 0.14), 0.18, 0.13, FT, 3.0), ((x, -0.28, 0.115), 0.185, 0.105, FT, 3.2), ((x, -0.43, 0.1), 0.17, 0.09, FT, 3.2)], iron, n=12, caps=('round', 'round'))
        s.sweep([((x, 0.2, 0.03), 0.14, 0.03, FT, 3.4), ((x, 0.05, 0.03), 0.185, 0.03, FT, 3.4), ((x, -0.25, 0.03), 0.2, 0.03, FT, 3.4), ((x, -0.44, 0.03), 0.185, 0.03, FT, 3.4)], mail, n=10, caps=(0.03, 0.03))                                             # sole
        s.sweep([((x - 0.17, -0.33, 0.06), 0.035, 0.03, FT), ((x - 0.12, -0.36, 0.19), 0.04, 0.03, FT), ((x, -0.37, 0.225), 0.04, 0.03, FT), ((x + 0.12, -0.36, 0.19), 0.04, 0.03, FT), ((x + 0.17, -0.33, 0.06), 0.035, 0.03, FT)], steel, n=6, sq=2.6)   # toe cap band
        for k in (-1, 0, 1): rivet(s, (x + k * 0.1, -0.39, 0.21 - abs(k) * 0.03), (k * 0.4, -0.5, 1), 0.022, steel, FT)
        # tasset over the thigh
        tw = {HP: 0.45, TH: 0.55}
        s.sweep([((sx * 0.27, -0.2, 1.46), 0.15, 0.04, HP, 3.0), ((sx * 0.275, -0.25, 1.3), 0.17, 0.045, tw, 3.0), ((sx * 0.28, -0.26, 1.12), 0.16, 0.04, tw, 3.0), ((sx * 0.28, -0.25, 1.02), 0.1, 0.03, tw, 3.0)], iron, n=8, caps=(None, 0.03))
        for k in (-1, 1): rivet(s, (sx * 0.275 + k * 0.1, -0.3, 1.3), (0, -1, 0), 0.022, steel, tw)
    # ------------------------------------------------------------ tabard (front + back), rotted
    def tabard(ysign, top, length, width, seed):
        grid = []; wds = []; nr, nc = 7, 7; y0 = tp(1.6, ysign * math.pi / 2, 0.1)[0].y
        for i in range(nr):
            t = i / (nr - 1); row = []; wr = []
            for j in range(nc):
                f = j / (nc - 1) - 0.5; ln = length * (0.72 + 0.28 * abs(noise.noise(Vector((j * 1.9, seed, 0.3)))) * 2.2) * (1 - 0.25 * abs(f)); ln = min(ln, length * 1.15)
                x = f * width * (1 - 0.12 * t) + 0.02 * t * noise.noise(Vector((j, i * 0.7, seed)))
                y = y0 + ysign * (0.03 * math.sin(t * 2.6) + 0.025 * t * math.sin(j * 2.3 + seed)) ; z = top - t * ln
                row.append((x, y, z)); g = 0.62 * smooth(t); wl = max(0.0, min(1.0, 0.5 + x / 0.3))
                wr.append({HP: 1 - g, 'thigh.L': g * wl, 'thigh.R': g * (1 - wl)})
            grid.append(row); wds.append(wr)
        s.sheet(grid, cloth, wds, thick=0.014)
    tabard(-1, 1.62, 1.02, 0.5, 1.0); tabard(1, 1.62, 0.7, 0.46, 5.0)
    # ------------------------------------------------------------ keys on a ring (its right hip), chains on the belt
    kc = Vector((-0.33, tp(1.5, math.radians(-125), 0.1)[0].y - 0.04, 1.42)); kw = {HP: 0.7, 'thigh.R': 0.3}
    torus(s, kc + Vector((0, 0.03, 0.16)), (0, 1, 0), (0, 0, 1), 0.04, 0.05, 0.014, steel, HP, seg=6)                # belt hook
    torus(s, kc, (1, 0, 0), (0, 0, 1), 0.125, 0.125, 0.015, steel, kw, seg=12, smooth=True)                          # the ring
    for i in range(5):
        an = math.radians(-36 + i * 18); d = Vector((math.sin(an), -0.05 * (i % 2) - 0.02, -math.cos(an))).normalized(); p0 = kc + Vector((math.sin(an) * 0.125, -0.015 - 0.012 * (i % 3), -math.cos(an) * 0.125))
        ln = 0.3 + 0.05 * (i % 2); p1 = p0 + d * ln; sdv = Vector((math.cos(an), 0, math.sin(an)))
        torus(s, p0 + d * 0.04, sdv, d, 0.042, 0.05, 0.011, brass, kw, seg=8)                                           # bow
        s.sweep([(p0 + d * 0.08, 0.013, 0.013, kw), (p1, 0.013, 0.013, kw)], brass, n=5)                               # shank
        s.box((0.075, 0.016, 0.07), p1 - d * 0.045 + sdv * 0.045, brass, kw, rot=(0, -math.degrees(an), 0), bev=0)       # bit
        s.box((0.03, 0.017, 0.03), p1 - d * 0.045 + sdv * 0.06, dark, kw, rot=(0, -math.degrees(an), 0), bev=0)         # ward cut
    b0 = tp(1.62, math.radians(-25), 0.12)[0]; b1 = tp(1.62, math.radians(35), 0.12)[0]                                 # its left hip
    chain(s, [b0, b0 + Vector((0.04, -0.02, -0.3)), b0 + Vector((0.03, 0.0, -0.62))], steel, {HP: 0.6, 'thigh.L': 0.4})
    chain(s, [b0 + Vector((0.02, 0.05, 0)), (b0 + b1) / 2 + Vector((0.1, 0, -0.26)), b1], steel, HP)                    # a swag along the hip
    s.rough(0.004, 7.0, mats=[iron]); s.rough(0.006, 5.0, mats=[cloth])
    fc = Vector((0, fy - 0.05, fz))
    def paint(co, no, mn):
        if mn == 'iron':
            g = mottle(co, 9.0, 0.72, 1.0)
            streak = noise.noise(Vector((co.x * 11, co.y * 11, co.z * 1.3)))                                             # runs down the plates
            r = fade(mottle(co, 2.3, 0, 1, 4) * 0.62 + (streak * 0.5 + 0.5) * 0.5 + 0.22 * fade(co.z, 1.2, 0.0), 0.62, 0.86)
            soot = 1 - 0.8 * fade((co - fc).length * (1.0 if co.z > fz else 1.5), 0.62, 0.2)                              # scorched around the furnace, most above it
            soot *= 1 - 0.7 * fade(co.z, 2.95, 3.2) * fade(co.y, 0.2, 0.4)                                                # stack mouths
            cr, cg, cb = lerp(0.36, 0.86, r), lerp(0.48, 0.64, r), lerp(0.7, 0.42, r)
            return (cr * g * soot, cg * g * soot, cb * g * soot)
        if mn == 'chain':
            g = mottle(co, 14.0, 0.6, 1.0); r = fade(mottle(co, 5.0, 0, 1, 9), 0.5, 0.75)
            return (g, g * (1 - 0.3 * r), g * (1 - 0.5 * r))
        if mn == 'cloth':
            g = mottle(co, 6.0, 0.55, 1.0) * (0.45 + 0.55 * fade(co.z, 0.65, 1.5)); return (g, g * 0.9, g * 0.85)
        if mn == 'skull':
            g = mottle(co, 16.0, 0.7, 1.0) * (0.7 + 0.3 * fade(co.z, 2.9, 3.15)); return (g, g * 0.95, g * 0.85)
        if mn == 'key': g = mottle(co, 20.0, 0.6, 1.0); return (g, g * 0.95, g * 0.8)
        return None
    K.paint = paint
    K.views = [('head', None, 1, 18, 4, 1.5, (0, 0, 3.12)), ('chest', None, 1, -12, 2, 2.6, (0, 0, 2.45)), ('belt', None, 1, -28, 0, 2.4, (0, 0, 1.3)), ('backtop', None, 1, 160, 20, 3.0, (0, 0, 2.6))]
    return s
