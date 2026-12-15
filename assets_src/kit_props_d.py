# DEAD AIR level kit, module D: the everyday props that are in every site, rebuilt (the game used the plain 2025 versions from props.glb).
# Named np_<old name>: the game looks for np_<name> in the kit first and falls back to props.glb. Same origins and outer sizes as the old ones,
# so collision, door hinges and hiding spots are untouched. np_door: hinge edge at x=0, leaf runs to x=0.95. np_doorframe: opening x 0..0.96.
import math
from kit_lib import *
FOOT = {'np_chair': (0.5, 0.5, 0.95), 'np_cabinet': (0.9, 0.7, 1.2), 'np_locker': (0.62, 0.56, 1.9), 'np_crate': (1.08, 1.08, 0.92), 'np_bed': (1.0, 2.02, 0.85), 'np_cot': (0.8, 1.94, 0.5)}

def np_door(p):
    PA = kmat('kx_doorpaint', (0.40, 0.42, 0.36), rough=0.6); PD = kmat('kx_doorpanel', (0.31, 0.33, 0.28), rough=0.65); W, T = 0.95, 0.045
    p.bx((W, T, 2.08), (W / 2, 0, 1.05), PD, bev=0.004)                                                   # the leaf: what shows is its sunk panels
    p.bx((0.2, T + 0.004, 0.58), (0.69, 0, 1.55), 'k_glass', bev=0)                                       # wired-glass vision panel, right through
    for i in range(3): p.bx((0.003, 0.004, 0.58), (0.64 + i * 0.05, 0, 1.55), 'k_dmetal', bev=0)
    for i in range(7): p.bx((0.2, 0.004, 0.003), (0.69, 0, 1.30 + i * 0.083), 'k_dmetal', bev=0)
    for s in (-1, 1):                                                                                     # both faces alike
        y = s * (T / 2 + 0.005)
        for x0, w in ((0.0, 0.11), (W - 0.11, 0.11)): p.bx((w, 0.012, 2.08), (x0 + w / 2, y, 1.05), PA, bev=0.003)            # stiles
        for z0, hh in ((0.01, 0.24), (0.98, 0.14), (1.94, 0.15)): p.bx((W - 0.2, 0.012, hh), (W / 2, y, z0 + hh / 2), PA, bev=0.003)   # bottom, lock and top rails
        p.bx((0.14, 0.012, 0.84), (0.4, y, 1.53), PA, bev=0.003)                                          # muntin beside the glass
        for x0, w in ((0.565, 0.025), (0.79, 0.025)): p.bx((w, 0.016, 0.64), (x0 + w / 2, y, 1.55), PA, bev=0.002)            # glazing beads
        for z0 in (1.235, 1.84): p.bx((0.25, 0.016, 0.025), (0.69, y, z0 + 0.0125), PA, bev=0.002)
        p.bx((W - 0.06, 0.004, 0.2), (W / 2, y + s * 0.007, 0.13), 'k_metal', bev=0)                      # kick plate
        for i in range(5): p.cy(0.012, 0.004, (0.08 + i * 0.1975, y + s * 0.01, 0.21), 'k_dmetal', axis='y', seg=6)
        p.cy(0.058, 0.014, (0.87, y + s * 0.006, 1.03), 'k_brass', axis='y', seg=12)                      # rose, lever, keyhole
        p.pipe([(0.87, y + s * 0.01, 1.03), (0.87, y + s * 0.05, 1.03), (0.75, y + s * 0.05, 1.025)], 0.009, 'k_brass', n=8)
        p.bx((0.03, 0.006, 0.07), (0.87, y + s * 0.004, 0.93), 'k_brass', bev=0.002); p.cy(0.008, 0.008, (0.87, y + s * 0.006, 0.94), 'k_black', axis='y', seg=6)
    for z in (0.25, 1.05, 1.85):                                                                          # hinges
        p.cy(0.022, 0.1, (0.0, T / 2 + 0.008, z), 'k_dmetal', seg=8); p.bx((0.05, 0.004, 0.1), (0.027, T / 2 + 0.013, z), 'k_dmetal', bev=0)
    y = -(T / 2 + 0.012)
    p.bx((0.3, 0.004, 0.012), (0.33, y - 0.004, 1.86), 'k_white', bev=0); p.bx((0.21, 0.002, 0.297), (0.32, y, 1.62), 'k_paper', rot=(0, 3, 0), bev=0)   # room plate, a notice taped up
    p.bx((0.07, 0.003, 0.02), (0.32, y - 0.002, 1.76), kmat('kx_tape', (0.72, 0.68, 0.5), rough=0.6), rot=(0, 3, 0), bev=0)
    for i in range(4): p.bx((0.007, 0.003, 0.5 - i * 0.05), (0.3 + i * 0.035, y + 0.004, 0.7 - i * 0.02), 'k_black', rot=(0, -14, 0), bev=0)             # four gouges, low down

