# DEAD AIR creature kit v8 - continuous lofted, skinned, AO-baked creature meshes on the EXISTING rigs and clips.
# A creature is one file cr_<kind>.py with `def build(K): s = K.S(); ...; return s`. Run: ./cr.sh <kind> [ao] [export]
import bpy, bmesh, math, os
from mathutils import Vector, Euler, noise

def V(*a): return Vector(a[0]) if len(a) == 1 else Vector(a)
def lerp(a, b, t): return a + (b - a) * t
def vlerp(a, b, t): return Vector(a) + (Vector(b) - Vector(a)) * t
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def interp(tab, x):
    """piecewise-linear lookup in rows (x, a, b, ...) sorted by x -> list of the interpolated columns after x"""
    tab = sorted(tab, key=lambda r: r[0])
    if x <= tab[0][0]: return list(tab[0][1:])
    for a, b in zip(tab, tab[1:]):
        if x <= b[0]:
            t = (x - a[0]) / ((b[0] - a[0]) or 1); return [lerp(p, q, t) for p, q in zip(a[1:], b[1:])]
    return list(tab[-1][1:])
def mottle(co, scale=6.0, lo=0.8, hi=1.0, seed=0.0):
    """smooth blotchy noise in [lo, hi] at a point - use inside K.paint"""
    n = noise.noise(Vector(co) * scale + Vector((seed, seed * 1.7, seed * 0.3))) * 1.1 + 0.5
    return lo + (hi - lo) * max(0.0, min(1.0, n))
def fade(x, a, b):
    """0 at x=a rising to 1 at x=b (works either direction)"""
    return smooth((x - a) / ((b - a) or 1e-9))

