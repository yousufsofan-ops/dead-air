# DEAD AIR level kit, props C: sofa, mannequin, kiosk, tv_camera, winch, telescope, turnstile, bench, forklift, gun_rack, stove, fuel_cask
# FRONT faces -Y, BACK (+Y) goes against the wall, origin = footprint centre on the floor.
from kit_lib import *
from cr_lib import hand
from mathutils import Euler, Matrix

FOOT = {'sofa': (1.9, 0.85, 0.8), 'mannequin': (0.5, 0.45, 1.8), 'kiosk': (1.6, 1.0, 2.2), 'tv_camera': (0.8, 0.8, 1.75), 'winch': (1.2, 0.9, 1.05), 'telescope': (0.9, 0.9, 1.75),
        'turnstile': (1.1, 0.55, 1.05), 'bench': (1.8, 0.6, 0.85), 'forklift': (1.2, 2.3, 2.05), 'gun_rack': (1.2, 0.5, 1.85), 'stove': (0.7, 0.65, 1.6), 'fuel_cask': (0.95, 0.95, 1.45)}
R = math.radians
W = 'k_white'; D = 'k_dmetal'

# ------------------------------------------------------------------ helpers (local to this module)
class G:
    """group transform: everything drawn inside the with-block is rotated (degrees XYZ, or a 3x3 mat) about piv, then moved by loc"""
    def __init__(s, p, rot=(0, 0, 0), loc=(0, 0, 0), piv=(0, 0, 0), mat=None):
        s.p = p; s.loc = loc; s.piv = piv; s.mat = mat if mat is not None else (Euler([R(a) for a in rot]).to_matrix() if any(rot) else None)
    def __enter__(s): s.old = set(s.p.bm.verts); return s
    def __exit__(s, *a):
        vs = [v for v in s.p.bm.verts if v not in s.old]
        if s.mat is not None: bmesh.ops.rotate(s.p.bm, cent=s.piv, matrix=s.mat, verts=vs)
        if any(s.loc): bmesh.ops.translate(s.p.bm, vec=Vector(s.loc), verts=vs)

def sw(p, pts, m, n=8, caps=(0.0, 0.0), sq=2.0, up=None):
    """sweep through [(point, ra, rb)]"""
    return p.sweep([(a, ra, rb, None) for a, ra, rb in pts], m, n=n, sq=sq, caps=caps, up=up)

AX = {'x': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 'y': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), 'z': ((1, 0, 0), (0, 1, 0), (0, 0, 1))}
def torus(p, c, Rr, r, m, axis='z', seg=12, n=6, a0=0.0, a1=360.0):
    """ring (or an arc a0..a1 degrees, capped) of tube radius r round `axis` at c"""
    ex, ey, ez = [Vector(v) for v in AX[axis]]; c = Vector(c); full = abs(a1 - a0) > 359.9; k = seg if full else seg + 1; loops = []
    for i in range(k):
        a = R(a0 + (a1 - a0) * i / seg); d = ex * math.cos(a) + ey * math.sin(a)
        loops.append([p.bm.verts.new(c + d * (Rr + r * math.cos(2 * math.pi * j / n)) + ez * (r * math.sin(2 * math.pi * j / n))) for j in range(n)])
    fs = []
    for i in range(k if full else k - 1):
        a = loops[i]; b = loops[(i + 1) % k]
        fs += [p.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for j in range(n)]
    if not full: fs += [p.bm.faces.new(loops[0]), p.bm.faces.new(loops[-1][::-1])]
    p._fin(fs, m, True)

def spring(p, base, rad, h, m, turns=2.5, r=0.006, lean=(0, 0)):
    k = int(turns * 6); pts = []
    for i in range(k + 1):
        t = i / k; a = t * turns * 2 * math.pi
        pts.append((base[0] + rad * math.cos(a) + lean[0] * t, base[1] + rad * math.sin(a) + lean[1] * t, base[2] + h * t))
    p.pipe(pts, r, m, n=4)

def cloth(p, grid, m, thick=0.012):
    old = set(p.bm.faces); p.sheet(grid, m, [None] * len(grid), thick=thick); i = p.mi(m)
    for f in p.bm.faces:
        if f not in old: f.material_index = i; f.smooth = True

def chain(p, a, b, m=D, link=0.075, w=0.03, t=0.009):
    """vertical chain as alternating flat links"""
    a, b = Vector(a), Vector(b); k = max(1, int((b - a).length / link))
    for i in range(k): p.bx((w, t, link * 1.15) if i % 2 == 0 else (t, w, link * 1.15), a.lerp(b, (i + 0.5) / k), m, bev=0)

# ------------------------------------------------------------------ 1. sofa
def sofa(p):
    fab = 'k_fab_green'; kmat('kx_jute', (0.5, 0.4, 0.22), rough=0.95); kmat('kx_stain', (0.09, 0.05, 0.04), rough=0.9)
    # the front-right foot has snapped: the whole sofa rocks 4 degrees onto that corner
    with G(p, mat=Matrix.Rotation(R(4), 3, Vector((1.64, 0.64, 0)).normalized()), piv=(-0.82, -0.32, 0)):
        for sx, sy in ((-1, -1), (-1, 1), (1, 1)): p.lathe([(0.032, 0), (0.05, 0.1)], (sx * 0.82, sy * 0.32, 0), 'k_wood_d', seg=8)
        p.lathe([(0.044, 0.045), (0.05, 0.1)], (0.82, -0.32, 0), 'k_wood_d', seg=8)
        p.bx((1.5, 0.8, 0.2), (0, 0, 0.2), fab, bev=0.02); p.bx((1.5, 0.02, 0.035), (0, -0.395, 0.118), 'k_wood_d', bev=0)
        for sx in (-1, 1):                                                                          # rolled arms
            p.bx((0.2, 0.82, 0.4), (sx * 0.84, 0, 0.3), fab, bev=0.03); p.cy(0.26, 0.84, (sx * 0.83, 0, 0.53), fab, axis='y', seg=12)
            p.cy(0.09, 0.86, (sx * 0.83, 0, 0.53), 'k_wood_d', axis='y', seg=8)
            p.bx((0.012, 0.012, 0.46), (sx * 0.25, 0.203, 0.584), 'k_black', rot=(-8, 0, 0), bev=0)    # back seams
        p.bx((1.5, 0.2, 0.5), (0, 0.3, 0.56), fab, rot=(-8, 0, 0), bev=0.04)
        # two cushions left, the third is gone: webbing and springs
        p.bx((0.49, 0.56, 0.15), (-0.5, -0.1, 0.375), fab, rot=(0, 0, -2), bev=0.04); p.bx((0.49, 0.56, 0.15), (0.01, -0.14, 0.38), fab, rot=(3, 0, 5), bev=0.04)
        p.bx((0.5, 0.58, 0.006), (0.5, -0.1, 0.303), 'k_black', bev=0)
        for x in (0.36, 0.5, 0.64): p.bx((0.055, 0.58, 0.005), (x, -0.1, 0.309), 'kx_jute', bev=0)
        for y in (-0.27, 0.1): p.bx((0.5, 0.055, 0.005), (0.5, y, 0.313), 'kx_jute', bev=0)
        p.bx((0.2, 0.055, 0.005), (0.36, -0.08, 0.313), 'kx_jute', bev=0); p.bx((0.16, 0.055, 0.005), (0.53, -0.08, 0.36), 'kx_jute', rot=(0, -38, 0), bev=0)     # snapped strap
        for x, y, h, ln in ((0.4, -0.25, 0.12, (0, 0)), (0.61, -0.23, 0.17, (0.06, -0.05)), (0.4, 0.04, 0.12, (0, 0)), (0.6, 0.06, 0.13, (-0.02, 0.02))): spring(p, (x, y, 0.31), 0.05, h + 0.02, 'k_metal', r=0.009, lean=ln)
        # slash across the back, stuffing coming out
        p.bx((0.44, 0.03, 0.06), (-0.5, 0.216, 0.63), 'k_black', rot=(-8, 25, 0), bev=0)
        for t, sz in ((-0.15, (0.1, 0.07, 0.07)), (-0.05, (0.14, 0.1, 0.1)), (0.06, (0.12, 0.09, 0.08)), (0.15, (0.08, 0.06, 0.06))): p.sp(sz, (-0.5 + 0.9 * t, 0.185, 0.63 - 0.42 * t), 'k_paper', seg=6)
        p.sp((0.09, 0.07, 0.13), (-0.46, 0.17, 0.55), 'k_paper', seg=6); p.sp((0.13, 0.1, 0.05), (-0.42, 0.04, 0.465), 'k_paper', seg=6)
        p.bx((0.16, 0.006, 0.09), (-0.64, 0.185, 0.62), fab, rot=(40, 25, 0), bev=0); p.bx((0.14, 0.006, 0.08), (-0.36, 0.185, 0.52), fab, rot=(-35, 25, 0), bev=0)
        p.bx((0.13, 0.24, 0.02), (0.83, -0.18, 0.652), 'k_black', bev=0)                              # the right arm is ripped open too
        for y, sz in ((-0.25, (0.1, 0.09, 0.06)), (-0.15, (0.12, 0.11, 0.08)), (-0.3, (0.08, 0.07, 0.1))): p.sp(sz, (0.84, y, 0.665 if y > -0.28 else 0.6), 'k_paper', seg=6)
        p.cy(0.22, 0.004, (-0.56, -0.2, 0.451), 'kx_stain', seg=10)
        p.bx((0.36, 0.12, 0.34), (0.06, 0.1, 0.6), 'k_fab_red', rot=(-22, 0, -8), bev=0.045)    # slumped throw pillow
    p.rod((0.62, -0.38, 0.03), (0.7, -0.36, 0.03), 0.03, 'k_wood_d', n=6, r2=0.04)                  # the broken-off foot
    p.rough(0.01, 6.0, mats=[kmat(fab), kmat('k_fab_red')])

