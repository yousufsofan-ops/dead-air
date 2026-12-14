# DRIFTER - a floating jellyfish-fungus. Translucent pale-blue ribbed bell with a frilled rim, a glowing cyan organ inside,
# a ring of puffball spore sacs under the rim, four frilled oral arms and nine thin beaded tentacles of uneven length. Pretty. That is the problem.
import math, random
from mathutils import Vector, noise
from cr_lib import *

NL = 9                                                                         # 9 tentacles -> 18 lobes, a crease running down to every tentacle and every spore sac
def dome(u, a, inner=False):
    """point on the bell. u: 0 apex .. 1 rim, a: angle around Z (0 = +X)"""
    su = math.sin(u * math.pi / 2); R = 0.39 * su ** 0.8 * (1 - 0.07 * math.sin(math.pi * fade(u, 0.5, 1.0)) ** 2); z = 0.68 + 0.55 * math.cos(u * math.pi / 2)   # slight waist above the rim
    lob = abs(math.cos(NL * a)); R *= 1 - 0.085 * su ** 1.5 * (1 - lob) ** 2                                    # creases between the lobes
    R *= 1 + 0.03 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, u * 2.0)))                         # not machine-perfect
    z -= 0.028 * lob * fade(u, 0.75, 1.0)                                                                        # scalloped rim: each lobe droops into a lappet
    if inner: R = R * 0.9 - 0.008 * su; z -= lerp(0.09, 0.03, u)
    return Vector((R * math.cos(a), R * math.sin(a), z))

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

def skin(s, rows, m, wd, tips):
    """closed lathe skin from rings of points, capped with a vertex at each end"""
    loops = []
    for row in rows:
        vs = []
        for p in row: v = s.bm.verts.new(p); s.w(v, wd); vs.append(v)
        loops.append(vs)
    n = len(rows[0]); faces = []
    for A, B in zip(loops, loops[1:]): faces += [s.bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j])) for j in range(n)]
    for lp, tip in ((loops[0], tips[0]), (loops[-1], tips[1])):
        cv = s.bm.verts.new(tip); s.w(cv, wd); faces += [s.bm.faces.new((lp[j], lp[(j + 1) % n], cv)) for j in range(n)]
    s._fin(faces, m, True)

