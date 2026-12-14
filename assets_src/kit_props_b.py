# DEAD AIR level kit, props B: control room / plant / lab / mine / ossuary / arcade / fairground furniture.
# FRONT faces -Y, BACK (+Y) goes against the wall, origin = footprint centre on the floor. Run: ./kit.sh kit_props_b ao
from kit_lib import *
import random
from mathutils import Euler

FOOT = {'console': (1.8, 0.8, 1.25), 'server_rack': (0.7, 0.9, 2.0), 'pump': (1.4, 0.9, 1.15), 'valve_manifold': (1.0, 0.5, 1.35), 'conveyor': (2.4, 0.8, 0.95),
        'cage': (1.4, 1.0, 1.45), 'specimen_tube': (0.9, 0.9, 2.15), 'lab_bench': (1.8, 0.75, 0.95), 'minecart': (0.8, 1.3, 0.95), 'bone_pile': (1.3, 1.1, 0.6),
        'arcade': (0.75, 0.8, 1.8), 'carousel_horse': (0.6, 1.6, 1.95)}
SHOW_GLASS = True                     # set False while iterating to see what floats inside the specimen tube

# ---------------------------------------------------------------------------------------------------------------- helpers
class xf:
    """with xf(p, loc, rot_deg[, scale]): whatever is drawn inside is built round the origin, then scaled, rotated (XYZ euler) and moved. Nests."""
    def __init__(s, p, loc=(0, 0, 0), rot=(0, 0, 0), sc=None): s.p, s.loc, s.rot, s.sc = p, loc, rot, sc
    def __enter__(s): s.old = set(s.p.bm.verts); return s
    def __exit__(s, *a):
        vs = [v for v in s.p.bm.verts if v not in s.old]; bm = s.p.bm
        if s.sc: bmesh.ops.scale(bm, vec=Vector(s.sc), verts=vs)
        if any(s.rot): bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Euler([math.radians(a) for a in s.rot]).to_matrix(), verts=vs)
        bmesh.ops.translate(bm, vec=Vector(s.loc), verts=vs)
def panel(p, y0, z0, y1, z1):
    """local frame lying on a sloped front panel that rises from (y0, z0) to (y1, z1): x = across, y = up the slope, z = out of the panel"""
    return xf(p, (0, y0, z0), (math.degrees(math.atan2(z1 - z0, y1 - y0)), 0, 0))
def circ(c, r, axis, k, a0=0.0):
    out = []
    for i in range(k):
        a = a0 + 2 * math.pi * i / k; u, v = math.cos(a) * r, math.sin(a) * r
        out.append({'x': (c[0], c[1] + u, c[2] + v), 'y': (c[0] + u, c[1], c[2] + v), 'z': (c[0] + u, c[1] + v, c[2])}[axis])
    return out
def curve(pts, k=2):
    """Catmull-Rom smoothing of a point list (k pieces per span): cables, hoses, bent bars"""
    q = [Vector(a) for a in pts]; out = []
    for i in range(len(q) - 1):
        p0, p1, p2, p3 = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        for j in range(k):
            t = j / k; out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(q[-1]); return out
def sw(p, rings, m, n=8, caps=('round', 'round'), sq=2.0, up=None):
    """sweep with rings (point, ra[, rb])"""
    p.sweep([(r[0], r[1], r[2] if len(r) > 2 else r[1], None) for r in rings], m, n=n, caps=caps, sq=sq, up=up)
def bar(p, a, b, r, m, n=5): p.sweep([(a, r, r, None), (b, r, r, None)], m, n=n, caps=(None, None))          # uncapped rod: ends buried in a frame
def bolts(p, c, r, axis, k, m='k_rust', d=0.022, h=0.03, a0=0.0):
    for q in circ(c, r, axis, k, a0): p.cy(d, h, q, m, axis=axis, seg=6)
def flange(p, c, axis, d, t=0.03, m='k_metal', k=8, bm='k_rust'):
    p.cy(d, t, c, m, axis=axis, seg=12); bolts(p, c, d * 0.39, axis, k, bm, d=d * 0.1, h=t + 0.022, a0=0.3)
def ring(p, c, r, axis, tr, m, k=10, n=5):
    pts = circ(c, r, axis, k); p.pipe(pts + pts[:2], tr, m, n=n)
def handwheel(p, c, axis, r, m='k_red', spokes=5, a0=0.0):
    ring(p, c, r, axis, r * 0.11, m)
    for q in circ(c, r, axis, spokes, a0): p.rod(c, q, r * 0.08, m, n=4)
    p.cy(r * 0.38, r * 0.3, c, m, axis=axis, seg=8)
def gauge(p, c, d=0.11, ang=35):
    """round dial facing -Y"""
    p.cy(d, 0.035, c, 'k_dmetal', axis='y', seg=10); p.cy(d * 0.84, 0.006, (c[0], c[1] - 0.018, c[2]), 'k_white', axis='y', seg=10)
    p.bx((0.006, 0.004, d * 0.42), (c[0], c[1] - 0.023, c[2]), 'k_red', rot=(0, ang, 0), bev=0)
def rock(p, size, loc, m, rnd, jit=0.22):
    vs = bmesh.ops.create_icosphere(p.bm, subdivisions=1, radius=0.5)['verts']
    for v in vs: v.co *= 1 + rnd.uniform(-jit, jit)
    bmesh.ops.scale(p.bm, vec=Vector(size), verts=vs)
    bmesh.ops.rotate(p.bm, cent=(0, 0, 0), matrix=Euler((rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3))).to_matrix(), verts=vs)
    bmesh.ops.translate(p.bm, vec=Vector(loc), verts=vs); p._fin(set(f for v in vs for f in v.link_faces), m, False)
def mug(p, loc, rot=(0, 0, 0), m='k_white'):
    with xf(p, loc, rot):
        p.lathe([(0.032, 0), (0.038, 0.085), (0.032, 0.08), (0.028, 0.012), (0.004, 0.01)], (0, 0, 0), m, seg=8)
        p.pipe([(0.036, 0, 0.065), (0.062, 0, 0.06), (0.062, 0, 0.03), (0.034, 0, 0.02)], 0.005, m, n=4)
def lbone(p, a, b, r=0.014, m='k_bone'):
    """long bone with knobbly ends"""
    a, b = Vector(a), Vector(b)
    sw(p, [(a, r * 1.9, r * 1.5), (a.lerp(b, 0.14), r, r), (a.lerp(b, 0.84), r, r), (a.lerp(b, 0.94), r * 1.7, r * 1.4), (b, r * 2.0, r * 1.5)], m, n=5)
def stain(): return kmat('kx_stain', (0.09, 0.03, 0.025), rough=0.7)
def deadlamps(): return [kmat('kx_lamp_r', (0.22, 0.05, 0.04), rough=0.4), kmat('kx_lamp_a', (0.3, 0.2, 0.06), rough=0.4), kmat('kx_lamp_g', (0.07, 0.2, 0.1), rough=0.4), kmat('kx_lamp_w', (0.4, 0.4, 0.36), rough=0.4)]

