# DEAD AIR recovery van, rebuilt. Three kit pieces: nv_van, nv_door_l, nv_door_r (the game falls back to vehicles/van.glb without them).
# Model space is what the game scales by 1.35: X = left/right, front = -Y, rear = +Y, Z up. The numbers the game depends on:
#   cargo floor top z = 0.496; cargo bay clear inside x = +-1.05, from the bulkhead y = -0.556 to the rear y = 2.93; body sides 1.08..1.2;
#   ceiling lamp at (0, 1.19, 2.3); rear door leaves hinge at (-+0.99, 2.93) and are modelled CLOSED with the hinge at their origin.
import math
from kit_lib import *
C = lambda a: math.cos(math.radians(a)); S_ = lambda a: math.sin(math.radians(a))
HW, IW = 1.2, 1.08
FL, ROOF, CROOF, BELT = 0.496, 2.48, 2.16, 1.36
YF, YC, YA, YB, YR = -2.82, -1.95, -1.55, -0.62, 2.93      # grille, cowl, top of the windscreen, bulkhead, rear
AXF, AXR, WR, WX = -2.1, 1.55, 0.43, 1.0                    # axles, wheel radius, wheel centre x
MID = (YB + YR) / 2; LEN = YR - YB

def mats():
    return dict(
        PAINT=kmat('kx_van_paint', (0.17, 0.33, 0.34), rough=0.42, metal=0.3), CREAM=kmat('kx_van_cream', (0.74, 0.68, 0.5), rough=0.5),
        ROOFM=kmat('kx_van_rooftop', (0.52, 0.54, 0.5), rough=0.6), LINER=kmat('kx_van_liner', (0.4, 0.42, 0.4), rough=0.75),
        GLASS=kmat('kx_van_glass', (0.1, 0.15, 0.17), rough=0.05, alpha=0.38), HEAD=kmat('kx_van_headlight', (1.0, 0.95, 0.8), rough=0.2, emit=(1.0, 0.9, 0.7), estr=3.0),
        TAIL=kmat('kx_van_taillight', (0.9, 0.08, 0.05), rough=0.3, emit=(1.0, 0.1, 0.05), estr=2.2), AMB=kmat('kx_van_amber_light', (1.0, 0.6, 0.1), rough=0.3, emit=(1.0, 0.55, 0.08), estr=2.2),
        CEIL=kmat('kx_van_cabin_light', (1.0, 0.92, 0.75), rough=0.3, emit=(1.0, 0.85, 0.6), estr=2.6), MUD=kmat('kx_van_mud', (0.13, 0.1, 0.07), rough=1.0),
        TAPE=kmat('kx_van_reflective', (0.8, 0.8, 0.74), rough=0.35, emit=(0.2, 0.2, 0.16), estr=1.0), STN=kmat('kx_stain2', (0.22, 0.15, 0.09), rough=1.0))

GLY = {'A': " ### |#   #|#   #|#####|#   #|#   #|#   #", 'C': " ####|#    |#    |#    |#    |#    | ####", 'D': "#### |#   #|#   #|#   #|#   #|#   #|#### ",
       'E': "#####|#    |#    |#### |#    |#    |#####", 'I': "#####|  #  |  #  |  #  |  #  |  #  |#####", 'O': " ### |#   #|#   #|#   #|#   #|#   #| ### ",
       'R': "#### |#   #|#   #|#### |# #  |#  # |#   #", 'S': " ####|#    |#    | ### |    #|    #|#### ", 'V': "#   #|#   #|#   #|#   #|#   #| # # |  #  ",
       'Y': "#   #|#   #| # # |  #  |  #  |  #  |  #  ", ' ': "     |     |     |     |     |     |     "}
def text(p, s, put, px, m, th=0.006):
    """pixel lettering. put(u, v, w, h) -> (size, centre) of a box u..u+w along the line and v..v+h up from its baseline"""
    for ci, ch in enumerate(s):
        rows = GLY[ch].split('|'); g = [[rows[6 - r][c] == '#' for c in range(5)] for r in range(7)]; u0 = ci * 6 * px
        for c in range(5):                              # long vertical strokes first, then what is left in rows
            r = 0
            while r < 7:
                if g[r][c]:
                    e = r
                    while e < 7 and g[e][c]: e += 1
                    if e - r >= 3:
                        for k in range(r, e): g[k][c] = False
                        sz, ct = put(u0 + c * px, r * px, px, (e - r) * px); p.bx(sz, ct, m, bev=0)
                    r = e
                else: r += 1
        for r in range(7):
            c = 0
            while c < 5:
                if g[r][c]:
                    e = c
                    while e < 5 and g[r][e]: e += 1
                    sz, ct = put(u0 + c * px, r * px, (e - c) * px, px); p.bx(sz, ct, m, bev=0); c = e
                else: c += 1

