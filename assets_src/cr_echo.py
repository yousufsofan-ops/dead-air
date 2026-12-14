# THE ECHO - 3.15 m starved listener. No eyes, a slack vertical mouth full of needles, ears grown into torn cartilage horns,
# ribcage over a sunken belly, hunched vertebrae, arms to the knees with very long fingers.
import math, random
from mathutils import Vector
from cr_lib import *

def se(c, e): return math.copysign(abs(c) ** (2 / e), c)

def surf(T, z, a, grow=0.0):
    """point on a vertical tube table T (rows z, cy, rx, ry, sq) at height z, angle a in degrees (0 = +X, 90 = back, 270 = front)"""
    cy, rx, ry, e = interp(T, z); r = math.radians(a)
    return Vector((se(math.cos(r), e) * (rx + grow), cy + se(math.sin(r), e) * (ry + grow), z))

def wblend(stops):
    """stops [(z, bone)] ascending -> f(z) = weights blended linearly between neighbouring stops"""
    def f(z):
        if z <= stops[0][0]: return stops[0][1]
        for (z0, b0), (z1, b1) in zip(stops, stops[1:]):
            if z <= z1:
                t = (z - z0) / ((z1 - z0) or 1); return b0 if b0 == b1 else {b0: 1 - t, b1: t}
        return stops[-1][1]
    return f

def dense(rings, k=2):
    """insert k-1 interpolated rings between neighbours (smoother bends, finer vertex paint)"""
    out = []
    for a, b in zip(rings, rings[1:]):
        for i in range(k):
            t = i / k
            if t == 0: out.append(a); continue
            wa = {a[3]: 1.0} if isinstance(a[3], str) else a[3]; wb = {b[3]: 1.0} if isinstance(b[3], str) else b[3]
            wd = {n: wa.get(n, 0) * (1 - t) + wb.get(n, 0) * t for n in set(wa) | set(wb)}
            out.append((Vector(a[0]).lerp(Vector(b[0]), t), lerp(a[1], b[1], t), lerp(a[2], b[2], t), wd))
    return out + [rings[-1]]

def dent(verts, centre, radius, depth, toward):
    """push vertices near `centre` toward the point `toward` (sunken sockets, hollow cheeks)"""
    c = Vector(centre); tw = Vector(toward)
    for v in verts:
        d = (v.co - c).length
        if d < radius: v.co += (tw - v.co).normalized() * depth * (1 - smooth(d / radius))

def slot_tube(s, T, zs, gap, m, wd, n=18):
    """vertical tube sampled from table T at heights zs, with a slot cut down the front: gap(z) = half-angle in degrees (0 = closed)"""
    loops = []
    for z in zs:
        cy, rx, ry, e = interp(T, z); g = gap(z); vs = []
        for j in range(n + 1):
            if j == n and g < 0.5: vs.append(vs[0]); break
            a = math.radians(270 + g + (360 - 2 * g) * j / n)
            v = s.bm.verts.new((se(math.cos(a), e) * rx, cy + se(math.sin(a), e) * ry, z)); s.w(v, wd); vs.append(v)
        loops.append(vs)
    faces = []
    for a, b in zip(loops, loops[1:]):
        for j in range(n):
            q = []
            for v in (a[j], a[j + 1], b[j + 1], b[j]):
                if v not in q: q.append(v)
            if len(q) >= 3: faces.append(s.bm.faces.new(q))
    for lp, dz in ((loops[0], -0.012), (loops[-1], 0.012)):
        c = sum((v.co for v in lp[:n]), Vector()) / n; cv = s.bm.verts.new(c + Vector((0, 0, dz))); s.w(cv, wd)
        for j in range(n): faces.append(s.bm.faces.new((lp[j], lp[j + 1], cv)))
    s._fin(faces, m, True)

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