# ---------------------------------------------------------------------------------------------------------------- 1 console
def console(p):
    W = 0.86; dead = deadlamps()
    body = [(-0.30, 0.08), (-0.30, 0.68), (-0.38, 0.70), (-0.38, 0.76), (-0.08, 0.84), (0.12, 1.25), (0.40, 1.25), (0.40, 0.08)]
    cheek = [(-0.32, 0.0), (-0.32, 0.67), (-0.40, 0.69), (-0.40, 0.775), (-0.085, 0.86), (0.115, 1.27), (0.40, 1.27), (0.40, 0.0)]
    p.extrude(body, -W, W, 'k_metal')
    for sx in (-1, 1): p.extrude(cheek, sx * W, sx * (W + 0.03), 'k_dmetal')
    p.bx((1.7, 0.6, 0.08), (0, 0.07, 0.04), 'k_dmetal', bev=0)                                    # recessed kick plinth
    with panel(p, -0.08, 0.84, 0.12, 1.25):                                                      # upper panel (0.456 up the slope): two CRTs, lamps, annunciator, dials
        for cx, live in ((-0.56, False), (-0.08, True)):
            for sy in (-1, 1): p.bx((0.42, 0.035, 0.04), (cx, 0.2 + sy * 0.1425, 0.02), 'k_dmetal', bev=0)
            for sx in (-1, 1): p.bx((0.035, 0.32, 0.04), (cx + sx * 0.1925, 0.2, 0.02), 'k_dmetal', bev=0)
            p.bx((0.36, 0.26, 0.02), (cx, 0.2, 0.012), 'k_black', bev=0.006)
            if live:                                                                             # a few lines of text still glowing
                for i, ln in enumerate((0.2, 0.26, 0.12, 0.22, 0.05)): p.bx((ln, 0.012, 0.002), (cx - 0.15 + ln / 2, 0.29 - i * 0.035, 0.023), 'k_screen', bev=0)
            else:                                                                                # smashed
                for a, ln in ((10, 0.15), (65, 0.1), (120, 0.13), (170, 0.09), (215, 0.14), (260, 0.08), (310, 0.16)):
                    r = math.radians(a); p.bx((ln, 0.006, 0.002), (cx - 0.04 + math.cos(r) * ln / 2, 0.21 + math.sin(r) * ln / 2, 0.0235), 'k_fab_grey', rot=(0, 0, a), bev=0)
                p.bx((0.04, 0.04, 0.003), (cx - 0.04, 0.21, 0.0235), 'k_fab_grey', rot=(0, 0, 30), bev=0)
        for i in range(13): p.cy(0.026, 0.014, (-0.78 + i * 0.08, 0.415, 0.007), {2: 'k_emit_r', 9: 'k_emit_g'}.get(i, dead[i % 4]), seg=6)
        p.bx((0.56, 0.27, 0.012), (0.52, 0.305, 0.006), 'k_dmetal', bev=0)
        for i in range(7):
            for j in range(4):
                m = {(1, 3): 'k_emit_r', (5, 1): 'k_emit_g'}.get((i, j), dead[(i * 3 + j * 5) % 4] if (i + j) % 5 else 'k_black')
                p.bx((0.06, 0.045, 0.012), (0.31 + i * 0.07, 0.21 + j * 0.062, 0.016), m, bev=0)
        for i, x in enumerate((0.36, 0.52, 0.68)):
            p.cy(0.12, 0.02, (x, 0.085, 0.01), 'k_dmetal', seg=10); p.cy(0.1, 0.004, (x, 0.085, 0.022), 'k_white', seg=10)
            p.bx((0.005, 0.05, 0.003), (x, 0.085, 0.0255), 'k_red', rot=(0, 0, (-50, 20, 75)[i]), bev=0)
    with panel(p, -0.38, 0.76, -0.08, 0.84):                                                     # desk (0.31 deep): toggles, knobs, faders, e-stop, keypad, log book
        p.bx((0.66, 0.16, 0.006), (-0.5, 0.215, 0.003), 'k_dmetal', bev=0)
        for i in range(10):
            for j in range(2):
                x, y, up = -0.77 + i * 0.06, 0.18 + j * 0.07, (i * 7 + j * 3) % 3 != 0
                p.bx((0.022, 0.022, 0.008), (x, y, 0.01), 'k_chrome', bev=0); p.bx((0.008, 0.008, 0.03), (x, y + (0.007 if up else -0.007), 0.027), 'k_chrome', rot=(-25 if up else 25, 0, 0), bev=0)
        for i in range(7): p.cy(0.04, 0.025, (-0.78 + i * 0.075, 0.07, 0.0125), 'k_black', seg=8); p.bx((0.005, 0.018, 0.004), (-0.78 + i * 0.075, 0.078, 0.027), 'k_white', bev=0)
        for i in range(5):
            x = -0.08 + i * 0.05; p.bx((0.01, 0.16, 0.004), (x, 0.17, 0.002), 'k_black', bev=0); p.bx((0.03, 0.02, 0.02), (x, 0.11 + (i * 37 % 11) * 0.011, 0.012), 'k_white', bev=0)
        p.cy(0.1, 0.008, (0.3, 0.2, 0.004), 'k_yellow', seg=10); p.cy(0.065, 0.035, (0.3, 0.2, 0.025), 'k_red', seg=10)
        for i, m in enumerate((dead[2], dead[0], dead[1])): p.bx((0.045, 0.045, 0.015), (0.24 + i * 0.065, 0.07, 0.0075), m, bev=0)
        for i in range(4):
            for j in range(3): p.bx((0.024, 0.024, 0.01), (0.44 + i * 0.032, 0.15 + j * 0.032, 0.005), 'k_white', bev=0)
        p.cy(0.2, 0.003, (0.5, 0.08, 0.0015), stain(), seg=9); p.cy(0.11, 0.003, (0.6, 0.13, 0.0015), stain(), seg=7)
        with xf(p, (0.72, 0.15, 0), (0, 0, 12)):
            p.bx((0.17, 0.24, 0.022), (0, 0, 0.011), 'k_fab_red', bev=0); p.bx((0.15, 0.21, 0.002), (0.02, -0.01, 0.023), 'k_paper', rot=(0, 0, -20), bev=0)
        mug(p, (0.08, 0.05, 0.038), (0, 90, 200))
    # pulled-out keyboard shelf
    p.bx((0.64, 0.012, 0.035), (0.0, -0.301, 0.655), 'k_black', bev=0); p.bx((0.6, 0.3, 0.018), (0.0, -0.345, 0.655), 'k_dmetal', bev=0)
    with xf(p, (0.02, -0.375, 0.664), (0, 0, -6)):
        p.bx((0.46, 0.17, 0.025), (0, 0, 0.0125), 'k_fab_grey', bev=0)
        for j in range(4):
            for i, (a, b) in enumerate(((-0.21, -0.09), (-0.08, 0.1), (0.11, 0.21))):
                if (i, j) != (1, 2): p.bx((b - a, 0.028, 0.008), ((a + b) / 2, -0.055 + j * 0.036, 0.029), 'k_paper', bev=0)
    # access doors on the lower front (hinged on their right edge); the right-hand one stands ajar with its guts pulled out
    for xr, ajar in ((-0.32, 0), (0.25, 0), (0.82, 22)):
        with xf(p, (xr, -0.307, 0.36), (0, 0, ajar)):
            p.bx((0.5, 0.012, 0.5), (-0.25, 0, 0), 'k_fab_grey', bev=0); p.bx((0.02, 0.02, 0.1), (-0.45, -0.014, 0.08), 'k_chrome', bev=0)
            for k in range(5): p.bx((0.34, 0.006, 0.014), (-0.25, -0.008, -0.17 + k * 0.035), 'k_dmetal', bev=0)
    p.bx((0.46, 0.004, 0.46), (0.57, -0.3005, 0.36), 'k_black', bev=0)
    for i in range(4): p.bx((0.012, 0.008, 0.3), (0.42 + i * 0.045, -0.304, 0.42), 'k_green', bev=0)
    for x, w, h in ((-0.63, 0.014, 0.3), (-0.6, 0.024, 0.17), (-0.565, 0.012, 0.42), (-0.52, 0.016, 0.1)): p.bx((w, 0.003, h), (x, -0.3145, 0.612 - h / 2), stain(), bev=0)
    # cable trunking under the front, one lid off, cables dragged out
    for x, w in ((-0.55, 0.6), (0.6, 0.5)): p.bx((w, 0.08, 0.07), (x, -0.27, 0.035), 'k_fab_grey', bev=0)
    p.bx((0.6, 0.08, 0.008), (0.05, -0.27, 0.004), 'k_fab_grey', bev=0)
    for i, m in enumerate(('k_red', 'k_black', 'k_fab_blue')): p.rod((-0.26, -0.29 + i * 0.02, 0.02), (0.36, -0.29 + i * 0.02, 0.02), 0.008, m, n=4)
    p.bx((0.5, 0.085, 0.008), (-0.1, -0.42, 0.004), 'k_fab_grey', rot=(0, 0, 9), bev=0)
    for m, pts in (('k_black', [(0.5, -0.31, 0.22), (0.46, -0.4, 0.1), (0.3, -0.44, 0.012), (0.1, -0.36, 0.012), (0.0, -0.29, 0.02)]),
                   ('k_yellow', [(0.56, -0.31, 0.3), (0.56, -0.42, 0.12), (0.45, -0.47, 0.012), (0.25, -0.4, 0.012), (0.2, -0.29, 0.02)]),
                   ('k_fab_blue', [(0.62, -0.31, 0.18), (0.66, -0.4, 0.06), (0.7, -0.45, 0.012), (0.78, -0.38, 0.012)])): p.pipe(curve(pts), 0.009, m, n=5)
    # left on top: dead beacon, binders
    p.cy(0.1, 0.03, (-0.6, 0.27, 1.265), 'k_dmetal', seg=10); p.sp((0.085, 0.085, 0.1), (-0.6, 0.27, 1.3), dead[1], seg=8)
    p.bx((0.3, 0.22, 0.05), (0.45, 0.27, 1.275), 'k_fab_blue', rot=(0, 0, 8), bev=0); p.bx((0.3, 0.22, 0.05), (0.47, 0.26, 1.325), 'k_fab_grey', rot=(0, 0, -11), bev=0)

# ---------------------------------------------------------------------------------------------------------------- 2 server rack
def server_rack(p):
    Yf, Yb = 0.0, 0.45; yc = (Yf + Yb) / 2; D = Yb - Yf; yF = Yf + 0.03; dead = deadlamps(); G = 'k_fab_grey'
    p.bx((0.62, D, 0.08), (0, yc, 0.04), 'k_dmetal', bev=0.004); p.bx((0.62, D, 0.05), (0, yc, 1.975), 'k_dmetal', bev=0.004)
    for sx in (-1, 1): p.bx((0.025, D, 1.87), (sx * 0.2975, yc, 1.015), 'k_dmetal', bev=0); p.bx((0.03, 0.012, 1.87), (sx * 0.265, yF + 0.006, 1.015), 'k_metal', bev=0)
    p.bx((0.57, 0.02, 1.87), (0, Yb - 0.01, 1.015), 'k_dmetal', bev=0); p.bx((0.57, D - 0.2, 1.87), (0, yc + 0.08, 1.015), 'k_black', bev=0)
    def unit(z0, h, m=G, out=0.0, d=0.2):
        p.bx((0.5, d, h - 0.008), (0, yF - out + d / 2, z0 + h / 2), m, bev=0)
        for sx in (-1, 1):
            for z in (z0 + 0.02, z0 + h - 0.02): p.bx((0.012, 0.004, 0.012), (sx * 0.265, yF - 0.002, z), 'k_chrome', bev=0)
    # power supply
    unit(0.27, 0.13, 'k_dmetal')
    for i in range(6): p.bx((0.22, 0.004, 0.008), (-0.1, yF - 0.002, 0.295 + i * 0.016), 'k_black', bev=0)
    p.bx((0.03, 0.012, 0.05), (0.1, yF - 0.006, 0.335), 'k_red', bev=0); p.bx((0.012, 0.006, 0.012), (0.18, yF - 0.003, 0.35), 'k_emit_r', bev=0); p.bx((0.012, 0.006, 0.012), (0.18, yF - 0.003, 0.32), dead[2], bev=0)
    # two rows of drive bays: one sled pulled half out, one gone
    for r, z0 in enumerate((0.41, 0.59)):
        unit(z0, 0.17, 'k_dmetal')
        for i in range(4):
            x = -0.18 + i * 0.12; zc = z0 + 0.085
            if (r, i) == (1, 2): p.bx((0.105, 0.004, 0.15), (x, yF - 0.002, zc), 'k_black', bev=0); continue
            out = 0.09 if (r, i) == (0, 1) else 0.0
            p.bx((0.105, 0.012 + out, 0.15), (x, yF - 0.006 - out / 2, zc), G, bev=0); p.bx((0.07, 0.012, 0.014), (x, yF - 0.018 - out, zc + 0.04), 'k_dmetal', bev=0)
            p.bx((0.01, 0.004, 0.01), (x - 0.03, yF - 0.014 - out, zc - 0.05), dead[(i + r) % 3], bev=0)
    # blanking plate hanging by one screw
    with xf(p, (-0.24, yF - 0.006, 0.84), (0, 14, 0)): p.bx((0.5, 0.004, 0.085), (0.24, 0, -0.025), G, bev=0)
    p.bx((0.5, 0.004, 0.08), (0, yF + 0.04, 0.815), 'k_black', bev=0)
    # tape unit: two open reels, head block, tape spilled down the front
    z0 = 0.87; unit(z0, 0.54); tape = kmat('kx_tape', (0.2, 0.11, 0.06), rough=0.5)
    p.bx((0.46, 0.006, 0.47), (0, yF - 0.003, z0 + 0.275), 'k_dmetal', bev=0)
    for sx, dt in ((-1, 0.11), (1, 0.17)):
        c = (sx * 0.118, yF - 0.02, z0 + 0.39)
        p.cy(0.2, 0.006, (c[0], yF - 0.009, c[2]), 'k_metal', axis='y', seg=12); p.cy(dt, 0.018, c, tape, axis='y', seg=12); p.cy(0.07, 0.03, (c[0], yF - 0.024, c[2]), 'k_white', axis='y', seg=8)
        bolts(p, (c[0], yF - 0.04, c[2]), 0.02, 'y', 3, 'k_black', d=0.012, h=0.004)
        p.cy(0.028, 0.03, (sx * 0.11, yF - 0.02, z0 + 0.21), 'k_chrome', axis='y', seg=6)
    p.bx((0.16, 0.035, 0.08), (0, yF - 0.02, z0 + 0.19), 'k_metal', bev=0.004)
    sw(p, [((0.2, yF - 0.02, z0 + 0.39), .0015, .006), ((0.125, yF - 0.02, z0 + 0.21), .0015, .006), ((-0.11, yF - 0.02, z0 + 0.195), .0015, .006)], tape, n=4, caps=(0.0, 0.0))
    sw(p, [(q, .0015, .006) for q in curve([(-0.11, yF - 0.02, z0 + 0.195), (-0.17, yF - 0.04, 0.9), (-0.1, yF - 0.06, 0.55), (-0.2, yF - 0.09, 0.3), (-0.08, yF - 0.14, 0.1), (-0.14, yF - 0.22, 0.012), (0.04, yF - 0.3, 0.012), (0.12, yF - 0.2, 0.012)])], tape, n=4, caps=(0.0, 0.0))
    for i, m in enumerate(('k_white', dead[0], dead[3], dead[2], 'k_white')): p.bx((0.032, 0.012, 0.032), (-0.12 + i * 0.06, yF - 0.006, z0 + 0.06), m, bev=0)
    # patch panel with looping patch leads
    unit(1.42, 0.09, 'k_dmetal')
    for i in range(12): p.bx((0.022, 0.006, 0.02), (-0.2 + i * 0.036, yF - 0.003, 1.465), 'k_black', bev=0)
    for m, i, j in (('k_yellow', 1, 6), ('k_fab_blue', 3, 10), ('k_red', 8, 11)):
        x1, x2 = -0.2 + i * 0.036, -0.2 + j * 0.036
        p.pipe(curve([(x1, yF, 1.465), (x1, yF - 0.05, 1.44), ((x1 + x2) / 2, yF - 0.07, 1.35 - 0.01 * (j - i)), (x2, yF - 0.05, 1.44), (x2, yF, 1.465)]), 0.005, m, n=4)
    # unit dragged half out of the rack, two LEDs still lit
    with xf(p, (0.0, yF - 0.08, 1.585), (0, 0, 5)):
        p.bx((0.5, 0.26, 0.12), (0, 0.13, 0), G, bev=0.004); p.bx((0.14, 0.004, 0.04), (-0.14, -0.002, 0.02), 'k_black', bev=0)
        for i in range(10): p.bx((0.012, 0.006, 0.012), (-0.2 + i * 0.03, -0.003, -0.03), {2: 'k_emit_g', 3: 'k_emit_g'}.get(i, dead[i % 3]), bev=0)
        for i in range(4): p.bx((0.02, 0.012, 0.03), (0.06 + i * 0.045, -0.006, 0.02), 'k_chrome', bev=0)
    # vent panel and fan tray
    unit(1.66, 0.13)
    for i in range(6): p.bx((0.4, 0.004, 0.008), (0, yF - 0.002, 1.69 + i * 0.016), 'k_black', bev=0)
    unit(1.80, 0.13, 'k_dmetal')
    for i in range(3):
        x = -0.16 + i * 0.16; p.cy(0.11, 0.006, (x, yF - 0.003, 1.865), 'k_black', axis='y', seg=10)
        for a in (45, -45): p.bx((0.11, 0.006, 0.008), (x, yF - 0.007, 1.865), 'k_chrome', rot=(0, a, 0), bev=0)
    # perforated door: hangs open on its bottom hinge only, sagging
    H = 1.83
    with xf(p, (-0.30, Yf - 0.014, 0.22), (0, 3, -58)):
        zb = -0.12; zm = zb + H / 2
        for x in (0.015, 0.545): p.bx((0.03, 0.02, H), (x, 0, zm), 'k_dmetal', bev=0)
        for z in (zb + 0.015, zb + H - 0.015): p.bx((0.5, 0.02, 0.03), (0.28, 0, z), 'k_dmetal', bev=0)
        for i in range(8): p.bx((0.005, 0.005, H - 0.06), (0.09 + i * 0.055, 0, zm), 'k_dmetal', bev=0)
        for i in range(25): p.bx((0.5, 0.005, 0.006), (0.28, 0, zb + 0.085 + i * 0.07), 'k_dmetal', bev=0)
        p.bx((0.035, 0.03, 0.12), (0.535, -0.02, zm), 'k_metal', bev=0.004)
        for z in (0.0, 1.5): p.cy(0.022, 0.09, (-0.005, 0, z), 'k_metal', seg=6)
    p.bx((0.03, 0.012, 0.09), (-0.315, Yf - 0.01, 1.72), 'k_metal', rot=(0, 0, 30), bev=0)                                 # torn top hinge leaf
    # cable bundle spilling out of the empty bay at the bottom
    for i, (m, x1, x2, yo) in enumerate((('k_black', -0.15, -0.24, -0.34), ('k_fab_blue', -0.05, 0.12, -0.42), ('k_yellow', 0.05, 0.24, -0.3), ('k_black', 0.16, 0.3, -0.18), ('k_fab_grey', -0.2, -0.02, -0.24), ('k_red', 0.0, -0.12, -0.46))):
        p.pipe(curve([(x1, 0.14, 0.26), (x1, 0.05, 0.2), (x1 * 0.9 + x2 * 0.1, -0.03, 0.11), ((x1 + x2) / 2, yo * 0.55, 0.014), (x2, yo, 0.014)]), 0.009 + 0.002 * (i % 2), m, n=5)