def np_doorframe(p):
    FR = kmat('kx_frame', (0.27, 0.28, 0.24), rough=0.6)
    for x0 in (-0.08, 0.96):
        p.bx((0.08, 0.2, 2.14), (x0 + 0.04, 0, 1.07), FR, bev=0.006)                                      # jambs
        for s in (-1, 1): p.bx((0.07, 0.016, 2.2), (x0 + 0.04, s * 0.092, 1.1), FR, bev=0.005)           # casing each side of the wall
    p.bx((1.12, 0.2, 0.08), (0.48, 0, 2.15), FR, bev=0.006)
    for s in (-1, 1):
        p.bx((1.12, 0.016, 0.1), (0.48, s * 0.092, 2.2), FR, bev=0.005); p.bx((1.12, 0.03, 0.035), (0.48, s * 0.088, 2.27), FR, bev=0.006); p.bx((1.1, 0.012, 0.02), (0.48, s * 0.094, 2.3), FR, bev=0)
    p.bx((0.004, 0.03, 0.14), (0.9595, 0, 1.03), 'k_brass', bev=0); p.bx((0.006, 0.012, 0.05), (0.9585, 0, 1.03), 'k_black', bev=0)                    # strike plate
    for z in (0.25, 1.05, 1.85): p.bx((0.004, 0.05, 0.1), (0.0005, 0.055, z), 'k_dmetal', bev=0)
    p.bx((0.06, 0.004, 0.03), (1.0, -0.102, 1.45), 'k_white', bev=0)                                      # a bell push that no longer does anything
    p.cy(0.014, 0.006, (1.0, -0.106, 1.45), 'k_red', axis='y', seg=8)

def np_chair(p):
    T = 'k_chrome'; r = 0.011; PLY = 'k_wood_l'
    for sx in (-1, 1):
        x = sx * 0.2
        p.pipe([(x * 1.12, -0.225, 0.01), (x, -0.2, 0.44), (x, 0.16, 0.44), (x * 1.02, 0.215, 0.93)], r, T, n=8)   # front leg, seat rail and back post in one bent tube
        p.pipe([(x * 1.12, 0.235, 0.01), (x, 0.16, 0.44)], r, T, n=8)
        for y in (-0.225, 0.235): p.cy(0.03, 0.02, (x * 1.12, y, 0.01), 'k_rubber', seg=8)
    p.rod((-0.21, -0.213, 0.22), (0.21, -0.213, 0.22), 0.008, T, n=6); p.rod((-0.21, 0.2, 0.2), (0.21, 0.2, 0.2), 0.008, T, n=6)
    p.bx((0.42, 0.37, 0.018), (0, -0.01, 0.458), PLY, bev=0.006); p.bx((0.42, 0.07, 0.018), (0, -0.218, 0.447), PLY, rot=(22, 0, 0), bev=0.006)   # moulded ply seat, rolled front edge
    p.bx((0.42, 0.018, 0.2), (0, 0.2, 0.78), PLY, rot=(-7, 0, 0), bev=0.006)
    for sx in (-1, 1):
        for z in (0.73, 0.83): p.cy(0.014, 0.006, (sx * 0.17, 0.185, z), 'k_dmetal', axis='y', seg=6)
    p.bx((0.12, 0.05, 0.003), (0.12, -0.08, 0.469), kmat('kx_tape', (0.72, 0.68, 0.5), rough=0.6), rot=(0, 0, 25), bev=0)                              # split seat, taped
    p.bx((0.004, 0.2, 0.002), (0.1, -0.06, 0.4685), 'k_black', rot=(0, 0, 12), bev=0)

