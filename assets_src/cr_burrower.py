# THE BURROWER - lives under the floor. A pale eyeless worm whose end is a round lamprey maw, wearing a crown of the broken floor it
# pushed up (when submerged only that mound shows), with two long starved arms ending in digging claws. Rest pose sits below z=0.
import math
from mathutils import Vector
from cr_lib import *

def torus(s, c, ax1, ax2, r1, r2, th, m, wd, seg=10, n=4, smooth=True, mod=None):
    c = Vector(c); a1 = Vector(ax1).normalized(); a2 = Vector(ax2).normalized(); nz = a1.cross(a2).normalized(); loops = []
    for i in range(seg):
        t = 2 * math.pi * i / seg; rad = a1 * math.cos(t) * r1 + a2 * math.sin(t) * r2; out = (a1 * math.cos(t) * r2 + a2 * math.sin(t) * r1).normalized(); vs = []
        for j in range(n):
            u = 2 * math.pi * j / n + math.pi / 4; k = th * (mod(t) if mod else 1.0); v = s.bm.verts.new(c + rad + out * math.cos(u) * k + nz * math.sin(u) * k); s.w(v, wd); vs.append(v)
        loops.append(vs)
    fs = []
    for i in range(seg):
        A = loops[i]; B = loops[(i + 1) % seg]
        for j in range(n): fs.append(s.bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])))
    s._fin(fs, m, smooth)

def slab(s, poly, th, m, wd, nrm, inset=0.12, drop=0.014):
    """a chunk of broken floor: chamfered top polygon (fan from the centre so it can take paint), sides, bottom"""
    k = len(poly); c = sum(poly, Vector()) / k; nrm = Vector(nrm).normalized()
    mk = lambda p: s.bm.verts.new(p)
    cv = mk(c + nrm * 0.004); ti = [mk(c + (p - c) * (1 - inset)) for p in poly]; to = [mk(p - nrm * drop) for p in poly]; bo = [mk(c + (p - c) * 0.9 - nrm * th) for p in poly]
    for v in [cv] + ti + to + bo: s.w(v, wd)
    fs = []
    for i in range(k):
        j = (i + 1) % k
        fs += [s.bm.faces.new((cv, ti[i], ti[j])), s.bm.faces.new((ti[i], to[i], to[j], ti[j])), s.bm.faces.new((to[i], bo[i], bo[j], to[j]))]
    fs.append(s.bm.faces.new(bo[::-1])); s._fin(fs, m, False)