# ------------------------------------------------------------------ 2. mannequin
def mannequin(p):
    m = 'k_bone'
    p.lathe([(0.2, 0), (0.2, 0.012), (0.17, 0.026), (0.02, 0.032)], (0, 0.02, 0), 'k_chrome', seg=14)
    p.pipe([(0, 0.15, 0.02), (0, 0.15, 0.82), (0, 0.07, 0.9)], 0.011, 'k_chrome', n=6); p.cy(0.04, 0.05, (0, 0.15, 0.05), 'k_chrome', seg=8)
    for sx in (-1, 1):
        sw(p, [((sx * 0.085, 0.0, 0.93), 0.07, 0.078), ((sx * 0.09, -0.005, 0.76), 0.07, 0.076), ((sx * 0.082, -0.012, 0.5), 0.048, 0.05), ((sx * 0.08, 0.0, 0.36), 0.05, 0.054),
               ((sx * 0.074, 0.012, 0.11), 0.03, 0.034), ((sx * 0.074, 0.012, 0.065), 0.032, 0.04)], m, n=8, caps=(None, 0.0))
        sw(p, [((sx * 0.074, 0.05, 0.066), 0.034, 0.03), ((sx * 0.077, -0.05, 0.06), 0.042, 0.024), ((sx * 0.08, -0.125, 0.052), 0.036, 0.014)], m, n=8, caps=('round', 'round'))
    T = [(0.87, 0.11, 0.085, 0.0), (0.93, 0.165, 0.115, 0.0), (1.0, 0.16, 0.11, 0.0), (1.08, 0.128, 0.09, -0.004), (1.2, 0.15, 0.105, -0.01), (1.3, 0.168, 0.115, -0.012),
         (1.37, 0.172, 0.098, -0.005), (1.425, 0.13, 0.08, 0.0), (1.46, 0.055, 0.055, 0.0), (1.55, 0.046, 0.048, -0.004)]
    p.tube([((0, y, z), ra, rb, None) for z, ra, rb, y in T], m, n=12, caps=(0.03, 0.0))
    p.tube([((0, -0.003, 1.054), 0.14, 0.099, None), ((0, -0.003, 1.066), 0.14, 0.099, None)], 'k_black', n=12, caps=None)      # waist joint
    p.cy(0.114, 0.008, (0, -0.002, 1.5), 'k_black', seg=10)
    # reaching arm (figure's right, at -X): shoulder ball, elbow ball, hand
    S_, E, Wr = (-0.2, 0, 1.36), (-0.245, -0.07, 1.12), (-0.2, -0.2, 1.19)
    p.sp(0.1, S_, m, seg=8); p.cy(0.086, 0.012, (-0.166, 0, 1.36), 'k_black', axis='x', seg=10)
    sw(p, [(S_, 0.044, 0.044), (E, 0.036, 0.036)], m, n=8, caps=(None, None)); p.sp(0.078, E, m, seg=8)
    sw(p, [(E, 0.035, 0.035), (Wr, 0.025, 0.025)], m, n=8, caps=(None, None)); p.sp(0.052, Wr, m, seg=6)
    hand(p, Wr, (0.1, -0.7, 0.6), 0.07, m, None, fingers=4, spread=10, curl=(0, 0, -0.3))
    p.bx((0.05, 0.003, 0.075), (-0.205, -0.2, 1.09), 'k_paper', rot=(0, 0, 30), bev=0); p.bx((0.052, 0.004, 0.018), (-0.205, -0.2, 1.07), 'k_red', rot=(0, 0, 30), bev=0)
    p.rod((-0.2, -0.2, 1.17), (-0.205, -0.2, 1.125), 0.002, 'k_black', n=3)
    # the other arm is gone: empty socket with its peg
    p.cy(0.09, 0.05, (0.185, 0, 1.36), m, axis='x', seg=10); p.cy(0.07, 0.004, (0.211, 0, 1.36), 'k_black', axis='x', seg=10)
    p.rod((0.2, 0, 1.36), (0.245, 0, 1.36), 0.009, 'k_metal', n=6); p.rod((0.235, 0, 1.343), (0.235, 0, 1.377), 0.004, 'k_metal', n=4)
    # cocked featureless head with a hairline crack
    def hp(az, el, k=1.012):
        a, e = R(az), R(el); return (0.0775 * k * math.cos(e) * math.sin(a), -0.012 - 0.095 * k * math.cos(e) * math.cos(a), 1.665 + 0.1175 * k * math.sin(e))
    with G(p, rot=(5, 9, 0), piv=(0, 0, 1.53)):
        p.sph((0.155, 0.19, 0.235), (0, -0.012, 1.665), m, None, seg=12)
        p.pipe([hp(a, e) for a, e in ((-44, 40), (-26, 28), (-19, 12), (-3, 9), (7, -7), (21, -11), (30, -28))], 0.004, 'k_black', n=3)
        p.pipe([hp(a, e) for a, e in ((-3, 9), (-8, -8), (-17, -18))], 0.0025, 'k_black', n=3)
        p.sph((0.03, 0.012, 0.022), hp(-19, 12, 1.0), 'k_black', None, seg=6)

