# THE COLLECTOR - hunched, scrawny goblin thing on thin bent legs. Lamp eyes, long hooked nose, ears like blades, a mouth of
# small sharp teeth. Two long grabbing arms, two small ones at the belly clutching a coin. On its back a patched burlap sack
# bigger than it is, roped shut, brass sticking out of the top: a candlestick, a goblet, a chain, coins.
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

def lathe(s, p0, d, prof, m, wd, n=10, caps=(0.002, 0.002)):
    """turned metalwork: profile rows (distance along the axis, radius)"""
    p0 = Vector(p0); d = Vector(d).normalized(); s.sweep([(p0 + d * t, r, r, wd) for t, r in prof], m, n=n, caps=caps)

def link(s, c, u, v, R, r, m, wd):
    """one chain link: an oval ring in the plane (u, v)"""
    s.sweep([(c + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a)) * 0.62) * R, r, r, wd) for a in range(0, 361, 60)], m, n=4, caps=(None, None))

def wrap(s, p, q, r0, r1, turns, m, wd, k0=0.0):
    """a strip of rag wound round a limb from p to q"""
    d = (q - p).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); n = int(turns * 6) + 1
    s.sweep([(p.lerp(q, i / (n - 1)) + (u * math.cos(i * math.pi / 3 + k0) + v * math.sin(i * math.pi / 3 + k0)) * lerp(r0, r1, i / (n - 1)), 0.006, 0.015, wd) for i in range(n)], m, n=6, sq=3.0, up=d, caps=(None, None))

# ---- torso: the spine runs up and forward.  SV 0 = waist, 1 = base of the neck
TT = Vector((0, -0.547, 0.837)); TF = Vector((0, -0.837, -0.547)); TR = [(0.0, 0.082, 0.072), (0.3, 0.105, 0.095), (0.6, 0.128, 0.112), (0.82, 0.13, 0.1), (1.0, 0.09, 0.075)]
def tsurf(sv, a, o=0.0):
    """point on the ribcage: sv along the spine, angle a in degrees (0 = breastbone, 90 = its left, 180 = backbone), pushed out by o"""
    ra, rb = interp(TR, sv); r = math.radians(a); return Vector((0, -0.03 - 0.18 * sv, 0.78 + 0.27 * sv)) + Vector((1, 0, 0)) * (ra + o) * math.sin(r) + TF * (rb + o) * math.cos(r)

# ---- sack rows: z, centre y, half width, half depth
SKR = [(0.68, 0.2, 0.02, 0.02), (0.72, 0.2, 0.13, 0.12), (0.78, 0.2, 0.2, 0.18), (0.88, 0.2, 0.265, 0.235), (1.0, 0.21, 0.3, 0.265), (1.12, 0.22, 0.31, 0.275), (1.24, 0.23, 0.29, 0.26), (1.36, 0.24, 0.23, 0.21),
       (1.44, 0.245, 0.15, 0.14), (1.485, 0.25, 0.095, 0.09), (1.515, 0.25, 0.085, 0.08), (1.545, 0.25, 0.11, 0.1), (1.58, 0.25, 0.14, 0.13)]
LUMPS = [(20, 1.0, 0.05, 0.1), (110, 0.9, 0.045, 0.09), (-70, 1.15, 0.05, 0.1), (170, 1.2, 0.04, 0.08), (-140, 0.95, 0.05, 0.11), (60, 1.28, 0.035, 0.08), (-20, 0.82, 0.03, 0.07), (-110, 1.32, 0.03, 0.07)]
def ssurf(z, a, o=0.0):
    """point on the sack: height z, angle a in degrees (0 = straight back, 90 = its left, 180 = against the spine), pushed out by o"""
    cy, ra, rb = interp(SKR, z); r = math.radians(a); f = 1 + 0.12 * math.sin(r * 10) * fade(z, 1.3, 1.46) * fade(z, 1.56, 1.5)
    for la, lz, amp, wd in LUMPS:
        da = (a - la + 180) % 360 - 180; f += amp / 0.28 * math.exp(-((math.radians(da) * 0.3) ** 2 + (z - lz) ** 2) / wd ** 2)
    return Vector(((ra * f + o) * math.sin(r), cy + (rb * f + o) * math.cos(r), z))

