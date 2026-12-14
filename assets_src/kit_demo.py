# worked example for kit_lib: one piece of furniture. FRONT faces -Y, BACK (+Y) goes against the wall, origin = footprint centre on the floor.
from kit_lib import *
FOOT = {'workbench': (1.8, 0.75, 0.95)}          # name: (width X, depth Y, height the player can stand on / collide with)

def workbench(p):
    # frame: four steel legs, stretchers, a thick scarred wooden top with an overhang
    for sx in (-1, 1):
        for sy in (-1, 1): p.bx((0.06, 0.06, 0.86), (sx * 0.82, sy * 0.3, 0.43), 'k_dmetal', bev=0.004)
        p.bx((0.04, 0.56, 0.04), (sx * 0.82, 0, 0.2), 'k_dmetal', bev=0)
    p.bx((1.6, 0.04, 0.04), (0, 0.3, 0.2), 'k_dmetal', bev=0)
    p.bx((1.8, 0.75, 0.07), (0, 0, 0.895), 'k_wood', bev=0.012)
    for i in range(5): p.bx((0.34, 0.752, 0.004), (-0.72 + i * 0.36, 0, 0.932), 'k_wood_d' if i % 2 else 'k_wood', bev=0)     # plank lines
    p.bx((1.68, 0.5, 0.02), (0, 0.05, 0.3), 'k_metal', bev=0)                                                              # lower shelf
    # drawer unit under the top, with handles
    p.bx((0.5, 0.6, 0.5), (0.5, 0, 0.6), 'k_metal', bev=0.006)
    for i in range(3):
        p.bx((0.44, 0.012, 0.13), (0.5, -0.306, 0.45 + i * 0.155), 'k_dmetal', bev=0.003); p.rod((0.42, -0.325, 0.45 + i * 0.155), (0.58, -0.325, 0.45 + i * 0.155), 0.008, 'k_chrome', n=6)
    # vice bolted to the front edge
    p.bx((0.16, 0.2, 0.08), (-0.6, -0.24, 0.97), 'k_rust', bev=0.01); p.bx((0.14, 0.04, 0.1), (-0.6, -0.36, 0.99), 'k_rust', bev=0.008)
    p.rod((-0.6, -0.4, 0.97), (-0.6, -0.3, 0.97), 0.014, 'k_metal'); p.rod((-0.68, -0.4, 0.97), (-0.52, -0.4, 0.97), 0.008, 'k_metal', n=6)
    # things left on it: a toolbox, a coffee mug, loose papers, a desk lamp with a lit bulb
    p.bx((0.4, 0.2, 0.16), (0.1, 0.18, 1.01), 'k_red', bev=0.012); p.pipe([(-0.05, 0.18, 1.1), (-0.05, 0.18, 1.16), (0.25, 0.18, 1.16), (0.25, 0.18, 1.1)], 0.009, 'k_dmetal', n=6)
    p.lathe([(0.03, 0), (0.035, 0.08), (0.03, 0.085)], (-0.25, -0.1, 0.93), 'k_white', seg=10)
    for i, (x, y, r) in enumerate([(0.45, -0.15, 12), (0.52, -0.1, -20), (0.4, -0.05, 40)]): p.bx((0.21, 0.3, 0.002), (x, y, 0.933 + i * 0.002), 'k_paper', rot=(0, 0, r), bev=0)
    p.cy(0.14, 0.02, (-0.78, 0.25, 0.94), 'k_dmetal'); p.pipe([(-0.78, 0.25, 0.94), (-0.78, 0.25, 1.25), (-0.6, 0.1, 1.38)], 0.012, 'k_dmetal', n=6)
    p.lathe([(0.03, 0.0), (0.09, -0.1)], (-0.6, 0.1, 1.4), 'k_green', seg=10); p.sp(0.05, (-0.6, 0.1, 1.33), 'k_emit_w', seg=8)

PIECES = [('workbench', workbench)]
