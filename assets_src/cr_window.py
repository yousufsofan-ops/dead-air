# THE MAN IN THE WINDOW - 2.28 m, far too thin, black suit and bowler hat, stained shirt, porcelain face with two pit eyes
# (one bright glint each) and a too-wide smile sewn shut. Arms and fingers too long.
import math, random
from mathutils import Vector
from cr_lib import *

def se(c, e): return math.copysign(abs(c) ** (2 / e), c)

def surf(T, z, a, grow=0.0):
    """point on a vertical tube table T (rows z, cy, rx, ry, sq) at height z, angle a in degrees (0 = +X, 90 = back, 270 = front)"""
    cy, rx, ry, e = interp(T, z); r = math.radians(a)
    return Vector((se(math.cos(r), e) * (rx + grow), cy + se(math.sin(r), e) * (ry + grow), z))

def wblend(stops):
    def f(z):
        if z <= stops[0][0]: return stops[0][1]
        for (z0, b0), (z1, b1) in zip(stops, stops[1:]):
            if z <= z1:
                t = (z - z0) / ((z1 - z0) or 1); return b0 if b0 == b1 else {b0: 1 - t, b1: t}
        return stops[-1][1]
    return f

def dense(rings, k=2):
    out = []
    for a, b in zip(rings, rings[1:]):
        for i in range(k):
            t = i / k
            if t == 0: out.append(a); continue
            wa = {a[3]: 1.0} if isinstance(a[3], str) else a[3]; wb = {b[3]: 1.0} if isinstance(b[3], str) else b[3]
            wd = {n: wa.get(n, 0) * (1 - t) + wb.get(n, 0) * t for n in set(wa) | set(wb)}
            out.append((Vector(a[0]).lerp(Vector(b[0]), t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), wd))
    return out + [rings[-1]]

def dent(verts, centre, radius, depth, toward, flat=0.0):
    """push vertices near `centre` toward `toward`: a bowl, or a flat-bottomed pit when flat > 0"""
    c = Vector(centre); tw = Vector(toward)
    for v in verts:
        d = (v.co - c).length
        if d < radius: v.co += (tw - v.co).normalized() * depth * (1 - smooth(max(0.0, d - flat) / (radius - flat)))

def slot_tube(s, T, zs, gap, m, wd, n=18, grow=0.0):
    """vertical tube sampled from table T at heights zs, with a slot cut down the front: gap(z) = half-angle in degrees (0 = closed)"""
    loops = []
    for z in zs:
        cy, rx, ry, e = interp(T, z); g = gap(z); vs = []
        for j in range(n + 1):
            if j == n and g < 0.5: vs.append(vs[0]); break
            a = math.radians(270 + g + (360 - 2 * g) * j / n)
            v = s.bm.verts.new((se(math.cos(a), e) * (rx + grow), cy + se(math.sin(a), e) * (ry + grow), z)); s.w(v, wd(z) if callable(wd) else wd); vs.append(v)
        loops.append(vs)
    faces = []
    for a, b in zip(loops, loops[1:]):
        for j in range(n):
            q = []
            for v in (a[j], a[j + 1], b[j + 1], b[j]):
                if v not in q: q.append(v)
            if len(q) >= 3: faces.append(s.bm.faces.new(q))
    for lp, dz, z in ((loops[0], -0.006, zs[0]), (loops[-1], 0.006, zs[-1])):
        c = sum((v.co for v in lp[:n]), Vector()) / n; cv = s.bm.verts.new(c + Vector((0, 0, dz))); s.w(cv, wd(z) if callable(wd) else wd)
        for j in range(n): faces.append(s.bm.faces.new((lp[j], lp[j + 1], cv)))
    s._fin(faces, m, True)

def strip(s, secs, m, thick=0.006, sink=0.003, smooth_=False):
    """flat band lying on a surface. secs: (left point, right point, weights, outward normal hint). Closed box section, so it shades crisply."""
    vs = []
    for i, (a, b, wd, out) in enumerate(secs):
        a = Vector(a); b = Vector(b); p0 = Vector(secs[max(i - 1, 0)][0]).lerp(Vector(secs[max(i - 1, 0)][1]), 0.5); p1 = Vector(secs[min(i + 1, len(secs) - 1)][0]).lerp(Vector(secs[min(i + 1, len(secs) - 1)][1]), 0.5)
        nrm = (b - a).cross(p1 - p0)
        nrm = nrm.normalized() if nrm.length > 1e-9 else Vector(out).normalized()
        if nrm.dot(Vector(out)) < 0: nrm = -nrm
        q = [s.bm.verts.new(x) for x in (a - nrm * sink, b - nrm * sink, b + nrm * thick, a + nrm * thick)]
        for v in q: s.w(v, wd)
        vs.append(q)
    faces = []
    for a, b in zip(vs, vs[1:]):
        for i in range(4): faces.append(s.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])))
    faces.append(s.bm.faces.new(vs[0])); faces.append(s.bm.faces.new(vs[-1])); s._fin(faces, m, smooth_)

