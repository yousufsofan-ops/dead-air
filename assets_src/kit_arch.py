# DEAD AIR architecture kit: what turns a box corridor into a building. Instanced by the game along walls, ceilings and floors.
# Wall pieces: X runs along the wall, the wall face is y=0, the room is at -Y, z=0 floor, z=3.4 ceiling.
# a_base_/a_mid_/a_top_ are 1 m long and get STRETCHED to the wall length (no detail that would smear). Others are placed unscaled.
# Ceiling modules: one 6x6 m cell, origin at the cell centre ON the ceiling (z=0), everything hangs below. Floor decor: flat, walkable.
import math, random
from kit_lib import *
H = 3.4
def lin(prof, m): return lambda p: p.extrude(prof, -0.5, 0.5, m)

# ---------------------------------------------------------------- stretched runs
def base_cove(p): p.extrude([(0, 0), (-0.07, 0), (-0.035, 0.03), (-0.014, 0.1), (-0.014, 0.17), (0, 0.17)], -0.5, 0.5, 'k_floor'); p.extrude([(0, 0.17), (-0.02, 0.17), (-0.02, 0.19), (0, 0.19)], -0.5, 0.5, 'k_trim')
def base_kick(p): p.extrude([(0, 0), (-0.014, 0), (-0.014, 0.27), (0, 0.27)], -0.5, 0.5, 'k_metal'); p.extrude([(0, 0.27), (-0.026, 0.27), (-0.026, 0.3), (0, 0.3)], -0.5, 0.5, 'k_dmetal')
def mid_dado(p):
    p.extrude([(0, 0.18), (-0.008, 0.18), (-0.008, 0.92), (0, 0.92)], -0.5, 0.5, 'k_wall_d')
    p.extrude([(0, 0.9), (-0.022, 0.91), (-0.04, 0.95), (-0.022, 0.99), (0, 1.0)], -0.5, 0.5, 'k_trim')
def mid_wain(p): p.extrude([(0, 0.1), (-0.007, 0.1), (-0.007, 1.15), (0, 1.15)], -0.5, 0.5, 'k_wall_d'); p.extrude([(0, 1.15), (-0.01, 1.15), (-0.01, 1.19), (0, 1.19)], -0.5, 0.5, 'k_trim')
def mid_stripe(p): p.extrude([(0, 1.18), (-0.006, 1.18), (-0.006, 1.34), (0, 1.34)], -0.5, 0.5, 'k_trim')
def mid_rail(p):
    p.extrude([(0, 0.82), (-0.012, 0.82), (-0.012, 0.98), (0, 0.98)], -0.5, 0.5, 'k_wall_d')
    p.sweep([((-0.5, -0.075, 0.9), 0.024, 0.024, None), ((0.5, -0.075, 0.9), 0.024, 0.024, None)], 'k_wood', n=8, caps=(0.0, 0.0))
def mid_tile(p):
    p.extrude([(0, 0.0), (-0.012, 0.0), (-0.012, 1.5), (0, 1.5)], -0.5, 0.5, 'k_white'); p.extrude([(0, 1.5), (-0.02, 1.5), (-0.02, 1.56), (0, 1.56)], -0.5, 0.5, 'k_trim')
    for z in (0.5, 1.0): p.extrude([(-0.012, z - 0.006), (-0.0125, z - 0.006), (-0.0125, z + 0.006), (-0.012, z + 0.006)], -0.5, 0.5, 'k_wall_d')
def top_conduit(p):
    for y, z, r, m in ((-0.03, 3.16, 0.016, 'k_metal'), (-0.03, 3.1, 0.016, 'k_metal'), (-0.1, 2.96, 0.055, 'k_dmetal')):
        p.sweep([((-0.5, y, z), r, r, None), ((0.5, y, z), r, r, None)], m, n=8, caps=(0.0, 0.0))
def top_tray(p):
    p.extrude([(0, 2.96), (-0.26, 2.96), (-0.26, 3.02), (-0.25, 3.02), (-0.25, 2.972), (0, 2.972)], -0.5, 0.5, 'k_metal')
    for y, r, m in ((-0.06, 0.02, 'k_black'), (-0.11, 0.016, 'k_red'), (-0.15, 0.022, 'k_black'), (-0.2, 0.014, 'k_yellow')):
        p.sweep([((-0.5, y, 2.972 + r), r, r, None), ((0.5, y, 2.972 + r), r, r, None)], m, n=6, caps=(0.0, 0.0))
LINEAR = {
 'a_base_board': lin([(0, 0), (-0.03, 0), (-0.03, 0.12), (-0.022, 0.15), (-0.012, 0.16), (-0.012, 0.18), (0, 0.18)], 'k_trim'),
 'a_base_cove': base_cove, 'a_base_kick': base_kick,
 'a_base_plinth': lin([(0, 0), (-0.09, 0), (-0.09, 0.26), (-0.05, 0.32), (0, 0.32)], 'k_stone'),
 'a_base_curb': lin([(0, 0), (-0.13, 0), (-0.11, 0.14), (0, 0.14)], 'k_conc'),
 'a_mid_dado': mid_dado, 'a_mid_wain': mid_wain, 'a_mid_stripe': mid_stripe, 'a_mid_rail': mid_rail, 'a_mid_tile': mid_tile,
 'a_top_cornice': lin([(0, H), (-0.15, H), (-0.15, H - 0.03), (-0.12, H - 0.07), (-0.075, H - 0.1), (-0.045, H - 0.16), (-0.03, H - 0.22), (0, H - 0.22)], 'k_trim'),
 'a_top_cove': lin([(0, H), (-0.12, H), (-0.03, H - 0.1), (0, H - 0.1)], 'k_ceil'),
 'a_top_conduit': top_conduit, 'a_top_tray': top_tray,
 'a_top_girder': lin([(0, H), (-0.17, H), (-0.17, H - 0.03), (-0.022, H - 0.03), (-0.022, H - 0.25), (-0.17, H - 0.25), (-0.17, H - 0.28), (0, H - 0.28)], 'k_dmetal'),
 'a_top_stone': lin([(0, H), (-0.11, H), (-0.11, H - 0.1), (-0.06, H - 0.16), (0, H - 0.16)], 'k_stone'),
 'a_top_wood': lin([(0, H), (-0.13, H), (-0.13, H - 0.17), (0, H - 0.17)], 'k_wood_d'),
}
# ---------------------------------------------------------------- pilasters / posts (unscaled, every few metres)
def pil_classic(p):
    p.bx((0.52, 0.1, 0.3), (0, -0.05, 0.15), 'k_trim', bev=0); p.bx((0.46, 0.085, 0.05), (0, -0.0425, 0.325), 'k_trim', bev=0)
    p.bx((0.4, 0.07, 2.62), (0, -0.035, 1.66), 'k_wall', bev=0)
    for x in (-0.12, 0, 0.12): p.bx((0.035, 0.012, 2.3), (x, -0.07, 1.65), 'k_wall_d', bev=0)
    p.bx((0.46, 0.09, 0.06), (0, -0.045, 3.0), 'k_trim', bev=0); p.bx((0.52, 0.12, 0.1), (0, -0.06, 3.08), 'k_trim', bev=0); p.bx((0.6, 0.16, 0.06), (0, -0.08, 3.16), 'k_trim', bev=0)
    p.bx((0.4, 0.07, 0.21), (0, -0.035, 3.295), 'k_wall', bev=0)