def np_cabinet(p):
    G = kmat('kx_cabgreen', (0.25, 0.31, 0.28), rough=0.5, metal=0.4); GD = kmat('kx_cabgreen_d', (0.19, 0.24, 0.21), rough=0.55, metal=0.4); MAN = kmat('kx_manila', (0.62, 0.5, 0.3), rough=0.9)
    p.bx((0.86, 0.46, 0.06), (0, 0, 0.03), 'k_dmetal', bev=0); p.bx((0.9, 0.5, 1.14), (0, 0, 0.63), G, bev=0.008)
    p.bx((0.904, 0.504, 0.07), (0, 0, 0.1), 'k_rust', bev=0)                                              # rusted along the bottom edge
    for c, cx in enumerate((-0.225, 0.225)):
        for r in range(3):
            z = 0.265 + r * 0.345; out = 0.2 if (c == 1 and r == 1) else (0.035 if (c == 0 and r == 0) else 0.0); y = -0.256 - out
            p.bx((0.42, 0.014, 0.315), (cx, y, z), GD, bev=0.004)
            p.bx((0.14, 0.006, 0.045), (cx, y - 0.009, z + 0.085), 'k_chrome', bev=0); p.bx((0.12, 0.004, 0.03), (cx, y - 0.012, z + 0.085), 'k_paper', bev=0)
            p.pipe([(cx - 0.07, y - 0.007, z - 0.03), (cx - 0.07, y - 0.03, z - 0.03), (cx + 0.07, y - 0.03, z - 0.03), (cx + 0.07, y - 0.007, z - 0.03)], 0.006, 'k_chrome', n=6)
            if out > 0.1:                                                                                 # one drawer left hanging open, files spilling
                p.bx((0.4, out, 0.012), (cx, -0.25 - out / 2, z - 0.14), 'k_dmetal', bev=0)
                for sx in (-1, 1): p.bx((0.012, out, 0.26), (cx + sx * 0.2, -0.25 - out / 2, z - 0.02), 'k_dmetal', bev=0)
                for i in range(5): p.bx((0.36, 0.012, 0.2 + 0.03 * (i % 2)), (cx + 0.012 * (i % 3 - 1), -0.275 - i * 0.032, z - 0.02), MAN if i % 2 else 'k_paper', rot=(10 - 5 * i, 0, 0), bev=0)
    p.cy(0.03, 0.01, (0.4, -0.256, 1.12), 'k_chrome', axis='y', seg=8)
    p.bx((0.3, 0.24, 0.1), (-0.22, 0.02, 1.25), MAN, rot=(0, 0, 8), bev=0.006); p.bx((0.31, 0.25, 0.012), (-0.22, 0.02, 1.306), MAN, rot=(0, 0, 11), bev=0)                # box file, lid askew
    p.lathe([(0.035, 0), (0.04, 0.09), (0.035, 0.095)], (0.2, 0.05, 1.2), 'k_white', seg=10)
    for i, (x, y, a) in enumerate([(0.1, -0.12, 15), (0.16, -0.16, -25), (0.05, -0.2, 50)]): p.bx((0.21, 0.297, 0.002), (x, y, 1.202 + i * 0.002), 'k_paper', rot=(0, 0, a), bev=0)

