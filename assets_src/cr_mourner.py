# THE MOURNER - gaunt woman kneeling in a rotted funeral dress that pools on the floor, wet black hair over a face with
# hollow sockets streaming glowing tears and a jaw unhinged down to her chest. Torn-open back: spine and shoulder blades.
import math
from mathutils import Vector, noise
from cr_lib import *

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

# The existing 'rise' and 'scream' clips slide the hips 0.55 m FORWARD (not up) and swing the thigh bones straight up into the
# torso, so anything skinned to thigh/shin tears through her back. Legs and lap therefore ride the hips. Flip this if the clips are ever fixed.
LEG_BONES = False
def lg(b): return b if LEG_BONES else 'hips'

def nz(a, b=0.0): return noise.noise(Vector((a * 1.37, b * 2.11, 0.37)))

# torso rows: z, centre y, half width, half depth
TZ = [(0.48, 0.02, 0.12, 0.095), (0.6, 0.02, 0.155, 0.105), (0.72, 0.01, 0.12, 0.085), (0.85, 0.0, 0.092, 0.068), (1.0, -0.02, 0.118, 0.085),
      (1.15, -0.05, 0.142, 0.1), (1.3, -0.09, 0.152, 0.1), (1.42, -0.125, 0.148, 0.085), (1.49, -0.15, 0.085, 0.06)]
def tor(z): return interp(TZ, z)
def wz(z):
    if z < 0.7: return 'hips'
    if z < 0.82: t = (z - 0.7) / 0.12; return {'hips': 1 - t + 0.001, 'spine': t + 0.001}
    if z < 1.08: return 'spine'
    if z < 1.24: t = (z - 1.08) / 0.16; return {'spine': 1 - t + 0.001, 'chest': t + 0.001}
    return 'chest'
def surf(z, th, o=0.0):
    """point on the torso at height z, angle th (0 = front, + = her left), pushed out by o"""
    cy, ra, rb = tor(z); return Vector(((ra + o) * math.sin(th), cy - (rb + o) * math.cos(th), z))
def back_y(z, x=0.0):
    cy, ra, rb = tor(z); return cy + rb * math.sqrt(max(0.0, 1 - (x / ra) ** 2))