def wheel(p, x, y, M, z=WR):
    sg = 1 if x > 0 else -1
    p.sweep([((x - 0.15, y, z), 0.36, 0.36, None), ((x - 0.13, y, z), 0.415, 0.415, None), ((x - 0.09, y, z), WR, WR, None), ((x + 0.09, y, z), WR, WR, None), ((x + 0.13, y, z), 0.415, 0.415, None), ((x + 0.15, y, z), 0.36, 0.36, None)],
            'k_rubber', n=18, caps=(0.0, 0.0), up=(0, 0, 1))
    for i in range(16):                                 # shoulder lugs
        for k, off in ((1, 0.0), (-1, 11.25)):
            a = i * 22.5 + off; p.bx((0.07, 0.075, 0.028), (x + k * 0.1, y + C(a) * (WR + 0.004), z + S_(a) * (WR + 0.004)), 'k_rubber', rot=(a + 90, 0, 0), bev=0)
    xo = x + sg * 0.151
    p.cy(0.5, 0.012, (xo, y, z), M['CREAM'], axis='x', seg=16); p.cy(0.3, 0.03, (xo + sg * 0.012, y, z), 'k_chrome', axis='x', seg=12, d2=0.2); p.sp((0.06, 0.13, 0.13), (xo + sg * 0.03, y, z), 'k_chrome', seg=8)
    for i in range(6):
        a = i * 60; p.cy(0.03, 0.02, (xo + sg * 0.012, y + C(a) * 0.105, z + S_(a) * 0.105), 'k_dmetal', axis='x', seg=6)
        p.bx((0.006, 0.1, 0.035), (xo + sg * 0.008, y + C(a + 30) * 0.2, z + S_(a + 30) * 0.2), 'k_black', rot=(a + 120, 0, 0), bev=0)
    p.cy(0.5, 0.012, (x - sg * 0.151, y, z), 'k_black', axis='x', seg=12)

def arch(cy): return [(cy - 0.52, 0.45)] + [(cy + 0.52 * C(a), 0.43 + 0.52 * S_(a)) for a in (165, 145, 125, 105, 90, 75, 55, 35, 15)] + [(cy + 0.52, 0.45)]

