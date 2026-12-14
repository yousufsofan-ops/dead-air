# THE HANGER - a long sagging sack of stitched burlap on a frayed rope, ribs and a spine pressing out from inside, soaked dark
# at the bottom, where a bald grey head hangs out upside down (milky eyes, a grin of needle teeth). Two thin arms torn out
# through the sides, hanging against the sack, each ending in a spider of long hooked fingers.
# Origin (z=0) is the ceiling; everything hangs down to z=-2.35. Faces -Y.
import math
from mathutils import Vector, noise
from cr_lib import *

def nz(a, b=0.0): return noise.noise(Vector((a * 1.37, b * 2.11, 0.37)))

def loft(s, rings, m, closed=True):
    """rings of (point, weights) -> quads between consecutive rings (per-VERTEX weights, unlike sweep)"""
    loops = []
    for r in rings:
        vs = []
        for p, wd in r:
            bv = s.bm.verts.new(Vector(p)); s.w(bv, wd); vs.append(bv)
        loops.append(vs)
    faces = []
    for a, b in zip(loops, loops[1:]):
        n = len(a)
        for j in range(n if closed else n - 1): faces.append(s.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])))
    s._fin(faces, m, True); return faces

# sack rows: z, centre y, half width, half depth
SK = [(-0.44, 0.0, 0.045, 0.045), (-0.56, 0.0, 0.07, 0.068), (-0.66, 0.0, 0.125, 0.115), (-0.8, 0.0, 0.175, 0.155), (-1.0, -0.005, 0.215, 0.19), (-1.2, -0.012, 0.238, 0.215),
      (-1.36, -0.022, 0.266, 0.244), (-1.5, -0.03, 0.29, 0.27), (-1.63, -0.03, 0.283, 0.265), (-1.74, -0.02, 0.235, 0.225), (-1.82, -0.01, 0.16, 0.155), (-1.875, 0.0, 0.1, 0.098), (-1.9, 0.0, 0.085, 0.084)]
def sk(z): return interp(SK, z)
def wz(z):
    if z > -0.5: t = fade(z, -0.08, -0.5); return {'rope': 1.001 - t, 'body': t + 0.001}
    if z > -1.22: return 'body'
    if z > -1.56: t = fade(z, -1.22, -1.56); return {'body': 1.001 - t, 'lower': t + 0.001}
    if z > -1.82: return 'lower'
    t = fade(z, -1.82, -1.98) * 0.5; return {'lower': 1.001 - t, 'head': t + 0.001}
def surf(z, a, o=0.0):
    """point on the sack at height z, angle a in degrees (0 = front, 90 = its left, 180 = back), pushed out by o"""
    cy, ra, rb = sk(z); r = math.radians(a); return Vector(((ra + o) * math.sin(r), cy - (rb + o) * math.cos(r), z))

HZ = -2.0; HSC = 1.22                                                               # skull base; the head is built upright in (x, y, zl) and hung upside down
# skull rows: zl (0 = neck, 0.31 = crown), centre y, half width, half depth
HSK = [(0.0, 0.0, 0.052, 0.056), (0.03, -0.008, 0.074, 0.082), (0.075, -0.012, 0.096, 0.102), (0.13, -0.01, 0.1, 0.106), (0.19, -0.004, 0.102, 0.112), (0.25, 0.002, 0.094, 0.106), (0.29, 0.004, 0.068, 0.078), (0.31, 0.004, 0.035, 0.04)]
def hp(x, y, zl): return Vector((x, y, HZ - zl))
def hy(zl, x, o=0.0):
    cy, ra, rb = interp(HSK, zl); return cy - (rb + o) * math.sqrt(max(0.02, 1 - (x / (ra + o)) ** 2))

