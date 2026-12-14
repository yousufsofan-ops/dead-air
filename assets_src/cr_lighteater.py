# THE LIGHT EATER - a sagging, lumpy sack of light-drinking black velvet on eight thick suckered tentacles.
# No eyes. The front is a tall two-lipped maw (brow = upper lip, jaw = lower lip) full of glass needle teeth, a purple-lit throat and a long tongue.
import math, random
from mathutils import Vector, Quaternion, noise
from cr_lib import *

# the body is one lathe around the Y (mouth) axis whose profile starts deep in the throat, comes forward to the lips,
# folds over them and runs back around the sack.  rows: path t, y, centre z, half width, half height, lip weight
PR = [(0, 0.12, 1.10, 0.05, 0.07, 0.0), (1, -0.1, 1.10, 0.12, 0.17, 0.0), (2, -0.32, 1.11, 0.19, 0.29, 0.05), (3, -0.52, 1.12, 0.225, 0.35, 0.3),
      (4, -0.72, 1.12, 0.25, 0.4, 0.62), (5, -0.9, 1.125, 0.27, 0.44, 0.9), (6, -1.0, 1.125, 0.295, 0.47, 1.0), (7, -1.05, 1.125, 0.335, 0.51, 1.0),
      (8, -1.03, 1.125, 0.375, 0.55, 1.0), (9, -0.95, 1.13, 0.39, 0.56, 0.9), (10, -0.82, 1.14, 0.385, 0.53, 0.68), (11, -0.66, 1.15, 0.4, 0.52, 0.42),
      (12, -0.52, 1.17, 0.47, 0.58, 0.2), (13, -0.36, 1.19, 0.56, 0.66, 0.05), (14, -0.18, 1.2, 0.62, 0.71, 0.0), (15, 0.0, 1.21, 0.65, 0.73, 0.0),
      (16, 0.18, 1.17, 0.64, 0.74, 0.0), (17, 0.34, 1.12, 0.58, 0.69, 0.0), (18, 0.47, 1.06, 0.47, 0.58, 0.0), (19, 0.57, 1.0, 0.32, 0.4, 0.0), (20, 0.63, 0.95, 0.13, 0.17, 0.0)]
# lobes swelling out of the sack: centre (near the surface), radius, height
LOBES = [((0.05, 0.38, 1.95), 0.4, 0.1), ((0.4, 0.05, 1.75), 0.26, 0.13), ((-0.45, 0.25, 1.6), 0.28, 0.15), ((-0.2, -0.25, 1.85), 0.22, 0.1), ((0.6, 0.3, 1.0), 0.28, 0.15),
         ((-0.62, 0.0, 0.9), 0.26, 0.14), ((0.1, 0.6, 0.85), 0.3, 0.16), ((0.52, -0.3, 1.5), 0.2, 0.09), ((-0.35, 0.5, 1.15), 0.24, 0.12), ((-0.52, -0.3, 1.4), 0.2, 0.1),
         ((0.25, 0.55, 1.45), 0.26, 0.13), ((0.3, -0.1, 0.6), 0.22, 0.1), ((-0.25, 0.3, 0.55), 0.24, 0.11)]