def funnel(s, base, axis, upv, L, r0, r1, m, wd, na=16, nt=5, seed=1, thick=0.009, squash=1.4):
    """torn cartilage horn: a double-walled flaring cone with a ragged rim. Open at the base (bury it)."""
    ax = Vector(axis).normalized(); e2 = Vector(upv); e2 = (e2 - ax * e2.dot(ax)).normalized(); e1 = e2.cross(ax); base = Vector(base)
    rnd = random.Random(seed); hs = [rnd.random() for _ in range(na)]
    hs = [0.5 * h + 0.25 * (hs[i - 1] + hs[(i + 1) % na]) for i, h in enumerate(hs)]
    def P(i, j, inner):
        t = j / nt; ang = 2 * math.pi * i / na; h = hs[i]; tear = 0.55 if h < 0.36 else 1.0
        ln = L * t * (1 + (0.6 * (h - 0.5) + (tear - 1) * 0.6) * t ** 3)
        R = (r0 + (r1 - r0) * t ** 1.5) * (1 + 0.22 * (h - 0.5) * t) - (thick * (1 - 0.45 * t) if inner else 0)
        return base + ax * ln + e1 * math.cos(ang) * R + e2 * math.sin(ang) * R * squash
    faces = []; G = []
    for inner in (0, 1):
        g = []
        for i in range(na):
            col = []
            for j in range(nt + 1):
                v = s.bm.verts.new(P(i, j, inner)); s.w(v, wd); col.append(v)
            g.append(col)
        G.append(g)
        for i in range(na):
            a, b = g[i], g[(i + 1) % na]
            for j in range(nt): faces.append(s.bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]) if not inner else (a[j], a[j + 1], b[j + 1], b[j])))
    for i in range(na):
        k = (i + 1) % na; faces.append(s.bm.faces.new((G[0][i][nt], G[0][k][nt], G[1][k][nt], G[1][i][nt])))
    s._fin(faces, m, True)
    return lambda i, t, out=0.0: P(i % na, t * nt, 0) + (P(i % na, t * nt, 0) - (base + ax * (P(i % na, t * nt, 0) - base).dot(ax))).normalized() * out

