# DEAD AIR level kit, themed props A: church (pew, altar, coffin), hospital (gurney, screen), school (school_desk, chalkboard),
# prison (bunk, cell_toilet), theatre (theatre_seats, piano), hotel (reception).
# FRONT faces -Y, the BACK (+Y) goes against a wall, origin = centre of the footprint on the floor.
from kit_lib import *
from mathutils import Euler
import random

FOOT = {'pew': (2.0, 0.6, 0.9), 'altar': (1.8, 0.8, 1.0), 'coffin': (0.8, 2.0, 0.7), 'gurney': (0.75, 1.95, 0.9), 'screen': (1.8, 0.35, 1.8), 'school_desk': (0.65, 0.85, 0.78),
        'chalkboard': (1.8, 0.55, 1.85), 'bunk': (0.95, 2.0, 1.75), 'cell_toilet': (0.65, 0.7, 0.95), 'theatre_seats': (1.75, 0.7, 0.95), 'piano': (1.5, 0.65, 1.25), 'reception': (2.2, 0.8, 1.1)}

# ------------------------------------------------------------------------------------------------ helpers (local to this module)
def STAIN(): return kmat('kx_pa_stain', (0.17, 0.045, 0.035), rough=0.85)
def LINEN(): return kmat('kx_pa_linen', (0.66, 0.63, 0.55), rough=0.95)

class G:
    """with G(p, loc, rot, piv, scl): everything drawn inside is scaled, rotated (degrees, X then Y then Z) about piv, then moved by loc"""
    def __init__(s, p, loc=(0, 0, 0), rot=(0, 0, 0), piv=(0, 0, 0), scl=(1, 1, 1)): s.p = p; s.loc = Vector(loc); s.rot = rot; s.piv = Vector(piv); s.scl = scl
    def __enter__(s): s.old = set(s.p.bm.verts); return s
    def __exit__(s, *a):
        M = Euler([math.radians(x) for x in s.rot]).to_matrix()
        for v in s.p.bm.verts:
            if v not in s.old: c = v.co - s.piv; v.co = M @ Vector((c.x * s.scl[0], c.y * s.scl[1], c.z * s.scl[2])) + s.piv + s.loc

def b0(p, size, loc, m, rot=(0, 0, 0)): p.bx(size, loc, m, rot=rot, bev=0)                     # sharp 12-triangle box
def beam(p, a, b, r, m, rb=None): p.sweep([(a, r, r, None), (b, rb or r, rb or r, None)], m, n=8, sq=6.0, caps=(0.0, 0.0), smooth=False)      # square timber between two points

def zprism(p, pts, z0, z1, m):
    """closed polygon [(x, y), ...] extruded along Z"""
    a = [p.bm.verts.new((x, y, z0)) for x, y in pts]; b = [p.bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    p._fin([p.bm.faces.new(a[::-1]), p.bm.faces.new(b)] + [p.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)], m, False)

def blob(p, c, r, m, seed=0, n=9, h=0.003, ry=None):
    """irregular flat puddle / stain lying on a horizontal surface at c"""
    rnd = random.Random(seed); ry = ry or r
    zprism(p, [(c[0] + math.cos(6.2832 * i / n) * r * rnd.uniform(0.6, 1.15), c[1] + math.sin(6.2832 * i / n) * ry * rnd.uniform(0.6, 1.15)) for i in range(n)], c[2], c[2] + h, m)

def tray(p, outer, inner, z0, z1, zf, m, m_in=None):
    """open-topped hollow box: outer / inner = XY polygons with the same point count, walls z0..z1, inside floor at zf (inside faces in m_in)"""
    bm = p.bm; n = len(outer)
    ob = [bm.verts.new((x, y, z0)) for x, y in outer]; ot = [bm.verts.new((x, y, z1)) for x, y in outer]; it = [bm.verts.new((x, y, z1)) for x, y in inner]; ib = [bm.verts.new((x, y, zf)) for x, y in inner]
    fo = [bm.faces.new(ob[::-1])]; fi = [bm.faces.new(ib)]
    for i in range(n):
        j = (i + 1) % n; fo += [bm.faces.new((ob[i], ob[j], ot[j], ot[i])), bm.faces.new((ot[i], ot[j], it[j], it[i]))]; fi.append(bm.faces.new((it[i], it[j], ib[j], ib[i])))
    p._fin(fo, m, False); p._fin(fi, m_in or m, False)

def skin2(p, A, B, m, smooth=True):
    """closed solid between two point grids of the same shape (rows of points)"""
    bm = p.bm; A = [[bm.verts.new(q) for q in r] for r in A]; B = [[bm.verts.new(q) for q in r] for r in B]; R = len(A); C = len(A[0]); fs = []
    for i in range(R - 1):
        for j in range(C - 1): fs += [bm.faces.new((A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j])), bm.faces.new((B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]))]
        fs += [bm.faces.new((A[i][0], A[i + 1][0], B[i + 1][0], B[i][0])), bm.faces.new((A[i][-1], B[i][-1], B[i + 1][-1], A[i + 1][-1]))]
    for j in range(C - 1): fs += [bm.faces.new((A[0][j], B[0][j], B[0][j + 1], A[0][j + 1])), bm.faces.new((A[-1][j], A[-1][j + 1], B[-1][j + 1], B[-1][j]))]
    p._fin(fs, m, smooth)

def cloth(p, grid, m, th=0.006):
    """cloth with a little thickness from a grid of points (rows of equal length)"""
    g = [[Vector(q) for q in r] for r in grid]; R = len(g); C = len(g[0]); B = []
    for i in range(R):
        row = []
        for j in range(C):
            n = (g[i][min(j + 1, C - 1)] - g[i][max(j - 1, 0)]).cross(g[min(i + 1, R - 1)][j] - g[max(i - 1, 0)][j])
            row.append(g[i][j] - (n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))) * th)
        B.append(row)
    skin2(p, g, B, m)

def stained(p, pt, R, m, ms, ua, ub, k0, k1, nA=4, nS=3, nB=4, th=0.006):
    """cloth over rows 0..R-1 of pt(u, k) (u = 0..1 across); the band ua(k)..ub(k) is drawn in material ms for rows k0..k1 (a stain or a stripe that is part of the cloth)"""
    row = lambda k, a, b, n: [pt(lerp(a, b, i / n), k) for i in range(n + 1)]
    cloth(p, [row(k, 0.0, ua(k), nA) for k in range(R)], m, th); cloth(p, [row(k, ub(k), 1.0, nB) for k in range(R)], m, th)
    for a, b, mm in ((0, k0, m), (k0, k1, ms), (k1, R - 1, m)):
        if b > a: cloth(p, [row(k, ua(k), ub(k), nS) for k in range(a, b + 1)], mm, th)

def slab(p, xs, ys, zt, zb, m):
    """closed deformed slab over an XY grid: top zt(x, y), underside zb(x, y)"""
    skin2(p, [[(x, y, zt(x, y)) for x in xs] for y in ys], [[(x, y, zb(x, y)) for x in xs] for y in ys], m)

def cush(p, w, d, th, m, dome=0.015, e=0.03, nx=2, ny=2):
    """cushion / mattress centred on the origin, underside on z=0, rolled border of width e, domed top. Returns its top-height function."""
    ax = lambda L, n: [-L / 2] + [lerp(-L / 2 + e, L / 2 - e, i / n) for i in range(n + 1)] + [L / 2]
    def zt(x, y):
        if abs(x) > w / 2 - e * 0.5 or abs(y) > d / 2 - e * 0.5: return th * 0.5
        return th + dome * (1 - (2 * x / w) ** 2) * (1 - (2 * y / d) ** 2)
    slab(p, ax(w, nx), ax(d, ny), zt, lambda x, y: 0.0, m); return zt

def stroke(p, a, b, w, m, nrm=(0, -1, 0), d=0.004):
    """thin flat mark (chalk line, scratch, stripe, drip) from a to b lying on a surface whose outward normal is nrm. 6 triangles."""
    a = Vector(a); b = Vector(b); n = Vector(nrm).normalized(); s = (b - a).cross(n).normalized() * (w / 2); up = n * 0.0015
    q = [p.bm.verts.new(c + up) for c in (a - s, b - s, b + s, a + s)]; k = p.bm.verts.new((a + b) / 2 - n * d)
    p._fin([p.bm.faces.new(q)] + [p.bm.faces.new((q[(i + 1) % 4], q[i], k)) for i in range(4)], m, False)

def strokes(p, pts, w, m, nrm=(0, -1, 0)):
    for a, b in zip(pts, pts[1:]): stroke(p, a, b, w, m, nrm)

def ring(p, c, ro, ri, h, m, seg=10, ax='z'):
    """band / collar / cuff: outer radius ro, inner ri, length h along ax, centred at c"""
    i = 'xyz'.index(ax); a = list(c); b = list(c); a[i] -= h / 2; b[i] += h / 2
    p.tube([(a, ro, ro, None), (b, ro, ro, None), (b, ri, ri, None), (a, ri, ri, None), (a, ro, ro, None)], m, n=seg, ax=ax, caps=None, smooth=False)

def book(p, w, d, t, cover, opened=False, lines=0):
    """book lying on z=0 at the origin: closed (w x d x t, spine at -X) or open (two page blocks of width w each)"""
    if not opened:
        b0(p, (w - 0.006, d - 0.008, t - 0.006), (0.002, 0, t / 2), 'k_paper'); b0(p, (0.005, d, t), (-w / 2 + 0.0025, 0, t / 2), cover)
        for z in (0.0015, t - 0.0015): b0(p, (w, d, 0.003), (0, 0, z), cover)
        return
    b0(p, (2 * w + 0.012, d + 0.012, 0.005), (0, 0, 0.0025), cover)
    for sx in (-1, 1):
        with G(p, rot=(0, sx * 5, 0), piv=(0, 0, 0.005 + t * 0.6)):
            b0(p, (w, d, t * 0.6), (sx * w / 2, 0, 0.005 + t * 0.3), 'k_paper')
            for j in range(lines): y = lerp(d * 0.38, -d * 0.38, j / max(1, lines - 1)); stroke(p, (sx * w * 0.12, y, 0.005 + t * 0.6), (sx * w * 0.9, y, 0.005 + t * 0.6), 0.005, 'k_fab_grey', (0, 0, 1))