def pil_concrete(p):
    p.extrude([(0, 0), (-0.24, 0), (-0.22, 0.35), (-0.13, 0.5), (-0.13, 2.9), (-0.22, 3.12), (-0.22, H), (0, H)], -0.26, 0.26, 'k_conc')
    for z in (0.9, 1.7, 2.5): p.bx((0.53, 0.01, 0.015), (0, -0.132, z), 'k_wall_d', bev=0)
def pil_ibeam(p):
    p.bx((0.26, 0.02, H), (0, -0.03, H / 2), 'k_dmetal', bev=0); p.bx((0.26, 0.02, H), (0, -0.23, H / 2), 'k_dmetal', bev=0); p.bx((0.018, 0.2, H), (0, -0.13, H / 2), 'k_dmetal', bev=0)
    p.bx((0.4, 0.34, 0.03), (0, -0.14, 0.015), 'k_rust', bev=0)
    for sx in (-1, 1):
        for y in (-0.04, -0.26): p.cy(0.035, 0.03, (sx * 0.16, y, 0.045), 'k_metal', seg=6)
        p.prism([(sx * 0.009, 0.03), (sx * 0.13, 0.03), (sx * 0.009, 0.3)], -0.135, -0.125, 'k_rust')
        p.prism([(sx * 0.009, H), (sx * 0.3, H), (sx * 0.009, H - 0.4)], -0.135, -0.125, 'k_dmetal')
    p.bx((0.262, 0.202, 0.5), (0, -0.13, 0.4), 'k_rust', bev=0)
def pil_stone(p):
    p.lathe([(0.24, 0), (0.24, 0.1), (0.2, 0.16), (0.2, 0.26), (0.165, 0.32), (0.155, 1.5), (0.15, 2.3), (0.17, 2.36), (0.15, 2.42), (0.22, 2.6), (0.26, 2.66)], (0, -0.02, 0), 'k_stone', seg=10)
    p.bx((0.6, 0.34, 0.1), (0, -0.1, 2.71), 'k_stone', bev=0)
    p.sweep([((0, -0.1, 2.76), 0.1, 0.1, None, 4), ((0, -0.2, 3.1), 0.09, 0.09, None, 4), ((0, -0.5, 3.36), 0.08, 0.08, None, 4)], 'k_stone', n=6, caps=(None, 0.0))
def pil_rib(p):
    p.bx((0.025, 0.24, H), (0, -0.12, H / 2), 'k_wall_d', bev=0); p.bx((0.15, 0.02, H), (0, -0.24, H / 2), 'k_wall_d', bev=0)
    p.prism([(-0.0125, 0), (-0.0125, 0.45), (0.0125, 0.45), (0.0125, 0)], -0.5, -0.24, 'k_wall_d'); p.prism([(-0.0125, H), (-0.0125, H - 0.5), (0.0125, H - 0.5), (0.0125, H)], -0.6, -0.24, 'k_wall_d')
    for z in (0.5, 1.1, 1.7, 2.3, 2.9):
        for sx in (-1, 1): p.cy(0.03, 0.012, (sx * 0.045, -0.252, z), 'k_metal', axis='y', seg=6)
def pil_brick(p):
    p.bx((0.62, 0.14, 0.2), (0, -0.07, 0.1), 'k_conc', bev=0); p.bx((0.54, 0.11, 2.7), (0, -0.055, 1.55), 'k_wall_d', bev=0)
    for i in range(5): p.bx((0.54 + i * 0.04, 0.11 + i * 0.025, 0.1), (0, -(0.11 + i * 0.025) / 2, 2.95 + i * 0.1), 'k_wall_d' if i % 2 else 'k_wall', bev=0)
    for i in range(9): p.bx((0.55, 0.004, 0.012), (0, -0.111, 0.35 + i * 0.3), 'k_black', bev=0)
def pil_timber(p):
    p.bx((0.3, 0.26, 0.12), (0, -0.13, 0.06), 'k_stone', bev=0); p.bx((0.2, 0.2, H - 0.12), (0, -0.11, 0.12 + (H - 0.12) / 2), 'k_wood_d', bev=0.01)
    for sx in (-1, 1): p.bx((0.1, 0.1, 0.9), (sx * 0.32, -0.11, 3.0), 'k_wood_d', rot=(0, sx * 45, 0), bev=0)
    p.bx((1.0, 0.16, 0.14), (0, -0.11, H - 0.07), 'k_wood_d', bev=0)
def wheel(p, c, r, m, n=10):
    """handwheel facing -Y"""
    pts = [(c[0] + math.cos(a) * r, c[1], c[2] + math.sin(a) * r) for a in [2 * math.pi * i / n for i in range(n + 1)]]
    p.sweep([(q, 0.012, 0.012, None) for q in pts], m, n=5, caps=(None, None))
    for a in (0, 60, 120): p.rod((c[0] + math.cos(math.radians(a)) * r, c[1], c[2] + math.sin(math.radians(a)) * r), (c[0] - math.cos(math.radians(a)) * r, c[1], c[2] - math.sin(math.radians(a)) * r), 0.008, m, n=4)
def pil_pipes(p):
    for x, y, r, m in ((-0.12, -0.07, 0.05, 'k_dmetal'), (0.0, -0.06, 0.035, 'k_metal'), (0.1, -0.05, 0.022, 'k_rust')): p.sweep([((x, y, 0), r, r, None), ((x, y, H), r, r, None)], m, n=8, caps=(None, None))
    for z in (0.5, 1.8, 3.0): p.bx((0.36, 0.03, 0.05), (-0.01, -0.015, z), 'k_metal', bev=0)
    p.cy(0.14, 0.03, (-0.12, -0.07, 0.9), 'k_dmetal', seg=10); p.cy(0.14, 0.03, (-0.12, -0.07, 2.4), 'k_dmetal', seg=10)
    p.cy(0.04, 0.12, (-0.12, -0.16, 1.3), 'k_metal', axis='y', seg=6); wheel(p, (-0.12, -0.22, 1.3), 0.1, 'k_red')