def build(K):
    s = K.S(); J = K.J; M = K.M
    skin = M('skin', (0.62, 0.65, 0.53), rough=0.6); rag = M('rag', (0.27, 0.19, 0.14), rough=0.95); sack = M('sack', (0.6, 0.5, 0.33), rough=0.95); patch = M('patch', (0.46, 0.38, 0.29), rough=0.95)
    shiny = M('shiny', (0.98, 0.8, 0.32), rough=0.22, metal=1.0); eye = M('eye', (0.98, 0.96, 0.78), emit=(1.0, 0.93, 0.62), estr=3.0); pupil = M('pupil_eye', (0.015, 0.015, 0.015), rough=0.15)
    teeth = M('teeth', (0.88, 0.84, 0.68), rough=0.3); dark = M('dark', (0.03, 0.02, 0.02), rough=1.0); rope = M('rope', (0.5, 0.42, 0.27), rough=0.9); thread = M('thread', (0.1, 0.07, 0.05), rough=0.8)
    nail = M('claw', (0.12, 0.1, 0.08), rough=0.35); raw = M('raw', (0.6, 0.33, 0.3), rough=0.5); wax = M('wax', (0.85, 0.82, 0.7), rough=0.5)
    SP = 'spine'; HD = 'head'; SK = 'sack'
    # ---- torso
    s.sweep([((0, 0.04, 0.55), 0.085, 0.075, 'hips'), ((0, 0.03, 0.62), 0.105, 0.09, 'hips'), ((0, 0.0, 0.7), 0.1, 0.085, 'hips'), ((0, -0.03, 0.78), 0.082, 0.072, {'hips': 0.4, SP: 0.6}), ((0, -0.084, 0.861), 0.105, 0.095, SP),
             ((0, -0.138, 0.942), 0.128, 0.112, SP), ((0, -0.177, 1.0), 0.13, 0.1, SP), ((0, -0.21, 1.05), 0.09, 0.075, SP)], skin, n=14, caps=('round', 'round'))
    for i in range(6):                                                                                            # ribs, every one of them countable
        s0 = 0.36 + i * 0.105
        for sx in (1, -1):
            s.sweep([(tsurf(s0 - 0.1 * (1 - k / 7) ** 1.5, sx * (22 + 19 * k), 0.003), 0.011 - 0.0005 * k, 0.01, SP) for k in range(8)], skin, n=5)
    s.sweep([(tsurf(sv, 0, 0.004), 0.016, 0.01, SP) for sv in (0.3, 0.5, 0.7, 0.92)], skin, n=5)                    # breastbone
    for i in range(7): sv = -0.05 + i * 0.17; s.sph((0.032, 0.03, 0.03), tsurf(max(0, sv), 180, 0.0) + (Vector((0, 0.03, -0.06)) if sv < 0 else Vector()), skin, SP if sv > 0.1 else 'hips', seg=6)   # backbone
    for sx in (1, -1):
        s.sweep([(tsurf(0.95, sx * 8, 0.004), 0.012, 0.012, SP), (tsurf(0.97, sx * 50, 0.008), 0.011, 0.011, SP), (Vector((sx * 0.19, -0.15, 1.02)), 0.014, 0.014, SP)], skin, n=5)                  # collarbone
        s.sweep([((sx * 0.06, -0.03, 0.66), 0.02, 0.02, 'hips'), ((sx * 0.105, -0.02, 0.69), 0.024, 0.02, 'hips'), ((sx * 0.1, 0.05, 0.7), 0.016, 0.014, 'hips')], skin, n=5)                    # hip bone
    # ---- neck and head: a skull too big for the body, pushed out in front
    s.sweep([((0, -0.18, 1.02), 0.055, 0.05, SP), ((0, -0.22, 1.06), 0.045, 0.045, {SP: 0.5, HD: 0.5}), ((0, -0.25, 1.085), 0.05, 0.05, HD)], skin, n=8, caps=(None, None))
    s.sweep([((0, -0.2, 1.08), 0.07, 0.07, HD), ((0, -0.26, 1.1), 0.105, 0.1, HD), ((0, -0.33, 1.115), 0.12, 0.108, HD), ((0, -0.4, 1.11), 0.118, 0.102, HD), ((0, -0.46, 1.095), 0.105, 0.088, HD),
             ((0, -0.51, 1.075), 0.082, 0.062, HD), ((0, -0.55, 1.06), 0.058, 0.042, HD)], skin, n=14, caps=('round', 'round'))
    for sx in (1, -1):
        ec = Vector((sx * 0.074, -0.468, 1.13)); look = Vector((sx * 0.1, -0.99, -0.06)).normalized()
        s.sph((0.135, 0.12, 0.13), ec + Vector((0, 0.022, -0.004)), dark, HD, seg=10)                               # socket
        s.sph((0.124, 0.124, 0.124), ec, eye, HD, seg=14)                                                          # lamp eye
        s.sph((0.024, 0.012, 0.024), ec + look * 0.059, pupil, HD, seg=8, rot=(4, 0, -sx * 6))                       # pinprick pupil
        s.sweep([(ec + Vector((-sx * 0.062, -0.02, 0.03)), 0.011, 0.01, HD), (ec + Vector((-sx * 0.025, -0.022, 0.066)), 0.013, 0.011, HD), (ec + Vector((sx * 0.03, -0.012, 0.068)), 0.013, 0.011, HD),
                 (ec + Vector((sx * 0.066, 0.01, 0.034)), 0.011, 0.01, HD)], skin, n=6)                             # lid dragged back off it: it does not blink
        s.sweep([(ec + Vector((-sx * 0.05, -0.036, -0.04)), 0.01, 0.009, HD), (ec + Vector((0, -0.044, -0.06)), 0.012, 0.01, HD), (ec + Vector((sx * 0.056, -0.012, -0.04)), 0.01, 0.009, HD)], skin, n=5)   # bag under it
        # ear: a long torn blade
        ear = [((sx * 0.1, -0.33, 1.12), 0.02, 0.034), ((sx * 0.17, -0.3, 1.165), 0.013, 0.062), ((sx * 0.25, -0.25, 1.215), 0.009, 0.052), ((sx * 0.32, -0.19, 1.25), 0.006, 0.03), ((sx * 0.37, -0.14, 1.265), 0.004, 0.012)]
        s.sweep([(p, a, b, HD) for p, a, b in ear], skin, n=8, sq=1.5, caps=(None, 0.04))
        s.sweep([(Vector(p) + Vector((0, -0.012, 0)), a * 0.6, b * 0.6, HD) for p, a, b in ear[:4]], raw, n=6, sq=1.5, caps=(None, 0.03))
        s.sph((0.014, 0.016, 0.02), (sx * 0.013, -0.672, 1.012), dark, HD, seg=6)                                   # nostril
        s.sweep([((sx * 0.09, -0.36, 1.03), 0.012, 0.014, HD), ((sx * 0.092, -0.44, 1.012), 0.012, 0.012, HD), ((sx * 0.066, -0.52, 1.012), 0.01, 0.01, HD)], skin, n=5)   # upper lip, curled back
    s.sweep([((0, -0.49, 1.115), 0.03, 0.03, HD), ((0, -0.56, 1.1), 0.03, 0.034, HD), ((0, -0.63, 1.07), 0.027, 0.032, HD), ((0, -0.68, 1.025), 0.024, 0.026, HD), ((0, -0.7, 0.98), 0.014, 0.014, HD)], skin, n=8)   # the nose, long and hooked
    s.sph((0.022, 0.022, 0.02), (0.018, -0.6, 1.108), skin, HD, seg=6); s.sph((0.016, 0.016, 0.014), (-0.02, -0.65, 1.07), skin, HD, seg=6)                                                # warts
    s.sweep([((0, -0.33, 0.995), 0.095, 0.03, HD), ((0, -0.42, 0.972), 0.098, 0.03, HD), ((0, -0.5, 0.953), 0.08, 0.028, HD), ((0, -0.555, 0.948), 0.05, 0.022, HD)], skin, n=10, sq=2.4)       # lower jaw, hanging open
    s.sph((0.16, 0.24, 0.045), (0, -0.44, 0.995), dark, HD, seg=10)
    s.sweep([((0, -0.4, 0.985), 0.03, 0.01, HD), ((0, -0.48, 0.98), 0.026, 0.01, HD), ((0, -0.54, 0.985), 0.014, 0.006, HD)], raw, n=6)                                                    # tongue
    jaw_teeth(s, (0, -0.4, 1.012), 0.09, 0.15, teeth, HD, count=17, length=0.022, r=0.0052, down=True, arc=(-82, 82), jitter=0.4, seed=3)
    jaw_teeth(s, (0, -0.41, 0.976), 0.082, 0.138, teeth, HD, count=15, length=0.02, r=0.005, down=False, arc=(-75, 75), jitter=0.4, seed=8)
    for k in range(9):                                                                                            # a few greasy hairs left
        a = -1.2 + k * 0.3; p = Vector((0.09 * math.sin(a), -0.31 + 0.03 * nz(k, 1), 1.215 - 0.03 * abs(math.sin(a))))
        s.spike(p, p + Vector((0.05 * math.sin(a) + 0.02 * nz(k, 2), 0.06 + 0.03 * nz(k, 3), 0.03 - 0.05 * abs(math.sin(a)))), 0.004, thread, HD, n=4, bend=(0, 0.01, 0.02))
    for k in range(5): s.spike((0.03 * (k - 2), -0.535 + 0.01 * abs(k - 2), 0.935), (0.035 * (k - 2), -0.55, 0.88 - 0.015 * nz(k, 5)), 0.0035, thread, HD, n=4)                           # chin whiskers
    # ---- long arms
    for sx, sf in ((1, '.L'), (-1, '.R')):
        ar = 'arm' + sf; ha = 'hand' + sf; a, b = J[ar]; c = J[ha][1]; e = a.lerp(b, 0.5) + Vector((sx * 0.04, 0.075, -0.01))
        s.sweep([(a + Vector((-sx * 0.1, 0.0, -0.01)), 0.05, 0.05, SP), (a, 0.05, 0.048, {SP: 0.4, ar: 0.6}), (a.lerp(e, 0.4), 0.033, 0.038, ar), (a.lerp(e, 0.8), 0.027, 0.03, ar), (e, 0.036, 0.038, ar),
                 (e.lerp(b, 0.3), 0.03, 0.033, ar), (e.lerp(b, 0.7), 0.022, 0.024, ar), (b, 0.027, 0.021, {ar: 0.5, ha: 0.5})], skin, n=8, caps=(None, None))
        s.sph((0.045, 0.05, 0.05), e + Vector((sx * 0.01, 0.025, 0.0)), skin, ar, seg=7)                             # elbow
        wrap(s, e.lerp(b, 0.28), e.lerp(b, 0.84), 0.035, 0.027, 3.6, rag, ar, sx)                                    # rag wound round the forearm
        s.sweep([(e.lerp(b, 0.75) + Vector((0, 0.03, 0)), 0.014, 0.004, ar), (e.lerp(b, 0.8) + Vector((sx * 0.01, 0.05, -0.06)), 0.012, 0.004, ar)], rag, n=4, caps=(None, 0.05))                 # loose end
        long_hand(s, b, c, sx, skin, nail, ha)
    # ---- small arms, tucked in at the belly
    for sx, sf in ((1, '.L'), (-1, '.R')):
        ar = 'arm2' + sf; a, b = J[ar]; e = a.lerp(b, 0.45) + Vector((sx * 0.03, 0.05, 0)); w = a.lerp(b, 0.8); d = (b - a).normalized()
        s.sweep([(Vector((sx * 0.07, -0.05, 0.87)), 0.03, 0.03, SP), (a, 0.032, 0.03, {SP: 0.4, ar: 0.6}), (a.lerp(e, 0.5), 0.022, 0.024, ar), (e, 0.026, 0.027, ar), (e.lerp(w, 0.5), 0.018, 0.02, ar), (w, 0.018, 0.014, ar)], skin, n=7, caps=(None, None))
        tips = hand(s, w, d + Vector((-sx * 0.5, -0.4, 0)), 0.05, skin, ar, nail=nail, claw=0.35, fingers=3, spread=24, curl=(-sx * 0.5, -0.3, -0.3), palm_up=(0, 0, 1))
        if sx > 0: s.cyl((0.05, 0.05, 0.007), tips[1] + Vector((-0.012, 0.0, 0.012)), shiny, ar, seg=10, rot=(70, 20, 0))   # the coin it will not put down
    # ---- legs: thin, bent, knob-kneed; long splayed toes
    for sx, sf in ((1, '.L'), (-1, '.R')):
        th = 'thigh' + sf; sh = 'shin' + sf; a, b = J[th]; c = J[sh][1]
        s.sweep([(a + Vector((-sx * 0.03, 0.01, 0.04)), 0.058, 0.064, 'hips'), (a.lerp(b, 0.3), 0.045, 0.054, th), (a.lerp(b, 0.75), 0.031, 0.036, th), (b + Vector((0, -0.012, 0)), 0.04, 0.042, {th: 0.5, sh: 0.5}),
                 (b.lerp(c, 0.25) + Vector((0, 0.012, 0)), 0.03, 0.038, sh), (b.lerp(c, 0.7), 0.019, 0.022, sh), (c + Vector((0, 0, 0.04)), 0.024, 0.027, sh)], skin, n=8, caps=(None, 'round'))
        s.sph((0.05, 0.05, 0.055), b + Vector((0, -0.03, 0.0)), skin, {th: 0.5, sh: 0.5}, seg=7)                     # kneecap
        s.spike(c + Vector((0, 0.01, 0.045)), c + Vector((0, 0.06, 0.02)), 0.018, skin, sh, n=5)                    # heel
        wrap(s, b.lerp(c, 0.36), b.lerp(c, 0.82), 0.032, 0.025, 3.4, rag, sh, sx)                                    # rag round the shin
        for k in range(3):
            f = k - 1; t0 = c + Vector((f * 0.012, -0.02, 0.028)); t1 = c + Vector((sx * 0.01 + f * 0.05, -0.12, 0.022)); t2 = c + Vector((sx * 0.015 + f * 0.075, -0.2 + abs(f) * 0.03, 0.012))
            s.sweep([(t0, 0.016, 0.016, sh), (t1, 0.015, 0.014, sh), (t1.lerp(t2, 0.6), 0.011, 0.01, sh), (t2, 0.012, 0.01, sh)], skin, n=6, caps=(None, 'round'))
            s.spike(t2, t2 + Vector((f * 0.01, -0.05, -0.012)), 0.008, nail, sh, n=5, bend=(0, 0, 0.01))
    # ---- rags: rope belt, loincloth, things that jingle
    s.sweep([((0.118 * math.sin(t), 0.005 + 0.1 * math.cos(t), 0.69 + 0.012 * math.sin(t * 2)), 0.014, 0.014, 'hips') for t in [i * math.pi / 8 for i in range(17)]], rope, n=5, caps=(None, None))
    for y, wdt, ln, sd in ((-0.095, 0.085, 0.3, 1), (-0.1, 0.05, 0.2, 2), (0.1, 0.08, 0.26, 3)):
        sg = -1 if y < 0 else 1
        s.sweep([((0.02 * nz(sd, 1), y, 0.7), wdt, 0.006, 'hips'), ((0.02 * nz(sd, 2), y + sg * 0.03, 0.7 - ln * 0.45), wdt * 0.95, 0.006, 'hips'), ((0.03 * nz(sd, 3), y + sg * 0.025, 0.7 - ln * 0.85), wdt * 0.7, 0.005, 'hips')], rag, n=6, caps=(None, ln * 0.25))
    for k, (a, ln) in enumerate(((35, 0.2), (-40, 0.16), (95, 0.22), (-100, 0.18), (150, 0.14), (-150, 0.2))):      # torn strips hanging off the belt
        r = math.radians(a); p = Vector((0.12 * math.sin(r), 0.005 - 0.1 * math.cos(r), 0.69)); o = Vector((math.sin(r), -math.cos(r), 0))
        s.sweep([(p, 0.03, 0.005, 'hips'), (p + o * 0.02 - Vector((0, 0, ln * 0.5)), 0.026, 0.005, 'hips'), (p + o * 0.015 - Vector((0, 0, ln * 0.85)), 0.016, 0.004, 'hips')], rag, n=5, caps=(None, ln * 0.2))
    s.sweep([((0.06 * math.sin(t), -0.215 - 0.058 * math.cos(t), 1.05 + 0.018 * math.cos(t) + 0.008 * math.sin(3 * t)), 0.02, 0.014, {SP: 0.6, HD: 0.4}) for t in [i * math.pi / 6 for i in range(13)]], rag, n=6, caps=(None, None))   # rag knotted round the neck
    s.sweep([((0.03, -0.27, 1.035), 0.024, 0.006, SP), ((0.045, -0.275, 0.96), 0.022, 0.006, SP), ((0.04, -0.26, 0.88), 0.012, 0.005, SP)], rag, n=5, caps=(None, 0.05))
    for sx, kind in ((1, 'key'), (-1, 'spoon'), (1, 'key2')):
        hx = sx * (0.116 if kind != 'key2' else 0.09); hy = -0.02 if kind != 'key2' else -0.07; p = Vector((hx, hy, 0.685)); q = p + Vector((sx * 0.02, -0.01, -0.09 if kind != 'key2' else -0.12))
        s.sweep([(p, 0.004, 0.004, 'hips'), (q, 0.004, 0.004, 'hips')], thread, n=4)
        if kind == 'spoon':
            lathe(s, q, (0, 0, -1), [(0, 0.007), (0.08, 0.005), (0.09, 0.008)], shiny, 'hips', n=6); s.sph((0.034, 0.012, 0.05), q + Vector((0, 0, -0.112)), shiny, 'hips', seg=8)
        else:
            link(s, q + Vector((0, 0, -0.018)), Vector((0, 0, 1)), Vector((1, 0, 0)), 0.02, 0.005, shiny, 'hips'); lathe(s, q + Vector((0, 0, -0.03)), (0, 0, -1), [(0, 0.006), (0.075, 0.006)], shiny, 'hips', n=6)
            s.box((0.022, 0.005, 0.014), q + Vector((0.013, 0, -0.092)), shiny, 'hips', bev=0.001); s.box((0.016, 0.005, 0.01), q + Vector((0.01, 0, -0.072)), shiny, 'hips', bev=0.001)
    # ---- the sack
    N = 26; zs = [0.68, 0.7, 0.72, 0.75] + [0.78 + i * 0.04 for i in range(21)]; rings = []
    for z in zs: rings.append([(ssurf(z, 360 * j / N), SK) for j in range(N)])
    loft(s, rings, sack)
    s.sph((0.25, 0.23, 0.05), (0, 0.25, 1.555), dark, SK, seg=10)
    for i, z in enumerate((1.47, 1.495, 1.52)):                                                                   # roped shut, more or less
        cy, ra, rb = interp(SKR, z); o = 0.018
        s.sweep([(((ra + o) * math.sin(math.radians(a)), cy + (rb + o) * math.cos(math.radians(a)), z + 0.01 * math.sin(math.radians(a + i * 80))), 0.017, 0.017, SK) for a in range(0, 361, 30)], rope, n=6, caps=(None, None))
    s.sph((0.075, 0.07, 0.075), (0.05, 0.36, 1.49), rope, SK, seg=8)
    for k, (dx, ln) in enumerate(((0.03, 0.2), (0.09, 0.14))):
        s.sweep([((0.05, 0.37, 1.49), 0.014, 0.014, SK), ((0.05 + dx, 0.44, 1.44), 0.013, 0.013, SK), (ssurf(1.44 - ln, 14 + k * 16, 0.016), 0.015, 0.015, SK)], rope, n=5)
    for sx in (1, -1):                                                                                            # straps over the shoulders
        s.sweep([(ssurf(1.4, sx * 150, 0.0), 0.022, 0.009, SK), (Vector((sx * 0.13, -0.02, 1.2)), 0.022, 0.009, {SK: 0.5, SP: 0.5}), (Vector((sx * 0.125, -0.19, 1.075)), 0.022, 0.009, SP), (tsurf(0.8, sx * 38, 0.008), 0.022, 0.009, SP),
                 (tsurf(0.5, sx * 62, 0.008), 0.022, 0.009, SP), (tsurf(0.25, sx * 110, 0.008), 0.02, 0.009, SP), (ssurf(0.86, sx * 140, 0.0), 0.02, 0.009, {SK: 0.5, SP: 0.5})], rope, n=6, caps=(None, None))
    for a0, a1, z0, z1 in [(-28, 22, 1.02, 1.24), (58, 100, 0.86, 1.04), (-112, -70, 0.9, 1.1), (120, 158, 1.14, 1.3), (-60, -30, 1.26, 1.38), (10, 48, 0.78, 0.92)]:   # patches on patches
        g = [[(ssurf(lerp(z0, z1, r / 3) + 0.012 * nz(r, c + a0), lerp(a0, a1, c / 3) + 2.5 * nz(c, r + a0), 0.008), SK) for c in range(4)] for r in range(4)]
        loft(s, g, patch, closed=False)
        for k in range(12):
            u = (k % 3 + 0.5) / 3; e = k // 3; zz, aa = [(z0, lerp(a0, a1, u)), (z1, lerp(a0, a1, u)), (lerp(z0, z1, u), a0), (lerp(z0, z1, u), a1)][e]; dz, da = ((0.024, 0), (0.024, 0), (0, 4.5), (0, 4.5))[e]
            s.sweep([(ssurf(zz + dz, aa - da, 0.004), 0.0055, 0.0055, SK), (ssurf(zz, aa, 0.02), 0.0055, 0.0055, SK), (ssurf(zz - dz, aa + da, 0.004), 0.0055, 0.0055, SK)], thread, n=4)
    for k in range(13):                                                                                           # the side seam
        z = 0.82 + k * 0.045; a = 178 - 250 + 6 * math.sin(z * 9)
        s.sweep([(ssurf(z - 0.018, a - 4, 0.003), 0.005, 0.005, SK), (ssurf(z, a, 0.016), 0.005, 0.005, SK), (ssurf(z + 0.018, a + 4, 0.003), 0.005, 0.005, SK)], thread, n=4)
    # ---- loot
    lathe(s, (0.04, 0.24, 1.47), (0.42, -0.12, 0.9), [(0, 0.05), (0.02, 0.055), (0.04, 0.024), (0.07, 0.013), (0.105, 0.013), (0.12, 0.024), (0.135, 0.013), (0.2, 0.012), (0.215, 0.021), (0.23, 0.012), (0.255, 0.013),
                                                        (0.265, 0.045), (0.272, 0.045), (0.278, 0.02), (0.31, 0.022)], shiny, SK, n=10)                                    # candlestick
    cd = Vector((0.42, -0.12, 0.9)).normalized(); cp = Vector((0.04, 0.24, 1.47))
    lathe(s, cp + cd * 0.3, cd, [(0, 0.015), (0.06, 0.014), (0.068, 0.008)], wax, SK, n=8); s.spike(cp + cd * 0.365, cp + cd * 0.39, 0.003, thread, SK, n=4)
    gd = Vector((-0.45, 0.2, 0.87)).normalized(); gp = Vector((-0.04, 0.27, 1.5))
    lathe(s, gp, gd, [(0, 0.04), (0.012, 0.04), (0.02, 0.013), (0.045, 0.012), (0.055, 0.022), (0.065, 0.012), (0.085, 0.013), (0.1, 0.035), (0.13, 0.052), (0.18, 0.058), (0.19, 0.061)], shiny, SK, n=12, caps=(0.002, None))   # goblet
    s.sph((0.096, 0.096, 0.096), gp + gd * 0.14, dark, SK, seg=10)
    lathe(s, (-0.02, 0.2, 1.5), (0.05, -0.5, 0.86), [(0, 0.008), (0.16, 0.006), (0.17, 0.014), (0.2, 0.02), (0.215, 0.008)], shiny, SK, n=6)                                # a ladle or a poker handle
    path = [Vector(p) for p in ((0.06, 0.3, 1.555), (0.1, 0.33, 1.6), (0.15, 0.34, 1.595))] + [ssurf(1.545 - k * 0.034, 62 + 2.5 * k, 0.016 + (0.03 if k == 0 else 0)) for k in range(13)]   # chain, spilling down the side
    for i, (p, q) in enumerate(zip(path, path[1:])):
        u = (q - p).normalized(); v1 = u.cross(Vector((0.3, 0.9, 0.2))).normalized(); v2 = u.cross(v1)
        link(s, p.lerp(q, 0.5), u, v1 if i % 2 else v2, (q - p).length * 0.72, 0.0055, shiny, SK)
    s.cyl((0.075, 0.075, 0.012), path[-1] + Vector((0.012, 0.006, -0.045)), shiny, SK, seg=12, rot=(90, 0, 55)); s.sph((0.03, 0.03, 0.012), path[-1] + Vector((0.018, 0.01, -0.045)), raw, SK, seg=6, rot=(90, 0, 55))   # locket
    for k, (x, y, z, rx, rz) in enumerate([(0.1, 0.18, 1.585, 20, 0), (-0.11, 0.3, 1.59, -15, 40), (0.0, 0.37, 1.588, 10, 80), (-0.07, 0.17, 1.6, 60, 20), (0.02, 0.16, 1.578, -25, 0), (-0.13, 0.2, 1.57, 70, -40), (0.12, 0.27, 1.6, 40, 100)]):
        s.cyl((0.05, 0.05, 0.007), (x, y, z), shiny, SK, seg=10, rot=(rx, 0, rz))                                   # coins heaped in the mouth of it
    for k in range(4): s.cyl((0.05, 0.05, 0.007), (-0.02 + 0.004 * k, 0.28 + 0.003 * k, 1.585 + 0.008 * k), shiny, SK, seg=10, rot=(4 * k, 3, 0))
    s.rough(0.004, 12.0, mats=[skin]); s.rough(0.008, 7.0, mats=[sack])
    def paint(co, no, mn):
        if mn == 'skin':
            g = mottle(co, 8.0, 0.68, 1.0) * mottle(co, 25.0, 0.88, 1.0, 3); low = 0.55 + 0.45 * fade(co.z, 0.0, 0.3); hands = 0.65 + 0.35 * fade(co.z, 0.5, 0.7) if co.y < -0.4 and co.z < 0.8 else 1.0
            red = fade((Vector((abs(co.x), co.y, co.z)) - Vector((0.072, -0.47, 1.128))).length, 0.11, 0.065) * 0.4 + fade(abs(co.x), 0.2, 0.36) * 0.35 + fade(co.y, -0.6, -0.7) * 0.4   # sore eyes, ear tips, nose
            g *= low * hands; return (g, g * (1 - 0.5 * red), g * (1 - 0.6 * red))
        if mn == 'sack': g = mottle(co, 45.0, 0.8, 1.0) * mottle(co, 6.0, 0.7, 1.0, 2) * (0.6 + 0.4 * fade(co.z, 0.68, 1.0)); return (g, g * 0.97, g * 0.92)
        if mn == 'patch': g = mottle(co, 45.0, 0.78, 1.0) * (0.75 + 0.25 * (noise.noise(Vector((round(co.x * 4), round(co.z * 4), 1.5))) * 0.5 + 0.5)); return (g, g * (0.9 + 0.1 * math.sin(co.z * 20)), g * 0.9)
        if mn == 'rag': g = mottle(co, 14.0, 0.6, 1.0); return (g, g, g)
        if mn == 'shiny': g = mottle(co, 22.0, 0.72, 1.0); return (g, g * 0.97, g * 0.85)
        if mn == 'teeth': return (0.95, 0.86, 0.6)
        return None
    K.paint = paint
    K.views = [('face', None, 1, 28, 4, 0.95, (0, -0.48, 1.07)), ('sack', None, 1, 150, 16, 1.7, (0, 0.25, 1.25)), ('loot', None, 1, 205, 32, 1.0, (0, 0.25, 1.55)), ('hand', None, 1, 65, 0, 0.9, (0.3, -0.42, 0.66))]
    return s