def np_locker(p):
    B = kmat('kx_lockblue', (0.20, 0.30, 0.34), rough=0.5, metal=0.35); D = kmat('kx_lockblue_d', (0.16, 0.25, 0.29), rough=0.5, metal=0.35); A = -5.0
    yd = lambda x: -0.258 - (x + 0.28) * math.sin(math.radians(-A))                                      # the door hangs a few degrees open on its left hinge
    for sx in (-1, 1):
        for sy in (-1, 1): p.bx((0.04, 0.04, 0.1), (sx * 0.27, sy * 0.22, 0.05), 'k_dmetal', bev=0)
    p.bx((0.6, 0.5, 1.78), (0, 0, 0.99), B, bev=0.006); p.bx((0.54, 0.002, 1.7), (0, -0.2515, 0.99), 'k_black', bev=0); p.bx((0.604, 0.504, 0.07), (0, 0, 0.14), 'k_rust', bev=0)
    p.bx((0.56, 0.014, 1.72), (0, yd(0), 0.99), D, rot=(0, 0, A), bev=0.004)
    for z0 in (0.3, 1.5):
        for i in range(5): p.bx((0.36, 0.01, 0.014), (0, yd(0) - 0.011, z0 + i * 0.035), B, rot=(35, 0, A), bev=0)     # louvres
    p.bx((0.05, 0.02, 0.14), (0.2, yd(0.2) - 0.014, 1.02), 'k_chrome', rot=(0, 0, A), bev=0.004)
    p.bx((0.04, 0.018, 0.045), (0.2, yd(0.2) - 0.034, 0.915), 'k_brass', bev=0.004)                      # padlock through the hasp
    p.pipe([(0.188, yd(0.2) - 0.034, 0.935), (0.188, yd(0.2) - 0.034, 0.965), (0.212, yd(0.2) - 0.034, 0.965), (0.212, yd(0.2) - 0.034, 0.935)], 0.004, 'k_chrome', n=5)
    p.bx((0.07, 0.004, 0.035), (0, yd(0) - 0.009, 1.72), 'k_white', rot=(0, 0, A), bev=0); p.bx((0.1, 0.003, 0.06), (-0.12, yd(-0.12) - 0.009, 1.35), 'k_yellow', rot=(0, 6, A), bev=0)
    for z in (0.3, 0.99, 1.68): p.cy(0.018, 0.08, (-0.288, -0.262, z), 'k_dmetal', seg=8)
    for i in range(3): p.bx((0.005, 0.003, 0.34 - i * 0.06), (0.02 + i * 0.03, yd(0.02 + i * 0.03) - 0.009, 0.72), 'k_black', rot=(0, -10, A), bev=0)   # scratched from the inside out
    p.bx((0.3, 0.22, 0.11), (-0.1, 0.04, 1.935), kmat('kx_card', (0.45, 0.36, 0.24), rough=0.9), rot=(0, 0, 10), bev=0.005)