# ---------------------------------------------------------------- wall fittings
def feat_fusebox(p):
    p.bx((0.5, 0.14, 0.7), (0, -0.07, 1.5), 'k_metal', bev=0.008); p.bx((0.44, 0.01, 0.64), (0, -0.145, 1.5), 'k_dmetal', bev=0); p.bx((0.03, 0.03, 0.12), (0.17, -0.16, 1.5), 'k_black', bev=0)
    p.bx((0.16, 0.004, 0.1), (-0.08, -0.152, 1.68), 'k_yellow', bev=0); p.prism([(-0.1, 1.645), (-0.06, 1.645), (-0.08, 1.71)], -0.156, -0.154, 'k_black')
    p.sp(0.025, (-0.16, -0.15, 1.3), 'k_emit_r', seg=6)
    p.rod((-0.12, -0.04, 1.85), (-0.12, -0.04, H), 0.02, 'k_metal', n=6); p.rod((0.1, -0.04, 1.85), (0.1, -0.04, H), 0.014, 'k_metal', n=6); p.pipe([(0.0, -0.04, 1.15), (0.0, -0.04, 0.6), (0.3, -0.04, 0.6), (0.3, -0.04, 0)], 0.016, 'k_metal', n=6)
def feat_extinguisher(p):
    p.lathe([(0.0, 0.78), (0.07, 0.8), (0.075, 1.2), (0.05, 1.27), (0.022, 1.29), (0.022, 1.33)], (0, -0.09, 0), 'k_red', seg=10)
    p.bx((0.03, 0.09, 0.02), (0, -0.11, 1.345), 'k_dmetal', bev=0); p.bx((0.03, 0.11, 0.015), (0, -0.12, 1.375), 'k_black', bev=0, rot=(12, 0, 0))
    p.pipe([(0.02, -0.09, 1.31), (0.09, -0.09, 1.28), (0.1, -0.09, 1.0), (0.085, -0.1, 0.9)], 0.011, 'k_black', n=5); p.bx((0.16, 0.02, 0.04), (0, -0.01, 1.1), 'k_dmetal', bev=0)
    p.bx((0.24, 0.006, 0.24), (0, -0.003, 1.75), 'k_red', bev=0); p.bx((0.06, 0.004, 0.14), (0, -0.007, 1.75), 'k_white', bev=0)