def build(K):
    s = K.S(); J = K.J; M = K.M; rng = random.Random(11); BL = 'bell'
    bell = M('bell', (0.74, 0.9, 1.0), rough=0.2); core = M('core_eye', (0.4, 0.95, 1.0), emit=(0.3, 0.95, 1.0), estr=3.5)
    canal = M('canal', (0.8, 0.95, 1.0), rough=0.3); spore = M('spore', (0.92, 0.88, 0.72), rough=0.9); strand = M('strand', (0.58, 0.8, 0.95), rough=0.3)
    arm = M('arm', (0.85, 0.94, 1.0), rough=0.3); alpha = late_alpha([(bell, 0.42), (arm, 0.7)])
    N = 108
    # ---- bell: outer dome -> frilled rim -> back up the inside, one closed skin
    rows = [[dome(u, 2 * math.pi * j / N) for j in range(N)] for u in [0.07 + 0.93 * i / 13 for i in range(14)]]
    for k, dz in ((0.25, 0.1), (0.5, 0.3), (0.75, 0.6), (1.0, 0.9), (0.9, 1.12), (0.5, 1.2)):                                              # the frill: flares out, ruffles, folds back under
        row = []
        for j in range(N):
            a = 2 * math.pi * j / N; p = dome(1.0, a); r = 1 + 0.2 * k + 0.04 * k * math.sin(2 * NL * a + 0.8) + 0.02 * k * math.sin(5 * a)
            row.append(Vector((p.x * r, p.y * r, p.z - 0.05 * dz + 0.026 * k * math.sin(2 * NL * a + 2.2) + 0.012 * k * math.sin(7 * a + 1))))
        rows.append(row)
    rows += [[dome(u, 2 * math.pi * j / N, True) for j in range(N)] for u in [1.0 - 0.93 * i / 7 for i in range(8)]]
    skin(s, rows, bell, BL, (dome(0, 0), dome(0, 0, True)))
    # ---- radial canals in every second crease (they lead to the tentacles), a ring canal round the rim
    for i in range(NL):
        a = math.radians(90 + 40 * i)
        s.sweep([(dome(u, a) + Vector((math.cos(a), math.sin(a), 0.5)) * 0.002, lerp(0.005, 0.009, u), lerp(0.005, 0.009, u), BL) for u in [0.1 + 0.9 * k / 9 for k in range(10)]], canal, n=4, caps=(0.02, None))
    s.sweep([(dome(0.985, 2 * math.pi * j / N) * 1.0, 0.008, 0.008, BL) for j in range(N + 1)], canal, n=4, caps=(None, None))
    for i in range(NL):                                                                                            # finer ribs in the creases between, fading out half way up
        a = math.radians(110 + 40 * i)
        s.sweep([(dome(u, a) + Vector((math.cos(a), math.sin(a), 0.5)) * 0.001, lerp(0.002, 0.006, (u - 0.4) / 0.6), lerp(0.002, 0.006, (u - 0.4) / 0.6), BL) for u in [0.4 + 0.6 * k / 6 for k in range(7)]], canal, n=4, caps=(0.03, None))
    # ---- the organ: glowing lobed core hanging in the bell, a stalk down through the opening
    s.sph((0.17, 0.17, 0.15), (0, 0, 1.03), core, BL, seg=10)
    for i in range(4):
        a = math.radians(45 + 90 * i); ca, sa = math.cos(a), math.sin(a)
        s.sweep([((ca * 0.05 - sa * 0.06, sa * 0.05 + ca * 0.06, 1.0), 0.03, 0.035, BL), ((ca * 0.14, sa * 0.14, 0.97), 0.042, 0.05, BL), ((ca * 0.05 + sa * 0.06, sa * 0.05 - ca * 0.06, 1.0), 0.03, 0.035, BL)], core, n=7)   # horseshoe lobes
    s.sweep([((0, 0, 0.98), 0.06, 0.06, BL), ((0.01, 0, 0.86), 0.04, 0.04, BL), ((0, 0.01, 0.74), 0.032, 0.032, BL), ((0, 0, 0.63), 0.045, 0.045, BL), ((0, 0, 0.58), 0.03, 0.03, BL)], core, n=8, caps=(None, 'round'))
    # four oral arms from the end of the stalk: long twisted ribbons with ruffled edges
    for i in range(4):
        a = math.radians(45 + 90 * i); o = Vector((math.cos(a), math.sin(a), 0)); sd = Vector((-o.y, o.x, 0)); ln = (0.44, 0.3, 0.5, 0.36)[i]; rings = []
        tb = 'tent%d' % (round((math.degrees(a) - 90) / 40) % 9)
        for k in range(15):
            v = k / 14; c = Vector((0, 0, 0.61)) + o * (0.015 + 0.07 * math.sin(v * 2.4)) + sd * (0.02 * math.sin(v * 6 + i)) - Vector((0, 0, ln * v))
            w = (0.034 * math.sin(math.pi * min(1.0, v * 0.95 + 0.12)) ** 0.7 + 0.003) * (1 + 0.3 * math.sin(k * 2.6 + i))
            rings.append((c, w, 0.0035, {BL: 1 - 0.4 * v, tb: 0.4 * v + 1e-4}))
        s.sweep(rings, arm, n=6, caps=(None, 0.03), up=tuple(o), twist=(2.6 + i * 0.5) * (1 if i % 2 else -1))
    # ---- puffball spore sacs under the rim, in the creases between the tentacles
    for i in range(NL):
        a = math.radians(110 + 40 * i); o = Vector((math.cos(a), math.sin(a), 0)); top = dome(0.97, a, True) + Vector((0, 0, -0.005)); r = rng.uniform(0.036, 0.052)
        c = top + o * 0.02 - Vector((0, 0, 0.065 + r)); wd = {BL: 0.8, 'tent%d' % ((i + 1) % 9): 0.1, 'tent%d' % i: 0.1}
        s.sweep([(top + Vector((0, 0, 0.012)), 0.01, 0.01, BL), (top.lerp(c, 0.5), 0.007, 0.007, wd), (c + Vector((0, 0, r * 0.8)), 0.012, 0.012, wd)], spore, n=5, caps=(None, None))
        s.sweep([(c + Vector((0, 0, r * 0.95)), r * 0.35, r * 0.35, wd), (c + Vector((0, 0, r * 0.55)), r * 0.82, r * 0.82, wd), (c, r, r, wd), (c - Vector((0, 0, r * 0.55)), r * 0.85, r * 0.85, wd),
                 (c - Vector((0, 0, r * 0.92)), r * 0.42, r * 0.42, wd), (c - Vector((0, 0, r * 1.02)), r * 0.2, r * 0.2, wd)], spore, n=9, caps=(r * 0.1, -r * 0.3))            # puffball with its pore at the bottom
        if i % 2 == 0:                                                                                              # a smaller one budding beside it
            r2 = r * 0.55; c2 = c + Vector((-o.y, o.x, 0)) * (r + r2 * 0.6) * rng.choice((-1, 1)) + Vector((0, 0, r * 0.5))
            s.sweep([(c2 + Vector((0, 0, r2 * 0.9)), r2 * 0.5, r2 * 0.5, wd), (c2, r2, r2, wd), (c2 - Vector((0, 0, r2 * 0.85)), r2 * 0.5, r2 * 0.5, wd)], spore, n=7, caps=(r2 * 0.25, -r2 * 0.25))
    # ---- nine tentacles: thin threads strung with beads, uneven lengths, a glowing drop at each tip
    LEN = [1.0, 0.52, 0.84, 0.4, 0.95, 0.63, 1.04, 0.47, 0.78]
    for i in range(9):
        b = 'tent%d' % i; h, tl = J[b]; o = Vector((h.x, h.y, 0)).normalized(); sd = Vector((-o.y, o.x, 0)); d = (tl - h).normalized(); L = (tl - h).length * LEN[i]
        nb = max(5, int(L / 0.047)); ph = rng.uniform(0, 6); rings = [(dome(0.93, math.atan2(o.y, o.x), True) + Vector((0, 0, 0.01)), 0.013, 0.013, BL)]; gl = int(nb * 0.55)
        def P(v): return h + d * (L * v) + sd * (0.03 * v * math.sin(v * 5.5 + ph)) + o * (0.028 * v * math.sin(v * 3.3 + ph * 1.7))
        for k in range(nb * 3 + 1):
            v = k / (nb * 3); taper = lerp(1.0, 0.55, v); wt = fade(v * L, 0.0, 0.1); wd = {BL: 1 - wt, b: wt + 1e-4}
            r = 0.0045 * taper if k % 3 != 1 else 0.015 * taper * rng.uniform(0.7, 1.3)
            rings.append((P(v), r, r, wd))
            if k == gl * 3 + 1: s.sweep([(P(v - 0.012), 0.009, 0.009, wd), (P(v), 0.019, 0.019, wd), (P(v + 0.012), 0.009, 0.009, wd)], core, n=6, caps=(0.008, 0.008))     # one lit bead part way down
        s.sweep(rings, strand, n=6, caps=(None, None))
        e = P(1.0); dd = (P(1.0) - P(0.97)).normalized()
        s.sweep([(e - dd * 0.004, 0.006, 0.006, b), (e + dd * 0.022, 0.017, 0.017, b), (e + dd * 0.036, 0.012, 0.012, b)], core, n=6, caps=(None, 0.014))                       # the lure
    # ---- loose spores drifting round it
    for i in range(44):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * rng.uniform(0.2, 0.5); p = Vector((0, 0, 0.72)) + Vector((v.x, v.y, v.z * 1.1)); r = rng.uniform(0.006, 0.012)
        if p.z > 0.62 and p.xy.length < 0.42: p.z = 0.62 - rng.uniform(0.02, 0.4)                                    # not inside the bell
        wd = {BL: rng.uniform(0.3, 1.0), 'tent%d' % rng.randrange(9): rng.uniform(0.0, 0.7) + 1e-4}
        vs = [s.bm.verts.new(p + Vector(q) * r) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1.3))]
        for q in vs: s.w(q, wd)
        s._fin([s.bm.faces.new((vs[a_], vs[b_], vs[c_])) for a_, b_, c_ in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))], spore, False)
    def paint(co, no, mn):
        alpha()
        if mn == 'bell':
            f = fade(co.z, 0.6, 1.26); g = mottle(co, 38.0, 0.86, 1.0); return (g * lerp(0.72, 1.0, f), g * lerp(0.88, 1.0, f), g)                      # deeper blue toward the rim, milky crown
        if mn == 'spore': g = mottle(co, 70.0, 0.62, 1.0) * mottle(co, 9.0, 0.85, 1.0, 4); return (g, g * 0.97, g * 0.9)
        if mn == 'strand': f = fade(co.z, 0.0, 0.6); return (lerp(0.6, 1.0, f), lerp(0.75, 1.0, f), 1.0)
        if mn == 'arm': g = mottle(co, 30.0, 0.8, 1.0); return (g * 0.92, g * 0.96, g)
        return None
    K.paint = paint
    K.views = [('bell', None, 1, 25, 28, 1.15, (0, 0, 0.9)), ('under', None, 1, 30, -38, 1.5, (0, 0, 0.7))]
    return s