def build(K):
    s = K.S(); J = K.J; M = K.M; rnd = random.Random(11)
    skin = M('skin', (0.66, 0.71, 0.77), rough=0.62); cart = M('cart', (0.7, 0.62, 0.66), rough=0.5); vein = M('vein', (0.25, 0.22, 0.38), rough=0.6)
    dark = M('dark', (0.03, 0.02, 0.03), rough=1.0); gum = M('gum', (0.3, 0.13, 0.17), rough=0.4); teeth = M('teeth', (0.88, 0.84, 0.68), rough=0.35)
    nail = M('nail', (0.2, 0.19, 0.2), rough=0.4)
    # ---- torso.  rows: z, centre y, half width, half depth, squareness
    T = [(1.40, 0.0, 0.06, 0.06, 2.0), (1.45, 0.0, 0.13, 0.085, 2.1), (1.52, 0.0, 0.2, 0.11, 2.2), (1.62, 0.01, 0.215, 0.115, 2.2), (1.70, 0.025, 0.175, 0.1, 2.1), (1.78, 0.045, 0.135, 0.08, 2.0),
         (1.90, 0.06, 0.125, 0.072, 2.0), (1.98, 0.055, 0.15, 0.09, 2.0), (2.04, 0.04, 0.215, 0.15, 2.0), (2.16, 0.03, 0.245, 0.18, 2.0), (2.30, 0.015, 0.258, 0.195, 2.0), (2.42, -0.02, 0.262, 0.18, 2.2),
         (2.50, -0.055, 0.262, 0.15, 2.5), (2.555, -0.085, 0.2, 0.115, 2.3), (2.60, -0.12, 0.085, 0.085, 2.0)]
    wz = wblend([(1.5, 'hips'), (1.72, 'spine'), (2.06, 'spine'), (2.24, 'chest'), (2.52, 'chest'), (2.62, 'neck')])
    s.tube([((0, cy, z), rx, ry, wz(z), e) for z, cy, rx, ry, e in T], skin, n=18)
    mir = lambda p, sx: Vector((p.x * sx, p.y, p.z))
    # ribs (under the skin), sternum, costal arch
    ends = {1: [], -1: []}
    for i in range(8):
        z0 = 2.49 - i * 0.058; aend = -(80 - i * 7.5); drop = 0.105 - max(0, i - 4) * 0.018
        for sx in (1, -1):
            pts = []
            for k in range(10):
                t = k / 9; a = 104 + (aend - 104) * t; z = z0 + 0.025 * math.sin(math.pi * min(1, t * 3)) - drop * t ** 0.9; r = 0.014 * (0.75 + 0.5 * math.sin(math.pi * min(1, t * 1.2 + 0.1)))
                pts.append((mir(surf(T, z, a, 0.003), sx), r, r * 0.8, wz(z)))
            s.sweep(pts, skin, n=5, caps=('round', 'round')); ends[sx].append(pts[-1][0])
    s.sweep([(surf(T, z, 270, 0.002), 0.026 - (2.5 - z) * 0.03, 0.012, 'chest') for z in (2.52, 2.42, 2.3, 2.2, 2.14)], skin, n=6)
    for sx in (1, -1): s.sweep([(surf(T, 2.15, 270, 0.002), 0.014, 0.011, 'chest')] + [(p, 0.013, 0.011, wz(p.z)) for p in ends[sx][3:]], skin, n=5)
    # clavicles, shoulder blades, iliac crests
    for sx, sd in ((1, 'L'), (-1, 'R')):
        ua = 'upperarm.' + sd; sh = J[ua][0]
        s.sweep([(Vector((sx * 0.015, -0.2, 2.5)), 0.016, 0.018, 'chest'), (Vector((sx * 0.12, -0.205, 2.535)), 0.013, 0.014, 'chest'), (Vector((sx * 0.22, -0.15, 2.56)), 0.014, 0.015, 'chest'), (sh + Vector((sx * 0.01, -0.03, 0.06)), 0.02, 0.018, {'chest': 0.6, ua: 0.4})], skin, n=6)
        s.sph((0.15, 0.05, 0.25), (sx * 0.145, 0.158, 2.35), skin, {'chest': 0.75, ua: 0.25}, seg=10, rot=(6, sx * -12, sx * -16))
        s.sweep([(Vector((0, -0.13, 2.6)), 0.06, 0.035, {'chest': 0.6, 'neck': 0.4}), (Vector((sx * 0.1, -0.09, 2.585)), 0.07, 0.035, 'chest'), (Vector((sx * 0.2, -0.065, 2.56)), 0.06, 0.03, 'chest'), (sh + Vector((sx * 0.0, 0, 0.045)), 0.05, 0.03, {'chest': 0.6, ua: 0.4})], skin, n=8, caps=(None, None))   # trapezius
        s.sweep([(Vector((sx * 0.06, 0.15, 2.5)), 0.012, 0.014, 'chest'), (Vector((sx * 0.17, 0.12, 2.535)), 0.014, 0.016, 'chest'), (sh + Vector((sx * 0.015, 0.03, 0.06)), 0.02, 0.018, {'chest': 0.6, ua: 0.4})], skin, n=5)   # scapular spine
        s.sweep([(mir(surf(T, 1.66, 75, 0.0), sx), 0.014, 0.014, 'hips'), (mir(surf(T, 1.675, 35, 0.006), sx), 0.02, 0.022, 'hips'), (mir(surf(T, 1.665, 350, 0.01), sx), 0.022, 0.026, 'hips'),
                 (mir(surf(T, 1.635, 318, 0.014), sx), 0.026, 0.028, 'hips'), (mir(surf(T, 1.585, 304, 0.0), sx), 0.012, 0.012, 'hips')], skin, n=6)
    # vertebrae down the hunched back
    for i in range(15):
        z = 1.6 + i * 0.066; b = surf(T, z, 90, -0.012); k = 1.0 + 0.5 * math.sin(math.pi * (z - 1.6) / 1.0)
        s.spike(b, b + Vector((0, 0.04 * k, -0.012)), 0.02 * k, skin, wz(z), n=5, rb=0.024)
    # ---- neck: long, pushed forward
    NP = [Vector((0, -0.1, 2.5)), Vector((0, -0.165, 2.63)), Vector((0, -0.235, 2.76)), Vector((0, -0.31, 2.9))]
    s.sweep([(NP[0], 0.09, 0.09, 'chest'), (NP[1], 0.06, 0.062, {'chest': 0.3, 'neck': 0.7}), (NP[2], 0.05, 0.054, {'neck': 0.5, 'head': 0.5}), (NP[3], 0.055, 0.06, 'head')], skin, n=10, caps=(None, None))
    for i in range(5):
        t = 0.12 + i * 0.19; p = NP[0].lerp(NP[3], t) + Vector((0, 0.052, 0.02)); wd = {'chest': 1 - t, 'neck': 0.6, 'head': t}
        s.spike(p, p + Vector((0, 0.04, 0.012)), 0.02, skin, wd, n=5)
    for sx in (1, -1):
        s.sweep([(Vector((sx * 0.075, -0.33, 2.9)), 0.012, 0.014, 'head'), (Vector((sx * 0.06, -0.275, 2.72)), 0.011, 0.013, {'neck': 0.6, 'head': 0.4}), (Vector((sx * 0.03, -0.215, 2.535)), 0.013, 0.015, 'chest')], skin, n=5)   # neck cord
        s.sweep([(Vector((sx * 0.05, -0.2, 2.56)), 0.006, 0.006, 'chest'), (Vector((sx * 0.062, -0.21, 2.66)), 0.006, 0.006, {'chest': 0.4, 'neck': 0.6}), (Vector((sx * 0.05, -0.265, 2.76)), 0.006, 0.006, {'neck': 0.5, 'head': 0.5}), (Vector((sx * 0.068, -0.3, 2.86)), 0.005, 0.005, 'head')], vein, n=4)
    # ---- arms: bone-thin, knobbly shoulder / elbow / wrist, hands to the knees
    for sx, sd in ((1, 'L'), (-1, 'R')):
        ua, fa, ha = 'upperarm.' + sd, 'forearm.' + sd, 'hand.' + sd; a, b = J[ua]; c = J[fa][1]
        s.sweep(dense([(a + Vector((-sx * 0.03, 0, 0.055)), 0.06, 0.062, {'chest': 0.6, ua: 0.4}), (a + Vector((0, 0, -0.015)), 0.07, 0.072, {'chest': 0.3, ua: 0.7}), (a.lerp(b, 0.17), 0.047, 0.05, ua), (a.lerp(b, 0.45), 0.042, 0.046, ua),
                 (a.lerp(b, 0.8), 0.034, 0.036, ua), (b + Vector((0, 0.014, 0.015)), 0.05, 0.056, {ua: 0.5, fa: 0.5}), (b.lerp(c, 0.1), 0.04, 0.043, fa), (b.lerp(c, 0.35), 0.035, 0.038, fa), (b.lerp(c, 0.82), 0.026, 0.023, fa),
                 (c + Vector((0, 0, 0.02)), 0.037, 0.028, {fa: 0.6, ha: 0.4})]), skin, n=9, caps=('round', None))
        s.spike(b + Vector((0, 0.04, 0.02)), b + Vector((0, 0.085, 0.035)), 0.022, skin, {ua: 0.5, fa: 0.5}, n=5)                       # elbow point
        s.sph((0.03, 0.035, 0.035), c + Vector((sx * 0.03, 0.012, 0.03)), skin, fa, seg=6)                                             # ulna knob
        for ang, tw in ((200 if sx > 0 else -20, 70), (300, -50)):                                                                     # forearm / arm veins
            pts = []
            for k in range(8):
                t = k / 7; q = a.lerp(b, 0.45 + t * 1.1) if t < 0.5 else b.lerp(c, (t - 0.5) * 1.9); rr = 0.04 if t < 0.5 else lerp(0.04, 0.026, (t - 0.5) * 2)
                an = math.radians(ang + tw * t + 25 * math.sin(t * 9)); pts.append((q + Vector((math.cos(an), math.sin(an), 0)) * (rr - 0.001), 0.006, 0.006, ua if t < 0.45 else fa))
            s.sweep(pts, vein, n=4)
        xhand(s, c, J[ha][1] - c, (sx, 0, 0), (0, -1, 0), 0.13, 0.36, skin, ha, nail=nail, claw=0.05, curl=0.2, spread=10)
    # ---- legs
    for sx, sd in ((1, 'L'), (-1, 'R')):
        th, sh, ft = 'thigh.' + sd, 'shin.' + sd, 'foot.' + sd; a, b = J[th]; c = J[sh][1]; x = a.x
        s.sweep(dense([(a + Vector((0, 0, 0.07)), 0.085, 0.09, {'hips': 0.7, th: 0.3}), (a.lerp(b, 0.12), 0.078, 0.084, {'hips': 0.25, th: 0.75}), (a.lerp(b, 0.45), 0.06, 0.068, th), (a.lerp(b, 0.82), 0.045, 0.05, th),
                 (b + Vector((0, -0.012, 0.01)), 0.064, 0.07, {th: 0.5, sh: 0.5}), (b.lerp(c, 0.12), 0.046, 0.052, sh), (b.lerp(c, 0.35) + Vector((0, 0.012, 0)), 0.044, 0.055, sh), (b.lerp(c, 0.8), 0.03, 0.033, sh),
                 (c + Vector((0, 0.005, 0.03)), 0.04, 0.044, {sh: 0.6, ft: 0.4})]), skin, n=10, caps=(None, None))
        s.sph((0.075, 0.06, 0.095), b + Vector((0, -0.055, 0.005)), skin, {th: 0.5, sh: 0.5}, seg=8)                                   # kneecap
        s.sweep([(b.lerp(c, 0.1) + Vector((0, -0.048, 0)), 0.012, 0.012, sh), (b.lerp(c, 0.45) + Vector((0, -0.04, 0)), 0.011, 0.012, sh), (b.lerp(c, 0.85) + Vector((0, -0.028, 0)), 0.009, 0.01, sh)], skin, n=5)   # shin blade
        for dx in (0.036, -0.036): s.sph((0.03, 0.035, 0.04), c + Vector((dx, 0.005, 0.03)), skin, {sh: 0.6, ft: 0.4}, seg=6)          # ankle bones
        s.sweep([(Vector((x, 0.085, 0.045)), 0.03, 0.035, ft), (Vector((x, 0.035, 0.07)), 0.042, 0.062, {ft: 0.6, sh: 0.4}), (Vector((x, -0.06, 0.068)), 0.044, 0.05, ft), (Vector((x + sx * 0.01, -0.17, 0.045)), 0.058, 0.032, ft),
                 (Vector((x + sx * 0.015, -0.265, 0.03)), 0.064, 0.022, ft)], skin, n=10)
        for i in range(5):
            f = (i - 2) / 2.0 * sx; bx = x + sx * 0.015 + f * 0.05; ln = 0.12 - (f * sx + 1) * 0.022
            p0 = Vector((bx, -0.25 + abs(f) * 0.02, 0.03)); p2 = Vector((bx + f * 0.022, -0.25 - ln, 0.014)); r = 0.014 if i else 0.018
            s.sweep([(p0, r, r, ft), (p0.lerp(p2, 0.5) + Vector((0, 0, 0.014)), r * 1.15, r * 1.1, ft), (p2, r * 0.8, r * 0.75, ft)], skin, n=6)
            s.spike(p2 + Vector((0, 0.008, 0.004)), p2 + Vector((0, -0.04, -0.012)), r * 0.5, nail, ft, n=5)
        pts = []
        for k in range(7):                                                                                                               # vein down the leg
            t = k / 6; q = a.lerp(b, 0.3 + t * 1.3) if t < 0.5 else b.lerp(c, 0.15 + (t - 0.5) * 1.4); rr = lerp(0.066, 0.046, t * 2) if t < 0.5 else lerp(0.05, 0.032, (t - 0.5) * 2)
            an = math.radians((250 if sx > 0 else 290) + 40 * sx * math.sin(t * 6)); pts.append((q + Vector((math.cos(an) * rr * 0.92, math.sin(an) * rr, 0)), 0.006, 0.006, th if t < 0.45 else sh))
        s.sweep(pts, vein, n=4)
    # ---- head: long eyeless skull, slot mouth cut into it with a dark throat behind
    HD = 'head'
    HT = [(2.50, -0.415, 0.03, 0.035, 2.2), (2.54, -0.42, 0.055, 0.06, 2.3), (2.62, -0.425, 0.072, 0.082, 2.4), (2.72, -0.425, 0.082, 0.095, 2.4), (2.82, -0.42, 0.09, 0.105, 2.4), (2.90, -0.405, 0.108, 0.125, 2.3),
          (2.97, -0.385, 0.112, 0.15, 2.2), (3.04, -0.365, 0.118, 0.168, 2.1), (3.10, -0.355, 0.1, 0.145, 2.0), (3.138, -0.35, 0.05, 0.075, 2.0)]
    mz0, mz1 = 2.545, 2.885
    def gap(z):
        t = (z - mz0) / (mz1 - mz0)
        return 0.0 if t <= 0 or t >= 1 else 47 * math.sin(math.pi * t ** 0.85) ** 0.7
    zs = [2.50, 2.52] + [mz0 + (mz1 - mz0) * i / 14 for i in range(15)] + [2.905, 2.925, 2.945, 2.965, 2.985, 3.01, 3.04, 3.075, 3.10, 3.122, 3.138]
    n0 = len(s.bm.verts); slot_tube(s, HT, zs, gap, skin, HD, n=26); hv = list(s.bm.verts)[n0:]
    for sx in (1, -1):
        dent(hv, surf(HT, 2.955, 270 + sx * 28), 0.058, 0.024, (0, -0.36, 2.955))                 # sockets with skin grown over them
        dent(hv, surf(HT, 2.79, 270 + sx * 78), 0.085, 0.016, (0, -0.42, 2.79))                   # hollow cheeks
        dent(hv, surf(HT, 3.0, 270 + sx * 88), 0.06, 0.01, (0, -0.37, 3.0))                       # temples
    s.tube([((0, interp(HT, z)[0] + 0.024, z), interp(HT, z)[1] - 0.011, interp(HT, z)[2] - 0.036, HD, 2.2) for z in (2.53, 2.58, 2.66, 2.74, 2.82, 2.88, 2.91)], dark, n=12)
    edge = lambda z, sx, grow=0.0: surf(HT, z, 270 + sx * gap(z), grow)
    mzs = [mz1 - (mz1 - mz0) * i / 16 for i in range(17)]
    lip = [(edge(z, 1, 0.002), 0.008, 0.01, HD) for z in mzs] + [(edge(z, -1, 0.002), 0.008, 0.01, HD) for z in reversed(mzs[:-1])]
    s.sweep(lip, gum, n=6, caps=(None, None))
    for sx in (1, -1):
        for k in range(7):                                                                           # long needles hanging from the arch
            z = lerp(mz0, mz1, 0.6 + 0.37 * k / 6); b = edge(z, sx, -0.004) + Vector((0, 0.006, 0)); ln = 0.045 + 0.065 * rnd.random()
            s.spike(b + Vector((0, 0, 0.006)), b + Vector((-b.x * 0.45, -0.004 + 0.012 * rnd.random(), -ln)), 0.0062, teeth, HD, n=5)
        for k in range(6):                                                                           # and rising from the chin
            z = lerp(mz0, mz1, 0.03 + 0.3 * k / 5); b = edge(z, sx, -0.004) + Vector((0, 0.006, 0)); ln = 0.035 + 0.05 * rnd.random()
            s.spike(b - Vector((0, 0, 0.006)), b + Vector((-b.x * 0.4, -0.006 + 0.012 * rnd.random(), ln)), 0.0058, teeth, HD, n=5)
        for k in range(3):
            z = lerp(mz0, mz1, 0.4 + 0.14 * k / 2); b = edge(z, sx, -0.004) + Vector((0, 0.008, 0))
            s.spike(b, b + Vector((-sx * (0.022 + 0.012 * rnd.random()), 0.0, -0.014)), 0.005, teeth, HD, n=5)
        s.sph((0.009, 0.02, 0.026), surf(HT, 2.915, 270 + sx * 5, -0.002), dark, HD, seg=6)                                                                          # nostril slit
        s.sweep([(surf(HT, 3.0, 270 + sx * 62, 0.0), 0.005, 0.005, HD), (surf(HT, 3.05, 270 + sx * 50, 0.0), 0.005, 0.005, HD), (surf(HT, 3.085, 270 + sx * 64, 0.0), 0.005, 0.005, HD), (surf(HT, 3.11, 270 + sx * 40, 0.0), 0.004, 0.004, HD)], vein, n=4)
        # ---- the ears: torn listening horns
        eb = Vector((sx * 0.085, -0.345, 2.975)); eax = Vector((sx * 1.0, -0.95, 0.3))
        fp = funnel(s, eb, eax, (0, 0.2, 1), 0.3, 0.04, 0.15, cart, HD, na=22, nt=6, seed=3 if sx > 0 else 8, squash=1.5)
        for i in (0, 4, 8, 11, 15, 19):                                                               # cartilage ribs on the outside of the horn
            s.sweep([(fp(i, t, 0.003), 0.009 * (1.1 - t * 0.5), 0.009 * (1.1 - t * 0.5), HD) for t in (0.15, 0.4, 0.65, 0.85, 0.97)], cart, n=4)
        s.sph((0.07, 0.07, 0.09), eb + eax.normalized() * 0.045, dark, HD, seg=8)                    # the canal
        for k, (dy, dz, ln) in enumerate(((0.07, 0.05, 0.16), (0.1, -0.03, 0.13), (0.045, -0.1, 0.1))):   # smaller fins behind the horn
            b = Vector((sx * 0.1, -0.345 + dy, 2.975 + dz)); tp = b + Vector((sx * 0.75, 0.6, 0.35 - k * 0.3)).normalized() * ln
            s.sweep([(b - (tp - b) * 0.2, 0.012, 0.04, HD), (b.lerp(tp, 0.4), 0.007, 0.045, HD), (b.lerp(tp, 0.8), 0.004, 0.026, HD)], cart, n=6, caps=(None, 0.03), up=(sx * 0.2, -0.5, 1))
    s.rough(0.005, 8.0, mats=[skin]); s.rough(0.004, 14.0, mats=[cart])
    def paint(co, no, mn):
        if mn == 'skin':
            g = mottle(co, 3.2, 0.58, 1.0) * mottle(co, 13.0, 0.82, 1.0, 3); liv = 0.0
            mar = 1 - fade(abs(noise.noise(co * 5.5 + Vector((3.1, 0.7, 1.9)))), 0.0, 0.07)            # marbling: dark veins showing through
            if co.z < 0.9: liv = fade(co.z, 0.9, 0.0)                                                 # blood pooled in the feet and hands
            elif abs(co.x) > 0.27 and co.z < 1.25: liv = fade(co.z, 1.25, 0.75)
            liv = max(liv, 0.75 * mar)
            if abs(co.x) < 0.035 and co.y > 0.05 and 1.5 < co.z < 2.6: g *= 0.72                           # dark line of the spine
            if 1.96 < co.z < 2.52 and abs(co.x) < 0.27:                                              # shadow between the ribs
                cy, rx, ry, e = interp(T, co.z); rad = (abs(co.x / rx) ** e + abs((co.y - cy) / ry) ** e) ** (1 / e); g *= 0.62 + 0.38 * fade(rad, 1.005, 1.05)
            if 1.74 < co.z < 2.0 and co.y < 0.03 and abs(co.x) < 0.2: g *= 0.7 + 0.3 * abs(co.z - 1.88) / 0.14   # hollow belly
            if 1.38 < co.z < 1.62 and abs(co.x) < 0.1 and co.y < 0: g *= 0.7 + 0.3 * fade(abs(co.x), 0.02, 0.1)          # groin hollow
            if co.z < 1.5 and abs(co.x) < 0.11: g *= 0.8                                                    # inner legs in shadow
            br = 0.0
            if co.z > 2.5 and co.y < -0.3:
                d = min((co - Vector((sx * 0.05, -0.5, 2.955))).length for sx in (1, -1)); br = 0.75 * (1 - fade(d, 0.015, 0.075))                    # bruised blind sockets
                cy, rx, ry, e = interp(HT, co.z); gz = gap(co.z)
                if gz > 0 and co.y < cy: br = max(br, 0.55 * (1 - fade(abs(co.x) - se(math.sin(math.radians(gz)), e) * rx, 0.0, 0.035)))         # raw around the mouth
            return (g * (1 - 0.34 * liv) * (1 - 0.4 * br), g * (1 - 0.5 * liv) * (1 - 0.62 * br), g * (1 - 0.3 * liv) * (1 - 0.5 * br))
        if mn == 'cart':
            sx = 1 if co.x > 0 else -1; eb = Vector((sx * 0.085, -0.345, 2.975)); ax = Vector((sx * 1.0, -0.95, 0.3)).normalized(); rel = co - eb; al = rel.dot(ax)
            g = mottle(co, 9.0, 0.72, 1.0); inner = no.dot(rel - ax * al) < 0 and al > 0.02
            d = (1 - fade(al, 0.03, 0.27)) if inner else 0.5 * (1 - fade(al, 0.0, 0.2))                  # the throat of the horn goes black
            raw = fade(al, 0.24, 0.33)                                                                 # torn rim is raw
            return (g * (1 - 0.8 * d) * (1 - 0.1 * raw), g * (1 - 0.88 * d) * (1 - 0.45 * raw), g * (1 - 0.86 * d) * (1 - 0.4 * raw))
        if mn == 'teeth': return (1.0, 0.92, 0.78)
        return None
    K.paint = paint
    K.views = [('full', None, 1, 25, 6, 5.3, (0, 0, 1.62)), ('face', None, 1, 14, 2, 0.95, (0, -0.4, 2.85)), ('head side', None, 1, 75, 6, 1.5, (0, -0.35, 2.85)), ('torso', None, 1, 35, 6, 2.6, (0, 0, 2.1)), ('hand', None, 1, 60, 0, 1.3, (0.36, -0.06, 0.92)), ('legs', None, 1, 30, 8, 2.3, (0, -0.05, 0.75))]
    return s