# ------------------------------------------------------------------------------------------------ church
def pew(p):
    D, W = 'k_wood_d', 'k_wood'
    end = [(-0.29, 0), (0.3, 0), (0.3, 0.86), (0.27, 0.9), (0.2, 0.9), (0.15, 0.84), (0.1, 0.72), (0.0, 0.66), (-0.14, 0.66), (-0.2, 0.7), (-0.27, 0.69), (-0.3, 0.62), (-0.26, 0.54), (-0.29, 0.45)]
    stump = [(-0.29, 0), (0.3, 0), (0.3, 0.5), (0.22, 0.43), (0.13, 0.55), (0.04, 0.4), (-0.06, 0.52), (-0.16, 0.42), (-0.24, 0.5), (-0.29, 0.47)]
    top = [(0.3, 0.5), (0.3, 0.86), (0.27, 0.9), (0.2, 0.9), (0.15, 0.84), (0.1, 0.72), (0.0, 0.66), (-0.14, 0.66), (-0.2, 0.7), (-0.27, 0.69), (-0.3, 0.62), (-0.26, 0.54), (-0.29, 0.47), (-0.24, 0.5), (-0.16, 0.42), (-0.06, 0.52), (0.04, 0.4), (0.13, 0.55), (0.22, 0.43)]
    def carving(x, sx, low=False):                                                  # raised panel with a cross, a roundel above, a scroll knob on the arm
        p.bx((0.014, 0.34, 0.3 if low else 0.4), (x, 0.02, 0.2 if low else 0.3), W, bev=0.004)
        if low: return
        b0(p, (0.006, 0.035, 0.3), (x + sx * 0.008, 0.02, 0.3), D); b0(p, (0.006, 0.2, 0.035), (x + sx * 0.008, 0.02, 0.36), D)
        p.cy(0.11, 0.016, (x, 0.22, 0.72), W, axis='x', seg=10); p.cy(0.05, 0.024, (x, 0.22, 0.72), D, axis='x', seg=8); p.cy(0.1, 0.075, (x - sx * 0.025, -0.235, 0.63), D, axis='x', seg=10)
    p.extrude(end, 0.95, 1.0, D); carving(1.0, 1)                                   # intact end
    p.extrude(stump, -1.0, -0.95, D); carving(-1.0, -1, low=True)                   # the other end is snapped off above the seat
    with G(p, loc=(-0.22, -0.03, 0.06), rot=(-30, 0, 0), piv=(0, 0, 0.4)):          # ... its top half lies on the seat against the back
        with G(p, rot=(0, 0, 90)): p.extrude(top, -0.025, 0.025, D); p.cy(0.11, 0.016, (0.025, 0.22, 0.72), W, axis='x', seg=10); p.cy(0.1, 0.075, (0, -0.235, 0.63), D, axis='x', seg=10)
    # seat: sound from the middle to +X, cracked through and dropped at the broken end
    p.bx((1.4, 0.44, 0.04), (0.25, -0.07, 0.43), D, bev=0.008); p.rod((-0.45, -0.29, 0.43), (0.95, -0.29, 0.43), 0.024, D, n=8)
    with G(p, piv=(-0.5, -0.07, 0.43), rot=(4, -8, 0)):
        p.bx((0.45, 0.44, 0.04), (-0.725, -0.07, 0.43), D, bev=0.008); p.rod((-0.95, -0.29, 0.43), (-0.5, -0.29, 0.43), 0.024, D, n=8)
        for y, dz in ((-0.2, 0.02), (-0.03, -0.01), (0.1, 0.03)): p.spike((-0.52, y, 0.43), (-0.4, y + 0.02, 0.43 + dz), 0.018, W, None, n=4)
    for y, dz in ((-0.24, 0.0), (-0.12, 0.025), (0.04, -0.02), (0.12, 0.01)): p.spike((-0.43, y, 0.43), (-0.56, y - 0.015, 0.43 + dz), 0.018, W, None, n=4)
    b0(p, (1.9, 0.025, 0.09), (0, -0.25, 0.365), D); b0(p, (0.045, 0.4, 0.41), (0.05, -0.06, 0.205), D); b0(p, (1.9, 0.03, 0.1), (0, 0.17, 0.36), D)
    # back: plank wall leaning 8 degrees, rail on top, hymn-book shelf behind. Splintered short at the broken end.
    with G(p, rot=(-8, 0, 0), piv=(0, 0.2, 0.47)):
        p.bx((1.65, 0.032, 0.43), (0.125, 0.2, 0.685), D, bev=0.006)
        for i in range(8): b0(p, (0.012, 0.004, 0.37), (-0.55 + i * 0.2, 0.183, 0.685), 'k_black')
        p.rod((-0.62, 0.2, 0.905), (0.95, 0.2, 0.905), 0.026, W, n=8); p.rod((-0.62, 0.2, 0.905), (-0.88, 0.14, 0.79), 0.024, W, n=8)
        for z, dy in ((0.84, 0.0), (0.7, 0.012), (0.56, -0.012)): p.spike((-0.69, 0.2, z), (-0.84, 0.2 + dy, z + 0.025), 0.02, W, None, n=4)
        b0(p, (1.6, 0.075, 0.012), (0.1, 0.253, 0.6), W); b0(p, (1.6, 0.01, 0.05), (0.1, 0.286, 0.62), W)
        for x in (-0.7, 0.1, 0.9): b0(p, (0.012, 0.075, 0.05), (x, 0.253, 0.62), W)
        for x, m, r in ((-0.5, 'k_fab_red', 0), (-0.36, 'k_black', 0), (0.3, 'k_fab_red', 14), (0.62, 'k_fab_blue', 0), (0.76, 'k_fab_red', -8)): b0(p, (0.115, 0.028, 0.16), (x, 0.253, 0.686), m, rot=(0, r, 0))
    # left behind: a kneeler cushion dragged askew, an open hymnal, another on the floor
    with G(p, loc=(0.52, -0.08, 0.45), rot=(0, 0, -4)): cush(p, 0.8, 0.36, 0.035, 'k_fab_red', dome=0.008, e=0.025, nx=3, ny=1)
    with G(p, loc=(0.6, -0.1, 0.489), rot=(0, 0, 20)): book(p, 0.1, 0.16, 0.022, 'k_black', opened=True, lines=4)
    with G(p, loc=(0.3, -0.21, 0.0), rot=(0, 0, -35)): book(p, 0.12, 0.17, 0.03, 'k_fab_red')