# ------------------------------------------------------------------ 3. kiosk
def kiosk(p):
    T = 'k_trim'
    for sx in (-1, 1):
        for sy in (-1, 1): p.bx((0.05, 0.05, 1.88), (sx * 0.75, sy * 0.45, 0.94), W, bev=0)
        p.bx((0.04, 0.9, 0.04), (sx * 0.75, 0, 1.86), W, bev=0); p.bx((0.03, 0.56, 0.88), (sx * 0.72, 0.19, 0.44), T, bev=0)
        p.extrude([(-0.56, 1.87), (0, 2.07), (0.54, 1.87)], sx * 0.79 - 0.005, sx * 0.79 + 0.005, W)
        p.bx((1.5, 0.04, 0.04), (0, sx * 0.45, 1.86), W, bev=0)
    # counter
    p.bx((1.45, 0.38, 0.88), (0, -0.27, 0.44), T, bev=0.01); p.bx((1.46, 0.39, 0.1), (0, -0.27, 0.05), D, bev=0); p.bx((1.56, 0.5, 0.04), (0, -0.27, 0.9), W, bev=0.008)
    p.bx((1.45, 0.03, 0.88), (0, 0.46, 0.44), T, bev=0)
    for x in (-0.48, 0.0): p.bx((0.4, 0.012, 0.6), (x, -0.463, 0.5), W, bev=0); p.bx((0.3, 0.016, 0.5), (x, -0.464, 0.5), T, bev=0)
    with G(p, rot=(-5, -12, 0), piv=(0.68, -0.463, 0.8)):                                         # third panel kicked loose, hanging by a corner
        p.bx((0.4, 0.012, 0.6), (0.48, -0.463, 0.5), W, bev=0); p.bx((0.3, 0.016, 0.5), (0.48, -0.464, 0.5), T, bev=0)
    p.bx((0.36, 0.006, 0.56), (0.48, -0.461, 0.5), 'k_black', bev=0)
    # striped canopy: one stripe torn away at the front, pennant valance with gaps
    prof = [(-0.56, 1.86), (0.0, 2.06), (0.54, 1.86), (0.54, 1.885), (0.0, 2.09), (-0.56, 1.885)]
    for i in range(8):
        x0 = -0.8 + i * 0.2; a, b = (T, W) if i % 2 == 0 else (W, T)
        if i == 5: p.extrude([(-0.03, 2.05), (0.54, 1.86), (0.54, 1.885), (-0.03, 2.08)], x0, x0 + 0.2, a)
        else: p.extrude(prof, x0, x0 + 0.2, a)
        if i not in (2, 5): p.prism([(x0 + 0.005, 1.875), (x0 + 0.195, 1.875), (x0 + 0.1, 1.74)], -0.566, -0.556, b)
    p.rod((-0.78, 0, 2.05), (0.78, 0, 2.05), 0.018, W, n=4)
    p.bx((0.19, 0.005, 0.42), (0.3, -0.05, 1.85), W, rot=(8, 0, 4), bev=0); p.bx((0.1, 0.005, 0.2), (0.24, -0.52, 1.79), W, rot=(-6, 0, -9), bev=0)       # rags of the torn stripe
    # dead sign board, one strut broken so it has dropped onto the eave
    with G(p, rot=(0, 4, 0), piv=(-0.45, -0.5, 1.9)):
        p.bx((1.0, 0.05, 0.3), (0, -0.5, 2.08), D, bev=0.006); p.bx((0.9, 0.054, 0.2), (0, -0.5, 2.08), W, bev=0)
        for i, x in enumerate((-0.34, -0.2, -0.06, 0.08, 0.22, 0.36)):
            if i != 3: p.bx((0.09, 0.062, 0.13), (x, -0.5, 2.08 - (0.025 if i == 4 else 0)), 'k_red', rot=(0, 24 if i == 4 else 0, 0), bev=0)
        for k in range(10):
            for j, z in enumerate((1.955, 2.205)):
                if (k * 3 + j * 4) % 7 != 0: p.bx((0.024, 0.02, 0.024), (-0.45 + k * 0.1, -0.53, z), 'k_paper', bev=0)
    p.rod((-0.45, -0.48, 1.86), (-0.45, -0.48, 1.95), 0.012, D, n=4); p.rod((0.45, -0.48, 1.86), (0.47, -0.46, 1.93), 0.012, D, n=4)
    # cash register, drawer hanging open and empty
    p.bx((0.28, 0.16, 0.2), (0.45, -0.2, 1.02), D, bev=0.01); p.extrude([(-0.44, 0.92), (-0.44, 0.97), (-0.28, 1.07), (-0.28, 0.92)], 0.31, 0.59, D)
    p.bx((0.2, 0.11, 0.01), (0.45, -0.36, 1.024), W, rot=(32, 0, 0), bev=0)
    for x, y in ((0.53, -0.39), (0.53, -0.35), (0.37, -0.33)): p.bx((0.03, 0.03, 0.014), (x, y, 0.97 + (y + 0.44) * 0.625 + 0.006), 'k_red', rot=(32, 0, 0), bev=0)
    p.bx((0.2, 0.05, 0.07), (0.45, -0.17, 1.155), D, bev=0); p.bx((0.16, 0.052, 0.04), (0.45, -0.172, 1.155), 'k_black', bev=0)
    p.rod((0.59, -0.2, 1.0), (0.63, -0.2, 1.0), 0.008, 'k_chrome', n=5); p.rod((0.63, -0.2, 1.0), (0.63, -0.26, 1.04), 0.008, 'k_chrome', n=5)
    p.bx((0.26, 0.2, 0.05), (0.45, -0.47, 0.946), D, bev=0); p.bx((0.23, 0.17, 0.004), (0.45, -0.475, 0.972), 'k_black', bev=0)
    # toppled cups and snack boxes
    p.lathe([(0.028, 0), (0.04, 0.11)], (-0.52, -0.34, 0.92), W, seg=8); p.rod((-0.52, -0.34, 0.95), (-0.5, -0.3, 1.08), 0.004, 'k_red', n=4)
    p.cy(0.08, 0.11, (-0.3, -0.4, 0.956), W, axis='x', seg=8, d2=0.056); p.cy(0.08, 0.11, (-0.14, -0.2, 0.956), 'k_red', axis='y', seg=8, d2=0.056)
    p.bx((0.1, 0.07, 0.15), (-0.64, -0.18, 0.995), 'k_red', rot=(0, 0, 15), bev=0); p.bx((0.102, 0.072, 0.03), (-0.64, -0.18, 1.03), W, rot=(0, 0, 15), bev=0)
    p.bx((0.15, 0.1, 0.07), (-0.4, -0.15, 0.955), W, rot=(0, 0, -25), bev=0); p.bx((0.05, 0.102, 0.072), (-0.4, -0.15, 0.955), 'k_red', rot=(0, 0, -25), bev=0)
    for i, (x, y) in enumerate(((-0.29, -0.2), (-0.26, -0.16), (-0.3, -0.13), (-0.23, -0.23), (-0.2, -0.3), (-0.33, -0.27))): p.bx((0.022, 0.02, 0.018), (x, y, 0.929), 'k_paper', rot=(0, 0, i * 37), bev=0)
    # chalk menu board hanging at the back
    p.bx((1.2, 0.025, 0.45), (0, 0.44, 1.45), 'k_black', bev=0)
    for i in range(4): p.bx((0.55 - i * 0.08, 0.01, 0.025), (-0.3 + i * 0.03, 0.426, 1.6 - i * 0.09), 'k_paper', bev=0)
    for sx in (-1, 1): p.rod((sx * 0.5, 0.45, 1.67), (sx * 0.5, 0.45, 1.86), 0.006, D, n=4)

# ------------------------------------------------------------------ 4. tv_camera
def tv_camera(p):
    C = 'kx_camgrey'; kmat(C, (0.3, 0.36, 0.42), rough=0.5, metal=0.3)
    # pedestal: skirted base, castors, telescoping column, steering ring
    p.lathe([(0.34, 0.03), (0.37, 0.06), (0.35, 0.14), (0.22, 0.23), (0.13, 0.26)], (0, 0, 0), D, seg=14); torus(p, (0, 0, 0.07), 0.37, 0.016, 'k_rubber', seg=14, n=4)
    for a in (90, 210, 330): p.cy(0.1, 0.05, (0.28 * math.cos(R(a)), 0.28 * math.sin(R(a)), 0.05), 'k_rubber', axis='x', seg=8)
    p.cy(0.2, 0.5, (0, 0, 0.5), 'k_metal', seg=12); p.cy(0.23, 0.04, (0, 0, 0.75), D, seg=12); p.cy(0.14, 0.36, (0, 0, 0.9), 'k_chrome', seg=10)
    torus(p, (0, 0, 0.8), 0.3, 0.012, 'k_chrome', seg=14, n=5)
    for a in (30, 150, 270): p.rod((0.1 * math.cos(R(a)), 0.1 * math.sin(R(a)), 0.76), (0.3 * math.cos(R(a)), 0.3 * math.sin(R(a)), 0.8), 0.009, 'k_chrome', n=4)
    # pan and tilt head
    p.cy(0.2, 0.06, (0, 0, 1.11), D, seg=12); p.bx((0.42, 0.3, 0.06), (0, 0, 1.17), D, bev=0.01)
    for sx in (-1, 1):
        p.bx((0.03, 0.2, 0.16), (sx * 0.197, 0, 1.25), D, bev=0); p.cy(0.06, 0.03, (sx * 0.225, 0, 1.3), 'k_chrome', axis='x', seg=8)
        p.rod((sx * 0.14, 0.1, 1.17), (sx * 0.27, 0.38, 1.0), 0.011, 'k_chrome', n=5); p.rod((sx * 0.235, 0.3, 1.047), (sx * 0.275, 0.39, 0.994), 0.02, 'k_rubber', n=6)      # pan handles
    # camera body, left nosed down at the floor
    with G(p, rot=(7, 0, 0), piv=(0, 0, 1.25)):
        p.bx((0.36, 0.6, 0.36), (0, 0.03, 1.42), C, bev=0.012); p.bx((0.3, 0.02, 0.3), (0, -0.275, 1.42), D, bev=0)
        p.cy(0.24, 0.03, (0, -0.295, 1.42), D, axis='y', seg=12); p.cy(0.16, 0.1, (0, -0.345, 1.42), D, axis='y', seg=12); p.cy(0.18, 0.035, (0, -0.35, 1.42), 'k_rubber', axis='y', seg=12)
        p.cy(0.23, 0.06, (0, -0.425, 1.42), D, axis='y', seg=12, d2=0.16); p.cy(0.19, 0.004, (0, -0.4555, 1.42), 'k_black', axis='y', seg=12); p.cy(0.11, 0.004, (0, -0.4575, 1.42), 'k_blue', axis='y', seg=10)
        p.pipe([(0, -0.16, 1.6), (0, -0.16, 1.65), (0, 0.08, 1.65), (0, 0.08, 1.6)], 0.011, 'k_chrome', n=5)
        p.cy(0.045, 0.02, (0.1, -0.22, 1.61), D, seg=8); p.sp(0.036, (0.1, -0.22, 1.628), 'k_emit_r', seg=6)                       # tally lamp, still lit
        p.bx((0.22, 0.24, 0.15), (0, 0.22, 1.675), D, bev=0.01); p.bx((0.19, 0.07, 0.13), (0, 0.37, 1.675), 'k_rubber', bev=0.015); p.bx((0.14, 0.004, 0.09), (0, 0.4055, 1.675), 'k_black', bev=0)
        p.cy(0.05, 0.02, (0.1, 0.335, 1.32), 'k_chrome', axis='y', seg=8)
        for x in (-0.1, -0.05, 0.0): p.cy(0.025, 0.016, (x, 0.335, 1.5), 'k_black', axis='y', seg=6)
        for i in range(5): p.bx((0.006, 0.12, 0.012), (0.181, -0.17, 1.34 + i * 0.04), D, bev=0)
        p.bx((0.004, 0.3, 0.18), (0.1805, 0.1, 1.45), 'k_black', bev=0)                                                           # service hatch left propped open
        for y in (0.0, 0.07, 0.14, 0.2): p.bx((0.006, 0.012, 0.15), (0.183, y, 1.45), 'k_green', bev=0)
        p.bx((0.006, 0.3, 0.18), (0.252, 0.1, 1.482), C, rot=(0, -50, 0), bev=0)
        p.bx((0.004, 0.16, 0.1), (-0.181, 0.0, 1.45), W, bev=0); p.bx((0.006, 0.05, 0.07), (-0.181, 0.0, 1.45), 'k_black', bev=0)
    # thick cable trailing to the floor and round the base, headphones left on a pan handle
    p.pipe([(0.1, 0.33, 1.36), (0.11, 0.4, 1.3), (0.16, 0.41, 0.9), (0.24, 0.4, 0.3), (0.3, 0.36, 0.06), (0.38, 0.22, 0.028), (0.42, 0.0, 0.028), (0.38, -0.2, 0.028), (0.26, -0.33, 0.028),
            (0.08, -0.4, 0.028), (-0.1, -0.4, 0.028)], 0.02, 'k_rubber', n=6)
    torus(p, (0.275, 0.37, 0.94), 0.075, 0.007, D, axis='y', seg=8, n=4, a0=-100, a1=100)
    for sx in (-1, 1): p.cy(0.075, 0.035, (0.275 + sx * 0.078, 0.37, 0.925), 'k_black', axis='x', seg=8)