class S:
    """skinned bmesh builder. Every vertex carries normalised bone weights (a bone name or a {bone: weight} dict)."""
    def __init__(s, name, J=None):
        s.name = name; s.J = J or {}; s.bm = bmesh.new(); s.dl = s.bm.verts.layers.deform.verify(); s.mats = []; s.groups = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def w(s, v, wd):
        if isinstance(wd, str): wd = {wd: 1.0}
        t = sum(x for x in wd.values() if x > 0) or 1.0
        for b, x in wd.items():
            if x <= 0: continue
            if b not in s.groups: s.groups.append(b)
            v[s.dl][s.groups.index(b)] = x / t
    def _fin(s, faces, m, sm):
        i = s.mi(m)
        for f in faces: f.material_index = i; f.smooth = sm
    # ---------------------------------------------------------------- lofts
    def sweep(s, rings, m, n=10, sq=2.0, caps=('round', 'round'), up=None, smooth=True, twist=0.0):
        """Loft along ANY 3D path. rings: (point, ra, rb, weights[, sq]).
        ra = horizontal half-width across the path, rb = the other half-width (vertical for a horizontal path,
        front-back for a vertical path). sq: 2 = ellipse, 3-5 = boxy, 1.3 = pinched diamond.
        caps per end: 'round' | None (open, bury it in another form) | number (height of a pointed cone tip)."""
        pts = [Vector(r[0]) for r in rings]; k = len(pts); tans = []
        for i in range(k):
            t = pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]
            tans.append(t.normalized() if t.length > 1e-9 else Vector((0, 0, 1)))
        if up is None: up = (0, 0, 1) if abs(tans[0].z) < 0.75 else (0, -1 if tans[0].z < 0 else 1, 0)
        u = Vector(up).cross(tans[0])
        if u.length < 1e-4: u = Vector((1, 0, 0)).cross(tans[0])
        u.normalize(); loops = []; frames = []
        for i, r in enumerate(rings):
            t = tans[i]; u = u - t * u.dot(t); u = u.normalized() if u.length > 1e-6 else t.orthogonal().normalized(); v = t.cross(u)
            ra, rb, wd = r[1], r[2], r[3]; e = r[4] if len(r) > 4 else sq; vs = []; tw = twist * i / max(1, k - 1)
            for j in range(n):
                a = 2 * math.pi * j / n + tw; ca, sa = math.cos(a), math.sin(a)
                cu = math.copysign(abs(ca) ** (2 / e), ca) * ra; cv = math.copysign(abs(sa) ** (2 / e), sa) * rb
                bv = s.bm.verts.new(pts[i] + u * cu + v * cv); s.w(bv, wd); vs.append(bv)
            loops.append(vs); frames.append((t, u.copy(), v))
        faces = []
        for a, b in zip(loops, loops[1:]):
            for j in range(n): faces.append(s.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])))
        for end, cap in ((0, caps[0] if caps else None), (-1, caps[1] if caps else None)):
            if cap is None: continue
            t = frames[end][0] * (-1 if end == 0 else 1); r = rings[end]; lp = loops[end]; c = pts[end]
            if cap == 'round':
                h = min(r[1], r[2]) * 0.8; e = r[4] if len(r) > 4 else sq; mid = []
                for j in range(n):
                    a = 2 * math.pi * j / n; ca, sa = math.cos(a), math.sin(a)
                    cu = math.copysign(abs(ca) ** (2 / e), ca) * r[1] * 0.7; cv = math.copysign(abs(sa) ** (2 / e), sa) * r[2] * 0.7
                    bv = s.bm.verts.new(c + t * h * 0.62 + frames[end][1] * cu + frames[end][2] * cv); s.w(bv, r[3]); mid.append(bv)
                for j in range(n): faces.append(s.bm.faces.new((lp[j], lp[(j + 1) % n], mid[(j + 1) % n], mid[j])))
                lp = mid; tip = c + t * h
            else: tip = c + t * float(cap)
            cv_ = s.bm.verts.new(tip); s.w(cv_, r[3])
            for j in range(n): faces.append(s.bm.faces.new((lp[j], lp[(j + 1) % n], cv_)))
        s._fin(faces, m, smooth); return faces
    def limb(s, bones, radii, m, n=10, sq=2.0, bulge=None, blend=0.3, caps=('round', 'round'), pts=None, steps=4, up=None, extra=None):
        """Tube that follows a chain of connected bones with joint-blended weights.
        radii: one (ra, rb) or number per joint (len(bones)+1). bulge: per-bone muscle-belly multiplier at mid length.
        pts: override joint positions (len(bones)+1). extra: weights dict mixed into the first ring (e.g. the parent bone)."""
        J = s.J; P = [Vector(p) for p in pts] if pts else [J[b][0] for b in bones] + [J[bones[-1]][1]]
        R = [(r, r) if isinstance(r, (int, float)) else r for r in radii]; rings = []
        for i, b in enumerate(bones):
            ts = [j / steps for j in range(steps)] + ([1.0] if i == len(bones) - 1 else [])
            for t in ts:
                g = 1 + ((bulge[i] if bulge else 1) - 1) * math.sin(math.pi * t)
                wd = {b: 1.0}
                if t < blend and i > 0: wd[bones[i - 1]] = 0.5 * (1 - t / blend)
                if t > 1 - blend and i < len(bones) - 1: wd[bones[i + 1]] = 0.5 * (1 - (1 - t) / blend)
                if i == 0 and t == 0 and extra: wd = dict(extra)
                rings.append((P[i].lerp(P[i + 1], t), lerp(R[i][0], R[i + 1][0], t) * g, lerp(R[i][1], R[i + 1][1], t) * g, wd))
        return s.sweep(rings, m, n=n, sq=sq, caps=caps, up=up)
    def spike(s, base, tip, r, m, wd, n=6, bend=(0, 0, 0), rb=None):
        """tooth / claw / spine / horn: base buried in the body, sharp tip. bend offsets the middle for a curve."""
        a = Vector(base); b = Vector(tip); bd = Vector(bend); rb = rb or r
        rings = [(a, r, rb, wd), (a.lerp(b, 0.45) + bd, r * 0.66, rb * 0.66, wd), (a.lerp(b, 0.8) + bd * 0.6, r * 0.3, rb * 0.3, wd)]
        return s.sweep(rings, m, n=n, caps=(None, (b - rings[-1][0]).length))
    def tube(s, rings, m, n=14, sq=2.0, ax='z', caps=(0.012, 0.012), smooth=True):
        """axis-aligned loft (torsos, heads): rings (centre, ra, rb, weights[, sq]); ax='z': ra=X rb=Y; ax='y': ra=X rb=Z"""
        loops = []
        for r in rings:
            c, ra, rb, wd = r[0], r[1], r[2], r[3]; e = r[4] if len(r) > 4 else sq; vs = []
            for i in range(n):
                a = 2 * math.pi * i / n; ca, sa = math.cos(a), math.sin(a)
                u = math.copysign(abs(ca) ** (2 / e), ca) * ra; v = math.copysign(abs(sa) ** (2 / e), sa) * rb
                p = (c[0] + u, c[1] + v, c[2]) if ax == 'z' else ((c[0] + u, c[1], c[2] + v) if ax == 'y' else (c[0], c[1] + u, c[2] + v))
                bv = s.bm.verts.new(p); s.w(bv, wd); vs.append(bv)
            loops.append(vs)
        faces = []
        for a, b in zip(loops, loops[1:]):
            for i in range(n): faces.append(s.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])))
        axi = {'x': 0, 'y': 1, 'z': 2}[ax]
        for end, hgt in ((0, caps[0] if caps else None), (-1, caps[1] if caps else None)):
            if hgt is None: continue
            c = list(rings[end][0]); other = rings[1 if end == 0 else -2][0]
            c[axi] += hgt * (1 if c[axi] >= other[axi] else -1)
            cv = s.bm.verts.new(c); s.w(cv, rings[end][3]); lp = loops[end]
            for i in range(n): faces.append(s.bm.faces.new((lp[i], lp[(i + 1) % n], cv)))
        s._fin(faces, m, smooth); return faces
    # ---------------------------------------------------------------- primitives
    def _place(s, verts, size, loc, rot, wd):
        bmesh.ops.scale(s.bm, vec=Vector(size), verts=verts)
        if any(rot): bmesh.ops.rotate(s.bm, cent=(0, 0, 0), matrix=Euler([math.radians(a) for a in rot]).to_matrix(), verts=verts)
        bmesh.ops.translate(s.bm, vec=Vector(loc), verts=verts)
        for v in verts: s.w(v, wd)
    def box(s, size, loc, m, wd, rot=(0, 0, 0), bev=0.004):
        r = bmesh.ops.create_cube(s.bm, size=1.0); verts = r['verts']
        bmesh.ops.scale(s.bm, vec=Vector(size), verts=verts)
        if bev > 0:
            edges = list(set(e for v in verts for e in v.link_edges))
            rb = bmesh.ops.bevel(s.bm, geom=edges, offset=min(bev, min(size) * 0.45), segments=2, affect='EDGES', profile=0.5)
            verts = list(set(v for f in rb['faces'] for v in f.verts) | set(v for v in verts if v.is_valid))
        if any(rot): bmesh.ops.rotate(s.bm, cent=(0, 0, 0), matrix=Euler([math.radians(a) for a in rot]).to_matrix(), verts=verts)
        bmesh.ops.translate(s.bm, vec=Vector(loc), verts=verts)
        for v in verts: s.w(v, wd)
        s._fin(set(f for v in verts for f in v.link_faces), m, bev > 0)
    def sph(s, size, loc, m, wd, seg=12, rot=(0, 0, 0)):
        """ellipsoid; size = full diameters (x, y, z)"""
        r = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=max(6, seg // 2 + 1), radius=0.5); verts = r['verts']
        s._place(verts, size, loc, rot, wd); s._fin(set(f for v in verts for f in v.link_faces), m, True); return verts
    def cyl(s, size, loc, m, wd, seg=12, rot=(0, 0, 0), r2=1.0, smooth=True):
        """cylinder along local Z before rot; size = (diameter x, diameter y, length); r2 = top/bottom radius ratio"""
        r = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=0.5, radius2=0.5 * r2, depth=1.0); verts = r['verts']
        s._place(verts, size, loc, rot, wd)
        for f in set(f for v in verts for f in v.link_faces): f.material_index = s.mi(m); f.smooth = smooth and len(f.verts) == 4
    def sheet(s, grid, m, wds, thick=0.0):
        """skin / cloth / membrane from a grid of points (rows of equal length). wds: one weights per row, or per point (rows of rows)."""
        rows = []
        for i, row in enumerate(grid):
            vs = []
            for j, p in enumerate(row):
                bv = s.bm.verts.new(Vector(p)); wd = wds[i]; s.w(bv, wd[j] if isinstance(wd, (list, tuple)) else wd); vs.append(bv)
            rows.append(vs)
        faces = []
        for a, b in zip(rows, rows[1:]):
            for j in range(len(a) - 1): faces.append(s.bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])))
        s._fin(faces, m, True)
        if thick > 0:
            r = bmesh.ops.solidify(s.bm, geom=faces, thickness=thick)
        return faces
    # ---------------------------------------------------------------- finishing
    def rough(s, amp=0.004, scale=9.0, mats=None, seed=0.0):
        """organic irregularity: push vertices along their normals by smooth noise. mats = only these materials (skin, not teeth)."""
        s.bm.normal_update(); idx = set(s.mats.index(m) for m in mats if m in s.mats) if mats else None; off = Vector((seed, seed * 2.1, seed * 0.7))
        for v in s.bm.verts:
            if idx is not None and not any(f.material_index in idx for f in v.link_faces): continue
            v.co += v.normal * (noise.noise(v.co * scale + off) * amp)
    def build(s, coll):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        ob = bpy.data.objects.new(s.name, me); coll.objects.link(ob)
        for g in s.groups: ob.vertex_groups.new(name=g)
        return ob

