# THE SWARM - a churning cloud of gnats ~1.2 m across round a dark knotted core, with four big ones you can actually see the eyes of.
# Bones root / a / b / c each carry part of the cloud; every clump is weighted across them so the cloud shears and churns as they orbit.
import math, random
from mathutils import Vector, noise
from cr_lib import *

C = Vector((0, 0, 1.2))

def late_alpha(pairs):
    """The runner's AO bake darkens an alpha-blended material by its alpha (a 0.4 bell bakes to ~0.4 grey), so translucent
    materials are created opaque and switched to their real alpha on the first K.paint call, which happens after the bake."""
    def go():
        while pairs:
            m, a = pairs.pop()
            for nd in m.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED': nd.inputs['Alpha'].default_value = a
            for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
                try: setattr(m, attr, val)
                except Exception: pass
    return go

def tiny(s, p, fwd, up, L, wd, body, fleck, wings=True):
    """one small gnat: a 6-triangle spindle body and two wing slivers"""
    f = fwd.normalized(); r = f.cross(up); r = r.normalized() if r.length > 1e-3 else f.orthogonal().normalized(); u = r.cross(f)
    def V_(x, y, z): v = s.bm.verts.new(p + (r * x + f * y + u * z) * L); s.w(v, wd); return v
    n = V_(0, 0.5, 0); t = V_(0, -0.6, -0.12); a = V_(0, 0, 0.24); b = V_(0.2, -0.05, -0.13); c = V_(-0.2, -0.05, -0.13)
    s._fin([s.bm.faces.new(q) for q in ((n, a, b), (n, b, c), (n, c, a), (t, b, a), (t, c, b), (t, a, c))], body, False)
    for e in (1, -1) if wings else ():
        s._fin([s.bm.faces.new((V_(e * 0.06, 0.08, 0.18), V_(e * 0.7, -0.22, 0.42), V_(e * 0.46, -0.62, 0.3)))], fleck, False)

def gnat(s, o, fwd, up, L, wd, mats, ph=0.0):
    """a big gnat, body length L, in its own frame: segmented abdomen, humped thorax, head with compound eyes and proboscis, six jointed legs, two veined wings"""
    body, wing, eye = mats; f = fwd.normalized(); r = f.cross(up).normalized(); u = r.cross(f)
    def T(x, y, z): return o + (r * x + f * y + u * z) * L                                                       # local: x right, y forward, z up, in body lengths
    upv = tuple(u)
    s.sweep([(T(0, 0.2, 0.0), 0.07 * L, 0.07 * L, wd), (T(0, 0.12, 0.05), 0.12 * L, 0.14 * L, wd), (T(0, 0.0, 0.07), 0.13 * L, 0.15 * L, wd), (T(0, -0.1, 0.03), 0.09 * L, 0.1 * L, wd)], body, n=8, up=upv)   # thorax
    rings = []                                                                                                    # abdomen: 7 segments, hanging
    for k in range(15):
        v = k / 14; rr = (0.1 * math.sin(math.pi * (0.18 + 0.72 * v)) ** 0.8 + 0.012) * (1.0 if k % 2 else 0.8) * L
        rings.append((T(0, -0.08 - 0.62 * v, 0.02 - 0.2 * v * v), rr, rr, wd))
    s.sweep(rings, body, n=8, up=upv, caps=(None, 0.05 * L))
    s.sph((0.2 * L,) * 3, T(0, 0.3, 0.0), body, wd, seg=8)                                                         # head
    for e in (1, -1): s.sph((0.15 * L,) * 3, T(e * 0.085, 0.33, 0.035), eye, wd, seg=8)                            # compound eyes
    s.spike(T(0, 0.37, -0.05), T(0, 0.5, -0.3), 0.025 * L, body, wd, n=5)                                          # proboscis
    for e in (1, -1):                                                                                             # antennae
        s.sweep([(T(e * 0.03, 0.38, 0.07), 0.012 * L, 0.012 * L, wd), (T(e * 0.08, 0.56, 0.2), 0.009 * L, 0.009 * L, wd), (T(e * 0.15, 0.74, 0.16), 0.006 * L, 0.006 * L, wd)], body, n=4, caps=(None, 0.03 * L))
    for e in (1, -1):                                                                                             # legs: hip -> knee (up and out) -> ankle -> long dangling foot
        for k, (y0, fy, drop) in enumerate(((0.14, 0.35, 0.55), (0.04, 0.02, 0.7), (-0.06, -0.4, 0.95))):
            w = 0.06 * math.sin(ph + k * 2.1 + e)
            pts = [T(e * 0.06, y0, -0.08), T(e * (0.3 + w), y0 + fy * 0.4, 0.06 + w), T(e * (0.42 + w), y0 + fy * 0.8, -drop * 0.5), T(e * (0.4 - w), y0 + fy - 0.06, -drop), T(e * 0.43, y0 + fy - 0.14, -drop - 0.12)]
            rr = [0.022, 0.026, 0.015, 0.012, 0.007]
            s.sweep([(q, a * L, a * L, wd) for q, a in zip(pts, rr)], body, n=4, caps=(None, 0.03 * L))
    for e in (1, -1):                                                                                             # wings: a veined membrane, raised and swept back
        root = Vector((e * 0.07, 0.06, 0.13)); span = Vector((e * 0.62, -0.5, 0.5 + 0.12 * math.sin(ph + e))); ch = Vector((e * 0.3, 0.6, 0.12)).normalized()
        def W(v, c): q = root + span * v + ch * (c * 0.17 * (math.sin(math.pi * min(1.0, v * 0.9 + 0.08)) ** 0.7)); return T(q.x, q.y, q.z)
        s.sheet([[W(v, c) for c in (-1.1, -0.35, 0.4, 1.0)] for v in [k / 7 for k in range(8)]], wing, [wd] * 8)
        for c, n_, th in ((1.0, 8, 0.011), (0.4, 7, 0.007), (-0.35, 7, 0.006), (-1.1, 6, 0.005)):                  # veins
            s.sweep([(W(k / 7, c), th * L, th * L, wd) for k in range(n_)], body, n=3, caps=(None, 0.02 * L))
        s.sweep([(W(0.45, 0.4), 0.005 * L, 0.005 * L, wd), (W(0.55, -0.35), 0.005 * L, 0.005 * L, wd), (W(0.7, -1.1), 0.004 * L, 0.004 * L, wd)], body, n=3, caps=(None, None))   # cross vein