def build(K):
    s = K.S(); J = K.J; M = K.M
    skin = M('skin', (0.8, 0.78, 0.77), rough=0.6); dress = M('dress', (0.13, 0.12, 0.135), rough=0.95); hair = M('hair', (0.075, 0.07, 0.075), rough=0.25)
    dark = M('dark', (0.02, 0.015, 0.02), rough=1.0); teeth = M('teeth', (0.85, 0.8, 0.66), rough=0.35); nail = M('nail', (0.16, 0.14, 0.15), rough=0.4)
    tear = M('tear_eye', (0.62, 0.85, 1.0), emit=(0.5, 0.8, 1.0), estr=4.0); gum = M('gum', (0.3, 0.08, 0.1), rough=0.4)
    HD = 'head'
    # ---- torso (skin): starved, wasp waist, hunched
    s.tube([((0, cy, z), ra, rb, wz(z)) for z, cy, ra, rb in TZ], skin, n=18, caps=(0.02, 0.02))
    # back ribs, vertebrae, shoulder blades - all visible through the torn-open back of the dress
    for i in range(7):
        z = 1.0 + i * 0.055
        for sx in (1, -1):
            s.sweep([(surf(z + 0.02 * math.cos(a), sx * (math.pi - a), 0.002), 0.011, 0.009, wz(z)) for a in [0.2 + k * 0.2 for k in range(7)]], skin, n=5)
    for i in range(15):
        z = 0.74 + i * 0.052; y = back_y(z); r = 0.03 - 0.006 * abs(i - 9) / 9
        s.sph((r, r * 1.5, r * 1.25), (0, y + 0.004, z), skin, wz(z), seg=7)
    for sx in (1, -1):
        s.sweep([((sx * 0.175, -0.07, 1.445), 0.02, 0.016, 'chest'), ((sx * 0.125, back_y(1.38, 0.125) + 0.022, 1.385), 0.04, 0.02, 'chest'),
                 ((sx * 0.085, back_y(1.28, 0.085) + 0.04, 1.28), 0.038, 0.022, 'chest'), ((sx * 0.062, back_y(1.19, 0.06) + 0.034, 1.19), 0.018, 0.014, 'chest')], skin, n=7, sq=1.4, caps=('round', 0.05))
        s.sweep([((sx * 0.012, -0.212, 1.435), 0.013, 0.013, 'chest'), ((sx * 0.1, -0.2, 1.455), 0.011, 0.011, 'chest'), ((sx * 0.2, -0.125, 1.47), 0.014, 0.014, 'chest')], skin, n=6)   # clavicle
    for i in range(4):                                                                                   # sternum + upper ribs above the neckline
        z = 1.43 - i * 0.04
        for sx in (1, -1): s.sweep([(surf(z, sx * 0.08, 0.001), 0.009, 0.008, 'chest'), (surf(z - 0.012, sx * 0.5, 0.002), 0.009, 0.008, 'chest'), (surf(z - 0.03, sx * 0.95, 0.001), 0.008, 0.007, 'chest')], skin, n=5)
    # ---- neck
    s.sweep([((0, -0.14, 1.45), 0.052, 0.048, 'chest'), ((0, -0.165, 1.53), 0.036, 0.036, {'neck': 0.7, 'chest': 0.3}), ((0, -0.19, 1.6), 0.034, 0.036, 'neck'), ((0, -0.2, 1.67), 0.04, 0.042, {'neck': 0.4, HD: 0.6})], skin, n=10, caps=(None, None))
    for sx in (1, -1): s.sweep([((sx * 0.02, -0.2, 1.44), 0.01, 0.01, 'chest'), ((sx * 0.035, -0.2, 1.54), 0.008, 0.009, 'neck'), ((sx * 0.055, -0.19, 1.66), 0.009, 0.009, HD)], skin, n=5)   # neck tendons
    # ---- skull.  rows: z, cy, half width, half depth
    HS = [(1.935, -0.2, 0.03, 0.036), (1.9, -0.2, 0.062, 0.074), (1.84, -0.203, 0.087, 0.106), (1.79, -0.208, 0.085, 0.103), (1.745, -0.213, 0.078, 0.093), (1.7, -0.215, 0.064, 0.078), (1.655, -0.21, 0.046, 0.058)]
    s.tube([((0, cy, z), ra, rb, HD) for z, cy, ra, rb in HS], skin, n=14, caps=(0.012, None))
    for sx in (1, -1):
        s.sph((0.054, 0.05, 0.058), (sx * 0.037, -0.289, 1.777), dark, HD, seg=10)                                  # socket
        s.sph((0.03, 0.014, 0.014), (sx * 0.037, -0.309, 1.757), tear, HD, seg=8)                                   # the pool of light on the lower lid
        s.sweep([((sx * 0.008, -0.316, 1.802), 0.014, 0.01, HD), ((sx * 0.04, -0.323, 1.812), 0.016, 0.011, HD), ((sx * 0.074, -0.292, 1.796), 0.012, 0.009, HD)], skin, n=6)      # brow
        s.sweep([((sx * 0.016, -0.312, 1.742), 0.01, 0.009, HD), ((sx * 0.05, -0.311, 1.74), 0.013, 0.011, HD), ((sx * 0.078, -0.262, 1.752), 0.011, 0.01, HD)], skin, n=6)        # cheekbone
        s.sph((0.011, 0.012, 0.016), (sx * 0.009, -0.312, 1.722), dark, HD, seg=6)                                  # nostril
        # tear tracks: socket -> cheek -> down beside the mouth -> dripping off the jaw
        s.sweep([((sx * 0.037, -0.314, 1.758), 0.008, 0.005, HD), ((sx * 0.043, -0.317, 1.728), 0.007, 0.005, HD), ((sx * 0.053, -0.306, 1.68), 0.008, 0.005, HD), ((sx * 0.06, -0.29, 1.62), 0.007, 0.005, HD),
                 ((sx * 0.058, -0.288, 1.56), 0.006, 0.005, HD), ((sx * 0.05, -0.296, 1.5), 0.006, 0.005, HD), ((sx * 0.049, -0.298, 1.465), 0.008, 0.008, HD)], tear, n=5, caps=('round', 0.03))
        s.sweep([((sx * 0.026, -0.316, 1.752), 0.005, 0.004, HD), ((sx * 0.022, -0.322, 1.71), 0.004, 0.004, HD), ((sx * 0.03, -0.318, 1.675), 0.004, 0.003, HD)], tear, n=4, caps=('round', 0.02))
    s.sweep([((0, -0.312, 1.79), 0.011, 0.01, HD), ((0, -0.326, 1.755), 0.01, 0.01, HD), ((0, -0.328, 1.728), 0.013, 0.008, HD)], skin, n=6)                                         # nose bridge
    # the mouth: unhinged, hanging open to the collarbones
    s.sph((0.094, 0.075, 0.225), (0, -0.268, 1.595), dark, HD, seg=12)
    s.sweep([((0, -0.27, 1.66), 0.02, 0.01, HD), ((0, -0.285, 1.58), 0.022, 0.012, HD), ((0, -0.3, 1.51), 0.016, 0.008, HD)], gum, n=6)                                              # tongue, lolling
    jaw_teeth(s, (0, -0.262, 1.702), 0.04, 0.052, teeth, HD, count=11, length=0.022, r=0.0055, down=True, arc=(-78, 78), seed=3)
    jaw = [(0.068, -0.232, 1.7), (0.065, -0.243, 1.62), (0.06, -0.256, 1.54), (0.048, -0.285, 1.495), (0.024, -0.31, 1.478)]
    jaw = jaw + [(0, -0.318, 1.474)] + [(-x, y, z) for x, y, z in reversed(jaw)]
    s.sweep([(p, 0.012, 0.015, HD) for p in jaw], skin, n=6, caps=(None, None))                                     # mandible, rami stretched long
    jaw_teeth(s, (0, -0.268, 1.487), 0.04, 0.045, teeth, HD, count=9, length=0.02, r=0.005, down=False, arc=(-70, 70), seed=6)
    for sx in (1, -1):                                                                                             # cheek skin stretched into strings
        for k, (x0, z0, x1, z1) in enumerate([(0.058, 1.7, 0.062, 1.56), (0.05, 1.7, 0.056, 1.6)]):
            s.sweep([((sx * x0, -0.285 + k * 0.012, z0), 0.005, 0.004, HD), ((sx * (x0 - 0.008), -0.292 + k * 0.012, (z0 + z1) / 2), 0.003, 0.003, HD), ((sx * x1, -0.275 + k * 0.012, z1), 0.005, 0.004, HD)], skin, n=4)
    # ---- arms: bone-thin, knobbed joints, long hands
    for sx, sf in ((1, '.L'), (-1, '.R')):
        up = 'upperarm' + sf; fo = 'forearm' + sf; ha = 'hand' + sf; a, b = J[up]; c = J[fo][1]; d = J[ha][1]
        s.sweep([(a + Vector((-sx * 0.1, 0, -0.02)), 0.04, 0.045, 'chest'), (a + Vector((-sx * 0.01, 0, 0.005)), 0.044, 0.044, {'chest': 0.5, up: 0.5}), (a.lerp(b, 0.2), 0.03, 0.033, up), (a.lerp(b, 0.55), 0.028, 0.031, up),
                 (a.lerp(b, 0.88), 0.024, 0.026, up), (b + Vector((0, 0.01, 0)), 0.034, 0.036, {up: 0.5, fo: 0.5}), (b.lerp(c, 0.18), 0.027, 0.03, fo), (b.lerp(c, 0.55), 0.021, 0.024, fo), (b.lerp(c, 0.9), 0.018, 0.02, fo),
                 (c, 0.026, 0.017, {fo: 0.5, ha: 0.5})], skin, n=8, caps=(None, None))
        s.sph((0.04, 0.045, 0.045), b + Vector((0, 0.03, 0.005)), skin, {up: 0.5, fo: 0.5}, seg=7)                   # elbow point
        s.sph((0.03, 0.026, 0.03), c + Vector((sx * 0.018, 0.004, 0.01)), skin, fo, seg=6)                           # wrist knob
        hand(s, c, d - c, 0.105, skin, ha, nail=nail, claw=0.28, spread=20, curl=(0, 0.5, 0.8), palm_up=(0, sx, 0))
    # the tears keep running: down the throat, over the collarbones, into the dress (seen from the front when the head is thrown back)
    for sx in (1, -1):
        s.sweep([((sx * 0.03, -0.228, 1.6), 0.005, 0.004, 'neck'), ((sx * 0.026, -0.207, 1.54), 0.006, 0.004, 'neck'), ((sx * 0.032, -0.2, 1.47), 0.005, 0.004, 'chest'), ((sx * 0.04, -0.221, 1.425), 0.007, 0.005, 'chest'),
                 (surf(1.37, sx * 0.3, 0.004), 0.006, 0.004, 'chest'), (surf(1.3, sx * 0.34, 0.016), 0.005, 0.004, 'chest'), (surf(1.2 + sx * 0.03, sx * 0.3, 0.016), 0.006, 0.005, 'chest')], tear, n=4, caps=('round', 0.035))
    s.sweep([(surf(1.4, 0.0, 0.004), 0.004, 0.003, 'chest'), (surf(1.33, 0.03, 0.016), 0.005, 0.004, 'chest'), (surf(1.24, 0.0, 0.016), 0.004, 0.003, 'chest')], tear, n=4, caps=('round', 0.03))
    # torn sleeve caps
    for sx, sf in ((1, '.L'), (-1, '.R')):
        up = 'upperarm' + sf; a, b = J[up]; e = 0.42 if sx > 0 else 0.26
        s.sweep([(a + Vector((-sx * 0.035, 0, 0.022)), 0.036, 0.04, 'chest'), (a.lerp(b, 0.06) + Vector((sx * 0.004, 0, 0.006)), 0.05, 0.05, {'chest': 0.4, up: 0.6}), (a.lerp(b, e * 0.55), 0.04, 0.042, up), (a.lerp(b, e), 0.043, 0.046, up)], dress, n=9, caps=(None, None))
        for k in range(5):
            an = k * 1.26 + sx; o = Vector((math.cos(an) * 0.038, math.sin(an) * 0.04, 0)); q = a.lerp(b, e)
            s.sweep([(q + o + Vector((0, 0, 0.02)), 0.02, 0.004, up), (q + o * 0.95 + (b - a) * (0.1 + 0.07 * nz(k, sx)), 0.012, 0.003, up)], dress, n=4, caps=(None, 0.04))
    # ---- legs (under the dress; seen when she stands)
    for sx, sf in ((1, '.L'), (-1, '.R')):
        th = 'thigh' + sf; sh = 'shin' + sf; P = [J[th][0], J[th][1], J[sh][1]]
        if LEG_BONES: s.limb([th, sh], [0.065, (0.045, 0.05), 0.03], skin, n=8, bulge=[1.05, 1.1], caps=(None, 'round'), extra={'hips': 0.6, th: 0.4})
        else: s.sweep([(P[0], 0.065, 0.065, 'hips'), (P[0].lerp(P[1], 0.5), 0.058, 0.06, 'hips'), (P[1], 0.045, 0.05, 'hips'), (P[1].lerp(P[2], 0.5), 0.04, 0.042, 'hips'), (P[2], 0.03, 0.03, 'hips')], skin, n=8, caps=(None, 'round'))
        sh = lg(sh); f = P[2]; s.sweep([(f + Vector((0, -0.03, 0.01)), 0.032, 0.03, sh), (f + Vector((0, 0.1, -0.01)), 0.036, 0.022, sh), (f + Vector((0, 0.21, -0.03)), 0.03, 0.012, sh)], skin, n=7)
    # ---- dress bodice: an open sheet over the torso, torn away in a V down the back
    R = 9; C = 30; rows = []
    for r in range(R + 1):
        row = []
        for c in range(C + 1):
            u = c / C * 2 - 1; t = r / R
            ztop = 1.335 + 0.105 * abs(u) ** 1.5; z = lerp(0.8, ztop, t)
            gap = interp([(0.8, 3), (0.95, 20), (1.1, 42), (1.25, 62), (1.45, 74)], z)[0] + 7 * nz(r * 2.3, 5)
            th = math.radians(u * (180 - gap)); edge = abs(u) > 0.99
            row.append((surf(z, th, 0.013 + (0.012 if edge else 0) + 0.004 * nz(r, c)), wz(z)))
        rows.append(row)
    loft(s, rows, dress, closed=False)
    for sx in (1, -1):                                                                                             # straps, one snapped and hanging
        if sx > 0: s.sweep([((sx * 0.105, -0.215, 1.37), 0.02, 0.005, 'chest'), ((sx * 0.125, -0.185, 1.475), 0.018, 0.005, 'chest'), ((sx * 0.13, -0.09, 1.49), 0.018, 0.005, 'chest'), ((sx * 0.135, -0.03, 1.4), 0.016, 0.005, 'chest')], dress, n=5)
        else: s.sweep([((sx * 0.105, -0.215, 1.37), 0.02, 0.005, 'chest'), ((sx * 0.13, -0.24, 1.29), 0.016, 0.005, 'chest'), ((sx * 0.125, -0.235, 1.19), 0.01, 0.004, 'chest')], dress, n=5, caps=('round', 0.05))
    # ---- skirt: over the lap, down over the knees, pooled on the floor.  rows: z, half width, front reach, back reach
    SKT = [(0.86, 0.1, 0.078, 0.078), (0.75, 0.135, 0.105, 0.105), (0.67, 0.19, 0.2, 0.14), (0.625, 0.225, 0.42, 0.165), (0.585, 0.25, 0.6, 0.2), (0.47, 0.275, 0.66, 0.27),
           (0.25, 0.31, 0.7, 0.37), (0.06, 0.36, 0.75, 0.45), (0.022, 0.47, 0.86, 0.56), (0.012, 0.56, 0.96, 0.66)]
    N = 44; rings = []
    for k, (z, rx, yf, yb) in enumerate(SKT):
        ring = []
        for j in range(N):
            th = 2 * math.pi * j / N; sn, cs = math.sin(th), math.cos(th)
            fold = 1 + (0.012 * k) * math.sin(th * 11 + k * 0.7) + (0.25 * nz(j * 0.9, 3) if k == len(SKT) - 1 else 0)
            x = math.copysign(abs(sn) ** 0.8, sn) * rx * fold; y = -math.copysign(abs(cs) ** 0.8, cs) * (yf if cs > 0 else yb) * fold; zz = z
            if k in (3, 4): zz -= 0.05 * math.exp(-(x / 0.065) ** 2) * fade(-y, 0.12, 0.3)                           # the lap sags between the knees
            if k == 5 and cs > 0: zz -= 0.06 * math.exp(-(x / 0.07) ** 2)
            stay = fade(y, -0.05, 0.38)                                                                          # the back of the pool stays put: a train when she lunges
            if k == 0: wd = {'hips': 0.5, 'spine': 0.5}
            elif k <= 5: wd = 'hips'
            elif k == 6: wd = {'root': 0.5 * stay, 'hips': 1 - 0.5 * stay}
            else: wd = {'root': stay, 'hips': 1.001 - stay}
            ring.append(((x, y, zz), wd))
        rings.append(ring)
    loft(s, rings, dress)
    for j in range(9):                                                                                             # torn strips hanging from the waist over the skirt
        th = math.radians(-150 + j * 37 + 12 * nz(j, 7)); ln = 0.17 + 0.1 * nz(j, 1.5); sn, cs = math.sin(th), math.cos(th)
        def sp(z, o):
            rx, yf, yb = interp(SKT, z); return Vector((math.copysign(abs(sn) ** 0.8, sn) * (rx + o), -math.copysign(abs(cs) ** 0.8, cs) * ((yf if cs > 0 else yb) + o), z))
        s.sweep([(sp(0.85, 0.012), 0.03, 0.005, {'hips': 0.5, 'spine': 0.5}), (sp(0.85 - ln * 0.5, 0.02), 0.026, 0.005, 'hips'), (sp(0.85 - ln, 0.014), 0.015, 0.004, 'hips')], dress, n=5, caps=(None, 0.05))
    for j in range(14):                                                                                            # rotted tatters trailing off the hem
        th = 2 * math.pi * (j + 0.3 * nz(j, 9)) / 14; sn, cs = math.sin(th), math.cos(th); rr = 0.52 + 0.06 * nz(j, 2)
        x = sn * rr; y = -cs * (0.9 if cs > 0 else 0.62); ln = 0.14 + 0.08 * nz(j, 4)
        tw = 'root' if y > 0.2 else 'hips'
        s.sweep([((x * 0.9, y * 0.9, 0.016), 0.045, 0.004, tw), ((x * (1 + ln * 0.6), y * (1 + ln * 0.6), 0.012), 0.03, 0.004, tw)], dress, n=5, caps=(None, ln * 0.5), up=(0, 0, 1))
    # ---- hair: a wet cap on the skull and heavy strands, over the face and down the back
    s.sph((0.192, 0.232, 0.225), (0, -0.182, 1.848), hair, HD, seg=14)
    def hw(z):                                                                                                     # scalp follows the head, the hanging length follows the chest
        t = fade(z, 1.56, 1.72); return {HD: t + 0.001, 'chest': 1.001 - t}
    def head_y(x, o=0.135): return -0.205 - o * math.sqrt(max(0.04, 1 - (x / 0.122) ** 2))
    def face_y(x, z):
        cy, ra, rb = interp(HS, max(1.66, z)); return cy - rb * math.sqrt(max(0.05, 1 - (x / ra) ** 2))
    def capp(x, y, z):                                                                                             # pull a point onto the hair cap
        f = math.sqrt(max(0.05, 1 - ((z - 1.848) / 0.1125) ** 2)); r = math.sqrt((x / 0.096) ** 2 + ((y + 0.182) / 0.116) ** 2) or 1; k = f / r * 1.05
        return (x * k, -0.182 + (y + 0.182) * k, z)
    def strand(path, wid, wf=hw):
        path = [capp(*p) if 1.84 < p[2] < 1.93 else p for p in path]
        k = len(path) - 1
        s.sweep([(p, wid * (1 - 0.55 * (i / k) ** 2), wid * 0.4 * (1 - 0.4 * (i / k) ** 2), wf(p[2])) for i, p in enumerate(path)], hair, n=5, caps=(None, 0.07))
    def zsteps(z0, zend, st=0.1):
        zs = [z0]
        while zs[-1] - st * 1.4 > zend: zs.append(zs[-1] - st)
        return zs + [zend]
    # plastered across the face, wet (ride the head, so the face stays streaked with them in every pose)
    for i, (xa, xb, xc, ze, wd_) in enumerate([(0.03, 0.006, -0.012, 1.55, 0.011), (-0.058, -0.066, -0.07, 1.47, 0.013), (0.06, 0.068, 0.074, 1.4, 0.014), (-0.022, -0.016, -0.03, 1.6, 0.008), (0.045, 0.07, 0.08, 1.52, 0.008)]):
        path = [(xa * 0.6, -0.235, 1.94)]
        for z in zsteps(1.9, ze, 0.055):
            x = interp([(ze, xc), (1.74, xb), (1.9, xa)], z)[0]; path.append((x, face_y(x, z) - 0.007 - (0.012 if z > 1.85 else 0) - 0.02 * fade(z, 1.66, 1.5), z))
        strand(path, wd_, lambda z: HD)
    # heavier ropes of it hanging just clear of the face, forehead to jaw: one eye covered, the mouth left open between them
    for i, (x0, x1, ze, wd_) in enumerate([(-0.04, -0.05, 1.5, 0.019), (0.02, 0.012, 1.66, 0.015), (0.082, 0.086, 1.46, 0.02), (-0.084, -0.09, 1.52, 0.018), (0.052, 0.07, 1.56, 0.013), (-0.012, -0.02, 1.7, 0.012)]):
        path = [(x0 * 0.6, -0.235, 1.945)]
        for z in zsteps(1.9, ze, 0.07):
            x = lerp(x1, x0, fade(z, ze, 1.9)) + 0.006 * math.sin(z * 11 + i * 2); path.append((x, face_y(x, z) - 0.024 - (0.01 if z > 1.85 else 0) - 0.03 * fade(z, 1.68, 1.5), z))
        strand(path, wd_, lambda z: HD)
    # side curtains: hang free in front of the shoulders
    for i, (x0, dy, ze, wd_) in enumerate([(0.094, -0.02, 1.16, 0.019), (-0.095, -0.015, 1.05, 0.02), (0.108, 0.0, 0.98, 0.02), (-0.109, 0.0, 1.2, 0.019), (0.12, 0.02, 1.26, 0.018), (-0.121, 0.025, 1.1, 0.018),
                                           (0.127, 0.06, 1.38, 0.017), (-0.128, 0.065, 1.3, 0.017), (0.1, 0.03, 1.42, 0.012), (-0.102, 0.035, 1.34, 0.012),
                                           (0.088, -0.04, 1.3, 0.009), (-0.09, -0.04, 1.22, 0.009), (0.115, -0.015, 1.08, 0.009), (-0.113, -0.02, 0.96, 0.009), (0.13, 0.1, 1.2, 0.012), (-0.13, 0.1, 1.24, 0.012)]):
        yb = head_y(x0) + dy; path = [(x0 * 0.6, -0.2, 1.945)]
        for z in zsteps(1.9, ze):
            path.append((x0 + 0.01 * math.sin(z * 9 + i * 1.7) + (0.012 * (1 if x0 > 0 else -1) if z < 1.6 else 0), yb + (0.035 if z > 1.85 else 0) - 0.008 * math.sin(z * 6 + i), z))
        strand(path, wd_)
    # down the back, parted over the spine so the vertebrae and shoulder blades stay in view
    for i, (x0, ze, wd_) in enumerate([(0.0, 1.36, 0.016), (0.035, 1.2, 0.015), (-0.04, 1.28, 0.016), (0.07, 1.14, 0.02), (-0.072, 1.0, 0.019), (0.1, 1.24, 0.02), (-0.1, 1.18, 0.02), (0.12, 1.36, 0.017), (-0.12, 1.4, 0.017)]):
        path = [(x0 * 0.55, -0.15, 1.95)]
        for z in zsteps(1.9, ze):
            x = x0 + 0.012 * math.sin(z * 8 + i * 2.3)
            yh = -0.182 + 0.128 * math.sqrt(max(0.04, 1 - (x0 / 0.125) ** 2)) * (0.72 if z > 1.85 else 1)
            yt = back_y(max(0.86, min(z, 1.48)), max(-0.08, min(0.08, x))) + 0.026
            path.append((x, yh if z > 1.66 else lerp(yt, yh, fade(z, 1.46, 1.66)) + (0.02 if 1.5 < z < 1.62 else 0), z))
        strand(path, wd_)
    s.rough(0.004, 11.0, mats=[skin]); s.rough(0.008, 6.0, mats=[dress])
    def paint(co, no, mn):
        if mn == 'skin':
            g = mottle(co, 6.0, 0.72, 1.0) * mottle(co, 21.0, 0.9, 1.0, 3)
            eye = min((Vector((sx * 0.037, -0.29, 1.777)) - co).length for sx in (1, -1)); g *= 0.5 + 0.5 * fade(eye, 0.03, 0.06)      # bruised sockets
            g *= 0.6 + 0.4 * fade((Vector((0, -0.27, 1.6)) - Vector((co.x * 1.6, co.y, co.z))).length, 0.09, 0.16)                         # dark around the mouth
            ext = 0.7 + 0.3 * fade(co.z, 0.5, 0.85) if co.y < -0.3 and co.z < 0.9 else 1.0                                                 # grimy fingers
            return (g * ext * 0.95, g * ext * 0.97, g * ext)
        if mn == 'dress': g = mottle(co, 4.0, 0.55, 1.0) * mottle(co, 15.0, 0.8, 1.0, 5) * (0.6 + 0.4 * fade(co.z, 0.0, 0.35)); return (g, g * 0.97, g)
        if mn == 'hair': g = 0.6 + 0.4 * abs(math.sin(co.x * 170 + co.y * 60)); return (g, g, g)
        if mn == 'teeth': return (0.95, 0.85, 0.65)
        return None
    K.paint = paint
    K.views = [('face', None, 1, 18, 2, 0.85, (0, -0.8, 1.66)), ('backtear', None, 1, 165, 18, 1.5, (0, -0.55, 1.2)),
               ('idle front', 'idle', 18, 0, 4, 2.6, (0, -0.2, 1.0)), ('idle face', 'idle', 18, 10, -8, 1.0, (0, -0.42, 1.6)), ('scream front', 'scream', 20, 0, 0, 2.6, (0, -0.6, 1.3)), ('scream face', 'scream', 20, 8, 2, 1.1, (0, -0.55, 1.7))]   # static cells show the end-of-rise pose (hips 0.55 m forward)
    return s