# ------------------------------------------------------------------ 5. winch
def winch(p):
    Gn = 'k_green'; yc, zc = 0.05, 0.55
    p.bx((1.2, 0.9, 0.04), (0, 0, 0.02), D, bev=0.006)
    for x, y in ((-0.54, -0.39), (0.54, -0.39), (-0.54, 0.39), (0.54, 0.39), (0, 0.39)): p.cy(0.05, 0.02, (x, y, 0.05), 'k_rust', seg=6)
    for sx in (-1, 1):                                                                              # A-frame cheek plates
        p.extrude([(-0.30, 0.04), (0.40, 0.04), (0.19, 0.80), (-0.09, 0.80)], sx * 0.34 - 0.015, sx * 0.34 + 0.015, Gn)
        p.extrude([(-0.15, 0.13), (0.25, 0.13), (0.11, 0.38), (-0.01, 0.38)], sx * 0.34 - 0.017, sx * 0.34 + 0.017, 'k_black')
        p.bx((0.09, 0.76, 0.025), (sx * 0.34, 0.05, 0.052), Gn, bev=0); p.cy(0.15, 0.05, (sx * 0.375, yc, zc), D, axis='x', seg=10)
        p.cy(0.52, 0.025, (sx * 0.29, yc, zc), D, axis='x', seg=14)
        for y in (-0.22, 0.32): p.cy(0.035, 0.02, (sx * 0.365, y, 0.2), 'k_rust', axis='x', seg=6)
    for y in (-0.22, 0.32): p.rod((-0.34, y, 0.2), (0.34, y, 0.2), 0.018, D, n=6)
    # drum wound with ridged steel cable, half paid out
    rings = []; x = -0.28; i = 0
    while x <= 0.285:
        r = (0.2 if x < 0.06 else 0.168) - (0.012 if i % 2 else 0.0); rings.append(((x, yc, zc), r, r, None)); x += 0.017; i += 1
    p.tube(rings, 'k_metal', n=12, ax='x', caps=None); p.rod((-0.52, yc, zc), (0.52, yc, zc), 0.028, 'k_metal', n=8)
    # gear housing and motor
    p.cy(0.46, 0.13, (0.44, yc, zc), Gn, axis='x', seg=14); p.cy(0.2, 0.13, (0.44, -0.2, 0.32), Gn, axis='x', seg=10); p.bx((0.13, 0.3, 0.16), (0.44, -0.09, 0.42), Gn, rot=(43, 0, 0), bev=0)
    for k in range(6): p.bx((0.012, 0.03, 0.03), (0.506, yc + 0.19 * math.cos(R(k * 60)), zc + 0.19 * math.sin(R(k * 60))), D, bev=0)
    p.cy(0.12, 0.03, (0.515, yc, zc), D, axis='x', seg=8); p.cy(0.17, 0.12, (0.55, -0.2, 0.32), D, axis='x', seg=10); p.cy(0.1, 0.02, (0.615, -0.2, 0.32), D, axis='x', seg=8)
    p.bx((0.1, 0.14, 0.2), (0.55, -0.2, 0.14), D, bev=0); p.cy(0.26, 0.003, (0.47, -0.1, 0.0415), 'k_black', seg=10)
    # band brake and hand lever
    p.cy(0.36, 0.07, (-0.42, yc, zc), 'k_rust', axis='x', seg=14); p.cy(0.385, 0.04, (-0.42, yc, zc), D, axis='x', seg=14); p.bx((0.05, 0.08, 0.3), (-0.5, 0.2, 0.19), D, bev=0)
    P0, T1 = Vector((-0.5, 0.2, 0.33)), Vector((-0.52, -0.26, 0.98))
    p.rod(P0, T1, 0.014, 'k_metal', n=6); p.rod(P0.lerp(T1, 0.8), T1, 0.022, 'k_red', n=6); p.sp(0.05, T1, 'k_red', seg=6); p.rod((-0.5, 0.1, 0.47), (-0.44, 0.2, 0.47), 0.01, 'k_metal', n=4)
    # the cable snapped: frayed end off the drum, a loose coil and the hook lying on the plate
    p.pipe([(-0.08, yc - 0.2, zc), (-0.08, yc - 0.215, 0.42), (-0.06, yc - 0.2, 0.3), (-0.07, yc - 0.17, 0.24)], 0.011, 'k_metal', n=6)
    for tip in ((-0.1, -0.09, 0.18), (-0.05, -0.14, 0.17), (-0.06, -0.08, 0.2)): p.spike((-0.07, -0.12, 0.245), tip, 0.005, 'k_metal', None, n=3)
    torus(p, (-0.26, -0.26, 0.052), 0.11, 0.011, 'k_metal', seg=10, n=5); torus(p, (-0.23, -0.28, 0.072), 0.1, 0.011, 'k_metal', seg=10, n=5)
    p.pipe([(-0.16, -0.3, 0.06), (-0.04, -0.36, 0.052), (0.08, -0.385, 0.052), (0.2, -0.37, 0.054)], 0.011, 'k_metal', n=6); p.sp(0.05, (0.225, -0.365, 0.065), 'k_rust', seg=6)
    sw(p, [((0.245, -0.365, 0.065), 0.016, 0.016), ((0.3, -0.385, 0.065), 0.02, 0.018), ((0.355, -0.375, 0.065), 0.02, 0.018), ((0.375, -0.33, 0.065), 0.018, 0.016), ((0.34, -0.295, 0.065), 0.013, 0.012),
           ((0.3, -0.305, 0.065), 0.007, 0.007)], 'k_rust', n=6, caps=(None, 0.02))

# ------------------------------------------------------------------ 6. telescope
def telescope(p):
    B = 'k_brass'
    # heavy cast pier on three feet
    p.lathe([(0.27, 0), (0.27, 0.05), (0.25, 0.06), (0.11, 0.06), (0.1, 0.1), (0.085, 0.16), (0.075, 0.5), (0.085, 0.86), (0.115, 0.9), (0.115, 0.94)], (0, 0, 0), D, seg=12)
    for a in (90, 210, 330):
        c, s_ = math.cos(R(a)), math.sin(R(a))
        sw(p, [((0.2 * c, 0.2 * s_, 0.035), 0.05, 0.03), ((0.42 * c, 0.42 * s_, 0.025), 0.035, 0.02)], D, n=6, caps=(None, 'round')); p.cy(0.09, 0.02, (0.41 * c, 0.41 * s_, 0.01), D, seg=8)
    for z in (0.2, 0.5): p.cy(0.17, 0.03, (0, 0, z), B, seg=12)
    # equatorial mount: polar axis, declination axis, counterweight
    A, Bp, Dc = Vector((0, 0.14, 0.98)), Vector((0, -0.06, 1.25)), (0, -0.08, 1.29)
    p.bx((0.15, 0.17, 0.09), (0, 0.03, 0.985), D, bev=0.01); p.cy(0.03, 0.19, (0, 0.03, 0.99), 'k_chrome', axis='x', seg=6)
    p.rod(A, Bp, 0.055, D, n=10); p.rod(A.lerp(Bp, -0.04), A.lerp(Bp, -0.01), 0.085, B, n=12)
    p.cy(0.11, 0.26, Dc, D, axis='x', seg=10); p.cy(0.17, 0.008, (-0.134, -0.08, 1.29), B, axis='x', seg=12); p.rod((-0.13, -0.08, 1.29), (-0.44, -0.08, 1.29), 0.013, 'k_chrome', n=6)
    p.cy(0.17, 0.09, (-0.33, -0.08, 1.29), D, axis='x', seg=12); p.cy(0.045, 0.02, (-0.44, -0.08, 1.29), B, axis='x', seg=8); p.rod((-0.33, -0.08, 1.37), (-0.33, -0.08, 1.41), 0.008, B, n=5)
    p.rod((0.06, -0.1, 1.25), (0.1, -0.26, 1.02), 0.005, B, n=4); p.sp(0.032, (0.1, -0.26, 1.02), B, seg=6)
    # the tube: built along Z (objective at -Z), then swung to point DOWN at the floor in front
    with G(p, rot=(-24, 0, 0), loc=(0.21, -0.08, 1.29)):
        p.bx((0.02, 0.08, 0.32), (-0.07, 0, 0), D, bev=0)
        for z in (-0.12, 0.12): p.cy(0.125, 0.03, (0, 0, z), D, seg=12)
        p.cy(0.1, 0.96, (0, 0, -0.18), B, seg=12); p.cy(0.125, 0.2, (0, 0, -0.62), B, seg=12); p.cy(0.136, 0.014, (0, 0, -0.715), D, seg=12); p.cy(0.132, 0.012, (0, 0, -0.52), D, seg=12)
        p.cy(0.115, 0.004, (0, 0, -0.7205), 'k_black', seg=12); p.cy(0.095, 0.004, (0, 0, -0.7225), 'k_glass', seg=10)
        for z in (-0.38, 0.22): p.cy(0.106, 0.012, (0, 0, z), D, seg=12)
        p.cy(0.075, 0.1, (0, 0, 0.35), D, seg=10); p.cy(0.045, 0.08, (0, 0, 0.44), 'k_chrome', seg=8); p.cy(0.042, 0.05, (0, 0, 0.505), 'k_black', seg=8); p.cy(0.052, 0.012, (0, 0, 0.536), 'k_rubber', seg=8)
        p.rod((-0.065, 0, 0.35), (0.065, 0, 0.35), 0.006, 'k_chrome', n=4)
        for sx in (-1, 1): p.cy(0.036, 0.016, (sx * 0.068, 0, 0.35), B, axis='x', seg=8)
        p.cy(0.034, 0.26, (0, -0.085, 0.1), B, seg=8); p.cy(0.046, 0.04, (0, -0.085, -0.04), B, seg=8); p.cy(0.026, 0.03, (0, -0.085, 0.245), 'k_black', seg=6)       # finder scope
        for z in (0.02, 0.19): p.bx((0.014, 0.05, 0.014), (0, -0.06, z), D, bev=0); p.cy(0.046, 0.012, (0, -0.085, z), D, seg=8)
    # notebook and pencil left on the pier base
    with G(p, rot=(0, 0, 45), loc=(0.13, -0.13, 0.06)):
        p.bx((0.19, 0.13, 0.005), (0, 0, 0.0025), 'k_black', bev=0)
        for sx in (-1, 1): p.bx((0.088, 0.12, 0.01), (sx * 0.046, 0, 0.011), 'k_paper', rot=(0, sx * -5, 0), bev=0)
        p.rod((-0.03, -0.04, 0.02), (0.07, 0.03, 0.02), 0.004, 'k_yellow', n=4)
        for i in range(4): p.bx((0.06, 0.004, 0.001), (-0.046, 0.035 - i * 0.02, 0.0175), 'k_black', rot=(0, 5, 0), bev=0)

