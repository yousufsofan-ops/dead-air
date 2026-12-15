# DEAD AIR loot, rebuilt (part A: the common and mid-value things). The game used the 2025 versions from loot.glb, which were a few
# primitives each. Named nl_<old name>: the game looks for nl_<name> in the kit first. Same footprint and height as the old ones because
# the physics radius and height are read from the mesh. Origin = centre of the footprint on the floor, Z up, the front faces -Y.
import math
from kit_lib import *
C = lambda a: math.cos(math.radians(a)); S_ = lambda a: math.sin(math.radians(a))
def arc(cx, cz, r, a0, a1, n, y=0.0): return [(cx + C(a0 + (a1 - a0) * i / n) * r, y, cz + S_(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]
def hoop(c, r, n=10): return [(c[0] + C(360.0 * i / n) * r, c[1] + S_(360.0 * i / n) * r, c[2]) for i in range(n + 1)]

def nl_camera_b(p):   # Broken Camera: a 35 mm compact, lens ring knocked askew, glass cracked, film pulled out
    LE = kmat('kx_leatherette', (0.05, 0.05, 0.055), rough=0.75); FI = kmat('kx_film', (0.11, 0.08, 0.06), rough=0.35)
    p.bx((0.14, 0.05, 0.062), (0, 0, 0.041), LE, bev=0.006); p.bx((0.142, 0.052, 0.012), (0, 0, 0.007), 'k_chrome', bev=0.003); p.bx((0.142, 0.052, 0.02), (0, 0, 0.082), 'k_chrome', bev=0.004)
    p.cy(0.062, 0.02, (0.012, -0.034, 0.043), 'k_chrome', axis='y', seg=14); p.cy(0.054, 0.03, (0.012, -0.058, 0.043), 'k_dmetal', axis='y', seg=14)
    p.cyl((0.058, 0.058, 0.006), (0.015, -0.076, 0.04), 'k_chrome', None, seg=14, rot=(-82, 0, 6)); p.cy(0.042, 0.002, (0.012, -0.0735, 0.043), 'k_glass', axis='y', seg=12)
    for a in (20, 95, 200): p.bx((0.03, 0.001, 0.002), (0.012, -0.0748, 0.043), 'k_white', rot=(0, a, 0), bev=0)
    p.bx((0.03, 0.03, 0.016), (-0.035, 0, 0.1), 'k_dmetal', bev=0.003); p.bx((0.018, 0.002, 0.01), (-0.035, -0.0155, 0.1), 'k_glass', bev=0)
    p.cy(0.012, 0.008, (0.03, 0, 0.096), 'k_chrome', seg=8); p.cy(0.026, 0.01, (0.054, 0.002, 0.097), 'k_chrome', seg=12); p.cy(0.02, 0.006, (-0.058, 0.002, 0.095), 'k_dmetal', seg=10)
    p.sweep([((0.068, 0.018, 0.045), 0.012, 0.0006, None), ((0.086, 0.03, 0.022), 0.012, 0.0006, None), ((0.07, 0.045, 0.003), 0.012, 0.0006, None), ((0.03, 0.05, 0.002), 0.012, 0.0006, None)], FI, n=4, caps=(None, None))
    p.pipe([(-0.071, 0, 0.07), (-0.082, 0.018, 0.03), (-0.06, 0.042, 0.004), (-0.01, 0.048, 0.004)], 0.003, 'k_black', n=5)

def nl_vial(p):   # Sample Vial
    FL = kmat('kx_sample_fluid', (0.3, 0.85, 0.55), rough=0.15, emit=(0.2, 0.8, 0.5), estr=0.7)
    p.cy(0.03, 0.062, (0, 0, 0.038), FL, seg=10); p.cy(0.036, 0.104, (0, 0, 0.056), 'k_glass', seg=10); p.sp((0.036, 0.036, 0.02), (0, 0, 0.006), 'k_glass', seg=8)
    p.cy(0.04, 0.008, (0, 0, 0.11), 'k_metal', seg=10); p.cy(0.034, 0.024, (0, 0, 0.126), 'k_red', seg=10, d2=0.03); p.cy(0.0375, 0.032, (0, 0, 0.066), 'k_paper', seg=10)
    for i in range(3): p.bx((0.02, 0.001, 0.003), (0, -0.0189, 0.058 + i * 0.008), 'k_black', bev=0)

def nl_badge(p):   # Company Badge, lying flat with its clip and a snapped lanyard
    p.bx((0.085, 0.054, 0.004), (0, 0, 0.002), 'k_white', bev=0.0015); p.bx((0.085, 0.012, 0.0045), (0, 0.021, 0.0022), 'k_yellow', bev=0)
    p.bx((0.026, 0.03, 0.0046), (-0.024, -0.004, 0.0023), 'k_fab_grey', bev=0); p.sp((0.013, 0.013, 0.002), (-0.024, 0.001, 0.0048), 'k_black', seg=6); p.bx((0.02, 0.008, 0.0005), (-0.024, -0.012, 0.0048), 'k_black', bev=0)
    for i in range(3): p.bx((0.034 - i * 0.006, 0.003, 0.0005), (0.018, 0.002 - i * 0.008, 0.0044), 'k_black', bev=0)
    p.bx((0.03, 0.006, 0.0005), (0.018, -0.02, 0.0044), 'k_red', bev=0)
    p.bx((0.014, 0.022, 0.006), (0, 0.036, 0.004), 'k_chrome', bev=0.001); p.pipe([(0, 0.047, 0.004), (0.02, 0.07, 0.003), (0.05, 0.072, 0.003), (0.062, 0.05, 0.003)], 0.0025, 'k_black', n=5)

def nl_wrench(p):   # Rusted Wrench: open jaw one end, ring the other
    p.bx((0.2, 0.022, 0.012), (0.01, 0, 0.007), 'k_rust', bev=0.003); p.bx((0.12, 0.012, 0.0125), (0.01, 0, 0.0072), 'k_metal', bev=0)
    for s in (-1, 1): p.bx((0.05, 0.016, 0.014), (0.145, s * 0.026, 0.007), 'k_rust', rot=(0, 0, s * 14), bev=0.003)
    p.bx((0.03, 0.06, 0.014), (0.118, 0, 0.007), 'k_rust', bev=0.003)
    p.cy(0.062, 0.016, (-0.1, 0, 0.008), 'k_rust', seg=12); p.cy(0.034, 0.0165, (-0.1, 0, 0.008), 'k_black', seg=10)
    for i in range(5): p.sp((0.012, 0.01, 0.004), (-0.06 + i * 0.045, (-1) ** i * 0.006, 0.0135), 'k_rust', seg=5)

def nl_ledger(p):   # leather-bound ledger with a strap, brass corners and a ribbon
    p.bx((0.3, 0.22, 0.008), (0, 0, 0.004), 'k_leather', bev=0.003); p.bx((0.285, 0.208, 0.032), (0.003, 0, 0.024), 'k_paper', bev=0); p.bx((0.3, 0.22, 0.008), (0, 0, 0.044), 'k_leather', bev=0.003)
    p.cy(0.05, 0.22, (-0.148, 0, 0.024), 'k_leather', axis='y', seg=10)
    for i in range(4): p.bx((0.012, 0.222, 0.004), (-0.146, 0, 0.008 + i * 0.011), 'k_wood_d', bev=0)
    for sx in (1,):
        for sy in (-1, 1): p.bx((0.03, 0.03, 0.05), (sx * 0.137, sy * 0.097, 0.024), 'k_brass', bev=0.003)
    p.bx((0.03, 0.226, 0.052), (0.06, 0, 0.024), 'k_wood_d', bev=0.002); p.bx((0.036, 0.012, 0.03), (0.06, -0.115, 0.024), 'k_brass', bev=0.002)
    p.bx((0.12, 0.06, 0.001), (-0.03, -0.03, 0.0485), 'k_paper', bev=0)
    for i in range(2): p.bx((0.09, 0.004, 0.0005), (-0.03, -0.022 - i * 0.014, 0.0492), 'k_black', bev=0)
    p.sweep([((0.02, 0.1, 0.026), 0.006, 0.0006, None), ((0.03, 0.125, 0.012), 0.006, 0.0006, None), ((0.05, 0.14, 0.002), 0.006, 0.0006, None)], 'k_red', n=4, caps=(None, None))

def nl_tin(p):   # Coffee Tin (Full): ribbed, dented, with a paper label
    p.cy(0.118, 0.13, (0, 0, 0.068), 'k_red', seg=16); p.cy(0.122, 0.008, (0, 0, 0.004), 'k_metal', seg=16); p.cy(0.124, 0.018, (0, 0, 0.14), 'k_metal', seg=16); p.cy(0.11, 0.004, (0, 0, 0.1505), 'k_dmetal', seg=14)
    for z in (0.03, 0.115): p.cy(0.1205, 0.004, (0, 0, z), 'k_dmetal', seg=16)
    p.cy(0.1195, 0.06, (0, 0, 0.073), 'k_paper', seg=16)
    for i in range(3): p.bx((0.05 - i * 0.008, 0.002, 0.006), (0, -0.0597, 0.09 - i * 0.012), 'k_black', bev=0)
    p.bx((0.03, 0.002, 0.012), (0, -0.0597, 0.052), 'k_red', bev=0)

def nl_bunny(p):   # Odd Toy Rabbit: plush, one ear bent, one eye a stitched cross
    PL = kmat('kx_plush_fab_', (0.62, 0.55, 0.53), rough=0.98); PI = kmat('kx_plush_fab_in', (0.72, 0.5, 0.5), rough=0.98)
    p.sp((0.16, 0.14, 0.2), (0, 0, 0.1), PL, seg=10); p.sp((0.14, 0.13, 0.13), (0, -0.01, 0.255), PL, seg=10); p.sp((0.07, 0.05, 0.05), (0, -0.065, 0.235), PI, seg=8); p.sp((0.02, 0.012, 0.014), (0, -0.09, 0.245), 'k_black', seg=6)
    p.sweep([((-0.035, 0, 0.3), 0.022, 0.012, None), ((-0.05, 0.005, 0.4), 0.026, 0.01, None), ((-0.055, 0.01, 0.5), 0.016, 0.008, None)], PL, n=8)
    p.sweep([((0.035, 0, 0.3), 0.022, 0.012, None), ((0.055, 0.005, 0.39), 0.026, 0.01, None), ((0.085, -0.03, 0.41), 0.022, 0.009, None), ((0.095, -0.07, 0.37), 0.014, 0.007, None)], PL, n=8)
    for sx in (-1, 1):
        p.sp((0.06, 0.06, 0.1), (sx * 0.075, -0.02, 0.13), PL, seg=8); p.sp((0.075, 0.1, 0.06), (sx * 0.05, -0.07, 0.035), PL, seg=8); p.sp((0.045, 0.02, 0.04), (sx * 0.05, -0.118, 0.035), PI, seg=6)
    p.sp((0.022, 0.012, 0.022), (-0.033, -0.068, 0.275), 'k_black', seg=6)
    for a in (45, -45): p.bx((0.022, 0.002, 0.004), (0.033, -0.072, 0.275), 'k_black', rot=(0, a, 0), bev=0)
    p.bx((0.05, 0.004, 0.05), (0.015, -0.07, 0.11), kmat('kx_patch_fab_', (0.3, 0.36, 0.45), rough=0.95), rot=(0, 12, 0), bev=0)
    p.sp((0.06, 0.05, 0.055), (0, 0.075, 0.06), 'k_white', seg=8)

def nl_radio_h(p):   # Field Radio Husk: an olive set with its side torn open
    OL = kmat('kx_olive_metal', (0.22, 0.25, 0.15), rough=0.6, metal=0.4)
    p.bx((0.3, 0.14, 0.22), (0, 0, 0.112), OL, bev=0.008); p.bx((0.27, 0.004, 0.19), (0, -0.0715, 0.112), 'k_dmetal', bev=0)
    for i in range(6): p.bx((0.1, 0.006, 0.008), (-0.07, -0.074, 0.05 + i * 0.022), OL, bev=0)                          # speaker slats
    p.cy(0.05, 0.02, (0.05, -0.078, 0.15), 'k_black', axis='y', seg=12); p.cy(0.03, 0.016, (0.11, -0.078, 0.15), 'k_brass', axis='y', seg=10); p.bx((0.004, 0.012, 0.02), (0.05, -0.088, 0.16), 'k_white', bev=0)
    p.bx((0.09, 0.006, 0.03), (0.075, -0.074, 0.09), 'k_black', bev=0); p.bx((0.002, 0.007, 0.026), (0.06, -0.0745, 0.09), 'k_red', bev=0)
    for i in range(3): p.cy(0.008, 0.022, (0.045 + i * 0.03, -0.082, 0.045), 'k_chrome', axis='y', seg=6)
    for sx in (-1, 1):
        for sz in (0.012, 0.212): p.bx((0.03, 0.146, 0.024), (sx * 0.138, 0, sz), 'k_dmetal', bev=0.003)
    p.pipe([(-0.09, 0, 0.222), (-0.09, 0, 0.265), (0.09, 0, 0.265), (0.09, 0, 0.222)], 0.008, 'k_dmetal', n=6)
    p.pipe([(0.12, 0.04, 0.222), (0.12, 0.04, 0.42), (0.135, 0.03, 0.52)], 0.004, 'k_chrome', n=5); p.cy(0.018, 0.02, (0.12, 0.04, 0.23), 'k_dmetal', seg=8)
    p.bx((0.004, 0.1, 0.12), (-0.151, 0, 0.12), 'k_black', bev=0)                                                          # the torn side, wires hanging out
    for i, (dy, c) in enumerate(((-0.03, 'k_red'), (0.0, 'k_yellow'), (0.03, 'k_blue'))): p.pipe([(-0.15, dy, 0.14 - i * 0.02), (-0.168, dy * 1.4, 0.1 - i * 0.02), (-0.165, dy * 2, 0.04)], 0.003, c, n=4)
    p.bx((0.03, 0.146, 0.006), (0, 0, 0.226), 'k_fab_green', bev=0)

def nl_sextant(p):   # Brass Sextant, standing on its arc
    B = 'k_brass'
    p.pipe(arc(0, 0.27, 0.25, 222, 318, 10), 0.006, B, n=6); p.pipe(arc(0, 0.27, 0.225, 224, 316, 8), 0.003, B, n=5)
    for a in (222, 318): p.rod((0, 0, 0.27), (C(a) * 0.25, 0, 0.27 + S_(a) * 0.25), 0.005, B, n=6)
    p.rod((C(240) * 0.12, 0, 0.27 + S_(240) * 0.12), (C(300) * 0.12, 0, 0.27 + S_(300) * 0.12), 0.004, B, n=5)
    p.cy(0.03, 0.016, (0, 0, 0.27), B, axis='y', seg=10); p.rod((0, -0.006, 0.27), (C(284) * 0.26, -0.006, 0.27 + S_(284) * 0.26), 0.0045, B, n=6); p.bx((0.03, 0.012, 0.014), (C(284) * 0.25, -0.008, 0.27 + S_(284) * 0.25), B, bev=0.002)
    p.cyl((0.02, 0.02, 0.11), (-0.03, -0.012, 0.19), B, None, seg=8, rot=(0, 78, 0)); p.cyl((0.026, 0.026, 0.012), (0.026, -0.012, 0.202), 'k_dmetal', None, seg=8, rot=(0, 78, 0))
    p.bx((0.03, 0.004, 0.036), (0.06, -0.01, 0.2), 'k_chrome', rot=(0, 20, 0), bev=0); p.bx((0.026, 0.004, 0.03), (0, -0.012, 0.292), 'k_chrome', bev=0)
    p.bx((0.05, 0.022, 0.09), (0.0, 0.014, 0.15), 'k_wood_d', rot=(0, 10, 0), bev=0.006)
    for i in range(9): p.bx((0.002, 0.004, 0.012), (C(230 + i * 10) * 0.238, -0.004, 0.27 + S_(230 + i * 10) * 0.238), 'k_black', rot=(0, -(230 + i * 10) + 90, 0), bev=0)

def nl_film(p):   # Reel of Film, a loose tail curling off it
    FI = kmat('kx_film', (0.11, 0.08, 0.06), rough=0.35)
    p.cy(0.26, 0.003, (0, 0, 0.0015), 'k_metal', seg=18); p.cy(0.2, 0.03, (0, 0, 0.018), FI, seg=18); p.cy(0.07, 0.036, (0, 0, 0.018), 'k_dmetal', seg=12)
    for i in range(3):   # the top flange is three spokes and a rim, so the film shows
        a = i * 120 + 20; p.bx((0.036, 0.1, 0.003), (C(a) * 0.075, S_(a) * 0.075, 0.035), 'k_metal', rot=(0, 0, a - 90), bev=0)
    p.pipe(hoop((0, 0, 0.035), 0.126, 16), 0.004, 'k_metal', n=5); p.cy(0.07, 0.003, (0, 0, 0.036), 'k_metal', seg=12); p.bx((0.012, 0.012, 0.008), (0, 0, 0.04), 'k_black', bev=0)
    p.sweep([((0.09, -0.05, 0.02), 0.0006, 0.013, None), ((0.125, -0.09, 0.016), 0.0006, 0.013, None), ((0.12, -0.125, 0.014), 0.004, 0.013, None)], FI, n=4, caps=(None, None))

def nl_mineral(p):   # Mineral Cluster: blue crystals out of a lump of matrix rock
    CR = kmat('kx_crystal_blue', (0.4, 0.58, 0.95), rough=0.1, emit=(0.12, 0.2, 0.5), estr=0.6)
    p.sp((0.3, 0.26, 0.11), (0, 0, 0.045), 'k_stone', seg=8); p.sp((0.16, 0.14, 0.1), (0.06, 0.03, 0.06), 'k_stone', seg=6); p.rough(0.012, 14.0)
    for x, y, h, d, rx, ry in ((0, 0, 0.17, 0.055, 4, -6), (-0.06, 0.02, 0.13, 0.045, -14, -24), (0.07, -0.01, 0.12, 0.04, 8, 26), (0.02, -0.06, 0.1, 0.036, 30, 6), (-0.04, -0.05, 0.085, 0.03, 26, -20), (0.05, 0.06, 0.09, 0.032, -28, 16), (-0.1, -0.02, 0.07, 0.026, 10, -44), (0.11, 0.03, 0.06, 0.024, -8, 46)):
        p.cyl((d, d, h), (x + S_(ry) * h * 0.45, y - S_(rx) * h * 0.45, 0.05 + h * 0.45), CR, None, seg=6, rot=(rx, ry, 0), r2=0.72, smooth=False)
        p.cyl((d * 0.72, d * 0.72, d * 0.5), (x + S_(ry) * (h * 0.95 + d * 0.2), y - S_(rx) * (h * 0.95 + d * 0.2), 0.05 + h * 0.93 + d * 0.2), CR, None, seg=6, rot=(rx, ry, 0), r2=0.05, smooth=False)

def nl_typewriter(p):   # Typewriter: black enamel, round keys, a page still in the roller
    EN = kmat('kx_enamel_metal_blk', (0.035, 0.035, 0.04), rough=0.3, metal=0.5)
    p.bx((0.4, 0.32, 0.06), (0, 0, 0.03), EN, bev=0.01); p.bx((0.36, 0.14, 0.1), (0, 0.08, 0.11), EN, bev=0.012)
    p.prism([(-0.2, 0.06), (0.2, 0.06), (0.2, 0.09), (-0.2, 0.09)], -0.16, -0.02, EN)
    for r in range(4):
        for c in range(10):
            x = -0.153 + c * 0.034 + (r % 2) * 0.008; y = -0.14 + r * 0.03; z = 0.066 + r * 0.011
            p.cy(0.019, 0.006, (x, y, z + 0.012), 'k_white' if (r * 10 + c) % 13 else 'k_red', seg=6); p.cy(0.005, 0.012, (x, y, z + 0.004), 'k_chrome', seg=4)
    p.bx((0.2, 0.02, 0.008), (0, -0.165, 0.068), 'k_white', bev=0.002)
    for i in range(13): p.rod((-0.09 + i * 0.015, -0.01, 0.1), (-0.045 + i * 0.0075, 0.04, 0.14), 0.002, 'k_chrome', n=3)   # the type basket
    p.cy(0.05, 0.42, (0, 0.11, 0.19), 'k_black', axis='x', seg=12); p.bx((0.44, 0.03, 0.02), (0, 0.11, 0.155), 'k_chrome', bev=0.003)
    for sx in (-1, 1): p.cy(0.07, 0.014, (sx * 0.2, 0.11, 0.19), 'k_chrome', axis='x', seg=12); p.cy(0.06, 0.012, (sx * 0.12, 0.06, 0.168), 'k_dmetal', seg=10)
    p.pipe([(-0.2, 0.11, 0.2), (-0.215, 0.07, 0.235), (-0.215, 0.0, 0.24)], 0.005, 'k_chrome', n=5)
    p.sweep([((0, 0.085, 0.2), 0.11, 0.0008, None), ((0, 0.1, 0.24), 0.11, 0.0008, None), ((0, 0.13, 0.262), 0.11, 0.0008, None)], 'k_paper', n=4, caps=(None, None), up=(1, 0, 0))
    p.bx((0.1, 0.004, 0.02), (0, -0.0195, 0.12), 'k_brass', bev=0)

def nl_jar(p):   # Sealed Specimen Jar: something pale coiled in yellow fluid, the lid waxed shut
    FL = kmat('kx_specimen_fluid', (0.62, 0.66, 0.3), rough=0.1, alpha=0.55); FLE = kmat('kx_flesh_pale', (0.72, 0.6, 0.55), rough=0.4)
    p.cy(0.23, 0.016, (0, 0, 0.008), 'k_glass', seg=16); p.cy(0.2, 0.25, (0, 0, 0.145), FL, seg=14)
    pts = [(C(i * 50) * (0.05 - i * 0.002), S_(i * 50) * (0.05 - i * 0.002), 0.04 + i * 0.016) for i in range(13)]
    p.sweep([(q, 0.022 - i * 0.0012, 0.022 - i * 0.0012, None) for i, q in enumerate(pts)], FLE, n=7); p.sp((0.05, 0.045, 0.045), (pts[-1][0], pts[-1][1], pts[-1][2] + 0.01), FLE, seg=8); p.sp((0.016, 0.01, 0.016), (pts[-1][0], pts[-1][1] - 0.022, pts[-1][2] + 0.014), 'k_black', seg=5)
    p.cy(0.22, 0.31, (0, 0, 0.165), 'k_glass', seg=16); p.cy(0.24, 0.05, (0, 0, 0.345), 'k_metal', seg=16); p.cy(0.2, 0.02, (0, 0, 0.38), 'k_metal', seg=14); p.cy(0.03, 0.02, (0, 0, 0.4), 'k_dmetal', seg=8)
    p.pipe([(-0.118, 0, 0.33), (-0.125, 0, 0.36), (0, 0, 0.41), (0.125, 0, 0.36), (0.118, 0, 0.33)], 0.004, 'k_chrome', n=5)
    for a in (30, 140, 250): p.sp((0.04, 0.03, 0.07), (C(a) * 0.118, S_(a) * 0.118, 0.31), 'k_red', seg=6)                                # sealing wax runs
    p.bx((0.11, 0.002, 0.07), (0, -0.111, 0.17), 'k_paper', bev=0)
    for i in range(3): p.bx((0.08 - i * 0.015, 0.001, 0.005), (0, -0.1125, 0.19 - i * 0.014), 'k_black', bev=0)

def nl_doll(p):   # Porcelain Doll: one eye gone, a crack down the face
    DR = kmat('kx_doll_fab_dress', (0.3, 0.36, 0.44), rough=0.95); PO = kmat('kx_porcelain', (0.86, 0.82, 0.76), rough=0.22); HA = kmat('kx_dollhair_fab_', (0.12, 0.07, 0.04), rough=0.95)
    p.lathe([(0.085, 0.0), (0.088, 0.02), (0.06, 0.15), (0.038, 0.24), (0.03, 0.27)], (0, 0, 0), DR, seg=12); p.lathe([(0.09, 0.0), (0.092, 0.012)], (0, 0, 0), 'k_white', seg=12)
    p.cy(0.04, 0.012, (0, 0, 0.275), 'k_white', seg=10); p.cy(0.022, 0.03, (0, 0, 0.29), PO, seg=8); p.sp((0.1, 0.095, 0.11), (0, 0, 0.355), PO, seg=12)
    for sx in (-1, 1):
        p.sweep([((sx * 0.032, 0, 0.255), 0.013, 0.013, None), ((sx * 0.065, -0.012, 0.2), 0.011, 0.011, None), ((sx * 0.078, -0.03, 0.15), 0.009, 0.009, None)], DR, n=6); p.sp((0.02, 0.02, 0.024), (sx * 0.08, -0.034, 0.138), PO, seg=6)
        p.sp((0.026, 0.04, 0.02), (sx * 0.025, -0.02, 0.01), 'k_black', seg=6)
    p.sp((0.106, 0.1, 0.09), (0, 0.012, 0.375), HA, seg=10)
    for i in range(7): p.sp((0.036, 0.036, 0.05), (C(20 + i * 23) * 0.05 * (1 if i % 2 else 0.9), 0.02 + S_(20 + i * 23) * 0.03, 0.33 - (i % 3) * 0.012), HA, seg=6)
    p.sp((0.02, 0.01, 0.02), (-0.02, -0.043, 0.36), 'k_black', seg=6); p.sp((0.006, 0.004, 0.006), (-0.019, -0.048, 0.362), 'k_white', seg=4)
    p.sp((0.022, 0.012, 0.024), (0.02, -0.042, 0.36), 'k_black', seg=6)                                                                 # the empty socket
    p.bx((0.012, 0.002, 0.004), (0, -0.047, 0.33), 'k_red', bev=0); p.bx((0.0015, 0.002, 0.06), (0.024, -0.0445, 0.335), 'k_black', rot=(0, -14, 0), bev=0); p.bx((0.0015, 0.002, 0.03), (0.034, -0.04, 0.39), 'k_black', rot=(0, 30, 0), bev=0)
    for s in (-1, 1): p.sp((0.03, 0.01, 0.02), (s * 0.016, -0.036, 0.275), 'k_red', seg=5)

def nl_blade(p):   # Server Blade: a pulled 1U board, lid off
    p.bx((0.44, 0.6, 0.008), (0, 0, 0.004), 'k_dmetal', bev=0); p.bx((0.42, 0.52, 0.004), (0, 0.02, 0.01), 'k_green', bev=0)
    for sx in (-1, 1): p.bx((0.006, 0.6, 0.044), (sx * 0.217, 0, 0.022), 'k_dmetal', bev=0)
    p.bx((0.44, 0.012, 0.044), (0, -0.294, 0.022), 'k_metal', bev=0.002); p.bx((0.44, 0.006, 0.044), (0, 0.297, 0.022), 'k_dmetal', bev=0)
    for i in range(4):
        p.bx((0.085, 0.09, 0.03), (-0.155 + i * 0.1, -0.245, 0.026), 'k_dmetal', bev=0.002); p.bx((0.07, 0.004, 0.02), (-0.155 + i * 0.1, -0.3015, 0.024), 'k_black', bev=0); p.bx((0.006, 0.004, 0.004), (-0.185 + i * 0.1, -0.3015, 0.038), 'k_emit_r' if i == 2 else 'k_emit_g', bev=0)
    for sx in (-1, 1): p.pipe([(sx * 0.19, -0.3, 0.012), (sx * 0.19, -0.325, 0.012), (sx * 0.19, -0.325, 0.034), (sx * 0.19, -0.3, 0.034)], 0.003, 'k_chrome', n=4)
    for i in range(2):
        cx = -0.09 + i * 0.18; p.bx((0.1, 0.1, 0.006), (cx, 0.0, 0.015), 'k_metal', bev=0)
        for j in range(8): p.bx((0.1, 0.004, 0.022), (cx, -0.042 + j * 0.012, 0.029), 'k_metal', bev=0)                                    # heatsink fins
    for i in range(6): p.bx((0.006, 0.13, 0.024), (-0.03 + i * 0.012, 0.16, 0.024), 'k_black' if i != 3 else 'k_blue', bev=0)              # memory
    for i in range(3): p.cy(0.07, 0.03, (-0.14 + i * 0.14, -0.13, 0.027), 'k_black', seg=10); p.cy(0.02, 0.032, (-0.14 + i * 0.14, -0.13, 0.027), 'k_dmetal', seg=6)
    for i, (x, y, w, d) in enumerate(((0.16, 0.14, 0.04, 0.04), (0.15, 0.22, 0.06, 0.03), (-0.16, 0.2, 0.03, 0.05), (-0.15, 0.1, 0.05, 0.025), (0.17, 0.02, 0.025, 0.06))): p.bx((w, d, 0.008), (x, y, 0.016), 'k_black', bev=0)
    p.pipe([(-0.19, 0.25, 0.02), (-0.1, 0.27, 0.03), (0.05, 0.26, 0.022), (0.19, 0.27, 0.02)], 0.004, 'k_red', n=4); p.bx((0.05, 0.03, 0.001), (0.12, -0.02, 0.0125), 'k_yellow', bev=0)

def nl_clock(p):   # Grandfather Clock, stopped at 3:12
    W, WD = 'k_wood', 'k_wood_d'
    p.bx((0.56, 0.4, 0.1), (0, 0, 0.05), WD, bev=0.01); p.bx((0.5, 0.36, 0.26), (0, 0, 0.23), W, bev=0.008); p.bx((0.54, 0.39, 0.03), (0, 0, 0.375), WD, bev=0.008)
    p.bx((0.4, 0.3, 1.0), (0, 0, 0.89), W, bev=0.008); p.bx((0.3, 0.012, 0.84), (0, -0.152, 0.88), WD, bev=0.004); p.bx((0.22, 0.004, 0.62), (0, -0.16, 0.9), 'k_glass', bev=0); p.bx((0.21, 0.003, 0.61), (0, -0.155, 0.9), 'k_black', bev=0)
    p.rod((0.02, -0.158, 1.2), (0.045, -0.158, 0.72), 0.004, 'k_brass', n=5); p.cy(0.09, 0.008, (0.048, -0.158, 0.68), 'k_brass', axis='y', seg=12)                 # pendulum, hanging still
    for x, z in ((-0.06, 0.98), (-0.02, 1.08)): p.rod((x, -0.157, 1.2), (x, -0.157, z + 0.05), 0.0015, 'k_brass', n=3); p.cy(0.036, 0.1, (x, -0.157, z), 'k_brass', seg=8)
    p.cy(0.014, 0.012, (0.13, -0.162, 0.9), 'k_brass', axis='y', seg=6)
    p.bx((0.54, 0.39, 0.04), (0, 0, 1.41), WD, bev=0.008); p.bx((0.5, 0.36, 0.42), (0, 0, 1.64), W, bev=0.008); p.cy(0.36, 0.012, (0, -0.182, 1.64), 'k_brass', axis='y', seg=20); p.cy(0.32, 0.014, (0, -0.184, 1.64), 'k_white', axis='y', seg=20)
    for i in range(12): p.bx((0.006, 0.004, 0.026), (S_(i * 30) * 0.135, -0.192, 1.64 + C(i * 30) * 0.135), 'k_black', rot=(0, i * 30, 0), bev=0)
    p.bx((0.008, 0.004, 0.09), (S_(96) * 0.045, -0.194, 1.64 + C(96) * 0.045), 'k_black', rot=(0, 96, 0), bev=0); p.bx((0.006, 0.004, 0.13), (S_(72) * 0.065, -0.195, 1.64 + C(72) * 0.065), 'k_black', rot=(0, 72, 0), bev=0); p.cy(0.02, 0.008, (0, -0.196, 1.64), 'k_brass', axis='y', seg=8)
    for sx in (-1, 1): p.cy(0.04, 0.42, (sx * 0.235, -0.17, 1.64), WD, seg=8)
    p.bx((0.56, 0.4, 0.05), (0, 0, 1.875), WD, bev=0.01); p.prism([(-0.26, 1.9), (0.26, 1.9), (0.1, 1.97), (-0.1, 1.97)], -0.19, 0.19, W)
    for sx in (-1, 0, 1): p.lathe([(0.018, 0), (0.03, 0.02), (0.012, 0.045), (0.022, 0.06), (0.004, 0.08)], (sx * 0.23, -0.15, 1.9 if sx else 1.895), 'k_brass', seg=8)
    for i in range(3): p.bx((0.004, 0.003, 0.3 - i * 0.07), (-0.12 + i * 0.02, -0.153, 0.6 + i * 0.03), 'k_black', rot=(0, -8, 0), bev=0)                              # scratched at the door

def nl_bust(p):   # Bronze Bust: a laurelled head on a turned socle, green where water has sat on it
    BR = kmat('kx_bronze_metal', (0.36, 0.25, 0.13), rough=0.45, metal=0.9); VE = kmat('kx_verdigris', (0.28, 0.5, 0.42), rough=0.9)
    p.lathe([(0.16, 0), (0.17, 0.03), (0.13, 0.06), (0.09, 0.14), (0.12, 0.2), (0.11, 0.22)], (0, 0, 0), BR, seg=14)
    p.lathe([(0.1, 0.0), (0.19, 0.05), (0.22, 0.13), (0.21, 0.2), (0.14, 0.27), (0.065, 0.31), (0.055, 0.38)], (0, 0.01, 0.21), BR, seg=16)      # chest and shoulders, cut off classical-fashion
    p.sph((0.2, 0.235, 0.27), (0, -0.005, 0.69), BR, None, seg=16); p.sph((0.13, 0.1, 0.1), (0, -0.06, 0.6), BR, None, seg=10)                      # skull, jaw
    p.sph((0.21, 0.22, 0.17), (0, 0.025, 0.755), BR, None, seg=12)                                                                                # hair
    p.prism([(-0.017, 0.635), (0.017, 0.635), (0.01, 0.705), (-0.01, 0.705)], -0.14, -0.095, BR)                                                   # nose
    for sx in (-1, 1):
        p.sph((0.055, 0.03, 0.022), (sx * 0.042, -0.103, 0.712), BR, None, seg=8); p.sph((0.034, 0.014, 0.016), (sx * 0.042, -0.108, 0.692), 'k_black', None, seg=6)   # brow, blank eye
        p.sph((0.026, 0.06, 0.075), (sx * 0.102, 0.012, 0.675), BR, None, seg=6)
    p.bx((0.052, 0.008, 0.006), (0, -0.112, 0.612), 'k_black', bev=0.002); p.sph((0.06, 0.03, 0.025), (0, -0.108, 0.598), BR, None, seg=6); p.sph((0.07, 0.05, 0.05), (0, -0.095, 0.57), BR, None, seg=8)
    for i in range(14):   # laurel wreath
        a = 200 + i * 20 if i < 8 else 20 + (i - 8) * 20; p.sph((0.05, 0.022, 0.03), (C(a) * 0.106, 0.02 + S_(a) * 0.112, 0.765 + 0.012 * (i % 2)), 'k_brass', None, seg=6, rot=(0, 0, a + 90))
    for x, y, z, w, h in ((-0.05, -0.118, 0.63, 0.012, 0.05), (0.07, -0.205, 0.36, 0.018, 0.09), (-0.1, -0.2, 0.33, 0.016, 0.07), (0.03, -0.165, 0.09, 0.02, 0.05)): p.sph((w * 2.6, 0.01, h), (x, y, z), VE, None, seg=6)
    p.bx((0.12, 0.004, 0.03), (0, -0.162, 0.03), 'k_brass', bev=0)

def nl_drive(p):   # Encrypted Drive: a keyed aluminium brick, light still blinking
    p.bx((0.12, 0.075, 0.022), (0, 0, 0.012), 'k_metal', bev=0.004); p.bx((0.118, 0.073, 0.004), (0, 0, 0.002), 'k_rubber', bev=0)
    for r in range(2):
        for c in range(5): p.bx((0.011, 0.011, 0.003), (-0.04 + c * 0.015, -0.014 + r * 0.016, 0.0245), 'k_black', bev=0.001)
    p.bx((0.022, 0.03, 0.002), (0.042, 0.0, 0.0238), 'k_black', bev=0); p.bx((0.004, 0.004, 0.002), (0.048, 0.024, 0.0238), 'k_emit_r', bev=0); p.bx((0.05, 0.008, 0.0015), (-0.02, 0.026, 0.0235), 'k_yellow', bev=0)
    p.bx((0.004, 0.03, 0.01), (0.061, 0, 0.012), 'k_black', bev=0); p.pipe([(0.062, 0, 0.012), (0.085, 0.004, 0.008), (0.1, 0.02, 0.004), (0.095, 0.04, 0.004)], 0.003, 'k_black', n=5); p.bx((0.012, 0.012, 0.006), (0.094, 0.044, 0.004), 'k_chrome', bev=0.001)

def nl_statue(p):   # Marble Statue: a hooded mourner, one arm broken away
    MA = kmat('kx_marble', (0.8, 0.79, 0.74), rough=0.3); MD = kmat('kx_marble_d', (0.58, 0.57, 0.53), rough=0.4)
    p.bx((0.66, 0.6, 0.14), (0.02, 0, 0.07), MD, bev=0.012); p.bx((0.56, 0.5, 0.06), (0.02, 0, 0.17), MA, bev=0.01)
    p.lathe([(0.25, 0.0), (0.24, 0.1), (0.2, 0.4), (0.17, 0.7), (0.19, 0.9), (0.2, 1.0), (0.12, 1.1)], (0.02, 0, 0.2), MA, seg=14)
    for i in range(9): a = 200 + i * 20; p.sweep([((0.02 + C(a) * 0.235, S_(a) * 0.235, 0.22), 0.02, 0.02, None), ((0.02 + C(a) * 0.2, S_(a) * 0.2, 0.62), 0.016, 0.016, None), ((0.02 + C(a) * 0.17, S_(a) * 0.17, 0.95), 0.01, 0.01, None)], MA, n=5)   # folds of the robe
    p.sph((0.44, 0.26, 0.24), (0.02, 0.01, 1.2), MA, None, seg=12); p.cy(0.1, 0.1, (0.02, -0.01, 1.33), MA, seg=8)
    p.sph((0.2, 0.22, 0.25), (0.02, -0.05, 1.43), MA, None, seg=12, rot=(18, 0, 0)); p.sph((0.27, 0.27, 0.27), (0.02, 0.01, 1.46), MA, None, seg=12)                              # bowed head under a hood
    p.sph((0.13, 0.06, 0.16), (0.02, -0.125, 1.4), 'k_black', None, seg=8, rot=(18, 0, 0))
    p.sweep([((-0.17, 0, 1.24), 0.06, 0.06, None), ((-0.24, -0.08, 1.02), 0.05, 0.05, None), ((-0.16, -0.2, 0.9), 0.042, 0.042, None), ((-0.02, -0.24, 0.93), 0.036, 0.036, None)], MA, n=8); p.sph((0.08, 0.07, 0.09), (0.03, -0.24, 0.95), MA, None, seg=6)
    p.sweep([((0.21, 0, 1.24), 0.06, 0.06, None), ((0.3, -0.03, 1.08), 0.052, 0.05, None)], MA, n=8, caps=('round', 0.0)); p.sph((0.11, 0.1, 0.03), (0.31, -0.033, 1.065), MD, None, seg=6, rot=(0, 30, 0))                                # the stump
    p.sweep([((0.33, -0.2, 0.24), 0.045, 0.045, None), ((0.37, -0.28, 0.245), 0.04, 0.04, None)], MA, n=6); p.sph((0.07, 0.06, 0.08), (0.3, -0.12, 0.235), MA, None, seg=5)   # and where it fell
    for x, y, z, h, a in ((0.02, -0.21, 0.7, 0.34, 12), (-0.1, -0.2, 0.5, 0.2, -20), (0.12, -0.14, 1.22, 0.16, 30)): p.bx((0.004, 0.006, h), (x, y, z), 'k_black', rot=(0, a, 0), bev=0)
    for i in range(7): p.sp((0.07, 0.06, 0.03), (-0.26 + i * 0.09, -0.27 + (i % 2) * 0.03, 0.205), 'k_green', seg=5)

PIECES = [('nl_camera_b', nl_camera_b), ('nl_vial', nl_vial), ('nl_badge', nl_badge), ('nl_wrench', nl_wrench), ('nl_ledger', nl_ledger), ('nl_tin', nl_tin), ('nl_bunny', nl_bunny), ('nl_radio_h', nl_radio_h),
          ('nl_sextant', nl_sextant), ('nl_film', nl_film), ('nl_mineral', nl_mineral), ('nl_typewriter', nl_typewriter), ('nl_jar', nl_jar), ('nl_doll', nl_doll), ('nl_blade', nl_blade), ('nl_clock', nl_clock),
          ('nl_bust', nl_bust), ('nl_drive', nl_drive), ('nl_statue', nl_statue)]