def build(K):
    s = K.S(); J = K.J; M = K.M
    sack = M('sack', (0.64, 0.57, 0.42), rough=0.95); taut = M('sack_taut', (0.74, 0.67, 0.5), rough=0.8); patch = M('patch', (0.47, 0.44, 0.36), rough=0.95); rope = M('rope', (0.56, 0.47, 0.3), rough=0.9); skin = M('grey', (0.6, 0.6, 0.57), rough=0.55)
    wet = M('wet', (0.2, 0.06, 0.05), rough=0.2); dark = M('dark', (0.03, 0.02, 0.02), rough=1.0); thread = M('thread', (0.1, 0.07, 0.05), rough=0.8)
    teeth = M('teeth', (0.85, 0.8, 0.62), rough=0.3); eye = M('eye', (0.88, 0.93, 0.88), emit=(0.7, 0.85, 0.75), estr=1.6)
    nail = M('claw', (0.1, 0.09, 0.08), rough=0.35); gum = M('gum', (0.32, 0.12, 0.13), rough=0.4)
    HD = 'head'
    # ---- the sack: cinched and pleated under the rope, all the weight sunk to the bottom
    N = 26; zs = [-0.44 - i * (1.46 / 27) for i in range(28)]; rings = []
    for z in zs:
        cy, ra, rb = sk(z); ring = []
        for j in range(N):
            a = 2 * math.pi * j / N; f = 1 + 0.11 * math.sin(a * 9 + 1) * fade(z, -0.98, -0.6) + 0.035 * nz(a * 2.0 + 5, z * 4) + 0.05 * math.sin(a * 7) * fade(z, -1.74, -1.89)
            ring.append(((ra * f * math.sin(a), cy - rb * f * math.cos(a), z), wz(z)))
        rings.append(ring)
    loft(s, rings, sack)
    s.sph((0.17, 0.17, 0.05), (0, 0, -1.89), dark, wz(-1.89), seg=10)                                               # the dark inside the mouth of the sack
    for j in range(9):                                                                                            # ragged hem around the neck
        a = j * 40 + 14 * nz(j, 3); ln = 0.04 + 0.05 * abs(nz(j, 8)); p = surf(-1.892, a, 0.003); out = Vector((p.x, p.y, 0)).normalized()
        s.sweep([(p + Vector((0, 0, 0.03)), 0.03, 0.005, wz(-1.87)), (p + out * 0.02 - Vector((0, 0, ln * 0.5)), 0.024, 0.004, wz(-1.93)), (p + out * 0.035 - Vector((0, 0, ln * 0.8)), 0.012, 0.004, wz(-1.93))], sack, n=5, caps=(None, ln * 0.3))
    for j in range(7):                                                                                            # it drips
        a = j * 51 + 20 * nz(j, 11); z = -1.66 - 0.05 * abs(nz(j, 13)); p = surf(z, a, -0.012)
        s.spike(p, p - Vector((0, 0, 0.07 + 0.06 * abs(nz(j, 17)))), 0.012, wet, wz(z), n=5)
    # ribs pressing out through the cloth (both flanks, from the spine round to the front seam)
    for i in range(7):
        z0 = -1.0 - i * 0.088
        for sx in (1, -1):
            pts = []
            for k in range(9):
                t = k / 8; z = z0 - 0.15 * t ** 1.5; rr = 0.02 * (1 - 0.5 * t ** 2); pts.append((surf(z, sx * (168 - 112 * t), 0.003), rr, rr * 0.8, wz(z)))
            s.sweep(pts, taut, n=6)
    for i in range(15):                                                                                           # vertebrae down the back
        z = -0.74 - i * 0.07; r = 0.055 - 0.012 * abs(i - 8) / 8
        s.sph((r, r * 0.8, r * 0.9), surf(z, 180, -0.004), taut, wz(z), seg=8)
    for a, z, sz in [(150, -0.97, (0.13, 0.08, 0.16)), (-152, -0.99, (0.12, 0.08, 0.15)), (35, -1.44, (0.1, 0.07, 0.1)), (-50, -1.22, (0.08, 0.06, 0.09)), (-20, -1.58, (0.11, 0.07, 0.09)), (128, -1.66, (0.09, 0.07, 0.1))]:
        s.sph(sz, surf(z, a, -0.012), taut, wz(z), seg=10, rot=(0, 0, -a))                                         # shoulder blades, a knee, an elbow... something folded up in there
    for a0, a1, z0, z1 in [(38, 78, -0.76, -0.95), (-56, -20, -1.02, -1.2), (150, 196, -0.62, -0.74)]:                # patches, sewn on by someone
        g = [[(surf(lerp(z0, z1, r / 3) + 0.012 * nz(r, c + a0), lerp(a0, a1, c / 3) + 2.5 * nz(c, r + a0), 0.007), wz(z0)) for c in range(4)] for r in range(4)]
        loft(s, g, patch, closed=False)
        for k in range(12):
            u = (k % 3 + 0.5) / 3; e = k // 3; zz, aa = [(z0, lerp(a0, a1, u)), (z1, lerp(a0, a1, u)), (lerp(z0, z1, u), a0), (lerp(z0, z1, u), a1)][e]
            dz, da = ((0.022, 0), (0.022, 0), (0, 4.5), (0, 4.5))[e]
            s.sweep([(surf(zz + dz, aa - da, 0.003), 0.005, 0.005, wz(zz)), (surf(zz, aa, 0.016), 0.005, 0.005, wz(zz)), (surf(zz - dz, aa + da, 0.003), 0.005, 0.005, wz(zz))], thread, n=4)
    # the long seam down the front, sewn shut with crossed stitches
    def seam(z): return 13 + 9 * math.sin(z * 5.0)
    s.sweep([(surf(z, seam(z), 0.0), 0.014, 0.012, wz(z)) for z in [-0.66 - k * 0.059 for k in range(20)]], sack, n=5)
    for k in range(18):
        z = -0.7 - k * 0.062; a = seam(z); d = 6.5 + 3 * abs(nz(k, 2)); da = 0.022
        for q in (1, -1):
            s.sweep([(surf(z + q * da, a - d, 0.002), 0.0055, 0.0055, wz(z)), (surf(z, a, 0.018), 0.0055, 0.0055, wz(z)), (surf(z - q * da, a + d, 0.002), 0.0055, 0.0055, wz(z))], thread, n=4)
    # ---- rope: three twisted strands, rooted into the ceiling, wound round the neck of the sack
    for k in range(3):
        pts = []
        for i in range(19):
            z = 0.0 - i * 0.5 / 18; a = math.radians(k * 120 + z * -1350); wd = {'root': 0.5, 'rope': 0.5} if i == 0 else wz(z)
            pts.append(((0.024 * math.cos(a), 0.024 * math.sin(a), z), 0.027, 0.027, wd))
        s.sweep(pts, rope, n=6, caps=(None, None))
    for k in range(7):                                                                                            # roots gripping the ceiling
        a = math.radians(k * 51 + 14 * nz(k, 1)); c, sn = math.cos(a), math.sin(a); ln = 0.17 + 0.07 * nz(k, 5)
        s.sweep([((c * 0.015, sn * 0.015, -0.13), 0.022, 0.022, 'rope'), ((c * 0.05, sn * 0.05, -0.045), 0.024, 0.022, {'root': 0.6, 'rope': 0.4}), ((c * 0.1, sn * 0.1, -0.012), 0.024, 0.014, 'root'),
                 ((c * ln, sn * ln, -0.006), 0.014, 0.008, 'root')], rope, n=6, caps=(None, 0.06))
    for i, z in enumerate((-0.47, -0.51, -0.55, -0.59)):                                                         # noose coils
        cy, ra, rb = sk(z); o = 0.02 + 0.004 * (i % 2)
        s.sweep([(((ra + o) * math.sin(math.radians(a)), -(rb + o) * math.cos(math.radians(a)), z + 0.012 * math.sin(math.radians(a + i * 70))), 0.022, 0.022, wz(z)) for a in range(0, 361, 30)], rope, n=6, caps=(None, None))
    s.sph((0.1, 0.085, 0.1), (0.035, -0.085, -0.525), rope, wz(-0.52), seg=8)                                       # the knot, and its loose end
    s.sweep([((0.05, -0.1, -0.55), 0.02, 0.02, wz(-0.55)), ((0.1, -0.17, -0.66), 0.019, 0.019, 'body'), ((0.125, -0.19, -0.82), 0.018, 0.018, 'body'), ((0.12, -0.2, -0.93), 0.024, 0.024, 'body')], rope, n=6)
    for k in range(5): s.spike((0.12, -0.2, -0.93), (0.12 + 0.05 * nz(k, 1), -0.2 + 0.05 * nz(k, 2), -1.02 - 0.03 * abs(nz(k, 3))), 0.007, rope, 'body', n=4)
    for k in range(14):                                                                                           # frayed fibres
        z = -0.04 - k * 0.034; a = k * 2.4; c, sn = math.cos(a), math.sin(a)
        s.spike((c * 0.035, sn * 0.035, z), (c * (0.09 + 0.03 * nz(k, 4)), sn * (0.09 + 0.03 * nz(k, 6)), z + 0.03 * nz(k, 9)), 0.005, rope, wz(z), n=4, bend=(0, 0, 0.015))
    # ---- arms: torn out through the flanks, hanging down the sides
    for sx, sf in ((1, '.L'), (-1, '.R')):
        ar = 'arm' + sf; cl = 'claw' + sf; a, b = J[ar]; c = J[cl][1]; e = a.lerp(b, 0.46) + Vector((sx * 0.055, 0.06, 0))
        s.sph((0.06, 0.17, 0.19), a + Vector((-sx * 0.035, 0, 0)), wet, 'body', seg=10)                              # the wound it came out of
        for k in range(9):
            an = k * 0.7 + sx; o = Vector((0, math.cos(an), math.sin(an))); ln = 0.05 + 0.04 * abs(nz(k, sx))
            p0 = a + Vector((-sx * 0.045, 0, 0)) + o * 0.085; p1 = a + Vector((sx * 0.015, 0, 0)) + o * (0.085 - ln * 0.3) - Vector((0, 0, ln * 0.4))
            s.sweep([(p0, 0.03, 0.005, 'body'), (p1, 0.018, 0.004, 'body')], sack, n=5, caps=(None, ln * 0.6))     # torn flaps round the hole
        s.sweep([(a + Vector((-sx * 0.09, 0, 0.03)), 0.04, 0.04, 'body'), (a + Vector((-sx * 0.005, 0, 0)), 0.05, 0.05, {'body': 0.4, ar: 0.6}), (a.lerp(e, 0.3), 0.03, 0.035, ar), (a.lerp(e, 0.72), 0.026, 0.03, ar),
                 (e, 0.037, 0.04, ar), (e.lerp(b, 0.25), 0.028, 0.031, ar), (e.lerp(b, 0.65), 0.021, 0.024, ar), (b, 0.03, 0.026, {ar: 0.5, cl: 0.5})], skin, n=8, caps=(None, None))
        s.sph((0.045, 0.05, 0.05), e + Vector((sx * 0.012, 0.022, 0.0)), skin, ar, seg=7)                            # elbow
        for k in (-1, 1): s.sweep([(e.lerp(b, 0.3) + Vector((0, k * 0.02, 0)), 0.006, 0.006, ar), (e.lerp(b, 0.65) + Vector((0, k * 0.017, 0)), 0.005, 0.005, ar), (b + Vector((0, k * 0.015, 0.02)), 0.006, 0.006, ar)], skin, n=4)   # tendons
        long_hand(s, b, c, sx, skin, nail, cl)
    # ---- neck and head, upside down
    s.sweep([((0, -0.008, -1.8), 0.075, 0.075, 'lower'), ((0, 0, -1.87), 0.046, 0.05, 'lower'), ((0, 0.004, -1.93), 0.036, 0.042, {'lower': 0.6, HD: 0.4}), ((0, 0.004, -1.975), 0.04, 0.046, HD), ((0, 0, HZ - 0.03), 0.062, 0.066, HD)], skin, n=10, caps=(None, None))
    s.sph((0.03, 0.035, 0.04), (0, -0.04, -1.955), skin, HD, seg=6)                                                   # adam's apple, upside down
    for sx in (1, -1): s.sweep([((sx * 0.03, -0.03, -1.85), 0.01, 0.01, 'lower'), ((sx * 0.03, -0.034, -1.94), 0.01, 0.011, {'lower': 0.5, HD: 0.5}), ((sx * 0.055, -0.06, HZ - 0.05), 0.011, 0.011, HD)], skin, n=5)
    n0 = len(s.bm.verts)
    s.tube([(hp(0, cy, zl), ra, rb, HD) for zl, cy, ra, rb in HSK], skin, n=16, caps=(None, 0.012))
    for sx in (1, -1):
        ex = sx * 0.044; ey = hy(0.19, 0.044); d = 0.043 if sx > 0 else 0.035
        s.sph((0.068, 0.05, 0.06), hp(ex, ey + 0.02, 0.19), dark, HD, seg=10)                                       # socket
        s.sph((d, d, d), hp(ex, ey + 0.004 + d * 0.5 - 0.012, 0.19), eye, HD, seg=10)                                                 # milky eyeball, bulging, one swollen
        s.sweep([(hp(sx * 0.012, hy(0.208, 0.012) - 0.006, 0.208), 0.013, 0.012, HD), (hp(sx * 0.046, hy(0.232, 0.046) - 0.014, 0.234), 0.018, 0.013, HD), (hp(sx * 0.09, hy(0.225, 0.09) - 0.002, 0.226), 0.012, 0.01, HD)], skin, n=6)   # brow
        s.sweep([(hp(sx * 0.024, hy(0.15, 0.024) - 0.004, 0.153), 0.011, 0.01, HD), (hp(sx * 0.06, hy(0.147, 0.06) - 0.008, 0.149), 0.014, 0.012, HD), (hp(sx * 0.095, hy(0.155, 0.095), 0.16), 0.011, 0.01, HD)], skin, n=6)         # cheekbone
        s.sph((0.012, 0.016, 0.026), hp(sx * 0.011, hy(0.158, 0.011) + 0.001, 0.158), dark, HD, seg=6, rot=(0, sx * 14, 0))                                                # nostril slit
        s.sph((0.022, 0.05, 0.075), hp(sx * 0.103, 0.012, 0.18), skin, HD, seg=7, rot=(0, 0, sx * 16))               # shrivelled ear
    # the grin: split back to the ears, curling up at the corners, two rows of needles
    A = 66
    def lo(a): return 0.05 + 0.06 * (abs(a) / A) ** 2
    def hi(a): return 0.128 + 0.016 * (abs(a) / A) ** 2
    def mp(a, zl, o): x = 0.09 * math.sin(math.radians(a)); return hp(x, hy(zl, abs(x), o), zl)
    s.sweep([(mp(a, (lo(a) + hi(a)) / 2, -0.004), 0.014, (hi(a) - lo(a)) / 2 + 0.006, HD) for a in range(-A, A + 1, 11)], dark, n=6)
    s.sweep([(mp(a, lo(a) - 0.004, 0.003), 0.01, 0.009, HD) for a in range(-A, A + 1, 11)], gum, n=5); s.sweep([(mp(a, hi(a) + 0.004, 0.003), 0.01, 0.009, HD) for a in range(-A, A + 1, 11)], gum, n=5)
    for i in range(17):
        a = lerp(-A + 3, A - 3, i / 16); g = hi(a) - lo(a); ln = g * (0.62 + 0.3 * nz(i, 2)); r = 0.0058 * (1 + 0.3 * nz(i, 5))
        s.spike(mp(a, lo(a) - 0.002, 0.007), mp(a + 2 * nz(i, 7), lo(a) + ln, 0.012), r, teeth, HD, n=5)
    for i in range(16):
        a = lerp(-A + 6, A - 6, i / 15); g = hi(a) - lo(a); ln = g * (0.66 + 0.3 * nz(i, 3)); r = 0.0062 * (1 + 0.3 * nz(i, 6))
        s.spike(mp(a, hi(a) + 0.002, 0.007), mp(a + 2 * nz(i, 8), hi(a) - ln, 0.014), r, teeth, HD, n=5)
    def hsp(zl, a, o=0.0): cy, ra, rb = interp(HSK, zl); return hp((ra + o) * math.sin(math.radians(a)), cy - (rb + o) * math.cos(math.radians(a)), zl)
    for k, a0 in enumerate([-150, -75, -25, 40, 105, 172]):                                                       # veins standing out on the scalp, swollen with the blood that has run to its head
        zls = [0.175, 0.205, 0.235, 0.262, 0.285, 0.3]
        s.sweep([(hsp(zl, a0 + 22 * math.sin(zl * 34 + k * 2.1), 0.0015), 0.0055 - i * 0.0005, 0.005 - i * 0.0005, HD) for i, zl in enumerate(zls)], skin, n=4)
    for k, (x, y) in enumerate([(0.0, -0.02), (0.04, -0.055), (-0.045, 0.03)]):                                  # it drips from the crown
        s.spike(hp(x, y, 0.29), hp(x, y, 0.335 + 0.03 * abs(nz(k, 3))), 0.007, wet, HD, n=5)
    s.bm.verts.ensure_lookup_table(); base = Vector((0, 0, HZ))                                                    # the head is a size too big for the neck
    for v in s.bm.verts[n0:]: v.co = base + (v.co - base) * HSC
    s.rough(0.01, 5.0, mats=[sack, taut]); s.rough(0.004, 14.0, mats=[skin]); s.rough(0.004, 30.0, mats=[rope])
    def paint(co, no, mn):
        if mn == 'sack':
            a = math.atan2(co.x, -co.y); weave = mottle(co, 45.0, 0.82, 1.0) * mottle(co, 8.0, 0.78, 1.0, 2)
            start = -0.55 - 0.6 * (noise.noise(Vector((a * 1.6, 3.0, 0))) * 0.5 + 0.5); run = fade(co.z, start, start - 0.3) * (0.3 + 0.7 * fade(noise.noise(Vector((a * 5.0, 9.0, co.z * 0.5))), -0.15, 0.3))
            soak = fade(co.z, -1.2, -1.72) * (0.75 + 0.25 * fade(noise.noise(Vector((a * 3.0, co.z * 3.0, 4.0))), -0.3, 0.2)); hole = fade(abs(co.z + 1.04) * 0.6 + abs(abs(co.x) - 0.21) * 0.5 + abs(co.y) * 0.5, 0.2, 0.05)
            w = max(run * 0.9, soak * 0.96, hole * 0.9)
            return (weave * (1 - 0.7 * w), weave * (1 - 0.87 * w), weave * (1 - 0.9 * w))
        if mn == 'patch': g = mottle(co, 45.0, 0.8, 1.0) * mottle(co, 8.0, 0.8, 1.0, 6); return (g, g, g)
        if mn == 'sack_taut':
            g = mottle(co, 30.0, 0.85, 1.0); w = fade(co.z, -1.3, -1.8) * 0.75; return (g * (1 - 0.55 * w), g * (1 - 0.75 * w), g * (1 - 0.8 * w))
        if mn == 'rope': g = mottle(co, 30.0, 0.7, 1.0) * (0.7 + 0.3 * fade(co.z, -0.6, -0.2)); return (g, g * 0.97, g * 0.92)
        if mn == 'grey':
            g = mottle(co, 9.0, 0.7, 1.0) * mottle(co, 27.0, 0.88, 1.0, 4); blood = fade(co.z, -2.27, -2.4) * 0.6 if abs(co.x) < 0.2 else 0     # runs down to the crown
            return (g * (1 - 0.35 * blood), g * (1 - 0.75 * blood), g * (1 - 0.75 * blood))
        if mn == 'teeth': return (0.95, 0.85, 0.62)
        return None
    K.paint = paint
    # the turnaround cells show a blend of all clips (the body 3.5 m away), so take the real turnaround from the idle clip
    K.views = [('idle front', 'idle', 72, 0, 6, None, None), ('idle 3/4', 'idle', 72, 40, 10, None, None), ('idle side', 'idle', 72, 90, 4, None, None), ('idle back', 'idle', 72, 180, 8, None, None),
               ('head', 'idle', 72, 14, -4, 1.05, (0, -0.05, -2.17)), ('ribs', 'idle', 72, 140, 4, 2.0, (0, 0, -1.4)), ('hand', 'idle', 72, 60, 0, 1.2, (0.4, -0.15, -1.95)), ('top', 'idle', 72, 30, 10, 1.5, (0, 0, -0.45))]
    return s