# ------------------------------------------------------------------ 7. turnstile
def turnstile(p):
    M = 'k_metal'; cx = 0.42
    p.bx((0.26, 0.52, 0.06), (cx, 0, 0.03), D, bev=0); p.bx((0.24, 0.5, 0.9), (cx, 0, 0.51), M, bev=0.012); p.bx((0.25, 0.51, 0.03), (cx, 0, 0.975), D, bev=0.006)
    # dead indicator panel (unlit cross and arrow), ticket slot with a ticket still in it
    p.bx((0.17, 0.006, 0.12), (cx, -0.252, 0.84), 'k_black', bev=0)
    for r in (45, -45): p.bx((0.07, 0.004, 0.014), (cx - 0.04, -0.256, 0.84), 'k_red', rot=(0, r, 0), bev=0)
    p.bx((0.04, 0.004, 0.014), (cx + 0.03, -0.256, 0.84), 'k_green', bev=0); p.prism([(cx + 0.045, 0.815), (cx + 0.045, 0.865), (cx + 0.075, 0.84)], -0.258, -0.254, 'k_green')
    p.bx((0.13, 0.07, 0.006), (cx, -0.15, 0.992), 'k_chrome', bev=0); p.bx((0.08, 0.01, 0.004), (cx, -0.15, 0.995), 'k_black', bev=0); p.bx((0.05, 0.002, 0.04), (cx, -0.15, 1.01), 'k_paper', rot=(12, 0, 0), bev=0)
    for i in range(4): p.bx((0.14, 0.004, 0.012), (cx, -0.251, 0.3 + i * 0.035), D, bev=0)
    p.bx((0.16, 0.003, 0.05), (cx - 0.02, -0.2505, 0.14), 'k_black', rot=(0, -10, 0), bev=0)
    p.bx((0.004, 0.34, 0.36), (0.299, 0, 0.33), D, bev=0); p.cy(0.025, 0.01, (0.296, 0.12, 0.4), 'k_chrome', axis='x', seg=6)
    for y, z, r in ((-0.1, 0.6, 12), (0.05, 0.64, -8), (0.1, 0.56, 5), (-0.02, 0.22, -4)): p.bx((0.003, 0.2, 0.012), (0.2995, y, z), 'k_black', rot=(r, 0, 0), bev=0)      # scuffs
    # three-arm rotor on a 45 degree hub; the top arm has been forced and bent
    H = Vector((0.22, 0, 0.78)); ax = Vector((-1, 0, -1)).normalized()
    p.rod((0.3, 0, 0.86), (0.225, 0, 0.785), 0.075, D, n=10, r2=0.05); p.sp(0.1, H, 'k_chrome', seg=8)
    for k in range(3):
        v = Matrix.Rotation(R(120 * k), 3, ax) @ Vector((-1, 0, 0)); tip = H + v * 0.48
        if k == 0: tip = tip + Vector((0, 0.06, -0.1)); p.pipe([H, H + v * 0.3, tip], 0.018, 'k_chrome', n=8)
        else: p.rod(H, tip, 0.018, 'k_chrome', n=8)
        p.sp(0.046, tip, 'k_black', seg=6)
    # second low barrier rail, with a CLOSED plate hanging by one corner
    p.pipe([(-0.5, -0.22, 0.0), (-0.5, -0.22, 0.86), (-0.5, -0.18, 0.9), (-0.5, 0.18, 0.9), (-0.5, 0.22, 0.86), (-0.5, 0.22, 0.0)], 0.022, 'k_chrome', n=8)
    p.rod((-0.5, -0.22, 0.45), (-0.5, 0.22, 0.45), 0.016, 'k_chrome', n=6)
    for sy in (-1, 1): p.cy(0.09, 0.012, (-0.5, sy * 0.22, 0.006), D, seg=8)
    p.bx((0.008, 0.26, 0.11), (-0.5, 0, 0.68), 'k_red', rot=(18, 0, 0), bev=0); p.bx((0.012, 0.18, 0.03), (-0.5, 0, 0.68), W, rot=(18, 0, 0), bev=0); p.rod((-0.5, 0.107, 0.77), (-0.5, 0.12, 0.88), 0.003, D, n=3)
    for i, (x, y) in enumerate(((0.05, -0.1), (-0.15, 0.08), (-0.02, 0.17), (-0.3, -0.16))): p.bx((0.05, 0.025, 0.002), (x, y, 0.001), 'k_paper', rot=(0, 0, i * 50 + 20), bev=0)