def np_crate(p):
    ST = kmat('kx_straw', (0.6, 0.5, 0.24), rough=1.0)
    p.bx((0.98, 0.98, 0.82), (0, 0, 0.44), 'k_wood_d', bev=0)
    for i in range(6):                                                                                    # six boards a side, gaps between them
        z = 0.1 + i * 0.14; m = 'k_wood_l' if i % 2 else 'k_wood'
        for s in (-1, 1):
            if not (s == -1 and i == 3): p.bx((1.0, 0.022, 0.132), (0, s * 0.5, z), m, bev=0)
            p.bx((0.022, 1.0, 0.132), (s * 0.5, 0, z), m, bev=0)
    p.bx((0.36, 0.022, 0.132), (-0.32, -0.5, 0.52), 'k_wood', rot=(0, 4, 0), bev=0.003); p.bx((0.27, 0.022, 0.132), (0.365, -0.505, 0.515), 'k_wood_l', rot=(0, -6, 8), bev=0.003)   # one board staved in
    p.sp((0.32, 0.1, 0.11), (0.03, -0.47, 0.5), ST, seg=8)
    for i in range(5): p.rod((-0.08 + i * 0.05, -0.5, 0.5), (-0.14 + i * 0.07, -0.58, 0.42 + 0.02 * (i % 2)), 0.004, ST, n=4)
    for sx in (-1, 1):
        for sy in (-1, 1): p.bx((0.07, 0.07, 0.9), (sx * 0.5, sy * 0.5, 0.45), 'k_wood', bev=0.004)      # corner posts
    for s in (-1, 1):
        for z in (0.05, 0.83):
            p.bx((1.0, 0.03, 0.07), (0, s * 0.522, z), 'k_wood', bev=0); p.bx((0.03, 1.0, 0.07), (s * 0.522, 0, z), 'k_wood', bev=0)
        p.bx((0.03, 1.2, 0.07), (s * 0.522, 0, 0.44), 'k_wood_l', rot=(s * 38, 0, 0), bev=0.003)          # diagonal braces on the sides
        for x in (-0.25, 0.25): p.bx((0.035, 0.004, 0.9), (x, s * 0.54, 0.45), 'k_dmetal', bev=0)        # steel banding
    for i in range(6): p.bx((0.17, 1.06, 0.025), (-0.44 + i * 0.176 + 0.02, 0.012, 0.9), 'k_wood_l' if i % 2 else 'k_wood', rot=(0, 0, 2), bev=0)   # lid, prised and shifted
    for x in (-0.25, 0.25): p.bx((0.035, 1.07, 0.004), (x, 0, 0.9155), 'k_dmetal', bev=0)
    p.bx((0.3, 0.004, 0.17), (-0.2, -0.5385, 0.26), 'k_paper', bev=0); p.bx((0.2, 0.002, 0.02), (-0.22, -0.541, 0.3), 'k_black', bev=0); p.bx((0.14, 0.002, 0.02), (-0.25, -0.541, 0.26), 'k_black', bev=0)
    p.bx((0.05, 0.002, 0.05), (-0.09, -0.541, 0.215), 'k_red', rot=(0, 45, 0), bev=0)

def np_bed(p):
    E = kmat('kx_enamel', (0.55, 0.56, 0.5), rough=0.45, metal=0.2); M = kmat('kx_mattress', (0.52, 0.5, 0.41), rough=0.95); STN = kmat('kx_stain2', (0.22, 0.15, 0.09), rough=1.0)
    for y, hh in ((0.98, 0.84), (-0.98, 0.62)):                                                           # tubular head and foot ends
        p.pipe([(-0.47, y, 0.02), (-0.47, y, hh - 0.06), (-0.41, y, hh), (0.41, y, hh), (0.47, y, hh - 0.06), (0.47, y, 0.02)], 0.016, E, n=8)
        p.rod((-0.47, y, 0.32), (0.47, y, 0.32), 0.012, E, n=6)
        for i in range(5): p.rod((-0.32 + i * 0.16, y, 0.32), (-0.32 + i * 0.16, y, hh), 0.008, E, n=6)
        for sx in (-1, 1): p.cy(0.05, 0.03, (sx * 0.47, y, 0.015), 'k_rubber', seg=8)
    for sx in (-1, 1): p.bx((0.03, 1.96, 0.04), (sx * 0.46, 0, 0.33), 'k_dmetal', bev=0)
    p.bx((0.9, 1.94, 0.012), (0, 0, 0.34), 'k_metal', bev=0)
    for i in range(6): p.bx((0.9, 0.01, 0.014), (0, -0.8 + i * 0.32, 0.333), 'k_dmetal', bev=0)
    p.bx((0.88, 0.66, 0.13), (0, 0.62, 0.415), M, bev=0.03); p.bx((0.88, 0.66, 0.115), (0, 0, 0.4), M, bev=0.03); p.bx((0.88, 0.64, 0.13), (0, -0.63, 0.415), M, bev=0.03)   # mattress, sunk in the middle
    p.cy(0.34, 0.003, (0.08, -0.05, 0.459), STN, seg=10); p.cy(0.16, 0.003, (-0.2, 0.2, 0.459), STN, seg=8)
    p.sp((0.5, 0.3, 0.12), (0.05, 0.72, 0.53), 'k_white', seg=10)
    BL = 'k_fab_grey'                                                                                     # blanket thrown back toward the foot, one end hanging to the floor
    p.bx((0.9, 0.5, 0.03), (0, -0.6, 0.5), BL, rot=(4, 0, 3), bev=0.012); p.bx((0.9, 0.22, 0.06), (0.02, -0.3, 0.515), BL, rot=(-10, 0, 6), bev=0.02); p.bx((0.03, 0.6, 0.42), (0.475, -0.55, 0.3), BL, rot=(0, 6, 3), bev=0.012)
    p.bx((0.94, 0.05, 0.006), (0, 0.18, 0.468), 'k_leather', bev=0); p.bx((0.06, 0.06, 0.012), (0.12, 0.18, 0.474), 'k_chrome', bev=0.002)                       # restraint strap, buckled
    for sx in (-1, 1): p.bx((0.006, 0.05, 0.2), (sx * 0.468, 0.18, 0.37), 'k_leather', bev=0)
    p.bx((0.2, 0.012, 0.28), (0.2, -1.0, 0.46), 'k_wood_l', rot=(8, 0, 0), bev=0.003); p.bx((0.17, 0.004, 0.23), (0.2, -1.008, 0.45), 'k_paper', rot=(8, 0, 0), bev=0)   # chart on the foot rail