# ---------------------------------------------------------------------------------------------------------------- 3 pump
def pump(p):
    yc, zc, G = 0.06, 0.58, 'k_green'
    p.bx((1.36, 0.84, 0.14), (0, 0, 0.07), 'k_conc', bev=0.015); p.bx((1.22, 0.46, 0.05), (-0.03, yc, 0.165), 'k_dmetal', bev=0.004)
    for x in (-0.58, 0.5):
        for sy in (-1, 1): p.cy(0.03, 0.03, (x, yc + sy * 0.19, 0.2), 'k_rust', seg=6)
    # finned motor with fan cowl, feet, terminal box and a conduit torn loose
    p.cy(0.40, 0.46, (-0.34, yc, zc), G, axis='x', seg=14)
    for i in range(16):
        a = 2 * math.pi * i / 16
        p.bx((0.42, 0.012, 0.045), (-0.34, yc + math.cos(a) * 0.21, zc + math.sin(a) * 0.21), 'k_rust' if i in (9, 10, 13, 15) else G, rot=(math.degrees(a) - 90, 0, 0), bev=0)
    p.cy(0.45, 0.11, (-0.625, yc, zc), 'k_dmetal', axis='x', seg=14); p.cy(0.32, 0.006, (-0.682, yc, zc), 'k_black', axis='x', seg=10)
    for a in (0, 60, 120): p.bx((0.008, 0.33, 0.012), (-0.686, yc, zc), 'k_dmetal', rot=(a, 0, 0), bev=0)
    p.cy(0.36, 0.05, (-0.085, yc, zc), G, axis='x', seg=14)
    for x in (-0.5, -0.18): p.bx((0.07, 0.36, 0.22), (x, yc, 0.3), G, bev=0.004)
    p.bx((0.15, 0.13, 0.08), (-0.34, yc - 0.02, zc + 0.25), 'k_dmetal', bev=0.006)
    p.pipe(curve([(-0.34, yc + 0.04, zc + 0.26), (-0.34, yc + 0.2, zc + 0.22), (-0.38, yc + 0.3, 0.5), (-0.44, yc + 0.3, 0.16)]), 0.018, 'k_dmetal', n=6)
    # shaft, coupling guard, bearing housing
    p.cy(0.05, 0.36, (0.1, yc, zc), 'k_chrome', axis='x', seg=8)
    p.cy(0.2, 0.15, (0.02, yc, zc), 'k_yellow', axis='x', seg=10); p.bx((0.15, 0.2, 0.3), (0.02, yc, 0.4), 'k_yellow', bev=0)
    p.cy(0.2, 0.13, (0.175, yc, zc), G, axis='x', seg=10); p.bx((0.11, 0.24, 0.3), (0.175, yc, 0.34), G, bev=0.004)
    # volute casing, axial suction, tangential discharge rising at the front
    p.tube([((x, yc, zc), r, r, None) for x, r in ((0.25, .15), (0.26, .30), (0.29, .33), (0.39, .33), (0.43, .30), (0.45, .19))], G, n=16, ax='x', caps=(0.0, 0.0))
    bolts(p, (0.445, yc, zc), 0.255, 'x', 10, 'k_rust', d=0.03, h=0.035)
    p.bx((0.14, 0.3, 0.12), (0.35, yc, 0.25), G, bev=0.004)
    p.cy(0.2, 0.17, (0.53, yc, zc), G, axis='x', seg=12); flange(p, (0.63, yc, zc), 'x', 0.34, 0.03, G); p.cy(0.19, 0.004, (0.646, yc, zc), 'k_black', axis='x', seg=10)
    xd, yd = 0.34, yc - 0.24
    p.cy(0.17, 0.5, (xd, yd, zc + 0.25), G, seg=12)
    p.cy(0.3, 0.03, (xd, yd, 1.085), G, seg=12); p.cy(0.3, 0.03, (xd, yd, 1.117), 'k_dmetal', seg=12); bolts(p, (xd, yd, 1.1), 0.118, 'z', 8, 'k_rust', d=0.03, h=0.09)
    p.cy(0.16, 0.05, (xd, yd, 1.155), 'k_dmetal', seg=12); p.cy(0.13, 0.004, (xd, yd, 1.181), 'k_black', seg=10)
    p.pipe([(xd, yd - 0.07, 0.86), (xd, yd - 0.14, 0.86), (xd, yd - 0.14, 0.93)], 0.011, 'k_brass', n=5); gauge(p, (xd, yd - 0.14, 0.985), 0.12, -55)
    # rust: streaks down the plinth, a puddle under the gland, scabs on the casing, a drip off the suction flange
    for x, w, h in ((-0.5, 0.05, 0.09), (-0.28, 0.03, 0.115), (0.05, 0.08, 0.07), (0.3, 0.04, 0.12), (0.52, 0.06, 0.1)): p.bx((w, 0.004, h), (x, -0.421, 0.125 - h / 2), 'k_rust', bev=0)
    p.cy(0.34, 0.004, (0.2, -0.22, 0.142), 'k_rust', seg=10); p.cy(0.16, 0.004, (0.4, -0.33, 0.142), 'k_rust', seg=8)
    for a in (200, 255, 320, 20):
        r = math.radians(a); p.sph((0.12, 0.03, 0.2), (0.34, yc + math.cos(r) * 0.322, zc + math.sin(r) * 0.322), 'k_rust', None, seg=6, rot=(a, 0, 0))
    p.bx((0.02, 0.05, 0.2), (0.64, yc, 0.33), 'k_rust', bev=0); p.cy(0.2, 0.004, (0.6, yc, 0.142), 'k_rust', seg=8)
    # left behind: a wrench and a rag
    with xf(p, (-0.45, -0.32, 0.146), (0, 0, 20)): p.bx((0.24, 0.028, 0.01), (0, 0, 0), 'k_metal', bev=0); p.bx((0.055, 0.06, 0.012), (0.13, 0, 0), 'k_metal', bev=0)
    p.sp((0.16, 0.11, 0.035), (0.0, -0.33, 0.15), 'k_fab_red', seg=6)

# ---------------------------------------------------------------------------------------------------------------- 4 valve manifold
def valve_manifold(p):
    yp, hz, zv = 0.04, 1.2, 0.74
    for sx in (-1, 1): p.bx((0.045, 0.045, 1.3), (sx * 0.455, 0.2, 0.65), 'k_dmetal', bev=0); p.bx((0.09, 0.09, 0.008), (sx * 0.455, 0.2, 0.004), 'k_dmetal', bev=0)
    for z in (0.4, 1.02, hz): p.bx((0.95, 0.04, 0.04), (0, 0.2, z), 'k_dmetal', bev=0)
    for x in (-0.15, 0.15): p.bx((0.04, 0.09, 0.04), (x, 0.145, hz), 'k_dmetal', bev=0)
    p.cy(0.15, 0.84, (0, yp, hz), 'k_metal', axis='x', seg=12)
    for sx in (-1, 1): flange(p, (sx * 0.4325, yp, hz), 'x', 0.24, 0.025, 'k_metal')
    p.cy(0.02, 0.09, (0.15, yp, hz + 0.11), 'k_brass', seg=6); gauge(p, (0.15, yp, hz + 0.2), 0.12, 60)
    for i, x in enumerate((-0.3, 0.0, 0.3)):
        leak = i == 2; pm = 'k_rust' if leak else 'k_metal'
        p.cy(0.1, hz, (x, yp, hz / 2), 'k_metal', seg=10); p.cy(0.21, 0.024, (x, yp, 0.012), pm, seg=12); bolts(p, (x, yp, 0.028), 0.082, 'z', 6, 'k_rust', d=0.021, h=0.03); p.cy(0.125, 0.05, (x, yp, hz - 0.085), 'k_metal', seg=10)
        if leak: p.cy(0.104, 0.5, (x, yp, 0.3), 'k_rust', seg=10); p.cy(0.36, 0.004, (x + 0.02, yp - 0.04, 0.002), 'k_rust', seg=10)
        else: p.cy(0.106, 0.06, (x, yp, 0.5), 'k_yellow', seg=10)
        for z in (zv - 0.125, zv + 0.125): flange(p, (x, yp, z), 'z', 0.2, 0.04, pm, k=6)
        p.sp((0.18, 0.18, 0.21), (x, yp, zv), 'k_brass', seg=8)
        p.bx((0.11, 0.03, 0.11), (x, yp - 0.09, zv), 'k_brass', bev=0); p.cy(0.07, 0.08, (x, yp - 0.13, zv), 'k_brass', axis='y', seg=8)
        p.cy(0.022, 0.1, (x, yp - 0.2, zv), 'k_chrome', axis='y', seg=6); handwheel(p, (x, yp - 0.22, zv), 'y', 0.105, 'k_red', a0=i * 0.5)
        for z in (0.4, 1.02): p.pipe([(x - 0.06, 0.2, z), (x - 0.06, yp - 0.02, z), (x, yp - 0.062, z), (x + 0.06, yp - 0.02, z), (x + 0.06, 0.2, z)], 0.007, 'k_chrome', n=3)
    # DO NOT OPERATE tag wired to the middle wheel
    p.rod((0.0, yp - 0.222, zv - 0.1), (0.012, yp - 0.232, zv - 0.17), 0.003, 'k_dmetal', n=3)
    with xf(p, (0.012, yp - 0.234, zv - 0.17), (4, 9, 0)):
        p.bx((0.085, 0.004, 0.14), (0, 0, -0.07), 'k_yellow', bev=0); p.bx((0.085, 0.002, 0.03), (0, -0.003, -0.04), 'k_red', bev=0)
        for k in range(3): p.bx((0.06 - k * 0.012, 0.002, 0.008), (-0.005, -0.003, -0.075 - k * 0.018), 'k_black', bev=0)
    # leaking gland on the right-hand valve
    p.bx((0.03, 0.004, 0.16), (0.3, yp - 0.094, zv - 0.14), 'k_rust', bev=0)

