# DEAD AIR player animations v6 - every crew clip re-authored, baked one key per frame.
# v4's clips were a handful of hand keys in bone-local eulers that assumed the wrong bone axes (the "bob" moved the
# hips forward and back, the crouch did not lower the body, the crawl lay on its back) and the feet were not planted.
# Here each pose is written in CHARACTER axes (X = left, -Y = forward, Z = up; angles in degrees, each bone relative
# to its parent as if the parent were unposed) and converted through the bone's rest matrix. Legs are solved with
# two-bone IK from a foot path, so the feet stay on the ground while the hips bob, sway, turn and drop.
# Same clip names and frame ranges as before, plus 'crouchidle' and 'carryidle'. Headless:
#   blender --background --python anim_player_v6.py -- [noexport]
import bpy, math, os, sys, traceback
from mathutils import Matrix, Vector
ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
HERE = os.path.join(ROOT, 'blender', 'da_scripts')
LOG = os.path.join(HERE, 'anim_player_v6_log.txt')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
open(LOG, 'w').close()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(str(s) + '\n')
    print(s)

pi = math.pi; sin = math.sin; cos = math.cos
L_T, L_S, HIP_Z, ANK_Z = 0.456, 0.414, 0.95, 0.08   # thigh, shin, hip-joint height, ankle height (from the rest pose)
L0 = L_T + L_S
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def sstep(x): x = clamp(x); return x * x * (3 - 2 * x)
def bump(t, a, b, c, d): return sstep((t - a) / (b - a)) * (1 - sstep((t - c) / (d - c)))
def back(x):   # ease out with a little overshoot
    x = clamp(x) - 1; return 1 + 2.70158 * x ** 3 + 1.70158 * x ** 2
def lerp3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def leg(P, sg, fwd, up, pitch, hx=0.0, hy=0.0, hz=0.0, hip=(0, 0, 0), toe=0.0):
    """Plant the ankle `fwd` metres ahead of its rest spot and `up` above the floor, sole pitched `pitch` (toe up +).
    hx/hy/hz: hips offset in metres (left, back, up); hip: the hips' own rotation, which the leg has to undo."""
    down = (HIP_Z + hz) - (ANK_Z + up); f = fwd + hy
    d = clamp(math.hypot(f, down), 0.25, L0 * 0.9985)
    al = math.atan2(f, down)
    A = math.acos(clamp((L_T * L_T + d * d - L_S * L_S) / (2 * L_T * d), -1, 1))
    K = pi - math.acos(clamp((L_T * L_T + L_S * L_S - d * d) / (2 * L_T * L_S), -1, 1))
    th = math.degrees(al + A); kn = math.degrees(K)
    ry = -math.degrees(math.atan2(-hx, down))
    P['thigh.' + sg] = (-th - hip[0], ry - hip[1], 0)
    P['shin.' + sg] = (kn, 0, 0)
    P['foot.' + sg] = (-pitch + th - kn, -ry, toe if sg == 'L' else -toe)

def foot_path(ph, stance, half, lift, strike=16.0, off=32.0):
    """one foot through a stride: forward offset, height, sole pitch"""
    ph %= 1.0
    if ph < stance:
        s = ph / stance
        return half * (1 - 2 * s), 0.045 * sstep((s - 0.7) / 0.3), strike * max(0.0, 1 - s / 0.18) - off * sstep((s - 0.62) / 0.38)
    s = (ph - stance) / (1 - stance)
    return half * (-1 + 2 * sstep(s)), 0.045 * (1 - s) + lift * sin(pi * s), -off * (1 - sstep(s / 0.5)) + strike * sstep((s - 0.5) / 0.5)

def torch(P, sway=0.0, lean=0.0):
    """right arm carrying the flashlight low and level; `lean` = how far the torso is pitched forward"""
    P['upperarm.R'] = (10 - lean * 0.9 + sway, 5, 0); P['forearm.R'] = (-40 + sway * 0.4, 0, 0); P['hand.R'] = (33 - lean * 0.1 - sway * 1.4, 0, 0)