# ------------------------------------------------------------------ 8. bench
def bench(p):
    for sx in (-1, 1):                                                                              # cast-iron ends
        x = sx * 0.84
        sw(p, [((x, 0.30, 0.0), 0.022, 0.018), ((x, 0.25, 0.2), 0.02, 0.016), ((x, 0.17, 0.4), 0.022, 0.018), ((x, 0.2, 0.62), 0.02, 0.014), ((x, 0.285, 0.86), 0.02, 0.012)], D, n=6)
        sw(p, [((x, -0.28, 0.0), 0.022, 0.018), ((x, -0.235, 0.2), 0.02, 0.016), ((x, -0.25, 0.42), 0.022, 0.018), ((x, -0.285, 0.55), 0.02, 0.014), ((x, -0.27, 0.635), 0.02, 0.014)], D, n=6)
        sw(p, [((x, -0.3, 0.63), 0.03, 0.012), ((x, -0.1, 0.655), 0.03, 0.012), ((x, 0.21, 0.645), 0.028, 0.012)], D, n=6)
        sw(p, [((x, -0.25, 0.41), 0.02, 0.02), ((x, 0.17, 0.39), 0.02, 0.02)], D, n=6)
        sw(p, [((x, -0.235, 0.2), 0.012, 0.012), ((x, 0.0, 0.3), 0.012, 0.012), ((x, 0.25, 0.2), 0.012, 0.012)], D, n=5)
        torus(p, (x, -0.08, 0.525), 0.085, 0.011, D, axis='x', seg=10, n=4)
        for y in (-0.28, 0.30): p.bx((0.07, 0.07, 0.015), (x, y, 0.0075), D, bev=0)
    # seat slats: one gone, one snapped with its end on the ground
    sz = lambda y: 0.44 - (y + 0.2) * 0.047
    for i, y in enumerate((-0.2, -0.11, -0.02, 0.07, 0.15)):
        if i == 2: continue
        if i == 3:
            p.bx((0.74, 0.07, 0.025), (-0.49, y, sz(y)), 'k_wood', rot=(-3, 0, 0), bev=0.005); p.bx((0.8, 0.07, 0.025), (0.48, y, sz(y) - 0.124), 'k_wood', rot=(0, -18, 0), bev=0.005)
            p.spike((-0.12, y - 0.02, sz(y)), (-0.03, y - 0.025, sz(y) + 0.004), 0.012, 'k_wood_l', None, n=4); p.spike((-0.12, y + 0.02, sz(y)), (-0.06, y + 0.03, sz(y) - 0.006), 0.01, 'k_wood_l', None, n=4)
            p.spike((0.1, y, sz(y) - 0.247), (0.03, y - 0.01, sz(y) - 0.27), 0.012, 'k_wood_l', None, n=4)
        else: p.bx((1.72, 0.07, 0.025), (0, y, sz(y)), 'k_wood_l' if i == 1 else 'k_wood', rot=(-3, 0, 0), bev=0.005)
    # back slats: one missing, one split and hanging from its last bolt
    p.bx((1.72, 0.022, 0.085), (0, 0.159, 0.52), 'k_wood', rot=(-10, 0, 0), bev=0.005); p.bx((1.72, 0.022, 0.085), (0, 0.244, 0.82), 'k_wood_l', rot=(-19, 0, 0), bev=0.005)
    p.bx((0.56, 0.022, 0.085), (-0.58, 0.208, 0.72), 'k_wood', rot=(-19, 0, 0), bev=0.005); p.bx((0.7, 0.022, 0.085), (0.535, 0.168, 0.589), 'k_wood', rot=(-12, -22, 7), bev=0.005)
    p.spike((-0.3, 0.208, 0.735), (-0.2, 0.205, 0.745), 0.012, 'k_wood_l', None, n=4); p.spike((-0.3, 0.208, 0.7), (-0.23, 0.21, 0.69), 0.01, 'k_wood_l', None, n=4)
    for sx in (-1, 1):
        for y, z in ((0.145, 0.52), (0.23, 0.82), (-0.2, 0.455)): p.cy(0.022, 0.012, (sx * 0.84, y, z), D, axis='z' if z < 0.5 else 'y', seg=6)
    # a coat left over the back, a folded newspaper on the seat
    coat = 'k_fab_blue'; path = [(0.34, 0.52), (0.325, 0.72), (0.3, 0.875), (0.25, 0.9), (0.2, 0.8), (0.135, 0.58), (0.09, 0.475), (-0.08, 0.472), (-0.24, 0.47), (-0.285, 0.41), (-0.29, 0.27)]
    xs = (-0.76, -0.66, -0.55, -0.44, -0.34); grid = []
    for i, (y, z) in enumerate(path):
        hem = 0.035 if i in (0, len(path) - 1) else 0.0
        grid.append([(x + (0.02 * math.sin(i * 1.3) if j in (0, 4) else 0), y + 0.008 * math.cos(2.3 * i + j), z + 0.012 * math.sin(3.1 * i + 1.7 * j) + hem * math.sin(j * 1.9)) for j, x in enumerate(xs)])
    cloth(p, grid, coat, 0.012)
    sw(p, [((-0.66, 0.27, 0.905), 0.03, 0.02), ((-0.55, 0.26, 0.915), 0.035, 0.022), ((-0.44, 0.27, 0.905), 0.03, 0.02)], coat, n=6, caps=('round', 'round'))
    sw(p, [((-0.39, -0.05, 0.488), 0.05, 0.016), ((-0.36, -0.22, 0.484), 0.05, 0.016), ((-0.345, -0.295, 0.43), 0.045, 0.018), ((-0.35, -0.31, 0.24), 0.04, 0.016)], coat, n=6, caps=('round', 'round'))
    with G(p, rot=(0, 0, 12), loc=(0.38, -0.13, 0.456)):
        p.bx((0.3, 0.2, 0.012), (0, 0, 0.006), 'k_paper', bev=0); p.bx((0.3, 0.1, 0.008), (0, 0.048, 0.016), 'k_paper', bev=0); p.bx((0.24, 0.022, 0.002), (0, 0.075, 0.0205), 'k_black', bev=0)
        for k in range(3): p.bx((0.07, 0.05, 0.002), (-0.085 + k * 0.085, 0.03, 0.0205), 'k_fab_grey', bev=0)

# ------------------------------------------------------------------ 9. forklift
def forklift(p):
    Yl = 'k_yellow'; kmat('kx_amber', (0.55, 0.28, 0.04), rough=0.3)
    for sx in (-1, 1):
        p.cy(0.5, 0.18, (sx * 0.5, -0.2, 0.25), 'k_rubber', axis='x', seg=14); p.cy(0.26, 0.2, (sx * 0.5, -0.2, 0.25), Yl, axis='x', seg=8)
        p.cy(0.4, 0.14, (sx * 0.43, 0.66, 0.2), 'k_rubber', axis='x', seg=12); p.cy(0.2, 0.16, (sx * 0.43, 0.66, 0.2), Yl, axis='x', seg=8)
        p.bx((0.22, 0.6, 0.04), (sx * 0.49, -0.2, 0.54), Yl, bev=0)
        p.bx((0.09, 0.012, 0.05), (sx * 0.34, 1.151, 0.82), 'k_red', bev=0)
        for i in range(4): p.bx((0.006, 0.3, 0.02), (sx * 0.461, 0.5, 0.6 + i * 0.05), 'k_black', bev=0)
    # body: chassis, cowl, hood under the seat, counterweight with a hazard-striped rear
    p.bx((0.8, 1.2, 0.3), (0, 0.3, 0.33), D, bev=0); p.bx((0.92, 0.8, 0.42), (0, 0.5, 0.69), Yl, bev=0.03); p.bx((0.92, 0.22, 0.5), (0, -0.19, 0.73), Yl, bev=0.03)
    p.bx((0.92, 0.2, 0.04), (0, 0.01, 0.48), 'k_black', bev=0); p.bx((0.98, 0.27, 0.82), (0, 1.015, 0.59), Yl, bev=0.05)
    for k in range(5):
        x0 = -0.42 + k * 0.16; p.prism([(x0, 0.3), (x0 + 0.08, 0.3), (x0 + 0.2, 0.56), (x0 + 0.12, 0.56)], 1.146, 1.153, 'k_black')
    # seat (split, foam showing), steering wheel, levers, a hard hat left on the cowl
    p.bx((0.46, 0.44, 0.1), (0, 0.5, 0.95), 'k_leather', bev=0.03); p.bx((0.46, 0.1, 0.42), (0, 0.75, 1.2), 'k_leather', rot=(-10, 0, 0), bev=0.03); p.bx((0.14, 0.1, 0.006), (0.08, 0.42, 1.0), 'k_paper', rot=(0, 0, 20), bev=0)
    p.rod((-0.15, -0.14, 0.97), (-0.15, 0.0, 1.13), 0.018, D, n=6)
    with G(p, rot=(-41, 0, 0), loc=(-0.15, 0.01, 1.14)):
        torus(p, (0, 0, 0), 0.15, 0.014, 'k_black', seg=12, n=5); p.cy(0.05, 0.02, (0, 0, 0), D, seg=8)
        for a in (90, 210, 330): p.rod((0, 0, 0), (0.15 * math.cos(R(a)), 0.15 * math.sin(R(a)), 0), 0.009, D, n=4)
    for x in (0.1, 0.17): p.rod((x, -0.14, 0.97), (x, -0.07, 1.1), 0.008, D, n=4); p.sp(0.036, (x, -0.07, 1.1), 'k_black', seg=6)
    with G(p, rot=(0, 7, 20), loc=(0.31, -0.2, 0.985)): p.lathe([(0.12, 0), (0.118, 0.012), (0.092, 0.018), (0.088, 0.06), (0.06, 0.1), (0, 0.118)], (0, 0, 0), W, seg=10)
    # overhead guard cage, dead beacon, headlights
    for sx in (-1, 1):
        p.rod((sx * 0.44, -0.27, 0.95), (sx * 0.44, -0.2, 2.0), 0.024, D, n=6); p.rod((sx * 0.44, 0.9, 0.98), (sx * 0.44, 0.8, 2.0), 0.024, D, n=6); p.bx((0.05, 1.06, 0.04), (sx * 0.44, 0.3, 2.0), D, bev=0)
        p.cy(0.11, 0.06, (sx * 0.44, -0.31, 1.3), D, axis='y', seg=8); p.cy(0.09, 0.005, (sx * 0.44, -0.342, 1.3), W, axis='y', seg=8)
    for y in (-0.2, 0.8): p.bx((0.93, 0.05, 0.04), (0, y, 2.0), D, bev=0)
    for x in (-0.22, 0, 0.22): p.bx((0.025, 1.0, 0.02), (x, 0.3, 2.0), D, bev=0)
    p.cy(0.1, 0.03, (0.3, 0.72, 2.035), D, seg=8); p.cy(0.085, 0.08, (0.3, 0.72, 2.09), 'kx_amber', seg=8); p.cy(0.09, 0.012, (0.3, 0.72, 2.136), D, seg=8)
    # mast, lift cylinder, chains, a perished hose
    for sx in (-1, 1):
        p.bx((0.07, 0.1, 1.9), (sx * 0.3, -0.39, 1.0), D, bev=0); p.bx((0.045, 0.07, 1.5), (sx * 0.235, -0.39, 0.85), 'k_metal', bev=0); chain(p, (sx * 0.1, -0.44, 0.62), (sx * 0.1, -0.44, 1.86))
    for z in (0.15, 1.1, 1.91): p.bx((0.67, 0.06, 0.07), (0, -0.39, z), D, bev=0)
    p.cy(0.09, 1.0, (0, -0.38, 0.62), D, seg=8); p.cy(0.05, 0.82, (0, -0.38, 1.5), 'k_chrome', seg=8)
    p.pipe([(0.2, -0.36, 1.88), (0.22, -0.33, 1.5), (0.2, -0.31, 1.0), (0.15, -0.31, 0.75)], 0.012, 'k_rubber', n=5)
    # carriage, load backrest, two forks
    for z in (0.3, 0.62): p.bx((0.9, 0.05, 0.09), (0, -0.475, z), D, bev=0)
    for x in (-0.42, -0.21, 0, 0.21, 0.42): p.bx((0.03, 0.03, 0.62), (x, -0.475, 0.94), D, bev=0)
    p.bx((0.87, 0.03, 0.04), (0, -0.475, 1.25), D, bev=0)
    for sx in (-1, 1): p.extrude([(-0.5, 0.66), (-0.545, 0.66), (-0.545, 0.1), (-1.15, 0.065), (-1.15, 0.05), (-0.5, 0.05)], sx * 0.26 - 0.055, sx * 0.26 + 0.055, 'k_metal')
    # a crate still on the forks, slewed, lid knocked askew
    with G(p, rot=(0, 0, 14), loc=(0.02, -0.84, 0.095)):
        p.bx((0.5, 0.46, 0.36), (0, 0, 0.18), 'k_wood_l', bev=0.008)
        for z in (0.06, 0.18, 0.3): p.bx((0.505, 0.465, 0.012), (0, 0, z), 'k_wood_d', bev=0)
        for sx in (-1, 1): p.bx((0.05, 0.02, 0.37), (sx * 0.22, -0.232, 0.185), 'k_wood', bev=0)
        p.bx((0.52, 0.48, 0.025), (0.03, 0.02, 0.385), 'k_wood_l', rot=(4, 0, 11), bev=0); p.bx((0.2, 0.004, 0.09), (0, -0.2325, 0.2), 'k_black', bev=0)