def altar(p):
    S_ = 'k_stone'; DS = kmat('kx_pa_dstone', (0.17, 0.155, 0.14), rough=0.95); ST = STAIN(); LN = LINEN(); BR = 'k_brass'
    p.bx((1.8, 0.8, 0.09), (0, 0, 0.045), S_, bev=0.012); p.bx((1.64, 0.7, 0.07), (0, 0, 0.125), S_, bev=0.01); p.bx((1.5, 0.6, 0.7), (0, 0, 0.5), S_, bev=0.006)
    p.bx((1.66, 0.72, 0.05), (0, 0, 0.865), S_, bev=0.01); p.bx((1.8, 0.8, 0.075), (0, 0, 0.9225), S_, bev=0.012)                  # mensa, top at 0.96
    arch = lambda c, w, z0, z1: [(c - w / 2, z0), (c + w / 2, z0)] + [(c + w / 2 * math.cos(math.radians(a)), z1 - w / 2 + w / 2 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
    for x in (-0.47, 0, 0.47): p.prism(arch(x, 0.3, 0.22, 0.78), -0.306, -0.29, DS)                                              # carved niches
    for sx in (-1, 1): p.extrude(arch(0, 0.3, 0.22, 0.78), sx * 0.74, sx * 0.756, DS)
    for x in (-0.7, -0.235, 0.235, 0.7): b0(p, (0.1, 0.035, 0.66), (x, -0.3, 0.5), S_); b0(p, (0.13, 0.05, 0.04), (x, -0.3, 0.81), S_); b0(p, (0.13, 0.05, 0.05), (x, -0.3, 0.185), S_)
    b0(p, (0.04, 0.014, 0.32), (0, -0.31, 0.5), S_); b0(p, (0.17, 0.014, 0.04), (0, -0.31, 0.57), S_)                             # cross in the middle niche
    strokes(p, [(0.6, -0.3065, 0.8), (0.52, -0.3065, 0.66), (0.56, -0.3065, 0.55), (0.44, -0.3065, 0.4), (0.48, -0.3065, 0.24)], 0.012, 'k_black')        # crack
    for x, y, s, r in ((0.78, -0.33, 0.06, 20), (0.7, -0.36, 0.035, 50), (0.84, -0.3, 0.03, 10)): b0(p, (s, s * 0.8, s * 0.6), (x, y, 0.09 + s * 0.25), S_, rot=(r, r * 2, r * 3))
    # stained cloth: lies on the mensa, hangs down the front, dragged askew; the stain runs from the fallen chalice over the edge
    path = [(0.33, 0.965), (0.1, 0.965), (-0.15, 0.965), (-0.385, 0.965), (-0.412, 0.945), (-0.418, 0.86), (-0.418, 0.74), (-0.418, 0.62)]
    def pt(u, k):
        y, z = path[k]; x = lerp(-0.62, 0.62, u) + (0.33 - y) * 0.08
        if k >= 4: h = (0.945 - z) / 0.325; y -= 0.016 * h * math.sin(x * 13); z = lerp(0.945, 0.6 + 0.05 * math.sin(x * 4.2 + 1) - 0.12 * smooth((x - 0.1) / 0.5), h)
        return (x, y, z)
    cw = [0.01, 0.04, 0.22, 0.2, 0.15, 0.09, 0.05, 0.012]
    stained(p, pt, 8, LN, ST, lambda k: 0.69 - cw[k] / 2, lambda k: 0.69 + cw[k] / 2 + 0.01 * math.sin(k * 2), 1, 7, nA=6, nS=2, nB=3)
    chal = [(0.04, 0), (0.042, 0.008), (0.012, 0.025), (0.01, 0.07), (0.016, 0.078), (0.01, 0.086), (0.035, 0.11), (0.045, 0.15), (0.047, 0.17), (0.041, 0.17), (0.03, 0.115)]
    with G(p, loc=(0.02, 0.1, 1.016), rot=(0, 0, -25)):
        with G(p, rot=(0, 90, 0)): p.lathe(chal, (0, 0, 0), BR, seg=10)
    blob(p, (0.24, 0.02, 0.9715), 0.07, ST, seed=3)
    # candlesticks: one standing and still burning, one knocked flat with its candle snapped
    stick = [(0.055, 0), (0.06, 0.012), (0.03, 0.03), (0.014, 0.05), (0.012, 0.12), (0.022, 0.135), (0.012, 0.15), (0.012, 0.2), (0.035, 0.225), (0.04, 0.24), (0.016, 0.24)]
    with G(p, loc=(-0.74, 0.14, 0.96)):
        p.lathe(stick, (0, 0, 0), BR, seg=10); p.cy(0.026, 0.12, (0, 0, 0.3), 'k_bone', seg=8); p.cy(0.004, 0.012, (0, 0, 0.364), 'k_black', seg=4); p.sp((0.014, 0.014, 0.034), (0, 0, 0.385), 'k_emit_w', seg=6)
        stroke(p, (0.0135, 0, 0.355), (0.0135, 0, 0.3), 0.008, 'k_bone', (1, 0, 0)); blob(p, (0.03, 0.02, 0.24), 0.02, 'k_bone', seed=1, n=6, h=0.004)
    with G(p, loc=(0.5, -0.27, 1.02), rot=(0, 0, 35)):
        with G(p, rot=(0, 95, 0)): p.lathe(stick, (0, 0, 0), BR, seg=10)
    p.rod((0.74, -0.02, 0.975), (0.81, 0.04, 0.975), 0.013, 'k_bone', n=6); p.rod((0.69, 0.1, 0.975), (0.72, 0.15, 0.975), 0.013, 'k_bone', n=6); blob(p, (0.73, 0.03, 0.96), 0.05, 'k_bone', seed=6, h=0.003)
    # open book with a ribbon, torn pages
    with G(p, loc=(-0.27, -0.03, 0.969), rot=(0, 0, 6)):
        book(p, 0.17, 0.25, 0.034, 'k_leather', opened=True, lines=6); b0(p, (0.014, 0.2, 0.002), (0.02, -0.06, 0.03), 'k_fab_red', rot=(0, 0, 12))
    for x, y, r in ((-0.55, -0.25, 30), (0.05, -0.3, -15)): b0(p, (0.15, 0.21, 0.002), (x, y, 0.972), 'k_paper', rot=(0, 0, r))
    b0(p, (0.15, 0.21, 0.002), (-0.5, -0.36, 0.092), 'k_paper', rot=(0, 0, 70))

def coffin(p):
    W, D, BR = 'k_wood', 'k_wood_d', 'k_brass'; PALL = kmat('kx_pa_pall', (0.16, 0.09, 0.2), rough=0.95); ox = 0.08
    hexa = lambda s=0.0: [(sx * (hw - s), y - sy * s) for sx, hw, y, sy in ((-1, 0.15, -0.95, -1), (1, 0.15, -0.95, -1), (1, 0.29, 0.4, 0), (1, 0.19, 0.95, 1), (-1, 0.19, 0.95, 1), (-1, 0.29, 0.4, 0))]
    for y0 in (-0.55, 0.52):                                                        # two trestles
        b0(p, (0.72, 0.07, 0.07), (0.04, y0, 0.345), W); b0(p, (0.62, 0.025, 0.05), (0.04, y0, 0.17), W)
        for sx in (-1, 1):
            for sy in (-1, 1): beam(p, (0.04 + sx * 0.29, y0 + sy * 0.02, 0.33), (0.04 + sx * 0.32, y0 + sy * 0.2, 0.0), 0.022, W)
            b0(p, (0.03, 0.2, 0.03), (0.04 + sx * 0.305, y0, 0.17), W)
    with G(p, loc=(ox, 0, 0)):
        tray(p, hexa(), hexa(0.025), 0.38, 0.68, 0.44, W, 'k_black'); zprism(p, hexa(-0.012), 0.38, 0.42, D)
        for sx in (-1, 1):                                                          # brass handles: bar on two stand-offs, three a side
            for (ax, ay), (bx_, by), ts in (((0.15, -0.95), (0.29, 0.4), (0.2, 0.72)), ((0.29, 0.4), (0.19, 0.95), (0.5,))):
                d = Vector((bx_ - ax, by - ay, 0)).normalized(); n = Vector((d.y, -d.x, 0)); ang = math.degrees(math.atan2(d.y, sx * d.x))
                for t in ts:
                    c = Vector((lerp(ax, bx_, t), lerp(ay, by, t), 0.54)); e = [c + d * s + n * o for s in (-0.085, 0.085) for o in (0.0, 0.04)]; e = [Vector((sx * q.x, q.y, q.z)) for q in e]
                    p.rod(e[1], e[3], 0.009, BR, n=6); p.rod(e[0], e[1], 0.007, BR, n=5); p.rod(e[2], e[3], 0.007, BR, n=5)
                    for q in (e[0], e[2]): b0(p, (0.05, 0.01, 0.06), q, BR, rot=(0, 0, ang))
    with G(p, piv=(-0.11, 0, 0), rot=(0, -4, 8), loc=(-0.1, 0, 0.683)):               # lid slid across and skewed, the head end gaping
        zprism(p, hexa(-0.02), 0, 0.028, W); zprism(p, hexa(0.05), 0.028, 0.045, D)
        for x in (-0.075, 0.075): stroke(p, (x * 0.7, -0.88, 0.045), (x, 0.88, 0.045), 0.006, 'k_black', (0, 0, 1))
        b0(p, (0.12, 0.07, 0.004), (0, 0.5, 0.047), BR)
        for i in range(4): stroke(p, (0.06 + i * 0.024, 0.3 - i * 0.012, 0.045), (0.2 + i * 0.012, 0.12 - i * 0.02, 0.045), 0.008, 'k_wood_l', (0, 0, 1))        # clawed
        for x, y in ((-0.14, -0.9), (0.14, -0.9), (-0.28, 0.4), (0.28, 0.4), (-0.18, 0.9), (0.18, 0.9), (-0.22, -0.3), (0.22, -0.3)): p.cy(0.014, 0.004, (x, y, 0.03), 'k_dmetal', seg=6)
    # funeral pall dragged off the foot end onto the floor
    pp = [(-0.5, 0.742), (-0.75, 0.742), (-0.955, 0.742), (-0.985, 0.7), (-0.992, 0.5), (-0.985, 0.3), (-0.975, 0.12), (-0.95, 0.03), (-0.86, 0.014)]
    def pt(j, k):
        y, z = pp[k]; x = lerp(-0.33, 0.2, j / 6); h = smooth((0.742 - z) / 0.5)
        return (x + 0.03 * h * math.sin(k * 1.3 + j), y - 0.014 * h * math.sin(j * 2.2 + k * 0.4) + (0.04 * (j / 6 - 0.5) if k < 2 else 0), z if k < 3 else z * (1 + 0.06 * math.sin(j * 1.7)))
    cloth(p, [[pt(j, k) for j in range(7)] for k in range(len(pp))], PALL, th=0.007)

# ------------------------------------------------------------------------------------------------ hospital
def gurney(p):
    C, DM, MT = 'k_chrome', 'k_dmetal', 'k_metal'; ST = STAIN(); LN = LINEN()
    VY = kmat('kx_pa_vinyl', (0.1, 0.17, 0.18), rough=0.55); BAG = kmat('kx_pa_ivbag', (0.7, 0.73, 0.66), rough=0.3); FL = kmat('kx_pa_ivfluid', (0.5, 0.4, 0.12), rough=0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * 0.3; y = sy * 0.8; t = (sx, sy) == (1, -1); wl = (x + 0.03, y, 0.055) if t else (x, y - 0.03, 0.055)       # one castor has swivelled sideways
            p.cy(0.11, 0.032, wl, 'k_rubber', axis='y' if t else 'x', seg=10); p.cy(0.045, 0.04, wl, C, axis='y' if t else 'x', seg=6)
            b0(p, (0.05, 0.05, 0.045), (x, y, 0.125), DM); p.rod((x, y, 0.14), (x, y, 0.74), 0.016, C, n=6)
    p.pipe([(-0.3, -0.8, 0.3), (0.3, -0.8, 0.3), (0.3, 0.8, 0.3), (-0.3, 0.8, 0.3), (-0.3, -0.8, 0.3)], 0.012, C, n=6)
    b0(p, (0.56, 1.56, 0.012), (0, 0, 0.306), MT)                                                                               # lower shelf: oxygen bottle, folded linen
    p.cy(0.11, 0.44, (0.1, -0.25, 0.367), 'k_green', axis='y', seg=10); p.cy(0.11, 0.07, (0.1, 0.005, 0.367), 'k_green', axis='y', seg=10, d2=0.04); p.cy(0.035, 0.06, (0.1, 0.07, 0.367), 'k_brass', axis='y', seg=6)
    b0(p, (0.3, 0.24, 0.05), (-0.1, 0.42, 0.337), LN); b0(p, (0.28, 0.22, 0.04), (-0.09, 0.43, 0.382), LN, rot=(0, 0, 8))
    p.pipe([(-0.33, -0.93, 0.74), (0.33, -0.93, 0.74), (0.33, 0.88, 0.74), (0.33, 0.95, 0.92), (-0.33, 0.95, 0.92), (-0.33, 0.88, 0.74), (-0.33, -0.93, 0.74)], 0.014, C, n=6)       # top frame + push handle
    for y in (-0.8, 0.8): b0(p, (0.62, 0.03, 0.02), (0, y, 0.737), DM)
    b0(p, (0.62, 1.22, 0.02), (0, -0.31, 0.755), MT)
    with G(p, loc=(0, -0.31, 0.765)): cush(p, 0.62, 1.22, 0.075, VY, dome=0.006, e=0.025, nx=2, ny=4)
    with G(p, piv=(0, 0.3, 0.765), rot=(22, 0, 0)):                                                                              # head section cranked up, pillow sliding off it
        b0(p, (0.62, 0.6, 0.02), (0, 0.6, 0.755), MT)
        with G(p, loc=(0, 0.6, 0.765)): cush(p, 0.62, 0.6, 0.075, VY, dome=0.006, e=0.025, nx=2, ny=2)
        with G(p, loc=(0.04, 0.6, 0.838), rot=(0, 0, 9)): cush(p, 0.42, 0.3, 0.09, LN, dome=0.03, e=0.05)
    p.rod((0.2, 0.6, 0.74), (0.2, 0.72, 0.91), 0.011, C, n=6); p.rod((-0.2, 0.6, 0.74), (-0.2, 0.72, 0.91), 0.011, C, n=6)
    # rumpled sheet thrown back toward the head, hanging down one side, with a large dark stain that is part of the cloth
    ys = [-0.92, -0.8, -0.66, -0.52, -0.38, -0.24, -0.1, 0.03, 0.13, 0.07]; lift = [0, 0, 0, 0, 0, 0, 0, 0.012, 0.045, 0.085]
    tab = [(0, -0.328, 0.79), (0.05, -0.318, 0.848), (0.6, 0.318, 0.848), (0.66, 0.35, 0.8), (1.0, 0.358, 0.5)]
    def pt(u, k):
        x, z = interp(tab, u); y = ys[k]
        if u <= 0.66: return (x, y, z + lift[k] * (0.7 + 0.3 * math.sin(15 * x)) + (0.006 * (1 + math.sin(19 * x + 7 * y)) * (1 + math.sin(13 * y + 2)) * min(1, u / 0.05) if u <= 0.6 else 0))
        t = (u - 0.66) / 0.34; return (x + 0.016 * math.sin(12 * y + 3 * u) * t, y, lerp(0.8 + lift[k], 0.52 + 0.08 * math.sin(4.3 * y + 1) + lift[k] * 2, t))
    sw = [0.012, 0.012, 0.03, 0.16, 0.26, 0.2, 0.05, 0.012, 0.012, 0.012]
    stained(p, pt, 10, LN, ST, lambda k: 0.33 - sw[k] / 2 + 0.02 * math.sin(k * 2.1), lambda k: 0.33 + sw[k] / 2 + 0.02 * math.sin(k * 1.3 + 1), 2, 6, nA=3, nS=3, nB=7)
    # restraints: a buckled waist strap, an ankle strap torn open, wrist cuffs
    b0(p, (0.67, 0.05, 0.008), (0, -0.3, 0.866), 'k_leather'); b0(p, (0.05, 0.065, 0.014), (0.08, -0.3, 0.87), C); b0(p, (0.008, 0.05, 0.13), (-0.337, -0.3, 0.8), 'k_leather')
    b0(p, (0.36, 0.05, 0.008), (-0.16, -0.66, 0.866), 'k_leather', rot=(0, 0, -9)); b0(p, (0.008, 0.05, 0.13), (-0.337, -0.64, 0.8), 'k_leather')
    b0(p, (0.008, 0.05, 0.3), (0.378, -0.66, 0.69), 'k_leather', rot=(7, 0, 0)); b0(p, (0.014, 0.065, 0.05), (0.384, -0.68, 0.55), C, rot=(7, 0, 0))
    ring(p, (-0.2, 0.2, 0.87), 0.05, 0.04, 0.045, 'k_leather'); b0(p, (0.14, 0.035, 0.006), (-0.29, 0.2, 0.85), 'k_leather'); b0(p, (0.03, 0.045, 0.012), (-0.2, 0.15, 0.87), C)
    ring(p, (0.368, 0.2, 0.6), 0.05, 0.04, 0.045, 'k_leather', ax='x'); b0(p, (0.006, 0.035, 0.12), (0.35, 0.2, 0.7), 'k_leather')
    # side rail up on one side
    p.pipe([(-0.355, -0.6, 0.74), (-0.355, -0.6, 1.02), (-0.355, 0.2, 1.02), (-0.355, 0.2, 0.74)], 0.011, C, n=6)
    for y in (-0.33, -0.07): p.rod((-0.355, y, 0.74), (-0.355, y, 1.02), 0.007, C, n=5)
    # IV pole with a half-empty bag, the line trailing across the bed
    p.rod((-0.33, 0.9, 0.74), (-0.33, 0.9, 1.36), 0.011, C, n=6); p.cy(0.034, 0.05, (-0.33, 0.9, 0.95), DM, seg=6)
    p.pipe([(-0.41, 0.9, 1.31), (-0.41, 0.9, 1.365), (-0.25, 0.9, 1.365), (-0.25, 0.9, 1.31)], 0.006, C, n=5)
    p.bx((0.1, 0.03, 0.16), (-0.25, 0.9, 1.205), BAG, bev=0.012); b0(p, (0.102, 0.032, 0.06), (-0.25, 0.9, 1.158), FL); p.rod((-0.25, 0.9, 1.28), (-0.25, 0.9, 1.315), 0.004, DM, n=4); p.cy(0.018, 0.04, (-0.25, 0.9, 1.105), BAG, seg=6)
    p.pipe([(-0.25, 0.9, 1.085), (-0.25, 0.905, 1.0), (-0.24, 0.87, 1.095), (-0.2, 0.7, 1.03), (-0.1, 0.45, 0.925), (0.05, 0.33, 0.865), (0.13, 0.22, 0.853)], 0.004, BAG, n=4)
    # chart clipboard hooked on the foot rail
    b0(p, (0.22, 0.01, 0.3), (0, -0.952, 0.6), DM, rot=(-5, 0, 0)); b0(p, (0.19, 0.004, 0.25), (0, -0.96, 0.59), 'k_paper', rot=(-5, 0, 0)); b0(p, (0.08, 0.012, 0.025), (0, -0.946, 0.735), C)

def screen(p):
    F, GR = 'k_white', 'k_fab_green'; ST = STAIN(); H = 1.74; Z = Vector((0, 0, 1)); hp = [(-0.88, 0.07), (-0.3, -0.07), (0.3, 0.07), (0.88, -0.07)]
    for x, y in hp:                                                                 # feet: a cross bar on two castors under every hinge line
        b0(p, (0.03, 0.26, 0.025), (x, y, 0.075), F)
        for sy in (-1, 1): p.cy(0.05, 0.022, (x, y + sy * 0.115, 0.025), 'k_rubber', axis='x', seg=8); b0(p, (0.012, 0.02, 0.05), (x, y + sy * 0.115, 0.05), 'k_dmetal')
    for x, y in hp[1:3]:
        for z in (0.5, 1.0, 1.5): p.cy(0.022, 0.05, (x, y, z), 'k_dmetal', seg=6)
    for i in range(3):
        a = Vector((hp[i][0], hp[i][1], 0)); b = Vector((hp[i + 1][0], hp[i + 1][1], 0)); d = (b - a).normalized(); nr = Vector((d.y, -d.x, 0)); a = a + d * 0.022; b = b - d * 0.022
        p.pipe([a + Z * 0.08, a + Z * H, b + Z * H, b + Z * 0.08], 0.0125, F, n=6); p.rod(a + Z * 0.3, b + Z * 0.3, 0.01, F, n=6)
        def pt(u, v, a=a, b=b, nr=nr): return a + (b - a) * (0.03 + 0.94 * u) + nr * (0.013 * math.sin(u * math.pi * 8) * (0.3 + 0.7 * math.sin(math.pi * v))) + Z * lerp(H - 0.012, 0.31, v)
        if i == 0: cloth(p, [[pt(j / 16, v) for j in range(17)] for v in (0, 0.25, 0.5, 0.75, 1)], GR, th=0.004)
        elif i == 1:                                                                # a smear where somebody slid down the middle panel
            sw = [0.012, 0.012, 0.04, 0.22, 0.17, 0.11, 0.05]; sc = [0.5, 0.5, 0.53, 0.5, 0.49, 0.47, 0.455]
            stained(p, lambda u, k, pt=pt: pt(u, k / 6), 7, GR, ST, lambda k: sc[k] - sw[k] / 2, lambda k: sc[k] + sw[k] / 2, 2, 6, nA=7, nS=3, nB=7, th=0.004)
        else:                                                                       # torn: a ragged triangle still on the top rail, a shred dangling from it, the rest slumped over the bottom rail
            vm = lambda u: 0.8 - 0.68 * u + 0.05 * math.sin(u * 23)
            cloth(p, [[pt(j / 16, vm(j / 16) * t) for j in range(17)] for t in (0, 0.25, 0.5, 0.75, 1)], GR, th=0.004)
            cloth(p, [[pt(u, vm(u)) - Z * (0.47 * s) + nr * (0.07 * s * s) + (b - a) * ((0.19 - u) * 0.6 * s) + nr * (0.02 * s * math.sin(u * 30 + s * 4)) for u in (0.08, 0.15, 0.23, 0.3)] for s in (0, 0.25, 0.5, 0.75, 1)], GR, th=0.004)
            fl = [(0.3, 0.0), (0.335, 0.03), (0.23, 0.065), (0.1, 0.075), (0.02, 0.1), (0.012, 0.17)]
            cloth(p, [[a + (b - a) * (0.2 + 0.75 * j / 8) + nr * (o + 0.014 * k / 5 * math.sin(j * 2.4 + k)) + Z * (z * (1 + 0.08 * math.sin(j * 1.9)) if k > 1 else z) for j in range(9)] for k, (z, o) in enumerate(fl)], GR, th=0.004)
    # a towel left over the first panel
    a = Vector((hp[0][0], hp[0][1], 0)); b = Vector((hp[1][0], hp[1][1], 0)); d = (b - a).normalized(); nr = Vector((d.y, -d.x, 0)); tw = [(-0.03, 1.4), (-0.028, 1.6), (-0.02, 1.752), (0.0, 1.762), (0.022, 1.752), (0.03, 1.6), (0.034, 1.25)]
    cloth(p, [[a + d * (0.2 + 0.05 * j) + nr * (-o) + Z * (z + (0.012 * math.sin(j * 1.8) if k in (0, 6) else 0)) for j in range(5)] for k, (o, z) in enumerate(tw)], LINEN(), th=0.006)

# ------------------------------------------------------------------------------------------------ school
def school_desk(p):
    M, WL, W = 'k_metal', 'k_wood_l', 'k_wood'; r = 0.013; K = 'k_black'
    for sx in (-1, 1):                                                              # tubular frame: the pupil sits at the -Y end facing +Y
        x = sx * 0.28
        p.pipe([(x, -0.405, 0.76), (x, -0.375, 0.42), (x, -0.365, 0.025), (x, 0.37, 0.025), (x, 0.31, 0.58)], r, M, n=6); p.pipe([(x, -0.375, 0.4), (x, -0.04, 0.4), (x, 0.06, 0.03)], r, M, n=6)
        for y in (-0.33, 0.33): p.cy(0.04, 0.012, (x, y, 0.006), 'k_rubber', seg=8)
    for y, z in ((-0.3, 0.025), (-0.2, 0.4), (0.31, 0.56), (0.28, 0.15)): p.rod((-0.28, y, z), (0.28, y, z), r, M, n=6)
    p.bx((0.4, 0.36, 0.022), (0, -0.2, 0.425), WL, bev=0.008)
    with G(p, piv=(0.2, -0.38, 0.7), rot=(0, -24, 0)):                              # back slat hanging from its last screw
        p.bx((0.46, 0.02, 0.15), (0, -0.38, 0.68), WL, bev=0.006); p.cy(0.02, 0.006, (0.2, -0.368, 0.7), 'k_brass', axis='y', seg=6)
    p.cy(0.02, 0.006, (-0.2, -0.385, 0.7), 'k_brass', axis='y', seg=6)
    # desk box with a book slot toward the pupil, flat strip with pen groove and inkwell, sloping lid
    p.extrude([(-0.02, 0.555), (0.42, 0.555), (0.42, 0.67), (0.325, 0.67), (-0.02, 0.627)], -0.3, 0.3, W)
    b0(p, (0.5, 0.004, 0.05), (0, -0.021, 0.59), K); b0(p, (0.14, 0.07, 0.02), (-0.1, -0.02, 0.578), 'k_fab_red', rot=(0, 0, 10)); b0(p, (0.16, 0.06, 0.012), (0.1, -0.015, 0.573), 'k_paper', rot=(0, 0, -6))
    p.bx((0.64, 0.105, 0.02), (0, 0.3775, 0.68), W, bev=0.004); stroke(p, (-0.22, 0.385, 0.69), (0.1, 0.385, 0.69), 0.014, 'k_wood_d', (0, 0, 1))
    p.cy(0.06, 0.006, (0.22, 0.378, 0.691), 'k_brass', seg=10); p.cy(0.042, 0.004, (0.22, 0.378, 0.695), K, seg=10); blob(p, (0.2, 0.36, 0.6905), 0.03, K, seed=3, n=7, h=0.002)
    def glyph(segs, x0, y0, h, w=0.009):
        for (ax, ay), (bx_, by) in segs: stroke(p, (x0 + ax * h * 0.6, y0 + ay * h, 0.01), (x0 + bx_ * h * 0.6, y0 + by * h, 0.01), w, K, (0, 0, 1))
    with G(p, piv=(0, 0.2, 0), rot=(7, 0, 0), loc=(0, 0.125, 0.67)):
        p.bx((0.64, 0.4, 0.02), (0, 0, 0), W, bev=0.005)
        for x in (-0.2, 0.2): b0(p, (0.05, 0.02, 0.004), (x, 0.19, 0.011), 'k_brass')
        glyph([((0, 1), (1, 1)), ((0.5, 1), (0.5, 0))], -0.25, -0.13, 0.075); glyph([((0, 0.5), (1, 0.5)), ((0.5, 0.9), (0.5, 0.1))], -0.185, -0.13, 0.06); glyph([((0, 1), (0, 0)), ((0, 0), (0.9, 0))], -0.125, -0.13, 0.075)   # T + L
        for i in range(4): stroke(p, (-0.28 + i * 0.022, 0.06, 0.01), (-0.275 + i * 0.022, 0.13, 0.01), 0.008, K, (0, 0, 1))                    # a tally
        stroke(p, (-0.295, 0.075, 0.0105), (-0.195, 0.12, 0.0105), 0.008, K, (0, 0, 1))
        strokes(p, [(0.215, 0.195, 0.01), (0.2, 0.05, 0.01), (0.22, -0.08, 0.01), (0.2, -0.198, 0.01)], 0.016, K, (0, 0, 1))                    # ink run from the inkwell
        with G(p, loc=(-0.02, 0.04, 0.01), rot=(0, 0, -18)): book(p, 0.15, 0.21, 0.026, 'k_fab_blue')
        p.rod((0.07, -0.16, 0.015), (0.18, -0.12, 0.015), 0.004, 'k_yellow', n=5)
    # satchel left hanging on the seat post
    p.bx((0.06, 0.24, 0.2), (0.33, -0.28, 0.5), 'k_leather', bev=0.015); b0(p, (0.012, 0.03, 0.035), (0.364, -0.28, 0.5), 'k_brass')
    p.rod((0.33, -0.37, 0.6), (0.283, -0.405, 0.765), 0.006, 'k_leather', n=4); p.rod((0.33, -0.19, 0.6), (0.283, -0.405, 0.765), 0.006, 'k_leather', n=4)

def chalkboard(p):
    W, D = 'k_wood', 'k_wood_d'; SL = kmat('kx_pa_slate', (0.045, 0.065, 0.06), rough=0.9); CH = kmat('kx_pa_chalk', (0.82, 0.82, 0.78), rough=1.0); SM = kmat('kx_pa_smear', (0.2, 0.215, 0.2), rough=1.0); rnd = random.Random(11)
    for sx in (-1, 1):                                                              # two wheeled A-frames
        x = sx * 0.85
        for sy in (-1, 1):
            beam(p, (x, sy * 0.225, 0.085), (x, sy * 0.035, 1.8), 0.026, W); p.cy(0.07, 0.03, (x, sy * 0.225, 0.035), 'k_rubber', axis='x', seg=10); b0(p, (0.045, 0.05, 0.035), (x, sy * 0.225, 0.075), 'k_dmetal')
        b0(p, (0.04, 0.36, 0.05), (x, 0, 0.45), W); b0(p, (0.065, 0.13, 0.05), (x, 0, 1.815), W); p.cy(0.065, 0.11, (sx * 0.85, 0, 1.22), 'k_brass', axis='x', seg=8)
    beam(p, (-0.85, 0.2, 0.3), (0.85, 0.2, 0.3), 0.022, W); beam(p, (-0.85, -0.2, 0.3), (0.85, -0.2, 0.3), 0.022, W)
    with G(p, rot=(-4, 0, 0), piv=(0, 0, 1.22)):                                    # the board swings on its pivots, left tipped back
        p.bx((1.62, 0.036, 1.16), (0, 0, 1.22), W, bev=0.006); b0(p, (1.5, 0.008, 1.04), (0, -0.019, 1.24), SL)
        for z in (0.85, 1.6): b0(p, (1.5, 0.02, 0.06), (0, 0.028, z), D)
        p.bx((1.5, 0.085, 0.02), (0, -0.06, 0.67), W, bev=0.004); b0(p, (1.5, 0.01, 0.03), (0, -0.098, 0.685), W)
        for x, r in ((-0.2, 10), (-0.1, -25), (0.15, 70)): b0(p, (0.055, 0.012, 0.012), (x, -0.055, 0.686), CH, rot=(0, 0, r))
        b0(p, (0.13, 0.05, 0.03), (0.45, -0.055, 0.695), 'k_fab_grey'); b0(p, (0.13, 0.05, 0.012), (0.45, -0.055, 0.716), W)
        y = -0.0235
        for r in range(6):                                                          # tally marks in fives, getting wilder toward the bottom, the last one never finished
            for c in range(7):
                if (r, c) in ((2, 4), (2, 5), (3, 5)) or (r == 5 and c > 3): continue
                ms = 0.004 + r * 0.004; cx = -0.61 + c * 0.203 + rnd.uniform(-1, 1) * ms * 2; cz = 1.66 - r * 0.165 + rnd.uniform(-1, 1) * ms; n = 2 if (r, c) == (5, 3) else 4
                for i in range(n):
                    x0 = cx - 0.045 + i * 0.03 + rnd.uniform(-1, 1) * ms; ln = rnd.uniform(-1, 1) * (0.006 + r * 0.004); h = 0.05 + rnd.uniform(-0.008, 0.008)
                    stroke(p, (x0 - ln, y, cz - h), (x0 + ln, y, cz + h), 0.012, CH)
                if n == 4: stroke(p, (cx - 0.078, y - 0.0005, cz - 0.03 + rnd.uniform(-0.012, 0.012)), (cx + 0.078, y - 0.0005, cz + 0.035 + rnd.uniform(-0.012, 0.012)), 0.012, CH)
        stroke(p, (0.1, y, 1.37), (0.52, y, 1.27), 0.14, SM); stroke(p, (0.33, y, 1.2), (0.56, y, 1.13), 0.11, SM)                               # wiped with a sleeve
        for i in range(4): strokes(p, [(-0.12 + i * 0.05, y - 0.001, 1.13 - i * 0.012), (0.08 + i * 0.05, y - 0.001, 0.98 - i * 0.01), (0.2 + i * 0.05, y - 0.001, 0.79 - i * 0.004)], 0.01, 'k_fab_grey')   # claw marks through them
        rg = [(-0.03, 0.682), (-0.1, 0.703), (-0.108, 0.68), (-0.11, 0.58), (-0.112, 0.5)]                                                       # rag over the chalk tray
        cloth(p, [[(-0.62 + j * 0.06, yy - 0.006 * math.sin(j * 2 + k), z + (0.02 * math.sin(j * 1.6) if k == 4 else 0)) for j in range(4)] for k, (yy, z) in enumerate(rg)], 'k_fab_grey', th=0.005)
    p.rod((0.68, -0.21, 0.0), (0.7, -0.15, 0.72), 0.008, 'k_wood_l', n=5)                                                                        # pointer leaning on the tray

# ------------------------------------------------------------------------------------------------ prison / asylum
def bunk(p):
    M, DM = 'k_metal', 'k_dmetal'; ST = STAIN(); TK = kmat('kx_pa_ticking', (0.6, 0.57, 0.48), rough=0.95); rnd = random.Random(8); X, Y = 0.44, 0.95
    for sx in (-1, 1):
        for sy in (-1, 1): p.rod((sx * X, sy * Y, 0.02), (sx * X, sy * Y, 1.74), 0.021, M, n=8); p.cy(0.052, 0.02, (sx * X, sy * Y, 0.01), 'k_rubber', seg=8); p.cy(0.05, 0.016, (sx * X, sy * Y, 1.745), DM, seg=8)
        for z in (0.33, 1.18): b0(p, (0.03, 2 * Y, 0.05), (sx * X, 0, z), M)
    for sy in (-1, 1):
        for z in (0.33, 0.78, 1.18, 1.7): p.rod((-X, sy * Y, z), (X, sy * Y, z), 0.014, M, n=6)
    for z0, z1 in ((0.33, 0.78), (1.18, 1.7)):
        for x in (-0.22, 0, 0.22): p.rod((x, Y, z0), (x, Y, z1), 0.008, M, n=5)
    for x in (-0.3, -0.12): p.rod((x, -Y, 0.33), (x, -Y, 0.78), 0.008, M, n=5)
    p.pipe([(-X, -0.35, 1.2), (-X, -0.35, 1.44), (-X, Y, 1.44)], 0.012, M, n=6)                                                    # guard rail
    # lower bunk: striped ticking mattress with a stain, pillow
    b0(p, (0.86, 1.88, 0.012), (0, 0, 0.35), DM)
    with G(p, loc=(0, 0, 0.356)): cush(p, 0.82, 1.84, 0.11, TK, dome=0.004, e=0.03, nx=2, ny=4)
    for x in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3): stroke(p, (x, -0.86, 0.4665), (x, 0.86, 0.4665), 0.022, 'k_fab_blue', (0, 0, 1))
    blob(p, (0.06, -0.25, 0.4705), 0.2, ST, seed=5, ry=0.3, n=11, h=0.002)
    with G(p, loc=(-0.03, 0.72, 0.468), rot=(0, 0, -7)): cush(p, 0.5, 0.3, 0.1, LINEN(), dome=0.03, e=0.06)
    # upper bunk: three slats snapped, the mattress sagging through the hole
    for i in range(10):
        y = -0.85 + i * 0.19
        if i not in (4, 5, 6): b0(p, (0.86, 0.07, 0.016), (0, y, 1.213), 'k_wood_l'); continue
        for sx in (-1, 1):
            if (i, sx) == (5, -1): continue
            L = rnd.uniform(0.26, 0.36)
            with G(p, piv=(sx * 0.42, y, 1.213), rot=(rnd.uniform(-8, 8), -sx * rnd.uniform(35, 62), 0)):
                b0(p, (L, 0.07, 0.016), (sx * (0.42 - L / 2), y, 1.213), 'k_wood_l'); p.spike((sx * (0.43 - L), y, 1.213), (sx * (0.34 - L), y + 0.01, 1.213), 0.016, 'k_wood_l', None, n=4)
    b0(p, (0.34, 0.07, 0.016), (-0.12, 0.2, 0.48), 'k_wood_l', rot=(0, 0, 38))
    sag = lambda x, y: 0.26 * math.exp(-((y - 0.1) / 0.27) ** 2) * max(0.0, 1 - (x / 0.4) ** 2) ** 1.2
    zt = lambda x, y: 1.331 - sag(x, y) - (0.05 if abs(x) > 0.4 or abs(y) > 0.91 else 0); ys = [-0.92, -0.89] + [-0.75 + i * 0.15 for i in range(11)] + [0.89, 0.92]
    slab(p, [-0.41, -0.38, -0.25, -0.12, 0, 0.12, 0.25, 0.38, 0.41], ys, zt, lambda x, y: 1.221 - sag(x, y), TK)
    for x in (-0.25, -0.12): strokes(p, [(x, y, zt(x, y)) for y in ys[1:-1]], 0.022, 'k_fab_blue', (0, 0, 1))
    for x in (0.12, 0.25): strokes(p, [(x, y, zt(x, y)) for y in ys[-5:-1]], 0.022, 'k_fab_blue', (0, 0, 1))
    # blanket dragged off the top bunk, hanging down the side
    def bl(u, k):
        y = lerp(-0.78, 0.5, k / 8)
        if u <= 0.3: x = lerp(-0.02, 0.41, u / 0.3); return (x, y, zt(min(x, 0.38), y) + 0.007)
        t = (u - 0.3) / 0.7; return (0.41 + 0.07 * smooth(t * 5) + 0.02 * math.sin(9 * y + 2 * u) * t, y, lerp(zt(0.38, y) + 0.007, 0.66 + 0.2 * math.sin(2.2 * y + 0.6), t ** 0.8))
    stained(p, bl, 9, 'k_fab_grey', 'k_fab_red', lambda k: 0.8, lambda k: 0.87, 0, 8, nA=8, nS=1, nB=2, th=0.008)
    # ladder at the foot end
    for x in (0.08, 0.36): p.rod((x, -0.985, 0.01), (x, -0.985, 1.72), 0.012, M, n=6); p.rod((x, -0.985, 1.7), (x, -0.94, 1.715), 0.012, M, n=6)
    for z in (0.3, 0.58, 0.86, 1.14, 1.42): p.rod((0.08, -0.985, z), (0.36, -0.985, z), 0.01, M, n=6)
    # under the bed: a suitcase never collected, a tin mug on its side; a pair of cuffs locked to the top rail
    p.bx((0.5, 0.34, 0.17), (0.15, -0.4, 0.087), 'k_leather', bev=0.015)
    for dy in (-0.12, 0.12): b0(p, (0.008, 0.03, 0.035), (0.402, -0.4 + dy, 0.13), 'k_brass')
    p.pipe([(0.4, -0.46, 0.1), (0.43, -0.46, 0.1), (0.43, -0.34, 0.1), (0.4, -0.34, 0.1)], 0.007, 'k_leather', n=5)
    p.cy(0.07, 0.08, (0.2, 0.2, 0.035), M, axis='y', seg=8)
    ring(p, (0.44, 0.75, 1.175), 0.05, 0.043, 0.012, 'k_chrome', ax='y'); p.rod((0.47, 0.75, 1.14), (0.47, 0.75, 1.05), 0.004, 'k_chrome', n=4); ring(p, (0.47, 0.75, 1.01), 0.04, 0.034, 0.012, 'k_chrome', ax='x')

def cell_toilet(p):
    M, DM, C, K = 'k_metal', 'k_dmetal', 'k_chrome', 'k_black'; GRM = kmat('kx_pa_grime', (0.06, 0.07, 0.05), rough=0.6); TIN = kmat('kx_pa_tin', (0.6, 0.58, 0.5), rough=0.45, metal=0.7)
    r8 = lambda w, d, cx, cy: [(cx + sx * w / 2, cy + sy * d / 2) for sx, sy in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
    o8 = lambda w, d, cx, cy: [(cx + math.cos(math.radians(a)) * w / 2, cy + math.sin(math.radians(a)) * d / 2) for a in range(225, 585, 45)]
    tray(p, r8(0.52, 0.36, 0, 0.17), o8(0.38, 0.24, 0, 0.16), 0.0, 0.88, 0.77, M, DM)                                               # cabinet with the basin sunk in its top
    p.cy(0.04, 0.004, (0, 0.16, 0.772), K, seg=8); b0(p, (0.6, 0.39, 0.01), (0, 0.165, 0.005), M)
    for sx in (-1, 1):
        for y in (0.0, 0.33): p.cy(0.024, 0.012, (sx * 0.28, y, 0.014), DM, seg=6); p.cy(0.05, 0.002, (sx * 0.28, y, 0.011), 'k_rust', seg=6)
    p.bx((0.52, 0.035, 0.16), (0, 0.332, 0.955), M, bev=0.006)                                                                     # splashback: spout, two push buttons
    p.pipe([(0, 0.315, 0.97), (0, 0.25, 0.985), (0, 0.23, 0.94)], 0.011, C, n=6)
    for sx in (-1, 1): p.cy(0.034, 0.014, (sx * 0.11, 0.312, 0.965), C, axis='y', seg=8); p.cy(0.052, 0.004, (sx * 0.11, 0.3135, 0.965), DM, axis='y', seg=8)
    b0(p, (0.09, 0.004, 0.09), (0.2, -0.012, 0.62), DM); p.cy(0.05, 0.016, (0.2, -0.016, 0.62), C, axis='y', seg=10)                # flush button
    b0(p, (0.3, 0.16, 0.4), (0, -0.06, 0.2), M)
    with G(p, loc=(0, -0.13, 0), scl=(1, 1.18, 1)):                                                                                # the bowl, no seat, bolted down
        p.lathe([(0.1, 0.0), (0.105, 0.03), (0.125, 0.2), (0.165, 0.33), (0.19, 0.385), (0.197, 0.405), (0.19, 0.418), (0.16, 0.415), (0.14, 0.37), (0.09, 0.25), (0.05, 0.2)], (0, 0, 0), M, seg=14)
        p.cy(0.185, 0.004, (0, 0, 0.262), GRM, seg=12); p.cy(0.3, 0.012, (0, 0, 0.006), M, seg=14)
        for a in (45, 135, 225, 315): c = (0.13 * math.cos(math.radians(a)), 0.13 * math.sin(math.radians(a))); p.cy(0.024, 0.012, (c[0], c[1], 0.018), DM, seg=6); p.cy(0.048, 0.002, (c[0], c[1], 0.013), 'k_rust', seg=6)
    # paper recess in the side, scratched tallies, rust runs, a leak on the floor
    b0(p, (0.004, 0.17, 0.15), (0.261, 0.17, 0.55), K); p.cy(0.1, 0.1, (0.275, 0.17, 0.55), 'k_paper', axis='y', seg=10); p.cy(0.04, 0.104, (0.275, 0.17, 0.55), 'k_wood_l', axis='y', seg=6)
    b0(p, (0.002, 0.09, 0.2), (0.326, 0.17, 0.46), 'k_paper', rot=(0, 3, 0))
    for g in range(2):
        for i in range(4): stroke(p, (0.2605, 0.04 + g * 0.14 + i * 0.022, 0.72), (0.2605, 0.045 + g * 0.14 + i * 0.022, 0.8), 0.007, K, (1, 0, 0))
        stroke(p, (0.261, 0.025 + g * 0.14, 0.735), (0.261, 0.125 + g * 0.14, 0.79), 0.007, K, (1, 0, 0))
    stroke(p, (0.2605, -0.008, 0.44), (0.2605, 0.348, 0.44), 0.006, DM, (1, 0, 0)); stroke(p, (0.2, -0.0105, 0.575), (0.208, -0.0105, 0.2), 0.024, 'k_rust'); stroke(p, (-0.21, -0.0105, 0.86), (-0.2, -0.0105, 0.42), 0.02, 'k_rust')
    blob(p, (0.19, -0.2, 0.0), 0.11, GRM, seed=2)
    # tin cup on the rim, a sliver of soap
    with G(p, loc=(0.2, 0.035, 0.88), rot=(0, 0, 40)):
        p.lathe([(0.03, 0.0), (0.034, 0.075), (0.037, 0.08), (0.031, 0.078), (0.027, 0.008)], (0, 0, 0), TIN, seg=10); p.pipe([(0.033, 0, 0.065), (0.06, 0, 0.06), (0.06, 0, 0.025), (0.032, 0, 0.02)], 0.005, TIN, n=5)
    b0(p, (0.06, 0.035, 0.015), (-0.2, 0.03, 0.8875), 'k_bone', rot=(0, 0, 20))

# ------------------------------------------------------------------------------------------------ theatre
def theatre_seats(p):
    DM, W, RD, K = 'k_dmetal', 'k_wood', 'k_fab_red', 'k_black'
    std = [(-0.2, 0.0), (0.3, 0.0), (0.3, 0.035), (0.2, 0.06), (0.15, 0.2), (0.19, 0.5), (0.27, 0.62), (0.33, 0.9), (0.3, 0.93), (0.26, 0.9), (0.2, 0.64), (-0.2, 0.64), (-0.23, 0.6), (-0.14, 0.56), (-0.02, 0.46), (0.04, 0.22), (0.0, 0.08), (-0.2, 0.035)]
    def seat(slashed=False, litter=False):                                          # hinge line = local X axis, seat reaching toward -Y
        b0(p, (0.5, 0.4, 0.03), (0, -0.2, -0.015), W); b0(p, (0.06, 0.04, 0.004), (0, -0.33, -0.032), 'k_brass')
        for sx in (-1, 1): b0(p, (0.03, 0.09, 0.05), (sx * 0.235, -0.03, -0.02), DM)
        with G(p, loc=(0, -0.2, 0)):
            zf = cush(p, 0.48, 0.38, 0.075, RD, dome=0.02, e=0.04)
            if litter: b0(p, (0.11, 0.16, 0.004), (0.08, -0.02, zf(0.08, -0.02) + 0.004), 'k_paper', rot=(0, 0, 20))
            if slashed:                                                             # two knife cuts, the stuffing pulled out
                strokes(p, [(x, y, zf(x, y)) for x, y in ((-0.15, 0.11), (-0.04, 0.02), (0.05, -0.03), (0.16, -0.12))], 0.028, K, (0, 0, 1)); strokes(p, [(x, y, zf(x, y)) for x, y in ((0.02, 0.12), (0.07, 0.02), (0.1, -0.1))], 0.02, K, (0, 0, 1))
                for x, y, s in ((-0.05, 0.03, 0.07), (0.04, -0.025, 0.09), (0.11, -0.08, 0.06), (0.07, 0.03, 0.05)): p.sp((s, s * 0.75, s * 0.5), (x, y, zf(x, y) + s * 0.12), 'k_bone', seg=6)
                p.sp((0.08, 0.06, 0.05), (0.15, -0.19, 0.05), 'k_bone', seg=6)
    with G(p, loc=(0, -0.035, 0)):
        for xc in (-0.84, -0.28, 0.28, 0.84):                                       # cast-iron standards with wooden armrests, bolted to the floor
            p.extrude(std, xc - 0.02, xc + 0.02, DM); p.bx((0.07, 0.42, 0.032), (xc, -0.015, 0.657), W, bev=0.01); b0(p, (0.1, 0.52, 0.012), (xc, 0.05, 0.006), DM)
            for y in (-0.17, 0.27): p.cy(0.026, 0.012, (xc - 0.034, y, 0.016), 'k_metal', seg=6); p.cy(0.026, 0.012, (xc + 0.034, y, 0.016), 'k_metal', seg=6)
        for sx in (-1, 1): x = sx * 0.861; p.cy(0.13, 0.012, (x, 0.09, 0.34), DM, axis='x', seg=10); p.cy(0.07, 0.016, (x, 0.09, 0.34), 'k_brass', axis='x', seg=8); b0(p, (0.006, 0.06, 0.035), (x, -0.05, 0.6), 'k_brass')
        for i, xc in enumerate((-0.56, 0, 0.56)):
            with G(p, rot=(-12, 0, 0), loc=(xc, 0.2, 0.45)):                        # backs: plywood shell, padded front
                p.bx((0.5, 0.03, 0.52), (0, 0.03, 0.26), W, bev=0.008)
                with G(p, rot=(90, 0, 0), loc=(0, 0.016, 0.27)): cush(p, 0.46, 0.46, 0.05, RD, dome=0.02, e=0.04)
            if i == 1:                                                              # middle seat folded up, hanging crooked on one hinge
                with G(p, rot=(-80, 0, 0), loc=(xc, 0.1, 0.37)):
                    with G(p, rot=(0, 5, 0)): seat()
            else:
                with G(p, rot=(-5, 0, 0), loc=(xc, 0.1, 0.37)): seat(slashed=(i == 2), litter=(i == 0))
        # a coat left over the back of the first seat
        cp = [(0.165, 0.58), (0.205, 0.78), (0.245, 0.93), (0.3, 0.988), (0.365, 0.955), (0.345, 0.75), (0.3, 0.5)]
        cloth(p, [[(-0.78 + j * 0.085 + 0.02 * math.sin(k * 1.4), y + 0.012 * math.sin(j * 2.3 + k) * (1 if k in (0, 1, 5, 6) else 0), z + (0.05 * math.sin(j * 1.5 + 1) if k in (0, 6) else 0)) for j in range(5)] for k, (y, z) in enumerate(cp)], 'k_fab_blue', th=0.012)

def piano(p):
    D, W, IV, K, BR = 'k_wood_d', 'k_wood', 'k_bone', 'k_black', 'k_brass'
    side = [(-0.02, 0.0), (0.32, 0.0), (0.32, 1.22), (-0.02, 1.22), (-0.02, 0.8), (-0.07, 0.775), (-0.3, 0.775), (-0.325, 0.75), (-0.325, 0.62), (-0.08, 0.62), (-0.02, 0.56)]
    for sx in (-1, 1):                                                              # case sides with the key-bed arms, legs under them
        p.extrude(side, sx * 0.705, sx * 0.75, D); beam(p, (sx * 0.727, -0.285, 0.62), (sx * 0.727, -0.285, 0.05), 0.034, D, rb=0.024); b0(p, (0.06, 0.33, 0.05), (sx * 0.727, -0.16, 0.025), D)
    b0(p, (1.41, 0.34, 1.2), (0, 0.15, 0.6), D); b0(p, (1.41, 0.025, 0.13), (0, -0.032, 0.065), D); b0(p, (1.36, 0.004, 0.48), (0, -0.0225, 0.375), K)
    for x in (-0.6, -0.3, 0, 0.3, 0.6): b0(p, (0.07, 0.02, 1.1), (x, 0.33, 0.6), W)
    with G(p, piv=(0, -0.035, 0.135), rot=(11, 0, 0)):                              # lower panel fallen forward, black inside
        p.bx((1.38, 0.02, 0.47), (0, -0.035, 0.37), D, bev=0.004)
        for sx in (-1, 1): p.bx((0.6, 0.012, 0.36), (sx * 0.335, -0.047, 0.37), W, bev=0.005)
    for dx in (-0.1, 0, 0.1): b0(p, (0.05, 0.004, 0.035), (dx, -0.046, 0.06), K); p.bx((0.04, 0.11, 0.014), (dx, -0.095, 0.05), BR, rot=(6, 0, 0), bev=0.004)
    # key bed, keys (some gone, some stuck down), red felt, open fall board
    p.bx((1.41, 0.305, 0.06), (0, -0.1725, 0.65), D, bev=0.005); b0(p, (1.24, 0.02, 0.03), (0, -0.313, 0.695), D); b0(p, (1.24, 0.2, 0.008), (0, -0.2, 0.684), K); b0(p, (1.24, 0.015, 0.014), (0, -0.142, 0.722), 'k_fab_red')
    for sx in (-1, 1): b0(p, (0.085, 0.285, 0.095), (sx * 0.6625, -0.18, 0.7275), D)
    for i in range(52):
        x = -0.6026 + i * 0.02364
        if i not in (7, 8, 23, 30, 31, 44):
            dn = i in (15, 36, 37); b0(p, (0.0214, 0.15, 0.026), (x, -0.225, 0.703 - (0.009 if dn else 0)), IV, rot=((-6, 0, 5) if i == 19 else (-2 if dn else 0, 0, 0)))
        if i < 51 and i % 7 in (0, 2, 3, 5, 6) and i not in (3, 10, 22, 23, 30, 33, 40, 45): b0(p, (0.0125, 0.095, 0.016), (x + 0.01182, -0.1975, 0.724), K)
    with G(p, piv=(0, -0.1, 0.73), rot=(-10, 0, 0)): p.bx((1.24, 0.018, 0.15), (0, -0.1, 0.805), D, bev=0.004); b0(p, (0.22, 0.004, 0.03), (0, -0.111, 0.82), BR)
    # upper panel, music desk with sheet music, candle sconces
    p.bx((1.41, 0.03, 0.43), (0, -0.035, 1.0), D, bev=0.004); p.bx((0.56, 0.012, 0.3), (0, -0.054, 1.04), W, bev=0.005)
    for sx in (-1, 1): p.bx((0.3, 0.012, 0.3), (sx * 0.5, -0.054, 1.04), W, bev=0.005)
    b0(p, (0.66, 0.045, 0.012), (0, -0.078, 0.94), W); b0(p, (0.66, 0.006, 0.02), (0, -0.099, 0.95), W)
    def page():
        b0(p, (0.21, 0.003, 0.29), (0, 0, 0.145), 'k_paper')
        for z in (0.06, 0.115, 0.17, 0.225): stroke(p, (-0.085, -0.0016, z), (0.085, -0.0016, z), 0.022, 'k_fab_grey')
    with G(p, loc=(-0.13, -0.086, 0.947), rot=(-9, 0, 0)): page()
    with G(p, loc=(0.1, -0.088, 0.947), rot=(-9, 0, 0)):
        with G(p, rot=(0, 13, 0)): page()
    with G(p, piv=(0.3, -0.3, 0), rot=(0, 0, 7)): b0(p, (0.21, 0.17, 0.003), (0.3, -0.245, 0.742), 'k_paper'); b0(p, (0.21, 0.003, 0.13), (0.3, -0.331, 0.678), 'k_paper', rot=(4, 0, 0))   # a sheet slipping off the keys
    b0(p, (0.21, 0.29, 0.003), (-0.4, -0.2, 0.002), 'k_paper', rot=(0, 0, 32))
    for sx in (-1, 1):
        x = sx * 0.62; p.cy(0.04, 0.012, (x, -0.066, 1.08), BR, axis='y', seg=8)
        if sx > 0: p.pipe([(x, -0.066, 1.08), (x, -0.13, 1.07), (x, -0.15, 1.1)], 0.006, BR, n=5); p.lathe([(0.008, 0), (0.022, 0.012), (0.022, 0.03), (0.014, 0.03)], (x, -0.15, 1.1), BR, seg=8); p.cy(0.016, 0.035, (x, -0.15, 1.145), IV, seg=6)
        else: p.pipe([(x, -0.066, 1.08), (x, -0.12, 1.05), (x, -0.135, 0.98)], 0.006, BR, n=5); p.lathe([(0.008, 0), (0.022, -0.012), (0.022, -0.03), (0.014, -0.03)], (x, -0.135, 0.98), BR, seg=8)
    # lid, candle stub burnt down on it with wax run over the edge, loose keys on the floor
    p.bx((1.52, 0.4, 0.03), (0, 0.13, 1.235), D, bev=0.008)
    blob(p, (0.5, 0.04, 1.25), 0.05, IV, seed=4, h=0.004); p.cy(0.034, 0.035, (0.5, 0.04, 1.27), IV, seg=8); p.cy(0.005, 0.014, (0.5, 0.04, 1.293), K, seg=4)
    stroke(p, (0.49, 0.0, 1.2505), (0.47, -0.066, 1.2505), 0.016, IV, (0, 0, 1)); stroke(p, (0.47, -0.0705, 1.245), (0.47, -0.0705, 1.222), 0.014, IV)
    b0(p, (0.0214, 0.15, 0.026), (0.1, -0.27, 0.013), IV, rot=(0, 0, 40)); b0(p, (0.0214, 0.15, 0.026), (-0.2, -0.25, 0.013), IV, rot=(0, 0, -65)); b0(p, (0.0125, 0.095, 0.016), (0.0, -0.3, 0.008), K, rot=(0, 0, 15))

# ------------------------------------------------------------------------------------------------ hotel
def reception(p):
    W, D, T, BR, K, IV = 'k_wood', 'k_wood_d', 'k_trim', 'k_brass', 'k_black', 'k_bone'; ST = STAIN()
    p.bx((2.2, 0.06, 1.06), (0, -0.32, 0.53), W, bev=0.005); p.bx((2.2, 0.022, 0.13), (0, -0.358, 0.065), D, bev=0.004)                # front wall, skirting
    for x in (-0.81, -0.27, 0.27, 0.81): b0(p, (0.47, 0.006, 0.62), (x, -0.352, 0.5), D); p.bx((0.39, 0.022, 0.54), (x, -0.36, 0.5), W, bev=0.008)     # raised panels in dark surrounds
    p.bx((2.2, 0.016, 0.08), (0, -0.357, 0.9), T, bev=0.004)                                                                         # trim band
    p.bx((2.26, 0.34, 0.045), (0, -0.25, 1.0825), D, bev=0.01); b0(p, (2.264, 0.344, 0.012), (0, -0.25, 1.076), T)                    # customer ledge with a trim nosing
    for x in (-1.07, -0.54, 0, 0.54, 1.07): p.extrude([(-0.35, 0.975), (-0.35, 1.06), (-0.412, 1.06)], x - 0.025, x + 0.025, D)
    for sx in (-1, 1):
        p.extrude([(-0.35, 0), (0.4, 0), (0.4, 0.76), (-0.09, 0.76), (-0.09, 1.06), (-0.35, 1.06)], sx * 1.04, sx * 1.1, W)
        b0(p, (0.006, 0.5, 0.5), (sx * 1.101, 0.02, 0.42), D); p.bx((0.02, 0.42, 0.42), (sx * 1.106, 0.02, 0.42), W, bev=0.006)
    p.bx((2.08, 0.69, 0.04), (0, 0.055, 0.74), W, bev=0.005)                                                                         # staff desk
    for x in (-0.52, 0, 0.52): b0(p, (0.02, 0.2, 0.3), (x, -0.19, 0.91), W)
    for x, r in ((-0.8, 5), (-0.3, -8), (0.25, 3)): b0(p, (0.2, 0.15, 0.02 + abs(r) * 0.004), (x, -0.19, 0.775), 'k_paper', rot=(0, 0, r))
    b0(p, (0.5, 0.56, 0.7), (0.77, 0.02, 0.37), W); b0(p, (1.5, 0.4, 0.02), (-0.25, -0.05, 0.36), W)                                   # drawer pedestal, shelf in the kneehole
    for i, z in enumerate((0.14, 0.37, 0.6)):
        dy = 0.1 if i == 1 else 0.0; p.bx((0.44, 0.02, 0.2), (0.77, 0.31 + dy, z), D, bev=0.004); p.rod((0.7, 0.328 + dy, z), (0.84, 0.328 + dy, z), 0.008, BR, n=5)
        if dy: b0(p, (0.42, 0.1, 0.15), (0.77, 0.35, z - 0.01), W); b0(p, (0.4, 0.09, 0.004), (0.77, 0.35, z + 0.066), K); b0(p, (0.3, 0.004, 0.06), (0.76, 0.36, z + 0.08), 'k_paper', rot=(8, 0, 4))
    b0(p, (0.3, 0.22, 0.14), (-0.7, -0.05, 0.44), 'k_dmetal'); b0(p, (0.05, 0.25, 0.3), (-0.3, -0.05, 0.52), 'k_fab_red', rot=(0, 12, 0)); b0(p, (0.05, 0.25, 0.3), (-0.22, -0.05, 0.52), 'k_fab_green', rot=(0, 12, 0))
    # desk bell and 'please ring' plate
    with G(p, loc=(0.42, -0.27, 1.105)):
        p.cy(0.115, 0.012, (0, 0, 0.006), K, seg=12); p.lathe([(0.05, 0.012), (0.048, 0.03), (0.036, 0.048), (0.016, 0.058), (0.006, 0.06)], (0, 0, 0), BR, seg=12); p.cy(0.014, 0.016, (0, 0, 0.066), 'k_chrome', seg=6)
    with G(p, loc=(0.66, -0.3, 1.105), rot=(0, 0, -12)): p.extrude([(-0.03, 0), (0.03, 0), (0, 0.06)], -0.09, 0.09, BR)
    # guest register lying open, pen across it, blood on the ledge
    with G(p, loc=(-0.2, -0.25, 1.105), rot=(0, 0, 7)):
        book(p, 0.22, 0.29, 0.03, 'k_leather', opened=True, lines=7); b0(p, (0.014, 0.22, 0.002), (-0.03, -0.09, 0.026), 'k_fab_red', rot=(0, 0, -10)); p.rod((0.05, -0.08, 0.03), (0.19, 0.01, 0.024), 0.005, K, n=5)
    blob(p, (-0.5, -0.33, 1.1055), 0.05, ST, seed=7, n=8, h=0.002); blob(p, (-0.42, -0.25, 1.1055), 0.02, ST, seed=9, n=6, h=0.002)
    for i in range(4): strokes(p, [(-0.36 + i * 0.036, -0.3715, 0.75 - abs(i - 1.5) * 0.02), (-0.345 + i * 0.036, -0.3715, 0.52), (-0.31 + i * 0.032, -0.3715, 0.29 + i * 0.03)], 0.016, ST)     # dragged down the panelling
    p.prism([(-0.37, 0.74), (-0.32, 0.79), (-0.25, 0.78), (-0.22, 0.73), (-0.26, 0.69), (-0.34, 0.69)], -0.3735, -0.37, ST)
    # dead banker's lamp knocked flat, its cord trailing behind
    with G(p, loc=(-1.0, -0.25, 1.161), rot=(0, 0, -78)):
        with G(p, rot=(-94, 0, 0)):
            p.bx((0.17, 0.11, 0.022), (0, 0, 0.011), BR, bev=0.006); p.pipe([(0, 0.02, 0.02), (0, 0.02, 0.24), (0, -0.03, 0.3)], 0.009, BR, n=6)
            p.sweep([((-0.12, -0.05, 0.3), 0.055, 0.045, None), ((0.12, -0.05, 0.3), 0.055, 0.045, None)], 'k_green', n=8, caps=('round', 'round')); b0(p, (0.2, 0.07, 0.006), (0, -0.05, 0.256), K)
    p.pipe([(-1.0, -0.2, 1.11), (-0.97, -0.085, 1.112), (-0.96, -0.07, 0.95), (-0.9, 0.0, 0.766), (-0.7, 0.2, 0.766)], 0.005, K, n=4)
    # telephone on the desk, the handset dropped over the counter and left hanging
    p.bx((0.2, 0.17, 0.07), (0.75, 0.1, 0.795), IV, bev=0.012); p.cy(0.1, 0.012, (0.75, 0.08, 0.835), K, seg=10)
    for sx in (-1, 1): b0(p, (0.03, 0.05, 0.03), (0.75 + sx * 0.07, 0.15, 0.84), IV)
    p.pipe([(0.84, 0.1, 0.79), (0.88, -0.07, 1.112), (0.9, -0.25, 1.112), (0.9, -0.427, 1.108), (0.9, -0.432, 0.9), (0.91, -0.41, 0.64)], 0.005, K, n=4)
    p.rod((0.91, -0.395, 0.64), (0.905, -0.395, 0.45), 0.017, IV, n=6); p.cy(0.055, 0.035, (0.91, -0.39, 0.62), IV, axis='y', seg=8); p.cy(0.055, 0.035, (0.905, -0.39, 0.47), IV, axis='y', seg=8)

PIECES = [('pew', pew), ('altar', altar), ('coffin', coffin), ('gurney', gurney), ('screen', screen), ('school_desk', school_desk), ('chalkboard', chalkboard), ('bunk', bunk),
          ('cell_toilet', cell_toilet), ('theatre_seats', theatre_seats), ('piano', piano), ('reception', reception)]
