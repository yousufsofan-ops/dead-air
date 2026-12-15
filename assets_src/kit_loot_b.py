# DEAD AIR loot, rebuilt (part B: the valuable, the strange and the cursed). See kit_loot_a.py for the conventions:
# nl_<old name>, origin = centre of the footprint on the floor, Z up, front -Y, same outer size as the old model.
import math
from kit_lib import *
C = lambda a: math.cos(math.radians(a)); S_ = lambda a: math.sin(math.radians(a))
def arc(cx, cz, r, a0, a1, n, y=0.0): return [(cx + C(a0 + (a1 - a0) * i / n) * r, y, cz + S_(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)]
def hoop(c, r, n=10): return [(c[0] + C(360.0 * i / n) * r, c[1] + S_(360.0 * i / n) * r, c[2]) for i in range(n + 1)]
LEATH = lambda: kmat('kx_leatherette', (0.05, 0.05, 0.055), rough=0.75)
FILM = lambda: kmat('kx_film', (0.11, 0.08, 0.06), rough=0.35)

def nl_coil(p):   # Reactor Coil: copper windings round a core that is still lit
    CO = kmat('kx_copper_metal', (0.62, 0.33, 0.16), rough=0.35, metal=0.9); CE = kmat('kx_coil_emit', (0.4, 1.0, 0.85), rough=0.3, emit=(0.25, 1.0, 0.8), estr=2.2)
    for z in (0.05, 0.75): p.cy(0.46, 0.1, (0, 0, z), 'k_dmetal', seg=16)
    for z in (0.106, 0.694): p.cy(0.4, 0.012, (0, 0, z), 'k_metal', seg=16)
    for i in range(8):
        for z in (0.114, 0.806): p.cy(0.026, 0.012, (C(i * 45 + 22) * 0.2, S_(i * 45 + 22) * 0.2, z), 'k_chrome', seg=6)
    p.cy(0.15, 0.6, (0, 0, 0.4), CE, seg=12)
    p.pipe([(C(i * 30) * 0.125, S_(i * 30) * 0.125, 0.13 + i * 0.0052) for i in range(104)], 0.017, CO, n=6)
    for a in (30, 150, 270): p.rod((C(a) * 0.2, S_(a) * 0.2, 0.1), (C(a) * 0.2, S_(a) * 0.2, 0.7), 0.012, 'k_chrome', n=6)
    for z in (0.3, 0.5): p.pipe(hoop((0, 0, z), 0.2, 14), 0.006, 'k_dmetal', n=4)
    for sx in (-1, 1): p.bx((0.05, 0.05, 0.03), (sx * 0.1, 0, 0.812), 'k_brass', bev=0.004)
    p.pipe([(0.1, 0, 0.82), (0.19, 0.04, 0.8), (0.235, 0.06, 0.6), (0.23, 0.05, 0.12)], 0.012, 'k_black', n=6)
    p.bx((0.14, 0.004, 0.05), (0, -0.231, 0.05), 'k_yellow', bev=0)
    for i in range(4): p.bx((0.014, 0.005, 0.05), (-0.05 + i * 0.034, -0.2315, 0.05), 'k_black', rot=(0, 30, 0), bev=0)

def nl_painting(p):   # Painting (Unsigned): a portrait in a gilt frame. Someone has taken a blade to the eyes.
    GI = kmat('kx_gilt_metal', (0.55, 0.42, 0.16), rough=0.4, metal=0.85); CA = kmat('kx_canvas_dark', (0.09, 0.075, 0.06), rough=0.9); UM = kmat('kx_paint_umber', (0.2, 0.14, 0.09), rough=0.85)
    CO = kmat('kx_paint_coat', (0.035, 0.035, 0.045), rough=0.85); SK = kmat('kx_paint_skin', (0.6, 0.5, 0.38), rough=0.8); RAW = kmat('kx_canvas_raw', (0.62, 0.56, 0.44), rough=0.95)
    p.bx((0.78, 0.012, 0.58), (0, 0, 0.35), CA, bev=0)
    for z in (0.035, 0.665): p.bx((0.9, 0.06, 0.07), (0, -0.01, z), GI, bev=0.014); p.bx((0.78, 0.03, 0.02), (0, -0.018, 0.08 if z < 0.3 else 0.62), 'k_brass', bev=0.004)
    for sx in (-1, 1):
        p.bx((0.07, 0.06, 0.7), (sx * 0.415, -0.01, 0.35), GI, bev=0.014); p.bx((0.02, 0.03, 0.54), (sx * 0.37, -0.018, 0.35), 'k_brass', bev=0.004)
        for z in (0.04, 0.66): p.sph((0.09, 0.04, 0.09), (sx * 0.41, -0.035, z), GI, None, seg=8)
    p.sph((0.52, 0.004, 0.5), (0, -0.0065, 0.37), UM, None, seg=12); p.sph((0.44, 0.005, 0.32), (0, -0.0075, 0.17), CO, None, seg=10)
    p.sph((0.2, 0.005, 0.15), (0, -0.008, 0.49), CO, None, seg=10); p.sph((0.16, 0.006, 0.21), (0, -0.009, 0.4), SK, None, seg=12); p.sph((0.1, 0.006, 0.05), (0, -0.0095, 0.285), 'k_white', None, seg=8)
    for sx in (-1, 1): p.bx((0.055, 0.003, 0.012), (sx * 0.034, -0.012, 0.42), 'k_black', rot=(0, sx * 14, 0), bev=0)
    for x, a, h in ((-0.2, 24, 0.36), (-0.13, 20, 0.3), (0.21, -30, 0.26)): p.bx((0.005, 0.004, h), (x, -0.0105, 0.36), RAW, rot=(0, a, 0), bev=0)                          # slashes
    p.bx((0.14, 0.004, 0.025), (0, -0.042, 0.035), 'k_brass', bev=0)
    p.bx((0.78, 0.02, 0.03), (0, 0.016, 0.35), 'k_wood_l', bev=0); p.bx((0.03, 0.02, 0.58), (0, 0.016, 0.35), 'k_wood_l', bev=0); p.pipe([(-0.3, 0.028, 0.56), (0, 0.03, 0.61), (0.3, 0.028, 0.56)], 0.002, 'k_metal', n=4)

def nl_cryo(p):   # Cryo Cell: a pod two metres tall. There is a shape in the glass.
    CC = kmat('kx_cryo_core_emit', (0.7, 0.92, 1.0), rough=0.2, emit=(0.45, 0.8, 1.0), estr=1.8); FR = kmat('kx_frost', (0.86, 0.93, 0.97), rough=0.6)
    p.cy(0.8, 0.3, (0, 0, 0.15), 'k_dmetal', seg=16); p.cy(0.805, 0.05, (0, 0, 0.08), 'k_yellow', seg=16); p.cy(0.74, 0.04, (0, 0, 0.32), 'k_metal', seg=16)
    for i in range(8): a = i * 45; p.bx((0.1, 0.014, 0.052), (C(a) * 0.398, S_(a) * 0.398, 0.08), 'k_black', rot=(0, 0, a + 90), bev=0)
    p.cy(0.1, 1.26, (0, 0.14, 0.97), CC, seg=8)
    p.sph((0.22, 0.17, 0.62), (0, -0.02, 0.92), 'k_black', None, seg=10); p.sph((0.15, 0.16, 0.18), (0, -0.05, 1.3), 'k_black', None, seg=8); p.sph((0.1, 0.12, 0.4), (0.07, -0.08, 0.95), 'k_black', None, seg=6, rot=(0, 10, 0))   # the shape
    for z in (0.42, 0.75, 1.2, 1.55): p.cy(0.56, 0.02, (0, 0, z), FR, seg=14)
    p.cy(0.62, 1.3, (0, 0, 0.99), 'k_glass', seg=16)
    p.cy(0.74, 0.04, (0, 0, 1.66), 'k_metal', seg=16); p.cy(0.8, 0.28, (0, 0, 1.82), 'k_dmetal', seg=16); p.cy(0.5, 0.06, (0, 0, 1.97), 'k_metal', seg=12)
    for a in (45, 135, 225, 315): p.rod((C(a) * 0.36, S_(a) * 0.36, 0.3), (C(a) * 0.36, S_(a) * 0.36, 1.68), 0.018, 'k_chrome', n=6)
    for sx in (-1, 1): p.pipe([(sx * 0.25, 0.27, 1.72), (sx * 0.28, 0.29, 1.2), (sx * 0.28, 0.29, 0.5), (sx * 0.25, 0.27, 0.28)], 0.022, 'k_rubber', n=6)
    p.cy(0.14, 0.014, (0, -0.408, 1.82), 'k_red', axis='y', seg=10); p.cy(0.03, 0.04, (0, -0.4, 1.82), 'k_dmetal', axis='y', seg=6)
    p.bx((0.26, 0.04, 0.16), (0, -0.395, 0.2), 'k_metal', bev=0.006); p.bx((0.1, 0.004, 0.06), (-0.055, -0.417, 0.215), 'k_screen', bev=0)
    for i in range(3): p.bx((0.014, 0.004, 0.014), (0.03 + i * 0.03, -0.417, 0.235), 'k_emit_b', bev=0); p.cy(0.016, 0.01, (0.03 + i * 0.03, -0.418, 0.18), 'k_black', axis='y', seg=6)
    for x, z, w, h in ((-0.1, 0.5, 0.22, 0.2), (0.12, 0.62, 0.16, 0.14), (0.02, 1.5, 0.26, 0.2), (-0.14, 1.2, 0.12, 0.16), (0.15, 1.05, 0.1, 0.12)): p.sph((w, 0.03, h), (x, -0.3, z), FR, None, seg=6)

def nl_meteorite(p):   # Meteorite Core: a fused black lump, split, with something still burning in the cracks
    RK = kmat('kx_meteor_rock', (0.075, 0.065, 0.065), rough=0.85); LV = kmat('kx_lava_vein', (1.0, 0.35, 0.12), rough=0.5, emit=(1.0, 0.28, 0.06), estr=2.5)
    p.sph((0.4, 0.36, 0.34), (0, 0, 0.2), RK, None, seg=12); p.sph((0.24, 0.26, 0.24), (0.08, -0.05, 0.24), RK, None, seg=8); p.sph((0.22, 0.2, 0.2), (-0.09, 0.06, 0.16), RK, None, seg=8); p.sph((0.1, 0.09, 0.06), (0.16, -0.15, 0.03), RK, None, seg=6)
    p.rough(0.03, 9.0); p.rough(0.012, 22.0, seed=3.0)
    pt = lambda th, ph: (C(th) * C(ph) * 0.2, S_(th) * C(ph) * 0.18, 0.2 + S_(ph) * 0.17)
    for cr in ([(200, 10), (215, 25), (240, 32), (262, 50), (275, 70)], [(240, 32), (250, 15), (275, 5), (300, 12)], [(300, 12), (320, 30), (318, 55)], [(150, 40), (170, 20), (200, 10)], [(30, 20), (60, 35), (90, 30), (120, 45)], [(262, 50), (290, 44), (318, 55)]):
        p.pipe([pt(a, b) for a, b in cr], 0.008, LV, n=4)
    p.sph((0.05, 0.04, 0.02), (0.15, -0.14, 0.05), LV, None, seg=5)

def nl_visor(p):   # Prototype Visor: a lit band of glass in a head frame
    VG = kmat('kx_visor_emit_glass', (0.15, 1.0, 0.65), rough=0.1, emit=(0.1, 0.9, 0.55), estr=1.6); Z0 = 0.04
    pts = [(C(a) * 0.125, -0.01 - S_(a) * 0.04, Z0) for a in range(0, 181, 15)]
    p.sweep([(q, 0.002, 0.022, None) for q in pts], VG, n=4, caps=(None, None)); p.pipe([(q[0], q[1], Z0 + 0.024) for q in pts], 0.005, 'k_dmetal', n=5); p.pipe([(q[0], q[1], Z0 - 0.023) for q in pts], 0.003, 'k_dmetal', n=4)
    p.bx((0.03, 0.012, 0.016), (0, -0.052, Z0 - 0.022), 'k_rubber', bev=0.003); p.bx((0.03, 0.018, 0.014), (0, -0.05, Z0 + 0.034), 'k_metal', bev=0.003)
    for sx in (-1, 1):
        p.bx((0.02, 0.05, 0.044), (sx * 0.127, 0.0, Z0), 'k_dmetal', bev=0.004); p.bx((0.004, 0.006, 0.006), (sx * 0.138, -0.012, Z0 + 0.012), 'k_emit_g' if sx > 0 else 'k_emit_r', bev=0)
        p.pipe([(sx * 0.127, 0.022, Z0), (sx * 0.125, 0.09, Z0 - 0.008), (sx * 0.112, 0.128, 0.006)], 0.005, 'k_dmetal', n=5)
    p.pipe([(0.135, 0.0, Z0 - 0.015), (0.14, 0.03, 0.01), (0.11, 0.07, 0.004), (0.06, 0.09, 0.004)], 0.0025, 'k_black', n=4)

def nl_organ(p):   # Unlabeled Organ in a steel dish
    FL = kmat('kx_flesh_wet', (0.42, 0.07, 0.07), rough=0.22); FD = kmat('kx_flesh_dark', (0.22, 0.03, 0.05), rough=0.3); VN = kmat('kx_vein_blue', (0.16, 0.14, 0.3), rough=0.35); BL = kmat('kx_blood_pool', (0.28, 0.02, 0.03), rough=0.1)
    p.sph((0.2, 0.17, 0.22), (0, 0, 0.15), FL, None, seg=12, rot=(0, 12, 0)); p.sph((0.14, 0.13, 0.16), (0.06, -0.01, 0.2), FL, None, seg=10); p.sph((0.12, 0.11, 0.12), (-0.05, 0.02, 0.24), FD, None, seg=8); p.rough(0.008, 16.0)
    p.sweep([((0.02, 0, 0.25), 0.03, 0.03, None), ((0.03, 0.0, 0.32), 0.026, 0.026, None), ((0.06, 0.01, 0.37), 0.022, 0.022, None)], FD, n=7, caps=('round', 0.0)); p.cyl((0.03, 0.03, 0.004), (0.064, 0.011, 0.378), 'k_black', None, seg=6, rot=(0, 25, 0))
    p.sweep([((-0.04, 0.02, 0.28), 0.02, 0.02, None), ((-0.08, 0.03, 0.335), 0.017, 0.017, None)], FL, n=6, caps=('round', 0.0))
    for path in ([(0.0, -0.086, 0.13), (0.03, -0.08, 0.18), (0.07, -0.07, 0.22), (0.1, -0.04, 0.24)], [(-0.02, -0.082, 0.17), (-0.06, -0.06, 0.21), (-0.07, -0.03, 0.26)], [(0.09, -0.03, 0.12), (0.11, 0.0, 0.17), (0.1, 0.03, 0.22)]): p.pipe(path, 0.005, VN, n=4)
    p.lathe([(0.02, 0.0), (0.12, 0.0), (0.146, 0.03), (0.15, 0.052), (0.14, 0.052), (0.116, 0.012), (0.02, 0.012)], (0.01, 0, 0), 'k_metal', seg=14); p.cy(0.22, 0.004, (0.01, 0, 0.016), BL, seg=12)
    p.pipe([(0.06, 0.01, 0.34), (0.13, -0.03, 0.2), (0.15, -0.07, 0.06)], 0.0012, 'k_wood_l', n=3); p.bx((0.05, 0.03, 0.001), (0.15, -0.075, 0.053), 'k_paper', rot=(0, 0, 30), bev=0)

def nl_cube(p):   # Humming Cube
    CU = kmat('kx_cubedark_metal', (0.03, 0.03, 0.06), rough=0.22, metal=0.7); GL = kmat('kx_cube_emit', (0.35, 0.45, 1.0), rough=0.3, emit=(0.25, 0.35, 1.0), estr=2.4); s = 0.36; cz = 0.215; e = s / 2 + 0.0008
    p.bx((s, s, s), (0, 0, cz), CU, bev=0.018)
    pat = [(0, 0.11, 0.228, 0.008), (0, -0.11, 0.228, 0.008), (0.11, 0, 0.008, 0.228), (-0.11, 0, 0.008, 0.228), (0, 0, 0.05, 0.05), (0.06, 0.06, 0.03, 0.006), (-0.06, -0.06, 0.03, 0.006), (0.06, -0.035, 0.006, 0.05), (-0.06, 0.035, 0.006, 0.05)]
    for a, b, w, h in pat:
        for sg in (-1, 1): p.bx((0.004, w, h), (sg * e, a * sg, cz + b), GL, bev=0); p.bx((w, 0.004, h), (a * sg, sg * e, cz + b), GL, bev=0)
        p.bx((w, h, 0.004), (a, b, cz + e), GL, bev=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): p.bx((0.06, 0.06, 0.06), (sx * 0.155, sy * 0.155, cz + sz * 0.155), 'k_dmetal', bev=0.008)
            p.cy(0.04, 0.035, (sx * 0.14, sy * 0.14, 0.0175), 'k_rubber', seg=8)

def nl_map(p):   # Folded Map of Nowhere
    PA = kmat('kx_map_paper', (0.74, 0.66, 0.48), rough=0.9); CF = kmat('kx_coffee', (0.4, 0.28, 0.14), rough=0.9)
    p.bx((0.066, 0.15, 0.0015), (0, 0, 0.004), PA, bev=0); p.bx((0.066, 0.15, 0.0015), (-0.0655, 0, 0.0092), PA, rot=(0, 9, 0), bev=0); p.bx((0.066, 0.15, 0.0015), (0.0655, 0, 0.0092), PA, rot=(0, -9, 0), bev=0)
    for x in (-0.033, 0.033): p.bx((0.0008, 0.15, 0.0004), (x, 0, 0.005), 'k_wood_d', bev=0)
    p.bx((0.05, 0.002, 0.0005), (0, 0.03, 0.0052), 'k_black', rot=(0, 0, 20), bev=0); p.bx((0.002, 0.1, 0.0005), (0.01, 0, 0.0052), 'k_black', rot=(0, 0, -12), bev=0); p.bx((0.03, 0.0015, 0.0005), (-0.012, -0.01, 0.0052), 'k_black', rot=(0, 0, -40), bev=0)
    for a in (45, -45): p.bx((0.016, 0.003, 0.0006), (-0.012, -0.035, 0.0053), 'k_red', rot=(0, 0, a), bev=0)
    p.cy(0.04, 0.0004, (0.014, 0.042, 0.0051), CF, seg=10); p.pipe(hoop((0.014, -0.045, 0.0052), 0.01, 8), 0.0006, 'k_black', n=3)
    p.pipe([(-0.1, 0.02, 0.015), (0, 0.02, 0.0065), (0.1, 0.02, 0.015)], 0.0008, 'k_wood_l', n=3)

def nl_egg(p):   # The Quiet Egg, in a brass cradle
    EG = kmat('kx_eggshell', (0.9, 0.88, 0.8), rough=0.28)
    prof = [(0.004, 0.0), (0.09, 0.012), (0.155, 0.06), (0.195, 0.14), (0.205, 0.22), (0.19, 0.31), (0.15, 0.4), (0.095, 0.47), (0.04, 0.505), (0.004, 0.51)]
    p.lathe(prof, (0, 0, 0.088), EG, seg=18)
    p.pipe(hoop((0, 0, 0.13), 0.172, 14), 0.01, 'k_brass', n=6)
    for a in (90, 210, 330): p.rod((C(a) * 0.172, S_(a) * 0.172, 0.13), (C(a) * 0.2, S_(a) * 0.2, 0.012), 0.01, 'k_brass', n=6); p.sp(0.03, (C(a) * 0.2, S_(a) * 0.2, 0.014), 'k_brass', seg=6)
    p.pipe(hoop((0, 0, 0.05), 0.11, 12), 0.006, 'k_brass', n=5)
    on = lambda a, z, r: (C(a) * r * 1.004, S_(a) * r * 1.004, 0.088 + z)
    p.pipe([on(250, 0.42, 0.137), on(258, 0.36, 0.172), on(250, 0.31, 0.19), on(262, 0.26, 0.2), on(255, 0.2, 0.2035)], 0.0016, 'k_black', n=3); p.pipe([on(258, 0.36, 0.172), on(272, 0.35, 0.176), on(280, 0.31, 0.19)], 0.0014, 'k_black', n=3)

def nl_anchor(p):   # Anchor Fragment: an iron anchor with the top snapped off; the marks cut into it are lit
    IR = kmat('kx_anchor_iron_metal', (0.1, 0.13, 0.11), rough=0.8, metal=0.5); RU = kmat('kx_anchor_emit_rune', (0.3, 1.0, 0.6), rough=0.4, emit=(0.2, 1.0, 0.5), estr=2.0); BA = kmat('kx_barnacle_stone', (0.5, 0.5, 0.44), rough=0.95)
    p.bx((0.12, 0.1, 1.05), (0, 0, 0.75), IR, bev=0.02); p.sph((0.22, 0.18, 0.2), (0, 0, 0.18), IR, None, seg=8)
    p.bx((0.56, 0.4, 0.075), (0.02, 0, 0.0375), 'k_conc', rot=(0, 0, 12), bev=0.012); p.bx((0.2, 0.16, 0.05), (-0.36, 0.1, 0.025), 'k_conc', rot=(0, 0, -30), bev=0.01); p.bx((0.14, 0.12, 0.04), (0.4, -0.12, 0.02), 'k_conc', rot=(0, 0, 50), bev=0.008)   # the slab of floor it came up with
    for sx in (-1, 1):
        p.sweep([((0, 0, 0.16), 0.08, 0.07, None), ((sx * 0.25, 0, 0.13), 0.075, 0.06, None), ((sx * 0.45, 0, 0.3), 0.06, 0.05, None), ((sx * 0.54, 0, 0.52), 0.04, 0.035, None)], IR, n=8)
        p.prism([(sx * 0.42, 0.36), (sx * 0.6, 0.5), (sx * 0.52, 0.72), (sx * 0.38, 0.52)], -0.05, 0.05, IR)
    p.cy(0.07, 0.46, (0, 0, 1.12), IR, axis='y', seg=8)
    for sy in (-1, 1): p.sp(0.1, (0, sy * 0.2, 1.12), IR, seg=8)
    for x, z, a in ((-0.03, 1.29, 20), (0.03, 1.3, -15), (0.0, 1.31, 40)): p.bx((0.05, 0.08, 0.07), (x, 0, z), IR, rot=(0, a, 0), bev=0.006)   # the break
    p.rough(0.012, 10.0)
    p.pipe([(C(a) * 0.06, 0, 1.33 + S_(a) * 0.05) for a in range(0, 361, 30)], 0.014, IR, n=5)
    p.pipe([(0.1 + C(a) * 0.035, S_(a) * 0.05, 1.27) for a in range(0, 361, 36)], 0.013, IR, n=5); p.pipe([(0.13 + C(a) * 0.04, 0.02, 1.2 + S_(a) * 0.05) for a in range(0, 361, 36)], 0.013, IR, n=5)
    for i in range(16): a = i * 53 % 360; p.sp((0.04 + 0.02 * (i % 3), 0.04, 0.03), ((-1) ** i * (0.08 + 0.03 * i), 0.03 * C(a), 0.14 + 0.02 * (i % 4) + (0.02 * i if i > 9 else 0)), BA, seg=5)
    p.bx((0.008, 0.004, 0.62), (0, -0.0525, 0.76), RU, bev=0)
    for i in range(6): p.bx((0.05, 0.004, 0.012), (0, -0.0525, 0.48 + i * 0.11), RU, rot=(0, (-1) ** i * 28, 0), bev=0)
    for sx in (-1, 1): p.bx((0.03, 0.004, 0.012), (sx * 0.5, -0.052, 0.54), RU, rot=(0, sx * 40, 0), bev=0)

def nl_tape(p):   # Whispering Tape: a cassette with a loop of tape pulled out
    CS = kmat('kx_cassette', (0.1, 0.1, 0.105), rough=0.45)
    p.bx((0.105, 0.066, 0.012), (0, 0, 0.006), CS, bev=0.002); p.bx((0.07, 0.016, 0.014), (0, -0.025, 0.007), CS, bev=0.001)
    p.bx((0.088, 0.036, 0.0006), (0, 0.008, 0.0123), 'k_paper', bev=0); p.bx((0.088, 0.005, 0.0004), (0, -0.004, 0.0127), 'k_red', bev=0); p.bx((0.05, 0.003, 0.0003), (-0.012, 0.018, 0.0128), 'k_black', rot=(0, 0, 3), bev=0)
    p.bx((0.05, 0.014, 0.0007), (0, 0.005, 0.0127), 'k_black', bev=0)
    for sx in (-1, 1): p.cy(0.013, 0.0136, (sx * 0.02, 0.005, 0.0068), 'k_white', seg=8); p.cy(0.006, 0.014, (sx * 0.02, 0.005, 0.0068), 'k_black', seg=6)
    for x, y in ((-0.047, 0.028), (0.047, 0.028), (-0.047, -0.028), (0.047, -0.028), (0, -0.012)): p.cy(0.004, 0.0125, (x, y, 0.0063), 'k_chrome', seg=5)
    p.sweep([((-0.02, -0.034, 0.006), 0.0003, 0.002, None), ((-0.032, -0.058, 0.004), 0.0003, 0.002, None), ((0.0, -0.075, 0.003), 0.0003, 0.002, None), ((0.03, -0.058, 0.004), 0.0003, 0.002, None), ((0.02, -0.034, 0.006), 0.0003, 0.002, None)], FILM(), n=4, caps=(None, None))

def nl_camera_w(p):   # The Watcher's Camera: a bellows press camera with a flash gun. There is a red point deep in the lens.
    LE = LEATH()
    p.bx((0.2, 0.1, 0.16), (-0.03, 0.02, 0.08), LE, bev=0.008); p.bx((0.204, 0.104, 0.01), (-0.03, 0.02, 0.156), 'k_chrome', bev=0.002); p.bx((0.204, 0.104, 0.008), (-0.03, 0.02, 0.004), 'k_chrome', bev=0.002)
    for i in range(5): p.bx((0.13 - i * 0.014, 0.02, 0.12 - i * 0.014), (-0.03, -0.04 - i * 0.02, 0.085), 'k_black' if i % 2 else LE, bev=0)
    p.bx((0.12, 0.14, 0.006), (-0.03, -0.09, 0.012), 'k_metal', bev=0); p.bx((0.09, 0.012, 0.09), (-0.03, -0.146, 0.085), 'k_dmetal', bev=0.003)
    p.cy(0.07, 0.04, (-0.03, -0.17, 0.085), 'k_brass', axis='y', seg=14); p.cy(0.056, 0.03, (-0.03, -0.19, 0.085), 'k_dmetal', axis='y', seg=14); p.cy(0.044, 0.002, (-0.03, -0.2045, 0.085), 'k_glass', axis='y', seg=12); p.sp((0.014, 0.004, 0.014), (-0.03, -0.2035, 0.085), 'k_emit_r', seg=6)
    p.cy(0.03, 0.16, (0.11, 0.02, 0.08), 'k_chrome', seg=8); p.cyl((0.09, 0.09, 0.03), (0.11, 0.0, 0.155), 'k_chrome', None, seg=12, rot=(-90, 0, 0), r2=0.35); p.sp(0.03, (0.11, -0.01, 0.155), 'k_white', seg=6)
    p.bx((0.03, 0.02, 0.012), (0.085, 0.02, 0.06), 'k_dmetal', bev=0)
    p.pipe([(-0.07, 0.02, 0.16), (-0.07, 0.02, 0.2), (0.01, 0.02, 0.2), (0.01, 0.02, 0.16)], 0.003, 'k_chrome', n=4)
    p.pipe([(-0.132, 0.02, 0.12), (-0.148, 0.04, 0.05), (-0.13, 0.065, 0.004), (-0.06, 0.068, 0.004)], 0.004, 'k_black', n=5)

def nl_mask(p):   # Laughing Mask
    MW = kmat('kx_mask_porcelain', (0.88, 0.86, 0.8), rough=0.25)
    p.sph((0.2, 0.11, 0.27), (0, 0, 0.14), MW, None, seg=14); p.sph((0.17, 0.04, 0.23), (0, 0.04, 0.14), 'k_black', None, seg=10); p.sph((0.024, 0.022, 0.034), (0, -0.057, 0.142), MW, None, seg=6)
    for sx in (-1, 1):
        p.sweep([(q, 0.004, 0.009, None) for q in arc(sx * 0.045, 0.158, 0.028, 20, 160, 6, y=-0.048)], 'k_black', n=4)
        p.cyl((0.036, 0.036, 0.002), (sx * 0.066, -0.039, 0.122), 'k_red', None, seg=8, rot=(90, 0, -sx * 28))
        p.sweep([((sx * 0.098, 0.0, 0.15), 0.001, 0.01, None), ((sx * 0.11, 0.02, 0.07), 0.001, 0.01, None), ((sx * 0.09, 0.045, 0.004), 0.008, 0.001, None)], 'k_fab_red', n=4, caps=(None, None))
    g = arc(0, 0.135, 0.062, 200, 340, 8, y=-0.045)
    p.sweep([(q, 0.004, 0.006 + 0.01 * math.sin(math.pi * i / 8), None) for i, q in enumerate(g)], 'k_black', n=4)
    for i in range(1, 8): p.bx((0.011, 0.004, 0.01), (g[i][0], -0.0495, g[i][2] + 0.005), MW, bev=0)
    p.bx((0.002, 0.004, 0.07), (0.03, -0.044, 0.235), 'k_black', rot=(0, 20, 0), bev=0); p.bx((0.002, 0.004, 0.04), (0.046, -0.04, 0.2), 'k_black', rot=(0, -25, 0), bev=0)

def nl_phone_b(p):   # The Black Phone: a rotary desk set, cord cut
    BK = kmat('kx_bakelite', (0.025, 0.025, 0.028), rough=0.2); c25, s25 = C(25), S_(25)
    p.extrude([(-0.1, 0.0), (0.1, 0.0), (0.085, 0.075), (0.02, 0.095), (-0.075, 0.05)], -0.11, 0.11, BK)
    p.cyl((0.1, 0.1, 0.01), (0, -0.032, 0.078), 'k_chrome', None, seg=14, rot=(25, 0, 0)); p.cyl((0.086, 0.086, 0.006), (0, -0.0355, 0.0855), BK, None, seg=14, rot=(25, 0, 0)); p.cyl((0.03, 0.03, 0.007), (0, -0.0365, 0.0875), 'k_paper', None, seg=8, rot=(25, 0, 0))
    for i in range(10): a = 300 - i * 30; p.cyl((0.012, 0.012, 0.008), (C(a) * 0.031, -0.036 + S_(a) * 0.031 * c25, 0.087 + S_(a) * 0.031 * s25), 'k_chrome', None, seg=6, rot=(25, 0, 0))
    for sx in (-1, 1): p.bx((0.03, 0.04, 0.04), (sx * 0.07, 0.05, 0.105), BK, bev=0.006); p.cyl((0.058, 0.058, 0.035), (sx * 0.092, 0.05, 0.132), BK, None, seg=10); p.sph((0.058, 0.058, 0.03), (sx * 0.092, 0.05, 0.15), BK, None, seg=8)
    p.cy(0.03, 0.17, (0, 0.05, 0.152), BK, axis='x', seg=8)
    p.pipe([(-0.105 + 0.005 * i / 39 + C(i * 60) * 0.008, 0.06 + 0.04 * i / 39, 0.118 - 0.105 * i / 39 + S_(i * 60) * 0.008) for i in range(40)], 0.0025, BK, n=4)

def nl_photo(p):   # Empty Photo: an instant print with nothing on it yet
    PB = kmat('kx_photo_blank', (0.6, 0.6, 0.58), rough=0.15); PS = kmat('kx_photo_shadow', (0.42, 0.42, 0.42), rough=0.2)
    p.bx((0.088, 0.107, 0.0012), (0, 0, 0.0022), 'k_white', rot=(2, 0, 0), bev=0); p.bx((0.076, 0.076, 0.0005), (0, 0.01, 0.0034), PB, rot=(2, 0, 0), bev=0)
    p.sph((0.02, 0.03, 0.0004), (0.005, 0.012, 0.0039), PS, None, seg=6); p.bx((0.02, 0.02, 0.001), (0.036, -0.046, 0.005), 'k_white', rot=(20, -20, 0), bev=0); p.bx((0.04, 0.003, 0.0003), (-0.01, -0.04, 0.0034), 'k_black', rot=(0, 0, 4), bev=0)

def nl_key(p):   # The Red Key
    RK = kmat('kx_redkey_metal', (0.6, 0.05, 0.05), rough=0.35, metal=0.7)
    p.pipe(hoop((0, 0, 0.006), 0.024, 12), 0.005, RK, n=6); p.bx((0.04, 0.004, 0.004), (0, 0, 0.006), RK, bev=0); p.bx((0.004, 0.04, 0.004), (0, 0, 0.006), RK, bev=0)
    p.cy(0.016, 0.008, (0.03, 0, 0.006), RK, axis='x', seg=8); p.rod((0.024, 0, 0.006), (0.118, 0, 0.006), 0.0045, RK, n=8); p.cy(0.012, 0.006, (0.09, 0, 0.006), RK, axis='x', seg=8)
    p.bx((0.022, 0.02, 0.005), (0.105, -0.012, 0.006), RK, bev=0.001); p.bx((0.006, 0.009, 0.0052), (0.102, -0.0185, 0.006), 'k_black', bev=0); p.bx((0.004, 0.006, 0.0052), (0.111, -0.012, 0.006), 'k_black', bev=0)
    p.pipe([(-0.02, 0.012, 0.006), (-0.03, 0.03, 0.004), (-0.02, 0.045, 0.003)], 0.0012, 'k_black', n=3); p.bx((0.03, 0.018, 0.0008), (-0.012, 0.052, 0.002), 'k_paper', rot=(0, 0, 30), bev=0)

def nl_tag(p):   # Researcher's Tag: two stamped plates on a ball chain
    for i, (x, y, a) in enumerate(((0, 0, 12), (0.012, 0.02, -25))):
        p.bx((0.03, 0.05, 0.0016), (x, y, 0.001 + i * 0.0018), 'k_metal', rot=(0, 0, a), bev=0.0006)
        for j in range(3): p.bx((0.02, 0.003, 0.0004), (x, y - 0.012 + j * 0.008, 0.002 + i * 0.0018), 'k_dmetal', rot=(0, 0, a), bev=0)
    for i in range(22): a = i * 16.4; p.sp(0.0045, (0.012 + C(a) * 0.03 * (1 + 0.2 * S_(a * 2)), 0.055 + S_(a) * 0.035, 0.0025), 'k_chrome', seg=4)

def nl_generic(p):   # an unmarked parcel
    CB = kmat('kx_card', (0.45, 0.36, 0.24), rough=0.9); TP = kmat('kx_tape', (0.72, 0.68, 0.5), rough=0.6); WT = kmat('kx_card_wet', (0.3, 0.24, 0.16), rough=0.95)
    p.bx((0.28, 0.24, 0.2), (0, 0, 0.1), CB, bev=0.006); p.bx((0.283, 0.243, 0.04), (0, 0, 0.021), WT, bev=0)
    p.bx((0.05, 0.244, 0.001), (0, 0, 0.2005), TP, bev=0); p.bx((0.284, 0.003, 0.0008), (0, 0, 0.2008), 'k_wood_d', bev=0)
    for sy in (-1, 1): p.bx((0.05, 0.001, 0.07), (0, sy * 0.1206, 0.166), TP, bev=0)
    p.bx((0.1, 0.001, 0.06), (-0.07, -0.1207, 0.1), 'k_paper', bev=0)
    for i in range(3): p.bx((0.07 - i * 0.012, 0.0006, 0.005), (-0.07, -0.1212, 0.115 - i * 0.012), 'k_black', bev=0)
    p.bx((0.11, 0.001, 0.026), (0.07, -0.1207, 0.07), 'k_red', rot=(0, -8, 0), bev=0)
    p.pipe([(-0.142, 0.05, 0.0), (-0.142, 0.05, 0.202), (0.142, 0.05, 0.202), (0.142, 0.05, 0.0)], 0.002, 'k_wood_l', n=4); p.pipe([(0.06, -0.122, 0.0), (0.06, -0.122, 0.202), (0.06, 0.122, 0.202), (0.06, 0.122, 0.0)], 0.002, 'k_wood_l', n=4)
    p.sp((0.012, 0.012, 0.008), (0.06, 0.05, 0.204), 'k_wood_l', seg=5)

PIECES = [('nl_coil', nl_coil), ('nl_painting', nl_painting), ('nl_cryo', nl_cryo), ('nl_meteorite', nl_meteorite), ('nl_visor', nl_visor), ('nl_organ', nl_organ), ('nl_cube', nl_cube), ('nl_map', nl_map), ('nl_egg', nl_egg),
          ('nl_anchor', nl_anchor), ('nl_tape', nl_tape), ('nl_camera_w', nl_camera_w), ('nl_mask', nl_mask), ('nl_phone_b', nl_phone_b), ('nl_photo', nl_photo), ('nl_key', nl_key), ('nl_tag', nl_tag), ('nl_generic', nl_generic)]