# ------------------------------------------------------------------ 10. gun_rack
def gun_rack(p):
    O = 'kx_olive'; kmat(O, (0.2, 0.23, 0.13), rough=0.75, metal=0.2)
    p.bx((1.2, 0.3, 0.1), (0, 0.1, 0.05), D, bev=0); p.bx((1.2, 0.02, 1.65), (0, 0.24, 0.925), O, bev=0); p.bx((1.15, 0.004, 1.2), (0, 0.228, 1.1), 'k_metal', bev=0); p.bx((1.22, 0.32, 0.03), (0, 0.095, 1.765), O, bev=0.006); p.bx((1.15, 0.28, 0.02), (0, 0.1, 0.44), O, bev=0)
    for sx in (-1, 1):
        p.bx((0.025, 0.3, 1.65), (sx * 0.5875, 0.1, 0.925), O, bev=0)
        for z in (0.3, 1.5): p.cy(0.02, 0.08, (sx * 0.6, -0.062, z), D, seg=6)
    # butt rest and barrel rail: eight slots, six of them empty
    for i in range(9):
        x = -0.54 + 0.135 * i; p.bx((0.012, 0.14, 0.07), (x, 0.05, 0.485), D, bev=0); p.bx((0.012, 0.09, 0.035), (x, 0.165, 1.3), D, bev=0)
    p.bx((1.15, 0.012, 0.05), (0, -0.025, 0.475), D, bev=0); p.bx((1.15, 0.03, 0.045), (0, 0.215, 1.3), D, bev=0)
    def rifle():
        sw(p, [((0, 0.012, 0.0), 0.022, 0.065), ((0, 0.004, 0.2), 0.022, 0.046), ((0, -0.004, 0.34), 0.02, 0.03)], 'k_wood', n=6)
        p.bx((0.044, 0.068, 0.24), (0, -0.004, 0.45), D, bev=0); p.bx((0.03, 0.04, 0.09), (0, -0.052, 0.37), 'k_black', rot=(20, 0, 0), bev=0); p.bx((0.03, 0.12, 0.05), (0, -0.09, 0.48), D, rot=(-10, 0, 0), bev=0)
        p.cy(0.052, 0.27, (0, 0, 0.7), 'k_wood', seg=6); p.cy(0.024, 0.3, (0, 0, 0.975), D, seg=6); p.cy(0.014, 0.2, (0, -0.024, 0.9), D, seg=5); p.bx((0.008, 0.03, 0.035), (0, -0.02, 1.08), D, bev=0)
    with G(p, rot=(-5, 0, 0), loc=(-0.4725 + 0.135, 0.07, 0.45)): rifle()
    with G(p, rot=(-3, 24, 0), loc=(-0.4725 + 0.135 * 4, 0.04, 0.45)): rifle()                      # slumped across the empty slots
    # mesh doors: left shut with its padlock hanging open, right standing ajar and sagging
    def door(s):
        for x in (0.0175, 0.5625): p.bx((0.035, 0.02, 1.6), (s * x, 0, 0.91), D, bev=0)
        for z in (0.1275, 0.91, 1.6925): p.bx((0.58, 0.02, 0.035), (s * 0.29, 0, z), D, bev=0)
        for i in range(7): p.bx((0.004, 0.004, 1.56), (s * (0.07 + i * 0.073), 0, 0.91), D, bev=0)
        for i in range(20): p.bx((0.52, 0.004, 0.004), (s * 0.29, 0, 0.18 + i * 0.077), D, bev=0)
    with G(p, loc=(-0.6, -0.062, 0)): door(1)
    with G(p, rot=(0, -2, 25), loc=(0.6, -0.062, 0)): door(-1)
    p.bx((0.07, 0.012, 0.035), (-0.02, -0.076, 0.95), D, bev=0); p.bx((0.045, 0.02, 0.04), (0.0, -0.088, 0.9), 'k_brass', rot=(0, 15, 0), bev=0)
    p.pipe([(-0.012, -0.088, 0.92), (-0.012, -0.088, 0.957), (0.012, -0.088, 0.957), (0.012, -0.088, 0.94)], 0.004, 'k_chrome', n=4)
    # ammo boxes on the bottom shelf, one dragged out and emptied on the floor
    def ammo(bev=0.0):
        p.bx((0.3, 0.15, 0.14), (0, 0, 0.07), 'k_green', bev=bev); p.bx((0.12, 0.153, 0.05), (0, 0, 0.07), 'k_yellow', bev=0)
    for loc, rz in (((-0.38, 0.1, 0.1), 0), ((-0.36, 0.1, 0.24), 7), ((0.08, 0.11, 0.1), -4)):
        with G(p, rot=(0, 0, rz), loc=loc): ammo(); p.pipe([(-0.05, 0, 0.14), (-0.05, 0, 0.158), (0.05, 0, 0.158), (0.05, 0, 0.14)], 0.005, D, n=4)
    with G(p, rot=(0, 0, -20), loc=(-0.25, -0.21, 0)):
        ammo(0.006); p.bx((0.27, 0.12, 0.004), (0, 0, 0.141), 'k_black', bev=0); p.bx((0.3, 0.15, 0.012), (0, 0.1, 0.21), 'k_green', rot=(70, 0, 0), bev=0)
    for i, (x, y) in enumerate(((-0.02, -0.2), (0.03, -0.14), (-0.06, -0.12), (0.08, -0.22), (-0.45, -0.15))): p.cy(0.014, 0.06, (x, y, 0.007), 'k_brass', axis='xy'[i % 2], seg=5)
    # a helmet left on top
    with G(p, rot=(0, 6, 30), loc=(-0.28, 0.1, 1.79)):
        p.tube([((0, 0, 0.0), 0.15, 0.17, None), ((0, 0, 0.012), 0.152, 0.172, None), ((0, 0, 0.03), 0.13, 0.15, None), ((0, 0, 0.09), 0.125, 0.143, None), ((0, 0, 0.14), 0.095, 0.11, None), ((0, 0, 0.165), 0.05, 0.06, None)], O, n=12, caps=(0.0, 0.012))
    p.bx((0.2, 0.004, 0.05), (0.3, -0.052, 0.05), 'k_yellow', bev=0)

