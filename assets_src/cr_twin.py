# THE TWIN - a copy of the crew member (mustard jumpsuit, harness, radio, bands, gloves, boots) that is slightly wrong:
# the face is a mask of skin that has slipped (stitched on, holes not lining up with the eyes behind it), blank white eyes with
# pinprick pupils, a fixed grin with far too many teeth, a sewn-on neck that is too long, arms and fingers too long. Mirrored kit.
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

def dent(verts, centre, radius, depth, toward):
    c = Vector(centre); tw = Vector(toward)
    for v in verts:
        d = (v.co - c).length
        if d < radius: v.co += (tw - v.co).normalized() * depth * (1 - smooth(d / radius))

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
    s = K.S(); J = K.J; M = K.M; rnd = random.Random(3)
    outfit = M('suit', (0.85, 0.64, 0.25), rough=0.85); strap = M('strap', (0.075, 0.07, 0.068), rough=0.92); trim = M('trim', (0.13, 0.12, 0.115), rough=0.9)
    glove = M('glove', (0.17, 0.155, 0.14), rough=0.85); pad = M('pad', (0.2, 0.2, 0.21), rough=0.7); metal = M('metal', (0.55, 0.57, 0.6), metal=0.85, rough=0.35)
    white = M('tag', (0.9, 0.9, 0.86), rough=0.6); red = M('red', (0.72, 0.12, 0.1), rough=0.6); refl = M('strip', (0.86, 0.87, 0.74), emit=(0.4, 0.4, 0.3), estr=0.4, rough=0.35)
    boot = M('boot', (0.1, 0.085, 0.075), rough=0.7); sole = M('sole', (0.035, 0.035, 0.035), rough=1.0); lace = M('lace', (0.62, 0.56, 0.42), rough=0.9)
    skin = M('skin', (0.86, 0.66, 0.53), rough=0.6); mask = M('mask', (0.9, 0.69, 0.55), rough=0.38); neckm = M('neck', (1.0, 0.8, 0.66), rough=0.45)
    eyew = M('white_eye', (0.97, 0.97, 0.95), rough=0.2); pupil = M('pupil_eye', (0.02, 0.02, 0.025), rough=0.3); dark = M('dark', (0.06, 0.015, 0.02), rough=0.9)
    teeth = M('teeth', (0.93, 0.9, 0.76), rough=0.3); lips = M('lips', (0.52, 0.25, 0.23), rough=0.5); brow = M('brow', (0.18, 0.115, 0.07), rough=0.9); hair = M('hair', (0.22, 0.14, 0.08), rough=0.9)
    seam = M('seam', (0.5, 0.08, 0.08), rough=0.6); thread = M('thread', (0.06, 0.04, 0.04), rough=0.9); radio = M('radio', (0.16, 0.17, 0.18), rough=0.5, metal=0.3); screen = M('screen', (0.03, 0.05, 0.04), rough=0.2)
    front = Vector((0, -1, 0)); back = Vector((0, 1, 0))
    # ---- torso (jumpsuit).  rows: z, centre y, half width, half depth, squareness
    T = [(0.855, 0.0, 0.085, 0.075, 2.4), (0.895, 0.0, 0.165, 0.118, 2.6), (0.96, 0.0, 0.2, 0.136, 2.6), (1.08, 0.0, 0.192, 0.13, 2.6), (1.2, -0.003, 0.19, 0.13, 2.6), (1.34, -0.008, 0.205, 0.14, 2.6),
         (1.48, -0.012, 0.222, 0.15, 2.6), (1.57, -0.008, 0.226, 0.146, 2.6), (1.625, -0.004, 0.212, 0.132, 2.6), (1.655, 0.0, 0.172, 0.112, 2.5), (1.68, 0.002, 0.09, 0.082, 2.3)]
    wz = wblend([(0.98, 'hips'), (1.12, 'spine'), (1.36, 'spine'), (1.46, 'chest'), (1.66, 'chest'), (1.76, 'neck')])
    s.tube([((0, cy, z), rx, ry, wz(z), e) for z, cy, rx, ry, e in T], outfit, n=22)
    def tfront(z, x, sign=-1):
        cy, rx, ry, e = interp(T, z); t = min(0.999, abs(x) / rx); return cy + sign * ry * (1 - t ** e) ** (1 / e)
    def band(z0, z1, grow, m, lip=0.006):
        rr = []
        for z, g in ((z0 - lip, 0.0005), (z0, grow), (z1, grow), (z1 + lip, 0.0005)):
            cy, rx, ry, e = interp(T, z); rr.append(((0, cy, z), rx + g, ry + g, wz(z), e))
        s.tube(rr, m, n=22, caps=None, smooth=False)
    def lband(p0, p1, r0, r1, grow, m, wd, lip=0.005, n=12):
        d = (p1 - p0).normalized()
        s.sweep([(p0 - d * lip, r0[0] + 0.0005, r0[1] + 0.0005, wd), (p0, r0[0] + grow, r0[1] + grow, wd), (p1, r1[0] + grow, r1[1] + grow, wd), (p1 + d * lip, r1[0] + 0.0005, r1[1] + 0.0005, wd)], m, n=n, caps=(None, None), smooth=False)
    # belt, buckle, pouches, chest strap, zip
    band(1.052, 1.104, 0.011, strap); band(1.074, 1.082, 0.0125, trim)
    s.box((0.075, 0.022, 0.058), (0, tfront(1.078, 0) - 0.014, 1.078), metal, 'hips', bev=0.006)
    for sx in (1, -1):
        px = sx * 0.12; py = tfront(1.0, px) - 0.022
        s.box((0.082, 0.05, 0.095), (px, py, 1.0), strap, 'hips', rot=(0, 0, sx * -18), bev=0.012); s.box((0.086, 0.054, 0.03), (px, py - 0.002, 1.036), trim, 'hips', rot=(0, 0, sx * -18), bev=0.008)
    band(1.4, 1.436, 0.008, strap); s.box((0.05, 0.02, 0.05), (0, tfront(1.418, 0) - 0.014, 1.418), metal, 'chest', bev=0.006)
    zz = [1.11, 1.2, 1.3, 1.39, 1.5, 1.58, 1.635]
    strip(s, [(Vector((-0.011, tfront(z, 0), z)), Vector((0.011, tfront(z, 0), z)), wz(z), front) for z in zz], trim, thick=0.004)
    s.box((0.022, 0.014, 0.034), (0, tfront(1.62, 0) - 0.011, 1.61), metal, 'chest', bev=0.004)
    # shoulder straps over the top and down the back
    for sx in (1, -1):
        x = sx * 0.125; w = 0.021; fz = [1.106, 1.2, 1.3, 1.4, 1.5, 1.57, 1.62, 1.648]
        secs = [(Vector((x - w, tfront(z, x - w), z)), Vector((x + w, tfront(z, x + w), z)), wz(z), front) for z in fz]
        secs.append((Vector((x - w, 0.0, 1.6715 + sx * 0.0065)), Vector((x + w, 0.0, 1.6715 - sx * 0.0065)), 'chest', (0, 0, 1)))
        secs += [(Vector((x - w, tfront(z, x - w, 1), z)), Vector((x + w, tfront(z, x + w, 1), z)), wz(z), back) for z in reversed(fz)]
        strip(s, secs, strap, thick=0.009)
        s.box((0.05, 0.016, 0.03), (x, tfront(1.3, x) - 0.012, 1.3), metal, wz(1.3), bev=0.004)
    # radio (on the WRONG side: the twin is a mirror image), name tape, badge, back strip
    rx_ = -0.125; ry_ = tfront(1.5, rx_) - 0.03
    s.box((0.062, 0.04, 0.105), (rx_, ry_, 1.5), radio, 'chest', bev=0.008); s.box((0.04, 0.008, 0.026), (rx_, ry_ - 0.02, 1.522), screen, 'chest', bev=0.002)
    for i in range(3): s.box((0.04, 0.006, 0.006), (rx_, ry_ - 0.02, 1.49 - i * 0.012), strap, 'chest', bev=0)
    s.cyl((0.012, 0.012, 0.13), (rx_ - 0.02, ry_, 1.615), strap, 'chest', seg=6, r2=0.6); s.cyl((0.02, 0.02, 0.014), (rx_ + 0.017, ry_, 1.557), metal, 'chest', seg=8)
    px = 0.068; s.box((0.08, 0.01, 0.04), (px, tfront(1.515, px) - 0.003, 1.515), white, 'chest', rot=(0, 0, -8), bev=0.003)
    for i, wdt in enumerate((0.056, 0.038)): s.box((wdt, 0.004, 0.006), (px, tfront(1.515, px) - 0.0085, 1.522 - i * 0.013), dark, 'chest', rot=(0, 0, -8), bev=0)
    s.cyl((0.04, 0.04, 0.008), (px, tfront(1.465, px) - 0.004, 1.465), red, 'chest', seg=12, rot=(90, 0, 0))
    strip(s, [(surf(T, 1.49, a, 0.001), surf(T, 1.52, a, 0.001), 'chest', back) for a in (50, 65, 80, 90, 100, 115, 130)], refl, thick=0.004)
    # collar and the neck: too long, and sewn on
    s.tube([((0, 0.004, 1.648), 0.1, 0.096, 'chest'), ((0, 0.004, 1.728), 0.08, 0.08, {'chest': 0.4, 'neck': 0.6}), ((0, 0.004, 1.728), 0.067, 0.068, {'chest': 0.4, 'neck': 0.6}), ((0, 0.004, 1.66), 0.064, 0.064, 'chest')], outfit, n=16, caps=None)
    NK = [(1.655, 0.004, 0.057, 0.059, 2.0), (1.74, 0.003, 0.053, 0.056, 2.0), (1.8, 0.0, 0.054, 0.058, 2.0), (1.87, -0.004, 0.062, 0.066, 2.0)]
    nw = wblend([(1.67, 'chest'), (1.74, 'neck'), (1.79, 'neck'), (1.85, 'head')])
    s.tube([((0, cy, z), rx, ry, nw(z), e) for z, cy, rx, ry, e in NK], neckm, n=16, caps=(0.001, 0.001))
    SZ = 1.782
    s.tube([((0, 0.002, SZ - 0.007), 0.0545, 0.058, 'neck'), ((0, 0.002, SZ - 0.004), 0.058, 0.0615, 'neck'), ((0, 0.002, SZ + 0.004), 0.058, 0.0615, 'neck'), ((0, 0.002, SZ + 0.007), 0.0545, 0.058, 'neck')], seam, n=16, caps=None)
    for i in range(14):
        a = i * 360 / 14 + 8; p0 = surf(NK, SZ - 0.02, a, 0.001); p1 = surf(NK, SZ + 0.02, a + 9, 0.001)
        s.sweep([(p0, 0.003, 0.003, 'neck'), (p0.lerp(p1, 0.5) + (p0 - Vector((0, 0, p0.z))).normalized() * 0.008, 0.003, 0.003, 'neck'), (p1, 0.003, 0.003, 'neck')], thread, n=4)
    # ---- arms (too long), gloves with real fingers
    for sx, sd in ((1, 'L'), (-1, 'R')):
        ua, fa, ha = 'upperarm.' + sd, 'forearm.' + sd, 'hand.' + sd; a, b = J[ua]; c = J[fa][1]
        s.sweep(dense([(a + Vector((-sx * 0.04, 0, 0.028)), 0.05, 0.058, {'chest': 0.65, ua: 0.35}), (a + Vector((0, 0, -0.025)), 0.076, 0.083, {'chest': 0.3, ua: 0.7}), (a.lerp(b, 0.22), 0.073, 0.079, ua), (a.lerp(b, 0.6), 0.063, 0.068, ua),
                 (b + Vector((0, 0.006, 0)), 0.059, 0.064, {ua: 0.5, fa: 0.5}), (b.lerp(c, 0.3), 0.057, 0.06, fa), (b.lerp(c, 0.75), 0.049, 0.051, fa), (b.lerp(c, 0.92), 0.046, 0.048, fa)]), outfit, n=12, caps=('round', 0.001))
        lband(a.lerp(b, 0.4), a.lerp(b, 0.455), (0.068, 0.0735), (0.0667, 0.072), 0.004, refl, ua)
        s.box((0.01, 0.07, 0.06), a.lerp(b, 0.2) + Vector((sx * 0.074, 0, 0)), white, ua, bev=0.003); s.box((0.012, 0.05, 0.016), a.lerp(b, 0.2) + Vector((sx * 0.075, 0, 0.008)), red, ua, bev=0.002)
        s.sph((0.085, 0.07, 0.11), b + Vector((0, 0.034, 0)), pad, {ua: 0.5, fa: 0.5}, seg=10)
        s.sweep([(b.lerp(c, 0.88), 0.052, 0.054, fa), (b.lerp(c, 0.95), 0.05, 0.051, fa), (c + Vector((0, 0, -0.012)), 0.04, 0.036, {fa: 0.6, ha: 0.4})], glove, n=12, caps=(0.001, None))
        lband(b.lerp(c, 0.875), b.lerp(c, 0.905), (0.052, 0.054), (0.052, 0.054), 0.005, trim, fa)
        d = (J[ha][1] - c).normalized()
        xhand(s, c + Vector((0, 0, 0.005)), d, (sx, 0, 0), (0, -1, 0), 0.105, 0.175, glove, ha, curl=0.12, spread=12)
        s.box((0.016, 0.09, 0.04), c + d * 0.094 + Vector((sx * 0.021, 0, 0)), trim, ha, bev=0.006)
    # ---- legs, boots (no foot bones in this rig: boots ride the shins)
    for sx, sd in ((1, 'L'), (-1, 'R')):
        th, sh = 'thigh.' + sd, 'shin.' + sd; a, b = J[th]; c = J[sh][1]; x = a.x
        s.sweep(dense([(a + Vector((0, 0, 0.05)), 0.082, 0.095, {'hips': 0.7, th: 0.3}), (a.lerp(b, 0.15), 0.097, 0.108, {'hips': 0.3, th: 0.7}), (a.lerp(b, 0.5), 0.088, 0.097, th), (a.lerp(b, 0.85), 0.075, 0.082, th),
                 (b + Vector((0, -0.006, 0)), 0.072, 0.08, {th: 0.5, sh: 0.5}), (b.lerp(c, 0.3), 0.07, 0.077, sh), (b.lerp(c, 0.62), 0.064, 0.068, sh)]), outfit, n=12, sq=2.2, caps=(None, 0.001))
        lband(b + Vector((0, 0, 0.035)), b + Vector((0, 0, 0.008)), (0.073, 0.081), (0.072, 0.08), 0.005, strap, {th: 0.5, sh: 0.5}); s.sph((0.1, 0.06, 0.125), b + Vector((0, -0.064, -0.01)), pad, {th: 0.4, sh: 0.6}, seg=10)
        lband(b.lerp(c, 0.3), b.lerp(c, 0.39), (0.07, 0.077), (0.068, 0.074), 0.004, refl, sh)
        s.sweep([(Vector((x, 0, 0.25)), 0.069, 0.073, sh), (Vector((x, 0, 0.225)), 0.071, 0.076, sh), (Vector((x, -0.004, 0.12)), 0.064, 0.074, sh), (Vector((x, -0.008, 0.05)), 0.062, 0.078, sh)], boot, n=12, caps=(0.001, 0.001))
        lband(Vector((x, 0, 0.215)), Vector((x, 0, 0.245)), (0.071, 0.076), (0.069, 0.073), 0.005, trim, sh)
        s.sweep([(Vector((x, 0.085, 0.052)), 0.048, 0.046, sh), (Vector((x, 0.02, 0.07)), 0.062, 0.066, sh), (Vector((x, -0.08, 0.062)), 0.066, 0.056, sh), (Vector((x, -0.16, 0.052)), 0.067, 0.048, sh), (Vector((x, -0.215, 0.046)), 0.056, 0.04, sh)], boot, n=12, sq=2.6)
        s.sweep([(Vector((x, 0.095, 0.012)), 0.05, 0.012, sh), (Vector((x, -0.06, 0.012)), 0.07, 0.012, sh), (Vector((x, -0.17, 0.012)), 0.071, 0.012, sh), (Vector((x, -0.245, 0.012)), 0.05, 0.012, sh)], sole, n=10, sq=3.2)
        for k in range(3): s.box((0.075, 0.012, 0.008), (x, -0.045 - k * 0.032, 0.12 - k * 0.006), lace, sh, rot=(14, 0, 0), bev=0.002)
    # ---- the head under the mask
    HD = 'head'
    HT = [(1.832, -0.04, 0.045, 0.05, 2.15), (1.85, -0.026, 0.085, 0.092, 2.15), (1.885, -0.012, 0.115, 0.123, 2.15), (1.93, -0.003, 0.134, 0.14, 2.15), (1.98, 0.0, 0.142, 0.148, 2.15), (2.03, 0.002, 0.14, 0.146, 2.15),
          (2.075, 0.004, 0.123, 0.13, 2.15), (2.105, 0.005, 0.09, 0.095, 2.15), (2.122, 0.005, 0.047, 0.05, 2.15)]
    s.tube([((0, cy, z), rx, ry, HD, e) for z, cy, rx, ry, e in HT], skin, n=22)
    s.sph((0.298, 0.3, 0.245), (0, 0.024, 2.03), hair, HD, seg=16)
    EZ, EA, HA, HZ = 1.992, 24.0, 17.5, 0.036
    for sx in (1, -1):
        s.sph((0.03, 0.05, 0.068), (sx * 0.143, 0.01, 1.985), skin, HD, seg=10, rot=(0, 0, sx * 14))
        ec = surf(HT, EZ, 270 + sx * EA, -0.012); out = (surf(HT, EZ, 270 + sx * EA) - Vector((0, 0.02, EZ))).normalized()
        s.sph((0.105, 0.03, 0.095), surf(HT, EZ, 270 + sx * EA, -0.006), dark, HD, seg=10, rot=(0, 0, sx * EA))               # raw socket
        s.sph((0.068, 0.068, 0.068), ec, eyew, HD, seg=14); s.sph((0.0095, 0.0095, 0.0095), ec + out * 0.0318, pupil, HD, seg=6)  # lidless eye, pinprick pupil
    # ---- the mask: a face of skin that does not fit, slipped and stitched down
    HC = Vector((0, 0, 1.96)); ROLL = math.radians(-5.0); SHIFT = Vector((0.005, 0.0, -0.01))
    def slip(p):
        q = p - HC; c_, s_ = math.cos(ROLL), math.sin(ROLL); return HC + Vector((q.x * c_ + q.z * s_, q.y, -q.x * s_ + q.z * c_)) + SHIFT
    mk = lambda z, a, grow=0.009: slip(surf(HT, z, 270 + a, grow))
    AT = [(1.838, 62), (1.86, 80), (1.9, 90), (1.95, 80), (2.0, 76), (2.04, 78), (2.056, 72), (2.07, 58)]
    A = lambda z: interp(AT, z)[0]
    MA = 57.0
    gz = lambda a: 1.89 + 0.047 * (abs(a) / MA) ** 1.8
    mh = lambda a: 0.004 + 0.019 * max(0.0, math.cos(math.pi / 2 * min(1, abs(a) / MA))) ** 0.7
    MZ = [1.838 + (2.07 - 1.838) * i / 23 for i in range(24)]; MC = 47
    def mpar(i, j):
        z = MZ[i]; a = (-1 + 2 * j / (MC - 1)) * A(z); ins = False
        for sx in (1, -1):
            da = (a - sx * EA) / HA; dz = (z - EZ) / HZ; d = math.hypot(da, dz)
            if d < 1: ins = True; k = 1 / max(d, 0.05); a = sx * EA + da * k * HA; z = EZ + dz * k * HZ
        if abs(a) < MA and abs(z - gz(a)) < mh(a): ins = True; z = gz(a) + (mh(a) if z >= gz(a) else -mh(a))
        return z, a, ins
    G = []; faces = []
    for g in (0.009, 0.0015):
        grid = []
        for i in range(len(MZ)):
            row = []
            for j in range(MC):
                z, a, ins = mpar(i, j); v = s.bm.verts.new(mk(z, a, g)); s.w(v, HD); row.append((v, ins))
            grid.append(row)
        G.append(grid)
        for i in range(len(MZ) - 1):
            for j in range(MC - 1):
                q = (grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j])
                if all(x[1] for x in q): continue
                vs = []
                for x in q:
                    if x[0] not in vs and all((x[0].co - y.co).length > 1e-6 for y in vs): vs.append(x[0])
                if len(vs) >= 3: faces.append(s.bm.faces.new(vs))
    o, n_ = G; R = len(MZ)
    for i in range(R - 1):
        faces.append(s.bm.faces.new((o[i][0][0], o[i + 1][0][0], n_[i + 1][0][0], n_[i][0][0]))); faces.append(s.bm.faces.new((o[i][-1][0], n_[i][-1][0], n_[i + 1][-1][0], o[i + 1][-1][0])))
    for j in range(MC - 1):
        faces.append(s.bm.faces.new((o[0][j][0], n_[0][j][0], n_[0][j + 1][0], o[0][j + 1][0]))); faces.append(s.bm.faces.new((o[-1][j][0], o[-1][j + 1][0], n_[-1][j + 1][0], n_[-1][j][0])))
    s._fin(faces, mask, True)
    # eye-hole rims, brows, nose
    for sx in (1, -1):
        s.sweep([(mk(EZ + HZ * math.sin(math.radians(t)), sx * EA + HA * math.cos(math.radians(t)), 0.008), 0.0035, 0.0035, HD) for t in range(0, 361, 30)], seam, n=4, caps=(None, None))
        s.sph((0.06, 0.017, 0.013), mk(2.043, sx * 25, 0.011), brow, HD, seg=8, rot=(0, sx * 12 - 5, sx * 25))
        s.sph((0.008, 0.008, 0.007), mk(1.938, sx * 3.2, 0.019), dark, HD, seg=6)
    s.sph((0.036, 0.04, 0.042), mk(1.95, 0, 0.012), mask, HD, seg=12)
    # the grin: lips stretched thin round far too many teeth
    aa = [-MA + 2 * MA * i / 20 for i in range(21)]
    s.sweep([(mk(gz(a), a, 0.002), 0.004, mh(a) + 0.005, HD) for a in aa], dark, n=6)
    s.sweep([(mk(gz(a) + mh(a) + 0.002, a, 0.0085), 0.004, 0.004, HD) for a in aa] + [(mk(gz(a) - mh(a) - 0.002, a, 0.0085), 0.004, 0.004, HD) for a in reversed(aa[:-1])], lips, n=5, caps=(None, None))
    NT = 22
    for i in range(NT):
        a = -MA * 0.93 + 2 * MA * 0.93 * i / (NT - 1); h = mh(a); tw = 0.0115 * (0.75 + 0.25 * math.cos(math.radians(a)))
        for up in (1, -1):
            jit = 0.0015 * math.sin(i * 7.3 + up)
            s.sph((tw, 0.009, h * 0.98), mk(gz(a) + up * (h * 0.5 + 0.0005) + jit, a, 0.0065), teeth, HD, seg=6, rot=(0, 0, a))
    # stitches holding the edge of the mask down
    for i in range(1, R - 1, 2):
        z = MZ[i]
        for sx in (1, -1):
            p0 = mk(z, sx * (A(z) - 7), 0.0105); p1 = surf(HT, z + 0.006 * (1 if i % 4 == 1 else -1), 270 + sx * (A(z) + 11), 0.0015); mid = p0.lerp(p1, 0.5); mid += (mid - Vector((0, 0, mid.z))).normalized() * 0.008
            s.sweep([(p0, 0.003, 0.003, HD), (mid, 0.003, 0.003, HD), (p1, 0.003, 0.003, HD)], thread, n=4)
    for a in range(-48, 49, 12):
        p0 = mk(2.058, a, 0.0105); p1 = surf(HT, 2.097, 270 + a + 3, 0.002); mid = p0.lerp(p1, 0.5); mid += (mid - Vector((0, 0, mid.z))).normalized() * 0.007
        s.sweep([(p0, 0.003, 0.003, HD), (mid, 0.003, 0.003, HD), (p1, 0.003, 0.003, HD)], thread, n=4)
    s.rough(0.004, 6.0, mats=[outfit])
    def paint(co, no, mn):
        if mn == 'suit':
            g = mottle(co, 5.0, 0.78, 1.0) * mottle(co, 18.0, 0.9, 1.0, 2); grime = 1 - 0.35 * fade(co.z, 0.5, 0.2)                # filthy cuffs
            wet = 0.0
            if co.z > 1.5 and co.y < 0.05: wet = 0.55 * (1 - fade((Vector((co.x, co.z)) - Vector((0.0, 1.66))).length + 0.04 * noise.noise(co * 14), 0.05, 0.17))   # something has run down from the neck
            return (g * grime * (1 - 0.45 * wet), g * grime * (1 - 0.75 * wet), g * grime * (1 - 0.8 * wet))
        if mn == 'neck':
            g = mottle(co, 8.0, 0.86, 1.0); e = 0.8 * (1 - fade(abs(co.z - SZ), 0.006, 0.022)); return (g * (1 - 0.3 * e), g * (1 - 0.62 * e), g * (1 - 0.6 * e))
        if mn == 'mask':
            q = co - SHIFT - HC; c_, s_ = math.cos(-ROLL), math.sin(-ROLL); p = HC + Vector((q.x * c_ + q.z * s_, q.y, -q.x * s_ + q.z * c_))
            a = math.degrees(math.atan2(p.x, -p.y)); z = p.z; g = mottle(co, 8.0, 0.86, 1.0)
            de = min((A(z) - abs(a)) * 0.0024, 2.07 - z, z - 1.836); e = 1 - fade(de, 0.0, 0.02)                                      # sore, bloodless edge
            dh = min(math.hypot((a - sx * EA) / HA, (z - EZ) / HZ) for sx in (1, -1)); e = max(e, 0.8 * (1 - fade(dh, 1.0, 1.35)))
            if abs(a) < MA + 6: e = max(e, 0.6 * (1 - fade(abs(z - gz(a)) - mh(min(abs(a), MA - 1)), 0.0, 0.014)))
            return (g * (1 - 0.3 * e), g * (1 - 0.62 * e), g * (1 - 0.6 * e))
        if mn == 'skin':
            g = mottle(co, 8.0, 0.84, 1.0); e = 0.0
            if co.z > 1.83:
                a = abs(math.degrees(math.atan2(co.x, -co.y)))
                if a < A(min(2.07, co.z)) + 16 and co.z < 2.1: e = 0.85                                                                # raw where the mask is stitched down
            return (g * (1 - 0.4 * e), g * (1 - 0.78 * e), g * (1 - 0.78 * e))
        if mn == 'teeth': return (1.0, 0.94, 0.8)
        if mn in ('glove', 'boot'): g = mottle(co, 9.0, 0.7, 1.0); return (g, g, g)
        return None
    K.paint = paint
    K.views = [('full', 'idle', 1, 20, 6, 3.7, (0, 0, 1.08)), ('back', 'idle', 1, 200, 8, 3.7, (0, 0, 1.08)), ('face', 'idle', 1, 10, 2, 0.75, (0, -0.05, 1.97)), ('face 3/4', 'idle', 1, 48, 6, 0.85, (0, -0.03, 1.96)), ('torso', 'idle', 1, 20, 6, 1.5, (0, 0, 1.4)),
               ('hand', 'idle', 1, 55, 0, 0.8, (0.34, 0, 0.42)), ('wave wide', 'wave', 18, 15, 4, 4.6, (0, 0, 1.4)), ('wave wide2', 'wave', 26, 15, 4, 4.6, (0, 0, 1.4))]
    return s
