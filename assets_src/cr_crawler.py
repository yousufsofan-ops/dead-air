# THE CRAWLER - sofa-sized spider-centipede. Shingled black chitin over a pale belly, a bloated ribbed abdomen with plate islands,
# eight high-kneed needle legs, two mantis forearms, and a pale hairless human head on a stretched neck: eye clusters, split mandible jaw.
import math
from mathutils import Vector
from cr_lib import *

def build(K):
    s = K.S(); J = K.J; M = K.M
    chit = M('chitin', (0.14, 0.125, 0.155), rough=0.3, metal=0.15); plate = M('plate', (0.22, 0.19, 0.215), rough=0.35, metal=0.2)
    pale = M('pale', (0.78, 0.71, 0.66), rough=0.45); soft = M('soft', (0.7, 0.55, 0.5), rough=0.5); gum = M('gum', (0.45, 0.1, 0.12), rough=0.3)
    dark = M('dark', (0.03, 0.02, 0.025), rough=1.0); teeth = M('teeth', (0.9, 0.85, 0.7), rough=0.35); bris = M('bristle', (0.07, 0.06, 0.06), rough=0.9)
    eye = M('glow_eye', (1.0, 0.9, 0.4), emit=(1.0, 0.85, 0.3), estr=4.0)
    BD = 'body'
    # ---- thorax (pale underbody).  rows: y, centre z, half width, half height, squareness
    T = [(-0.6, 0.56, 0.13, 0.12, 2.0), (-0.45, 0.57, 0.25, 0.18, 2.2), (-0.15, 0.58, 0.33, 0.215, 2.3), (0.2, 0.575, 0.345, 0.22, 2.3), (0.55, 0.55, 0.31, 0.205, 2.2), (0.8, 0.53, 0.22, 0.16, 2.0), (0.92, 0.52, 0.12, 0.1, 2.0)]
    s.sweep([((0, y, z), ra, rb, BD, q) for y, z, ra, rb, q in T], soft, n=16, caps=('round', 'round'))
    # ---- abdomen: bloated, ribbed.  rows: y, z, half width, half height
    A = [(0.6, 0.52, 0.2, 0.16), (0.78, 0.525, 0.36, 0.29), (1.02, 0.535, 0.47, 0.375), (1.28, 0.53, 0.5, 0.39), (1.52, 0.505, 0.45, 0.35), (1.74, 0.47, 0.33, 0.26), (1.9, 0.44, 0.19, 0.15), (1.98, 0.43, 0.09, 0.07)]
    def wab(y):
        if y < 0.78: return {BD: 0.5, 'abd': 0.5}
        if y < 1.1: return 'abd'
        if y < 1.4: t = (y - 1.1) / 0.3; return {'abd': 1 - t, 'abd2': t}
        return 'abd2'
    SEG = 0.2; rings = []; y = 0.6
    while y <= 1.981:
        z, ra, rb = interp(A, y); g = 1 + 0.09 * math.cos(2 * math.pi * (y - 0.72) / SEG) * fade(y, 0.62, 0.8)      # swollen segments, creases between
        rings.append(((0, y, z - 0.02 * (g - 1) * 8 * 0), ra * g, rb * g, wab(y), 2.15)); y += 0.04
    s.sweep(rings, soft, n=18, caps=(None, 'round'))
    # ---- chitin plates.  each is a short closed shell sunk into the body so only its upper part shows; rear edge flared over the next
    def shell(tab, y0, y1, wd, m, wfrac, cfrac, proud, flare, n=14, q=2.7):
        rr = []
        for t, f in ((0, 0.0), (0.3, 0.55), (0.7, 0.9), (1, 1.0)):
            y = lerp(y0, y1, t); r = interp(tab, y); z, ra, rb = r[0], r[1], r[2]
            rr.append(((0, y, z + cfrac * rb + 0.012 * f), wfrac * ra * (1 + flare * f) + 0.004, ((1 - cfrac) * rb + proud) * (1 + flare * f * 0.6), wd(y) if callable(wd) else wd, q))
        s.sweep(rr, m, n=n, caps=(0.008, 0.012))
    TP = [(-0.57, -0.37), (-0.31, -0.11), (-0.05, 0.16), (0.22, 0.42), (0.48, 0.65), (0.71, 0.87)]
    for i, (y0, y1) in enumerate(TP):
        shell(T, y0, y1, BD, plate if i % 2 == 0 else chit, 1.05, 0.28, 0.035, 0.07)
        z, ra, rb, q = interp(T, y1)
        for sx in (1, -1):                                                                     # a hooked spine on each rear corner
            s.spike((sx * ra * 0.98, y1 - 0.04, z + 0.3 * rb), (sx * (ra + 0.13), y1 + 0.06, z + 0.3 * rb + 0.05), 0.03, chit, BD, n=5, bend=(0, 0, 0.02))
        s.spike((0, y1 - 0.05, z + rb + 0.02), (0, y1 + 0.05, z + rb + 0.1), 0.028, chit, BD, n=5)   # dorsal keel tooth
    AP = [(0.74, 0.9), (0.95, 1.11), (1.16, 1.32), (1.37, 1.53), (1.58, 1.73), (1.78, 1.9)]
    for i, (y0, y1) in enumerate(AP):                                                          # islands of plate stretched apart on the swollen skin
        shell(A, y0, y1, wab, chit if i % 2 == 0 else plate, 0.6, 0.55, 0.03, 0.06, n=12)
        ym = (y0 + y1) / 2; z, ra, rb = interp(A, ym)
        s.spike((0, ym, z + rb + 0.01), (0, ym + 0.07, z + rb + 0.1), 0.026, chit, wab(ym), n=5)
        for sx in (1, -1):                                                                     # small side plates low on the flank
            a = math.radians(62); p = Vector((sx * math.sin(a) * ra, ym, z + math.cos(a) * rb))
            s.sph((0.05, 0.15, 0.16), p + Vector((sx * 0.005, 0, 0)), chit, wab(ym), seg=8, rot=(0, sx * 28, 0))
            a = math.radians(105); p = Vector((sx * math.sin(a) * ra, ym, z + math.cos(a) * rb))
            s.spike(p - Vector((sx * 0.02, 0, 0)), p + Vector((sx * 0.1, 0.04, -0.02)), 0.012, bris, wab(ym), n=4)
    s.sweep([((0, 1.9, 0.44), 0.07, 0.06, 'abd2'), ((0, 2.02, 0.43), 0.045, 0.04, 'abd2'), ((0, 2.1, 0.45), 0.025, 0.022, 'abd2')], chit, n=7, caps=(None, 0.09))   # tail spike
    # ---- legs: coxa, femur rising to a high swollen knee, tibia, a second joint, needle tarsus
    UP = (0, 0, 1)
    def leg(hip, knee, sx, k):
        a, b = J[hip]; c = J[knee][1]; d1 = (b - a).normalized(); m = b.lerp(c, 0.5) + Vector((sx * 0.05, 0, 0)); d3 = (c - m).normalized(); d2 = (m - b).normalized(); F = 1.2
        def R(pt, ra, rb, wd): return (pt, ra * F, rb * F, wd)
        s.sph((0.2, 0.17, 0.18), a + d1 * 0.03, plate, {BD: 0.6, hip: 0.4}, seg=8)                                      # coxa
        s.sweep([R(a - d1 * 0.06, 0.05, 0.05, {BD: 0.5, hip: 0.5}), R(a + d1 * 0.1, 0.058, 0.06, hip), R(a.lerp(b, 0.4), 0.062, 0.072, hip), R(a.lerp(b, 0.75), 0.04, 0.045, hip),
                 R(b - d1 * 0.11, 0.04, 0.044, hip), R(b - d1 * 0.05, 0.062, 0.066, hip)], chit, n=8, caps=(None, 'round'), up=UP)
        s.sph((0.13, 0.13, 0.13), b, soft, {hip: 0.5, knee: 0.5}, seg=8)                                                # pale knee membrane
        s.spike(b - d1 * 0.07 + Vector((0, 0, 0.03)), b + Vector((sx * 0.05, 0, 0.17)), 0.034, chit, hip, n=5)          # knee spur
        s.sweep([R(b + d2 * 0.05, 0.06, 0.064, knee), R(b + d2 * 0.12, 0.044, 0.048, knee), R(b.lerp(m, 0.5), 0.047, 0.052, knee), R(m - d2 * 0.1, 0.032, 0.034, knee), R(m - d2 * 0.04, 0.046, 0.048, knee)], chit, n=8, caps=('round', 'round'), up=UP)
        s.sph((0.09, 0.09, 0.09), m, soft, knee, seg=6)
        s.sweep([R(m + d3 * 0.04, 0.042, 0.044, knee), R(m + d3 * 0.1, 0.03, 0.031, knee), R(m.lerp(c, 0.55), 0.022, 0.023, knee), R(c - d3 * 0.1, 0.011, 0.011, knee)], chit, n=7, caps=('round', 0.1), up=UP)
        for i in range(4):                                                                                              # bristles
            t = 0.25 + i * 0.17; p = a.lerp(b, t); h = noise.noise(Vector((i * 2.3, k * 1.7, 0.4)))
            s.spike(p + Vector((0, 0, 0.04)), p + Vector((sx * -0.03, 0.05 * h, 0.13 + 0.03 * h)), 0.011, bris, hip, n=4)
        for i in range(6):
            t = 0.12 + i * 0.14; p = b.lerp(c, t) + Vector((sx * 0.05 * math.sin(math.pi * t), 0, 0)); h = noise.noise(Vector((i * 1.9, k * 2.1, 3.4)))
            s.spike(p, p + Vector((sx * 0.1, (0.07 if i % 2 else -0.07) + 0.03 * h, 0.03)), 0.01, bris, knee, n=4)
    k = 0
    for sx, sg in ((1, 'L'), (-1, 'R')):
        for nm in ('f', 'm1', 'm2', 'b'):
            leg('hip%s.%s' % (nm, sg), 'knee%s.%s' % (nm, sg), sx, k); k += 1
    # ---- shoulders + raptorial forearms
    NK = 'neck'
    for sx, sg in ((1, 'L'), (-1, 'R')):
        AR = 'arm.' + sg; CL = 'claw.' + sg; a, b = J[AR]; c = J[CL][1]; d1 = (b - a).normalized(); d2 = (c - b).normalized()
        s.sph((0.24, 0.3, 0.22), a + Vector((-sx * 0.04, 0.06, 0.0)), plate, {BD: 0.6, NK: 0.4}, seg=10)                # shoulder boss
        s.sweep([(a - d1 * 0.05, 0.06, 0.06, {NK: 0.5, AR: 0.5}), (a + d1 * 0.08, 0.068, 0.072, AR), (a.lerp(b, 0.45), 0.07, 0.085, AR), (a.lerp(b, 0.8), 0.045, 0.055, AR), (b - d1 * 0.04, 0.06, 0.068, AR)], chit, n=9, caps=(None, 'round'), up=UP)
        s.sph((0.11, 0.11, 0.11), b, soft, {AR: 0.5, CL: 0.5}, seg=8)
        s.spike(b - d1 * 0.05 + Vector((0, 0, 0.03)), b + Vector((sx * 0.03, 0.06, 0.15)), 0.028, chit, AR, n=5)        # elbow spur
        # the blade: flattened, serrated on the lower edge, ending in a long hook
        w = b.lerp(c, 0.72)
        s.sweep([(b + d2 * 0.03, 0.05, 0.062, CL), (b.lerp(w, 0.3), 0.04, 0.075, CL), (b.lerp(w, 0.7), 0.032, 0.062, CL), (w, 0.03, 0.04, CL)], chit, n=8, caps=('round', None), up=(sx, 0, 0))
        s.sweep([(w, 0.03, 0.04, CL), (w.lerp(c, 0.5) + Vector((0, -0.03, 0.0)), 0.02, 0.026, CL), (c + Vector((0, 0.0, 0.03)), 0.009, 0.011, CL)], chit, n=7, caps=(None, 0.06), up=(sx, 0, 0))
        nrm = d2.cross(Vector((sx, 0, 0))).normalized()
        if nrm.z > 0: nrm = -nrm
        for i in range(7):                                                                                             # serration
            p = b.lerp(w, 0.12 + i * 0.13); ln = 0.05 + 0.035 * math.sin(i * 1.9) ** 2
            s.spike(p + nrm * 0.04, p + nrm * (0.06 + ln) + d2 * 0.035, 0.014, teeth, CL, n=4)
        for j, off in enumerate((-0.035, 0.035)):                                                                      # two short opposing hooks at the wrist
            s.spike(w + Vector((off, 0, 0)), w + d2 * 0.12 + nrm * 0.07 + Vector((off * 1.6, 0, 0)), 0.016, chit, CL, n=5, bend=tuple(-nrm * 0.02))
    # ---- neck: stretched, pale, corded
    na, nb = J[NK]; HD = 'head'
    NP = [((0, -0.5, 0.57), 0.13, 0.13, BD), ((0, -0.58, 0.585), 0.09, 0.098, {BD: 0.5, NK: 0.5}), (na.lerp(nb, 0.4) + Vector((0, 0, 0.04)), 0.058, 0.07, NK), (na.lerp(nb, 0.75) + Vector((0, 0, 0.035)), 0.052, 0.062, NK), ((0, -0.89, 0.62), 0.075, 0.088, {NK: 0.5, HD: 0.5}), ((0, -0.98, 0.625), 0.085, 0.1, HD)]
    s.sweep(NP, pale, n=12, caps=(None, None))
    for i in range(6):                                                                                                 # vertebrae pushing through the skin
        t = 0.1 + i * 0.16; p = Vector((0, lerp(-0.56, -0.92, t), lerp(0.69, 0.7, t) + 0.02 * math.sin(math.pi * t)))
        s.sph((0.045, 0.05, 0.04), p, pale, NK if 0.15 < t < 0.85 else ({BD: 0.5, NK: 0.5} if t <= 0.15 else {NK: 0.5, HD: 0.5}), seg=6)
    for sx in (1, -1):                                                                                                 # tendon cords
        s.sweep([((sx * 0.1, -0.5, 0.52), 0.02, 0.02, BD), ((sx * 0.06, -0.68, 0.55), 0.016, 0.016, NK), ((sx * 0.07, -0.93, 0.56), 0.015, 0.015, HD)], pale, n=5)
    # ---- head: hairless human skull shape, face forward, 1.3x life size.  rows: z, y centre, half width, half depth (life-size numbers, scaled by hv/HS)
    HS = 1.3
    def hv(x, y, z): return Vector((x * HS, -0.93 + (y + 0.93) * HS, 0.62 + (z - 0.62) * HS))
    HR = [(0.515, -1.06, 0.07, 0.085), (0.55, -1.045, 0.098, 0.112), (0.6, -1.03, 0.112, 0.128), (0.655, -1.02, 0.118, 0.135), (0.71, -1.01, 0.118, 0.138), (0.76, -1.0, 0.104, 0.125), (0.795, -0.995, 0.07, 0.085)]
    s.sweep([(hv(0, y, z), ra * HS, rb * HS, HD, 2.2) for z, y, ra, rb in HR], pale, n=16, caps=(0.01, 'round'))
    def face(z, x=0.0):                                                                                                # y of the face surface at height z, sideways offset x
        y, ra, rb = interp(HR, z); return y - rb * math.sqrt(max(0.0, 1 - (x / ra) ** 2))
    def hsph(size, p, m, seg=8): s.sph(tuple(v * HS for v in size), hv(*p), m, HD, seg=seg)
    def hsw(rings, m, n=6, caps=('round', 'round')): s.sweep([(hv(*r[0]), r[1] * HS, r[2] * HS, HD) for r in rings], m, n=n, caps=caps)
    for sx in (1, -1):
        hsph((0.08, 0.05, 0.072), (sx * 0.052, face(0.645, 0.052) + 0.022, 0.645), dark)                               # socket hollow
        hsw([((sx * 0.012, face(0.69) - 0.004, 0.686), 0.014, 0.016), ((sx * 0.06, face(0.7, 0.06) - 0.014, 0.702), 0.017, 0.019), ((sx * 0.105, face(0.67, 0.1), 0.672), 0.012, 0.014)], pale)   # brow ridge
        hsw([((sx * 0.105, face(0.6, 0.1), 0.612), 0.014, 0.014), ((sx * 0.075, face(0.59, 0.075) - 0.008, 0.59), 0.018, 0.016), ((sx * 0.03, face(0.58, 0.03) - 0.004, 0.583), 0.012, 0.012)], pale)  # cheekbone
        cx, cz = sx * 0.052, 0.645                                                                                     # a cluster of glowing beads in each socket
        for dx, dz, r in ((0, 0, 0.034), (0.03, 0.022, 0.022), (-0.028, 0.02, 0.02), (0.026, -0.022, 0.019), (-0.022, -0.024, 0.022), (0.0, 0.034, 0.015)):
            x = cx + sx * dx; hsph((r, r, r), (x, face(cz + dz, x) + 0.004 - r * 0.2, cz + dz), eye, seg=7)
        hsph((0.012, 0.02, 0.03), (sx * 0.014, face(0.575, 0.014) + 0.004, 0.578), dark, seg=6)                         # nostril slit
        for x, z, r in ((0.03, 0.728, 0.02), (0.085, 0.705, 0.016), (0.1, 0.56, 0.014)):                               # strays on forehead, temple, cheek
            hsph((r, r, r), (sx * x, face(z, x) + r * 0.1, z), eye, seg=6)
        hsph((0.03, 0.05, 0.06), (sx * 0.117, -1.0, 0.63), pale, seg=6)                                                # vestigial ear nub
    hsph((0.026, 0.026, 0.026), (0, face(0.752) + 0.004, 0.752), eye, seg=6)
    # upper jaw + the split lower jaw: two mandible halves swung apart
    hsph((0.15, 0.17, 0.08), (0, -1.07, 0.512), gum, seg=10)
    hsph((0.1, 0.14, 0.12), (0, -1.06, 0.47), dark)                                                                    # gullet
    jaw_teeth(s, hv(0, -1.045, 0.5), 0.066 * HS, 0.1 * HS, teeth, HD, count=13, length=0.05, r=0.011, down=True, arc=(-82, 82), seed=3)
    for sx in (1, -1):
        P = [hv(sx * 0.092, -1.0, 0.535), hv(sx * 0.135, -1.06, 0.455), hv(sx * 0.15, -1.14, 0.4), hv(sx * 0.12, -1.215, 0.365), hv(sx * 0.065, -1.26, 0.36)]
        s.sweep([(P[0], 0.042, 0.055, HD), (P[1], 0.04, 0.052, HD), (P[2], 0.034, 0.044, HD), (P[3], 0.026, 0.032, HD), (P[4], 0.016, 0.018, HD)], pale, n=8, caps=('round', None))
        s.spike(P[4] + Vector((sx * 0.012, 0.012, 0)), P[4] + Vector((-sx * 0.09, -0.04, 0.04)), 0.018, chit, HD, n=5)   # chitin fang at the tip
        for i in range(7):                                                                                             # teeth along the inner edge, raking inward and up
            t = i / 6 * 3; j = min(2, int(t)); p = P[j + 1].lerp(P[j + 2], t - j) if j < 2 else P[3].lerp(P[4], t - 2)
            s.spike(p + Vector((-sx * 0.012, 0, 0.012)), p + Vector((-sx * (0.065 + 0.02 * (i % 2)), -0.006, 0.05)), 0.012, teeth, HD, n=5)
    s.sweep([(hv(0, -1.04, 0.47), 0.04, 0.018, HD), (hv(0, -1.12, 0.43), 0.034, 0.015, HD), (hv(0, -1.2, 0.36), 0.024, 0.012, HD), (hv(0, -1.23, 0.3), 0.01, 0.006, HD)], gum, n=6, caps=(None, 'round'))   # long tongue hanging between them
    s.rough(0.007, 7.0, mats=[soft]); s.rough(0.004, 14.0, mats=[pale]); s.rough(0.003, 16.0, mats=[chit, plate])
    def paint(co, no, mn):
        if mn == 'pale':
            g = mottle(co, 8.0, 0.72, 1.0) * mottle(co, 22.0, 0.88, 1.0, 2); v = abs(noise.noise(co * 13.0 + Vector((5, 1, 2))))      # thin blue veins where the noise crosses zero
            vein = 1 - fade(v, 0.0, 0.05); mouth = 0.7 * fade(co.z, 0.54, 0.4) * fade(co.y, -0.95, -1.05)
            return (g * (1 - 0.3 * vein) * (1 - 0.25 * mouth), g * (1 - 0.22 * vein) * (1 - 0.6 * mouth), g * (1 - 0.1 * vein) * (1 - 0.6 * mouth))
        if mn == 'soft':
            g = mottle(co, 6.0, 0.7, 1.0); v = abs(noise.noise(co * 9.0 + Vector((2, 7, 1)))); vein = 1 - fade(v, 0.0, 0.045)
            low = 0.6 + 0.4 * fade(co.z, 0.2, 0.5)
            return (g * low * (1 - 0.25 * vein), g * low * (1 - 0.4 * vein), g * low * (1 - 0.3 * vein))
        if mn in ('chitin', 'plate'):
            g = mottle(co, 9.0, 0.7, 1.0) * mottle(co, 30.0, 0.85, 1.0, 4); tip = 0.75 + 0.25 * fade(co.z, 0.0, 0.3)
            return (g * tip, g * tip * 0.97, g * tip)
        if mn == 'teeth': return (1.0, 0.9, 0.75)
        return None
    K.paint = paint
    K.views = [('face', None, 1, 28, 6, 1.15, (0, -1.08, 0.56)), ('top', None, 1, 20, 62, 4.6, (0, 0.4, 0.5)), ('fore', None, 1, 62, 10, 2.2, (0.1, -0.9, 0.45))]
    return s