# ---------------------------------------------------------------------------------------------------------------- 5 conveyor
def conveyor(p):
    F = 'k_blue'; tin = kmat('kx_tin', (0.62, 0.62, 0.58), rough=0.3, metal=0.9); dead = deadlamps()
    r, x0, x1, zc = 0.05, -1.05, 0.40, 0.70; arc = [math.pi * i / 5 for i in range(6)]
    p.prism([(x1 + r * math.sin(a), zc + r * math.cos(a)) for a in arc] + [(x0 - r * math.sin(a), zc - r * math.cos(a)) for a in arc], -0.24, 0.24, 'k_rubber')
    p.bx((0.03, 0.482, 0.004), (-0.3, 0, 0.751), 'k_dmetal', rot=(0, 0, 8), bev=0)                                # belt splice
    for x in (x0, x1):
        p.cy(0.035, 0.66, (x, 0, zc), 'k_chrome', axis='y', seg=6)
        for sy in (-1, 1): p.bx((0.09, 0.03, 0.09), (x, sy * 0.305, zc), 'k_dmetal', bev=0.004)
    for x in (-0.6, -0.1): p.cy(0.05, 0.54, (x, 0, 0.6), 'k_metal', axis='y', seg=8)
    for i in range(8):
        if i != 4: p.cy(0.06, 0.54, (0.52 + i * 0.085, 0, 0.72), 'k_metal', axis='y', seg=8)
    with xf(p, (0.75, -0.02, 0.03), (0, 0, 25)): p.cy(0.06, 0.54, (0, 0, 0), 'k_metal', axis='y', seg=8)           # the missing roller, on the floor
    for sy in (-1, 1):
        p.bx((2.3, 0.025, 0.15), (0.0, sy * 0.285, 0.70), F, bev=0.004)
        for x in (-0.95, 0.05, 0.98): p.bx((0.05, 0.05, 0.63), (x, sy * 0.285, 0.315), 'k_dmetal', bev=0); p.bx((0.1, 0.1, 0.01), (x, sy * 0.285, 0.005), 'k_dmetal', bev=0)
        for x in (-0.9, -0.4, 0.1, 0.6, 1.05): p.bx((0.02, 0.02, 0.14), (x, sy * 0.285, 0.845), 'k_dmetal', bev=0)
    for x in (-0.95, 0.05, 0.98): p.bx((0.04, 0.52, 0.04), (x, 0, 0.22), 'k_dmetal', bev=0)
    p.bx((1.93, 0.03, 0.03), (0.015, 0.285, 0.22), 'k_dmetal', bev=0)
    p.rod((-1.1, 0.275, 0.91), (1.12, 0.275, 0.91), 0.011, 'k_chrome', n=6); p.rod((-1.1, -0.275, 0.91), (0.1, -0.275, 0.91), 0.011, 'k_chrome', n=6)
    p.pipe([(0.1, -0.275, 0.91), (0.5, -0.3, 0.88), (0.85, -0.37, 0.72)], 0.011, 'k_chrome', n=6)                 # front guide rail torn off its posts
    # drive: motor + gearbox slung under the infeed end, chain guard up to the head drum
    p.bx((0.34, 0.52, 0.02), (-0.88, 0.0, 0.36), 'k_dmetal', bev=0)
    for sy in (-1, 1): p.bx((0.03, 0.01, 0.28), (-0.75, sy * 0.265, 0.5), 'k_dmetal', bev=0)
    p.cy(0.2, 0.3, (-0.88, 0.05, 0.48), 'k_green', axis='y', seg=12); p.cy(0.21, 0.04, (-0.88, 0.22, 0.48), 'k_dmetal', axis='y', seg=12)
    for i in range(4): p.cy(0.225, 0.012, (-0.88, -0.04 + i * 0.06, 0.48), 'k_green', axis='y', seg=12)
    p.bx((0.18, 0.14, 0.2), (-0.88, -0.17, 0.48), 'k_dmetal', bev=0.008); p.cy(0.04, 0.12, (-0.88, -0.29, 0.48), 'k_chrome', axis='y', seg=6)
    with xf(p, (-0.965, -0.335, 0.59), (0, -37.7, 0)): p.bx((0.13, 0.045, 0.42), (0, 0, 0), 'k_yellow', bev=0.012)
    p.bx((0.12, 0.07, 0.16), (0.3, -0.335, 0.66), 'k_fab_grey', bev=0.006); p.cy(0.05, 0.03, (0.3, -0.385, 0.69), 'k_red', axis='y', seg=8); p.cy(0.025, 0.014, (0.3, -0.376, 0.62), dead[2], axis='y', seg=6)
    # unlabelled sealed tins riding the belt, some toppled, some on the floor
    def can(loc, rot=(0, 0, 0), m=tin):
        with xf(p, loc, rot): p.lathe([(0.037, 0), (0.037, 0.006), (0.035, 0.008), (0.035, 0.102), (0.037, 0.104), (0.037, 0.11)], (0, 0, 0), m, seg=8)
    for x, y in ((-0.85, 0.05), (-0.74, -0.08), (-0.62, 0.1), (-0.52, -0.02), (-0.16, 0.13), (0.12, -0.1), (0.3, 0.06), (0.64, 0.05), (1.02, -0.06)): can((x, y, 0.75))
    for (x, y, z), a, m in (((-0.38, 0.1, 0.787), 40, tin), ((0.0, 0.12, 0.787), -70, tin), ((0.9, 0.16, 0.787), 8, 'k_rust'), ((0.3, 0.02, 0.037), 60, tin), ((-0.42, -0.37, 0.037), 95, tin)): can((x, y, z), (90, 0, a), m)

# ---------------------------------------------------------------------------------------------------------------- 6 cage
def cage(p):
    X, Yf, Yb, z0, z1, M, B = 0.68, -0.30, 0.48, 0.15, 1.40, 'k_dmetal', 'k_metal'; D = Yb - Yf; yc = (Yf + Yb) / 2; H = z1 - z0; zm = (z0 + z1) / 2; rnd = random.Random(3)
    for x in (-0.56, 0.0, 0.56): p.bx((0.1, D + 0.02, 0.1), (x, yc, 0.05), 'k_wood', bev=0.006)                    # skids
    p.bx((2 * X + 0.02, D + 0.02, 0.05), (0, yc, 0.125), M, bev=0.004)
    for sx in (-1, 1):
        for y in (Yf, Yb): p.bx((0.04, 0.04, H), (sx * X, y, zm), M, bev=0)
        p.pipe([(sx * 0.4, yc - 0.15, z1 + 0.03), (sx * 0.4, yc - 0.15, z1 + 0.09), (sx * 0.4, yc + 0.15, z1 + 0.09), (sx * 0.4, yc + 0.15, z1 + 0.03)], 0.01, B, n=5)
    p.bx((2 * X + 0.06, D + 0.06, 0.035), (0, yc, z1 + 0.0175), M, bev=0.006); p.bx((2 * X, 0.012, H), (0, Yb, zm), B, bev=0)
    ys = [Yf + 0.065 * (i + 1) for i in range(11)]
    for y in ys: bar(p, (-X, y, z0), (-X, y, z1), 0.009, B)
    p.bx((0.012, D, 0.03), (-X, yc, 0.78), M, bev=0)
    # +X side: bars forced outward from the inside, one snapped, the mid rail torn in two
    for i, y in enumerate(ys):
        d = (y - 0.06) / 0.15; b = 0.1 * math.exp(-d * d); ps = 0.05 * d * math.exp(-d * d)
        if i == 5:
            p.pipe([(X, y, z0), (X + 0.04, y, z0 + 0.3), (X + 0.1, y - 0.02, z0 + 0.43)], 0.009, B, n=5); p.pipe([(X, y, z1), (X + 0.03, y, z1 - 0.3), (X + 0.085, y + 0.02, z1 - 0.46)], 0.009, B, n=5)
        elif b < 0.008: bar(p, (X, y, z0), (X, y, z1), 0.009, B)
        else: p.pipe(curve([(X, y, z0), (X + b * 0.7, y + ps, z0 + H * 0.28), (X + b, y + ps * 1.3, z0 + H * 0.5), (X + b * 0.7, y + ps, z0 + H * 0.74), (X, y, z1)]), 0.009, B, n=5)
    p.bx((0.012, 0.22, 0.03), (X + 0.025, Yf + 0.11, 0.78), M, rot=(0, 0, -13), bev=0); p.bx((0.012, 0.2, 0.03), (X + 0.02, Yb - 0.1, 0.78), M, rot=(0, 0, 11), bev=0)
    # front: fixed bars, door jambs, door swung right back and hanging off its top hinge, snapped padlock on the hasp
    xh, xo = -0.05, 0.50
    for x in (xh, xo): p.bx((0.03, 0.03, H), (x, Yf, zm), M, bev=0)
    for x in [-X + 0.07 * (i + 1) for i in range(8)] + [0.59]: bar(p, (x, Yf, z0), (x, Yf, z1), 0.009, B)
    p.bx((X + xh, 0.012, 0.03), ((-X + xh) / 2, Yf, 0.78), M, bev=0)
    with xf(p, (xh, Yf - 0.045, 1.28), (0, 4, -162)):
        w, zb, zt = 0.53, -1.1, 0.09
        for x in (0.0125, w - 0.0125): p.bx((0.025, 0.025, zt - zb), (x, 0, (zb + zt) / 2), M, bev=0)
        for z in (zb, zt, (zb + zt) / 2): p.bx((w, 0.025, 0.025), (w / 2, 0, z), M, bev=0)
        for i in range(6): bar(p, (0.075 + i * 0.076, 0, zb), (0.075 + i * 0.076, 0, zt), 0.009, B)
        p.bx((0.06, 0.012, 0.09), (w - 0.03, 0.018, -0.5), B, bev=0)
    p.bx((0.06, 0.012, 0.035), (xo, Yf - 0.02, 0.8), B, bev=0)
    p.bx((0.055, 0.024, 0.05), (xo + 0.004, Yf - 0.034, 0.722), 'k_brass', rot=(0, 16, 0), bev=0.004)
    p.pipe([(xo - 0.012, Yf - 0.034, 0.745), (xo - 0.014, Yf - 0.034, 0.79), (xo + 0.012, Yf - 0.034, 0.803), (xo + 0.034, Yf - 0.034, 0.785)], 0.006, 'k_chrome', n=4)
    with xf(p, (-0.52, Yf - 0.013, 1.12), (0, -14, 0)):                                                            # LIVE ANIMAL placard, hanging by one corner
        p.bx((0.36, 0.004, 0.16), (0.14, 0, -0.06), 'k_yellow', bev=0); p.bx((0.28, 0.002, 0.035), (0.14, -0.003, -0.03), 'k_black', bev=0); p.bx((0.2, 0.002, 0.02), (0.14, -0.003, -0.085), 'k_black', bev=0)
    # inside: straw, a tipped feeding bowl, a gnawed bone, a dark stain, claw marks down the back plate
    straw = kmat('kx_straw', (0.6, 0.47, 0.2), rough=0.95)
    for x, y, a, b in ((-0.3, 0.2, 0.62, 0.45), (0.22, 0.27, 0.5, 0.36), (-0.1, -0.05, 0.42, 0.3)): p.sp((a, b, 0.08), (x, y, 0.155), straw, seg=7)
    for i in range(24):
        x, y, a, ln = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.34, 0.42), rnd.uniform(0, math.pi), rnd.uniform(0.1, 0.24); dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        p.rod((x - dx, y - dy, 0.16 + rnd.uniform(0, 0.03)), (x + dx, y + dy, 0.16 + rnd.uniform(0, 0.06)), 0.004, straw, n=3)
    with xf(p, (0.3, -0.1, 0.188), (165, 0, 30)): p.lathe([(0.07, 0), (0.11, 0.05), (0.1, 0.05), (0.065, 0.01), (0.005, 0.01)], (0, 0, -0.025), B, seg=10)
    lbone(p, (-0.38, -0.08, 0.168), (-0.16, -0.2, 0.168), 0.012)
    p.cy(0.42, 0.003, (0.12, 0.12, 0.1515), stain(), seg=9)
    for i in range(4): p.bx((0.012, 0.004, 0.42 - i * 0.04), (-0.25 + i * 0.05, Yb - 0.008, 0.92), 'k_chrome', rot=(0, 18, 0), bev=0)