def np_cot(p):
    AL = 'k_metal'; CV = kmat('kx_cotcanvas', (0.27, 0.3, 0.2), rough=0.95); STN = kmat('kx_stain2', (0.22, 0.15, 0.09), rough=1.0)
    for sx in (-1, 1): p.rod((sx * 0.36, -0.95, 0.4), (sx * 0.36, 0.95, 0.4), 0.014, AL, n=8)
    for y in (-0.95, 0.95): p.rod((-0.36, y, 0.4), (0.36, y, 0.4), 0.012, AL, n=6)
    for y in (-0.7, 0.0, 0.7):                                                                            # three scissor legs
        p.rod((-0.36, y, 0.4), (0.3, y, 0.012), 0.011, AL, n=6); p.rod((0.36, y + 0.024, 0.4), (-0.3, y + 0.024, 0.012), 0.011, AL, n=6)
        p.rod((-0.32, y + 0.012, 0.012), (0.32, y + 0.012, 0.012), 0.009, AL, n=6); p.cy(0.02, 0.03, (0, y + 0.012, 0.2), 'k_dmetal', axis='y', seg=6)
    p.bx((0.245, 1.86, 0.008), (-0.24, 0, 0.385), CV, rot=(0, 7, 0), bev=0); p.bx((0.25, 1.86, 0.008), (0, 0, 0.37), CV, bev=0); p.bx((0.245, 1.86, 0.008), (0.24, 0, 0.385), CV, rot=(0, -7, 0), bev=0)   # canvas, sagging
    p.cy(0.26, 0.003, (0.02, 0.12, 0.3755), STN, seg=10)
    p.cy(0.16, 0.6, (0, -0.72, 0.46), 'k_fab_green', axis='x', seg=10)                                    # bedroll strapped at the foot
    for sx in (-1, 1): p.cy(0.166, 0.03, (sx * 0.18, -0.72, 0.46), 'k_leather', axis='x', seg=10)
    p.sp((0.42, 0.26, 0.08), (0, 0.72, 0.42), 'k_fab_grey', seg=8)
    p.lathe([(0.035, 0), (0.04, 0.08), (0.035, 0.085)], (0.22, 0.3, 0.0), AL, seg=8)                      # tin mug under it

PIECES = [('np_door', np_door), ('np_doorframe', np_doorframe), ('np_chair', np_chair), ('np_cabinet', np_cabinet), ('np_locker', np_locker), ('np_crate', np_crate), ('np_bed', np_bed), ('np_cot', np_cot)]