# ------------------------------------------------------------------ 11. stove
def stove(p):
    cx, cyy = -0.1, 0.05
    p.lathe([(0.12, 0.17), (0.19, 0.18), (0.2, 0.22), (0.19, 0.25), (0.235, 0.42), (0.24, 0.5), (0.2, 0.68), (0.19, 0.74), (0.225, 0.76), (0.225, 0.79), (0.1, 0.8)], (cx, cyy, 0), D, seg=14)
    for a in (45, 135, 225, 315):
        c, s_ = math.cos(R(a)), math.sin(R(a))
        sw(p, [((cx + 0.14 * c, cyy + 0.14 * s_, 0.2), 0.035, 0.035), ((cx + 0.2 * c, cyy + 0.2 * s_, 0.1), 0.022, 0.022), ((cx + 0.22 * c, cyy + 0.22 * s_, 0.03), 0.03, 0.03)], D, n=6, caps=(None, 'round'))
    # fire door standing ajar: dark firebox, a few embers still glowing
    p.bx((0.24, 0.07, 0.26), (cx, -0.165, 0.47), D, bev=0.01); p.bx((0.17, 0.01, 0.19), (cx, -0.2, 0.47), 'k_black', bev=0)
    for x, w, z in ((-0.13, 0.03, 0.39), (-0.075, 0.02, 0.386), (-0.1, 0.012, 0.4)): p.bx((w, 0.008, 0.011), (x, -0.206, z), 'k_emit_r', bev=0)
    for i in range(4): p.bx((0.006, 0.006, 0.05), (cx - 0.06 + i * 0.04, -0.207, 0.405), D, bev=0)
    with G(p, rot=(0, 0, -50), loc=(cx - 0.12, -0.205, 0.47)):
        p.bx((0.2, 0.018, 0.22), (0.1, 0, 0), D, bev=0.006); p.bx((0.14, 0.006, 0.16), (0.1, -0.012, 0), D, bev=0); p.cy(0.06, 0.012, (0.1, -0.016, -0.04), 'k_metal', axis='y', seg=8)
        p.rod((0.18, -0.01, 0.02), (0.18, -0.06, 0.02), 0.006, 'k_metal', n=4); p.rod((0.18, -0.06, -0.03), (0.18, -0.06, 0.07), 0.009, 'k_metal', n=5)
        for z in (-0.07, 0.07): p.cy(0.018, 0.05, (0, 0, z), D, seg=6)
    p.bx((0.26, 0.1, 0.015), (cx, -0.23, 0.33), D, bev=0); p.sp((0.13, 0.07, 0.03), (cx + 0.02, -0.24, 0.344), 'k_conc', seg=6); p.sp((0.22, 0.14, 0.03), (cx + 0.05, -0.25, 0.016), 'k_conc', seg=8)
    # kettle boiled dry on the top plate
    p.cy(0.16, 0.008, (cx + 0.1, cyy + 0.06, 0.802), 'k_metal', seg=10)
    with G(p, rot=(0, 0, -35), loc=(cx, cyy - 0.09, 0.8)):
        p.lathe([(0.065, 0), (0.088, 0.02), (0.09, 0.07), (0.07, 0.115), (0.04, 0.13), (0.035, 0.138)], (0, 0, 0), 'k_blue', seg=10); p.sp(0.028, (0, 0, 0.15), 'k_black', seg=6)
        sw(p, [((0.07, 0, 0.04), 0.02, 0.02), ((0.13, 0, 0.09), 0.014, 0.014), ((0.16, 0, 0.13), 0.01, 0.01)], 'k_blue', n=6, caps=(None, 0.0))
        p.pipe([(-0.06, 0, 0.115), (-0.055, 0, 0.2), (0.055, 0, 0.2), (0.06, 0, 0.115)], 0.006, 'k_black', n=5)
    # flue pipe with an elbow into the wall, damper
    fy = cyy + 0.13
    p.pipe([(cx, fy, 0.78), (cx, fy, 1.42), (cx, fy + 0.02, 1.5), (cx, fy + 0.07, 1.545), (cx, fy + 0.16, 1.55)], 0.055, D, n=10)
    for z in (0.82, 1.1, 1.38): p.cy(0.126, 0.03, (cx, fy, z), D, seg=10)
    p.cy(0.15, 0.012, (cx, fy + 0.155, 1.55), 'k_metal', axis='y', seg=10); p.rod((cx - 0.08, fy, 0.97), (cx + 0.09, fy, 0.97), 0.005, 'k_metal', n=4); p.sp(0.03, (cx + 0.09, fy, 0.97), 'k_metal', seg=6)
    # log basket beside it, one log rolled out, poker leaning on the belly
    bx_, by_ = 0.22, -0.14
    p.lathe([(0.085, 0), (0.1, 0.02), (0.12, 0.2), (0.125, 0.21), (0.11, 0.21)], (bx_, by_, 0), 'k_wood_l', seg=10)
    for z in (0.06, 0.14): p.cy(0.232 if z > 0.1 else 0.214, 0.012, (bx_, by_, z), 'k_wood', seg=10)
    p.pipe([(bx_ - 0.12, by_, 0.2), (bx_ - 0.1, by_, 0.32), (bx_, by_, 0.37), (bx_ + 0.1, by_, 0.32), (bx_ + 0.12, by_, 0.2)], 0.007, 'k_wood', n=5)
    def log(a, b, r):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); p.rod(a, b, r, 'k_wood', n=7)
        p.rod(a - d * 0.002, a, r * 0.85, 'k_wood_l', n=7); p.rod(b, b + d * 0.002, r * 0.85, 'k_wood_l', n=7)
    log((bx_ - 0.02, by_ - 0.02, 0.03), (bx_ - 0.06, by_ - 0.05, 0.36), 0.035); log((bx_ + 0.03, by_ + 0.03, 0.03), (bx_ + 0.06, by_ + 0.05, 0.33), 0.04)
    log((bx_ + 0.03, by_ - 0.04, 0.03), (bx_ + 0.02, by_ - 0.07, 0.3), 0.03); log((0.0, -0.31, 0.036), (0.28, -0.295, 0.036), 0.035)
    p.rod((cx - 0.245, -0.12, 0.0), (cx - 0.225, 0.0, 0.62), 0.006, D, n=5); torus(p, (cx - 0.224, 0.005, 0.645), 0.025, 0.005, D, axis='x', seg=8, n=3)

# ------------------------------------------------------------------ 12. fuel_cask
def fuel_cask(p):
    M = 'k_metal'; kmat('kx_stain', (0.09, 0.05, 0.04), rough=0.9)
    p.bx((0.92, 0.92, 0.05), (0, 0, 0.025), D, bev=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1): p.cy(0.05, 0.025, (sx * 0.41, sy * 0.41, 0.06), 'k_rust', seg=6)
    p.cy(0.8, 0.16, (0, 0, 0.13), D, seg=16)
    prof = [(0.37, 0.21)]                                                                          # ribbed body: eleven cooling fins
    for i in range(11):
        z = 0.25 + i * 0.08; prof += [(0.36, z), (0.405, z + 0.008), (0.405, z + 0.03), (0.36, z + 0.038)]
    p.lathe(prof + [(0.37, 1.13), (0.37, 1.17)], (0, 0, 0), M, seg=16); p.cy(0.8, 0.1, (0, 0, 1.22), D, seg=16)
    # bolted lid, lifted at the front where the seal has failed: three bolts sheared, a faint green seam
    p.cy(0.7, 0.04, (0, 0, 1.285), 'k_black', seg=16); torus(p, (0, 0, 1.284), 0.358, 0.006, 'k_emit_g', seg=8, n=3, a0=238, a1=302)
    with G(p, rot=(-2.5, 0, 0), piv=(0, 0.38, 1.27)):
        p.lathe([(0.385, 0), (0.385, 0.03), (0.3, 0.036), (0.28, 0.07), (0.1, 0.07), (0.08, 0.1), (0, 0.1)], (0, 0, 1.27), M, seg=16)
        for k in range(12):
            a = R(15 + 30 * k); x, y = 0.345 * math.cos(a), 0.345 * math.sin(a)
            if k in (7, 8, 9): p.cy(0.03, 0.003, (x, y, 1.3005), 'k_black', seg=6)
            else: p.cy(0.045, 0.03, (x, y, 1.315), D, seg=6)
        p.cy(0.07, 0.03, (0, 0, 1.385), D, seg=8); torus(p, (0, 0, 1.43), 0.035, 0.012, D, axis='y', seg=8, n=4)
    cr = [(268, 1.27), (265, 1.24), (269, 1.215), (266, 1.19), (268, 1.17)]
    p.pipe([(0.402 * math.cos(R(a)), 0.402 * math.sin(R(a)), z) for a, z in cr], 0.004, 'k_black', n=3)
    for i in range(11):                                                                             # something has run down the fins
        a = R(243 + (i % 3) * 1.5); p.bx((0.03 + 0.012 * (i % 2), 0.006, 0.024), (0.406 * math.cos(a), 0.406 * math.sin(a), 0.269 + i * 0.08), 'kx_stain', rot=(0, 0, 243 + 90), bev=0)
    p.sph((0.3, 0.1, 0.006), (-0.12, -0.4, 0.051), 'kx_stain', None, seg=8)
    # lifting trunnions
    for sx in (-1, 1):
        for z in (0.33, 1.03): p.bx((0.04, 0.22, 0.2), (sx * 0.395, 0, z), D, bev=0); p.cy(0.13, 0.08, (sx * 0.44, 0, z), M, axis='x', seg=10); p.cy(0.17, 0.015, (sx * 0.4825, 0, z), M, axis='x', seg=10)
    # radiation trefoil on a yellow panel, warning placard
    p.bx((0.3, 0.05, 0.3), (0, -0.4, 0.72), 'k_yellow', bev=0); p.cy(0.05, 0.004, (0, -0.4265, 0.72), 'k_black', axis='y', seg=8)
    for a0 in (30, 150, 270):
        pts = [(0.035 * math.cos(R(a0 + d)), 0.72 + 0.035 * math.sin(R(a0 + d))) for d in (-30, 0, 30)] + [(0.115 * math.cos(R(a0 + d)), 0.72 + 0.115 * math.sin(R(a0 + d))) for d in (30, 10, -10, -30)]
        p.prism(pts, -0.4285, -0.4245, 'k_black')
    p.bx((0.18, 0.008, 0.07), (0.0, -0.402, 0.13), W, bev=0); p.bx((0.14, 0.01, 0.015), (0, -0.403, 0.145), 'k_red', bev=0)
    p.cy(0.045, 0.03, (-0.25, -0.43, 0.0725), D, axis='x', seg=6); p.cy(0.045, 0.03, (0.3, -0.425, 0.0725), D, axis='y', seg=6)      # sheared bolts

PIECES = [('sofa', sofa), ('mannequin', mannequin), ('kiosk', kiosk), ('tv_camera', tv_camera), ('winch', winch), ('telescope', telescope), ('turnstile', turnstile), ('bench', bench),
          ('forklift', forklift), ('gun_rack', gun_rack), ('stove', stove), ('fuel_cask', fuel_cask)]