def gait(ph, half, stance, lift, drop, bob, bob_ph, sway, yaw, roll, lean, arm, elbow, strike=16.0, off=32.0, hold=True, hy=0.0, hip_rx=0.0):
    a = 2 * pi * ph; P = {}
    hz = -drop + bob * cos(4 * pi * (ph - bob_ph))
    hx = sway * sin(2 * pi * (ph - 0.05))            # over the left foot while it carries the weight
    hip = (hip_rx, -roll * sin(2 * pi * (ph - 0.05)), -yaw * cos(a))   # swing-side hip drops, stride-side hip leads
    P['hips'] = hip; P['hips_loc'] = (hx, hy, hz)
    leg(P, 'L', *foot_path(ph, stance, half, lift, strike, off), hx=hx, hy=hy, hz=hz, hip=hip, toe=4)
    leg(P, 'R', *foot_path(ph + 0.5, stance, half, lift, strike, off), hx=hx, hy=hy, hz=hz, hip=hip, toe=4)
    P['spine'] = (lean * 0.4, -hip[1] * 0.6, -hip[2] * 0.7)
    P['chest'] = (lean * 0.6, -hip[1] * 0.4, -hip[2] * 0.3 + yaw * 0.8 * cos(a))   # shoulders turn against the hips
    P['neck'] = (-lean * 0.35, 0, -yaw * 0.4 * cos(a)); P['head'] = (-lean * 0.5, 0, -yaw * 0.4 * cos(a))
    sw = cos(a - 0.3)                                # arms trail the legs a touch
    P['upperarm.L'] = (arm * sw, -5, 0); P['forearm.L'] = (-(elbow + 14 * max(0.0, -sw)), 0, 0); P['hand.L'] = (-8, 0, 0)
    if hold: torch(P, sway=-arm * 0.3 * sw, lean=lean)
    else: P['upperarm.R'] = (-arm * sw, 5, 0); P['forearm.R'] = (-(elbow + 14 * max(0.0, sw)), 0, 0); P['hand.R'] = (-8, 0, 0)
    return P

def walk(ph): return gait(ph, half=0.30, stance=0.60, lift=0.09, drop=0.045, bob=0.018, bob_ph=0.30, sway=0.022, yaw=6, roll=2.5, lean=5, arm=24, elbow=16)
def run(ph):
    P = gait(ph, half=0.36, stance=0.36, lift=0.30, drop=0.095, bob=0.035, bob_ph=0.43, sway=0.012, yaw=10, roll=3, lean=15, arm=40, elbow=78, strike=4, off=46, hold=False)
    P['forearm.R'] = (P['forearm.R'][0], 0, 0); P['hand.R'] = (20, 0, 0)   # torch pumps with the arm
    return P
def crouch(ph):
    P = gait(ph, half=0.21, stance=0.62, lift=0.08, drop=0.36, bob=0.012, bob_ph=0.30, sway=0.03, yaw=6, roll=2, lean=30, arm=6, elbow=50, strike=8, off=20, hy=0.07, hip_rx=16)
    P['upperarm.L'] = (-38 + P['upperarm.L'][0], -18, 0); P['neck'] = (-14, 0, P['neck'][2]); P['head'] = (-24, 0, P['head'][2])
    torch(P, lean=46); P['upperarm.R'] = (-44, 8, 0); P['forearm.R'] = (-42, 0, 0); P['hand.R'] = (40, 0, 0)
    return P
def crouchidle(ph):
    br = sin(4 * pi * ph); P = {}; hz = -0.37 - 0.004 * br; hip = (16, 0, 0)
    P['hips'] = hip; P['hips_loc'] = (0, 0.07, hz)
    leg(P, 'L', 0.10, 0, 0, hy=0.07, hz=hz, hip=hip, toe=6); leg(P, 'R', -0.12, 0.03, -22, hy=0.07, hz=hz, hip=hip, toe=6)
    P['spine'] = (12 + 0.8 * br, 0, 0); P['chest'] = (18 + br, 0, 0); P['chest_scale'] = 1 + 0.012 * br
    P['neck'] = (-14, 0, 4 * sin(2 * pi * ph)); P['head'] = (-24, 0, 10 * sin(2 * pi * ph))
    P['upperarm.L'] = (-40, -18, 0); P['forearm.L'] = (-52, 0, 0); P['hand.L'] = (-8, 0, 0)
    P['upperarm.R'] = (-44, 8, 0); P['forearm.R'] = (-42, 0, 0); P['hand.R'] = (40, 0, 0)
    return P
def hold_arms(P, bounce=0.0):
    for sg, s in (('L', -1), ('R', 1)):
        P['upperarm.' + sg] = (-34 + bounce, 9 * s, 0); P['forearm.' + sg] = (-66 - bounce, 0, -14 * s); P['hand.' + sg] = (-12, 0, 0)
def carry(ph):
    P = gait(ph, half=0.25, stance=0.64, lift=0.07, drop=0.075, bob=0.022, bob_ph=0.30, sway=0.03, yaw=4, roll=3, lean=-7, arm=0, elbow=0, strike=10, off=24)
    hold_arms(P, bounce=2.5 * cos(4 * pi * ph)); P['head'] = (6, 0, P['head'][2]); return P
def carryidle(ph):
    br = sin(4 * pi * ph); P = {}; hz = -0.07 - 0.003 * br
    P['hips'] = (0, 0, 0); P['hips_loc'] = (0, 0, hz); leg(P, 'L', 0.05, 0, 0, hz=hz, toe=8); leg(P, 'R', -0.05, 0, 0, hz=hz, toe=8)
    P['spine'] = (-3 + 0.6 * br, 0, 0); P['chest'] = (-4 + br, 0, 0); P['chest_scale'] = 1 + 0.012 * br; P['head'] = (6, 0, 0)
    hold_arms(P, bounce=0.8 * br); return P
