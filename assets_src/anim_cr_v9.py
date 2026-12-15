# DEAD AIR creature animations v9 - every monster clip re-authored and baked one key per frame.
# The old clips were 3-9 hand keys each in bone-local eulers. Here:
#  - poses are written in CHARACTER axes (X = left, -Y = forward, Z = up, degrees, each bone relative to its parent as
#    if the parent were unposed) and converted through the bone's rest matrix;
#  - anything with legs is solved with two-bone IK against world-space foot targets, so feet stay planted while the
#    body bobs, sways, crouches and lunges;
#  - tentacles, tails and hanging bodies get travelling waves with a lag down the chain;
#  - the disguised ones (mimic, stack, burrower, swarm) keep the exact bone-local pose parameters their meshes were
#    modelled around (a pose given as a dict {'rot','loc','scale'} is bone-local, like the old helper) and are re-timed.
# Clip names and lengths are unchanged. Headless:  blender --background --python anim_cr_v9.py -- [kinds...] [noexport]
import bpy, math, os, sys, traceback
from mathutils import Matrix, Vector, Euler
ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
HERE = os.path.join(ROOT, 'blender', 'da_scripts')
LOG = os.path.join(HERE, 'anim_cr_v9_log.txt')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
open(LOG, 'w').close()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(str(s) + '\n')
    print(s)

pi = math.pi; TAU = 2 * pi; sin = math.sin; cos = math.cos
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def sstep(x): x = clamp(x); return x * x * (3 - 2 * x)
def bump(t, a, b, c, d): return sstep((t - a) / (b - a)) * (1 - sstep((t - c) / (d - c)))
def back(x):
    x = clamp(x) - 1; return 1 + 2.70158 * x ** 3 + 1.70158 * x ** 2