def feat_board(p):
    rnd = random.Random(4); p.bx((1.24, 0.03, 0.84), (0, -0.015, 1.5), 'k_wood', bev=0); p.bx((1.16, 0.01, 0.76), (0, -0.032, 1.5), kmat('kx_cork', (0.5, 0.36, 0.2), rough=1.0), bev=0)
    for i in range(8):
        x = -0.45 + (i % 4) * 0.3 + rnd.uniform(-0.05, 0.05); z = 1.32 + (i // 4) * 0.36 + rnd.uniform(-0.04, 0.04)
        p.bx((0.19, 0.003, 0.26), (x, -0.039 - i * 0.0005, z), 'k_paper' if i != 5 else 'k_yellow', rot=(0, rnd.uniform(-9, 9), 0), bev=0); p.sp(0.018, (x, -0.044, z + 0.11), 'k_red', seg=5)
    p.bx((0.19, 0.003, 0.26), (0.3, -0.05, 1.1), 'k_paper', rot=(8, 25, 0), bev=0)
def feat_vent(p):
    p.bx((0.66, 0.03, 0.42), (0, -0.015, 2.85), 'k_metal', bev=0); p.bx((0.58, 0.01, 0.34), (0, -0.026, 2.85), 'k_black', bev=0)
    for i in range(6): p.bx((0.58, 0.035, 0.008), (0, -0.035, 2.71 + i * 0.056), 'k_metal', rot=(-35, 0, 0), bev=0)
    p.prism([(-0.22, 2.64), (0.2, 2.64), (0.12, 2.1), (0.02, 1.5), (-0.08, 2.0)], -0.004, -0.002, kmat('kx_stain', (0.05, 0.04, 0.03), rough=1.0, alpha=0.6))
def feat_sconce(p):
    p.bx((0.12, 0.02, 0.2), (0, -0.01, 2.05), 'k_brass', bev=0.004)
    p.pipe([(0, -0.02, 2.02), (0, -0.14, 2.0), (0, -0.16, 2.08)], 0.012, 'k_brass', n=6); p.lathe([(0.03, 2.08), (0.085, 2.12), (0.1, 2.26), (0.06, 2.3)], (0, -0.16, 0), 'k_white', seg=10); p.sp(0.06, (0, -0.16, 2.17), 'k_emit_w', seg=6)
def feat_picture(p):
    r = (0, 5, 0); dark = kmat('kx_canvas', (0.09, 0.08, 0.07), rough=0.9)
    p.bx((0.74, 0.04, 0.94), (0, -0.02, 1.75), 'k_brass', rot=r, bev=0.008); p.bx((0.62, 0.012, 0.82), (0, -0.04, 1.75), dark, rot=r, bev=0)
    p.sp((0.26, 0.012, 0.34), (0.01, -0.047, 1.86), 'k_paper', seg=8); p.sp((0.42, 0.012, 0.36), (-0.01, -0.047, 1.52), 'k_wood_d', seg=8)
    for sx in (-1, 1): p.sp((0.05, 0.012, 0.035), (0.01 + sx * 0.055, -0.052, 1.9), 'k_black', seg=5)
def feat_clock(p):
    p.cy(0.4, 0.05, (0, -0.025, 2.45), 'k_dmetal', axis='y', seg=16); p.cy(0.35, 0.01, (0, -0.052, 2.45), 'k_white', axis='y', seg=16)
    for i in range(12): a = math.radians(i * 30); p.bx((0.012, 0.004, 0.035), (math.sin(a) * 0.15, -0.059, 2.45 + math.cos(a) * 0.15), 'k_black', rot=(0, math.degrees(a), 0), bev=0)
    for ang, ln, wd in ((96, 0.09, 0.016), (72, 0.14, 0.01)):                                      # stopped at 03:12
        a = math.radians(ang); p.bx((wd, 0.004, ln), (math.sin(a) * ln / 2, -0.062, 2.45 + math.cos(a) * ln / 2), 'k_black', rot=(0, ang, 0), bev=0)
def feat_valve(p):
    p.pipe([(-0.8, -0.09, 0), (-0.8, -0.09, 1.1), (0.8, -0.09, 1.1), (0.8, -0.09, H)], 0.05, 'k_dmetal', n=8, closed_ends=False)
    for x in (-0.45, 0.45): p.cy(0.15, 0.03, (x, -0.09, 1.1), 'k_metal', axis='x', seg=10)
    p.bx((0.16, 0.16, 0.16), (0, -0.09, 1.1), 'k_rust', bev=0.02); p.cy(0.035, 0.14, (0, -0.2, 1.1), 'k_metal', axis='y', seg=6); wheel(p, (0, -0.27, 1.1), 0.12, 'k_red')
    p.rod((0.3, -0.09, 1.15), (0.3, -0.09, 1.3), 0.01, 'k_brass', n=5); p.cy(0.11, 0.035, (0.3, -0.1, 1.36), 'k_brass', axis='y', seg=10); p.cy(0.09, 0.005, (0.3, -0.12, 1.36), 'k_white', axis='y', seg=10)
    for x in (-0.8, 0.8): p.bx((0.14, 0.04, 0.05), (x, -0.02, 0.6 if x < 0 else 2.4), 'k_metal', bev=0)
def feat_porthole(p):
    n = 16
    p.sweep([((math.cos(2 * math.pi * i / n) * 0.3, -0.03, 1.65 + math.sin(2 * math.pi * i / n) * 0.3), 0.045, 0.035, None, 3) for i in range(n + 1)], 'k_brass', n=6, caps=(None, None))
    p.cy(0.56, 0.01, (0, -0.012, 1.65), kmat('kx_portglass', (0.02, 0.05, 0.06), rough=0.05), axis='y', seg=16)
    for i in range(8): a = 2 * math.pi * (i + 0.5) / 8; p.cy(0.03, 0.02, (math.cos(a) * 0.3, -0.07, 1.65 + math.sin(a) * 0.3), 'k_dmetal', axis='y', seg=6)
    for a in (40, 220): r = math.radians(a); p.bx((0.05, 0.05, 0.14), (math.cos(r) * 0.37, -0.05, 1.65 + math.sin(r) * 0.37), 'k_brass', rot=(0, 90 - a, 0), bev=0)
def skull(p, c, s=1.0, yaw=0.0):
    ca, sa = math.cos(yaw), math.sin(yaw); R = lambda x, y: (c[0] + (x * ca - y * sa) * s, c[1] + (x * sa + y * ca) * s)
    p.sp((0.17 * s, 0.2 * s, 0.17 * s), (c[0], c[1], c[2] + 0.11 * s), 'k_bone', seg=8); x, y = R(0, -0.06); p.bx((0.11 * s, 0.1 * s, 0.07 * s), (x, y, c[2] + 0.035 * s), 'k_bone', rot=(0, 0, math.degrees(yaw)), bev=0)
    for sx in (-1, 1): x, y = R(sx * 0.04, -0.095); p.sp(0.05 * s, (x, y, c[2] + 0.11 * s), 'k_black', seg=5)
    x, y = R(0, -0.105); p.sp(0.025 * s, (x, y, c[2] + 0.065 * s), 'k_black', seg=4)
def feat_niche(p):
    rnd = random.Random(7)
    for z in (0.95, 1.6, 2.25):
        p.bx((1.5, 0.24, 0.07), (0, -0.12, z), 'k_stone', bev=0)
        for i in range(5): skull(p, (-0.56 + i * 0.28 + rnd.uniform(-0.03, 0.03), -0.13, z + 0.035), rnd.uniform(0.85, 1.05), rnd.uniform(-0.5, 0.5))
    for x in (-0.76, 0.76): p.bx((0.08, 0.26, 2.0), (x, -0.13, 1.5), 'k_stone', bev=0)
def feat_candles(p):
    p.bx((0.5, 0.02, 0.1), (0, -0.01, 1.55), 'k_dmetal', bev=0); p.pipe([(-0.2, -0.02, 1.55), (-0.2, -0.16, 1.5), (0.2, -0.16, 1.5), (0.2, -0.02, 1.55)], 0.012, 'k_dmetal', n=5)
    for x, h in ((-0.18, 0.16), (0, 0.24), (0.18, 0.1)):
        p.cy(0.07, 0.012, (x, -0.16, 1.51), 'k_dmetal', seg=8); p.cy(0.035, h, (x, -0.16, 1.515 + h / 2), 'k_paper', seg=6)
        p.sp((0.02, 0.02, 0.045), (x, -0.16, 1.54 + h), 'k_emit_w', seg=5); p.sp((0.02, 0.02, 0.06), (x + 0.018, -0.16, 1.49 + h * 0.5), 'k_paper', seg=4)
def feat_cables(p):
    rnd = random.Random(3)
    for i in range(4):
        x = -0.3 + i * 0.2; d = rnd.uniform(0.8, 1.9); p.pipe([(x, -0.03, H), (x + rnd.uniform(-0.05, 0.05), -0.05, H - d * 0.5), (x + 0.1, -0.06, H - d), (x + 0.22, -0.05, H - d * 0.75), (x + 0.3, -0.03, H)], rnd.choice((0.012, 0.016, 0.02)), 'k_black' if i % 3 else 'k_red', n=5)
    p.bx((0.9, 0.04, 0.05), (0.05, -0.02, H - 0.06), 'k_metal', bev=0)
def feat_exit(p):
    p.bx((0.44, 0.07, 0.2), (0, -0.035, 2.75), 'k_dmetal', bev=0.006); p.bx((0.38, 0.004, 0.14), (0, -0.072, 2.75), kmat('kx_exit', (0.1, 0.45, 0.2), emit=(0.08, 0.6, 0.25), estr=1.2), bev=0)
    p.bx((0.05, 0.002, 0.09), (-0.11, -0.075, 2.75), 'k_white', bev=0); p.prism([(0.02, 2.71), (0.12, 2.75), (0.02, 2.79)], -0.076, -0.074, 'k_white')
def feat_mirror(p):
    p.bx((0.78, 0.05, 1.18), (0, -0.025, 1.65), 'k_brass', bev=0.012); p.bx((0.64, 0.01, 1.04), (0, -0.052, 1.65), kmat('kx_mirror', (0.1, 0.12, 0.13), rough=0.05, metal=1.0), bev=0)
    for a, b in (((-0.1, 1.9), (0.3, 1.3)), ((-0.1, 1.9), (-0.32, 1.5)), ((-0.1, 1.9), (0.1, 2.17)), ((-0.1, 1.9), (-0.3, 2.1)), ((0.1, 1.6), (0.32, 1.75))):
        p.rod((a[0], -0.058, a[1]), (b[0], -0.058, b[1]), 0.003, 'k_white', n=3)
def feat_hooks(p):
    p.bx((1.2, 0.025, 0.1), (0, -0.0125, 1.65), 'k_wood_d', bev=0)
    for i in range(6): x = -0.5 + i * 0.2; p.pipe([(x, -0.025, 1.66), (x, -0.08, 1.64), (x, -0.09, 1.69)], 0.008, 'k_brass', n=4)
    p.sweep([((-0.3, -0.07, 1.66), 0.05, 0.03, None), ((-0.3, -0.1, 1.5), 0.2, 0.06, None, 3), ((-0.3, -0.1, 1.0), 0.22, 0.06, None, 3), ((-0.3, -0.09, 0.75), 0.24, 0.05, None, 3)], 'k_fab_grey', n=8, caps=('round', 0.0))
    p.lathe([(0.15, 0), (0.15, 0.015), (0.09, 0.02), (0.085, 0.1), (0.0, 0.11)], (0.3, -0.13, 1.67), 'k_black', seg=10)
def feat_radiator(p):
    for i in range(10):
        x = -0.36 + i * 0.08; p.sweep([((x, -0.11, 0.14), 0.03, 0.07, None, 3), ((x, -0.11, 0.2), 0.034, 0.08, None, 3), ((x, -0.11, 0.72), 0.034, 0.08, None, 3), ((x, -0.11, 0.78), 0.03, 0.06, None, 3)], 'k_white', n=6, caps=(0.0, 'round'))
    for x in (-0.36, 0.36): p.bx((0.04, 0.14, 0.14), (x, -0.11, 0.07), 'k_dmetal', bev=0)
    p.pipe([(0.42, -0.11, 0.2), (0.52, -0.11, 0.2), (0.52, -0.11, 0)], 0.016, 'k_brass', n=5); p.cy(0.05, 0.05, (0.52, -0.11, 0.25), 'k_dmetal', seg=6)
    p.bx((0.3, 0.16, 0.02), (-0.2, -0.11, 0.16), 'k_rust', bev=0)
def feat_lifering(p):
    n = 14; org = kmat('kx_orange', (0.8, 0.3, 0.08), rough=0.7)
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        p.sweep([((math.cos(a) * 0.3, -0.07, 1.6 + math.sin(a) * 0.3), 0.06, 0.05, None) for a in (a0, a1)], 'k_white' if i % 4 == 0 else org, n=6, caps=(None, None))
    for a in (45, 135, 225, 315): r = math.radians(a); p.bx((0.03, 0.02, 0.16), (math.cos(r) * 0.3, -0.125, 1.6 + math.sin(r) * 0.3), 'k_dmetal', rot=(0, 90 - a, 0), bev=0)
    p.pipe([(0.2, -0.1, 1.38), (0.25, -0.08, 0.9), (0.1, -0.08, 0.7), (0.2, -0.08, 0.5), (0.3, -0.1, 0.7)], 0.012, 'k_paper', n=5); p.bx((0.1, 0.05, 0.05), (0, -0.025, 1.93), 'k_dmetal', bev=0)
def feat_phone(p):
    p.bx((0.3, 0.12, 0.42), (0, -0.06, 1.45), 'k_dmetal', bev=0.01); p.bx((0.2, 0.01, 0.14), (0, -0.125, 1.38), 'k_metal', bev=0)
    for i in range(9): p.bx((0.03, 0.008, 0.025), (-0.05 + (i % 3) * 0.05, -0.132, 1.34 + (i // 3) * 0.04), 'k_white', bev=0)
    p.bx((0.06, 0.04, 0.05), (-0.11, -0.13, 1.6), 'k_chrome', bev=0)
    p.pipe([(-0.11, -0.13, 1.58), (-0.14, -0.13, 1.2), (-0.1, -0.13, 0.9), (-0.14, -0.13, 0.62)], 0.006, 'k_black', n=4)            # the handset hangs off the hook
    p.sweep([((-0.14, -0.13, 0.62), 0.03, 0.03, None), ((-0.14, -0.13, 0.57), 0.022, 0.02, None), ((-0.14, -0.13, 0.45), 0.022, 0.02, None), ((-0.14, -0.13, 0.4), 0.03, 0.03, None)], 'k_black', n=6, caps=('round', 'round'))
def feat_bars(p):
    p.bx((1.1, 0.04, 0.9), (0, -0.02, 2.3), 'k_conc', bev=0); p.bx((0.94, 0.01, 0.74), (0, -0.042, 2.3), 'k_black', bev=0)
    for i in range(7): x = -0.39 + i * 0.13; p.rod((x, -0.06, 1.93), (x, -0.06, 2.67), 0.014, 'k_dmetal', n=6)
    for z in (2.1, 2.5): p.bx((0.94, 0.02, 0.03), (0, -0.06, z), 'k_dmetal', bev=0)
def feat_shelf(p):
    rnd = random.Random(9)
    for z in (1.2, 1.7):
        p.bx((1.2, 0.26, 0.03), (0, -0.13, z), 'k_wood', bev=0)
        for sx in (-1, 1): p.prism([(sx * 0.5 - 0.012, z - 0.015), (sx * 0.5 + 0.012, z - 0.015), (sx * 0.5 + 0.012, z - 0.2), (sx * 0.5 - 0.012, z - 0.2)], -0.2, 0, 'k_dmetal')
    x = -0.52
    while x < 0.1: w = rnd.uniform(0.03, 0.06); h = rnd.uniform(0.18, 0.26); p.bx((w, 0.17, h), (x + w / 2, -0.12, 1.715 + h / 2), rnd.choice(('k_fab_red', 'k_fab_green', 'k_fab_blue', 'k_leather', 'k_wood_d')), rot=(0, rnd.uniform(-4, 4), 0), bev=0); x += w + 0.004
    for i in range(4): p.lathe([(0.04, 0), (0.05, 0.03), (0.05, 0.13), (0.03, 0.15), (0.032, 0.17)], (-0.4 + i * 0.22, -0.13, 1.215), 'k_glass' if i % 2 else 'k_white', seg=8)
    p.bx((0.2, 0.14, 0.1), (0.38, -0.12, 1.765), 'k_metal', bev=0.006)
# ---------------------------------------------------------------- ceiling modules (6 x 6 m, hang from z=0)
def ceil_beams(p):
    p.bx((6, 0.36, 0.42), (0, -3, -0.21), 'k_conc', bev=0); p.bx((0.36, 6, 0.42), (-3, 0, -0.21), 'k_conc', bev=0)      # main beams on the cell edges: the centre stays clear for the lamp
    for v in (-1.0, 1.0): p.bx((0.2, 6, 0.24), (v, 0, -0.12), 'k_conc', bev=0)
def ceil_wood(p):
    for i in range(8): p.bx((0.1, 6, 0.2), (-2.625 + i * 0.75, 0, -0.1), 'k_wood', bev=0)
    p.bx((6, 0.24, 0.3), (0, -3, -0.35), 'k_wood_d', bev=0.012)
    for sx in (-1, 1): p.bx((0.12, 0.12, 0.8), (sx * 2.6, -3, -0.5), 'k_wood_d', rot=(0, sx * 50, 0), bev=0)
def ceil_pipes(p):
    p.sweep([((-3, -1.2, -0.36), 0.12, 0.12, None), ((3, -1.2, -0.36), 0.12, 0.12, None)], 'k_dmetal', n=10, caps=(None, None))
    for x in (-1.6, 1.4): p.cy(0.32, 0.04, (x, -1.2, -0.36), 'k_metal', axis='x', seg=10)
    for y, r, m in ((-0.8, 0.05, 'k_metal'), (-0.66, 0.05, 'k_rust'), (-0.54, 0.03, 'k_metal')): p.sweep([((-3, y, -0.2), r, r, None), ((3, y, -0.2), r, r, None)], m, n=6, caps=(None, None))
    for x in (-2.2, 0, 2.2):
        p.rod((x, -1.4, 0), (x, -1.4, -0.52), 0.008, 'k_metal', n=4); p.rod((x, -0.45, 0), (x, -0.45, -0.52), 0.008, 'k_metal', n=4); p.bx((0.04, 1.0, 0.03), (x, -0.925, -0.52), 'k_metal', bev=0)
    p.sweep([((1.1, -3, -0.12), 0.03, 0.03, None), ((1.1, 3, -0.12), 0.03, 0.03, None)], 'k_metal', n=6, caps=(None, None))
    p.pipe([(-0.6, -0.66, -0.2), (-0.6, -0.66, -0.45), (-0.6, -0.3, -0.45)], 0.03, 'k_rust', n=6); wheel(p, (-0.6, -0.28, -0.45), 0.08, 'k_red', n=8)
def ceil_duct(p):
    p.bx((6, 0.62, 0.4), (0, 1.0, -0.36), 'k_metal', bev=0)
    for x in (-2.25, -0.75, 0.75, 2.25): p.bx((0.04, 0.68, 0.46), (x, 1.0, -0.36), 'k_dmetal', bev=0)
    for x in (-1.5, 1.5):
        for y in (0.66, 1.34): p.rod((x, y, 0), (x, y, -0.58), 0.008, 'k_dmetal', n=4)
        p.bx((0.05, 0.72, 0.025), (x, 1.0, -0.58), 'k_dmetal', bev=0)
    p.cy(0.3, 0.3, (0.4, 1.0, -0.7), 'k_metal', seg=10); p.lathe([(0.15, -0.85), (0.34, -0.9), (0.34, -0.92)], (0.4, 1.0, 0), 'k_white', seg=10)
    p.bx((0.5, 0.45, 0.3), (-2.0, 0.2, -0.3), 'k_metal', bev=0); p.sweep([((-2.0, 0.42, -0.3), 0.14, 0.14, None), ((-2.0, 0.7, -0.33), 0.14, 0.14, None)], 'k_dmetal', n=8, caps=(None, None))
def ceil_grid(p):
    for i in range(5):
        v = -2.4 + i * 1.2; p.bx((6, 0.035, 0.03), (0, v, -0.015), 'k_white', bev=0); p.bx((0.035, 6, 0.03), (v, 0, -0.016), 'k_white', bev=0)
    for (cx, cy) in ((-1.8, 1.8), (0.6, -1.8), (1.8, 0.6)): p.bx((1.16, 1.16, 0.004), (cx, cy, -0.004), 'k_black', bev=0)        # missing tiles
    p.bx((1.16, 1.16, 0.02), (0.6, -1.5, -0.35), 'k_ceil', rot=(34, 0, 8), bev=0)                                             # one hanging by a corner
    p.pipe([(-1.9, 1.7, 0), (-1.8, 1.9, -0.5), (-1.6, 1.6, -0.9)], 0.012, 'k_black', n=4); p.pipe([(-1.7, 2.0, 0), (-1.75, 1.8, -0.35), (-2.0, 1.9, -0.6)], 0.009, 'k_red', n=4)
    p.bx((1.16, 0.56, 0.05), (-0.6, 0.6, -0.03), 'k_white', bev=0)                                                            # dead light troffer
    for i in range(5): p.bx((0.02, 0.5, 0.03), (-1.04 + i * 0.22, 0.6, -0.065), 'k_metal', bev=0)
def ceil_vault(p):
    def arc(a, b, rise, r):
        pts = []
        for i in range(9):
            t = i / 8; x = lerp(a[0], b[0], t); y = lerp(a[1], b[1], t); z = -1.15 + rise * math.sin(math.pi * t) ** 0.8
            pts.append(((x, y, z), r, r, None, 4))
        p.sweep(pts, 'k_stone', n=6, caps=(None, None), up=(0, 0, 1))
    arc((-3, -3), (3, 3), 1.08, 0.09); arc((-3, 3), (3, -3), 1.08, 0.09)
    for a, b in (((-3, -3), (3, -3)), ((-3, 3), (3, 3)), ((-3, -3), (-3, 3)), ((3, -3), (3, 3))): arc(a, b, 0.8, 0.07)
    p.lathe([(0.0, -0.3), (0.16, -0.24), (0.2, -0.14), (0.14, -0.06), (0.14, 0)], (0, 0, 0), 'k_stone', seg=8)
def ceil_truss(p):
    p.bx((6, 0.16, 0.03), (0, -3, -0.62), 'k_dmetal', bev=0); p.bx((6, 0.02, 0.16), (0, -3, -0.54), 'k_dmetal', bev=0); p.bx((6, 0.16, 0.03), (0, -3, -0.045), 'k_dmetal', bev=0)
    for i in range(8):
        x0 = -3 + i * 0.75; a = (x0, -3, -0.6) if i % 2 == 0 else (x0, -3, -0.06); b = (x0 + 0.75, -3, -0.06) if i % 2 == 0 else (x0 + 0.75, -3, -0.6); p.rod(a, b, 0.022, 'k_rust' if i == 5 else 'k_dmetal', n=4)
    for x in (-2.0, 0, 2.0): p.bx((0.08, 6, 0.14), (x, 0, -0.07), 'k_dmetal', bev=0)
def ceil_ship(p):
    for i in range(6):
        x = -2.5 + i; p.bx((0.02, 6, 0.24), (x, 0, -0.12), 'k_wall_d', bev=0); p.bx((0.12, 6, 0.02), (x, 0, -0.25), 'k_wall_d', bev=0)
    p.bx((6, 0.03, 0.4), (0, -3, -0.2), 'k_wall_d', bev=0); p.bx((6, 0.2, 0.025), (0, -3, -0.41), 'k_wall_d', bev=0)
    for y, r, m in ((1.6, 0.04, 'k_metal'), (1.72, 0.025, 'k_red'), (1.8, 0.025, 'k_black')): p.sweep([((-3, y, -0.32), r, r, None), ((3, y, -0.32), r, r, None)], m, n=6, caps=(None, None))
    p.cy(0.2, 0.12, (-1.5, -1.5, -0.3), 'k_metal', seg=8); p.lathe([(0.1, -0.36), (0.12, -0.5), (0.06, -0.56)], (-1.5, -1.5, 0), 'k_glass', seg=8)                  # caged bulkhead lamp, dead
    for a in range(0, 360, 60): r = math.radians(a); p.rod((-1.5 + math.cos(r) * 0.13, -1.5 + math.sin(r) * 0.13, -0.36), (-1.5 + math.cos(r) * 0.08, -1.5 + math.sin(r) * 0.08, -0.6), 0.006, 'k_dmetal', n=3)
def ceil_coffer(p):
    prof = lambda w: [(-w, 0), (-w, -0.16), (-w + 0.05, -0.2), (-w + 0.05, -0.26), (w - 0.05, -0.26), (w - 0.05, -0.2), (w, -0.16), (w, 0)]
    for y in (-3, 0):
        a = [p.bm.verts.new((-3, y + q[0], q[1])) for q in prof(0.16)]; b = [p.bm.verts.new((3, y + q[0], q[1])) for q in prof(0.16)]
        p._fin([p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(len(a) - 1)], 'k_trim', False)
    for x in (-3, 0):
        a = [p.bm.verts.new((x + q[0], -3, q[1])) for q in prof(0.16)]; b = [p.bm.verts.new((x + q[0], 3, q[1])) for q in prof(0.16)]
        p._fin([p.bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for i in range(len(a) - 1)], 'k_trim', False)
    p.lathe([(0.0, -0.09), (0.12, -0.07), (0.2, -0.03), (0.34, -0.035), (0.4, -0.01), (0.46, 0)], (-1.5, -1.5, 0), 'k_trim', seg=12)
    p.rod((-1.5, -1.5, -0.08), (-1.5, -1.5, -0.7), 0.012, 'k_brass', n=4); p.lathe([(0.03, -0.7), (0.07, -0.76), (0.03, -0.84)], (-1.5, -1.5, 0), 'k_brass', seg=8)
    for a in range(0, 360, 60):
        r = math.radians(a); ex = -1.5 + math.cos(r) * 0.32; ey = -1.5 + math.sin(r) * 0.32
        p.pipe([(-1.5, -1.5, -0.78), (-1.5 + math.cos(r) * 0.2, -1.5 + math.sin(r) * 0.2, -0.9), (ex, ey, -0.82)], 0.01, 'k_brass', n=4); p.cy(0.03, 0.09, (ex, ey, -0.77), 'k_paper', seg=5)
# ---------------------------------------------------------------- floor clutter (walkable, nothing above 0.14)
def floor_rubble(p):
    rnd = random.Random(21); p.cy(1.9, 0.004, (0, 0, 0.002), kmat('kx_dust', (0.3, 0.29, 0.27), rough=1.0, alpha=0.7), seg=9)
    for i in range(16):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, 0.8) ** 1.3; s = rnd.uniform(0.05, 0.16) * (1.2 - d)
        p.bx((s * rnd.uniform(0.8, 1.6), s * rnd.uniform(0.8, 1.4), s * rnd.uniform(0.4, 0.8)), (math.cos(a) * d, math.sin(a) * d, s * 0.25), 'k_conc' if i % 3 else 'k_wall', rot=(rnd.uniform(-25, 25), rnd.uniform(-25, 25), rnd.uniform(0, 180)), bev=0)
    for i in range(3): p.rod((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0.02), (rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), 0.09), 0.007, 'k_rust', n=4)
def floor_papers(p):
    rnd = random.Random(22)
    for i in range(11): p.bx((0.21, 0.3, 0.002), (rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0.003 + i * 0.0012), 'k_paper', rot=(rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(0, 360)), bev=0)
    p.bx((0.24, 0.32, 0.015), (0.3, -0.2, 0.01), kmat('kx_folder', (0.55, 0.42, 0.2)), rot=(0, 0, 25), bev=0)
def floor_drain(p):
    p.bx((0.56, 0.56, 0.012), (0, 0, 0.006), 'k_dmetal', bev=0); p.bx((0.46, 0.46, 0.004), (0, 0, 0.013), 'k_black', bev=0)
    for i in range(7): p.bx((0.46, 0.03, 0.012), (0, -0.21 + i * 0.07, 0.016), 'k_metal', bev=0)
    p.cy(1.5, 0.003, (0.1, 0.05, 0.0015), kmat('kx_wetstain', (0.05, 0.06, 0.05), rough=0.15, alpha=0.55), seg=9)
def floor_rug(p):
    p.bx((1.6, 3.4, 0.012), (0, 0, 0.006), 'k_trim', bev=0); p.bx((1.36, 3.16, 0.004), (0, 0, 0.014), 'k_fab_red', bev=0)
    for y in (-1.0, 0, 1.0): p.bx((0.5, 0.5, 0.003), (0, y, 0.017), 'k_trim', rot=(0, 0, 45), bev=0)
def floor_cables(p):
    for i, (m, r) in enumerate((('k_black', 0.018), ('k_black', 0.012), ('k_red', 0.01))):
        o = i * 0.12; p.pipe([(-1.5, -0.3 + o, r), (-0.8, 0.2 + o, r), (-0.1, -0.2 + o * 2, r), (0.6, 0.25 - o, r), (1.5, -0.1 + o, r)], r, m, n=5)
    p.bx((0.24, 0.16, 0.08), (-1.5, -0.2, 0.04), 'k_dmetal', bev=0.006); p.sp(0.02, (-1.5, -0.2, 0.085), 'k_emit_r', seg=4)
def floor_stain(p):
    rnd = random.Random(23); m = kmat('kx_blood', (0.1, 0.012, 0.01), rough=0.3, alpha=0.8); n = 12
    ring = [p.bm.verts.new((math.cos(i * 6.283 / n) * rnd.uniform(0.35, 0.62), math.sin(i * 6.283 / n) * rnd.uniform(0.35, 0.62), 0.004)) for i in range(n)]
    p._fin([p.bm.faces.new(ring)], m, False)
    for i in range(3):                                                                                                       # drag marks leading away
        y = -0.15 + i * 0.15; quad = [p.bm.verts.new(q) for q in ((0.4, y - 0.03, 0.004), (2.4, y - 0.02 + i * 0.1, 0.004), (2.4, y + 0.02 + i * 0.1, 0.004), (0.4, y + 0.03, 0.004))]
        p._fin([p.bm.faces.new(quad)], m, False)
def floor_hazard(p):
    p.bx((3.0, 0.16, 0.004), (0, 0, 0.003), 'k_yellow', bev=0)
    for i in range(10): p.bx((0.1, 0.2, 0.002), (-1.35 + i * 0.3, 0, 0.006), 'k_black', rot=(0, 0, 40), bev=0)
def floor_rails(p):
    for sx in (-1, 1): p.extrude([(sx * 0.3 - 0.03, 0.03), (sx * 0.3 + 0.03, 0.03), (sx * 0.3 + 0.012, 0.05), (sx * 0.3 + 0.012, 0.09), (sx * 0.3 + 0.03, 0.1), (sx * 0.3 + 0.03, 0.125), (sx * 0.3 - 0.03, 0.125), (sx * 0.3 - 0.03, 0.1), (sx * 0.3 - 0.012, 0.09), (sx * 0.3 - 0.012, 0.05)], -3, 3, 'k_rust')
    for i in range(10): p.bx((0.14, 1.0, 0.04), (-2.7 + i * 0.6, 0, 0.02), 'k_wood_d', rot=(0, 0, (i * 37 % 7) - 3), bev=0)
def floor_bones(p):
    rnd = random.Random(25); skull(p, (0.2, 0.1, 0.0), 1.0, 0.6)
    for i in range(7):
        a = rnd.uniform(0, 6.28); c = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)); l = rnd.uniform(0.15, 0.28); e = (c[0] + math.cos(a) * l, c[1] + math.sin(a) * l)
        p.sweep([((c[0], c[1], 0.02), 0.022, 0.02, None), ((c[0] * 0.5 + e[0] * 0.5, c[1] * 0.5 + e[1] * 0.5, 0.018), 0.012, 0.012, None), ((e[0], e[1], 0.02), 0.022, 0.02, None)], 'k_bone', n=5)
    for i in range(5): t = i * 0.09; p.pipe([(-0.5 + t, -0.3, 0.01), (-0.5 + t, -0.2, 0.09), (-0.5 + t, -0.05, 0.01)], 0.008, 'k_bone', n=4)
