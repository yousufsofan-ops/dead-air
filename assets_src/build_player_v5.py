# DEAD AIR player v5 - the crew member rebuilt as one continuous lofted figure (v4 was loose primitives that an
# old subdivision pass turned into blobs). Keeps armature 'player_rig', its NLA clips and every cosmetic part;
# replaces only 'Body', 'Flashlight' and 'Hair_Buzz'. Headless:
#   blender --background --python build_player_v5.py -- [ao] [noexport]
import bpy, bmesh, math, os, sys, time, traceback
from mathutils import Vector, Euler
ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
HERE = os.path.join(ROOT, 'blender', 'da_scripts')
LOG = os.path.join(HERE, 'build_player_v5_log.txt')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
open(LOG, 'w').close()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(str(s) + '\n')
    print(s)

def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'dead_air_assets.blend'))
    exec(open(os.path.join(HERE, 'da_helpers.py')).read(), globals())
    import da_helpers as H
    H.show_all()
    C = 'PLAYER'; arm = bpy.data.objects['player_rig']
    for m in list(bpy.data.materials):
        if m.name.startswith('p5_'): bpy.data.materials.remove(m)
    M = H.mat
    outfit = bpy.data.materials.get('player_outfit') or M('player_outfit', (0.85, 0.64, 0.25), rough=0.85)   # name is recoloured by the game
    hairm = bpy.data.materials.get('player_hair') or M('player_hair', (0.22, 0.14, 0.08), rough=0.9)
    lens = bpy.data.materials.get('player_lens_v4') or M('player_lens_v4', (1.0, 0.95, 0.7), emit=(1.0, 0.9, 0.5), estr=2.5)
    skin = M('p5_skin', (0.86, 0.66, 0.53), rough=0.6); skin2 = M('p5_skin2', (0.78, 0.55, 0.45), rough=0.62)
    trim = M('p5_trim', (0.13, 0.12, 0.115), rough=0.9); strap = M('p5_strap', (0.075, 0.07, 0.068), rough=0.92)
    glove = M('p5_glove', (0.17, 0.155, 0.14), rough=0.85); pad = M('p5_pad', (0.2, 0.2, 0.21), rough=0.7)
    metal = M('p5_metal', (0.55, 0.57, 0.6), metal=0.85, rough=0.35); brass = M('p5_brass', (0.75, 0.6, 0.28), metal=0.85, rough=0.3)
    white = M('p5_white', (0.9, 0.9, 0.86), rough=0.6); red = M('p5_red', (0.72, 0.12, 0.1), rough=0.6)
    refl = M('p5_refl', (0.86, 0.87, 0.74), emit=(0.4, 0.4, 0.3), estr=0.4, rough=0.35)
    boot = M('p5_boot', (0.1, 0.085, 0.075), rough=0.7); sole = M('p5_sole', (0.035, 0.035, 0.035), rough=1.0); lace = M('p5_lace', (0.62, 0.56, 0.42), rough=0.9)
    eyew = M('p5_eyew', (0.95, 0.95, 0.93), rough=0.25); iris = M('p5_iris', (0.2, 0.36, 0.42), rough=0.2); dark = M('p5_dark', (0.03, 0.03, 0.035), rough=0.6)
    lips = M('p5_lips', (0.56, 0.3, 0.27), rough=0.6); brow = M('p5_brow', (0.18, 0.115, 0.07), rough=0.9)
    radio = M('p5_radio', (0.16, 0.17, 0.18), rough=0.5, metal=0.3); screen = M('p5_screen', (0.2, 0.8, 0.5), emit=(0.1, 0.6, 0.35), estr=1.2); led = M('p5_led', (1.0, 0.3, 0.2), emit=(1.0, 0.2, 0.1), estr=2.0)

    def part_kill(name):
        old = bpy.data.objects.get(name)
        if old:
            me = old.data; bpy.data.objects.remove(old, do_unlink=True)
            if me and me.users == 0: bpy.data.meshes.remove(me)

    class S:
        """skinned bmesh builder: lofted tubes + beveled boxes + spheres, every vertex carries normalised bone weights"""
        def __init__(s, name):
            part_kill(name); s.name = name; s.bm = bmesh.new(); s.dl = s.bm.verts.layers.deform.verify(); s.mats = []; s.groups = []
        def mi(s, m):
            if m not in s.mats: s.mats.append(m)
            return s.mats.index(m)
        def w(s, v, wd):
            if isinstance(wd, str): wd = {wd: 1.0}
            t = sum(wd.values()) or 1.0
            for b, x in wd.items():
                if x <= 0: continue
                if b not in s.groups: s.groups.append(b)
                v[s.dl][s.groups.index(b)] = x / t
        def _fin(s, faces, m, smooth):
            i = s.mi(m)
            for f in faces: f.material_index = i; f.smooth = smooth
        def tube(s, rings, m, n=14, sq=2.0, ax='z', caps=(0.012, 0.012), smooth=True):
            """rings: (centre, ra, rb, weights[, sq]); ax = loft axis; caps = dome height of each end fan (None = open)"""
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
            s._fin(faces, m, smooth)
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
            r = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=max(6, seg // 2 + 1), radius=0.5); verts = r['verts']
            s._place(verts, size, loc, rot, wd); s._fin(set(f for v in verts for f in v.link_faces), m, True); return verts
        def cyl(s, size, loc, m, wd, seg=12, rot=(0, 0, 0), r2=1.0, smooth=True):
            r = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=0.5, radius2=0.5 * r2, depth=1.0); verts = r['verts']
            s._place(verts, size, loc, rot, wd)
            for f in set(f for v in verts for f in v.link_faces): f.material_index = s.mi(m); f.smooth = smooth and len(f.verts) == 4
        def ribbon(s, pts, wds, width, thick, m, side=(1, 0, 0), centre=(0, 0, 1.3)):
            """strap that follows a path lying on the body: rectangular section, `side` is the width direction"""
            sd = Vector(side).normalized(); cen = Vector(centre); secs = []
            for i, p in enumerate(pts):
                p = Vector(p); t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
                nrm = t.cross(sd).normalized()
                if nrm.dot(p - cen) < 0: nrm = -nrm
                q = [p - sd * width / 2 - nrm * 0.004, p + sd * width / 2 - nrm * 0.004, p + sd * width / 2 + nrm * thick, p - sd * width / 2 + nrm * thick]
                vs = [s.bm.verts.new(x) for x in q]
                for v in vs: s.w(v, wds[i])
                secs.append(vs)
            faces = []
            for a, b in zip(secs, secs[1:]):
                for i in range(4): faces.append(s.bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i])))
            faces.append(s.bm.faces.new(secs[0])); faces.append(s.bm.faces.new(secs[-1])); s._fin(faces, m, False)
        def build(s):
            bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
            me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
            for m in s.mats: me.materials.append(m)
            ob = bpy.data.objects.new(s.name, me); H.coll(C).objects.link(ob)
            for g in s.groups: ob.vertex_groups.new(name=g)
            return ob

    lerp = lambda a, b, t: a + (b - a) * t
    def interp(tab, z):
        """tab rows sorted by descending-or-ascending key in col 0 -> interpolated row"""
        rows = sorted(tab, key=lambda r: r[0])
        if z <= rows[0][0]: return rows[0]
        if z >= rows[-1][0]: return rows[-1]
        for a, b in zip(rows, rows[1:]):
            if a[0] <= z <= b[0]:
                t = (z - a[0]) / ((b[0] - a[0]) or 1); return tuple(lerp(a[i], b[i], t) for i in range(len(a)))
    def blend(z, stops):
        """stops: [(z, bone)] ascending; weights blend linearly between neighbouring stops"""
        if z <= stops[0][0]: return {stops[0][1]: 1.0}
        if z >= stops[-1][0]: return {stops[-1][1]: 1.0}
        for (z0, b0), (z1, b1) in zip(stops, stops[1:]):
            if z0 <= z <= z1:
                t = (z - z0) / ((z1 - z0) or 1)
                return {b0: 1.0} if b0 == b1 else {b0: 1 - t, b1: t}

    b = S('Body')
    # =============================================================== torso (z, rx, ry, cy)
    TQ = 2.6
    TOR = [(0.825, 0.085, 0.075, 0.0), (0.86, 0.16, 0.115, 0.0), (0.92, 0.192, 0.132, 0.0), (1.0, 0.194, 0.132, 0.0), (1.07, 0.186, 0.126, -0.002),
           (1.16, 0.186, 0.128, -0.004), (1.27, 0.198, 0.136, -0.008), (1.38, 0.212, 0.146, -0.012), (1.46, 0.214, 0.142, -0.010),
           (1.505, 0.204, 0.13, -0.004), (1.535, 0.15, 0.108, 0.0), (1.555, 0.078, 0.076, 0.004)]
    tw = lambda z: blend(z, [(1.0, 'hips'), (1.12, 'spine'), (1.25, 'spine'), (1.38, 'chest')])
    b.tube([((0, r[3], r[0]), r[1], r[2], tw(r[0])) for r in TOR], outfit, n=20, sq=TQ, caps=(0.008, 0.006))
    def tprof(z): r = interp(TOR, z); return r[1], r[2], r[3]
    def tfront(z, x, sign=-1):
        rx, ry, cy = tprof(z); t = min(0.999, abs(x) / rx); return cy + sign * ry * (1 - t ** TQ) ** (1 / TQ)
    def tband(z0, z1, grow, m, a0=0, a1=360, n=20, lip=0.006):
        """strip hugging the torso between two heights (full loop, or an arc a0..a1 degrees where 270 = front)"""
        full = (a1 - a0) >= 360; cnt = n if full else max(2, int(n * (a1 - a0) / 360)); rows = []
        for z, g in ((z0 - lip, 0.001), (z0, grow), (z1, grow), (z1 + lip, 0.001)):
            rx, ry, cy = tprof(z); vs = []
            for i in range(cnt if full else cnt + 1):
                a = math.radians(a0 + (a1 - a0) * i / cnt); ca, sa = math.cos(a), math.sin(a)
                v = b.bm.verts.new((math.copysign(abs(ca) ** (2 / TQ), ca) * (rx + g), cy + math.copysign(abs(sa) ** (2 / TQ), sa) * (ry + g), z)); b.w(v, tw(z)); vs.append(v)
            rows.append(vs)
        faces = []
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(cnt):
                j = (i + 1) % len(r0)
                if not full and i + 1 > cnt: continue
                faces.append(b.bm.faces.new((r0[i], r0[j], r1[j], r1[i])))
        b._fin(faces, m, False)
    # belt + buckle + pouches
    tband(1.058, 1.108, 0.011, strap); tband(1.079, 1.087, 0.0125, trim)
    b.box((0.075, 0.022, 0.058), (0, tfront(1.083, 0) - 0.014, 1.083), metal, 'hips', bev=0.006); b.box((0.04, 0.024, 0.03), (0, tfront(1.083, 0) - 0.016, 1.083), brass, 'hips', bev=0.004)
    for sx in (1, -1):
        px = sx * 0.118; py = tfront(1.0, px) - 0.022
        b.box((0.082, 0.05, 0.095), (px, py, 1.0), strap, 'hips', rot=(0, 0, sx * -18), bev=0.012)
        b.box((0.086, 0.054, 0.03), (px, py - 0.002, 1.036), trim, 'hips', rot=(0, 0, sx * -18), bev=0.008)
        b.sph((0.016, 0.012, 0.016), (px - sx * 0.008, py - 0.03, 1.022), metal, 'hips', seg=8)
    b.cyl((0.04, 0.04, 0.15), (-0.2, 0.035, 0.955), metal, 'hips', seg=10); b.cyl((0.046, 0.046, 0.03), (-0.2, 0.035, 0.885), strap, 'hips', seg=10); b.box((0.03, 0.05, 0.05), (-0.193, 0.035, 1.03), strap, 'hips', bev=0.006)   # spare torch in a loop
    # zip, chest strap, shoulder straps
    zs = [1.115, 1.2, 1.3, 1.38, 1.45, 1.5, 1.522]
    b.tube([((0, tfront(z, 0) - 0.0015, z), 0.011, 0.005, tw(z)) for z in zs], trim, n=8, sq=4, caps=(0.003, 0.003), smooth=False)
    b.box((0.022, 0.014, 0.034), (0, tfront(1.5, 0) - 0.011, 1.492), metal, 'chest', bev=0.004)
    tband(1.352, 1.39, 0.007, strap)
    b.box((0.05, 0.02, 0.05), (0, tfront(1.37, 0) - 0.014, 1.371), metal, 'chest', bev=0.006); b.box((0.026, 0.022, 0.026), (0, tfront(1.37, 0) - 0.016, 1.371), strap, 'chest', bev=0.004)
    for sx in (1, -1):
        x = sx * 0.135; lo, hi = 1.5, 1.56
        for _ in range(30):
            mid = (lo + hi) / 2
            if tprof(mid)[0] > abs(x) * 1.03: lo = mid
            else: hi = mid
        up = [1.108, 1.2, 1.3, 1.39, 1.45, 1.49, 1.51, lerp(1.51, lo, 0.6), lo]
        pts = [(x, tfront(z, x) - 0.001, z) for z in up] + [(x, tfront(z, x, 1) + 0.001, z) for z in reversed(up)]
        b.ribbon(pts, [tw(p[2]) for p in pts], 0.042, 0.009, strap)
        b.box((0.05, 0.016, 0.03), (x, tfront(1.3, x) - 0.012, 1.3), metal, tw(1.3), bev=0.004)
    # radio on the left strap, pocket + name patch
    ry_ = tfront(1.44, 0.135) - 0.027
    b.box((0.062, 0.04, 0.105), (0.135, ry_, 1.44), radio, 'chest', bev=0.008); b.box((0.04, 0.008, 0.026), (0.135, ry_ - 0.02, 1.462), screen, 'chest', bev=0.002)
    for i in range(3): b.box((0.04, 0.006, 0.006), (0.135, ry_ - 0.02, 1.43 - i * 0.012), strap, 'chest', bev=0)
    b.cyl((0.012, 0.012, 0.13), (0.155, ry_, 1.555), strap, 'chest', seg=6, r2=0.6); b.sph((0.016, 0.016, 0.016), (0.118, ry_ - 0.012, 1.497), led, 'chest', seg=6); b.cyl((0.02, 0.02, 0.014), (0.118, ry_, 1.497), metal, 'chest', seg=8)
    px = 0.066; b.box((0.078, 0.012, 0.07), (px, tfront(1.44, px) - 0.003, 1.44), outfit, 'chest', rot=(0, 0, -8), bev=0.004); b.box((0.082, 0.014, 0.024), (px, tfront(1.47, px) - 0.004, 1.468), trim, 'chest', rot=(0, 0, -8), bev=0.004)
    px = -0.068; b.box((0.08, 0.01, 0.04), (px, tfront(1.455, px) - 0.003, 1.455), white, 'chest', rot=(0, 0, 8), bev=0.003)
    for i, wdt in enumerate((0.056, 0.038)): b.box((wdt, 0.004, 0.006), (px - (0.056 - wdt) / 2 * 0.3, tfront(1.455, px) - 0.0085, 1.462 - i * 0.013), dark, 'chest', rot=(0, 0, 8), bev=0)
    b.cyl((0.04, 0.04, 0.008), (px, tfront(1.405, px) - 0.004, 1.405), red, 'chest', seg=12, rot=(90, 0, 0)); b.cyl((0.022, 0.022, 0.01), (px, tfront(1.405, px) - 0.005, 1.405), white, 'chest', seg=10, rot=(90, 0, 0))
    tband(1.425, 1.455, 0.004, refl, a0=40, a1=140)                                                        # reflective strip across the back
    # collar + neck
    b.tube([((0, 0.004, 1.532), 0.09, 0.088, 'chest'), ((0, 0.004, 1.594), 0.082, 0.082, 'neck'), ((0, 0.004, 1.594), 0.069, 0.07, 'neck'), ((0, 0.004, 1.54), 0.066, 0.066, 'chest')], outfit, n=16, caps=None)
    b.tube([((0, 0.004, 1.535), 0.058, 0.06, 'neck'), ((0, 0.002, 1.6), 0.055, 0.058, {'neck': 0.5, 'head': 0.5}), ((0, 0, 1.645), 0.06, 0.064, 'head')], skin, n=14, caps=None)
    # =============================================================== head + face
    HQ = 2.15
    HEAD = [(1.615, 0.05, 0.055, -0.045), (1.635, 0.09, 0.098, -0.028), (1.67, 0.122, 0.13, -0.012), (1.72, 0.142, 0.148, -0.003), (1.77, 0.15, 0.156, 0.0),
            (1.825, 0.148, 0.155, 0.002), (1.875, 0.13, 0.138, 0.004), (1.91, 0.095, 0.1, 0.005), (1.93, 0.05, 0.053, 0.005)]
    b.tube([((0, r[3], r[0]), r[1], r[2], 'head') for r in HEAD], skin, n=20, sq=HQ, caps=(0.007, 0.006))
    def hfront(z, x):
        r = interp(HEAD, z); t = min(0.999, abs(x) / r[1]); return r[3] - r[2] * (1 - t ** HQ) ** (1 / HQ)
    for sx in (1, -1):
        ex = sx * 0.058; ey = hfront(1.787, ex)
        b.sph((0.064, 0.044, 0.07), (ex, ey + 0.014, 1.787), eyew, 'head', seg=14)
        b.sph((0.038, 0.014, 0.04), (ex, ey - 0.0052, 1.786), iris, 'head', seg=12); b.sph((0.02, 0.01, 0.021), (ex, ey - 0.0098, 1.786), dark, 'head', seg=10)
        b.sph((0.009, 0.006, 0.009), (ex + 0.009, ey - 0.0135, 1.796), eyew, 'head', seg=6)
        b.sph((0.072, 0.05, 0.022), (ex, ey + 0.015, 1.824), skin, 'head', seg=12)                               # upper lid
        b.sph((0.066, 0.02, 0.016), (ex, ey + 0.003, 1.843), brow, 'head', seg=10, rot=(0, sx * -5, 0))
        b.sph((0.03, 0.05, 0.068), (sx * 0.151, 0.006, 1.775), skin, 'head', seg=10, rot=(0, 0, sx * 14)); b.sph((0.012, 0.03, 0.042), (sx * 0.16, 0.002, 1.776), skin2, 'head', seg=8, rot=(0, 0, sx * 14))   # ears
        b.sph((0.012, 0.01, 0.01), (sx * 0.033, hfront(1.69, 0.033) + 0.002, 1.69), lips, 'head', seg=6)       # mouth corners (slight smile)
    b.sph((0.036, 0.04, 0.042), (0, hfront(1.744, 0) + 0.004, 1.744), skin, 'head', seg=12)                      # nose
    b.sph((0.06, 0.013, 0.011), (0, hfront(1.686, 0) + 0.001, 1.686), lips, 'head', seg=10)                      # mouth
    # =============================================================== arms
    for sx, sg in ((1, 'L'), (-1, 'R')):
        ua, fa, hd = 'upperarm.' + sg, 'forearm.' + sg, 'hand.' + sg
        ARM = [(1.537, 0.232, 0.04, 0.045, {'chest': 0.5, ua: 0.5}), (1.512, 0.236, 0.066, 0.072, {'chest': 0.35, ua: 0.65}), (1.47, 0.243, 0.076, 0.082, {'chest': 0.15, ua: 0.85}),
               (1.41, 0.248, 0.072, 0.078, ua), (1.32, 0.255, 0.064, 0.07, ua), (1.22, 0.265, 0.058, 0.063, {ua: 0.8, fa: 0.2}), (1.17, 0.27, 0.056, 0.06, {ua: 0.5, fa: 0.5}),
               (1.12, 0.2735, 0.057, 0.061, {ua: 0.2, fa: 0.8}), (1.04, 0.279, 0.055, 0.058, fa), (0.95, 0.286, 0.048, 0.051, fa), (0.905, 0.289, 0.045, 0.048, fa)]
        ARM = [(r[0], r[1] + 0.004, r[2] * 1.17, r[3] * 1.17, r[4]) for r in ARM]
        b.tube([((sx * r[1], 0, r[0]), r[2], r[3], r[4]) for r in ARM], outfit, n=14, caps=(0.01, 0.004))
        ANUM = [r[:4] for r in ARM]
        def aband(z0, z1, grow, m, wd, lip=0.005):
            rs = []
            for z, g in ((z0 - lip, 0.0005), (z0, grow), (z1, grow), (z1 + lip, 0.0005)):
                r = interp(ANUM, z); rs.append(((sx * r[1], 0, z), r[2] + g, r[3] + g, wd))
            b.tube(rs, m, n=12, caps=None, smooth=False)
        aband(1.275, 1.305, 0.004, refl, ua); aband(0.9, 0.94, 0.006, trim, fa, lip=0.004)                   # reflective band, cuff
        r = interp(ANUM, 1.4); b.box((0.01, 0.07, 0.06), (sx * (r[1] + r[2] + 0.001), 0, 1.4), white, ua, bev=0.003); b.box((0.012, 0.05, 0.016), (sx * (r[1] + r[2] + 0.002), 0, 1.408), red, ua, bev=0.002)   # shoulder patch
        b.sph((0.085, 0.07, 0.11), (sx * 0.27, 0.03, 1.168), pad, {ua: 0.5, fa: 0.5}, seg=10)                 # elbow patch
        if sx < 0: b.tube([((sx * 0.287, 0, z), rr, rr + 0.003, fa) for z, rr in ((0.948, 0.05), (0.955, 0.055), (0.975, 0.055), (0.982, 0.05))], strap, n=12, caps=None, smooth=False); b.cyl((0.036, 0.036, 0.014), (sx * 0.287, -0.057, 0.965), metal, fa, seg=10, rot=(90, 0, 0))   # watch
        # glove: palm, four fingers, thumb, knuckle guard
        hx = sx * 0.298
        b.tube([((hx, 0, 0.902), 0.044, 0.052, hd), ((hx, -0.002, 0.865), 0.046, 0.06, hd), ((hx, -0.003, 0.815), 0.043, 0.062, hd), ((hx, -0.003, 0.782), 0.035, 0.057, hd)], glove, n=14, sq=2.6, caps=(0.004, 0.01))
        for i, (fy, fl) in enumerate(((-0.045, 0.92), (-0.016, 1.0), (0.013, 0.95), (0.041, 0.78))):
            b.tube([((hx, fy, 0.79), 0.0165, 0.0155, hd), ((hx - sx * 0.004, fy - 0.004, 0.79 - 0.042 * fl), 0.016, 0.015, hd), ((hx - sx * 0.013, fy - 0.009, 0.79 - 0.074 * fl), 0.0145, 0.0135, hd)], glove, n=8, caps=(0.002, 0.011))
        b.sph((0.038, 0.038, 0.058), (hx - sx * 0.008, -0.066, 0.846), glove, hd, seg=10, rot=(32, 0, 0)); b.sph((0.032, 0.032, 0.05), (hx - sx * 0.012, -0.09, 0.808), glove, hd, seg=10, rot=(22, 0, 0))
        b.box((0.016, 0.098, 0.046), (hx + sx * 0.044, -0.002, 0.808), trim, hd, bev=0.006)
        aband(0.9, 0.925, 0.012, glove, fa, lip=0.004)                                                        # gauntlet cuff
    # =============================================================== legs + boots
    for sx, sg in ((1, 'L'), (-1, 'R')):
        th, sh, ft = 'thigh.' + sg, 'shin.' + sg, 'foot.' + sg
        LEG = [(0.975, 0.105, 0.07, 0.08, 0.0, {'hips': 0.7, th: 0.3}), (0.93, 0.11, 0.092, 0.104, 0.0, {'hips': 0.4, th: 0.6}), (0.86, 0.113, 0.094, 0.106, 0.002, th), (0.74, 0.116, 0.086, 0.096, 0.002, th),
               (0.6, 0.119, 0.076, 0.084, 0.0, th), (0.53, 0.12, 0.072, 0.078, -0.004, {th: 0.75, sh: 0.25}), (0.494, 0.12, 0.071, 0.077, -0.006, {th: 0.5, sh: 0.5}), (0.455, 0.12, 0.069, 0.074, -0.003, {th: 0.2, sh: 0.8}),
               (0.36, 0.12, 0.068, 0.074, 0.008, sh), (0.24, 0.12, 0.058, 0.062, 0.004, sh), (0.17, 0.12, 0.054, 0.057, 0.0, sh)]
        LEG = [(r[0], r[1] + 0.006, r[2] * 1.1, r[3] * 1.1, r[4], r[5]) for r in LEG]
        b.tube([((sx * r[1], r[4], r[0]), r[2], r[3], r[5]) for r in LEG], outfit, n=14, caps=(0.012, 0.004))
        LNUM = [r[:5] for r in LEG]
        def lband(z0, z1, grow, m, wd, lip=0.005):
            rs = []
            for z, g in ((z0 - lip, 0.0005), (z0, grow), (z1, grow), (z1 + lip, 0.0005)):
                r = interp(LNUM, z); rs.append(((sx * r[1], r[4], z), r[2] + g, r[3] + g, wd))
            b.tube(rs, m, n=14, caps=None, smooth=False)
        lband(0.27, 0.3, 0.004, refl, sh); lband(0.425, 0.447, 0.005, strap, sh); lband(0.49, 0.512, 0.005, strap, {th: 0.5, sh: 0.5})
        b.sph((0.108, 0.07, 0.14), (sx * 0.12, -0.052, 0.468), pad, sh, seg=12); b.sph((0.07, 0.03, 0.09), (sx * 0.12, -0.08, 0.468), trim, sh, seg=8)      # knee pad
        r = interp(LNUM, 0.74); ox = sx * (r[1] + r[2] + 0.004)
        b.box((0.034, 0.1, 0.125), (ox, 0.0, 0.735), outfit, th, bev=0.008); b.box((0.038, 0.106, 0.034), (ox, 0.0, 0.79), trim, th, bev=0.006); b.sph((0.014, 0.014, 0.014), (ox + sx * 0.018, 0, 0.782), metal, th, seg=6)   # cargo pocket
        # boot: shaft, foot, sole, laces
        b.tube([((sx * 0.12, 0.0, 0.212), 0.062, 0.066, sh), ((sx * 0.12, 0.0, 0.205), 0.07, 0.074, sh), ((sx * 0.12, -0.002, 0.14), 0.066, 0.072, sh), ((sx * 0.12, -0.004, 0.09), 0.064, 0.074, {sh: 0.5, ft: 0.5}), ((sx * 0.12, -0.006, 0.05), 0.064, 0.076, ft)], boot, n=14, caps=(0.002, 0.004))
        b.tube([((sx * 0.12, 0.078, 0.056), 0.046, 0.036, ft), ((sx * 0.12, 0.05, 0.059), 0.061, 0.051, ft), ((sx * 0.12, 0.0, 0.063), 0.065, 0.057, ft), ((sx * 0.12, -0.06, 0.059), 0.067, 0.053, ft),
                ((sx * 0.12, -0.12, 0.053), 0.069, 0.047, ft), ((sx * 0.12, -0.18, 0.047), 0.066, 0.041, ft), ((sx * 0.12, -0.218, 0.041), 0.048, 0.03, ft)], boot, n=14, sq=2.8, ax='y', caps=(0.008, 0.012))
        b.tube([((sx * 0.12, -0.068, 0.0), 0.068, 0.158, ft), ((sx * 0.12, -0.068, 0.004), 0.073, 0.163, ft), ((sx * 0.12, -0.068, 0.03), 0.073, 0.163, ft), ((sx * 0.12, -0.068, 0.034), 0.068, 0.158, ft)], sole, n=18, sq=3.4, caps=(0.0, 0.0), smooth=False)
        b.sph((0.128, 0.11, 0.07), (sx * 0.12, -0.185, 0.056), trim, ft, seg=12)                                # toe cap
        for i in range(4):
            ly = -0.052 - i * 0.03; lz = 0.063 + 0.057 * (1 - ((abs(ly)) / 0.26) ** 2) + 0.004
            b.box((0.07, 0.012, 0.009), (sx * 0.12, ly, lz - i * 0.004), lace, ft, rot=(-14, 0, 9 * (i % 2 * 2 - 1)), bev=0.002)
        b.tube([((sx * 0.12, -0.002, 0.2), 0.072, 0.076, sh), ((sx * 0.12, -0.002, 0.178), 0.071, 0.076, sh)], trim, n=14, caps=None, smooth=False)   # boot collar
    body = b.build()

    # =============================================================== flashlight (right hand) + default hair
    f = S('Flashlight'); hd = 'hand.R'; fy = -0.105; fz = 0.81; fx = -0.292
    f.cyl((0.052, 0.052, 0.2), (fx, fy, fz), metal, hd, seg=14, rot=(90, 0, 0)); f.cyl((0.086, 0.086, 0.07), (fx, fy - 0.13, fz), metal, hd, seg=14, rot=(90, 0, 0), r2=0.62)
    f.cyl((0.09, 0.09, 0.016), (fx, fy - 0.168, fz), strap, hd, seg=14, rot=(90, 0, 0)); f.cyl((0.074, 0.074, 0.01), (fx, fy - 0.176, fz), lens, hd, seg=14, rot=(90, 0, 0))
    for i in range(3): f.cyl((0.057, 0.057, 0.012), (fx, fy + 0.02 - i * 0.035, fz), strap, hd, seg=14, rot=(90, 0, 0))
    f.cyl((0.05, 0.05, 0.012), (fx, fy + 0.104, fz), strap, hd, seg=14, rot=(90, 0, 0)); f.box((0.018, 0.034, 0.012), (fx, fy - 0.055, fz + 0.03), red, hd, bev=0.003)
    flash = f.build()
    h = S('Hair_Buzz')
    HZ = [1.69, 1.72, 1.77, 1.825, 1.875, 1.91, 1.93]                                                          # hair = the skull profile pushed out 1 cm, so it can never sink into the head
    h.tube([((0, interp(HEAD, z)[3] + 0.004, z + (0.005 if z > 1.9 else 0)), interp(HEAD, z)[1] + 0.01, interp(HEAD, z)[2] + 0.011, 'head') for z in HZ], hairm, n=20, sq=HQ, caps=(None, 0.008))
    bmesh.ops.bisect_plane(h.bm, geom=h.bm.verts[:] + h.bm.edges[:] + h.bm.faces[:], plane_co=(0, 0, 1.8), plane_no=(0, 0.46, 1), clear_inner=True)
    for v in h.bm.verts: h.w(v, 'head')
    hair = h.build()
    news = [body, flash, hair]

    # =============================================================== ambient occlusion -> vertex colour
    for ob in news:
        me = ob.data; ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = ca
        for d in ca.data: d.color = (1, 1, 1, 1)
    if 'ao' in ARGS:
        t0 = time.time(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
        try: sc.world.light_settings.distance = 0.22
        except Exception: pass
        keep = set(o.name for o in news); hidden = []
        for o in bpy.data.objects:
            if o.name not in keep and not o.hide_render: o.hide_render = True; hidden.append(o)
        for ob in news:
            try:
                for o in bpy.context.view_layer.objects: o.select_set(False)
                ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active = ob; me = ob.data
                try: me.color_attributes.render_color_index = list(me.color_attributes).index(me.color_attributes['Col'])
                except Exception: pass
                bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
                ca = me.color_attributes['Col']                                                                 # lift: AO is a tint, not a blackout
                for d in ca.data:
                    c = d.color; d.color = (0.42 + 0.58 * c[0], 0.42 + 0.58 * c[1], 0.42 + 0.58 * c[2], 1)
                log('AO ok %s verts=%d %.0fs' % (ob.name, len(me.vertices), time.time() - t0))
            except Exception: log('AO FAIL %s %s' % (ob.name, traceback.format_exc()[-400:]))
        for o in hidden: o.hide_render = False

    for ob in news:
        ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and any(c.name == C for c in o.users_collection)]:   # mesh data named like its object, so the game's name test matches every part
        if o.data.name != o.name:
            clash = bpy.data.meshes.get(o.name)
            if clash and clash is not o.data: clash.name = o.name + '_old'
            o.data.name = o.name
    tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
    log('body verts=%d tris=%d mats=%d groups=%s' % (len(body.data.vertices), tris, len(body.data.materials), [g.name for g in body.vertex_groups]))

    # =============================================================== previews (workbench): default look in a few poses
    show = set(('Body', 'Flashlight', 'Hair_Buzz', 'Pack_Standard') if 'pack' in ARGS else ('Body', 'Flashlight', 'Hair_Buzz'))
    pobjs = [o for o in bpy.data.objects if o.type == 'MESH' and any(c.name == C for c in o.users_collection)]
    for o in pobjs: o.hide_render = o.name not in show
    cells = [('front', None, 1, 0, 8, None, None), ('q', None, 1, 35, 12, None, None), ('side', None, 1, 90, 8, None, None), ('back', None, 1, 180, 10, None, None),
             ('face', None, 1, 12, 4, 0.9, (0, 0, 1.74)), ('faceq', None, 1, 50, 6, 0.9, (0, 0, 1.74)), ('torso', None, 1, 20, 6, 1.5, (0, 0, 1.3)), ('feet', None, 1, 30, 20, 1.3, (0, 0, 0.3)),
             ('walk', 'walk', 4, 40, 10, None, None), ('run', 'run', 3, 60, 10, None, None), ('crouch', 'crouch', 9, 40, 10, None, None), ('wave', 'wave', 6, 20, 8, None, None)]
    for nm, tr, fr, az, el, dist, tgt in cells:
        try: H.preview(C, 'p5_' + nm, track=tr, frame=fr, size=512, azim=az, elev=el, dist=dist or 3.3, target=tgt or (0, 0, 0.97))
        except Exception: log('preview FAIL %s %s' % (nm, traceback.format_exc()[-300:]))
    for o in pobjs: o.hide_render = False
    if 'noexport' not in ARGS:
        log('export %s' % (H.export(C, 'player/player.glb'),))
        H.finish_all()
    log('DONE')

try: main()
except Exception: log('FAIL ' + traceback.format_exc())