def build(K):
    s = K.S(); J = K.J; M = K.M; rng = random.Random(1337)
    body = M('gnat', (0.15, 0.13, 0.1), rough=0.5); fleck = M('fleck', (0.46, 0.46, 0.4), rough=0.3); wing = M('wing', (0.7, 0.72, 0.68), rough=0.15); alpha = late_alpha([(wing, 0.5)])
    eye = M('gnat_eye', (0.9, 0.12, 0.06), emit=(1.0, 0.1, 0.04), estr=3.0); core = M('core', (0.075, 0.062, 0.05), rough=0.7)
    B = {k: J[k][0] for k in ('a', 'b', 'c')}
    def wts(p, jit=0.25):
        """weights for a point in the cloud: mostly the nearest orbiting bone, some of the others and of root, so neighbours drift apart"""
        d = {k: 1.0 / (0.05 + (p - B[k]).length ** 2) for k in B}; t = sum(d.values()); w = {k: (d[k] / t) ** 1.5 * rng.uniform(1 - jit, 1 + jit) for k in d}
        w['root'] = rng.uniform(0.05, 0.5) * fade((p - C).length, 0.6, 0.0) + 0.02; return w
    def heading(p):
        t = Vector((0, 0, 1)).cross(p - C); t = t.normalized() if t.length > 1e-3 else Vector((1, 0, 0))
        f = (t + Vector((rng.gauss(0, 0.6), rng.gauss(0, 0.6), rng.gauss(0, 0.5)))).normalized(); up = (Vector((0, 0, 1)) + Vector((rng.gauss(0, 0.4), rng.gauss(0, 0.4), 0))).normalized()
        return f, up
    def rdir(): return Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
    # ---- the knot: a writhing trefoil of clotted bodies at the heart of the cloud
    def knot(t): return C + Vector(((math.sin(t) + 2 * math.sin(2 * t)) / 3, (math.cos(t) - 2 * math.cos(2 * t)) / 3, -math.sin(3 * t) * 0.7)) * 0.105 + Vector((0.02 * math.sin(5 * t + 1), 0.02 * math.cos(4 * t), 0.015 * math.sin(7 * t)))
    def kw(t): return {'root': 0.55, 'a': 0.45 * max(0.0, math.cos(t)) + 0.02, 'b': 0.45 * max(0.0, math.cos(t - 2.094)) + 0.02, 'c': 0.45 * max(0.0, math.cos(t + 2.094)) + 0.02}
    for k in range(190):                                                                                          # the knot is made of bodies: a rope of them, packed and clinging
        t = 2 * math.pi * (k + rng.random()) / 190; ax = (knot(t + 0.05) - knot(t - 0.05)).normalized(); off = rdir() * rng.uniform(0.0, 0.03); p = knot(t) + off
        f = (ax * rng.choice((-1, 1)) + rdir() * 0.5).normalized(); tiny(s, p, f, off + Vector((0, 0, 0.01)), rng.uniform(0.026, 0.044), kw(t), core, fleck, wings=rng.random() < 0.6)
    # ---- the cloud: a dense inner ball, clumps in ragged shells, stragglers
    n_small = 190
    for k in range(60):
        p = C + Vector((rng.gauss(0, 0.11), rng.gauss(0, 0.11), rng.gauss(0, 0.1))); f, up = heading(p); tiny(s, p, f, up, rng.uniform(0.016, 0.026), wts(p), body, fleck); n_small += 1
    for k in range(30):
        rad = 0.16 + 0.44 * rng.random() ** 0.8; d = rdir(); cc = C + Vector((d.x * rad, d.y * rad, d.z * rad * 0.82)); sg = rng.uniform(0.035, 0.085); base = wts(cc, 0.0)
        for i in range(rng.randint(5, 12)):
            p = cc + Vector((rng.gauss(0, sg), rng.gauss(0, sg), rng.gauss(0, sg))); f, up = heading(p)
            w = {b: base[b] * rng.uniform(0.75, 1.25) for b in base}; tiny(s, p, f, up, rng.uniform(0.018, 0.032), w, body, fleck); n_small += 1
    for k in range(40):
        d = rdir() * (0.3 + 0.36 * rng.random()); p = C + Vector((d.x, d.y, d.z * 0.82)); f, up = heading(p); tiny(s, p, f, up, rng.uniform(0.02, 0.034), wts(p, 0.5), body, fleck); n_small += 1
    # ---- four big ones, one per bone, out at the edge of the cloud where the light catches them
    for bn, pos, yaw, pitch, L in (('a', (0.4, -0.22, 1.27), -25, -12, 0.15), ('b', (-0.4, -0.05, 1.0), 30, 8, 0.13), ('c', (0.02, -0.38, 1.52), 8, -22, 0.14), ('root', (-0.08, -0.46, 0.86), -40, 18, 0.115)):
        y = math.radians(yaw); pt = math.radians(pitch); f = Vector((math.sin(y) * math.cos(pt), -math.cos(y) * math.cos(pt), math.sin(pt)))
        gnat(s, Vector(pos), f, Vector((0.12 * math.sin(yaw), 0, 1)), L, bn, (body, wing, eye), ph=yaw * 0.1)
    print('swarm: %d small gnats' % n_small)
    def paint(co, no, mn):
        alpha()
        if mn == 'gnat': g = mottle(co, 26.0, 0.5, 1.0); h = mottle(co, 3.0, 0.0, 1.0, 5); return (g, g * (0.86 + 0.1 * h), g * (0.66 + 0.3 * h))
        if mn == 'fleck': g = mottle(co, 9.0, 0.55, 1.0); return (g, g, g * 0.95)
        if mn == 'wing': g = mottle(co, 40.0, 0.75, 1.0); return (g, g, g * 0.92)
        if mn == 'core': g = mottle(co, 30.0, 0.6, 1.0); return (g, g * 0.92, g * 0.85)
        return None
    K.paint = paint
    K.views = [('big a', None, 1, 15, 10, 0.55, (0.4, -0.22, 1.25)), ('big c', None, 1, -60, 5, 0.55, (0.02, -0.38, 1.5)), ('core', None, 1, 0, 0, 0.9, (0, 0, 1.2))]
    return s