# ---------------------------------------------------------------------------------------------------------------- 7 specimen tube
def specimen_tube(p):
    dead = deadlamps(); flesh = kmat('kx_specimen', (0.42, 0.38, 0.3), rough=0.6)
    p.lathe([(0.44, 0), (0.44, 0.05), (0.40, 0.08), (0.40, 0.30), (0.36, 0.34), (0.33, 0.36), (0.33, 0.40)], (0, 0, 0), 'k_metal', seg=16)
    p.cy(0.81, 0.04, (0, 0, 0.17), 'k_dmetal', seg=16); bolts(p, (0, 0, 0.055), 0.42, 'z', 12, 'k_dmetal', d=0.025, h=0.02)
    p.lathe([(0.33, 1.78), (0.33, 1.82), (0.37, 1.84), (0.37, 1.96), (0.30, 2.02), (0.12, 2.06), (0.12, 2.10)], (0, 0, 0), 'k_metal', seg=16)
    p.cy(0.745, 0.03, (0, 0, 1.9), 'k_dmetal', seg=16); p.bx((0.13, 0.13, 0.07), (0, 0, 2.12), 'k_dmetal', bev=0.008)
    for i in range(4):
        a = math.radians(45 + 90 * i); p.cy(0.024, 1.46, (math.cos(a) * 0.345, math.sin(a) * 0.345, 1.09), 'k_chrome', seg=6)
    for sx in (-1, 1):                                                                                             # feed pipes over the back and down to the base
        p.pipe([(sx * 0.14, 0.12, 2.0), (sx * 0.14, 0.12, 2.12), (sx * 0.14, 0.4, 2.12), (sx * 0.14, 0.4, 0.3), (sx * 0.14, 0.33, 0.24)], 0.026, 'k_dmetal', n=6)
        for z in (0.7, 1.5): p.bx((0.08, 0.06, 0.03), (sx * 0.14, 0.38, z), 'k_metal', bev=0)
    handwheel(p, (0.14, 0.44, 1.1), 'y', 0.055, 'k_red', spokes=4)
    # control box on the front of the base: one lamp still alive
    with xf(p, (0, -0.4, 0.2), (-14, 0, 0)):
        p.bx((0.3, 0.07, 0.17), (0, 0, 0), 'k_dmetal', bev=0.006); p.cy(0.07, 0.006, (-0.08, -0.037, 0.02), 'k_white', axis='y', seg=8); p.bx((0.004, 0.004, 0.03), (-0.08, -0.042, 0.02), 'k_red', rot=(0, 40, 0), bev=0)
        for i, m in enumerate(('k_emit_g', dead[0], dead[1], dead[0])): p.cy(0.02, 0.012, (0.01 + i * 0.035, -0.036, 0.045), m, axis='y', seg=6)
        for i in range(3): p.bx((0.02, 0.014, 0.03), (0.02 + i * 0.045, -0.04, -0.02), 'k_chrome', bev=0)
    # the thing in the tank: curled up, big-headed, too many joints, tethered to the cap
    sw(p, [((0, -0.07, 0.6), .018), ((0, 0.06, 0.68), .04), ((0, 0.13, 0.84), .085, .08), ((0, 0.15, 1.0), .11, .1), ((0, 0.1, 1.15), .1, .09), ((0, 0.0, 1.24), .07), ((0, -0.09, 1.21), .1, .105), ((0, -0.15, 1.12), .07, .06)], flesh, n=9)
    for sx in (-1, 1):
        sw(p, [((sx * 0.09, 0.06, 1.12), .035), ((sx * 0.13, -0.08, 0.99), .022), ((sx * 0.07, -0.16, 1.06), .016), ((sx * 0.03, -0.2, 1.0), .007)], flesh, n=6)
        sw(p, [((sx * 0.08, 0.1, 0.84), .05), ((sx * 0.12, -0.12, 0.94), .03), ((sx * 0.08, -0.1, 0.74), .02), ((sx * 0.1, -0.19, 0.68), .008)], flesh, n=6)
        p.sp(0.035, (sx * 0.05, -0.17, 1.14), 'k_black', seg=6)
    sw(p, [((0.03, 0.2, 1.05), .02), ((0.1, 0.22, 0.9), .014), ((0.06, 0.2, 0.74), .006)], flesh, n=5)             # a third arm off the back
    p.pipe(curve([(0, -0.03, 0.93), (-0.1, -0.16, 0.86), (-0.2, -0.02, 1.1), (-0.14, 0.14, 1.4), (-0.02, 0.05, 1.62), (0, 0.02, 1.8)]), 0.012, flesh, n=5)
    p.rough(0.008, 14.0, mats=[flesh])
    if SHOW_GLASS:
        p.lathe([(0.285, 0.385), (0.285, 1.5)], (0, 0, 0), 'k_water', seg=16); p.lathe([(0.30, 0.38), (0.30, 1.80)], (0, 0, 0), 'k_glass', seg=16)
    # a crack starred across the glass from the inside, and what has leaked
    g = lambda a, z: (0.304 * math.sin(math.radians(a)), -0.304 * math.cos(math.radians(a)), z)
    for pts in ([(38, 1.2), (30, 1.08), (36, 0.95), (27, 0.8), (31, 0.62)], [(38, 1.2), (48, 1.3), (44, 1.42)], [(38, 1.2), (52, 1.13), (60, 1.17)], [(30, 1.08), (18, 1.04), (12, 1.1)], [(36, 0.95), (46, 0.88)]):
        p.pipe([g(a, z) for a, z in pts], 0.004, 'k_white', n=3)
    p.cy(0.34, 0.004, (0.25, -0.28, 0.002), 'k_water', seg=10)