def mix(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
def R3(ax, d): return Matrix.Rotation(math.radians(d), 3, ax)
def E3(r): return R3('Z', r[2]) @ R3('Y', r[1]) @ R3('X', r[0])

class Rig:
    def __init__(s, arm):
        s.arm = arm; s.b = {b.name: (b.parent.name if b.parent else None, b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
        s.REST = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}; s.RINV = {k: v.inverted() for k, v in s.REST.items()}
    def D(s, P, n):                      # the bone's own rotation, in character axes
        r = P.get(n)
        if r is None: return Matrix.Identity(3)
        if isinstance(r, dict): return s.REST[n] @ Euler([math.radians(v) for v in r.get('rot', (0, 0, 0))], 'XYZ').to_matrix() @ s.RINV[n]
        return r if isinstance(r, Matrix) else E3(r)
    def loc(s, P, n):
        r = P.get(n)
        if isinstance(r, dict): return s.REST[n] @ Vector(r.get('loc', (0, 0, 0)))
        return Vector(P.get(n + '_loc', (0, 0, 0)))
    def T(s, P, n):                      # where the pose so far carries points that ride on bone n
        if n is None: return Matrix.Identity(4)
        par, head, _ = s.b[n]
        return s.T(P, par) @ Matrix.Translation(s.loc(P, n)) @ Matrix.Translation(head) @ s.D(P, n).to_4x4() @ Matrix.Translation(-head)
    def tip(s, n): return s.b[n][2].copy()
    def ik(s, P, up, lo, target, pole=None, foot=None, pitch=0.0):
        """two-bone IK: put the tail of `lo` on `target` (armature space), bending the way the rest pose bends (or toward `pole`)"""
        Tp = s.T(P, s.b[up][0]); t = Tp.inverted() @ Vector(target)
        a = s.b[up][1]; b = s.b[lo][1]; c = s.b[lo][2]; l1 = (b - a).length; l2 = (c - b).length
        v = t - a; d = clamp(v.length, abs(l1 - l2) + 1e-3, (l1 + l2) * 0.9985); dn = v.normalized() if v.length > 1e-6 else (c - a).normalized()
        d0 = (c - a).normalized(); k0 = (b - a) - d0 * (b - a).dot(d0)
        if k0.length < 1e-3:
            k0 = Vector(pole) if pole is not None else Vector((0, -1, 0)); k0 = k0 - d0 * k0.dot(d0)
        p0 = k0.normalized(); n0 = d0.cross(p0).normalized()
        pl = (Tp.to_3x3().inverted() @ Vector(pole)) if pole is not None else p0
        k1 = pl - dn * pl.dot(dn)
        if k1.length < 1e-3: k1 = p0 - dn * p0.dot(dn)
        p1 = k1.normalized(); n1 = dn.cross(p1).normalized()
        x = (l1 * l1 + d * d - l2 * l2) / (2 * d); h = math.sqrt(max(0.0, l1 * l1 - x * x)); bn = a + dn * x + p1 * h
        u0 = (b - a).normalized(); v0 = (c - b).normalized(); u1 = (bn - a).normalized(); v1 = (a + dn * d - bn).normalized()
        Du = Matrix((u1, n1, u1.cross(n1))).transposed() @ Matrix((u0, n0, u0.cross(n0)))
        w = Du @ v0; Dl = Matrix.Rotation(math.atan2(n1.dot(w.cross(v1)), w.dot(v1)), 3, n0)
        P[up] = Du; P[lo] = Dl
        if foot: P[foot] = (Tp.to_3x3() @ Du @ Dl).inverted() @ R3('X', -pitch)

def stepf(ph, stance, half, lift):
    ph %= 1.0
    if ph < stance: return half * (1 - 2 * ph / stance), 0.0
    s = (ph - stance) / (1 - stance); return half * (-1 + 2 * sstep(s)), lift * sin(pi * s)
def foot_path(ph, stance, half, lift, strike=14.0, off=28.0, hr=0.045):
    ph %= 1.0
    if ph < stance:
        s = ph / stance; return half * (1 - 2 * s), hr * sstep((s - 0.7) / 0.3), strike * max(0.0, 1 - s / 0.18) - off * sstep((s - 0.62) / 0.38)
    s = (ph - stance) / (1 - stance); return half * (-1 + 2 * sstep(s)), hr * (1 - s) + lift * sin(pi * s), -off * (1 - sstep(s / 0.5)) + strike * sstep((s - 0.5) / 0.5)
def legs(rig, P, spec, ph=None, stance=0.6, half=0.0, lift=0.0, off=None, pole=None):
    """spec: [(upper, lower, phase offset)]; each foot goes to its rest spot plus its place in the stride"""
    for up, lo, po in spec:
        f, u = stepf(ph + po, stance, half, lift) if ph is not None else (0.0, 0.0); o = (off or {}).get(lo, (0, 0, 0))
        rig.ik(P, up, lo, rig.tip(lo) + Vector((o[0], -f + o[1], u + o[2])), pole=pole)
def blegs(rig, P, L, R, feet=True, pole=(0, -1, 0)):   # biped: L / R = (forward, up, sole pitch)
    for sg, (f, u, p) in (('L', L), ('R', R)):
        rig.ik(P, 'thigh.' + sg, 'shin.' + sg, rig.tip('shin.' + sg) + Vector((0, -f, u)), pole=pole, foot=('foot.' + sg) if feet else None, pitch=p)
def bgait(rig, P, ph, half, stance, lift, drop, bob, bob_ph, sway, yaw, roll, strike=14.0, off=28.0, hr=0.045, feet=True):
    a = TAU * ph
    P['hips'] = (0, -roll * sin(TAU * (ph - 0.05)), -yaw * cos(a)); P['hips_loc'] = (sway * sin(TAU * (ph - 0.05)), 0, -drop + bob * cos(2 * TAU * (ph - bob_ph)))
    blegs(rig, P, foot_path(ph, stance, half, lift, strike, off, hr), foot_path(ph + 0.5, stance, half, lift, strike, off, hr), feet)
    return a
def arms(P, L, R):   # ((upperarm), (forearm), (hand)) per side
    for sg, v in (('L', L), ('R', R)): P['upperarm.' + sg], P['forearm.' + sg], P['hand.' + sg] = v
def tent(rig, P, n, out, tan):   # single-bone tentacle: swing outward from the body axis / around it
    _, h, t = rig.b[n]; r = Vector((t.x - h.x, t.y - h.y, 0.0))
    if r.length < 1e-4: r = Vector((0, 1, 0))
    P[n] = Matrix.Rotation(math.radians(-out), 3, Vector((0, 0, 1)).cross(r.normalized())) @ R3('Z', tan)

# =============================================================== the walkers
def echo(rig):   # tall, starved, stiff: it stalks, and it is never quite still
    def idle(ph):
        s = sin(TAU * ph); br = sin(2 * TAU * ph); tw = bump(ph, 0.60, 0.62, 0.64, 0.70); tw2 = bump(ph, 0.63, 0.65, 0.67, 0.74); P = {}
        P['hips'] = (0, -1.5 * s, 0); P['hips_loc'] = (0.03 * s, 0, -0.05 - 0.01 * br); blegs(rig, P, (0.03, 0, 0), (-0.03, 0, 0))
        P['spine'] = (6 + br, 1.5 * s, 0); P['chest'] = (9 + 1.5 * br, 0, 3 * s); P['neck'] = (14, 0, 0); P['head'] = (-6 + 3 * tw, 12 * s + 14 * tw, 6 * s - 10 * tw)
        arms(P, ((6 + 2 * br, -3, 0), (-14 - 3 * br, 0, 0), (-10 + 26 * tw, 0, 0)), ((6 + 2 * br, 3, 0), (-14 - 3 * br, 0, 0), (-10 + 26 * tw2, 0, 0)))
        return P
    def walk(ph):
        P = {}; a = bgait(rig, P, ph, half=0.40, stance=0.62, lift=0.20, drop=0.14, bob=0.03, bob_ph=0.31, sway=0.04, yaw=7, roll=3, strike=10, off=30, hr=0.06)
        h = P['hips']; P['spine'] = (12, -h[1] * 0.6, -h[2] * 0.7); P['chest'] = (12, 0, 6 * cos(a)); P['neck'] = (16, 0, 0)
        P['head'] = (-14 + 2 * sin(2 * a), 6 * sin(a - 0.6), -4 * cos(a)); sw = cos(a - 0.9)   # the long arms swing late, like dead weight
        arms(P, ((-6 + 10 * sw, -4, 0), (-18 - 8 * max(0.0, -sw), 0, 0), (-12, 0, 0)), ((-6 - 10 * sw, 4, 0), (-18 - 8 * max(0.0, sw), 0, 0), (-12, 0, 0)))
        return P
    def listen(ph):
        s = sin(TAU * ph); P = {}; P['hips_loc'] = (0, 0, -0.08); blegs(rig, P, (0.03, 0, 0), (-0.03, 0, 0))
        P['spine'] = (10, 0, 8 + 3 * s); P['chest'] = (10, 4, 10 + 4 * s); P['neck'] = (8, 10, 14); P['head'] = (-10, 26 + 4 * s, 24 + 6 * s)
        arms(P, ((-18, -10, 0), (-50 + 4 * s, 0, 0), (-25, 0, 0)), ((-8, 6, 0), (-25 - 3 * s, 0, 0), (-10, 0, 0)))
        return P
    def lunge(t):
        ant = bump(t, 0.0, 0.12, 0.20, 0.30); go = sstep((t - 0.20) / 0.18); g = go * (1 - 0.45 * sstep((t - 0.7) / 0.3)); P = {}
        P['hips_loc'] = (0, 0.12 * ant - 0.45 * g, -0.06 - 0.14 * ant - 0.20 * g)
        blegs(rig, P, (0.55 * g, 0.10 * bump(t, 0.20, 0.26, 0.30, 0.38), 0), (-0.05, 0.05 * g, -24 * g))
        P['spine'] = (8 - 10 * ant + 30 * g, 0, 0); P['chest'] = (8 - 8 * ant + 24 * g, 0, 0); P['neck'] = (10, 0, 0); P['head'] = (-10 + 6 * ant - 34 * g, 0, 0)
        ua = 10 + 30 * ant - 125 * g; fa = -20 - 40 * ant * (1 - go) - 6 * g
        arms(P, ((ua, -(4 + 14 * g), 0), (fa, 0, 0), (-10 - 30 * g, 0, 0)), ((ua - 8 * g, 4 + 14 * g, 0), (fa, 0, 0), (-10 - 30 * g, 0, 0)))
        return P
    return [('idle', 98, idle, True), ('walk', 34, walk, True), ('listen', 50, listen, True), ('lunge', 26, lunge, False)]

def twin(rig):   # wrong because it is too smooth: no bob, no arm swing, the head never moves with the body
    def still(P):
        arms(P, ((0, -2, 0), (-3, 0, 0), (-4, 0, 0)), ((0, 2, 0), (-3, 0, 0), (-4, 0, 0)))
    def idle(ph):
        tl = bump(ph, 0.25, 0.55, 0.58, 0.60); br = sin(2 * TAU * ph); P = {}; P['hips_loc'] = (0, 0, -0.01); blegs(rig, P, (0, 0, 0), (0, 0, 0), feet=False)
        P['chest'] = (0.6 * br, 0, 0); P['neck'] = (0, 8 * tl, 0); P['head'] = (0, 24 * tl, 6 * tl); still(P)   # the head tips slowly too far, then snaps back
        P['hand.L'] = (-4 + 12 * bump(ph, 0.80, 0.82, 0.84, 0.88), 0, 0); return P
    def walk(ph):
        P = {}; bgait(rig, P, ph, half=0.22, stance=0.64, lift=0.06, drop=0.03, bob=0.008, bob_ph=0.3, sway=0.012, yaw=2, roll=1, strike=6, off=14, hr=0.02, feet=False)
        h = P['hips']; P['spine'] = (0, -h[1], -h[2]); P['head'] = (0, 6, 0); still(P); return P
    def run(ph):
        P = {}; bgait(rig, P, ph, half=0.36, stance=0.36, lift=0.26, drop=0.09, bob=0.03, bob_ph=0.43, sway=0.01, yaw=8, roll=3, strike=4, off=40, feet=False)
        h = P['hips']; P['spine'] = (10, -h[1], -h[2]); P['chest'] = (12, 0, 0); P['neck'] = (-8, 0, 0); P['head'] = (-14, 10, 0)
        arms(P, ((18, -3, 0), (0, 0, 0), (-4, 0, 0)), ((18, 3, 0), (0, 0, 0), (-4, 0, 0))); return P   # sprinting with its arms pinned straight back
    def wave(t):
        w = sstep(t / 0.3) * (1 - sstep((t - 0.82) / 0.18)); sw = sin(TAU * 2 * (t - 0.3) / 0.5) * bump(t, 0.28, 0.36, 0.78, 0.84); P = {}
        P['hips_loc'] = (0, 0, -0.01); blegs(rig, P, (0, 0, 0), (0, 0, 0), feet=False); still(P)
        P['upperarm.R'] = mix((0, 2, 0), (0, 150, 0), w); P['forearm.R'] = (-10 * w, -28 * sw, 0); P['hand.R'] = (0, -14 * sw, 0); P['neck'] = (0, -4 * w, 0); P['head'] = (0, -10 * w, 0)
        return P
    return [('idle', 146, idle, True), ('walk', 34, walk, True), ('wave', 38, wave, False), ('run', 14, run, True)]

def warden(rig):   # three and a half metres of iron: every step lands
    def idle(ph):
        br = sin(2 * TAU * ph); s = sin(TAU * ph); P = {}
        P['hips'] = (0, -2 * s, 2 * s); P['hips_loc'] = (0.04 * s, 0, -0.06 - 0.015 * br); blegs(rig, P, (0.05, 0, 0), (-0.05, 0, 0))
        P['spine'] = (6 + 1.5 * br, 1.5 * s, -2 * s); P['chest'] = (8 + 2.5 * br, 0, 0); P['chest_scl'] = (1 + 0.03 * br, 1, 1 + 0.03 * br)
        P['neck'] = (10, 0, 6 * sin(TAU * ph + 1)); P['head'] = (4, 0, 14 * sin(TAU * ph + 0.6))
        arms(P, ((4 + 2 * br, -12 - 2 * br, 0), (-22 - 3 * br, 0, 0), (-10, 0, 0)), ((4 + 2 * br, 12 + 2 * br, 0), (-22 - 3 * br, 0, 0), (-10, 0, 0)))
        return P
    def walk(ph):
        P = {}; a = bgait(rig, P, ph, half=0.48, stance=0.68, lift=0.16, drop=0.12, bob=0.05, bob_ph=0.33, sway=0.10, yaw=8, roll=5, strike=8, off=20, hr=0.05)
        h = P['hips']; P['spine'] = (8, -h[1] * 0.6, -h[2] * 0.7); P['chest'] = (10 + 3 * cos(2 * a - 0.5), 0, 9 * cos(a)); P['neck'] = (6, 0, 0); P['head'] = (2 + 2 * cos(2 * a - 1.0), 0, -6 * cos(a))
        sw = cos(a - 0.5)
        arms(P, ((16 * sw, -14, 0), (-24 - 10 * max(0.0, -sw), 0, 0), (-10, 0, 0)), ((-16 * sw, 14, 0), (-24 - 10 * max(0.0, sw), 0, 0), (-10, 0, 0)))
        return P
    def smash(t):   # the game lands the hit 0.7 s in (t = 0.39)
        dn = sstep((t - 0.28) / 0.11); r = sstep(t / 0.24) * (1 - dn); s = dn * (1 - 0.6 * sstep((t - 0.6) / 0.4)); P = {}
        P['hips_loc'] = (0, 0.10 * r - 0.18 * s, -0.06 + 0.05 * r - 0.30 * s - 0.03 * bump(t, 0.39, 0.41, 0.43, 0.5)); blegs(rig, P, (0.08, 0, 0), (-0.08, 0, 0))
        P['spine'] = (6 - 14 * r + 34 * s, 0, 0); P['chest'] = (8 - 12 * r + 26 * s, 0, 0); P['neck'] = (8, 0, 0); P['head'] = (4 - 10 * r - 18 * s, 0, 0)
        ua = 4 - 169 * r - 58 * s; fa = -22 - 50 * r - 8 * s
        arms(P, ((ua, -(12 + 10 * r), 0), (fa, 0, 0), (-20, 0, 0)), ((ua, 12 + 10 * r, 0), (fa, 0, 0), (-20, 0, 0)))
        return P
    return [('idle', 98, idle, True), ('walk', 50, walk, True), ('smash', 44, smash, False)]

def window(rig):   # it does not attack. It stands. Sometimes a hand comes up to the glass.
    def idle(ph):
        s = sin(TAU * ph); h = bump(ph, 0.30, 0.50, 0.70, 0.90); P = {}; P['hips_loc'] = (0.012 * s, 0, -0.01); blegs(rig, P, (0, 0, 0), (0, 0, 0))
        P['spine'] = (1, 0.8 * s, 0); P['neck'] = (0, 4 * s, 0); P['head'] = (0, 10 * s, 3 * h)
        arms(P, ((0, -2, 0), (-4, 0, 0), (-4, 0, 0)), ((-46 * h, 4, 0), (-74 * h, 0, 0), (-50 * h, 0, 0)))
        return P
    def reach(t):
        r = sstep(t / 0.65); tr = sin(TAU * 9 * t) * 0.6 * r; P = {}; P['hips_loc'] = (0, -0.10 * r, -0.01 - 0.03 * r); blegs(rig, P, (0, 0, 0), (0, 0, 0))
        P['spine'] = (6 * r, 0, 0); P['chest'] = (10 * r, 0, 0); P['neck'] = (4 * r, 6 * r, 0); P['head'] = (-8 * r, 14 * r, 0)
        el = -10 * r - 24 * bump(t, 0.10, 0.30, 0.40, 0.65)   # elbows lead, then the arms straighten
        arms(P, ((-78 * r + tr, -6, 0), (el, 0, 0), (-60 * r, 0, 0)), ((-78 * r - tr, 6, 0), (el, 0, 0), (-60 * r, 0, 0)))
        return P
    return [('idle', 146, idle, True), ('reach', 62, reach, False)]

def mourner(rig):   # squats and sobs into its hands; stands; screams with its whole body
    def plant(P): legs(rig, P, [('thigh.L', 'shin.L', 0), ('thigh.R', 'shin.R', 0)])
    def hands(P, tgt):   # wrists to a point in space, elbows hanging; call after the torso is posed
        for sg, sx in (('L', 1), ('R', -1)):
            rig.ik(P, 'upperarm.' + sg, 'forearm.' + sg, tgt(sx), pole=(sx * 0.4, 0.2, -1.0)); P['hand.' + sg] = (0, 0, 0)
    def face_t(P):
        hb = rig.T(P, 'head') @ rig.b['head'][1]; return lambda sx: hb + Vector((sx * 0.08, -0.20, -0.05))
    def side_t(P, out=0.0, bk=0.0, dz=0.0):
        return lambda sx: (rig.T(P, 'chest') @ rig.b['upperarm.L' if sx > 0 else 'upperarm.R'][1]) + Vector((sx * (0.06 + out), 0.02 + bk, -0.70 + dz))
    def idle(ph):
        rock = sin(TAU * ph); sob = sin(TAU * 9 * ph) * bump(ph, 0.15, 0.25, 0.55, 0.70); P = {}
        P['hips'] = (4 * rock, 0, 0); P['hips_loc'] = (0, -0.02 * rock, 0.006 * sob); plant(P)
        P['spine'] = (10 + 5 * rock + 1.5 * sob, 0, 0); P['chest'] = (14 + 3 * rock + 2.5 * sob, 0, 2 * sin(2 * TAU * ph)); P['neck'] = (18, 0, 0); P['head'] = (22 + 3 * sob, 0, 4 * sin(TAU * ph + 1))
        hands(P, face_t(P)); return P
    def up(P, r, hs=0.0, sc=0.0, inh=0.0, trem=0.0):
        P['hips'] = (4 * (1 - r), 0, 0); P['hips_loc'] = (0, -0.06 * r - 0.05 * sc, 0.42 * r - 0.05 * sc); plant(P)
        P['spine'] = (10 * (1 - r) + 4 * r - 8 * inh + 12 * sc + trem, 0, 0); P['chest'] = (14 * (1 - r) + 6 * r - 8 * inh + 8 * sc, 0, 1.5 * trem)
        P['neck'] = (18 * (1 - r) + 10 * r - 16 * hs - 10 * sc, 0, 0); P['head'] = (22 * (1 - r) - 10 * hs - 12 * sc + 2 * trem, 0, 3 * trem)
        tf = face_t(P); ts = side_t(P, out=0.30 * sc, bk=0.22 * sc, dz=0.10 * sc + 0.02 * trem); hands(P, lambda sx: tf(sx).lerp(ts(sx), r))
    def rise(t):
        P = {}; up(P, sstep(t / 0.8), hs=sstep((t - 0.7) / 0.2)); return P
    def scream(t):
        inh = bump(t, 0.0, 0.08, 0.12, 0.20); sc = sstep((t - 0.12) / 0.10) * (1 - 0.5 * sstep((t - 0.82) / 0.18)); P = {}
        up(P, 1.0, hs=1.0, sc=sc, inh=inh, trem=sin(TAU * 14 * t) * sc); return P
    return [('idle', 74, idle, True), ('rise', 32, rise, False), ('scream', 38, scream, False)]

def collector(rig):   # a scavenger: darting looks, small arms that never stop, a sack that swings behind it
    LG = [('thigh.L', 'shin.L', 0.0), ('thigh.R', 'shin.R', 0.5)]
    def idle(ph):
        lk = sstep((ph - 0.10) / 0.06) - 2 * sstep((ph - 0.40) / 0.06) + sstep((ph - 0.75) / 0.06); br = sin(TAU * 3 * ph); f = sin(TAU * 4 * ph); P = {}
        P['hips_loc'] = (0, 0, -0.02 + 0.008 * br); legs(rig, P, LG)
        P['spine'] = (2 * br, 0, 6 * lk); P['head'] = (2 * sin(TAU * 6 * ph), 0, 28 * lk); P['sack'] = (3 * br, 0, -5 * lk)
        P['arm.L'] = (-6 + 3 * br, 0, 0); P['hand.L'] = (-10 + 12 * f, 0, 0); P['arm.R'] = (-6 + 3 * br, 0, 0); P['hand.R'] = (-10 - 12 * f, 0, 0)
        P['arm2.L'] = (8 * f, 0, -6); P['arm2.R'] = (-8 * f, 0, 6); return P
    def run(ph):
        a = TAU * ph; P = {}; P['hips'] = (0, -3 * sin(a), -8 * cos(a)); P['hips_loc'] = (0.015 * sin(a), 0, -0.03 + 0.02 * cos(2 * a - pi))
        legs(rig, P, LG, ph, stance=0.5, half=0.16, lift=0.10)
        P['spine'] = (8 + 3 * cos(2 * a), 0, 6 * cos(a)); P['head'] = (-6 - 3 * cos(2 * a - 0.6), 0, -6 * cos(a)); P['sack'] = (10 * cos(2 * a - 1.2), 0, 8 * cos(a - 1.0))
        sw = cos(a); P['arm.L'] = (-25 + 22 * sw, 0, 0); P['hand.L'] = (-10 - 10 * sw, 0, 0); P['arm.R'] = (-25 - 22 * sw, 0, 0); P['hand.R'] = (-10 + 10 * sw, 0, 0)
        P['arm2.L'] = (12 * cos(2 * a), 0, 0); P['arm2.R'] = (-12 * cos(2 * a), 0, 0); return P
    def grab(t):
        d = bump(t, 0.0, 0.30, 0.42, 0.62); up = sstep((t - 0.5) / 0.3) * (1 - sstep((t - 0.85) / 0.15)); P = {}
        P['hips_loc'] = (0, -0.05 * d, -0.12 * d); legs(rig, P, LG)
        P['spine'] = (34 * d - 10 * up, 0, 0); P['head'] = (10 * d - 14 * up, 0, 0); P['sack'] = (-12 * d + 10 * up, 0, 0)
        P['arm.L'] = (-10 * d - 125 * up, 0, -10 * d); P['arm.R'] = (-10 * d - 125 * up, 0, 10 * d); P['hand.L'] = (-30 * d, 0, 0); P['hand.R'] = (-30 * d, 0, 0)
        P['arm2.L'] = (0, 0, -20 * d); P['arm2.R'] = (0, 0, 20 * d); return P
    return [('idle', 50, idle, True), ('run', 18, run, True), ('grab', 22, grab, False)]

def hound(rig):
    FR = [('upfl', 'lofl'), ('upfr', 'lofr')]; BK = [('upbl', 'lobl'), ('upbr', 'lobr')]
    def idle(ph):
        br = sin(TAU * 6 * ph); s = sin(TAU * ph); lo = bump(ph, 0.25, 0.40, 0.60, 0.75); w = TAU * 2 * ph; P = {}   # pants, then drops its nose to the floor and casts about
        P['spine'] = (1 + 2 * lo, 0, 2 * s); P['spine_loc'] = (0.01 * s, 0, -0.02 - 0.004 * br); legs(rig, P, [(u, l, 0) for u, l in FR + BK])
        P['neck'] = (-4 + 18 * lo, 0, 8 * s * (1 - lo) + 6 * sin(TAU * 3 * ph) * lo); P['head'] = (14 * lo + 0.6 * br, 0, 10 * s); P['jaw'] = ((10 + 6 * br) * (1 - lo) + 2 * lo, 0, 0)
        P['tail'] = (8 + 4 * s, 0, 14 * sin(w)); P['tail2'] = (6, 0, 18 * sin(w - 0.9)); return P
    def run(ph):   # gallop: hind pair drives, front pair lands half a beat later, spine rocks between them
        a = TAU * ph; P = {}; P['spine'] = (6 * sin(a), 3 * sin(a), 0); P['spine_loc'] = (0, 0.03 * sin(a + 1.0), -0.04 + 0.05 * sin(a + 0.6))
        legs(rig, P, [('upbl', 'lobl', 0.0), ('upbr', 'lobr', 0.08), ('upfl', 'lofl', 0.45), ('upfr', 'lofr', 0.55)], ph, stance=0.30, half=0.32, lift=0.20)
        P['neck'] = (-10 - 8 * sin(a), 0, 0); P['head'] = (6 - 4 * sin(a - 0.5), 0, 0); P['jaw'] = (14 + 6 * sin(2 * a), 0, 0)
        P['tail'] = (20 + 12 * sin(a - 1.0), 0, 6 * sin(2 * a)); P['tail2'] = (10 + 16 * sin(a - 1.8), 0, 8 * sin(2 * a - 0.8)); return P
    def bite(t):
        bk = bump(t, 0.0, 0.15, 0.20, 0.32); sn = sstep((t - 0.22) / 0.12) * (1 - sstep((t - 0.8) / 0.2)); sh = sin(TAU * 3 * (t - 0.4) / 0.5) * bump(t, 0.38, 0.45, 0.82, 0.92)
        o = sstep(t / 0.2) * (1 - sstep((t - 0.30) / 0.06)); P = {}
        P['spine'] = (-4 * bk + 8 * sn, 0, 0); P['spine_loc'] = (0, 0.06 * bk - 0.22 * sn, -0.03 * bk - 0.05 * sn); legs(rig, P, [(u, l, 0) for u, l in FR + BK])
        P['neck'] = (-14 * bk + 16 * sn, 0, 14 * sh); P['head'] = (-10 * bk + 10 * sn, 12 * sh, 18 * sh); P['jaw'] = (3 + 42 * o, 0, 0)
        P['tail'] = (20 * sn, 0, -10 * sh); P['tail2'] = (10 * sn, 0, -14 * sh); return P
    return [('idle', 74, idle, True), ('run', 26, run, True), ('bite', 16, bite, False)]

def crawler(rig):
    A = ('f.L', 'm2.L', 'm1.R', 'b.R'); LG = [('hip' + n, 'knee' + n, 0.0 if n in A else 0.5) for n in ('f.L', 'm1.L', 'm2.L', 'b.L', 'f.R', 'm1.R', 'm2.R', 'b.R')]
    def idle(ph):
        a = TAU * ph; P = {}; P['body_loc'] = (0, 0, 0.03 * sin(a))
        legs(rig, P, LG, off={'kneef.L': (0, 0, 0.12 * bump(ph, 0.50, 0.55, 0.60, 0.65) + 0.08 * bump(ph, 0.68, 0.72, 0.75, 0.80))})   # one leg taps while it waits
        p = sin(2 * a); P['abd_scl'] = (1 + 0.05 * p, 1, 1 + 0.05 * p); P['abd'] = (2 * p, 0, 3 * sin(a)); P['abd2'] = (3 * p, 0, 5 * sin(a - 0.8))
        P['head'] = (0, 10 * bump(ph, 0.20, 0.22, 0.40, 0.42), 12 * sin(a)); P['arm.L'] = (-4 + 4 * sin(a), 0, 0); P['arm.R'] = (-4 + 4 * sin(a + 2), 0, 0)
        P['claw.L'] = (-10 + 14 * sin(a), 0, 0); P['claw.R'] = (-10 + 14 * sin(a + 2), 0, 0); return P
    def crawl(ph):   # two sets of four legs, alternating
        a = TAU * ph; P = {}; P['body'] = (0, 2 * sin(a), 3 * sin(a)); P['body_loc'] = (0.02 * sin(a), 0, 0.02 * cos(2 * a)); legs(rig, P, LG, ph, stance=0.55, half=0.28, lift=0.18)
        P['abd'] = (4 * sin(2 * a), 0, -8 * sin(a - 0.6)); P['abd2'] = (6 * sin(2 * a - 0.8), 0, -12 * sin(a - 1.3)); P['neck'] = (0, 0, 5 * sin(a + 0.5)); P['head'] = (4 * sin(2 * a), 0, 8 * sin(a + 1))
        P['arm.L'] = (-10 + 10 * sin(a), 0, 0); P['arm.R'] = (-10 - 10 * sin(a), 0, 0); P['claw.L'] = (-15 + 20 * max(0.0, sin(a)), 0, 0); P['claw.R'] = (-15 + 20 * max(0.0, -sin(a)), 0, 0); return P
    def pounce(t):
        cr = bump(t, 0.0, 0.20, 0.26, 0.36); go = sstep((t - 0.28) / 0.16); land = sstep((t - 0.50) / 0.14); rec = sstep((t - 0.75) / 0.25); j = go * (1 - rec); air = go * (1 - land); ld = land * (1 - rec); P = {}
        P['body'] = (-14 * air + 10 * ld, 0, 0); P['body_loc'] = (0, 0.14 * cr - 0.55 * j, -0.16 * cr + 0.30 * air - 0.08 * ld)
        legs(rig, P, LG, off={'kneef.L': (0, -0.5 * j, 0.35 * air), 'kneef.R': (0, -0.5 * j, 0.35 * air)})
        P['arm.L'] = (-50 * air + 30 * ld, 0, -20 * air); P['arm.R'] = (-50 * air + 30 * ld, 0, 20 * air); P['claw.L'] = (-30 * air + 40 * ld, 0, 0); P['claw.R'] = (-30 * air + 40 * ld, 0, 0)
        P['neck'] = (-10 * air, 0, 0); P['head'] = (-12 * air + 8 * ld, 0, 0); P['abd'] = (10 * cr - 14 * air, 0, 0); P['abd2'] = (14 * cr - 18 * air, 0, 0); return P
    return [('idle', 50, idle, True), ('crawl', 22, crawl, True), ('pounce', 22, pounce, False)]

def sleeper(rig):
    LG = [('upbl', 'lobl', 0.0), ('upfl', 'lofl', 0.25), ('upbr', 'lobr', 0.5), ('upfr', 'lofr', 0.75)]
    def lids(P, v):
        for i in range(3): P['lid%d' % i] = {'rot': (-95 * v, 0, 0)}
    def idle(ph):   # asleep: sunk low, slow deep breaths
        br = sin(2 * TAU * ph); P = {}; P['body_loc'] = (0, 0, -0.25 + 0.02 * br); legs(rig, P, LG)
        P['body_scl'] = (1 + 0.03 * br, 1 + 0.02 * br, 1 + 0.04 * br); P['rear_scl'] = (1 + 0.02 * br, 1, 1 + 0.03 * br)
        P['neck'] = (14 + 2 * br, 0, 6); P['head'] = (10, 0, 0); P['jaw'] = (2 + 2 * max(0.0, br), 0, 0); P['tail'] = (0, 0, 5 * sin(TAU * ph)); return P
    def wake(t):   # eyes, then the head, then all of it comes up roaring
        u = sstep((t - 0.2) / 0.35); roar = bump(t, 0.50, 0.62, 0.82, 0.95); trem = sin(TAU * 12 * t) * roar; P = {}
        P['body'] = (-5 * roar, 0, 0); P['body_loc'] = (0, 0.05 * roar, -0.25 * (1 - u) + 0.04 * roar); legs(rig, P, LG)
        P['neck'] = (14 * (1 - u) - 26 * roar, 0, 6 * (1 - u) + 2 * trem); P['head'] = (10 * (1 - u) - 12 * roar + trem, 0, 3 * trem); P['jaw'] = (4 + 46 * roar, 0, 0)
        lids(P, sstep((t - 0.05) / 0.2)); P['tail'] = (10 * roar, 0, 20 * sin(TAU * 2 * t) * u); return P
    def walk(ph):
        a = TAU * ph; P = {}; P['body'] = (1.5 * sin(2 * a), 2 * sin(a), 3 * sin(a)); P['body_loc'] = (0.04 * sin(a), 0, 0.03 * cos(2 * a)); P['rear'] = (0, -3 * sin(a), -5 * sin(a))
        legs(rig, P, LG, ph, stance=0.7, half=0.35, lift=0.2); P['tail'] = (0, 0, 10 * sin(a - 1)); P['neck'] = (-6 + 3 * sin(2 * a), 0, -4 * sin(a)); P['head'] = (4, 0, -5 * sin(a - 0.5))
        P['jaw'] = (8 + 4 * sin(2 * a), 0, 0); lids(P, 1.0); return P
    return [('idle', 146, idle, True), ('wake', 50, wake, False), ('walk', 42, walk, True)]

# =============================================================== the floaters and the hanging one
def lighteater(rig):
    def idle(ph):
        a = TAU * ph; p = sin(2 * a); P = {}; P['body_loc'] = (0, 0, 0.06 * sin(a)); P['body_scl'] = (1 + 0.03 * p, 1 - 0.02 * p, 1 + 0.03 * p)
        P['jaw'] = (6 + 5 * p, 0, 0); P['brow'] = (-3 * sin(a + 1), 0, 0); P['tongue'] = (6 * sin(2 * a - 1), 0, 8 * sin(a))
        for i in range(8): tent(rig, P, 'tent%d' % i, 6 * sin(a - i * 0.785) + 3 * sin(2 * a - i * 1.3), 8 * sin(a - i * 0.785 + 1.2))
        return P
    def move(ph):   # swims like a jellyfish: the skirt flares and sweeps shut in a ring
        a = TAU * ph; P = {}; P['body'] = (8 + 3 * sin(a), 0, 0); P['body_loc'] = (0, 0, 0.08 * sin(a - 1.2)); P['jaw'] = (12, 0, 0); P['tongue'] = (8 * sin(a), 0, 0)
        for i in range(8): tent(rig, P, 'tent%d' % i, 22 * sin(a - i * 0.25), 5 * sin(a - i * 0.785))
        return P
    def eat(t):
        o = bump(t, 0.05, 0.25, 0.70, 0.95); P = {}; P['body_loc'] = (0, -0.25 * o, 0); P['body_scl'] = (1 + 0.12 * o, 1 + 0.08 * o, 1 + 0.12 * o)
        P['jaw'] = (6 + 58 * o, 0, 0); P['brow'] = (-26 * o, 0, 0); P['tongue'] = (-30 * o, 0, 10 * sin(TAU * 3 * t) * o)
        for i in range(8): tent(rig, P, 'tent%d' % i, -20 * o + 5 * sin(TAU * 4 * t - i) * o, 0)
        return P
    return [('idle', 74, idle, True), ('move', 42, move, True), ('eat', 29, eat, False)]

def drifter(rig):
    def float_(ph):
        a = TAU * ph; p = sin(2 * a); P = {}; P['bell'] = (3 * sin(a), 3 * cos(a), 0); P['bell_loc'] = (0, 0, 0.12 * sin(2 * a - 1.3) + 0.03 * sin(a)); P['bell_scl'] = (1 + 0.08 * p, 1 - 0.10 * p, 1 + 0.08 * p)
        for i in range(9): tent(rig, P, 'tent%d' % i, 10 * sin(2 * a - 1.6 - i * 0.3) + 4 * sin(a - i * 0.7), 6 * sin(a - i * 0.7))   # the threads trail the bell's pulse
        return P
    return [('float', 98, float_, True)]

def hanger(rig):   # hangs, turns slowly; then the whole sack swings at you and the arms close
    def idle(ph):
        a = TAU * ph; P = {}; P['rope'] = (2.2 * sin(a), 1.6 * sin(a + 1.3), 3 * sin(a)); P['body'] = (1.6 * sin(a - 0.7), 1.2 * sin(a + 0.6), 4 * sin(a - 0.5)); P['lower'] = (1.2 * sin(a - 1.3), 0, 3 * sin(a - 1.1))
        P['head'] = (3 + 4 * sin(2 * a), 0, 6 * sin(a - 1.6)); P['arm.L'] = (3 * sin(a - 1.5), 2 * sin(a), 0); P['arm.R'] = (3 * sin(a - 1.9), 2 * sin(a + 0.4), 0)
        P['claw.L'] = (4 * sin(a - 2.2) + 10 * bump(ph, 0.55, 0.58, 0.62, 0.70), 0, 0); P['claw.R'] = (4 * sin(a - 2.6) + 10 * bump(ph, 0.20, 0.23, 0.27, 0.35), 0, 0); return P
    def drop(t):   # the sack swings at you, arms thrown wide and level
        g = back(t / 0.55); P = {}; P['rope'] = (-16 * g, 0, 0); P['body'] = (-10 * g, 0, 0); P['lower'] = (-6 * g, 0, 0); P['head'] = (-25 * g, 0, 0)
        P['arm.L'] = (-58 * g, -24 * g, 0); P['arm.R'] = (-58 * g, 24 * g, 0); P['claw.L'] = (-20 * g, 0, 0); P['claw.R'] = (-20 * g, 0, 0); return P
    def grab(ph):   # holding on: the arms close and it shakes
        a = TAU * ph; P = {}; P['rope'] = (-16 + 3 * sin(a), 2 * sin(2 * a), 0); P['body'] = (-10 + 4 * sin(a + 0.5), 0, 5 * sin(2 * a)); P['lower'] = (-6, 0, 6 * sin(2 * a + 0.4)); P['head'] = (-25 + 6 * sin(2 * a), 0, 10 * sin(a))
        P['arm.L'] = (-62 + 5 * sin(2 * a), 10 + 4 * sin(2 * a), 0); P['arm.R'] = (-62 + 5 * sin(2 * a + 1), -10 - 4 * sin(2 * a + 1), 0); P['claw.L'] = (-55 + 6 * sin(4 * a), 0, 0); P['claw.R'] = (-55 + 6 * sin(4 * a + 1), 0, 0); return P
    return [('idle', 146, idle, True), ('drop', 14, drop, False), ('grab', 18, grab, True)]

# =============================================================== the disguised ones: same bone-local pose parameters as before, re-timed
def mimic(rig):
    def pose(lid, folds, sw=None, lift=None, bob=0.0, fwd=0.0, tilt=0.0):
        f0 = sum(folds) / 6.0; d = {'lid': {'rot': (-lid, 0, 0)}, 'body': {'loc': (0, bob + 0.1 * (1 - f0), fwd), 'rot': (tilt, 0, 0)}}; i = 0
        for sg in ('L', 'R'):
            for k in range(3):
                f = folds[i]; d['leg.%s%d' % (sg, k)] = {'rot': (38 * f - 14 * (1 - f) + (lift[i] if lift else 0.0) * 12, 0, (sw[i] if sw else 0.0) * 22 * (1 - f))}; d['shin.%s%d' % (sg, k)] = {'rot': (-15 * f, 0, 0)}; i += 1
        return d
    SG = (1, -1, 1, -1, 1, -1)   # the two alternating tripods
    def idle(ph):   # a chest. Almost. Once in a while the lid lifts a finger's width
        return pose(0.8 * sin(TAU * ph) + 7 * bump(ph, 0.62, 0.66, 0.72, 0.78), [1.0] * 6, bob=0.004 * sin(2 * TAU * ph))
    def reveal(t):
        return pose(102 * back(t / 0.45), [1 - sstep((t - 0.10 - 0.05 * i) / 0.40) for i in range(6)], bob=0.06 * bump(t, 0.30, 0.50, 0.60, 0.90), tilt=-8 * bump(t, 0.25, 0.45, 0.60, 0.95))
    def run(ph):
        a = TAU * ph; return pose(100 + 12 * sin(2 * a), [0.0] * 6, sw=[s * cos(a) for s in SG], lift=[max(0.0, s * sin(a)) for s in SG], bob=0.015 * abs(sin(a)), tilt=3 * sin(a))
    def bite(t):
        return pose(104 + 18 * bump(t, 0.0, 0.15, 0.20, 0.30) - 98 * bump(t, 0.28, 0.38, 0.60, 0.85), [0.0] * 6, fwd=0.16 * bump(t, 0.25, 0.38, 0.50, 0.80), bob=0.02 * bump(t, 0.25, 0.38, 0.5, 0.8))
    return [('idle', 98, idle, True), ('reveal', 14, reveal, False), ('run', 18, run, True), ('bite', 13, bite, False)]

def stack(rig):
    def pose(ap, lid, fwd, tilt=0.0, roll=0.0, ar=(0.0, 0.0), lg=(0.0, 0.0, 0.0, 0.0), bob=0.0):
        sc = max(0.05, ap); d = {'crate': {'loc': (0, bob, fwd), 'rot': (tilt, 0, roll)}, 'lid': {'rot': (-lid, 0, 0)}}
        d['arm.L'] = {'scale': (sc, sc, sc), 'rot': (ar[0], 0, -30 * (1 - min(1.0, ap)))}; d['arm.R'] = {'scale': (sc, sc, sc), 'rot': (ar[1], 0, 30 * (1 - min(1.0, ap)))}
        for i in range(4): d['leg%d' % i] = {'scale': (sc, sc, sc), 'rot': (lg[i], 0, 0)}
        return d
    def idle(ph):   # a pile of salvage. It shivers twice a loop
        sh = sin(TAU * 6 * ph) * (bump(ph, 0.40, 0.42, 0.48, 0.52) + 0.5 * bump(ph, 0.84, 0.86, 0.89, 0.92)); return pose(0.0, 2 * abs(sh), 0.0, roll=1.5 * sh)
    def reveal(t):
        ap = clamp(back((t - 0.05) / 0.30), 0.0, 1.15); fl = sin(TAU * 2 * t) * ap * (1 - t)
        return pose(ap, 55 * clamp(back(t / 0.30), 0.0, 1.2), 0.35 * sstep(t / 0.30), tilt=-8 * min(1.0, ap) + 6 * bump(t, 0.30, 0.40, 0.50, 0.70), ar=(-30 * fl, 30 * fl))
    def run(ph):
        a = TAU * ph; p = cos(a)
        return pose(1.0, 50 + 14 * sin(2 * a), 0.35 + 0.06 * abs(sin(a)), tilt=-10 + 4 * p + 2 * sin(2 * a), roll=6 * sin(a), ar=(-40 * p - 15, 40 * p - 15), lg=(30 * p, -30 * p, -30 * p, 30 * p), bob=0.03 * abs(sin(a)))
    return [('idle', 98, idle, True), ('reveal', 26, reveal, False), ('run', 22, run, True)]

def burrower(rig):
    def pose(th, ta, clench=0.0, sweep=0.0, hz=0.0):   # th / ta: how far the head / the arms are out of the floor
        d = {'head': {'loc': (0, 0.55 * th, 0), 'rot': (0, 0, hz)}}
        for s, sg in ((1, 'L'), (-1, 'R')):
            d['upperarm.' + sg] = {'loc': (0, 1.248 * ta, 0), 'rot': (0, s * (-10 + sweep * 40), 0)}; d['forearm.' + sg] = {'rot': (clench * 20, s * sweep * -25, 0)}; d['hand.' + sg] = {'rot': (clench * 45, 0, s * clench * -20)}
        return d
    def idle(ph):   # under the floor: only the mound, and now and then it shudders
        r = 0.02 * bump(ph, 0.40, 0.45, 0.55, 0.60) * (0.5 + 0.5 * sin(TAU * 12 * ph)); return pose(r, 0.0)
    def surface(t):
        return pose(1.12 * back(t / 0.5) if t < 0.5 else 1.12 - 0.12 * sstep((t - 0.5) / 0.3), clamp(back((t - 0.12) / 0.5), 0.0, 1.1), sweep=0.25 * bump(t, 0.3, 0.5, 0.6, 0.9), hz=6 * sin(TAU * 3 * t) * (1 - t))
    def grab(ph):
        a = TAU * ph; return pose(1 + 0.04 * sin(2 * a), 1.0, clench=0.75 + 0.25 * sin(2 * a), sweep=0.95 + 0.08 * sin(a), hz=5 * sin(a))
    def sink(t):
        return pose(1 - sstep((t - 0.2) / 0.7), 1 - sstep(t / 0.6), clench=0.5 * (1 - t), sweep=0.5 * (1 - sstep(t / 0.5)))
    return [('idle', 74, idle, True), ('surface', 15, surface, False), ('grab', 22, grab, True), ('sink', 18, sink, False)]

def swarm(rig):
    def pose(T, amp, sq=0.0):   # sq: 0 = spread, 1 = balled tight
        k = amp * (1 - 0.75 * sq); sc = 1 - 0.3 * sq
        return {'a': {'loc': (k * sin(T) + 0.3 * k * sin(3 * T + 1), k * cos(2 * T) + 0.3 * k * sin(3 * T + 2), 0.6 * k * sin(2 * T)), 'scale': (sc, sc, sc)},
                'b': {'loc': (k * cos(T + 2) + 0.3 * k * sin(2 * T), k * sin(2 * T + 1), 0.6 * k * cos(T)), 'scale': (sc, sc, sc)},
                'c': {'loc': (k * sin(2 * T + 1) + 0.3 * k * cos(T), k * cos(T + 3), 0.6 * k * sin(3 * T + 2)), 'scale': (sc, sc, sc)},
                'root': {'loc': (0, 0.05 * sin(T), 0)}}
    def idle(ph): return pose(TAU * ph, 0.13)
    def attack(ph): return pose(TAU * 2 * ph, 0.24, sq=0.5 + 0.5 * sin(TAU * 3 * ph))   # balls up and bursts three times a loop
    return [('idle', 74, idle, True), ('attack', 38, attack, True)]

KINDS = {'echo': echo, 'twin': twin, 'warden': warden, 'window': window, 'mourner': mourner, 'collector': collector, 'hound': hound, 'crawler': crawler, 'sleeper': sleeper,
         'lighteater': lighteater, 'drifter': drifter, 'hanger': hanger, 'mimic': mimic, 'stack': stack, 'burrower': burrower, 'swarm': swarm}

def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'dead_air_assets.blend'))
    exec(open(os.path.join(HERE, 'da_helpers.py')).read(), globals())
    import da_helpers as H
    H.show_all()
    want = [a for a in ARGS if a in KINDS] or list(KINDS)
    for kind in want:
        arm = bpy.data.objects[kind + '_rig']; rig = Rig(arm); clips = KINDS[kind](rig); C = 'CR_' + kind
        ad = arm.animation_data or arm.animation_data_create(); ad.action = None
        old = {}
        for tr in list(ad.nla_tracks):
            for st in tr.strips:
                if st.action: old[tr.name] = st.action
            ad.nla_tracks.remove(tr)
        for a in old.values():
            try: bpy.data.actions.remove(a)
            except Exception: pass
        missing = set(old) - set(c[0] for c in clips)
        if missing: log('!! %s: old clips not re-authored: %s' % (kind, sorted(missing)))
        def reset():
            for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        for name, last, fn, loop in clips:
            act = bpy.data.actions.new(kind + '_' + name); ad.action = act
            try:
                if hasattr(act, 'slots'): ad.action_slot = act.slots.new(id_type='OBJECT', name=arm.name) if len(act.slots) == 0 else act.slots[0]
            except Exception as e: log('slot warn %s' % e)
            reset(); prev = {}
            for f in range(1, last + 1):
                P = fn((f - 1) / float(last - 1))
                for pb in arm.pose.bones:
                    n = pb.name; r = P.get(n)
                    if isinstance(r, dict):
                        q = Euler([math.radians(v) for v in r.get('rot', (0, 0, 0))], 'XYZ').to_quaternion(); pb.location = r.get('loc', (0, 0, 0)); pb.scale = r.get('scale', (1, 1, 1))
                    else:
                        q = (rig.RINV[n] @ rig.D(P, n) @ rig.REST[n]).to_quaternion(); pb.location = rig.RINV[n] @ Vector(P.get(n + '_loc', (0, 0, 0))); pb.scale = P.get(n + '_scl', (1, 1, 1))
                    if n in prev and prev[n].dot(q) < 0: q.negate()
                    prev[n] = q.copy(); pb.rotation_quaternion = q
                    pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
            try: act.use_frame_range = True; act.frame_start = 1; act.frame_end = last; act.use_cyclic = loop
            except Exception: pass
            ad.action = None; tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.name = name
        reset(); log('%s clips: %s' % (kind, ' '.join('%s:%d' % (c[0], c[1]) for c in clips)))
        for name, last, fn, loop in clips:   # previews: four frames through each clip
            for i, fr in enumerate(sorted(set(max(1, int(round(1 + (last - 1) * k))) for k in (0.0, 0.3, 0.55, 0.85)))):
                try: H.preview(C, 'a9_%s_%s_%d' % (kind, name, i), track=name, frame=fr, size=300, azim=55, elev=12)
                except Exception: log('preview FAIL %s %s %s' % (kind, name, traceback.format_exc()[-300:]))
        if 'noexport' not in ARGS: log('export %s' % (H.export(C, 'creatures/%s.glb' % kind),))
    if 'noexport' not in ARGS: H.finish_all()
    log('DONE')

try: main()
except Exception: log('FAIL ' + traceback.format_exc())