def nv_van(p):
    M = mats(); PAINT, CREAM, LINER, GLASS = M['PAINT'], M['CREAM'], M['LINER'], M['GLASS']
    # ================= body shell =================
    side = [(YF + 0.02, 0.58)] + arch(AXF) + arch(AXR) + [(YR, 0.45), (YR, 2.43), (YR - 0.05, ROOF), (YB + 0.05, ROOF), (YB, 2.43), (YB, BELT), (YC, BELT), (-2.7, 1.225), (YF + 0.02, 1.14)]
    p.extrude(side, IW, HW, PAINT); p.extrude(side, -HW, -IW, PAINT)
    p.extrude([(YF, 0.62), (YF - 0.02, 1.14), (-2.74, 1.235), (YC, 1.375), (YC, 0.62)], -IW, IW, PAINT)                     # nose: grille face, bonnet, firewall
    p.bx((1.2, 0.76, 0.02), (0, -2.34, 1.318), PAINT, rot=(10.2, 0, 0), bev=0.006)                                         # bonnet bulge
    for sx in (-1, 1):
        for i in range(4): p.bx((0.16, 0.03, 0.006), (sx * 0.82, -2.5 + i * 0.07, 1.292 + i * 0.0126), 'k_black', rot=(10.2, 0, 0), bev=0)   # louvres
        for ax in (AXF, AXR):
            p.bx((0.008, 1.06, 0.58), (sx * 1.085, ax, 0.72), 'k_black', bev=0)                                             # the dark of the wheel well
            p.pipe([(sx * (HW + 0.012), y, z) for y, z in arch(ax)], 0.028, 'k_rubber', n=5)                                # arch flare
            wheel(p, sx * WX, ax, M)
            p.bx((0.34, 0.016, 0.34), (sx * 1.0, ax + 0.6, 0.3), 'k_rubber', rot=(-6, 0, 0), bev=0)                         # mud flap
            for dy, dz, d in ((0.6, 0.52, 0.16), (0.7, 0.62, 0.1), (0.66, 0.74, 0.06), (0.82, 0.55, 0.12), (0.93, 0.5, 0.08), (0.8, 0.7, 0.04), (1.02, 0.58, 0.05), (-0.62, 0.5, 0.1), (-0.7, 0.58, 0.05)):
                p.cy(d, 0.006, (sx * (HW + 0.002), ax + dy, dz), M['MUD'], axis='x', seg=7, smooth=False)                   # thrown mud
        p.bx((0.03, AXR - AXF - 1.1, 0.09), (sx * (HW + 0.006), (AXF + AXR) / 2, 0.5), 'k_dmetal', bev=0)                   # sill
        p.bx((0.008, 0.34, 0.05), (sx * (HW + 0.002), AXR + 1.1, 0.48), 'k_rust', bev=0); p.bx((0.034, 0.3, 0.05), (sx * (HW + 0.006), 0.1 + sx * 0.4, 0.47), 'k_rust', bev=0)
        # livery: cream band with the long name in it, the short name above
        p.bx((0.008, LEN - 0.06, 0.24), (sx * (HW + 0.003), MID, 1.24), CREAM, bev=0); p.bx((0.008, YB - YC, 0.2), (sx * (HW + 0.003), (YB + YC) / 2, 1.24), CREAM, bev=0)
        p.bx((0.008, 0.62, 0.1), (sx * (HW + 0.003), -2.3, 1.13), CREAM, rot=(10, 0, 0), bev=0)
        put = lambda u, v, w, h, sx=sx, y0=(-0.15 if sx > 0 else 2.25), z0=1.55: ((0.008, w, h), (sx * (HW + 0.004), y0 + sx * (u + w / 2), z0 + v + h / 2))
        text(p, 'DEAD AIR', put, 0.05, CREAM)
        put2 = lambda u, v, w, h, sx=sx, y0=(0.11 if sx > 0 else 1.99), z0=1.175: ((0.008, w, h), (sx * (HW + 0.008), y0 + sx * (u + w / 2), z0 + v + h / 2))
        text(p, 'RECOVERY SERVICES', put2, 0.0185, PAINT)
        p.bx((0.02, 0.1, 0.045), (sx * (HW + 0.01), YB + 0.14, 2.36), M['AMB'], bev=0.004); p.bx((0.02, 0.1, 0.045), (sx * (HW + 0.01), YR - 0.14, 2.36), M['TAIL'], bev=0.004)   # side markers
        # ================= cab: pillars, glass, door =================
        p.rod((sx * 1.14, YC, BELT), (sx * 1.14, YA, 2.1), 0.036, PAINT, n=6); p.bx((0.08, 0.09, 2.1 - BELT), (sx * 1.15, YB - 0.045, (BELT + 2.1) / 2), PAINT, bev=0)
        g = [(YC + 0.05, BELT), (YB - 0.09, BELT), (YB - 0.09, 2.08), (YA + 0.03, 2.08)]
        p.extrude(g, sx * 1.13 - 0.004, sx * 1.13 + 0.004, GLASS); p.bx((0.03, 0.03, 0.7), (sx * 1.14, -1.38, 1.71), 'k_chrome', bev=0)
        for y in (-1.56, -0.7): p.bx((0.006, 0.012, 0.86), (sx * (HW + 0.002), y, 0.93), 'k_black', bev=0)                  # door shut lines
        p.bx((0.006, 0.86, 0.012), (sx * (HW + 0.002), -1.13, 0.505), 'k_black', bev=0)
        p.bx((0.03, 0.15, 0.03), (sx * (HW + 0.02), -0.86, 1.09), 'k_chrome', bev=0.008); p.cy(0.03, 0.01, (sx * (HW + 0.008), -0.86, 1.0), 'k_chrome', axis='x', seg=8)
        p.bx((0.14, 0.72, 0.035), (sx * (HW + 0.05), -1.1, 0.4), 'k_metal', bev=0.006)                                      # cab step
        for y in (-1.38, -0.82): p.bx((0.03, 0.03, 0.1), (sx * (HW + 0.03), y, 0.44), 'k_dmetal', bev=0)
        p.pipe([(sx * 1.17, -1.84, 1.5), (sx * 1.44, -1.9, 1.52), (sx * 1.44, -1.9, 2.0), (sx * 1.17, -1.66, 1.98)], 0.014, 'k_dmetal', n=6)      # mirror arm
        p.bx((0.2, 0.05, 0.36), (sx * 1.45, -1.9, 1.76), 'k_dmetal', bev=0.012); p.bx((0.17, 0.006, 0.32), (sx * 1.45, -1.872, 1.76), 'k_chrome', bev=0)
        # ================= rear corners =================
        p.bx((0.09, 0.08, 2.36 - FL), (sx * 1.035, YR - 0.04, (FL + 2.36) / 2), PAINT, bev=0)
        p.bx((0.085, 0.02, 0.32), (sx * 1.14, YR + 0.008, 1.1), M['TAIL'], bev=0.006); p.bx((0.085, 0.02, 0.13), (sx * 1.14, YR + 0.008, 1.35), M['AMB'], bev=0.006); p.bx((0.085, 0.02, 0.1), (sx * 1.14, YR + 0.008, 0.87), 'k_white', bev=0.006)
        p.bx((0.1, 0.012, 0.66), (sx * 1.14, YR + 0.003, 1.1), 'k_black', bev=0)
        p.pipe([(sx * 1.0, YR - 0.1, 1.2), (sx * 0.94, YR - 0.1, 1.24), (sx * 0.94, YR - 0.1, 1.72), (sx * 1.0, YR - 0.1, 1.76)], 0.012, 'k_chrome', n=6)   # grab handle inside the door
    # ---- front
    p.bx((1.52, 0.04, 0.44), (0, YF - 0.012, 0.9), 'k_chrome', bev=0.012); p.bx((1.42, 0.02, 0.34), (0, YF - 0.03, 0.9), 'k_black', bev=0)
    for i in range(6): p.bx((1.4, 0.02, 0.02), (0, YF - 0.042, 0.762 + i * 0.055), 'k_chrome', bev=0)
    p.bx((0.03, 0.024, 0.34), (0, YF - 0.046, 0.9), 'k_chrome', bev=0); p.bx((0.2, 0.012, 0.07), (0, YF - 0.06, 1.0), M['CREAM'], bev=0.004)
    for sx in (-1, 1):
        p.cy(0.31, 0.05, (sx * 0.96, YF - 0.012, 0.93), 'k_chrome', axis='y', seg=16); p.cy(0.25, 0.02, (sx * 0.96, YF - 0.04, 0.93), M['HEAD'], axis='y', seg=14)
        p.bx((0.22, 0.03, 0.075), (sx * 0.96, YF - 0.01, 0.705), M['AMB'], bev=0.008)
        p.bx((0.11, 0.09, 0.3), (sx * 0.5, YF - 0.2, 0.52), 'k_rubber', bev=0.02)
        p.pipe([(sx * 0.82, YF - 0.06, 0.4), (sx * 0.82, YF - 0.2, 0.36), (sx * 0.9, YF - 0.2, 0.36), (sx * 0.9, YF - 0.06, 0.4)], 0.016, 'k_red', n=5)   # tow eye
        p.cy(0.13, 0.07, (sx * 0.7, YF - 0.17, 0.33), 'k_dmetal', axis='y', seg=10); p.cy(0.1, 0.012, (sx * 0.7, YF - 0.21, 0.33), 'k_white', axis='y', seg=10)   # fog lamps
        G = lambda x, t: (x, YC + 0.4 * t - 0.018, BELT + 0.02 + 0.72 * t); p.rod(G(sx * 0.6, 0.02), G(sx * 0.3, 0.42), 0.007, 'k_black', n=4); p.rod(G(sx * 0.47, 0.33), G(sx * 0.13, 0.51), 0.01, 'k_black', n=4)   # wipers
    p.bx((2.5, 0.17, 0.2), (0, YF - 0.11, 0.5), 'k_chrome', bev=0.035)
    p.bx((0.36, 0.01, 0.13), (0, YF - 0.2, 0.5), 'k_white', bev=0)
    for i in range(2): p.bx((0.26 - i * 0.06, 0.004, 0.022), (0, YF - 0.206, 0.52 - i * 0.045), 'k_black', bev=0)
    # ---- windscreen and cab roof
    p.extrude([(YC, BELT + 0.01), (YC + 0.012, BELT + 0.01), (YA + 0.012, 2.09), (YA, 2.09)], -1.11, 1.11, GLASS)
    p.rod((0, YC, BELT), (0, YA, 2.1), 0.02, PAINT, n=5); p.bx((2.3, 0.05, 0.04), (0, YC + 0.01, BELT), 'k_black', bev=0)
    p.bx((2.38, YB - YA + 0.14, 0.09), (0, (YA + YB) / 2 - 0.05, 2.125), PAINT, bev=0.03)
    p.bx((1.4, 0.07, 0.05), (0, YB + 0.09, ROOF + 0.03), 'k_dmetal', bev=0.01)                                              # light bar, on the box so the name board stays clear
    for i, x in enumerate((-0.57, -0.19, 0.19, 0.57)):
        p.cy(0.18, 0.11, (x, YB + 0.07, ROOF + 0.15), 'k_dmetal', axis='y', seg=12); p.cy(0.15, 0.012, (x, YB + 0.01, ROOF + 0.15), M['HEAD'] if i in (1, 2) else 'k_white', axis='y', seg=12)
    for sx in (-1, 1):                                                                                                      # beacons
        p.cy(0.2, 0.04, (sx * 0.92, -0.98, 2.19), 'k_dmetal', seg=12); p.cy(0.15, 0.13, (sx * 0.92, -0.98, 2.27), M['AMB'], seg=12); p.cy(0.16, 0.02, (sx * 0.92, -0.98, 2.345), 'k_dmetal', seg=12)
    # ---- box front: paint, lit name board, clearance lamps
    p.bx((2 * IW, 0.014, 0.28), (0, YB - 0.007, 2.3), PAINT, bev=0); p.bx((1.3, 0.02, 0.2), (0, YB - 0.022, 2.3), 'k_black', bev=0.006)
    text(p, 'DEAD AIR', lambda u, v, w, h: ((w, 0.008, h), (-0.5 + u + w / 2, YB - 0.034, 2.235 + v + h / 2)), 0.0215, M['AMB'])
    for x in (-0.98, -0.8, 0.8, 0.98): p.bx((0.09, 0.03, 0.04), (x, YB - 0.02, 2.4), M['AMB'], bev=0.006)
    # ================= bulkhead (a mesh hatch between cab and bay), roof, floor =================
    p.bx((2 * IW, 0.064, 1.45 - 0.45), (0, YB + 0.032, 0.95), LINER, bev=0); p.bx((2 * IW, 0.064, 2.42 - 1.85), (0, YB + 0.032, 2.135), LINER, bev=0)
    for sx in (-1, 1): p.bx((IW - 0.36, 0.064, 0.4), (sx * (0.36 + (IW - 0.36) / 2), YB + 0.032, 1.65), LINER, bev=0)
    for i in range(7): p.rod((-0.36 + i * 0.12, YB + 0.032, 1.45), (-0.36 + i * 0.12, YB + 0.032, 1.85), 0.006, 'k_dmetal', n=4)
    for i in range(3): p.rod((-0.36, YB + 0.032, 1.55 + i * 0.1), (0.36, YB + 0.032, 1.55 + i * 0.1), 0.006, 'k_dmetal', n=4)
    p.bx((2 * IW, LEN, 0.07), (0, MID, ROOF - 0.035), M['ROOFM'], bev=0)
    for i in range(6): p.bx((2 * HW - 0.04, 0.05, 0.02), (0, YB + 0.3 + i * 0.6, ROOF + 0.008), M['ROOFM'], bev=0)
    p.bx((2 * IW, LEN, 0.066), (0, MID, FL - 0.033), 'k_metal', bev=0); p.bx((2 * IW, YB - YC, 0.06), (0, (YB + YC) / 2, 0.47), 'k_black', bev=0)
    for i in range(9): p.bx((0.02, LEN - 0.2, 0.006), (-0.8 + i * 0.2, MID, FL + 0.002), 'k_dmetal', bev=0)
    p.bx((2 * 0.99, 0.1, 0.012), (0, YR - 0.05, FL + 0.004), 'k_chrome', bev=0); p.bx((2 * IW, 0.08, 0.07), (0, YR - 0.04, 2.395), PAINT, bev=0)
    for x in (-0.26, 0, 0.26): p.bx((0.09, 0.02, 0.035), (x, YR + 0.006, 2.447), M['TAIL'], bev=0.004)
    # ================= rear step, underside =================
    p.bx((2.34, 0.32, 0.06), (0, YR + 0.14, 0.37), 'k_metal', bev=0.012)
    for i in range(5): p.bx((2.2, 0.018, 0.008), (0, YR + 0.03 + i * 0.055, 0.403), 'k_dmetal', bev=0)
    for sx in (-1, 1): p.bx((0.06, 0.3, 0.12), (sx * 0.6, YR + 0.06, 0.3), 'k_black', bev=0); p.bx((0.12, 0.03, 0.1), (sx * 1.05, YR + 0.29, 0.37), M['TAPE'], bev=0)
    p.bx((0.44, 0.02, 0.18), (0, YR + 0.288, 0.29), 'k_black', bev=0); p.bx((0.36, 0.01, 0.13), (0, YR + 0.302, 0.3), 'k_white', bev=0); p.bx((0.24, 0.004, 0.022), (0, YR + 0.308, 0.31), 'k_black', bev=0); p.sp(0.07, (0, YR + 0.36, 0.25), 'k_chrome', seg=8); p.bx((0.06, 0.16, 0.04), (0, YR + 0.3, 0.2), 'k_black', bev=0)
    for sx in (-1, 1): p.bx((0.1, 5.4, 0.13), (sx * 0.45, 0.0, 0.34), 'k_black', bev=0)                                    # chassis rails
    for ax in (AXF, AXR): p.rod((-WX, ax, WR), (WX, ax, WR), 0.05, 'k_dmetal', n=6)
    p.sp((0.3, 0.28, 0.2), (0, AXR, 0.37), 'k_dmetal', seg=8); p.rod((0, AXR, WR), (0, -1.6, 0.4), 0.035, 'k_dmetal', n=6)
    p.pipe([(0.62, -1.7, 0.3), (0.62, 0.0, 0.28), (0.62, 0.9, 0.28), (0.78, 2.2, 0.26), (1.16, 2.38, 0.26)], 0.035, 'k_dmetal', n=6); p.cy(0.2, 0.62, (0.62, 0.3, 0.28), 'k_rust', axis='y', seg=10)
    p.bx((0.3, 0.95, 0.27), (-0.86, 0.18, 0.3), 'k_dmetal', bev=0.03); p.cy(0.07, 0.04, (-(HW + 0.012), 0.35, 0.82), 'k_chrome', axis='x', seg=8)
    for y in (-0.2, 0.55): p.bx((0.32, 0.03, 0.3), (-0.86, y, 0.31), 'k_metal', bev=0)
    # ================= roof gear =================
    RZ = 2.62; rk = [(-1.0, 0.25), (1.0, 0.25), (1.0, 2.7), (-1.0, 2.7), (-1.0, 0.25)]
    p.pipe([(x, y, RZ) for x, y in rk], 0.018, 'k_dmetal', n=6)
    for x in (-1.0, 1.0):
        for y in (0.25, 1.07, 1.88, 2.7): p.rod((x, y, ROOF), (x, y, RZ), 0.014, 'k_dmetal', n=5)
    for y in (0.66, 1.07, 1.48, 1.88, 2.29): p.rod((-1.0, y, RZ - 0.06), (1.0, y, RZ - 0.06), 0.012, 'k_dmetal', n=5)
    p.sweep([((0.5, 2.05, RZ - 0.04), WR, WR, None), ((0.5, 2.05, RZ + 0.02), WR + 0.005, WR + 0.005, None), ((0.5, 2.05, RZ + 0.2), WR + 0.005, WR + 0.005, None), ((0.5, 2.05, RZ + 0.26), 0.37, 0.37, None)], 'k_rubber', n=16, caps=(0.0, 0.0))   # spare
    p.cy(0.5, 0.014, (0.5, 2.05, RZ + 0.262), M['CREAM'], seg=14); p.sp((0.14, 0.14, 0.06), (0.5, 2.05, RZ + 0.275), 'k_chrome', seg=8)
    p.pipe([(0.06, 2.05, RZ - 0.04), (0.5, 2.05, RZ + 0.31), (0.94, 2.05, RZ - 0.04)], 0.01, 'k_yellow', n=4)
    for i in range(2):
        x = -0.72 + i * 0.22; p.bx((0.17, 0.36, 0.46), (x, 2.38, RZ + 0.19), 'k_red' if i == 0 else 'k_green', bev=0.02); p.cy(0.05, 0.04, (x, 2.26, RZ + 0.44), 'k_black', seg=6); p.bx((0.03, 0.2, 0.03), (x, 2.42, RZ + 0.44), 'k_black', bev=0)
    p.bx((0.9, 0.5, 0.3), (-0.42, 1.5, RZ + 0.11), 'k_dmetal', bev=0.012)                                                  # flight case
    for sx in (-1, 1): p.bx((0.03, 0.52, 0.32), (-0.42 + sx * 0.44, 1.5, RZ + 0.11), 'k_chrome', bev=0); p.bx((0.06, 0.02, 0.05), (-0.42 + sx * 0.2, 1.245, RZ + 0.18), 'k_chrome', bev=0)
    p.sph((1.5, 0.72, 0.44), (0.1, 0.7, RZ + 0.1), 'k_fab_green', None, seg=10); p.rough(0.02, 6.0, mats=[kmat('k_fab_green')])   # tarped load, roped down
    for y in (0.5, 0.9): p.pipe([(-0.72, y, RZ - 0.05), (-0.5, y, RZ + 0.26), (0.1, y, RZ + 0.33), (0.7, y, RZ + 0.26), (0.92, y, RZ - 0.05)], 0.008, 'k_wood_l', n=4)
    p.cy(0.07, 0.06, (-0.98, YB + 0.2, ROOF + 0.03), 'k_dmetal', seg=8); p.cy(0.03, 0.14, (-0.98, YB + 0.2, ROOF + 0.13), 'k_black', seg=6); p.rod((-0.98, YB + 0.2, ROOF + 0.2), (-0.93, YB + 0.3, 3.62), 0.006, 'k_chrome', n=4)   # whip aerial
    p.sp(0.03, (-0.93, YB + 0.3, 3.62), M['TAIL'], seg=6)
    p.cy(0.1, 0.05, (0.84, YB + 0.5, ROOF + 0.025), 'k_dmetal', seg=8); p.rod((0.84, YB + 0.5, ROOF), (0.84, YB + 0.5, 2.9), 0.014, 'k_dmetal', n=5)   # direction-finding loop
    p.pipe([(0.84 + C(a) * 0.21, YB + 0.5, 3.11 + S_(a) * 0.21) for a in range(0, 361, 30)], 0.012, 'k_brass', n=5); p.bx((0.1, 0.06, 0.07), (0.84, YB + 0.5, 2.9), 'k_dmetal', bev=0.008)
    for x0 in (HW + 0.05,):                                                                                                 # ladder up the right side
        for y in (2.5, 2.86): p.pipe([(x0, y, 0.62), (x0, y, RZ + 0.02), (x0 - 0.22, y, RZ + 0.02)], 0.014, 'k_metal', n=5)
        for i in range(8): p.rod((x0, 2.5, 0.76 + i * 0.25), (x0, 2.86, 0.76 + i * 0.25), 0.011, 'k_metal', n=5)
        for z in (0.9, 2.2): p.rod((x0, 2.5, z), (HW, 2.5, z), 0.01, 'k_metal', n=4); p.rod((x0, 2.86, z), (HW, 2.86, z), 0.01, 'k_metal', n=4)
    for i in range(4): p.bx((0.006, 0.014, 0.6 - i * 0.07), (-(HW + 0.003), 1.6 + i * 0.07, 1.82 - i * 0.02), 'k_metal', rot=(16, 0, 0), bev=0)   # four long gouges down the left side
    # ================= cargo bay =================
    for sx in (-1, 1):
        p.bx((0.03, LEN - 0.14, ROOF - 0.12 - FL), (sx * (IW - 0.015), MID - 0.03, (FL + ROOF - 0.12) / 2), LINER, bev=0)
        p.bx((0.25, 1.1, 0.5), (sx * 0.94, AXR, 0.74), 'k_black', bev=0.01); p.bx((0.25, 1.06, 0.06), (sx * 0.94, AXR, 1.02), 'k_leather', bev=0.02)   # wheel tub, with a seat pad
        p.bx((0.24, 0.36, 0.46), (sx * 0.945, -1.76, 0.72), 'k_black', bev=0)
        for z in (1.45, 2.05): p.bx((0.02, LEN - 0.5, 0.045), (sx * (IW - 0.04), MID, z), 'k_metal', bev=0)                 # lashing rails
        for i in range(5): p.cy(0.035, 0.02, (sx * (IW - 0.05), 0.0 + i * 0.6, 1.45), 'k_dmetal', axis='x', seg=6)
    p.bx((2 * IW - 0.06, LEN - 0.14, 0.02), (0, MID - 0.03, ROOF - 0.085), LINER, bev=0)
    for y, lit in ((1.19, True), (-0.1, False)):
        p.bx((0.6, 0.2, 0.03), (0, y, ROOF - 0.108), 'k_dmetal', bev=0.006); p.bx((0.52, 0.13, 0.02), (0, y, ROOF - 0.126), M['CEIL'] if lit else 'k_white', bev=0.006)
    p.cy(0.5, 0.004, (0.3, 2.2, FL + 0.003), M['STN'], seg=10); p.cy(0.24, 0.004, (-0.1, 1.9, FL + 0.003), M['STN'], seg=8)
    BY = YB + 0.064                                                                                                         # things on the bulkhead
    p.bx((0.56, 0.16, 0.36), (-0.62, BY + 0.08, 1.13), 'k_dmetal', bev=0.012); p.bx((0.22, 0.006, 0.13), (-0.74, BY + 0.163, 1.19), 'k_screen', bev=0)   # the radio
    for i in range(5): p.bx((0.2, 0.006, 0.012), (-0.47, BY + 0.163, 1.14 + i * 0.03), 'k_black', bev=0)
    for i in range(3): p.cy(0.04, 0.03, (-0.82 + i * 0.08, BY + 0.17, 1.03), 'k_chrome', axis='y', seg=8)
    p.bx((0.02, 0.006, 0.02), (-0.5, BY + 0.163, 1.03), 'k_emit_r', bev=0); p.bx((0.3, 0.004, 0.035), (-0.62, BY + 0.162, 1.285), 'k_paper', bev=0)
    p.bx((0.06, 0.05, 0.2), (-0.3, BY + 0.03, 1.16), 'k_black', bev=0.015)                                                  # handset on its cord
    p.pipe([(-0.3 + 0.012 * C(i * 70), BY + 0.04 + 0.012 * S_(i * 70), 1.06 - i * 0.012) for i in range(18)] + [(-0.4, BY + 0.1, 0.96)], 0.004, 'k_black', n=4)
    p.bx((0.32, 0.11, 0.3), (0.7, BY + 0.055, 1.2), 'k_white', bev=0.012); p.bx((0.16, 0.004, 0.05), (0.7, BY + 0.112, 1.2), 'k_red', bev=0); p.bx((0.05, 0.004, 0.16), (0.7, BY + 0.112, 1.2), 'k_red', bev=0)   # first aid
    p.cy(0.12, 0.4, (0.36, BY + 0.08, 0.76), 'k_red', seg=10); p.cy(0.05, 0.08, (0.36, BY + 0.08, 1.0), 'k_dmetal', seg=6); p.pipe([(0.36, BY + 0.08, 1.02), (0.44, BY + 0.1, 1.0), (0.45, BY + 0.1, 0.8)], 0.01, 'k_black', n=4)
    p.bx((0.24, 0.012, 0.32), (0.0, BY + 0.008, 1.14), 'k_wood_l', bev=0); p.bx((0.21, 0.004, 0.27), (0.0, BY + 0.016, 1.13), 'k_paper', bev=0); p.bx((0.1, 0.02, 0.03), (0.0, BY + 0.02, 1.28), 'k_chrome', bev=0)   # the crew count
    for i in range(4): p.bx((0.006, 0.002, 0.05), (-0.06 + i * 0.022, BY + 0.019, 1.17), 'k_black', bev=0)
    p.bx((0.1, 0.002, 0.006), (-0.03, BY + 0.019, 1.17), 'k_black', rot=(0, 28, 0), bev=0); p.bx((0.006, 0.002, 0.05), (0.06, BY + 0.019, 1.17), 'k_red', bev=0)
    for z in (1.1, 1.52, 1.94):                                                                                             # shelves on the right wall
        p.bx((0.2, 0.86, 0.02), (IW - 0.13, -0.08, z), 'k_metal', bev=0); p.bx((0.012, 0.86, 0.05), (IW - 0.226, -0.08, z + 0.03), 'k_metal', bev=0)
    for y in (-0.5, 0.34): p.bx((0.2, 0.02, 0.9), (IW - 0.13, y, 1.5), 'k_metal', bev=0)
    p.bx((0.16, 0.3, 0.2), (IW - 0.13, -0.3, 1.21), kmat('kx_card', (0.45, 0.36, 0.24), rough=0.9), bev=0.006); p.bx((0.16, 0.24, 0.16), (IW - 0.13, 0.12, 1.2), 'k_dmetal', bev=0.01)
    p.bx((0.14, 0.44, 0.06), (IW - 0.13, -0.1, 1.56), 'k_black', bev=0.008)                                                 # torches on charge
    for i in range(4): p.cy(0.05, 0.2, (IW - 0.13, -0.26 + i * 0.105, 1.69), 'k_dmetal', seg=8); p.bx((0.01, 0.014, 0.014), (IW - 0.205, -0.26 + i * 0.105, 1.56), 'k_emit_g' if i != 2 else 'k_emit_r', bev=0)
    p.sp((0.18, 0.22, 0.14), (IW - 0.13, 0.14, 2.02), 'k_yellow', seg=8); p.bx((0.16, 0.2, 0.12), (IW - 0.13, -0.3, 2.01), 'k_fab_red', bev=0.02)
    for i in range(3): p.pipe([(-(IW - 0.07), 0.3 + C(a) * (0.16 + i * 0.012), 1.05 + S_(a) * (0.16 + i * 0.012)) for a in range(0, 361, 36)], 0.012, 'k_yellow', n=4)   # coiled line on a hook
    p.rod((-(IW - 0.03), 0.3, 1.22), (-(IW - 0.11), 0.3, 1.24), 0.012, 'k_dmetal', n=4)
    for z in (1.86, 1.98): p.rod((-(IW - 0.1), -0.4, z), (-(IW - 0.1), 1.5, z), 0.014, 'k_metal', n=5)                      # stretcher, strapped up
    p.cy(0.11, 1.6, (-(IW - 0.11), 0.55, 1.92), 'k_fab_grey', axis='y', seg=8)
    for y in (0.0, 1.1): p.bx((0.14, 0.03, 0.2), (-(IW - 0.1), y, 1.92), 'k_leather', bev=0)
    # ================= cab =================
    p.bx((2.14, 0.34, 0.28), (0, YC + 0.17, 1.21), 'k_black', bev=0.04); p.bx((0.5, 0.1, 0.16), (0.5, YC + 0.36, 1.3), 'k_black', bev=0.03)   # dash and binnacle
    for i in range(2): p.cy(0.11, 0.01, (0.4 + i * 0.2, YC + 0.412, 1.31), 'k_white', axis='y', seg=10); p.bx((0.006, 0.004, 0.04), (0.4 + i * 0.2, YC + 0.418, 1.325), 'k_red', rot=(0, 30 - i * 70, 0), bev=0)
    p.bx((0.02, 0.004, 0.012), (0.5, YC + 0.412, 1.25), 'k_emit_g', bev=0)
    p.rod((0.5, YC + 0.3, 1.2), (0.5, YC + 0.56, 1.36), 0.022, 'k_black', n=6)
    wc = (0.5, YC + 0.57, 1.37); ring = [(wc[0] + 0.19 * C(a), wc[1] - 0.19 * S_(a) * 0.52, wc[2] + 0.19 * S_(a) * 0.85) for a in range(0, 361, 30)]
    p.pipe(ring, 0.014, 'k_black', n=5)
    for a in (90, 210, 330): p.rod(wc, (wc[0] + 0.19 * C(a), wc[1] - 0.19 * S_(a) * 0.52, wc[2] + 0.19 * S_(a) * 0.85), 0.009, 'k_dmetal', n=4)
    p.rod((0.34, YC + 0.4, 1.28), (0.2, YC + 0.5, 1.4), 0.008, 'k_chrome', n=4); p.sp(0.035, (0.2, YC + 0.5, 1.4), 'k_black', seg=6)
    p.bx((0.3, 0.2, 0.08), (-0.1, YC + 0.3, 1.03), 'k_dmetal', bev=0.01); p.bx((0.1, 0.004, 0.03), (-0.16, YC + 0.402, 1.04), 'k_screen', bev=0)   # CB set and its mic
    p.bx((0.05, 0.04, 0.08), (0.12, YC + 0.42, 1.12), 'k_black', bev=0.012); p.pipe([(0.12 + 0.01 * C(i * 80), YC + 0.42 + 0.01 * S_(i * 80), 1.08 - i * 0.008) for i in range(12)] + [(0.02, YC + 0.4, 1.02)], 0.003, 'k_black', n=3)
    p.lathe([(0.04, 0), (0.04, 0.2), (0.03, 0.22), (0.045, 0.23), (0.045, 0.27)], (-0.6, YC + 0.16, 1.35), 'k_green', seg=8)   # flask on the dash
    p.bx((0.22, 0.3, 0.012), (-0.25, YC + 0.17, 1.357), 'k_wood_l', rot=(0, 0, 20), bev=0); p.bx((0.19, 0.26, 0.004), (-0.25, YC + 0.17, 1.365), 'k_paper', rot=(0, 0, 20), bev=0)
    for sx in (-1, 1):
        p.bx((0.44, 0.44, 0.24), (sx * 0.5, -1.05, 0.61), 'k_black', bev=0); p.bx((0.52, 0.5, 0.15), (sx * 0.5, -1.06, 0.8), 'k_leather', bev=0.04)
        p.bx((0.52, 0.13, 0.62), (sx * 0.5, -0.79, 1.17), 'k_leather', rot=(-9, 0, 0), bev=0.04); p.bx((0.26, 0.1, 0.18), (sx * 0.5, -0.73, 1.58), 'k_leather', rot=(-9, 0, 0), bev=0.03)
        p.bx((0.4, 0.02, 0.14), (sx * 0.5, YA + 0.1, 1.99), 'k_black', rot=(-55, 0, 0), bev=0)                              # sun visor
    p.bx((0.24, 0.02, 0.07), (0, YA + 0.06, 1.98), 'k_dmetal', bev=0.006); p.rod((0.02, YA + 0.06, 1.95), (0.02, YA + 0.07, 1.82), 0.002, 'k_black', n=3)   # mirror, and the tree that hangs from it
    p.prism([(-0.02, 1.72), (0.06, 1.72), (0.02, 1.83)], YA + 0.066, YA + 0.074, 'k_green')
    p.bx((0.1, 0.1, 0.16), (0.0, -1.1, 0.6), 'k_black', bev=0); p.rod((0.0, -1.1, 0.66), (0.0, -1.2, 0.98), 0.012, 'k_chrome', n=5); p.sp(0.05, (0.0, -1.2, 0.98), 'k_black', seg=6)   # handbrake