def build(K):
    s = K.S(); J = K.J; M = K.M
    skin = M('skin', (0.9, 0.8, 0.75), rough=0.6); gum = M('gum', (0.62, 0.3, 0.3), rough=0.4); maw = M('maw', (0.45, 0.07, 0.07), rough=0.35)
    teeth = M('teeth', (0.88, 0.83, 0.68), rough=0.35); claw = M('claw', (0.34, 0.28, 0.22), rough=0.4); dark = M('dark', (0.03, 0.02, 0.02), rough=1.0)
    conc = M('floor', (0.6, 0.58, 0.54), rough=0.9); tile = M('tile', (0.62, 0.6, 0.5), rough=0.6); dirt = M('dirt', (0.36, 0.26, 0.17), rough=1.0); rust = M('rebar', (0.42, 0.22, 0.12), rough=0.7)
    RT, HD = 'root', 'head'
    def rnd(i, k=0.0): return noise.noise(Vector((i * 3.17 + 0.5, k * 5.3 + 1.7, 0.31 + i * 0.7)))          # deterministic -0.5..0.5-ish
    # ------------------------------------------------------------ worm trunk -> head -> maw.  control rows: z, y, radius
    n_ = Vector((0, -0.8, 0.6)); X = Vector((1, 0, 0)); v_ = Vector((0, 0.6, 0.8)); Mc = Vector((0, -0.36, -0.3)); R = 0.31
    TR = [(-2.7, 0.14, 0.22), (-2.3, 0.14, 0.3), (-1.8, 0.12, 0.31), (-1.4, 0.1, 0.32), (-1.05, 0.08, 0.33), (-0.8, 0.05, 0.36), (-0.68, 0.02, 0.39)]
    def tw(z):
        t = fade(z, -1.9, -0.95); return {RT: 1 - t, HD: t}
    rings = []; z = -2.7
    while z < -0.69:
        y, r = interp(TR, z); r *= 1 + 0.05 * math.cos(2 * math.pi * z / 0.21); rings.append(((0, y, z), r, r * 0.94, tw(z))); z += 0.07
    bend = [((0, -0.03, -0.57), 0.405), ((0, -0.065, -0.52), 0.4), ((0, -0.1, -0.47), 0.425), (Mc - n_ * 0.27, 0.39), (Mc - n_ * 0.2, 0.415), (Mc - n_ * 0.14, 0.365), (Mc - n_ * 0.08, 0.375), (Mc - n_ * 0.03, 0.33), (Mc, R)]
    rings += [(p, r, r * 0.95, HD) for p, r in bend]
    s.sweep(rings, skin, n=16, caps=('round', None))
    # the maw: lips, gums, a closed bowl going down to the throat, three rings of teeth
    torus(s, Mc + n_ * 0.0, X, v_, R + 0.0, R + 0.0, 0.052, skin, HD, seg=36, n=6, mod=lambda a: 1 + 0.3 * math.sin(a * 12) + 0.15 * math.sin(a * 5 + 1))
    torus(s, Mc - n_ * 0.015, X, v_, R - 0.07, R - 0.07, 0.05, gum, HD, seg=36, n=6, mod=lambda a: 1 + 0.25 * math.sin(a * 18 + 2))
    prof = [(0.275, 0.03), (0.215, 0.1), (0.15, 0.185), (0.08, 0.26)]; seg = 16; loops = []
    for r, d in prof:
        vs = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; bv = s.bm.verts.new(Mc - n_ * d + (X * math.cos(a) + v_ * math.sin(a)) * r); s.w(bv, HD); vs.append(bv)
        loops.append(vs)
    cen = s.bm.verts.new(Mc - n_ * 0.31); back = s.bm.verts.new(Mc - n_ * 0.4); s.w(cen, HD); s.w(back, HD); fs = []
    for A, B in zip(loops, loops[1:]):
        for i in range(seg): fs.append(s.bm.faces.new((A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg])))
    for i in range(seg): fs.append(s.bm.faces.new((loops[-1][i], cen, loops[-1][(i + 1) % seg]))); fs.append(s.bm.faces.new((loops[0][(i + 1) % seg], back, loops[0][i])))
    s._fin(fs, maw, True)
    for cnt, r, d, ln, tr, lean in ((15, 0.262, 0.03, 0.2, 0.036, 1.0), (12, 0.2, 0.1, 0.15, 0.03, 0.7), (9, 0.135, 0.18, 0.11, 0.024, 0.45)):
        for i in range(cnt):
            a = 2 * math.pi * (i + 0.5 * (cnt % 2)) / cnt; rad = X * math.cos(a) + v_ * math.sin(a); b = Mc - n_ * d + rad * r; l2 = ln * (1 + 0.5 * rnd(i, cnt))
            s.spike(b - n_ * 0.02 + rad * 0.01, b + (n_ - rad * lean).normalized() * l2, tr, teeth, HD, n=6, bend=tuple(n_ * 0.035 + rad * 0.02))
    for i in range(18):                                                                                         # fringe of feelers around the lip
        a = 2 * math.pi * i / 18; rad = X * math.cos(a) + v_ * math.sin(a); b = Mc + rad * (R + 0.045) + n_ * 0.03
        s.spike(b - n_ * 0.03, b + (n_ * 0.6 + rad * 0.8).normalized() * (0.07 + 0.05 * abs(rnd(i, 3))), 0.016, skin, HD, n=4)
    for i in range(9):                                                                                          # vertebrae pushing through the back
        zz = -0.75 - i * 0.21; y, r = interp(TR, zz); s.spike((0, y + r * 0.9, zz), (0, y + r + 0.075, zz - 0.03), 0.045, skin, tw(zz), n=5, rb=0.07)
    # ------------------------------------------------------------ crown: a plug of earth behind the head, capped with the broken floor
    DM = [(0.04, 0.34, 0.84, 0.56), (-0.12, 0.33, 0.72, 0.5), (-0.3, 0.3, 0.56, 0.42), (-0.5, 0.24, 0.45, 0.34), (-0.68, 0.16, 0.36, 0.28)]
    s.sweep([((0, y, z), ra, rb, HD, 2.3) for z, y, ra, rb in DM], dirt, n=16, caps=(0.03, 'round'))
    C0 = Vector((0, 0.16, 0)); YS = 0.92
    def dome(x, y): rho = math.hypot(x - C0.x, (y - C0.y) / YS) / 0.95; return 0.2 * (1 - rho * rho) - 0.02
    def put(poly2, lift, tilt, th, m, idx):
        cx = sum(p[0] for p in poly2) / len(poly2); cy = sum(p[1] for p in poly2) / len(poly2); h = dome(cx, cy) + lift
        gx = -0.42 * (cx - C0.x) + tilt[0]; gy = -0.42 * (cy - C0.y) + tilt[1]; nr = Vector((-gx, -gy, 1)).normalized()      # plane z = h + gx*dx + gy*dy
        poly = [Vector((cx + (x - cx) * 0.93, cy + (y - cy) * 0.93, h + gx * (x - cx) + gy * (y - cy))) for x, y in poly2]
        slab(s, poly, th, m, HD, nr); return poly, nr
    def pol(r, a): return (C0.x + r * math.cos(a), C0.y + r * math.sin(a) * YS)
    def notch(cx, cy): return (abs(cx) < 0.46 and cy < -0.14) or (abs(cx) > 0.52 and -0.36 < cy < 0.22)                    # room for the maw and for the arms
    tops = []
    c6 = [pol(0.27 * (1 + 0.3 * rnd(i, 1)), 2 * math.pi * (i + 0.2 * rnd(i, 2)) / 6) for i in range(6)]
    tops.append(put(c6, 0.02, (0.05, -0.08), 0.1, conc, 0))
    idx = 1
    for N, r0, r1, off in ((6, 0.31, 0.6, 0.3), (10, 0.64, 0.93, 0.0)):
        ang = [2 * math.pi * (i + off + 0.5 * rnd(i, N)) / N for i in range(N)]
        for i in range(N):
            a0 = ang[i]; a1 = ang[(i + 1) % N] + (2 * math.pi if i == N - 1 else 0); am = (a0 + a1) / 2; ro = r1 * (1 + 0.22 * rnd(i, N + 2))
            p2 = [pol(r0, a0), pol(r0 * 0.98, am), pol(r0, a1), pol(ro * (1 + 0.1 * rnd(i, 7)), a1), pol(ro * 1.04, am + 0.1 * rnd(i, 9)), pol(ro, a0)]
            cx = sum(p[0] for p in p2) / 6; cy = sum(p[1] for p in p2) / 6; idx += 1
            if notch(cx, cy): continue
            tops.append(put(p2, 0.035 * rnd(idx, 4) + (0.03 if N == 6 else 0), (0.3 * rnd(idx, 5), 0.3 * rnd(idx, 6)), 0.08 + 0.05 * abs(rnd(idx, 8)), conc, idx))
    for k, (poly, nr) in enumerate(tops):                                                                       # floor tiles still stuck to some slabs
        if k % 3 == 1: continue
        c = sum(poly, Vector()) / len(poly); q = [c + (p - c) * (0.8 - 0.12 * (k % 2)) + nr * 0.022 for p in poly[:len(poly) - (k % 2)]]
        slab(s, q, 0.03, tile, HD, nr, inset=0.08, drop=0.006)
    for i in range(12):                                                                                         # rubble and clods
        a = 2 * math.pi * (i + 0.4 * rnd(i, 11)) / 12; r = 0.3 + 0.55 * abs(rnd(i, 12)) * 1.6; x, y = pol(min(r, 0.86), a)
        if notch(x, y): continue
        d = 0.07 + 0.08 * abs(rnd(i, 13))
        if i % 2: s.box((d * 1.5, d, d * 0.8), (x, y, dome(x, y) + 0.05), conc, HD, rot=(40 * rnd(i, 14), 50 * rnd(i, 15), 180 * rnd(i, 16)), bev=0.006)
        else: s.sph((d * 1.6, d * 1.4, d), (x, y, dome(x, y) + 0.02), dirt, HD, seg=6)
    for i, (x, y, dx, dy) in enumerate(((0.5, 0.66, 0.2, 0.3), (-0.62, 0.42, -0.35, 0.12), (-0.2, 0.92, -0.1, 0.32))):  # bent rebar
        z0 = dome(x, y) - 0.02
        s.sweep([((x, y, z0), 0.014, 0.014, HD), ((x + dx * 0.5, y + dy * 0.5, z0 + 0.06), 0.014, 0.014, HD), ((x + dx, y + dy, z0 + 0.2 + 0.08 * i), 0.014, 0.014, HD), ((x + dx * 1.1 - 0.05, y + dy * 1.2, z0 + 0.34 + 0.06 * i), 0.013, 0.013, HD)], rust, n=5)
    for i in range(14):                                                                                         # roots trailing from the plug
        a = math.radians(-20 + i * 17); zz = -0.08 - 0.3 * abs(rnd(i, 21)); t_ = interp(DM, zz); b = Vector((math.cos(a) * t_[1] * 0.97, t_[0] + math.sin(a) * t_[2] * 0.97, zz))
        s.spike(b, b + Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, -0.25 - 0.3 * abs(rnd(i, 22)))), 0.016, dirt, HD, n=4, bend=(0.05 * rnd(i, 23), 0.05 * rnd(i, 24), 0))
    # ------------------------------------------------------------ arms: starved, two bones showing in the forearm, digging claws
    for sx, sf in ((1, '.L'), (-1, '.R')):
        UA, FA, HN = 'upperarm' + sf, 'forearm' + sf, 'hand' + sf; A, B = J[UA]; C = J[FA][1]; D = J[HN][1]
        s.sweep([(A + Vector((-sx * 0.2, 0, -0.12)), 0.15, 0.17, RT), (A + Vector((-sx * 0.02, 0, 0.0)), 0.13, 0.14, {RT: 0.5, UA: 0.5}), (A.lerp(B, 0.12), 0.105, 0.11, UA), (A.lerp(B, 0.3), 0.082, 0.09, UA), (A.lerp(B, 0.6), 0.06, 0.066, UA), (A.lerp(B, 0.88), 0.062, 0.066, UA),
                 (B + Vector((0, 0.01, 0)), 0.088, 0.092, {UA: 0.5, FA: 0.5}), (B.lerp(C, 0.12), 0.07, 0.075, FA), (B.lerp(C, 0.35), 0.058, 0.066, FA), (B.lerp(C, 0.7), 0.044, 0.056, FA), (B.lerp(C, 0.92), 0.05, 0.05, FA),
                 (C, 0.064, 0.058, {FA: 0.5, HN: 0.5})], skin, n=9, caps=(None, None))
        s.spike(B + Vector((0, 0.05, -0.02)), B + Vector((sx * 0.02, 0.17, -0.1)), 0.045, skin, {UA: 0.5, FA: 0.5}, n=5)                 # point of the elbow
        s.sweep([(B.lerp(C, 0.06) + Vector((0, 0.045, 0)), 0.03, 0.03, FA), (B.lerp(C, 0.5) + Vector((sx * 0.01, 0.05, 0)), 0.024, 0.026, FA), (B.lerp(C, 0.97) + Vector((sx * 0.02, 0.03, 0)), 0.03, 0.03, FA)], skin, n=5)   # ulna
        for k in (-1, 1): s.sweep([(B.lerp(C, 0.5) + Vector((k * 0.024, -0.042, 0)), 0.01, 0.01, FA), (B.lerp(C, 0.78) + Vector((k * 0.02, -0.045, 0)), 0.012, 0.012, FA), (C + Vector((k * 0.03, -0.04, 0.04)), 0.011, 0.011, HN)], skin, n=4)  # tendons
        for k in (-1, 1): s.sph((0.06, 0.06, 0.06), C + Vector((k * 0.055, 0.01, 0)), skin, {FA: 0.5, HN: 0.5}, seg=6)             # wrist bones
        tips = hand(s, C + Vector((0, 0, 0.02)), (0, -0.08, 1), 0.165, skin, HN, nail=None, fingers=4, spread=36, curl=(0, -0.42, 0), thumb=False, palm_up=(0, 1, 0), n=6)
        for i, tp_ in enumerate(tips):
            d = (tp_ - C); d.x *= 1.5; d = (d.normalized() + Vector((0, -0.25, 0))).normalized()
            s.sph((0.05, 0.05, 0.05), tp_ - d * 0.02, skin, HN, seg=6)
            s.spike(tp_ - d * 0.035, tp_ + d * (0.3 - 0.04 * abs(i - 1.5)) + Vector((0, -0.1, 0)), 0.034, claw, HN, n=6, bend=(0, 0.035, 0), rb=0.02)
        tb = C + Vector((-sx * 0.07, -0.02, 0.07))                                                                # inner thumb hook
        s.sweep([(tb + Vector((sx * 0.03, 0, -0.02)), 0.026, 0.026, HN), (tb + Vector((-sx * 0.06, -0.04, 0.06)), 0.024, 0.024, HN), (tb + Vector((-sx * 0.1, -0.1, 0.13)), 0.02, 0.02, HN)], skin, n=5, caps=(None, 'round'))
        s.spike(tb + Vector((-sx * 0.09, -0.09, 0.12)), tb + Vector((-sx * 0.13, -0.26, 0.26)), 0.026, claw, HN, n=6, bend=(0, 0.03, 0), rb=0.017)
    # clods stuck to the head
    for i in range(7):
        a = math.radians(30 + i * 47); p = Vector((math.cos(a) * 0.4, -0.05 + math.sin(a) * 0.36, -0.42 - 0.1 * abs(rnd(i, 31))))
        if p.y < -0.2 and abs(p.x) < 0.33: continue
        s.sph((0.16, 0.14, 0.11), p, dirt, HD, seg=6)
    s.rough(0.012, 6.0, mats=[skin]); s.rough(0.03, 4.0, mats=[dirt]); s.rough(0.004, 30.0, mats=[skin], seed=4.0)
    def paint(co, no, mn):
        if mn == 'skin':
            g = mottle(co, 5.0, 0.8, 1.0) * mottle(co, 16.0, 0.88, 1.0, 3)
            dm = (co - Mc).length; flush = fade(dm, 0.5, 0.28)                                                      # raw pink toward the lips
            dty = max(fade(co.z, -0.75, -0.3) * fade(co.y, -0.35, 0.1) * (1 - flush), fade(co.z, -1.7, -0.6) * fade(abs(co.x), 0.36, 0.46)) * fade(mottle(co, 4.0, 0, 1, 8), 0.08, 0.55)   # dirt on the back of the head and the hands
            vein = 1 - 0.32 * fade(abs(noise.noise(co * 5.5 + Vector((7, 3, 1)))), 0.05, 0.0)                       # blue veins under thin skin
            r, g2, b = g * vein, g * vein * (1 - 0.22 * flush), g * (1 - 0.2 * flush) * (0.97 + 0.03 * vein)
            return (lerp(r, 0.36, dty), lerp(g2, 0.26, dty), lerp(b, 0.17, dty))
        if mn == 'floor':
            g = mottle(co, 7.0, 0.62, 1.0) * mottle(co, 23.0, 0.8, 1.0, 2) * mottle(co, 1.6, 0.6, 1.0, 17); st = fade(mottle(co, 3.0, 0, 1, 6), 0.5, 0.75); return (g, g * (1 - 0.14 * st), g * (1 - 0.3 * st))
        if mn == 'tile': g = mottle(co, 9.0, 0.7, 1.0); st = fade(mottle(co, 4.0, 0, 1, 12), 0.5, 0.8); return (g * (1 - 0.25 * st), g * (1 - 0.3 * st), g * (1 - 0.4 * st))
        if mn == 'dirt': g = mottle(co, 8.0, 0.55, 1.0) * mottle(co, 25.0, 0.75, 1.0, 4); return (g, g * 0.96, g * 0.9)
        if mn == 'maw': d = fade((co - Mc).dot(n_), -0.02, -0.3); k = 1 - 0.9 * d; return (k, k, k)
        if mn == 'teeth': d = fade((co - Mc).dot(n_), -0.2, 0.05); g = 0.55 + 0.45 * d; return (g, g * 0.93, g * 0.78)
        if mn == 'gum': g = mottle(co, 14.0, 0.7, 1.0); return (g, g * 0.9, g * 0.9)
        if mn == 'claw': g = mottle(co, 12.0, 0.6, 1.0); return (g, g, g)
        return None
    K.paint = paint
    K.views = [('maw', None, 1, 0, 35, 1.9, (0, -0.3, -0.3)), ('crown', None, 1, 30, 55, 3.0, (0, 0.1, 0.0)), ('hand', 'grab', 5, 62, 12, 1.5, (0.95, -0.75, 0.45)),
               ('player view', 'surface', 12, 8, 40, 3.2, (0, -0.1, 0.3)), ('grab front', 'grab', 5, 0, 25, 3.4, (0, -0.2, 0.3)), ('grab side', 'grab', 5, 80, 8, 3.6, (0, -0.2, 0.0))]
    return s