def long_hand(s, w, tip, sx, skin, nail, wd):
    """narrow palm, four fingers too long for it, three knuckles each, curled in to grab"""
    d = (tip - w).normalized(); L = (tip - w).length; pn = Vector((-sx * 0.3, 0.7, -0.6)).normalized(); side = d.cross(pn).normalized(); pn = side.cross(d).normalized()
    s.sweep([(w, 0.027, 0.021, wd), (w + d * L * 0.14, 0.04, 0.017, wd), (w + d * L * 0.28, 0.042, 0.015, wd)], skin, n=8, sq=2.5, up=pn, caps=(None, 'round'))
    for i in range(4):
        f = i / 3 - 0.5; base = w + d * L * 0.26 + side * f * 0.066; fd = (d + side * f * 0.5).normalized(); ln = L * (0.82 - abs(f) * 0.2 + 0.05 * nz(i, sx))
        q1 = base + fd * ln * 0.4 - pn * 0.008; q2 = base + fd * ln * 0.72 + pn * ln * 0.1; q3 = base + fd * ln * 0.94 + pn * ln * 0.3
        s.sweep([(base - fd * 0.015, 0.012, 0.011, wd), (base.lerp(q1, 0.5), 0.009, 0.009, wd), (q1, 0.014, 0.013, wd), (q1.lerp(q2, 0.5), 0.0085, 0.0085, wd), (q2, 0.0125, 0.012, wd), (q2.lerp(q3, 0.6), 0.0075, 0.0075, wd), (q3, 0.01, 0.009, wd)],
                skin, n=6, caps=(None, 'round'), up=pn)
        s.spike(q3 - (q3 - q2).normalized() * 0.008, q3 + ((q3 - q2).normalized() * 0.6 + pn * 0.8).normalized() * 0.04, 0.007, nail, wd, n=5)
    k = 1 if side.x * sx < 0 else -1                                                                              # thumb on the inside
    tb = w + d * L * 0.1 + side * 0.035 * k; td = (d * 0.6 + pn * 0.4 + side * 0.7 * k).normalized(); ln = L * 0.42; q1 = tb + td * ln * 0.5; q2 = tb + td * ln + pn * ln * 0.25
    s.sweep([(tb, 0.013, 0.012, wd), (tb.lerp(q1, 0.5), 0.0095, 0.0095, wd), (q1, 0.014, 0.013, wd), (q1.lerp(q2, 0.5), 0.0085, 0.0085, wd), (q2, 0.01, 0.009, wd)], skin, n=6, caps=(None, 'round'))
    s.spike(q2, q2 + (td * 0.5 + pn * 0.8).normalized() * 0.035, 0.007, nail, wd, n=5)