def door(p, s):
    """one rear door leaf, closed, hinge at the origin; s = +1: the leaf runs toward +x (left door), -1: toward -x"""
    M = mats(); PAINT = M['PAINT']; W = 0.985; X = lambda u: s * u
    p.bx((W - 0.008, 0.05, 0.93), (X(W / 2 + 0.004), 0.025, FL + 0.006 + 0.465), PAINT, bev=0.004); p.bx((W - 0.008, 0.05, 0.2), (X(W / 2 + 0.004), 0.025, 2.258), PAINT, bev=0.004)
    for u in (0.11, W - 0.1): p.bx((0.2, 0.05, 0.73), (X(u), 0.025, 1.795), PAINT, bev=0)
    p.bx((W - 0.4, 0.012, 0.73), (X(W / 2 + 0.005), 0.025, 1.795), M['GLASS'], bev=0)
    for i in range(4): p.rod((X(0.3 + i * 0.13), 0.03, 1.44), (X(0.3 + i * 0.13), 0.03, 2.15), 0.007, 'k_dmetal', n=4)
    p.bx((W - 0.36, 0.06, 0.03), (X(W / 2 + 0.005), 0.025, 1.435), 'k_black', bev=0); p.bx((W - 0.36, 0.06, 0.03), (X(W / 2 + 0.005), 0.025, 2.155), 'k_black', bev=0)
    # outside
    p.bx((W - 0.2, 0.008, 0.46), (X(W / 2), 0.052, 1.08), M['CREAM'], bev=0); p.bx((W - 0.26, 0.008, 0.4), (X(W / 2), 0.054, 1.08), PAINT, bev=0)   # pressed panel
    p.bx((W - 0.02, 0.008, 0.16), (X(W / 2), 0.052, 0.6), 'k_yellow', bev=0)
    for i in range(6): p.bx((0.07, 0.01, 0.2), (X(0.1 + i * 0.165), 0.053, 0.6), 'k_black', rot=(0, s * 38, 0), bev=0)      # hazard chevrons
    p.bx((W - 0.02, 0.008, 0.04), (X(W / 2), 0.052, 0.72), M['TAPE'], bev=0)
    for z in (0.75, 1.45, 2.15): p.cy(0.035, 0.14, (X(0.0), 0.05, z), 'k_dmetal', seg=8); p.bx((0.1, 0.012, 0.08), (X(0.06), 0.056, z), 'k_dmetal', bev=0)
    p.rod((X(W - 0.07), 0.075, 0.56), (X(W - 0.07), 0.075, 2.3), 0.013, 'k_chrome', n=6)                                    # lock bar
    for z in (0.62, 1.3, 2.24): p.bx((0.06, 0.03, 0.04), (X(W - 0.07), 0.06, z), 'k_dmetal', bev=0)
    p.bx((0.05, 0.035, 0.2), (X(W - 0.15), 0.068, 1.3), 'k_chrome', bev=0.008); p.bx((0.09, 0.02, 0.1), (X(W - 0.15), 0.058, 1.3), 'k_dmetal', bev=0)
    if s < 0: p.bx((0.04, 0.012, 1.84), (X(W + 0.005), 0.056, 1.43), 'k_black', bev=0)                                      # the right leaf laps over the left
    # inside
    p.bx((W - 0.06, 0.008, 0.86), (X(W / 2), -0.004, 0.97), M['LINER'], bev=0)
    p.pipe([(X(W - 0.2), -0.008, 1.22), (X(W - 0.2), -0.07, 1.18), (X(W - 0.2), -0.07, 0.98), (X(W - 0.2), -0.008, 0.94)], 0.012, 'k_fab_red', n=5)   # pull strap
    if s > 0:
        p.bx((0.21, 0.004, 0.297), (X(0.4), -0.01, 1.05), 'k_paper', rot=(0, 4, 0), bev=0)
        for i in range(4): p.bx((0.15 - i * 0.02, 0.002, 0.012), (X(0.4), -0.013, 1.14 - i * 0.04), 'k_black', rot=(0, 4, 0), bev=0)

def nv_door_l(p): door(p, 1)
def nv_door_r(p): door(p, -1)

PIECES = [('nv_van', nv_van), ('nv_door_l', nv_door_l), ('nv_door_r', nv_door_r)]