def floor_leaves(p):
    rnd = random.Random(26); p.cy(2.2, 0.004, (0, 0, 0.002), kmat('kx_dirt', (0.13, 0.1, 0.07), rough=1.0, alpha=0.8), seg=9)
    for i in range(26):
        a = rnd.uniform(0, 6.28); d = rnd.uniform(0, 1.0); p.sp((0.09, 0.05, 0.008), (math.cos(a) * d, math.sin(a) * d, 0.008 + rnd.uniform(0, 0.01)), kmat('kx_leaf%d' % (i % 3), ((0.3, 0.2, 0.06), (0.22, 0.12, 0.05), (0.16, 0.18, 0.07))[i % 3], rough=1.0), seg=4)
    for i in range(4): a = rnd.uniform(0, 6.28); p.rod((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.012), (math.cos(a + 1) * 0.8, math.sin(a + 1) * 0.8, 0.02), 0.008, 'k_wood_d', n=4)
# ---------------------------------------------------------------- stairs: one step, 1 m wide (scaled to the stair width), tread top at z=0, going down toward -Y
def step(p):
    p.bx((1, 0.47, 0.225), (0, 0, -0.1125), 'k_floor', bev=0); p.bx((1, 0.05, 0.012), (0, -0.21, 0.004), 'k_trim', bev=0); p.bx((1, 0.012, 0.05), (0, -0.236, -0.022), 'k_trim', bev=0)

