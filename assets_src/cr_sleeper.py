# THE SLEEPER - 5 m toad / crocodile / bear. Broad flat head, huge underbite jaw of peg teeth, three lidded amber eyes across the brow,
# neck rolls, humped back with a ridge of bony plates, sagging pale belly, four splayed limbs with big clawed feet, heavy tail.
import math
from mathutils import Vector
from cr_lib import *

def sgp(c, e): return math.copysign(abs(c) ** (2 / e), c)

def build(K):
    s = K.S(); J = K.J; M = K.M
    hide = M('hide', (0.82, 0.73, 0.57), rough=0.85); plate = M('plate', (0.62, 0.57, 0.46), rough=0.6); claw = M('claw', (0.2, 0.17, 0.14), rough=0.4)
    teeth = M('teeth', (0.86, 0.82, 0.66), rough=0.35); maw = M('maw', (0.42, 0.1, 0.1), rough=0.4); tongue = M('tongue', (0.6, 0.25, 0.26), rough=0.35)
    dark = M('dark', (0.03, 0.02, 0.02), rough=1.0); eye = M('eye', (1.0, 0.68, 0.18), emit=(1.0, 0.55, 0.08), estr=4.0)
    HD, JW, NK = 'head', 'jaw', 'neck'
    def wy(y):
        if y > 2.0: return 'tail'
        if y > 1.6: t = fade(y, 1.6, 2.0); return {'rear': 1 - t, 'tail': t}
        if y > 0.9: return 'rear'
        if y > 0.3: t = fade(y, 0.3, 0.9); return {'body': 1 - t, 'rear': t}
        if y > -0.45: return 'body'
        if y > -0.8: t = fade(y, -0.45, -0.8); return {'body': 1 - t, NK: t}
        if y > -1.2: return NK
        t = fade(y, -1.2, -1.5); return {NK: 1 - t, HD: t}
    # ------------------------------------------------------------ body: tail tip -> hump -> neck.  rows: y, centre z, half width, half height, squareness
    BT = [(2.98, 0.99, 0.06, 0.06, 2.0), (2.62, 0.95, 0.2, 0.17, 2.0), (2.2, 0.9, 0.35, 0.3, 2.0), (1.8, 0.87, 0.5, 0.42, 2.1), (1.45, 0.88, 0.64, 0.53, 2.2), (1.1, 0.91, 0.83, 0.67, 2.3),
          (0.6, 0.97, 0.96, 0.76, 2.35), (0.1, 1.03, 0.99, 0.81, 2.35), (-0.35, 1.03, 0.93, 0.75, 2.3), (-0.7, 1.04, 0.82, 0.65, 2.2), (-1.0, 1.1, 0.68, 0.53, 2.2), (-1.3, 1.16, 0.6, 0.42, 2.2), (-1.5, 1.18, 0.5, 0.3, 2.2)]
    def tor(y): return interp(BT, y)
    def roll(y):
        """fat rolls behind the skull: sharp creases, round bulges; fine transverse wrinkling elsewhere"""
        k = fade(y, -0.55, -0.7) * fade(y, -1.42, -1.3)
        return 1 + k * (-0.07 + 0.15 * abs(math.sin(math.pi * (y + 0.62) / 0.25)) ** 0.6) + (1 - k) * 0.012 * math.sin(y * 29.0) * fade(y, 2.6, 2.0)
    ys = [2.98 - 0.12 * i for i in range(30)] + [-0.52 - 0.04 * i for i in range(25)]
    rows = []
    for y in ys:
        z, ra, rb, q = tor(y); m_ = roll(y); rows.append(((0, y, z - rb * (m_ - 1) * 0.3), ra * m_, rb * m_, wy(y), q))
    s.sweep(rows, hide, n=20, caps=(0.1, None))
    # the belly: a slack pale sack slung under the ribs
    s.sweep([((0, 1.45, 0.72), 0.4, 0.3, 'rear', 2.2), ((0, 1.05, 0.6), 0.7, 0.44, 'rear', 2.3), ((0, 0.55, 0.55), 0.8, 0.46, {'body': 0.5, 'rear': 0.5}, 2.4), ((0, 0.05, 0.54), 0.82, 0.45, 'body', 2.4),
             ((0, -0.4, 0.6), 0.74, 0.4, 'body', 2.3), ((0, -0.8, 0.7), 0.56, 0.32, {'body': 0.5, NK: 0.5}, 2.2)], hide, n=16, caps=('round', 'round'))
    def sp(y, a, off=0.0):
        """point on the body at station y, angle a from the top (+ = its left)"""
        z, ra, rb, q = tor(y); return Vector((sgp(math.sin(a), q) * (ra + off), y, z + sgp(math.cos(a), q) * (rb + off)))
    def fold(y, r, a0, a1, off=-0.02, dy=0.05, k=9, sink=0.0):
        """a roll of skin wrapped over the body"""
        pts = []
        for i in range(k):
            t = i / (k - 1); a = math.radians(lerp(a0, a1, t)); rr = r * (0.55 + 0.45 * math.sin(math.pi * t)); yy = y + dy * math.sin(t * 7.0 + y * 3)
            pts.append((sp(yy, a, off - sink * (1 - math.sin(math.pi * t))), rr, rr, wy(yy)))
        s.sweep(pts, hide, n=6, caps=('round', 'round'))
    for y, r, a0, a1 in ((-0.36, 0.13, 50, 120), (1.0, 0.12, 55, 118), (1.66, 0.11, 20, 112)):
        fold(y, r, a0, a1, off=-0.085, dy=0.1)
        if a0 > 0: fold(y, r, -a0, -a1, off=-0.085, dy=-0.1)
    for y in (-0.3, 0.15, 0.6, 1.05): fold(y, 0.11, 125, 235, off=-0.08, dy=0.03)                                           # belly creases
    # ridge of bony plates down the spine + two rows of scutes
    i = 0; y = -1.18
    while y < 2.8:
        z, ra, rb, q = tor(y); h = interp([(-1.2, 0.12), (-0.6, 0.24), (0.1, 0.4), (0.9, 0.34), (1.8, 0.22), (2.8, 0.08)], y)[0] * (1 + 0.18 * math.sin(i * 2.4)); w = 0.4 * h + 0.03
        s.spike((0, y, z + rb - 0.05), (0, y + h * 0.35, z + rb + h), 0.05 + h * 0.06, plate, wy(y), n=6, rb=w, bend=(0, -h * 0.08, 0))
        if -1.0 < y < 2.3:
            for sx in (1, -1):
                for a, hh in ((sx * 0.4, 0.1), (sx * 0.8, 0.06)):
                    b = sp(y + 0.12, a, -0.03); nr = (b - Vector((0, y + 0.12, z))).normalized(); s.spike(b, b + nr * (hh + 0.03) + Vector((0, 0.06, 0)), 0.09, plate, wy(y + 0.12), n=5, rb=0.12)
        y += w * 1.45 + 0.08; i += 1
    # warts
    for k in range(14):
        a = math.radians(32 + (k * 47) % 44) * (1 if k % 2 else -1); y = -1.1 + (k * 0.618 * 3.1) % 3.2; d = 0.16 + 0.18 * ((k * 7) % 5) / 5; b = sp(y, a, -d * 0.36)
        s.sph((d, d, d), b, hide, wy(y), seg=6)
    # ------------------------------------------------------------ legs
    def foot(C, lo, sx, yaw):
        c = Vector((C.x, C.y, 0.0)); f = Vector((sx * math.sin(yaw), -math.cos(yaw), 0)); sd = Vector((sx * math.cos(yaw), math.sin(yaw), 0))
        s.sph((0.5, 0.56, 0.27), c + f * 0.04 + Vector((0, 0, 0.125)), hide, lo, seg=10)
        for i in range(4):
            fr = (i - 1.5) / 1.5; an = fr * 0.52; td = (f * math.cos(an) + sd * math.sin(an)).normalized(); b = c + f * 0.14 + sd * fr * 0.15 + Vector((0, 0, 0.1)); ln = 0.3 - abs(fr) * 0.05
            m_ = b + td * ln * 0.55 + Vector((0, 0, 0.035)); t_ = b + td * ln + Vector((0, 0, -0.02))
            s.sweep([(b, 0.085, 0.08, lo), (m_, 0.092, 0.085, lo), (t_, 0.075, 0.065, lo)], hide, n=7, caps=(None, 'round'))
            s.sph((0.12, 0.1, 0.07), m_ + Vector((0, 0, 0.065)), hide, lo, seg=6)                                   # knuckle
            s.spike(t_ - td * 0.03 + Vector((0, 0, 0.02)), t_ + td * 0.27 + Vector((0, 0, -0.075)), 0.055, claw, lo, n=6, bend=(0, 0, 0.06))
        s.spike(c - f * 0.2 + sd * 0.02 + Vector((0, 0, 0.1)), c - f * 0.42 + Vector((0, 0, 0.02)), 0.05, claw, lo, n=6, bend=(0, 0, 0.04))      # heel spur
    for up, lo, sx, front in (('upfl', 'lofl', 1, True), ('upfr', 'lofr', -1, True), ('upbl', 'lobl', 1, False), ('upbr', 'lobr', -1, False)):
        A, B = J[up]; C = J[lo][1]; r = 1.0 if front else 1.12; par = 'body' if front else 'rear'; ky = 0.04 if front else -0.05
        s.sweep([(A + Vector((-sx * 0.16, 0, 0.12)), 0.38 * r, 0.44 * r, {par: 0.6, up: 0.4}), (A.lerp(B, 0.3), 0.31 * r, 0.36 * r, {par: 0.15, up: 0.85}), (A.lerp(B, 0.72), 0.24 * r, 0.27 * r, up),
                 (B + Vector((sx * 0.04, ky, 0.0)), 0.225 * r, 0.25 * r, {up: 0.5, lo: 0.5}), (B.lerp(C, 0.3), 0.205 * r, 0.22 * r, lo), (B.lerp(C, 0.52), 0.185 * r, 0.185 * r, lo),
                 (B.lerp(C, 0.6), 0.2 * r, 0.2 * r, lo), (B.lerp(C, 0.7), 0.175 * r, 0.18 * r, lo), (C + Vector((0, 0, 0.17)), 0.19 * r, 0.21 * r, lo)], hide, n=10, caps=(None, 'round'))
        s.sph((0.2, 0.22, 0.2), B + Vector((sx * 0.2, ky * 3, 0.02)), hide, {up: 0.5, lo: 0.5}, seg=8)            # callused elbow / knee
        s.spike(B + Vector((sx * 0.2, ky * 3, 0.02)), B + Vector((sx * 0.4, ky * 6, 0.1)), 0.06, plate, {up: 0.5, lo: 0.5}, n=5)
        foot(C, lo, sx, math.radians(24 if front else 38))
    # ------------------------------------------------------------ head (upper): cranium -> brow cliff -> flat snout
    HT = [(-1.28, 1.2, 0.57, 0.36, 2.2), (-1.5, 1.245, 0.66, 0.265, 2.4), (-1.7, 1.23, 0.69, 0.23, 2.5), (-1.8, 1.22, 0.68, 0.22, 2.5), (-1.9, 1.125, 0.65, 0.13, 2.6),
          (-2.1, 1.105, 0.56, 0.11, 2.6), (-2.25, 1.09, 0.44, 0.095, 2.5), (-2.33, 1.075, 0.3, 0.075, 2.4)]
    def hw(y): t = fade(y, -1.2, -1.5); return {NK: 1 - t, HD: t}
    s.sweep([((0, y, z), ra, rb, hw(y), q) for y, z, ra, rb, q in HT], hide, n=18, caps=(None, 'round'))
    def hd(y): return interp(HT, y)
    # lip rim of the upper jaw, palate, upper teeth
    side = [-1.5, -1.65, -1.8, -1.95, -2.08, -2.2, -2.29]
    def rim(tab, inset, zf, ys=side):
        L = [(Vector((tab(y)[1] - inset, y, zf(y)))) for y in ys]; R = [Vector((-p.x, p.y, p.z)) for p in L]
        return L + [Vector((L[-1].x * 0.55, L[-1].y - 0.045, L[-1].z)), Vector((R[-1].x * 0.55, R[-1].y - 0.045, R[-1].z))] + R[::-1]
    ub = lambda y: hd(y)[0] - hd(y)[2]                                                       # underside of the upper head
    s.sweep([(p, 0.05, 0.045, HD) for p in rim(hd, 0.03, lambda y: ub(y) + 0.035)], hide, n=6)
    s.sweep([((0, y, ub(y) + 0.012), hd(y)[1] * 0.86, 0.03, HD, 2.4) for y in (-1.5, -1.7, -1.9, -2.1, -2.26)], maw, n=12, caps=(0.03, 0.03))
    def peg(b, tip, r, wd):
        b = Vector(b); tip = Vector(tip); s.sweep([(b, r, r, wd), (b.lerp(tip, 0.55), r * 0.95, r * 0.95, wd), (tip, r * 0.62, r * 0.62, wd)], teeth, n=6, caps=(None, 'round'))
    for i, p in enumerate(rim(hd, 0.1, lambda y: ub(y) + 0.02, ys=[-1.58, -1.7, -1.82, -1.94, -2.05, -2.15, -2.24])):
        ln = 0.11 + 0.03 * math.sin(i * 2.3); peg(p, p + Vector((0, 0, -ln)), 0.034, HD)
    # nostrils, brow, the three eyes with their lids
    for sx in (1, -1):
        s.sph((0.09, 0.1, 0.05), (sx * 0.11, -2.26, 1.172), dark, HD, seg=6)
        s.sweep([((sx * 0.2, -2.3, 1.15), 0.03, 0.03, HD), ((sx * 0.13, -2.2, 1.2), 0.04, 0.035, HD), ((sx * 0.03, -2.25, 1.185), 0.03, 0.03, HD)], hide, n=5)
        s.sph((0.3, 0.34, 0.26), (sx * 0.56, -1.42, 1.02), hide, {HD: 0.5, JW: 0.5}, seg=8)                         # cheek web over the jaw hinge
    e = Vector((0, -0.94, 0.34)); ue = Vector((0, 0.34, 0.94)); X = Vector((1, 0, 0))
    s.sweep([((x, -1.79 + 0.05 * abs(x) / 0.6, 1.455 - 0.06 * (abs(x) / 0.6) ** 2), 0.065, 0.055, HD) for x in (-0.6, -0.42, -0.2, 0, 0.2, 0.42, 0.6)], hide, n=6)   # brow ridge
    for lid in ('lid0', 'lid1', 'lid2'):
        hg = J[lid][0]; E = hg + Vector((0, -0.045, -0.1))
        s.sph((0.25, 0.22, 0.25), E - e * 0.05, dark, HD, seg=8)                                                   # socket
        s.sph((0.2, 0.2, 0.2), E, eye, HD, seg=10)
        s.sph((0.04, 0.05, 0.17), E + e * 0.08, dark, HD, seg=6, rot=(-19.9, 0, 0))                                # slit pupil
        grid = []; R = 0.135                                                                                       # the lid: a thick flap of hide hinged at the brow
        for i in range(7):
            al = math.radians(lerp(-62, 88, i / 6)); row = []
            for j in range(7):
                be = math.radians(lerp(-78, 78, j / 6)); row.append(E + (e * math.cos(al) + ue * math.sin(al)) * (R * math.cos(be)) + X * (R * math.sin(be)))
            grid.append(row)
        s.sheet(grid, hide, [lid] * 7, thick=0.028)
        s.sweep([(E + (e * math.cos(-1.08) + ue * math.sin(-1.08)) * (R * math.cos(b_) + 0.012) + X * (R * math.sin(b_)), 0.022, 0.022, lid) for b_ in (-1.3, -0.65, 0, 0.65, 1.3)], hide, n=5)   # lid edge
    # ------------------------------------------------------------ lower jaw: wider than the skull, underbite
    JT = [(-1.3, 0.9, 0.52, 0.2, 2.2), (-1.52, 0.835, 0.69, 0.16, 2.4), (-1.75, 0.83, 0.73, 0.155, 2.5), (-1.97, 0.845, 0.69, 0.14, 2.5), (-2.15, 0.87, 0.6, 0.115, 2.5), (-2.3, 0.885, 0.47, 0.1, 2.4), (-2.38, 0.895, 0.32, 0.085, 2.3)]
    def jw(y): t = fade(y, -1.25, -1.5); return {NK: 0.6 * (1 - t), HD: 0.4 * (1 - t), JW: t}
    s.sweep([((0, y, z), ra, rb, jw(y), q) for y, z, ra, rb, q in JT], hide, n=18, caps=(None, 'round'))
    def jd(y): return interp(JT, y)
    jt = lambda y: jd(y)[0] + jd(y)[2]
    jside = [-1.52, -1.68, -1.84, -2.0, -2.14, -2.26, -2.34]
    s.sweep([(p, 0.055, 0.05, JW) for p in rim(jd, 0.035, lambda y: jt(y) - 0.02, ys=jside)], hide, n=6)
    s.sweep([((0, y, jt(y) - 0.02), jd(y)[1] * 0.84, 0.03, JW, 2.4) for y in (-1.52, -1.72, -1.95, -2.15, -2.3)], maw, n=12, caps=(0.03, 0.03))
    s.sweep([((0, -1.5, 0.99), 0.2, 0.05, JW), ((0, -1.75, 1.0), 0.27, 0.06, JW), ((0, -2.0, 0.995), 0.24, 0.05, JW), ((0, -2.2, 0.99), 0.14, 0.035, JW)], tongue, n=8)
    for i, p in enumerate(rim(jd, 0.04, lambda y: jt(y) - 0.03, ys=[-1.6, -1.73, -1.86, -1.99, -2.11, -2.22, -2.31])):
        ln = 0.15 + 0.04 * math.sin(i * 1.7 + 1); peg(p, p + Vector((p.x * 0.03, 0, ln)), 0.04, JW)
    for sx in (1, -1): peg((sx * 0.2, -2.385, 0.95), (sx * 0.2, -2.4, 1.19), 0.05, JW)                                # two tusks
    # throat pouch, chin wattles
    s.sph((1.0, 1.0, 0.56), (0, -1.3, 0.74), hide, {NK: 0.6, JW: 0.4}, seg=12)
    for sx in (1, -1): s.sweep([((sx * 0.3, -1.5, 0.72), 0.07, 0.06, JW), ((sx * 0.34, -1.8, 0.69), 0.08, 0.06, JW), ((sx * 0.28, -2.1, 0.74), 0.06, 0.045, JW)], hide, n=6)
    s.rough(0.03, 2.6, mats=[hide]); s.rough(0.012, 8.0, mats=[hide], seed=3.0); s.rough(0.006, 14.0, mats=[plate])
    def paint(co, no, mn):
        if mn == 'hide':
            legy = max(fade(abs(co.y + 0.75), 0.42, 0.3), fade(abs(co.y - 1.27), 0.45, 0.33)); leg = legy * fade(abs(co.x), 0.55, 0.7) * fade(co.z, 0.9, 0.7); thr = fade(co.y, -1.1, -1.35)
            up = max(fade(co.z, lerp(0.62, 0.72, thr), lerp(1.08, 0.98, thr)), leg * 0.9) * (0.2 + 0.8 * fade(no.z, -0.92, -0.35))
            d = min(1.0, up); g = mottle(co, 3.2, 0.72, 1.0) * mottle(co, 11.0, 0.82, 1.0, 5)
            spot = fade(mottle(co, 6.5, 0, 1, 9), 0.6, 0.78)                                                         # dark toad blotches
            grime = 0.6 + 0.4 * fade(co.z, 0.0, 0.3)
            och = mottle(co, 1.7, 0, 1, 13); r, g_, b = lerp(1.0, 0.27, d), lerp(0.95, lerp(0.28, 0.24, och), d), lerp(0.86, lerp(0.27, 0.18, och), d)
            k = g * (1 - 0.5 * spot * (0.4 + 0.6 * d)) * grime
            return (r * k, g_ * k, b * k)
        if mn == 'plate': g = mottle(co, 9.0, 0.6, 1.0); t = fade(co.z, 0.9, 2.1); return (g * lerp(0.5, 1.0, t), g * lerp(0.47, 0.97, t), g * lerp(0.42, 0.9, t))
        if mn == 'teeth': g = mottle(co, 15.0, 0.75, 1.0); return (g, g * 0.93, g * 0.75)
        if mn == 'maw': g = fade(co.y, -1.4, -2.1); return (0.5 + 0.5 * g, 0.5 + 0.5 * g, 0.5 + 0.5 * g)
        return None
    K.paint = paint
    K.views = [('head', None, 1, 38, 12, 3.2, (0, -1.8, 1.05)), ('face', None, 1, 0, 6, 3.0, (0, -2.0, 1.05)), ('top', None, 1, 150, 40, None, None),
               ('wake', 'wake', 30, 22, 28, 3.0, (0, -1.7, 1.6))]
    return s