# ---------------------------------------------------------------------------------------------------------------- 8 lab bench
def lab_bench(p):
    top = kmat('kx_epoxy', (0.06, 0.065, 0.07), rough=0.45); C, Wh, G = 'k_fab_grey', 'k_white', 'k_glass'; liq = kmat('kx_reagent', (0.3, 0.42, 0.12), rough=0.3)
    # worktop with a real sink hole (x 0.32..0.78, y -0.22..0.20), basin, carcass
    for sz, lc in (((1.22, 0.75, 0.04), (-0.29, 0, 0.88)), ((0.12, 0.75, 0.04), (0.84, 0, 0.88)), ((0.46, 0.155, 0.04), (0.55, -0.2975, 0.88)), ((0.46, 0.175, 0.04), (0.55, 0.2875, 0.88))): p.bx(sz, lc, top, bev=0)
    p.bx((0.46, 0.42, 0.01), (0.55, -0.01, 0.735), 'k_metal', bev=0)
    for sz, lc in (((0.46, 0.01, 0.15), (0.55, -0.215, 0.81)), ((0.46, 0.01, 0.15), (0.55, 0.195, 0.81)), ((0.01, 0.42, 0.15), (0.325, -0.01, 0.81)), ((0.01, 0.42, 0.15), (0.775, -0.01, 0.81))): p.bx(sz, lc, 'k_metal', bev=0)
    p.cy(0.05, 0.004, (0.55, -0.01, 0.742), 'k_black', seg=8); p.cy(0.26, 0.003, (0.6, 0.03, 0.7415), stain(), seg=8)
    p.bx((1.16, 0.68, 0.76), (-0.29, 0.02, 0.48), C, bev=0)
    for sz, lc in (((0.58, 0.02, 0.76), (0.58, -0.31, 0.48)), ((0.02, 0.68, 0.76), (0.86, 0.02, 0.48)), ((0.58, 0.02, 0.76), (0.58, 0.35, 0.48))): p.bx(sz, lc, C, bev=0)
    p.bx((1.7, 0.6, 0.1), (0, 0.04, 0.05), 'k_dmetal', bev=0)
    # fronts: cupboard pair, drawer stack (one pulled out), sink cupboard with a door ajar
    def door(xh, sgn, ang=0):
        with xf(p, (xh, -0.325, 0.47), (0, 0, ang)): p.bx((0.275, 0.016, 0.7), (sgn * 0.14, 0, 0), Wh, bev=0.004); p.bx((0.014, 0.02, 0.12), (sgn * 0.24, -0.016, 0.2), 'k_chrome', bev=0)
    door(-0.865, 1); door(-0.295, -1); door(0.295, 1); door(0.865, -1, 24)
    p.bx((0.26, 0.004, 0.68), (0.72, -0.321, 0.47), 'k_black', bev=0)
    for i in range(4):
        z = 0.205 + i * 0.176; out = 0.15 if i == 2 else 0.0
        if out:
            p.bx((0.54, 0.004, 0.16), (0, -0.321, z), 'k_black', bev=0); p.bx((0.5, 0.3, 0.01), (0, -0.33 - out + 0.15, z - 0.07), C, bev=0)
            for sx in (-1, 1): p.bx((0.012, 0.3, 0.12), (sx * 0.256, -0.33 - out + 0.15, z - 0.015), C, bev=0)
            p.bx((0.12, 0.08, 0.03), (-0.12, -0.42, z - 0.05), Wh, bev=0); p.bx((0.14, 0.1, 0.02), (0.1, -0.4, z - 0.055), 'k_fab_blue', rot=(0, 0, 15), bev=0); p.rod((-0.2, -0.36, z - 0.055), (0.0, -0.44, z - 0.055), 0.006, G, n=5)
        p.bx((0.55, 0.016, 0.165), (0, -0.325 - out, z), Wh, bev=0.004); p.bx((0.16, 0.02, 0.014), (0, -0.341 - out, z + 0.03), 'k_chrome', bev=0)
    # gooseneck tap behind the sink
    p.cy(0.05, 0.02, (0.55, 0.3, 0.91), 'k_chrome', seg=8)
    p.pipe(curve([(0.55, 0.3, 0.9), (0.55, 0.3, 1.2), (0.55, 0.25, 1.28), (0.55, 0.14, 1.28), (0.55, 0.09, 1.22), (0.55, 0.09, 1.16)]), 0.013, 'k_chrome', n=6)
    for sx in (-1, 1): p.cy(0.03, 0.05, (0.55 + sx * 0.09, 0.3, 0.925), 'k_chrome', seg=6); p.rod((0.55 + sx * 0.09, 0.3, 0.955), (0.55 + sx * 0.13, 0.27, 0.96), 0.006, 'k_chrome', n=4)
    # microscope
    mx, my = -0.6, 0.05
    p.bx((0.15, 0.2, 0.03), (mx, my, 0.915), 'k_dmetal', bev=0.008)
    sw(p, [((mx, my + 0.08, 0.93), .022, .028), ((mx, my + 0.11, 1.06), .02, .025), ((mx, my + 0.08, 1.18), .022, .03), ((mx, my + 0.0, 1.21), .025, .03)], 'k_dmetal', n=6, sq=3)
    p.bx((0.12, 0.12, 0.012), (mx, my - 0.01, 1.03), 'k_dmetal', bev=0); p.cy(0.03, 0.004, (mx, my - 0.01, 1.037), 'k_white', seg=6)
    p.cy(0.05, 0.02, (mx, my - 0.01, 1.14), 'k_chrome', seg=8)
    for a, b in (((mx, my - 0.01, 1.13), (mx, my - 0.01, 1.07)), ((mx + 0.015, my - 0.02, 1.13), (mx + 0.04, my - 0.035, 1.085))): p.rod(a, b, 0.009, 'k_chrome', n=5)
    p.rod((mx, my - 0.0, 1.2), (mx, my - 0.1, 1.34), 0.017, 'k_dmetal', n=6); p.rod((mx, my - 0.1, 1.34), (mx, my - 0.12, 1.368), 0.021, 'k_black', n=6)
    p.cy(0.045, 0.19, (mx, my + 0.1, 1.0), 'k_chrome', axis='x', seg=8); p.cy(0.04, 0.02, (mx, my - 0.01, 0.95), 'k_white', seg=6)
    # test-tube rack: one tube missing, one rolled away
    rx, ry = -0.15, 0.22
    for z in (0.908, 0.98): p.bx((0.32, 0.07, 0.014), (rx, ry, z), 'k_wood_l', bev=0)
    for sx in (-1, 1): p.bx((0.014, 0.07, 0.09), (rx + sx * 0.153, ry, 0.945), 'k_wood_l', bev=0)
    for i in range(6):
        if i == 4: continue
        x = rx - 0.115 + i * 0.046; p.cy(0.02, 0.13, (x, ry, 0.985), G, seg=6)
        if i % 2 == 0: p.cy(0.014, 0.045, (x, ry, 0.945), ('k_red', liq, 'k_yellow')[i // 2], seg=6)
    with xf(p, (0.08, 0.15, 0.91), (0, 90, 35)): p.cy(0.02, 0.13, (0, 0, 0), G, seg=6)
    # glassware: conical flask with dregs, beaker, retort stand with a round flask, a flask on its side
    p.lathe([(0.055, 0), (0.058, 0.01), (0.018, 0.11), (0.018, 0.15), (0.023, 0.155)], (-0.35, -0.12, 0.9), G, seg=10); p.lathe([(0.05, 0.004), (0.05, 0.012), (0.034, 0.055)], (-0.35, -0.12, 0.9), liq, seg=10)
    p.lathe([(0.04, 0), (0.04, 0.09), (0.044, 0.095)], (0.12, 0.26, 0.9), G, seg=10)
    sx_, sy_ = 0.2, 0.05
    p.bx((0.16, 0.11, 0.012), (sx_, sy_, 0.906), 'k_dmetal', bev=0); p.cy(0.012, 0.5, (sx_, sy_ + 0.04, 1.15), 'k_chrome', seg=6)
    p.rod((sx_, sy_ + 0.04, 1.2), (sx_, sy_ - 0.05, 1.2), 0.007, 'k_chrome', n=4); p.bx((0.03, 0.03, 0.03), (sx_, sy_ + 0.04, 1.2), 'k_dmetal', bev=0)
    p.sp(0.11, (sx_, sy_ - 0.05, 1.12), G, seg=8); p.cy(0.03, 0.1, (sx_, sy_ - 0.05, 1.2), G, seg=8); p.sp((0.1, 0.1, 0.05), (sx_, sy_ - 0.05, 1.09), 'k_red', seg=8)
    with xf(p, (-0.86, -0.02, 0.955), (0, 90, 25)): p.lathe([(0.055, 0), (0.058, 0.01), (0.018, 0.11), (0.018, 0.15), (0.023, 0.155)], (0, 0, 0), G, seg=10)
    # clipboard
    with xf(p, (-0.72, -0.2, 0.9), (0, 0, 14)):
        p.bx((0.23, 0.32, 0.006), (0, 0, 0.003), 'k_wood', bev=0); p.bx((0.21, 0.28, 0.002), (0, -0.01, 0.007), 'k_paper', bev=0); p.bx((0.1, 0.03, 0.012), (0, 0.14, 0.012), 'k_metal', bev=0)
        for k in range(5): p.bx((0.16 - (k % 2) * 0.05, 0.008, 0.001), (-0.01 - (k % 2) * 0.025, 0.07 - k * 0.035, 0.0085), 'k_fab_grey', bev=0)
    # the broken flask: jagged stump, shards, a spill that ran off the front edge and down the drawers
    bx_, by_ = 0.02, -0.2
    p.lathe([(0.05, 0), (0.056, 0.01), (0.044, 0.045), (0.038, 0.04), (0.046, 0.012), (0.01, 0.008)], (bx_, by_, 0.9), G, seg=8)
    for a in (20, 110, 200, 300): p.spike((bx_ + math.cos(math.radians(a)) * 0.042, by_ + math.sin(math.radians(a)) * 0.042, 0.94), (bx_ + math.cos(math.radians(a + 25)) * 0.03, by_ + math.sin(math.radians(a + 25)) * 0.03, 0.985 + (a % 3) * 0.012), 0.012, G, None, n=3)
    for i, (dx, dy, a) in enumerate(((0.1, 0.04, 20), (0.14, -0.06, 70), (-0.09, -0.05, 130), (0.05, -0.11, 40), (-0.04, 0.1, 95), (0.2, 0.02, 160))): p.bx((0.05 - i * 0.004, 0.022, 0.003), (bx_ + dx, by_ + dy, 0.903), G, rot=(8, 6, a), bev=0)
    p.cy(0.3, 0.003, (bx_ + 0.03, by_ - 0.01, 0.9015), liq, seg=9)
    for x, h in ((-0.04, 0.3), (0.03, 0.42), (0.09, 0.2)): p.bx((0.03, 0.004, h), (x, -0.377, 0.9 - h / 2), liq, bev=0)

# ---------------------------------------------------------------------------------------------------------------- 9 mine cart
def minecart(p):
    rnd = random.Random(7); R = 'k_rust'; salt = kmat('kx_salt', (0.62, 0.6, 0.57), rough=0.5)
    for i, y in enumerate((-0.5, -0.17, 0.17, 0.5)): p.bx((0.76, 0.13, 0.06), (0.01 * (i % 2), y, 0.03), 'k_wood_d', rot=(0, 0, (2, -3, 1, -2)[i]), bev=0.006)
    for sx in (-1, 1):
        for sz, z, m in (((0.05, 1.3, 0.012), 0.066, R), ((0.012, 1.3, 0.036), 0.09, R), ((0.028, 1.3, 0.018), 0.117, 'k_dmetal')): p.bx(sz, (sx * 0.26, 0, z), m, bev=0)
        for y in (-0.5, -0.17, 0.17, 0.5):
            for o in (-0.032, 0.032): p.bx((0.016, 0.016, 0.014), (sx * 0.26 + o, y, 0.074), 'k_dmetal', bev=0)
    zw = 0.246
    for y in (-0.3, 0.3):
        p.cy(0.045, 0.6, (0, y, zw), R, axis='x', seg=6)
        for sx in (-1, 1):
            p.cy(0.24, 0.05, (sx * 0.262, y, zw), 'k_dmetal', axis='x', seg=12); p.cy(0.29, 0.014, (sx * 0.232, y, zw), 'k_dmetal', axis='x', seg=12); p.cy(0.1, 0.03, (sx * 0.298, y, zw), R, axis='x', seg=8)
            p.bx((0.05, 0.12, 0.12), (sx * 0.17, y, zw + 0.035), 'k_dmetal', bev=0)
    for sx in (-1, 1): p.bx((0.05, 1.04, 0.07), (sx * 0.17, 0, 0.375), 'k_dmetal', bev=0)
    for sy in (-1, 1): p.bx((0.44, 0.05, 0.09), (0, sy * 0.52, 0.375), 'k_dmetal', bev=0.004); p.bx((0.16, 0.06, 0.08), (0, sy * 0.575, 0.375), R, bev=0.006)
    ring(p, (0, -0.635, 0.35), 0.035, 'x', 0.008, 'k_dmetal', k=8, n=4)
    # the tub: sloped plate sides, stiffener ribs, angle-iron rim, a riveted patch
    for sx in (-1, 1):
        p.prism([(sx * 0.24, 0.41), (sx * 0.252, 0.41), (sx * 0.392, 0.92), (sx * 0.38, 0.92)], -0.5, 0.5, R)
        for y in (-0.3, 0.0, 0.3): p.prism([(sx * 0.252, 0.41), (sx * 0.272, 0.41), (sx * 0.412, 0.92), (sx * 0.392, 0.92)], y - 0.02, y + 0.02, 'k_dmetal')
        p.bx((0.035, 1.05, 0.03), (sx * 0.392, 0, 0.925), 'k_dmetal', bev=0)
    for sy in (-1, 1):
        p.prism([(-0.25, 0.41), (0.25, 0.41), (0.39, 0.92), (-0.39, 0.92)], sy * 0.5, sy * 0.512, R); p.bx((0.82, 0.03, 0.03), (0, sy * 0.51, 0.925), 'k_dmetal', bev=0)
        p.bx((0.04, 0.012, 0.5), (0, sy * 0.52, 0.66), 'k_dmetal', bev=0)
    p.bx((0.5, 1.0, 0.012), (0, 0, 0.416), R, bev=0)
    p.bx((0.16, 0.006, 0.14), (-0.17, -0.515, 0.6), 'k_dmetal', rot=(0, 6, 0), bev=0)
    for dx in (-0.06, 0.06):
        for dz in (-0.05, 0.05): p.bx((0.014, 0.008, 0.014), (-0.17 + dx, -0.52, 0.6 + dz), R, bev=0)
    # half a load of rock salt, a few lumps shaken out onto the track
    p.prism([(-0.29, 0.6), (0.29, 0.6), (0.31, 0.68), (-0.31, 0.68)], -0.495, 0.495, salt)
    for i in range(26):
        x, y = rnd.uniform(-0.25, 0.25), rnd.uniform(-0.43, 0.43); s = rnd.uniform(0.08, 0.17)
        rock(p, (s, s * rnd.uniform(0.7, 1.1), s * rnd.uniform(0.6, 0.9)), (x, y, 0.69 + 0.07 * (1 - abs(x) / 0.3) * rnd.uniform(0.3, 1)), 'k_white' if i % 3 else salt, rnd)
    for x, y, s in ((-0.34, -0.58, 0.08), (0.37, -0.4, 0.06), (0.3, -0.6, 0.1), (-0.12, -0.6, 0.05), (0.36, 0.1, 0.07)): rock(p, (s, s, s * 0.8), (x, y, s * 0.5 + (0.06 if abs(y + 0.5) < 0.07 else 0)), 'k_white', rnd)
    # pickaxe leaning in the load, head over the end rim
    b, t = Vector((0.1, 0.25, 0.66)), Vector((-0.01, -0.59, 0.985))
    p.rod(b, t, 0.017, 'k_wood_l', n=6); p.bx((0.06, 0.05, 0.05), t, 'k_dmetal', rot=(20, 0, 0), bev=0.006)
    sw(p, [(t + Vector((-0.26, 0.02, -0.08)), .005), (t + Vector((-0.13, 0, -0.015)), .016, .02), (t, .022, .028), (t + Vector((0.13, 0, -0.015)), .016, .02), (t + Vector((0.26, 0.02, -0.08)), .005)], 'k_dmetal', n=6, caps=(0.0, 0.0), sq=3)

# ---------------------------------------------------------------------------------------------------------------- 10 bone pile
def skull(p, loc, rot, jaw=True, s=1.0):
    """human skull, cranium centre at the origin, facing -Y"""
    with xf(p, loc, rot, (s, s, s)):
        p.sp((0.15, 0.185, 0.145), (0, 0.02, 0.03), 'k_bone', seg=10)
        p.bx((0.112, 0.07, 0.09), (0, -0.052, -0.035), 'k_bone', bev=0); p.bx((0.125, 0.022, 0.018), (0, -0.082, 0.018), 'k_bone', bev=0)
        for sx in (-1, 1):
            p.cy(0.044, 0.012, (sx * 0.03, -0.086, -0.012), 'k_black', axis='y', seg=6); p.bx((0.02, 0.055, 0.018), (sx * 0.064, -0.045, -0.034), 'k_bone', bev=0)
        p.prism([(-0.013, -0.056), (0.013, -0.056), (0, -0.028)], -0.092, -0.08, 'k_black')
        p.bx((0.075, 0.03, 0.02), (0, -0.076, -0.086), 'k_bone', bev=0); p.bx((0.064, 0.004, 0.012), (0, -0.092, -0.09), 'k_white', bev=0)
        if jaw:
            sw(p, [((-0.056, 0.005, -0.055), .007, .014), ((-0.05, -0.04, -0.108), .007, .012), ((0, -0.085, -0.118), .012, .013), ((0.05, -0.04, -0.108), .007, .012), ((0.056, 0.005, -0.055), .007, .014)], 'k_bone', n=4, caps=(0.0, 0.0))
            p.bx((0.05, 0.004, 0.01), (0, -0.094, -0.106), 'k_white', bev=0)
def ribcage(p, loc, rot):
    """lying on its back: spine along Y on the ground, ribs arching up to the breastbone"""
    with xf(p, loc, rot):
        for i in range(9): p.bx((0.032, 0.03, 0.03), (0, -0.17 + i * 0.042, 0.015), 'k_bone', bev=0)
        for i in range(6):
            y = -0.13 + i * 0.052; R = 0.1 + 0.028 * math.sin(math.pi * (i + 0.5) / 6)
            for sx in (-1, 1):
                if (i, sx) in ((4, 1), (1, -1)): continue
                p.sweep([((sx * R * math.sin(a), y + 0.035 * math.sin(a), 0.02 + R * (1 - math.cos(a))), 0.009, 0.005, None) for a in [math.radians(d) for d in (8, 45, 85, 125, 162)]], 'k_bone', n=4, caps=(0.0, 0.0))
        p.bx((0.06, 0.23, 0.014), (0, 0.035, 0.238), 'k_bone', bev=0)
def pelvis(p, loc, rot):
    with xf(p, loc, rot):
        for sx in (-1, 1):
            p.sph((0.13, 0.035, 0.125), (sx * 0.075, 0.0, 0.03), 'k_bone', None, seg=6, rot=(15, sx * 20, sx * -25)); p.cy(0.04, 0.02, (sx * 0.1, -0.03, -0.03), 'k_black', axis='y', seg=6)
        p.bx((0.06, 0.04, 0.09), (0, 0.03, 0.01), 'k_bone', bev=0.01)
        p.pipe([(-0.085, -0.01, -0.04), (-0.035, -0.065, -0.07), (0.035, -0.065, -0.07), (0.085, -0.01, -0.04)], 0.012, 'k_bone', n=5)
def bone_pile(p):
    rnd = random.Random(11); dark = kmat('kx_bonedark', (0.3, 0.26, 0.2), rough=0.95); prof = [(0.58, 0), (0.52, 0.1), (0.4, 0.2), (0.24, 0.28), (0.08, 0.32)]; cy0 = 0.06
    hgt = lambda x, y: interp([(r, z) for r, z in prof[::-1]], math.hypot(x / 1.06, (y - cy0) / 0.88))[0]
    with xf(p, (0, cy0, 0), (0, 0, 0), (1.06, 0.88, 1.0)): p.lathe(prof, (0, 0, 0), dark, seg=12)
    p.rough(0.02, 7.0, mats=[dark])
    # the big readable pieces first: a ribcage, a pelvis, skulls round the slopes
    ribcage(p, (-0.3, 0.12, 0.2), (-14, 22, 28)); pelvis(p, (0.33, 0.24, 0.27), (-40, 10, -25))
    for (x, y), rot, jaw in (((-0.42, -0.24), (12, -20, 50), True), ((0.44, -0.14), (10, 78, -35), False), ((0.14, -0.4), (-30, 6, -12), True), ((-0.08, -0.36), (150, 20, 80), False), ((0.52, 0.2), (0, -30, -70), False)):
        skull(p, (x, y, hgt(x, y) + 0.085), rot, jaw)
    skull(p, (0.02, 0.0, 0.44), (-6, 4, 6), True, 1.05)                                                             # one on top, looking at you
    n = 0
    while n < 16:
        a, rr, yaw, L = rnd.uniform(0, 6.28), rnd.uniform(0.12, 0.56), rnd.uniform(0, 6.28), rnd.uniform(0.15, 0.23)
        x, y = math.cos(a) * rr * 1.03, cy0 + math.sin(a) * rr * 0.85; dx, dy = math.cos(yaw) * L, math.sin(yaw) * L; e = ((x - dx, y - dy), (x + dx, y + dy))
        if any(abs(q[0]) > 0.6 or abs(q[1]) > 0.5 for q in e): continue
        lbone(p, (e[0][0], e[0][1], hgt(*e[0]) + 0.03 + rnd.uniform(0, 0.04)), (e[1][0], e[1][1], hgt(*e[1]) + 0.03 + rnd.uniform(0, 0.07)), rnd.uniform(0.011, 0.016)); n += 1
    for i in range(7):                                                                                             # loose ribs and small bones round the foot of the heap
        a = rnd.uniform(0, 6.28); x, y = math.cos(a) * 0.5, cy0 + math.sin(a) * 0.4; yaw = rnd.uniform(0, 6.28); c, s_ = math.cos(yaw), math.sin(yaw)
        p.sweep([((x + c * 0.1 * t - s_ * 0.05 * (1 - t * t), y + s_ * 0.1 * t + c * 0.05 * (1 - t * t), hgt(x, y) + 0.02 + 0.03 * (1 - t * t)), 0.008, 0.005, None) for t in (-1, -0.5, 0, 0.5, 1)], 'k_bone', n=4, caps=(0.0, 0.0))
    for v in p.bm.verts: v.co.z = max(v.co.z, 0.0)

# ---------------------------------------------------------------------------------------------------------------- 11 arcade cabinet
FONT = {'O': '111 101 101 101 111', 'U': '101 101 101 101 111', 'T': '111 010 010 010 010', 'F': '111 100 110 100 100', 'R': '110 101 110 101 101', 'D': '110 101 101 101 110', 'E': '111 100 110 100 111'}
def text(p, s, x0, y0, px, z, m):
    """blocky 3x5 lettering on the local XY plane, top-left corner at (x0, y0)"""
    for ci, ch in enumerate(s):
        for r, row in enumerate(FONT.get(ch, '').split()):
            c = 0
            while c < 3:
                e = c
                while e < 3 and row[e] == '1': e += 1
                if e > c: p.bx(((e - c) * px, px, 0.002), (x0 + (ci * 4 + (c + e) / 2) * px, y0 - (r + 0.5) * px, z), m, bev=0)
                c = max(e, c + 1)
def arcade(p):
    cab = kmat('kx_cab', (0.075, 0.075, 0.095), rough=0.6); marq = kmat('kx_marquee', (0.3, 0.28, 0.34), rough=0.35); tp = kmat('kx_maskingtape', (0.7, 0.62, 0.4), rough=0.9)
    side = [(0.38, 0.0), (-0.30, 0.0), (-0.30, 0.80), (-0.40, 0.86), (-0.40, 0.96), (-0.16, 1.03), (-0.04, 1.48), (-0.32, 1.50), (-0.36, 1.72), (-0.22, 1.80), (0.38, 1.70)]
    inner = [(0.37, 0), (-0.29, 0), (-0.29, 0.80), (-0.39, 0.86), (-0.39, 0.955), (-0.165, 1.02), (-0.09, 1.015), (0.03, 1.46), (-0.035, 1.475), (-0.31, 1.495), (-0.35, 1.715), (-0.22, 1.79), (0.37, 1.69)]
    p.extrude(inner, -0.35, 0.35, cab)
    for sx in (-1, 1):
        p.extrude(side, sx * 0.35, sx * 0.375, cab); p.extrude([(y * 1.012, z * 1.004) for y, z in side], sx * 0.357, sx * 0.368, 'k_yellow')      # T-moulding
        for i, m in enumerate(('k_red', 'k_yellow', 'k_blue')): p.bx((0.004, 0.62, 0.055), (sx * 0.377, 0.03, 0.42 + i * 0.1), m, rot=(35, 0, 0), bev=0)   # side art
        p.cy(0.26, 0.004, (sx * 0.377, 0.14, 1.3), 'k_yellow', axis='x', seg=12); p.cy(0.16, 0.006, (sx * 0.377, 0.14, 1.3), 'k_red', axis='x', seg=12)
    for i in range(3): p.bx((0.004, 0.012, 0.5), (0.378, -0.12 + i * 0.05, 1.0), 'k_fab_grey', rot=(-22, 0, 0), bev=0)                                    # claw marks through the artwork
    # marquee (dead), with what is left of a logo
    with panel(p, -0.31, 1.495, -0.35, 1.715):
        p.bx((0.7, 0.224, 0.012), (0, 0.112, 0.004), marq, bev=0)
        for y in (0.008, 0.216): p.bx((0.7, 0.016, 0.02), (0, y, 0.008), 'k_dmetal', bev=0)
        p.bx((0.46, 0.07, 0.003), (-0.04, 0.125, 0.011), 'k_red', rot=(0, 0, 4), bev=0); p.bx((0.36, 0.03, 0.003), (0.06, 0.06, 0.011), 'k_yellow', rot=(0, 0, 4), bev=0); p.bx((0.1, 0.1, 0.003), (0.27, 0.14, 0.0115), 'k_blue', rot=(0, 0, 45), bev=0)
    # recessed screen: dead tube, starred crack, OUT OF ORDER sheet taped across it
    with panel(p, -0.09, 1.015, 0.03, 1.46):
        p.bx((0.6, 0.42, 0.01), (0, 0.23, 0.005), 'k_black', bev=0.004)
        for sx in (-1, 1): p.bx((0.05, 0.461, 0.03), (sx * 0.325, 0.23, 0.015), 'k_dmetal', bev=0)
        for y in (0.01, 0.45): p.bx((0.6, 0.022, 0.03), (0, y, 0.015), 'k_dmetal', bev=0)
        for a, ln in ((15, 0.1), (60, 0.09), (100, 0.1), (150, 0.2), (190, 0.3), (225, 0.3), (250, 0.25), (285, 0.2), (330, 0.14)):
            r = math.radians(a); p.bx((ln, 0.006, 0.002), (0.19 + math.cos(r) * ln / 2, 0.34 + math.sin(r) * ln / 2, 0.011), 'k_fab_grey', rot=(0, 0, a), bev=0)
        p.bx((0.05, 0.05, 0.003), (0.19, 0.34, 0.011), 'k_fab_grey', rot=(0, 0, 20), bev=0)
        with xf(p, (-0.05, 0.215, 0.0135), (0, 0, 7)):
            p.bx((0.34, 0.24, 0.002), (0, 0, 0), 'k_paper', bev=0)
            text(p, 'OUT OF', -0.138, 0.09, 0.012, 0.002, 'k_black'); text(p, 'ORDER', -0.114, 0.0, 0.012, 0.002, 'k_black')
            for sx, sy, a in ((-1, 1, 40), (1, 1, -35), (-1, -1, -30), (1, -1, 50)): p.bx((0.075, 0.028, 0.002), (sx * 0.165, sy * 0.115, 0.0015), tp, rot=(0, 0, a), bev=0)
    # control panel: joystick, three buttons, start buttons, a cup somebody left
    with panel(p, -0.39, 0.955, -0.165, 1.02):
        p.bx((0.7, 0.234, 0.008), (0, 0.117, 0.004), 'k_dmetal', bev=0)
        p.cy(0.075, 0.008, (-0.17, 0.12, 0.012), 'k_black', seg=10); p.rod((-0.17, 0.12, 0.01), (-0.195, 0.105, 0.085), 0.007, 'k_chrome', n=5); p.sp(0.042, (-0.197, 0.103, 0.095), 'k_red', seg=8)
        for i, m in enumerate(('k_red', 'k_yellow', 'k_blue')):
            x, y = 0.03 + i * 0.075, 0.11 + (0, 0.022, 0.012)[i]; p.cy(0.052, 0.01, (x, y, 0.012), 'k_black', seg=10); p.cy(0.04, 0.014, (x, y, 0.022), m, seg=10)
        for x in (-0.03, 0.05): p.cy(0.024, 0.012, (x, 0.2, 0.012), 'k_white', seg=6)
        p.lathe([(0.03, 0), (0.04, 0.1), (0.036, 0.1), (0.028, 0.01), (0.004, 0.01)], (0.27, 0.13, 0.008), 'k_paper', seg=8)
    # coin door, prised a little way open; kick plate
    p.bx((0.36, 0.004, 0.44), (0, -0.291, 0.5), 'k_black', bev=0)
    with xf(p, (-0.18, -0.296, 0.5), (0, 0, -11)):
        p.bx((0.36, 0.014, 0.44), (0.18, 0, 0), 'k_dmetal', bev=0.004); p.cy(0.022, 0.012, (0.31, -0.01, 0.0), 'k_chrome', axis='y', seg=6); p.bx((0.12, 0.01, 0.05), (0.18, -0.01, -0.15), 'k_metal', bev=0)
        for sx in (-1, 1):
            x = 0.18 + sx * 0.07; p.bx((0.065, 0.012, 0.1), (x, -0.01, 0.1), 'k_metal', bev=0); p.bx((0.006, 0.004, 0.036), (x + 0.012, -0.017, 0.115), 'k_black', bev=0); p.bx((0.02, 0.008, 0.02), (x - 0.012, -0.018, 0.075), 'k_red', bev=0)
    p.bx((0.7, 0.006, 0.13), (0, -0.292, 0.075), 'k_metal', bev=0)
    for i in range(4): p.bx((0.4, 0.004, 0.012), (0, 0.372, 1.35 + i * 0.03), 'k_black', bev=0)                      # rear vent slots

# ---------------------------------------------------------------------------------------------------------------- 12 carousel horse
def carousel_horse(p):
    Wt, yp = 'k_white', -0.05; teeth = kmat('kx_teeth', (0.75, 0.68, 0.5), rough=0.4); mouth = kmat('kx_mouth', (0.22, 0.04, 0.04), rough=0.6)
    p.lathe([(0.27, 0), (0.28, 0.035), (0.25, 0.06), (0.09, 0.07)], (0, yp, 0), 'k_red', seg=16); p.cy(0.565, 0.012, (0, yp, 0.03), 'k_brass', seg=16); p.cy(0.13, 0.04, (0, yp, 0.085), 'k_brass', seg=10)
    p.sweep([((0, yp, 0.07 + 1.87 * i / 22), 0.021, 0.021, None) for i in range(23)], 'k_brass', n=8, sq=3.5, caps=(0.0, 0.0), twist=11.0)     # barley-twist pole
    p.sp(0.08, (0, yp, 1.5), 'k_brass', seg=8); p.bx((0.12, 0.06, 0.03), (0.02, yp, 1.93), 'k_dmetal', rot=(0, 0, 20), bev=0.004)
    # body, arched neck, head with the mouth open
    body = [(-0.42, 1.02, .08, .105), (-0.33, 1.0, .135, .175), (-0.16, 0.97, .155, .20), (0.05, 0.96, .15, .185), (0.25, 0.98, .155, .19), (0.40, 1.0, .15, .185), (0.50, 1.0, .11, .14)]
    sw(p, [((0, y, z), a, b) for y, z, a, b in body], Wt, n=12)
    sw(p, [((0, -0.30, 1.06), .1, .17), ((0, -0.40, 1.25), .08, .135), ((0, -0.47, 1.42), .068, .11), ((0, -0.5, 1.54), .062, .09)], Wt, n=10, caps=(None, 'round'))
    sw(p, [((0, -0.47, 1.57), .068, .08), ((0, -0.58, 1.5), .075, .085), ((0, -0.68, 1.41), .056, .058), ((0, -0.77, 1.335), .048, .04)], Wt, n=10)
    sw(p, [((0, -0.56, 1.43), .05, .04), ((0, -0.65, 1.31), .042, .03), ((0, -0.72, 1.225), .034, .022)], Wt, n=8)
    p.sph((0.05, 0.12, 0.05), (0, -0.67, 1.335), mouth, None, seg=6, rot=(45, 0, 0))
    p.bx((0.062, 0.05, 0.016), (0, -0.735, 1.318), teeth, rot=(40, 0, 0), bev=0); p.bx((0.05, 0.045, 0.014), (0, -0.7, 1.262), teeth, rot=(50, 0, 0), bev=0)
    for sx in (-1, 1): p.sp(0.018, (sx * 0.03, -0.795, 1.335), 'k_black', seg=6)
    p.spike((-0.04, -0.47, 1.62), (-0.05, -0.5, 1.73), 0.022, Wt, None, n=5); p.spike((0.04, -0.47, 1.62), (0.048, -0.485, 1.66), 0.022, 'k_wood', None, n=5)        # one ear snapped off
    p.sp(0.034, (-0.068, -0.575, 1.53), 'k_black', seg=6)                                                                                                             # the eye it still has
    p.sp((0.02, 0.06, 0.06), (0.07, -0.575, 1.53), 'k_rust', seg=6); p.sp((0.02, 0.04, 0.04), (0.075, -0.575, 1.53), 'k_black', seg=6)                                # the socket where the other was
    for i, (y, z) in enumerate(((-0.44, 1.6), (-0.4, 1.5), (-0.34, 1.4), (-0.28, 1.3), (-0.21, 1.22))):                                                               # carved mane down the crest
        p.spike((0, y, z), (0.03 * (i % 2 * 2 - 1), y + 0.14, z - 0.1), 0.02, 'k_yellow', None, n=5, bend=(0, 0.03, 0.03), rb=0.05)
    p.spike((0, -0.5, 1.62), (0.0, -0.6, 1.56), 0.03, 'k_yellow', None, n=5, rb=0.02)
    sw(p, [((0, 0.49, 1.06), .035), ((0, 0.62, 1.12), .05, .045), ((0, 0.72, 1.0), .05, .05), ((0, 0.75, 0.82), .035, .04), ((0, 0.72, 0.66), .012)], 'k_yellow', n=7, caps=(None, 'round'))
    # legs at the gallop (the off fore has lost its paint, the near hind its hoof)
    legs = (((-0.09, -0.30, 0.9), (-0.09, -0.45, 0.74), (-0.09, -0.48, 0.56), (-0.09, -0.53, 0.47), (-0.09, -0.57, 0.41), Wt, True),
            ((0.09, -0.32, 0.9), (0.09, -0.53, 0.82), (0.09, -0.57, 0.64), (0.09, -0.51, 0.56), (0.09, -0.47, 0.5), 'k_wood', True),
            ((-0.1, 0.38, 0.92), (-0.1, 0.47, 0.7), (-0.1, 0.63, 0.52), (-0.1, 0.67, 0.41), (-0.1, 0.71, 0.33), Wt, False),
            ((0.1, 0.36, 0.92), (0.1, 0.41, 0.68), (0.1, 0.55, 0.5), (0.1, 0.56, 0.39), (0.1, 0.58, 0.31), Wt, True))
    for a, b, c, d, e, m, hoof in legs:
        fore = a[1] < 0; r0 = .065 if fore else .085
        sw(p, [(a, r0 * 0.9, r0), (vlerp(a, b, 0.55), r0 * 0.75, r0 * 0.85), (b, .04, .045)], Wt, n=7, caps=(None, 'round'))
        sw(p, [(b, .038, .042), (c, .028, .03), (d, .03, .032)], m, n=7)
        if hoof: p.rod(d, e, 0.032, 'k_dmetal', n=7, r2=0.042)
        else: p.spike(d, vlerp(d, e, 0.6), 0.025, 'k_wood', None, n=4)
    # saddle on a blanket, girth, bridle and one rein left
    row = lambda y: interp([(q[0], q[1], q[2], q[3]) for q in body], y)
    sw(p, [((0, y, row(y)[0] + 0.045), row(y)[1] + 0.012, row(y)[2] - 0.03) for y in (0.02, 0.12, 0.22, 0.33)], 'k_blue', n=12, caps=(0.0, 0.0))
    sw(p, [((0, y, row(y)[0]), row(y)[1] + 0.006, row(y)[2] + 0.006) for y in (0.1, 0.15)], 'k_leather', n=12, caps=(0.0, 0.0))
    p.sp((0.25, 0.3, 0.1), (0, 0.16, 1.165), 'k_red', seg=8); p.sph((0.24, 0.05, 0.15), (0, 0.3, 1.2), 'k_red', None, seg=8, rot=(25, 0, 0)); p.sp((0.09, 0.07, 0.1), (0, 0.035, 1.2), 'k_red', seg=6)
    for sx in (-1, 1):
        for y in (0.04, 0.14, 0.24, 0.31): p.bx((0.012, 0.022, 0.022), (sx * (row(y)[1] + 0.008), y, row(y)[0] + 0.03), 'k_brass', bev=0)
        p.rod((sx * 0.062, -0.69, 1.4), (sx * 0.074, -0.53, 1.55), 0.008, 'k_red', n=4)
    sw(p, [((0, -0.675, 1.415), .064, .066), ((0, -0.7, 1.39), .058, .06)], 'k_red', n=8, caps=(0.0, 0.0))
    p.pipe(curve([(-0.05, -0.72, 1.33), (-0.13, -0.5, 1.28), (-0.12, -0.22, 1.2), (-0.03, 0.02, 1.22)]), 0.006, 'k_leather', n=4)
    p.pipe(curve([(0.05, -0.72, 1.33), (0.1, -0.66, 1.2), (0.08, -0.62, 1.02)]), 0.006, 'k_leather', n=4)                                                            # snapped rein dangling
    # flaked paint: bare wood and rust showing through on barrel, shoulder, rump and neck
    for sx, y, z, ly, lz, m in ((1, -0.1, 1.0, 0.2, 0.15, 'k_wood'), (1, 0.38, 1.03, 0.14, 0.17, 'k_rust'), (1, -0.3, 1.02, 0.1, 0.13, 'k_wood'), (-1, 0.0, 0.92, 0.22, 0.12, 'k_wood'), (-1, 0.36, 1.05, 0.12, 0.12, 'k_wood'), (1, 0.2, 0.86, 0.14, 0.08, 'k_rust')):
        z0, ra, rb = row(y); dz = (z - z0) / rb; p.sp((0.03, ly, lz), (sx * ra * math.sqrt(max(0.05, 1 - dz * dz)), y, z), m, seg=6)
    p.sph((0.03, 0.1, 0.14), (0.07, -0.42, 1.3), 'k_wood', None, seg=6, rot=(-25, 0, 0)); p.sp((0.07, 0.09, 0.04), (0.02, -0.6, 1.575), 'k_rust', seg=6)

PIECES = [('console', console), ('server_rack', server_rack), ('pump', pump), ('valve_manifold', valve_manifold), ('conveyor', conveyor), ('cage', cage),
          ('specimen_tube', specimen_tube), ('lab_bench', lab_bench), ('minecart', minecart), ('bone_pile', bone_pile), ('arcade', arcade), ('carousel_horse', carousel_horse)]