def stand(P, hx=0.0, hz=-0.014, hip=(0, 0, 0)):
    P['hips'] = hip; P['hips_loc'] = (hx, 0, hz)
    leg(P, 'L', 0.02, 0, 0, hx=hx, hz=hz, hip=hip, toe=8); leg(P, 'R', -0.02, 0, 0, hx=hx, hz=hz, hip=hip, toe=8)
def idle(ph):
    br = sin(4 * pi * ph); sh = sin(2 * pi * ph); lk = bump(ph, 0.20, 0.29, 0.40, 0.49) - bump(ph, 0.60, 0.68, 0.80, 0.88); P = {}
    stand(P, hx=0.02 * sh, hz=-0.014 - 0.004 * abs(sh) - 0.002 * br, hip=(0, -2.2 * sh, 1.5 * sh))   # weight drifts from foot to foot
    P['spine'] = (1 + 0.8 * br, 1.4 * sh, -1.2 * sh); P['chest'] = (1.2 * br, 0.8 * sh, 2 * lk); P['chest_scale'] = 1 + 0.014 * br
    P['neck'] = (-1, 0, 8 * lk); P['head'] = (-1 + 2 * abs(lk), -1.5 * lk, 17 * lk)
    P['upperarm.L'] = (2 + 1.5 * br, -5 - br, 0); P['forearm.L'] = (-12 - 2 * br, 0, 0); P['hand.L'] = (-8, 0, 0)
    torch(P, sway=1.2 * br + 4 * lk); return P
def point(t):
    w = back((t - 0.08) / 0.24) if t < 0.72 else 1 - sstep((t - 0.72) / 0.28); ant = bump(t, 0.0, 0.05, 0.08, 0.18); P = {}
    stand(P); P['spine'] = (1, 0, 2 * w); P['chest'] = (3 * w - 2 * ant, 0, 6 * w - 3 * ant); P['neck'] = (0, 0, -3 * w); P['head'] = (-1, 0, -4 * w)
    P['upperarm.L'] = (2 + 6 * w, -5, 0); P['forearm.L'] = (-12, 0, 0); P['hand.L'] = (-8, 0, 0)
    P['upperarm.R'] = lerp3((10 + 9 * ant, 5, 0), (-87, 6, 0), w); P['forearm.R'] = lerp3((-40, 0, 0), (-5, 0, 0), w); P['hand.R'] = lerp3((33, 0, 0), (0, 0, 0), w)
    return P
def wave(t):
    w = back((t - 0.04) / 0.22) if t < 0.8 else 1 - sstep((t - 0.8) / 0.2); sw = sin(2 * pi * 2.5 * (t - 0.2) / 0.6) * bump(t, 0.16, 0.26, 0.76, 0.86); P = {}
    stand(P, hx=-0.012 * w); P['spine'] = (1, -3 * w, 0); P['chest'] = (0, -2 * w, 3 * w); P['neck'] = (0, 3 * w, 0); P['head'] = (-2 * w, 4 * w + 3 * sw, 6 * w)
    P['upperarm.L'] = lerp3((2, -5, 0), (-12, -148, 0), w); P['forearm.L'] = (-12 - 14 * w, 30 * sw, 0); P['hand.L'] = (-8 + 8 * w, 16 * sw, 0)
    torch(P); return P
def crawl(ph):   # downed: dragging along face down, opposite arm and knee
    s = sin(2 * pi * ph); c = cos(2 * pi * ph); P = {}
    P['hips'] = (84, 6 * s, 5 * c); P['hips_loc'] = (0.02 * s, 0, -(HIP_Z - 0.17) + 0.012 * abs(s))
    P['spine'] = (-6, 0, -4 * c); P['chest'] = (-10, 0, -4 * c); P['neck'] = (-18, 0, 0); P['head'] = (-34, 0, 8 * s)
    for sg, k, o in (('L', s, -1), ('R', -s, 1)):   # k = +1 when this arm is reaching
        P['upperarm.' + sg] = (-(150 + 22 * k), 24 * o, 0); P['forearm.' + sg] = (-(50 - 35 * k), 0, 0); P['hand.' + sg] = (-10, 0, 0)

        P['thigh.' + sg] = (-(8 + 16 * max(0.0, -k)), (10 + 12 * max(0.0, -k)) * o, 0); P['shin.' + sg] = (24 + 34 * max(0.0, -k), 0, 0); P['foot.' + sg] = (38, 0, 0)
    return P