def long_hand(s, w, tip, sx, skin, nail, wd):
    """narrow palm and four fingers far too long, three knuckles each, hooked in toward whoever is below"""
    d = (tip - w).normalized(); L = (tip - w).length; pn = Vector((-sx * 0.55, -0.8, 0.2)).normalized(); side = d.cross(pn).normalized(); pn = side.cross(d).normalized()
    s.sweep([(w, 0.03, 0.022, wd), (w + d * L * 0.1, 0.045, 0.018, wd), (w + d * L * 0.2, 0.048, 0.016, wd)], skin, n=8, sq=2.5, up=pn, caps=(None, 'round'))
    for i in range(4):
        f = i / 3 - 0.5; base = w + d * L * 0.19 + side * f * 0.075; fd = (d + side * f * 0.4).normalized(); ln = L * (0.8 - abs(f) * 0.16 + 0.05 * nz(i, sx))
        q1 = base + fd * ln * 0.4 - pn * 0.012; q2 = base + fd * ln * 0.72 + pn * ln * 0.07; q3 = base + fd * ln * 0.96 + pn * ln * 0.24
        s.sweep([(base - fd * 0.02, 0.013, 0.012, wd), (base.lerp(q1, 0.5), 0.0095, 0.0095, wd), (q1, 0.0155, 0.014, wd), (q1.lerp(q2, 0.5), 0.009, 0.009, wd), (q2, 0.014, 0.013, wd), (q2.lerp(q3, 0.6), 0.008, 0.008, wd), (q3, 0.011, 0.01, wd)],
                skin, n=6, caps=(None, 'round'), up=pn)
        s.spike(q3 - (q3 - q2).normalized() * 0.01, q3 + (pn * 0.75 + Vector((0, 0, 0.55)) + fd * 0.15).normalized() * 0.075, 0.009, nail, wd, n=5, bend=tuple(fd * 0.018))
    tb = w + d * L * 0.07 - side * 0.04 * sx * (1 if side.x * sx > 0 else -1); td = (d * 0.55 + pn * 0.5 - side * 0.5 * sx * (1 if side.x * sx > 0 else -1)).normalized(); ln = L * 0.36
    q1 = tb + td * ln * 0.5; q2 = tb + td * ln + pn * ln * 0.2
    s.sweep([(tb, 0.014, 0.013, wd), (tb.lerp(q1, 0.5), 0.01, 0.01, wd), (q1, 0.015, 0.014, wd), (q1.lerp(q2, 0.5), 0.009, 0.009, wd), (q2, 0.011, 0.01, wd)], skin, n=6, caps=(None, 'round'))
    s.spike(q2, q2 + (pn * 0.8 + Vector((0, 0, 0.4))).normalized() * 0.06, 0.009, nail, wd, n=5)