def xhand(s, wrist, d, back, thumb, size, flen, m, wd, nail=None, claw=0.0, curl=0.22, spread=9, n=6, lens=(0.9, 1.0, 0.94, 0.76)):
    """hand with knuckled 3-phalanx fingers. d = finger direction, back = normal of the back of the hand, thumb = side the thumb is on.
    size = palm length, flen = middle finger length, curl = radians bent toward the palm at every joint."""
    d = Vector(d).normalized(); back = Vector(back); back = (back - d * back.dot(d)).normalized()
    side = Vector(thumb); side = (side - d * side.dot(d) - back * side.dot(back)).normalized(); w0 = Vector(wrist); r = size * 0.115
    s.sweep([(w0, size * 0.3, size * 0.17, wd), (w0 + d * size * 0.5, size * 0.47, size * 0.17, wd), (w0 + d * size, size * 0.45, size * 0.13, wd)], m, n=8, sq=2.6, up=back)
    tips = []
    for i in range(4):
        f = 0.5 - i / 3.0; ang = math.radians(spread) * f * 2; cur = (d * math.cos(ang) + side * math.sin(ang)).normalized()
        p = w0 + d * size * (0.97 - abs(f) * 0.12) + side * f * size * 0.78; L = flen * lens[i]; rr = r * (1.0 if i < 3 else 0.86)
        rings = [(p - cur * size * 0.3 - back * rr * 0.2, rr * 1.0, rr * 0.9, wd), (p + back * rr * 0.25, rr * 1.25, rr * 1.2, wd)]
        for sg, (fl, rk) in enumerate(((0.44, 1.12), (0.31, 0.98), (0.25, 0.6))):
            cur = (cur * math.cos(curl) - back * math.sin(curl)).normalized(); q = p + cur * L * fl; th = 1 - sg * 0.13
            rings.append((p.lerp(q, 0.5), rr * 0.78 * th, rr * 0.76 * th, wd)); rings.append((q, rr * rk * th, rr * rk * th * 0.92, wd)); p = q
        s.sweep(rings, m, n=n, caps=(None, 'round'), up=back)
        if nail:
            if claw > 0: s.spike(p - cur * rr * 0.7, p + cur * claw - back * claw * 0.3, rr * 0.55, nail, wd, n=5)
            else: s.sweep([(p - cur * rr * 1.5 + back * rr * 0.42, rr * 0.5, rr * 0.16, wd), (p - cur * rr * 0.5 + back * rr * 0.42, rr * 0.55, rr * 0.16, wd), (p + cur * rr * 0.25 + back * rr * 0.2, rr * 0.4, rr * 0.12, wd)], nail, n=5, up=back)
        tips.append(p)
    tb = w0 + d * size * 0.28 + side * size * 0.38; td = (d * 0.62 + side * 0.72 - back * 0.3).normalized(); rt = r * 1.2; TL = flen * 0.6
    p1 = tb + td * TL * 0.5; td2 = (td * math.cos(curl) + d * math.sin(curl) * 0.7 - back * math.sin(curl) * 0.5).normalized(); p2 = p1 + td2 * TL * 0.5
    s.sweep([(tb - td * size * 0.22, rt * 1.15, rt * 1.05, wd), (tb + td * TL * 0.1, rt * 1.2, rt * 1.1, wd), (tb.lerp(p1, 0.6), rt * 0.85, rt * 0.8, wd), (p1, rt * 1.08, rt, wd),
             (p1.lerp(p2, 0.5), rt * 0.75, rt * 0.72, wd), (p2, rt * 0.6, rt * 0.55, wd)], m, n=n, caps=(None, 'round'), up=back)
    if nail and claw > 0: s.spike(p2 - td2 * rt * 0.6, p2 + td2 * claw, rt * 0.5, nail, wd, n=5)
    return tips