def surf(t, a):
    """point on the body + its lip weight L.  a = angle around the mouth axis, 0 = +X, 90 deg = top"""
    y, zc, rx, rz, L = interp(PR, t); ca, sa = math.cos(a), math.sin(a)
    y += 0.3 * L * (1 - abs(sa)) ** 1.6                                     # corners of the mouth pulled back: two lip flaps, not a tube
    w = 1 + 0.05 * L * noise.noise(Vector((ca * 2.2, sa * 2.2, 4.0)))                                   # uneven lips
    p = Vector((rx * ca * w, y, zc + rz * sa * w)); B = fade(t, 9.5, 13.5)
    if B > 0:
        d = (p - Vector((0, y * 0.6, 1.2))).normalized()
        lump = noise.noise(p * 2.3 + Vector((3.1, 0.4, 7.0))) * 0.1 + noise.noise(p * 5.5 + Vector((1, 9, 2))) * 0.03       # lobes
        w = abs(math.sin(p.z * 7.5 + 0.9 * p.y + 2.4 * noise.noise(p * 1.4 + Vector((5, 5, 5))))); fold = 0.03 * w - 0.09 * (1 - w) ** 2.5   # sagging rolls and the creases between them
        for c, r, h in LOBES:
            q = (p - Vector(c)).length_squared / (r * r)
            if q < 1: lump += h * (1 - q) ** 1.3
        p += d * (lump + fold) * B
        p.z += B * 0.17 * math.exp(-((y - 0.3) / 0.42) ** 2) * max(0.0, sa) ** 1.5                                           # the hunch
        p.z -= B * 0.1 * math.exp(-((y - 0.15) / 0.4) ** 2) * max(0.0, -sa) ** 2                                            # the belly sags
    return p, L

def lipw(L, a):
    sa = math.sin(a); wj = L * max(0.0, -sa) ** 0.7; wb = L * max(0.0, sa) ** 0.7
    return {'body': max(0.0, 1 - wj - wb) + 1e-4, 'jaw': wj, 'brow': wb}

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

def lathe(s, ts, n, matf):
    loops = []
    for t in ts:
        vs = []
        for j in range(n):
            a = 2 * math.pi * j / n; p, L = surf(t, a); v = s.bm.verts.new(p); s.w(v, lipw(L, a)); vs.append(v)
        loops.append(vs)
    for i, (A, B) in enumerate(zip(loops, loops[1:])):
        s._fin([s.bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])) for j in range(n)], matf((ts[i] + ts[i + 1]) / 2), True)
    for lp, t in ((loops[0], ts[0]), (loops[-1], ts[-1])):
        c = sum((v.co for v in lp), Vector()) / n; cv = s.bm.verts.new(c + Vector((0, 0.03 if lp is loops[-1] else 0.0, 0))); s.w(cv, 'body')
        s._fin([s.bm.faces.new((lp[j], lp[(j + 1) % n], cv)) for j in range(n)], matf(t), True)
    return loops