def hand(s, wrist, direction, size, m, wd, nail=None, fingers=4, spread=28, curl=(0, 0, -0.35), thumb=True, palm_up=(0, 0, 1), n=6, claw=0.0, fwd=None):
    """a real hand: palm + individual 3-segment fingers (+ thumb, + nails or claws).
    wrist = point, direction = where the fingers point, size = palm length (~0.09 human), wd = weights (name or dict;
    pass a (palm_wd, finger_wd) tuple to drive fingers by a separate bone). curl = sideways droop added to finger tips, in units of size."""
    d = Vector(direction).normalized(); upv = Vector(palm_up); side = d.cross(upv)
    if side.length < 1e-4: side = d.cross(Vector((1, 0, 0)))
    side.normalize(); upn = side.cross(d).normalized(); w0 = Vector(wrist); pw, fw = wd if isinstance(wd, tuple) else (wd, wd)
    s.sweep([(w0, size * 0.34, size * 0.16, pw), (w0 + d * size * 0.45, size * 0.5, size * 0.2, pw), (w0 + d * size, size * 0.46, size * 0.15, pw)], m, n=8, sq=2.6, up=upn)
    cv = Vector(curl) * size; tips = []
    for i in range(fingers):
        f = (i / (fingers - 1) - 0.5) if fingers > 1 else 0; ang = math.radians(spread) * f * 2
        fd = (d * math.cos(ang) + side * math.sin(ang)).normalized(); base = w0 + d * size * 0.95 + side * (f * size * 0.82)
        ln = size * (1.25 - abs(f) * 0.55); r = size * 0.115
        p1 = base + fd * ln * 0.42 + cv * 0.25; p2 = base + fd * ln * 0.75 + cv * 0.7; p3 = base + fd * ln + cv * 1.3
        s.sweep([(base - fd * size * 0.1, r, r, pw), (base + fd * ln * 0.2, r * 1.05, r, fw), (p1, r * 1.08, r, fw), (p1.lerp(p2, 0.5), r * 0.86, r * 0.84, fw), (p2, r * 0.95, r * 0.9, fw), (p3, r * 0.6, r * 0.55, fw)], m, n=n, caps=(None, 'round'), up=upn)
        if nail:
            if claw > 0: s.spike(p3 - (p3 - p2).normalized() * r * 0.5, p3 + (p3 - p2).normalized() * size * claw + cv * claw * 0.5, r * 0.55, nail, fw, n=5)
            else: s.sph((r * 1.3, r * 1.5, r * 0.5), p3 - (p3 - p2).normalized() * r * 0.6 + upn * r * 0.45, nail, fw, seg=6)
        tips.append(p3)
    if thumb:
        tb = w0 + d * size * 0.3 - side * size * 0.42; td = (d * 0.55 - side * 0.8 - upn * 0.25).normalized(); r = size * 0.14
        p2 = tb + td * size * 0.55 + cv * 0.4; p3 = tb + td * size * 0.9 + cv * 0.9
        s.sweep([(tb + side * size * 0.15, r, r, pw), (tb + td * size * 0.25, r * 1.05, r, fw), (p2, r * 0.9, r * 0.85, fw), (p3, r * 0.6, r * 0.55, fw)], m, n=n, caps=(None, 'round'), up=upn)
        if nail and claw > 0: s.spike(p3 - td * r * 0.5, p3 + td * size * claw, r * 0.55, nail, fw, n=5)
    return tips

def jaw_teeth(s, centre, rx, ry, m, wd, count=12, length=0.03, r=0.006, down=True, arc=(-80, 80), jitter=0.25, seed=1, front=(0, -1, 0)):
    """a horseshoe of teeth: arc of an ellipse (rx sideways, ry toward `front`) centred at `centre`, pointing down or up."""
    c = Vector(centre); f = Vector(front).normalized(); sd = Vector((0, 0, 1)).cross(f).normalized() * -1
    for i in range(count):
        t = i / max(1, count - 1); a = math.radians(lerp(arc[0], arc[1], t)); h = noise.noise(Vector((i * 3.1, seed, 0.5)))
        b = c + sd * math.sin(a) * rx + f * math.cos(a) * ry; ln = length * (1 + h * jitter * 2)
        s.spike(b + Vector((0, 0, r * (1 if down else -1))), b + Vector((h * r, 0, -ln if down else ln)), r * (1 + h * jitter), m, wd, n=5)