def dead(t):
    P = {'hips': (-86, 0, 18), 'hips_loc': (0, 0, -(HIP_Z - 0.15)), 'spine': (4, 0, -8), 'chest': (3, 0, -4), 'neck': (4, 0, 14), 'head': (8, 0, 30)}
    P['upperarm.L'] = (0, -76, 0); P['forearm.L'] = (0, -38, 0); P['hand.L'] = (0, -10, 0)
    P['upperarm.R'] = (-4, 34, 0); P['forearm.R'] = (0, 58, 0); P['hand.R'] = (0, 12, 0)
    P['thigh.L'] = (-5, -14, 0); P['shin.L'] = (10, 0, 0); P['foot.L'] = (28, 0, 18)
    P['thigh.R'] = (-30, 12, 0); P['shin.R'] = (60, 0, 0); P['foot.R'] = (30, 0, -14)
    return P

CLIPS = [('idle', 145, idle, True), ('walk', 25, walk, True), ('run', 17, run, True), ('crouch', 33, crouch, True), ('crouchidle', 97, crouchidle, True),
         ('carry', 25, carry, True), ('carryidle', 97, carryidle, True), ('crawl', 49, crawl, True), ('dead', 2, dead, False), ('point', 28, point, False), ('wave', 31, wave, False)]

def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'dead_air_assets.blend'))
    exec(open(os.path.join(HERE, 'da_helpers.py')).read(), globals())
    import da_helpers as H
    H.show_all()
    C = 'PLAYER'; arm = bpy.data.objects['player_rig']
    REST = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
    RINV = {k: v.inverted() for k, v in REST.items()}
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
    names = set(c[0] for c in CLIPS)
    for a in list(bpy.data.actions):
        if a.name.split('.')[0] in names: bpy.data.actions.remove(a)
    R = lambda ax, d: Matrix.Rotation(math.radians(d), 3, ax)
    def reset():
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for name, last, fn, loop in CLIPS:
        act = bpy.data.actions.new(name); ad.action = act
        try:
            if hasattr(act, 'slots'):
                ad.action_slot = act.slots.new(id_type='OBJECT', name=arm.name) if len(act.slots) == 0 else act.slots[0]
        except Exception as e: log('slot warn %s' % e)
        reset(); prev = {}
        for f in range(1, last + 1):
            P = fn((f - 1) / float(last - 1))
            for pb in arm.pose.bones:
                r = P.get(pb.name, (0, 0, 0))
                q = (RINV[pb.name] @ (R('Z', r[2]) @ R('Y', r[1]) @ R('X', r[0])) @ REST[pb.name]).to_quaternion()
                if pb.name in prev and prev[pb.name].dot(q) < 0: q.negate()
                prev[pb.name] = q.copy(); pb.rotation_quaternion = q
                pb.location = RINV['hips'] @ Vector(P.get('hips_loc', (0, 0, 0))) if pb.name == 'hips' else (0, 0, 0)
                s = P.get('chest_scale', 1.0) if pb.name == 'chest' else 1.0; pb.scale = (s, 1, s)
                pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
        try: act.use_frame_range = True; act.frame_start = 1; act.frame_end = last; act.use_cyclic = loop
        except Exception: pass
        ad.action = None
        tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.name = name
        reset(); log('clip %s frames 1-%d' % (name, last))

    # previews: a strip of frames per clip, seen from the side and three-quarter
    show = set(('Body', 'Flashlight', 'Hair_Buzz', 'Pack_Standard'))
    pobjs = [o for o in bpy.data.objects if o.type == 'MESH' and any(c.name == C for c in o.users_collection)]
    for o in pobjs: o.hide_render = o.name not in show
    shots = [('walk', (1, 4, 7, 10, 13, 16, 19, 22), 90), ('run', (1, 3, 5, 7, 9, 11, 13, 15), 90), ('crouch', (1, 9, 17, 25), 90), ('carry', (1, 7, 13, 19), 60),
             ('crawl', (1, 13, 25, 37), 90), ('idle', (1, 40, 100), 30), ('crouchidle', (1,), 60), ('carryidle', (1,), 40), ('dead', (1,), 40), ('point', (1, 4, 9, 16), 40), ('wave', (1, 8, 12, 16), 20)]
    for nm, frames, az in shots:
        for fr in frames:
            try: H.preview(C, 'a6_%s_%02d' % (nm, fr), track=nm, frame=fr, size=384, azim=az, elev=8, dist=3.6, target=(0, 0, 0.9))
            except Exception: log('preview FAIL %s %s' % (nm, traceback.format_exc()[-300:]))
    for o in pobjs: o.hide_render = False
    if 'noexport' not in ARGS:
        log('export %s' % (H.export(C, 'player/player.glb'),))
        H.finish_all()
    log('DONE')

try: main()
except Exception: log('FAIL ' + traceback.format_exc())