def build(K):
    s = K.S(); J = K.J; M = K.M; rnd = random.Random(5)
    suit = M('suit', (0.085, 0.085, 0.1), rough=0.85); shirt = M('shirt', (0.88, 0.86, 0.8), rough=0.8); tie = M('tie', (0.045, 0.04, 0.05), rough=0.4)
    face = M('face', (0.9, 0.87, 0.82), rough=0.28); pit = M('pit', (0.008, 0.008, 0.01), rough=1.0); glint = M('glint_eye', (0.95, 0.95, 1.0), emit=(0.9, 0.92, 1.0), estr=4.5)
    thread = M('thread', (0.11, 0.045, 0.045), rough=0.9); hair = M('hair', (0.035, 0.03, 0.03), rough=0.3); shoe = M('shoe', (0.04, 0.035, 0.035), rough=0.22)
    felt = M('hat', (0.06, 0.06, 0.07), rough=0.9); band = M('band', (0.025, 0.025, 0.03), rough=0.3); nail = M('nail', (0.55, 0.5, 0.46), rough=0.3); crack = M('crack', (0.16, 0.13, 0.12), rough=0.9)
    btn = M('button', (0.02, 0.02, 0.022), rough=0.3)
    mir = lambda p, sx: Vector((p.x * sx, p.y, p.z))
    # ---- jacket.  rows: z, centre y, half width, half depth, squareness
    T = [(0.985, 0.0, 0.16, 0.106, 2.7), (1.10, 0.0, 0.152, 0.1, 2.7), (1.22, 0.0, 0.139, 0.092, 2.6), (1.36, 0.0, 0.134, 0.09, 2.6), (1.50, 0.0, 0.15, 0.098, 2.6), (1.62, 0.0, 0.172, 0.105, 2.7),
         (1.72, 0.0, 0.205, 0.105, 2.9), (1.775, 0.0, 0.232, 0.098, 3.1), (1.81, 0.0, 0.215, 0.086, 3.0), (1.84, 0.0, 0.1, 0.07, 2.4)]
    wz = wblend([(1.1, 'hips'), (1.24, 'spine'), (1.5, 'spine'), (1.6, 'chest'), (1.82, 'chest'), (1.9, 'neck')])
    def gap(z):
        if z >= 1.37: return min(56.0, 43 * ((z - 1.37) / 0.43) ** 0.85 + (max(0, z - 1.8) / 0.04) * 13)
        if z <= 1.25: return 9 * (1.25 - z) / 0.265
        return 0.0
    zs = [0.985, 1.04, 1.10, 1.16, 1.22, 1.29, 1.33, 1.37, 1.41, 1.45, 1.50, 1.56, 1.62, 1.67, 1.72, 1.75, 1.775, 1.795, 1.81, 1.826, 1.84]
    slot_tube(s, T, zs, gap, suit, wz, n=26)
    # shirt and trousers under it (seen through the open front)
    s.tube([((0, 0, z), interp(T, z)[1] - 0.009, interp(T, z)[2] - 0.009, wz(z), 2.5) for z in [1.24 + i * 0.04 for i in range(15)] + [1.84]], shirt, n=40)
    s.tube([((0, 0, 0.94), 0.07, 0.07, 'hips'), ((0, 0, 0.99), 0.145, 0.092, 'hips', 2.6), ((0, 0, 1.13), 0.14, 0.09, 'hips', 2.6), ((0, 0, 1.26), 0.127, 0.081, wz(1.26), 2.6)], suit, n=16)
    edge = lambda z, sx, off=0.0, grow=0.0: surf(T, z, 270 + sx * (gap(z) + off), grow)
    front = Vector((0, -1, 0))
    for sx in (1, -1):
        # lapel (notched), then the collar round the back of the neck
        lz = [1.375 + i * 0.043 for i in range(9)]
        strip(s, [(edge(z, sx, -3.0, 0.001), edge(z, sx, 3 + 17 * ((z - 1.375) / 0.345) ** 0.8 + (5 if z > 1.7 else 0), 0.001), wz(z), front) for z in lz], suit, thick=0.008)
        strip(s, [(edge(z, sx, -3.0, 0.001), edge(z, sx, 3 + 12 * (1.84 - z) / 0.09, 0.001), wz(z), front) for z in (1.745, 1.78, 1.81, 1.832)], suit, thick=0.01)
        # hem edge piping of the open skirt, pocket flaps, breast welt
        strip(s, [(surf(T, 1.215, 270 + sx * a, 0.001), surf(T, 1.17, 270 + sx * a, 0.001), 'hips' if True else 0, mir(Vector((math.cos(math.radians(270 + a)), math.sin(math.radians(270 + a)), 0)), sx)) for a in (32, 40, 50, 58)], suit, thick=0.0035)
    strip(s, [(surf(T, 1.625, 270 + a, 0.001), surf(T, 1.605, 270 + a, 0.001), 'chest', (0.3, -1, 0)) for a in (24, 32, 40, 48)], suit, thick=0.005)
    for z in (1.335, 1.27): s.sph((0.02, 0.012, 0.02), surf(T, z, 270 + 4, 0.003), btn, wz(z), seg=8)
    s.sweep([(Vector((x, 0.07 + 0.012 * (1 - abs(x) / 0.1), z)), 0.022, 0.007, 'chest' if z < 1.83 else {'chest': 0.6, 'neck': 0.4}) for x, z in ((-0.105, 1.812), (-0.09, 1.842), (-0.05, 1.856), (0, 1.86), (0.05, 1.856), (0.09, 1.842), (0.105, 1.812))], suit, n=6)
    # shirt collar, tie
    s.tube([((0, 0.002, 1.815), 0.064, 0.064, 'chest'), ((0, 0.0, 1.845), 0.058, 0.06, {'chest': 0.6, 'neck': 0.4}), ((0, -0.002, 1.888), 0.05, 0.054, 'neck')], shirt, n=14, caps=(None, 0.001))
    for sx in (1, -1):
        strip(s, [(Vector((sx * 0.004, -0.058, 1.882)), Vector((sx * 0.046, -0.04, 1.886)), 'neck', front), (Vector((sx * 0.01, -0.07, 1.845)), Vector((sx * 0.056, -0.056, 1.845)), {'chest': 0.6, 'neck': 0.4}, front),
                  (Vector((sx * 0.034, -0.082, 1.808)), Vector((sx * 0.062, -0.074, 1.812)), 'chest', front)], shirt, thick=0.005, sink=0.004)
    s.sweep([(Vector((0, -0.066, 1.858)), 0.02, 0.012, {'chest': 0.6, 'neck': 0.4}), (Vector((0, -0.076, 1.835)), 0.017, 0.014, 'chest'), (Vector((0, -0.08, 1.812)), 0.011, 0.01, 'chest')], tie, n=8, sq=3.0)       # knot
    tz = [1.815, 1.76, 1.7, 1.62, 1.54, 1.46, 1.40, 1.375]
    strip(s, [(surf(T, z, 270, -0.009) + Vector((-(0.012 + 0.012 * (1.815 - z) / 0.44), 0, 0)), surf(T, z, 270, -0.009) + Vector((0.012 + 0.012 * (1.815 - z) / 0.44, 0, 0)), wz(z), front) for z in tz], tie, thick=0.005, sink=0.002)
    # ---- neck
    s.sweep([(Vector((0, 0, 1.82)), 0.044, 0.046, 'chest'), (Vector((0, 0, 1.89)), 0.037, 0.04, 'neck'), (Vector((0, -0.004, 1.965)), 0.04, 0.044, 'head')], face, n=10, caps=(None, None))
    # ---- sleeves, cuffs, hands
    for sx, sd in ((1, 'L'), (-1, 'R')):
        ua, fa, ha = 'upperarm.' + sd, 'forearm.' + sd, 'hand.' + sd; a, b = J[ua]; c = J[fa][1]
        s.sweep(dense([(a + Vector((-sx * 0.03, 0, -0.005)), 0.04, 0.05, {'chest': 0.7, ua: 0.3}), (a + Vector((sx * 0.004, 0, -0.045)), 0.053, 0.056, {'chest': 0.35, ua: 0.65}), (a.lerp(b, 0.3), 0.046, 0.05, ua), (a.lerp(b, 0.72), 0.041, 0.044, ua),
                 (b + Vector((0, 0.008, 0)), 0.042, 0.046, {ua: 0.5, fa: 0.5}), (b.lerp(c, 0.3), 0.04, 0.042, fa), (b.lerp(c, 0.7), 0.037, 0.038, fa), (b.lerp(c, 0.93), 0.038, 0.037, fa)]), suit, n=10, caps=('round', 0.001))
        s.sweep([(b.lerp(c, 0.88), 0.03, 0.028, fa), (c + Vector((0, 0, -0.012)), 0.031, 0.028, {fa: 0.7, ha: 0.3})], shirt, n=10, caps=(None, 0.001))                                  # shirt cuff
        for k in range(3): s.sph((0.011, 0.012, 0.011), b.lerp(c, 0.9 - k * 0.035) + Vector((sx * 0.012, 0.037, 0)), btn, fa, seg=6)
        xhand(s, c + Vector((0, 0, 0.012)), J[ha][1] - c, (sx, 0, 0), (0, -1, 0), 0.088, 0.2, face, ha, nail=nail, curl=0.13, spread=6)
    # ---- trousers, shoes
    for sx, sd in ((1, 'L'), (-1, 'R')):
        th, sh, ft = 'thigh.' + sd, 'shin.' + sd, 'foot.' + sd; a, b = J[th]; c = J[sh][1]; x = a.x
        s.sweep(dense([(a + Vector((0, 0, 0.04)), 0.07, 0.085, {'hips': 0.7, th: 0.3}), (a.lerp(b, 0.2), 0.068, 0.078, {'hips': 0.15, th: 0.85}), (a.lerp(b, 0.6), 0.055, 0.062, th), (b + Vector((0, -0.006, 0)), 0.05, 0.057, {th: 0.5, sh: 0.5}),
                 (b.lerp(c, 0.45), 0.046, 0.052, sh), (b.lerp(c, 0.9), 0.047, 0.056, sh), (c + Vector((0, -0.008, 0.012)), 0.049, 0.062, {sh: 0.8, ft: 0.2})]), suit, n=10, sq=2.3, caps=(None, 0.001))
        s.sweep([(a.lerp(b, t) + Vector((0, -lerp(0.08, 0.057, t) - 0.001, 0)), 0.004, 0.004, th) for t in (0.25, 0.5, 0.75, 0.97)] + [(b.lerp(c, t) + Vector((0, -lerp(0.056, 0.057, t) - 0.002, 0)), 0.004, 0.004, sh) for t in (0.2, 0.5, 0.85)], suit, n=4)   # pressed crease
        s.sweep([(Vector((x, 0.075, 0.042)), 0.033, 0.036, ft), (Vector((x, 0.025, 0.058)), 0.042, 0.052, {ft: 0.6, sh: 0.4}), (Vector((x, -0.07, 0.05)), 0.046, 0.042, ft), (Vector((x, -0.17, 0.036)), 0.044, 0.03, ft),
                 (Vector((x, -0.25, 0.028)), 0.034, 0.023, ft), (Vector((x, -0.285, 0.024)), 0.02, 0.018, ft)], shoe, n=12, sq=2.5)
        s.sweep([(Vector((x, 0.085, 0.008)), 0.036, 0.008, ft), (Vector((x, -0.07, 0.008)), 0.049, 0.008, ft), (Vector((x, -0.2, 0.008)), 0.045, 0.008, ft), (Vector((x, -0.295, 0.008)), 0.022, 0.008, ft)], pit, n=8, sq=3.0)   # sole
        s.box((0.066, 0.07, 0.024), (x, 0.05, 0.012), pit, ft, bev=0.004)                                                                                                                # heel
    # ---- head: narrow porcelain mask of a face
    HD = 'head'
    HT = [(1.925, -0.012, 0.03, 0.035, 2.2), (1.945, -0.014, 0.052, 0.062, 2.3), (1.98, -0.014, 0.066, 0.08, 2.3), (2.03, -0.012, 0.074, 0.092, 2.2), (2.08, -0.008, 0.08, 0.098, 2.2), (2.13, -0.004, 0.082, 0.102, 2.1),
          (2.18, 0.0, 0.08, 0.1, 2.0), (2.22, 0.002, 0.07, 0.088, 2.0), (2.25, 0.004, 0.045, 0.058, 2.0)]
    n0 = len(s.bm.verts)
    hz = [1.925, 1.945, 1.965, 1.985, 2.005, 2.025, 2.045, 2.06, 2.072, 2.083, 2.094, 2.105, 2.116, 2.127, 2.138, 2.149, 2.16, 2.18, 2.22, 2.25]
    s.tube([((0, interp(HT, z)[0], z), interp(HT, z)[1], interp(HT, z)[2], HD, interp(HT, z)[3]) for z in hz], face, n=44); hv = list(s.bm.verts)[n0:]
    EZ, EA = 2.118, 25
    for sx in (1, -1):
        dent(hv, surf(HT, EZ, 270 + sx * EA), 0.041, 0.023, (0, 0.0, EZ), flat=0.019)                               # eye pits
        dent(hv, surf(HT, 2.035, 270 + sx * 62), 0.05, 0.008, (0, 0, 2.035))                           # hollow under the cheekbones
        s.sph((0.052, 0.016, 0.046), surf(HT, EZ, 270 + sx * EA, -0.0245), pit, HD, seg=12, rot=(0, 0, sx * EA))
        s.sph((0.0075, 0.0075, 0.0075), surf(HT, EZ + 0.001, 270 + sx * (EA - 1.0), -0.0145), glint, HD, seg=6)
        s.sweep([(surf(HT, EZ - 0.016, 270 + sx * (EA + 1), -0.017), 0.004, 0.003, HD), (surf(HT, EZ - 0.034, 270 + sx * (EA + 1.5), -0.004), 0.0036, 0.0025, HD), (surf(HT, EZ - 0.045, 270 + sx * (EA + 2.5), 0.0008), 0.0032, 0.002, HD), (surf(HT, EZ - 0.075, 270 + sx * (EA + 1.5), 0.0008), 0.0024, 0.002, HD), (surf(HT, EZ - 0.1, 270 + sx * (EA + 3), 0.0006), 0.0014, 0.0015, HD)], pit, n=4)   # what has run out of them
        s.sph((0.015, 0.034, 0.056), (sx * 0.083, 0.002, 2.085), face, HD, seg=8, rot=(0, sx * 8, sx * -10))  # ear
    # nose
    s.sweep([(surf(HT, 2.118, 270, -0.005), 0.006, 0.006, HD), (surf(HT, 2.09, 270, 0.003), 0.007, 0.008, HD), (surf(HT, 2.064, 270, 0.012), 0.01, 0.009, HD), (surf(HT, 2.05, 270, 0.002), 0.011, 0.007, HD)], face, n=8, caps=(None, 'round'))
    for sx in (1, -1): s.sph((0.006, 0.007, 0.004), surf(HT, 2.051, 270, 0.006) + Vector((sx * 0.005, 0, 0)), pit, HD, seg=6)
    # the smile: far too wide, sewn shut
    def smile(a, grow=0.001): return surf(HT, 1.992 + 0.056 * (abs(a) / 70.0) ** 1.6, 270 + a, grow)
    s.sweep([(smile(a), 0.0045, 0.0065, HD) for a in range(-70, 71, 7)], pit, n=5)
    for sx in (1, -1): s.sweep([(smile(sx * 70, 0.0), 0.005, 0.007, HD), (smile(sx * 70, 0.0) + Vector((sx * 0.004, 0.006, 0.014)), 0.004, 0.005, HD)], pit, n=5)     # the corners turn up
    for i, a in enumerate(range(-64, 65, 8)):
        p = smile(a, 0.0); out = (p - Vector((0, interp(HT, p.z)[0], p.z))).normalized(); lean = 0.006 * (1 if i % 2 else -1); h = 0.017 + 0.006 * rnd.random()
        tng = (smile(a + 2, 0.0) - smile(a - 2, 0.0)).normalized(); upv = Vector((0, 0, 1))
        s.sweep([(p + upv * h + tng * lean - out * 0.003, 0.0028, 0.0028, HD), (p + out * 0.006, 0.003, 0.003, HD), (p - upv * h - tng * lean - out * 0.003, 0.0028, 0.0028, HD)], thread, n=4)
    # hairline cracks in the porcelain
    for pts in ([(2.1, 27, 0.0), (2.075, 33, 0.0), (2.05, 30, 0.0), (2.03, 40, 0.0), (2.0, 37, 0.0)], [(2.155, -8, 0.0), (2.135, -14, 0.0), (2.125, -11, 0.0)], [(2.03, 40, 0.0), (2.025, 50, 0.0), (2.035, 58, 0.0)]):
        s.sweep([(surf(HT, z, 270 + a, 0.0006), 0.002, 0.002, HD) for z, a, _ in pts], crack, n=3)
    # slicked hair under the hat, bowler
    s.sph((0.175, 0.188, 0.21), (0, 0.022, 2.14), hair, HD, seg=14)
    s.tube([((0, 0.004, 2.162), 0.094, 0.11, HD), ((0, 0.004, 2.2), 0.095, 0.111, HD), ((0, 0.004, 2.26), 0.092, 0.107, HD), ((0, 0.004, 2.305), 0.08, 0.094, HD), ((0, 0.004, 2.332), 0.056, 0.066, HD), ((0, 0.004, 2.343), 0.026, 0.03, HD)], felt, n=20, caps=(None, 0.004))
    s.tube([((0, 0.004, 2.176), 0.094, 0.11, HD), ((0, 0.004, 2.163), 0.13, 0.15, HD), ((0, 0.004, 2.166), 0.152, 0.172, HD), ((0, 0.004, 2.181), 0.16, 0.18, HD), ((0, 0.004, 2.188), 0.154, 0.174, HD), ((0, 0.004, 2.178), 0.13, 0.15, HD), ((0, 0.004, 2.184), 0.094, 0.11, HD)], felt, n=20, caps=None)
    s.tube([((0, 0.004, 2.182), 0.096, 0.112, HD), ((0, 0.004, 2.186), 0.0985, 0.1145, HD), ((0, 0.004, 2.216), 0.0985, 0.1145, HD), ((0, 0.004, 2.22), 0.095, 0.111, HD)], band, n=20, caps=None)
    s.rough(0.0035, 7.0, mats=[suit]); s.rough(0.0015, 12.0, mats=[felt])
    def paint(co, no, mn):
        if mn in ('suit', 'hat'):
            g = mottle(co, 5.0, 0.6, 0.86) * mottle(co, 19.0, 0.86, 1.0, 2); dust = max(fade(co.z, 0.5, 0.05) * 0.8, (no.z > 0.55) * 0.6)          # dust on the cuffs of the trousers and the shoulders
            g = g * (1 - dust) + dust * mottle(co, 9.0, 0.85, 1.0, 5); return (g, g * 0.98, g * 0.93 if dust > 0.3 else g)
        if mn == 'shirt':
            g = mottle(co, 7.0, 0.82, 1.0); d = (Vector((co.x, co.z)) - Vector((0.03, 1.66))).length
            st = max(1 - fade(d + 0.03 * noise.noise(co * 22), 0.045, 0.085), (1 - fade(abs(co.x - 0.035 - 0.012 * noise.noise(Vector((co.z * 14, 0, 0)))), 0.008, 0.022)) * fade(co.z, 1.4, 1.6) * (co.z < 1.66))
            st = max(st, 0.8 * (1 - fade((Vector((co.x, co.z)) - Vector((-0.04, 1.585))).length, 0.012, 0.03)))
            if co.z > 1.8: st = 0.35 * fade(co.z, 1.9, 1.84)
            return (g * (1 - 0.42 * st), g * (1 - 0.76 * st), g * (1 - 0.85 * st))
        if mn == 'face':
            g = mottle(co, 9.0, 0.9, 1.0); sh = 0.0
            if co.z > 1.9:
                d = min((co - surf(HT, EZ, 270 + sx * EA)).length for sx in (1, -1)); sh = 0.6 * (1 - fade(d, 0.022, 0.06))          # bruise-dark rings round the pits
                if co.y < 0: sh = max(sh, 0.45 * (1 - fade(abs(co.z - (1.992 + 0.056 * min(1, abs(math.degrees(math.atan2(co.x, -co.y))) / 70.0) ** 1.6)), 0.004, 0.022)))   # sore along the stitches
                sh = max(sh, 0.25 * fade(co.z, 1.99, 1.93))
            else: g *= 0.8 + 0.2 * fade(co.z, 0.62, 0.8)                                                                             # fingertips grey
            return (g * (1 - 0.5 * sh), g * (1 - 0.68 * sh), g * (1 - 0.62 * sh))
        return None
    K.paint = paint
    K.views = [('full', None, 1, 20, 6, 3.9, (0, 0, 1.17)), ('face', None, 1, 12, 2, 0.62, (0, -0.05, 2.1)), ('face side', None, 1, 62, 4, 0.8, (0, -0.03, 2.1)), ('chest', None, 1, 12, 4, 1.15, (0, 0, 1.62)), ('hand', None, 1, 55, 0, 0.75, (0.25, 0, 0.76))]
    return s