def build(K):
    s = K.S(); J = K.J; M = K.M; rng = random.Random(7)
    velvet = M('velvet', (0.115, 0.09, 0.2), rough=0.95); lip = M('lip', (0.3, 0.07, 0.3), rough=0.1); gullet = M('gullet', (0.5, 0.1, 0.42), rough=0.3)
    teeth = M('teeth', (0.88, 0.9, 0.86), rough=0.12); alpha = late_alpha([(teeth, 0.8)]); glow = M('throat_eye', (0.62, 0.16, 0.95), emit=(0.62, 0.16, 0.95), estr=4.0)
    tongue = M('tongue', (0.55, 0.13, 0.3), rough=0.18); sucker = M('sucker', (0.42, 0.24, 0.4), rough=0.3); mote = M('mote_eye', (0.4, 0.24, 0.8), emit=(0.42, 0.24, 0.9), estr=1.3)
    # ---- the sack and its maw, one skin
    ts = [i * 0.5 for i in range(24)] + [12 + i / 3 for i in range(25)]; N = 44
    loops = lathe(s, ts, N, lambda t: glow if t < 1.3 else (gullet if t < 5.2 else (lip if t < 9.2 else velvet)))   # the swallowed light is the pit of the throat
    # ---- eight tentacles: thick at the root, curling at the tip, two rows of suckers on the underside
    for i in range(8):
        b = 'tent%d' % i; h, tl = J[b]; o = Vector((h.x, h.y, 0)).normalized(); side = Vector((0, 0, 1)).cross(o); d = (tl - h).normalized()
        p = h - d * 0.26; ds = 0.078; n = 19; curl = rng.uniform(0.9, 1.5) * (1 if i % 3 else -0.75); wig = rng.uniform(-1, 1); path = []
        for k in range(n):
            u = k / (n - 1); r = lerp(0.175, 0.024, u ** 0.8) * (1 + 0.1 * math.sin(k * 1.9 + i))
            wb = fade(u, 0.08, 0.3); path.append((p.copy(), r, d.copy(), side.copy(), {'body': 1 - wb, b: wb} if wb < 1 else b))
            if u > 0.3:
                d = Quaternion(side, -curl * 0.33 * (u - 0.3) / 0.7 * (1 + u)) @ d                                   # curl the tip outward and up (or under)
                q = Quaternion((0, 0, 1), 0.16 * wig * math.sin(u * 7 + i)); d = q @ d; side = q @ side
            p += d * ds * lerp(1.0, 0.7, u)
        s.sweep([(q[0], q[1], q[1] * 0.86, q[4]) for q in path], velvet, n=10, caps=(None, 0.05), up=tuple(o))
        nxt = 0.0; run = 0.0
        for k in range(4, n - 1):                                                                                    # suckers spaced by their own size
            seg = (path[k + 1][0] - path[k][0]).length; f = (nxt - run) / seg
            while f < 1:
                pt, r, dd, sd, wd = path[k]; c0 = pt.lerp(path[k + 1][0], f); rr = lerp(r, path[k + 1][1], f); under = sd.cross(dd).normalized(); rs = rr * 0.36
                for e in (-1, 1):
                    nrm = (under + sd * e * 0.5).normalized(); c = c0 + nrm * rr * 0.72
                    s.sweep([(c, rs * 0.9, rs * 0.9, wd), (c + nrm * rs * 0.75, rs * 1.08, rs * 1.08, wd), (c + nrm * rs * 0.95, rs * 0.62, rs * 0.62, wd)], sucker, n=5, caps=(None, -rs * 0.8))
                nxt += rs * 3.0; f = (nxt - run) / seg
            run += seg
    s.rough(0.012, 6.0, mats=[velvet])
    # ---- teeth: long glass needles all round the lips, a second shorter row behind
    def tooth(t, a, ln, r, lean):
        base, L = surf(t, a); ax, _ = surf(t, a + math.pi); inw = ((base + ax) / 2 - base); inw.y = 0; inw.normalize()
        sa = math.sin(a); tip = base + inw * ln + Vector((0, -lean * ln, 0)); bd = Vector((0, -0.25 * ln, 0))
        s.spike(base - inw * r * 0.8, tip, r, teeth, lipw(L, a), n=5, bend=bd)
    for j in range(34):
        a = 2 * math.pi * (j + 0.5) / 34; sa = abs(math.sin(a)); ln = lerp(0.1, 0.25, sa ** 1.5) * rng.uniform(0.75, 1.2)
        tooth(6.1, a, ln, 0.017, 0.25)
    for j in range(24):
        a = 2 * math.pi * j / 24; sa = abs(math.sin(a)); tooth(4.6, a, lerp(0.07, 0.15, sa) * rng.uniform(0.7, 1.2), 0.013, 0.5)
    for j in range(16):
        a = 2 * math.pi * (j + 0.3) / 16; tooth(3.2, a, rng.uniform(0.06, 0.11), 0.011, 0.7)
    # ---- tongue: comes out of the throat, lolls past the lower lip, forked tip
    ta, tb = J['tongue']; TG = 'tongue'; td = (tb - ta).normalized()
    s.sweep([((0, -0.1, 0.76), 0.06, 0.06, 'body'), ((0, -0.3, 0.9), 0.075, 0.07, {'body': 0.6, TG: 0.4}), (ta + Vector((0, 0, -0.02)), 0.09, 0.06, TG),
             (ta.lerp(tb, 0.35) + Vector((0, 0, 0.03)), 0.1, 0.044, TG), (ta.lerp(tb, 0.7) + Vector((0, 0, 0.02)), 0.085, 0.038, TG), (tb, 0.07, 0.032, TG),
             (tb + td * 0.14 + Vector((0, 0, -0.05)), 0.055, 0.026, TG)], tongue, n=10, caps=(None, None))
    e0 = tb + td * 0.14 + Vector((0, 0, -0.05))
    for sx in (1, -1):
        s.sweep([(e0 + Vector((sx * 0.022, 0.03, 0)), 0.03, 0.024, TG), (e0 + Vector((sx * 0.045, -0.09, -0.05)), 0.022, 0.018, TG), (e0 + Vector((sx * 0.08, -0.17, -0.05)), 0.013, 0.011, TG)], tongue, n=7, caps=(None, 0.06))
    for k in range(9):                                                                                              # barbs down the middle of the tongue
        u = 0.1 + k * 0.1; q = ta.lerp(tb, u) + Vector((0, 0, 0.055))
        for sx in (-1, 1): s.spike(q + Vector((sx * 0.035, 0, -0.02)), q + Vector((sx * 0.04, 0.03, 0.035)), 0.01, teeth, TG, n=4)
    # ---- stolen light under the skin: faint veins and motes on the sack
    C = Vector((0, 0.1, 1.2))
    def vein(t0, a0, dt, da, n, r0, ph):
        pts = []
        for k in range(n):
            p, _ = surf(t0 + k * dt + 0.22 * math.sin(k * 0.9 + ph), a0 + k * da + 0.07 * math.sin(k * 1.3 + ph * 2)); r = r0 * (1 - 0.8 * k / n)
            pts.append((p + (p - C).normalized() * 0.004, r, r, 'body'))
        s.sweep(pts, mote, n=4, caps=('round', 0.03)); return pts
    for t0, a0 in ((14.2, 0.5), (15.5, 2.3), (17.2, 1.2), (16.0, 3.6), (14.5, 5.6), (18.0, 4.6), (13.6, 2.9)):
        ph = rng.uniform(0, 6); dt = rng.choice((-1, 1)) * rng.uniform(0.2, 0.34); da = rng.choice((-1, 1)) * rng.uniform(0.05, 0.09)
        pts = vein(t0, a0, dt, da, 9, 0.013, ph); vein(t0 + 3 * dt, a0 + 3 * da, -dt * 0.4, da * 1.8, 6, 0.009, ph + 2); vein(t0 + 5 * dt, a0 + 5 * da, dt * 0.9, -da * 1.6, 5, 0.008, ph + 4)
        for k, sz in ((0, 0.065), (4, 0.04), (7, 0.028)): s.sph((sz, sz, sz), pts[k][0] - (pts[k][0] - C).normalized() * sz * 0.3, mote, 'body', seg=6)
    def paint(co, no, mn):
        alpha()
        if mn == 'velvet':
            g = mottle(co, 3.5, 0.5, 1.0) * mottle(co, 14.0, 0.78, 1.0, 3); h = mottle(co, 2.2, 0.0, 1.0, 9)        # drifts between blue-black and violet
            return (g * (0.62 + 0.38 * h), g * (0.72 + 0.1 * h), g * (1.0 - 0.22 * h))
        if mn == 'gullet':
            f = fade(co.y, -0.85, -0.15); g = lerp(0.3, 1.0, f) * mottle(co, 12.0, 0.75, 1.0); return (g, g * 0.9, g)   # lit from the throat, dark toward the lips
        if mn == 'lip': g = mottle(co, 9.0, 0.6, 1.0); return (g, g * 0.85, g)
        if mn == 'sucker': g = mottle(co, 20.0, 0.7, 1.0); return (g, g * 0.92, g)
        if mn == 'tongue': g = mottle(co, 14.0, 0.7, 1.0) * lerp(0.6, 1.0, fade(co.y, -0.3, -1.0)); return (g, g * 0.9, g * 0.95)
        if mn == 'teeth': return (1.0, 0.98, 0.95)
        return None
    K.paint = paint
    K.views = [('maw', None, 1, 12, 2, 1.9, (0, -0.8, 1.12)), ('under', None, 1, 35, -32, 3.4, (0, 0, 0.6))]
    return s