PIECES = [(n, f) for n, f in LINEAR.items()] + [
 ('a_pil_classic', pil_classic), ('a_pil_concrete', pil_concrete), ('a_pil_ibeam', pil_ibeam), ('a_pil_stone', pil_stone), ('a_pil_rib', pil_rib), ('a_pil_brick', pil_brick), ('a_pil_timber', pil_timber), ('a_pil_pipes', pil_pipes),
 ('a_feat_fusebox', feat_fusebox), ('a_feat_extinguisher', feat_extinguisher), ('a_feat_board', feat_board), ('a_feat_vent', feat_vent), ('a_feat_sconce', feat_sconce), ('a_feat_picture', feat_picture), ('a_feat_clock', feat_clock),
 ('a_feat_valve', feat_valve), ('a_feat_porthole', feat_porthole), ('a_feat_niche', feat_niche), ('a_feat_candles', feat_candles), ('a_feat_cables', feat_cables), ('a_feat_exit', feat_exit), ('a_feat_mirror', feat_mirror),
 ('a_feat_hooks', feat_hooks), ('a_feat_radiator', feat_radiator), ('a_feat_lifering', feat_lifering), ('a_feat_phone', feat_phone), ('a_feat_bars', feat_bars), ('a_feat_shelf', feat_shelf),
 ('a_ceil_beams', ceil_beams), ('a_ceil_wood', ceil_wood), ('a_ceil_pipes', ceil_pipes), ('a_ceil_duct', ceil_duct), ('a_ceil_grid', ceil_grid), ('a_ceil_vault', ceil_vault), ('a_ceil_truss', ceil_truss), ('a_ceil_ship', ceil_ship), ('a_ceil_coffer', ceil_coffer),
 ('a_floor_rubble', floor_rubble), ('a_floor_papers', floor_papers), ('a_floor_drain', floor_drain), ('a_floor_rug', floor_rug), ('a_floor_cables', floor_cables), ('a_floor_stain', floor_stain), ('a_floor_hazard', floor_hazard),
 ('a_floor_rails', floor_rails), ('a_floor_bones', floor_bones), ('a_floor_leaves', floor_leaves), ('a_step', step)]
