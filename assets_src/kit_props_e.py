# DEAD AIR level kit, module E: the rest of the 2025 props rebuilt (np_<old name>, same origins and outer sizes), the breaker
# cabinet for the BREAKERS job, and THE OPERATOR (nc_operator), a monster that is a standing figure and is never animated.
# Front faces -Y. np_lamp hangs from its origin (the ceiling); its tubes must be the material named exactly 'p_tube'
# because the game finds it by that name to switch the light on and off.
import bpy, math
from kit_lib import *
C = lambda a: math.cos(math.radians(a)); S_ = lambda a: math.sin(math.radians(a))
def hoop(c, r, n=10, plane='xy'):
    out = []
    for i in range(n + 1):
        a = 360.0 * i / n
        out.append((c[0] + C(a) * r, c[1] + S_(a) * r, c[2]) if plane == 'xy' else (c[0] + C(a) * r, c[1], c[2] + S_(a) * r) if plane == 'xz' else (c[0], c[1] + C(a) * r, c[2] + S_(a) * r))
    return out
def rawmat(name, color, rough=0.5, emit=None, estr=1.0):
    """a material whose name the game depends on (kmat only allows k_ slots and kx_ names)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (emit[0], emit[1], emit[2], 1); b.inputs['Emission Strength'].default_value = estr
    m.diffuse_color = (color[0], color[1], color[2], 1); return m
FOOT = {'np_desk': (1.6, 0.8, 1.2), 'np_shelf': (1.2, 0.5, 2.0), 'np_cart': (0.82, 0.64, 1.17), 'np_pallet': (1.2, 1.0, 0.53), 'np_terminal': (0.63, 0.76, 1.34)}
CARD = lambda: kmat('kx_card', (0.45, 0.36, 0.24), rough=0.9)

def np_lamp(p):
    EN = kmat('kx_lamp_enamel', (0.62, 0.64, 0.6), rough=0.4); TB = rawmat('p_tube', (1.0, 0.96, 0.86), 0.3, (1.0, 0.95, 0.85), 2.0)
    p.bx((1.2, 0.2, 0.05), (0, 0, -0.045), EN, bev=0.008); p.prism([(-0.6, -0.07), (0.6, -0.07), (0.6, -0.1), (-0.6, -0.1)], -0.115, 0.115, EN)
    for sy in (-1, 1):
        p.cy(0.036, 1.1, (0, sy * 0.05, -0.125), TB, axis='x', seg=8)
        for sx in (-1, 1): p.bx((0.03, 0.05, 0.05), (sx * 0.565, sy * 0.05, -0.115), 'k_dmetal', bev=0)
    for sx in (-1, 1): p.rod((sx * 0.44, 0, -0.02), (sx * 0.44, 0, 0.3), 0.008, 'k_dmetal', n=5); p.bx((0.06, 0.06, 0.02), (sx * 0.44, 0, 0.29), 'k_dmetal', bev=0)
    p.pipe([(0.2, 0.0, -0.02), (0.2, 0.03, 0.12), (0.32, 0.06, 0.3)], 0.007, 'k_black', n=4)
    for i in range(4): p.pipe([(-0.42 + i * 0.28, -0.1, -0.09), (-0.42 + i * 0.28, -0.1, -0.15), (-0.42 + i * 0.28, 0.1, -0.15), (-0.42 + i * 0.28, 0.1, -0.09)], 0.004, 'k_dmetal', n=4)   # wire guard

def np_lamp_emergency(p):
    RD = kmat('kx_emergency_light', (1.0, 0.12, 0.06), rough=0.3, emit=(1.0, 0.1, 0.04), estr=2.4)
    p.bx((0.24, 0.16, 0.04), (0, 0, -0.02), 'k_dmetal', bev=0.006); p.sp((0.18, 0.13, 0.15), (0, 0, -0.105), RD, seg=10); p.cy(0.2, 0.02, (0, 0, -0.05), 'k_dmetal', seg=10)
    for a in (0, 60, 120): p.pipe([(C(a) * 0.1, S_(a) * 0.075, -0.05), (C(a) * 0.1, S_(a) * 0.075, -0.15), (0, 0, -0.2), (-C(a) * 0.1, -S_(a) * 0.075, -0.15), (-C(a) * 0.1, -S_(a) * 0.075, -0.05)], 0.004, 'k_dmetal', n=4)
    p.pipe([(0.12, 0, -0.02), (0.15, 0.04, -0.01), (0.15, 0.1, -0.005)], 0.006, 'k_dmetal', n=4)

def np_desk(p):   # steel tanker desk, a dead monitor, a drawer left open
    G = kmat('kx_desk_metal', (0.3, 0.33, 0.31), rough=0.5, metal=0.4); TOP = kmat('kx_desk_top', (0.22, 0.2, 0.17), rough=0.55)
    p.bx((1.6, 0.8, 0.045), (0, 0, 0.7375), TOP, bev=0.01); p.bx((1.6, 0.8, 0.012), (0, 0, 0.709), 'k_chrome', bev=0)
    p.bx((0.44, 0.72, 0.62), (0.54, 0, 0.39), G, bev=0.008); p.bx((0.04, 0.72, 0.7), (-0.76, 0, 0.35), G, bev=0); p.bx((1.08, 0.02, 0.4), (-0.22, 0.32, 0.5), G, bev=0)
    for i in range(3):
        out = 0.1 if i == 1 else 0.0; z = 0.57 - i * 0.185
        p.bx((0.4, 0.016, 0.17), (0.54, -0.368 - out, z), G, bev=0.004); p.bx((0.16, 0.014, 0.02), (0.54, -0.385 - out, z + 0.03), 'k_chrome', bev=0)
        if out: p.bx((0.38, out, 0.012), (0.54, -0.36 - out / 2, z - 0.07), 'k_dmetal', bev=0); p.bx((0.3, 0.08, 0.05), (0.54, -0.41, z - 0.03), 'k_paper', bev=0)
    for x, y in ((-0.76, -0.36), (-0.76, 0.36), (0.54, -0.33), (0.54, 0.33)): p.cy(0.05, 0.08, (x, y, 0.04), 'k_dmetal', seg=6)
    p.bx((0.42, 0.4, 0.36), (-0.3, 0.12, 0.98), 'k_white', bev=0.02); p.bx((0.34, 0.01, 0.27), (-0.3, -0.083, 0.99), 'k_black', bev=0.01); p.bx((0.3, 0.3, 0.05), (-0.3, 0.12, 0.785), 'k_white', bev=0.008)   # dead monitor
    p.bx((0.012, 0.006, 0.012), (-0.14, -0.084, 0.83), 'k_emit_g', bev=0); p.bx((0.44, 0.16, 0.025), (-0.3, -0.24, 0.773), 'k_white', rot=(4, 0, 0), bev=0.004)
    for i in range(4): p.bx((0.38, 0.022, 0.006), (-0.3, -0.29 + i * 0.033, 0.789), 'k_dmetal', rot=(4, 0, 0), bev=0)
    p.lathe([(0.04, 0), (0.045, 0.09), (0.04, 0.095)], (0.2, -0.2, 0.76), 'k_white', seg=8)
    for i, (x, y, a) in enumerate(((0.45, -0.1, 14), (0.52, -0.02, -22), (0.38, 0.05, 40))): p.bx((0.21, 0.297, 0.002), (x, y, 0.762 + i * 0.002), 'k_paper', rot=(0, 0, a), bev=0)
    p.cy(0.13, 0.02, (0.62, 0.26, 0.77), 'k_dmetal', seg=10); p.pipe([(0.62, 0.26, 0.77), (0.62, 0.26, 1.02), (0.5, 0.1, 1.14)], 0.01, 'k_dmetal', n=5); p.lathe([(0.03, 0.0), (0.085, -0.09)], (0.5, 0.1, 1.16), 'k_green', seg=8)   # desk lamp

def np_shelf(p):   # slotted-angle rack
    for sx in (-1, 1):
        for sy in (-1, 1): p.bx((0.035, 0.035, 2.0), (sx * 0.58, sy * 0.23, 1.0), 'k_dmetal', bev=0)
        p.rod((sx * 0.58, -0.23, 0.1), (sx * 0.58, 0.23, 0.6), 0.008, 'k_dmetal', n=4); p.rod((sx * 0.58, -0.23, 1.1), (sx * 0.58, 0.23, 1.6), 0.008, 'k_dmetal', n=4)
    for z in (0.12, 0.58, 1.04, 1.5, 1.96): p.bx((1.18, 0.48, 0.03), (0, 0, z), 'k_metal', bev=0)
    p.rod((-0.58, 0.23, 0.12), (0.58, 0.23, 1.04), 0.008, 'k_dmetal', n=4); p.rod((0.58, 0.23, 0.12), (-0.58, 0.23, 1.04), 0.008, 'k_dmetal', n=4)
    p.bx((0.4, 0.34, 0.3), (-0.34, 0, 0.285), CARD(), bev=0.006); p.bx((0.34, 0.3, 0.22), (0.26, 0.02, 0.245), CARD(), rot=(0, 0, 8), bev=0.006); p.bx((0.36, 0.01, 0.05), (-0.34, -0.172, 0.33), kmat('kx_tape', (0.72, 0.68, 0.5), rough=0.6), bev=0)
    for i in range(6): p.bx((0.05, 0.26, 0.3), (-0.5 + i * 0.056, 0, 0.745), 'k_fab_blue' if i % 3 == 0 else 'k_fab_grey' if i % 3 == 1 else 'k_leather', rot=(0, 3 if i == 5 else 0, 0), bev=0.003)   # binders
    p.bx((0.36, 0.22, 0.16), (0.3, -0.02, 0.675), 'k_red', bev=0.012); p.pipe([(0.16, -0.02, 0.76), (0.16, -0.02, 0.81), (0.44, -0.02, 0.81), (0.44, -0.02, 0.76)], 0.008, 'k_dmetal', n=5)
    for i in range(4): p.cy(0.1, 0.16, (-0.42 + i * 0.13, 0.02, 1.135), 'k_glass', seg=8); p.cy(0.105, 0.02, (-0.42 + i * 0.13, 0.02, 1.225), 'k_metal', seg=8)
    for i in range(3): p.pipe(hoop((0.34, 0, 1.075 + i * 0.022), 0.13 - i * 0.008, 10), 0.012, 'k_black', n=4)
    p.bx((0.5, 0.36, 0.2), (-0.2, 0, 1.615), CARD(), bev=0.006); p.cy(0.16, 0.24, (0.35, 0, 1.635), 'k_metal', seg=10); p.bx((0.3, 0.2, 0.1), (0.0, 0.0, 2.025), 'k_dmetal', rot=(0, 0, 12), bev=0.008)

def np_barrel(p):
    OL = kmat('kx_barrel_paint', (0.16, 0.2, 0.26), rough=0.55, metal=0.4)
    p.lathe([(0.29, 0.0), (0.3, 0.02), (0.3, 0.3), (0.312, 0.31), (0.312, 0.33), (0.3, 0.34), (0.3, 0.6), (0.312, 0.61), (0.312, 0.63), (0.3, 0.64), (0.3, 0.92), (0.29, 0.94)], (0, 0, 0), OL, seg=16)
    p.cy(0.57, 0.012, (0, 0, 0.925), 'k_dmetal', seg=16); p.cy(0.07, 0.03, (0.16, 0.05, 0.94), 'k_metal', seg=8); p.cy(0.04, 0.02, (-0.17, -0.08, 0.937), 'k_metal', seg=6)
    p.lathe([(0.302, 0.0), (0.302, 0.1)], (0, 0, 0.0), 'k_rust', seg=16); p.lathe([(0.302, 0.0), (0.302, 0.05)], (0, 0, 0.88), 'k_rust', seg=16)
    for i in range(5):
        a = -112 + i * 11; p.bx((0.06, 0.004, 0.16), (C(a) * 0.3015, S_(a) * 0.3015, 0.47), 'k_yellow' if i % 2 == 0 else 'k_black', rot=(0, 0, a + 90), bev=0)
    p.sph((0.012, 0.1, 0.3), (0.303, 0.02, 0.5), 'k_black', None, seg=6)   # something has run down the side

def np_cart(p):
    T = 'k_chrome'
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p.rod((sx * 0.36, sy * 0.28, 0.12), (sx * 0.36, sy * 0.28, 0.86), 0.012, T, n=6); p.cy(0.08, 0.035, (sx * 0.36, sy * 0.28, 0.045), 'k_rubber', axis='y', seg=8); p.bx((0.03, 0.05, 0.06), (sx * 0.36, sy * 0.28, 0.1), 'k_dmetal', bev=0)
    for z in (0.22, 0.84):
        p.bx((0.76, 0.6, 0.02), (0, 0, z), 'k_metal', bev=0)
        for sy in (-1, 1): p.bx((0.76, 0.012, 0.05), (0, sy * 0.3, z + 0.03), 'k_metal', bev=0)
        for sx in (-1, 1): p.bx((0.012, 0.6, 0.05), (sx * 0.38, 0, z + 0.03), 'k_metal', bev=0)
    p.pipe([(0.37, -0.28, 0.86), (0.42, -0.28, 1.05), (0.42, 0.28, 1.05), (0.37, 0.28, 0.86)], 0.012, T, n=6)
    p.lathe([(0.1, 0.0), (0.13, 0.22), (0.135, 0.23)], (-0.18, 0.05, 0.85), 'k_yellow', seg=10); p.pipe([(-0.3, 0.05, 1.07), (-0.18, 0.05, 1.17), (-0.06, 0.05, 1.07)], 0.006, 'k_dmetal', n=4)   # bucket
    for i in range(3): p.cy(0.06, 0.2, (0.12 + i * 0.08, -0.14, 0.95), 'k_white' if i != 1 else 'k_blue', seg=8); p.cy(0.03, 0.04, (0.12 + i * 0.08, -0.14, 1.07), 'k_red', seg=6)
    p.sph((0.26, 0.18, 0.05), (0.14, 0.14, 0.872), 'k_fab_grey', None, seg=6); p.bx((0.3, 0.22, 0.14), (-0.1, 0, 0.3), CARD(), bev=0.006); p.cy(0.14, 0.18, (0.22, 0.04, 0.32), 'k_dmetal', seg=8)

def np_pallet(p):
    for y in (-0.44, 0.0, 0.44): p.bx((1.2, 0.1, 0.09), (0, y, 0.045), 'k_wood', bev=0)
    for i in range(7): p.bx((0.145, 1.0, 0.022), (-0.525 + i * 0.175, 0, 0.101), 'k_wood_l' if i % 2 else 'k_wood', bev=0)
    for i in range(3): p.bx((0.1, 1.0, 0.018), (-0.5 + i * 0.5, 0, 0.009), 'k_wood', bev=0)
    p.bx((0.56, 0.44, 0.3), (-0.26, -0.2, 0.262), CARD(), bev=0.008); p.bx((0.5, 0.4, 0.26), (0.3, 0.18, 0.242), CARD(), rot=(0, 0, 9), bev=0.008); p.bx((0.4, 0.34, 0.12), (-0.24, -0.2, 0.47), CARD(), rot=(0, 0, -6), bev=0.006)
    T = kmat('kx_tape', (0.72, 0.68, 0.5), rough=0.6)
    p.bx((0.06, 0.444, 0.001), (-0.26, -0.2, 0.413), T, bev=0); p.bx((0.06, 0.404, 0.001), (0.3, 0.18, 0.373), T, rot=(0, 0, 9), bev=0)
    p.bx((0.02, 1.02, 0.004), (-0.26, 0, 0.114), 'k_dmetal', bev=0); p.bx((0.14, 0.002, 0.08), (-0.4, -0.421, 0.3), 'k_paper', bev=0)

def np_tank(p):   # pressure vessel on legs, piped off to +X
    PT = kmat('kx_tank_paint', (0.3, 0.42, 0.4), rough=0.5, metal=0.4)
    p.lathe([(0.02, 0.36), (0.3, 0.4), (0.44, 0.5), (0.5, 0.66), (0.5, 1.72), (0.44, 1.9), (0.3, 2.02), (0.1, 2.08), (0.02, 2.09)], (0, 0, 0), PT, seg=18)
    for z in (0.72, 1.2, 1.66): p.lathe([(0.508, 0.0), (0.508, 0.05)], (0, 0, z), 'k_dmetal', seg=18)
    for a in (45, 135, 225, 315): p.bx((0.08, 0.08, 0.5), (C(a) * 0.4, S_(a) * 0.4, 0.25), 'k_dmetal', rot=(0, 0, a), bev=0); p.bx((0.16, 0.16, 0.02), (C(a) * 0.4, S_(a) * 0.4, 0.01), 'k_dmetal', rot=(0, 0, a), bev=0)
    p.pipe([(0.48, 0, 1.3), (0.72, 0, 1.3), (0.72, 0, 0.3), (1.0, 0, 0.3)], 0.045, 'k_rust', n=8); p.cy(0.13, 0.03, (0.6, 0, 1.3), 'k_dmetal', axis='x', seg=8); p.cy(0.13, 0.03, (0.72, 0, 0.75), 'k_dmetal', seg=8)
    p.pipe(hoop((0.72, -0.11, 0.9), 0.09, 10, 'xz'), 0.012, 'k_red', n=5); p.rod((0.72, 0, 0.9), (0.72, -0.11, 0.9), 0.012, 'k_dmetal', n=4)
    for a in (0, 90): p.rod((0.72 - C(a) * 0.09, -0.11, 0.9 - S_(a) * 0.09), (0.72 + C(a) * 0.09, -0.11, 0.9 + S_(a) * 0.09), 0.006, 'k_red', n=4)
    p.cy(0.16, 0.05, (0, -0.52, 1.45), 'k_chrome', axis='y', seg=12); p.cy(0.13, 0.01, (0, -0.546, 1.45), 'k_white', axis='y', seg=12); p.bx((0.006, 0.004, 0.05), (0.015, -0.553, 1.465), 'k_red', rot=(0, -35, 0), bev=0)
    p.bx((0.2, 0.004, 0.2), (0.0, -0.507, 1.0), 'k_yellow', rot=(0, 45, 0), bev=0); p.bx((0.03, 0.006, 0.09), (0, -0.509, 1.02), 'k_black', bev=0); p.bx((0.03, 0.006, 0.03), (0, -0.509, 0.94), 'k_black', bev=0)
    for i in range(5): p.pipe([(-0.18, -0.47, 0.75 + i * 0.22), (-0.18, -0.56, 0.75 + i * 0.22), (-0.42, -0.36, 0.75 + i * 0.22), (-0.34, -0.37, 0.75 + i * 0.22)], 0.008, 'k_metal', n=4)   # rungs
    p.cy(0.09, 0.1, (0, 0, 2.12), 'k_dmetal', seg=8); p.cy(0.14, 0.02, (0, 0, 2.09), 'k_dmetal', seg=8)
    for a, h in ((200, 0.5), (250, 0.3), (140, 0.4)): p.sph((0.05, 0.02, h), (C(a) * 0.498, S_(a) * 0.498, 0.95), 'k_rust', None, seg=5, rot=(0, 0, a + 90))

def np_generator(p):   # skid genset: engine, alternator, tank on top, control panel on the front
    Y = kmat('kx_gen_paint', (0.62, 0.5, 0.12), rough=0.55, metal=0.3)
    for sy in (-1, 1): p.bx((1.6, 0.08, 0.1), (0.1, sy * 0.36, 0.06), 'k_dmetal', bev=0)
    for x in (-0.6, 0.1, 0.8): p.bx((0.08, 0.8, 0.06), (x, 0, 0.04), 'k_dmetal', bev=0)
    p.bx((0.7, 0.56, 0.6), (-0.3, 0, 0.42), 'k_dmetal', bev=0.02)                                                           # engine block
    for i in range(4): p.bx((0.1, 0.6, 0.22), (-0.54 + i * 0.16, 0, 0.78), 'k_metal', bev=0.01); p.cy(0.05, 0.08, (-0.54 + i * 0.16, 0.12, 0.92), 'k_white', seg=6)
    p.cy(0.52, 0.56, (0.5, 0, 0.42), Y, axis='x', seg=14); p.cy(0.3, 0.12, (0.84, 0, 0.42), 'k_dmetal', axis='x', seg=10)   # alternator
    p.bx((0.12, 0.74, 0.74), (-0.69, 0, 0.5), 'k_black', bev=0.01)                                                          # radiator
    for i in range(9): p.bx((0.02, 0.66, 0.012), (-0.752, 0, 0.2 + i * 0.075), 'k_metal', bev=0)
    p.bx((0.9, 0.56, 0.2), (-0.12, 0, 1.04), Y, bev=0.03); p.cy(0.08, 0.05, (-0.4, 0.1, 1.16), 'k_dmetal', seg=8); p.bx((0.2, 0.004, 0.08), (0.0, -0.283, 1.04), 'k_black', bev=0)   # fuel tank
    p.pipe([(-0.2, 0.2, 0.74), (-0.2, 0.3, 0.9), (-0.2, 0.3, 1.49)], 0.04, 'k_rust', n=6); p.cy(0.11, 0.3, (-0.2, 0.3, 1.2), 'k_rust', seg=8)   # exhaust
    p.bx((0.44, 0.1, 0.5), (0.62, -0.4, 0.92), 'k_dmetal', bev=0.01); p.bx((0.4, 0.012, 0.3), (0.62, -0.452, 0.98), 'k_metal', bev=0)   # control panel
    for i in range(3): p.cy(0.085, 0.02, (0.5 + i * 0.12, -0.462, 1.05), 'k_white', axis='y', seg=10); p.bx((0.006, 0.004, 0.035), (0.5 + i * 0.12, -0.474, 1.06), 'k_red', rot=(0, -40 + i * 40, 0), bev=0)
    p.bx((0.06, 0.03, 0.14), (0.52, -0.47, 0.84), 'k_red', rot=(-25, 0, 0), bev=0.008); p.cy(0.03, 0.02, (0.66, -0.462, 0.86), 'k_emit_r', axis='y', seg=6); p.cy(0.03, 0.02, (0.74, -0.462, 0.86), 'k_black', axis='y', seg=6)
    for sx in (-1, 1): p.rod((0.62 + sx * 0.2, -0.36, 0.1), (0.62 + sx * 0.2, -0.36, 0.7), 0.014, 'k_dmetal', n=5)
    p.pipe([(0.94, 0.1, 0.42), (0.96, 0.2, 0.12), (0.9, 0.42, 0.03), (0.5, 0.45, 0.03)], 0.02, 'k_black', n=5)
    p.bx((0.3, 0.004, 0.1), (-0.12, -0.283, 1.06), 'k_yellow', bev=0)
    for i in range(5): p.bx((0.02, 0.005, 0.1), (-0.24 + i * 0.06, -0.284, 1.06), 'k_black', rot=(0, 30, 0), bev=0)
    p.sph((0.5, 0.36, 0.006), (-0.2, -0.12, 0.004), 'k_black', None, seg=8)                                                # oil under it

def np_terminal(p):   # mainframe console: reels above, a green screen, keys on a sloped shelf
    CB = kmat('kx_term_cab', (0.46, 0.47, 0.43), rough=0.5, metal=0.2)
    p.bx((0.62, 0.5, 0.74), (0, 0.12, 0.37), CB, bev=0.01); p.bx((0.62, 0.5, 0.56), (0, 0.12, 1.06), CB, bev=0.01)
    p.prism([(-0.31, 0.7), (0.31, 0.7), (0.31, 0.78), (-0.31, 0.78)], -0.38, -0.13, CB); p.bx((0.56, 0.24, 0.02), (0, -0.25, 0.79), 'k_black', rot=(8, 0, 0), bev=0)
    for r in range(3):
        for c in range(9): p.bx((0.045, 0.045, 0.016), (-0.2 + c * 0.05, -0.33 + r * 0.06, 0.806 + r * 0.0085), 'k_white' if (r * 9 + c) % 7 else 'k_red', rot=(8, 0, 0), bev=0)
    p.bx((0.4, 0.02, 0.3), (-0.06, -0.135, 1.05), 'k_black', bev=0.01); p.bx((0.34, 0.006, 0.24), (-0.06, -0.147, 1.05), 'k_screen', bev=0)
    for i in range(4): p.bx((0.03, 0.012, 0.03), (0.24, -0.136, 0.95 + i * 0.07), 'k_emit_g' if i % 2 else 'k_emit_r' if i == 0 else 'k_black', bev=0.004)
    for sx in (-1, 1): p.cy(0.2, 0.03, (sx * 0.14, -0.14, 1.24), 'k_dmetal', axis='y', seg=12); p.cy(0.07, 0.04, (sx * 0.14, -0.145, 1.24), 'k_chrome', axis='y', seg=8)   # tape reels
    p.pipe([(-0.14, -0.15, 1.14), (0, -0.15, 1.1), (0.14, -0.15, 1.14)], 0.006, 'k_leather', n=4)
    for i in range(6): p.bx((0.5, 0.004, 0.012), (0, -0.131, 0.12 + i * 0.05), 'k_dmetal', bev=0)                           # vents
    p.bx((0.2, 0.3, 0.012), (0.12, -0.2, 0.83), 'k_paper', rot=(8, 0, -14), bev=0); p.pipe([(0.2, 0.37, 0.2), (0.24, 0.39, 0.03), (0.1, 0.38, 0.02)], 0.014, 'k_black', n=5)
    p.bx((0.624, 0.504, 0.06), (0, 0.12, 0.03), 'k_dmetal', bev=0)

def np_breaker(p):   # floor-standing switchgear: one big knife switch, three dead lamps, the door hanging open
    GR = kmat('kx_gear_paint', (0.36, 0.4, 0.38), rough=0.55, metal=0.3)
    p.bx((0.6, 0.44, 0.1), (0, 0.02, 0.05), 'k_conc', bev=0.01); p.bx((0.56, 0.4, 1.4), (0, 0.02, 0.8), GR, bev=0.012); p.bx((0.6, 0.44, 0.04), (0, 0.02, 1.52), GR, bev=0.006)
    p.bx((0.5, 0.01, 0.9), (0, -0.186, 0.95), 'k_black', bev=0)                                                             # the open front
    p.bx((0.3, 0.03, 0.5), (0.02, -0.2, 1.0), 'k_wood_d', bev=0.006)                                                        # switch board
    for x in (-0.06, 0.1): p.bx((0.04, 0.05, 0.06), (x, -0.235, 1.2), 'k_brass', bev=0.004); p.bx((0.04, 0.05, 0.06), (x, -0.235, 0.82), 'k_brass', bev=0.004)
    for x in (-0.06, 0.1): p.rod((x, -0.25, 0.82), (x, -0.42, 1.08), 0.012, 'k_brass', n=5)                                 # blades, open
    p.rod((-0.1, -0.43, 1.09), (0.14, -0.43, 1.09), 0.022, 'k_red', n=8); p.rod((0.02, -0.25, 0.82), (0.02, -0.43, 1.09), 0.008, 'k_dmetal', n=4)
    p.bx((0.5, 0.02, 1.0), (0.37, 0.1, 0.52), GR, rot=(-12, 0, 90), bev=0.004)                                              # its door, off and leaning on the side
    for z in (0.6, 1.3): p.cy(0.03, 0.08, (-0.275, -0.19, z), 'k_dmetal', seg=6)
    for i in range(3): p.cy(0.05, 0.03, (-0.14 + i * 0.14, -0.19, 1.42), 'k_dmetal', axis='y', seg=8); p.cy(0.036, 0.012, (-0.14 + i * 0.14, -0.208, 1.42), 'k_red' if i == 0 else 'k_black', axis='y', seg=8)
    p.bx((0.2, 0.004, 0.18), (0.16, -0.183, 0.42), 'k_yellow', bev=0); p.prism([(0.1, 0.36), (0.22, 0.36), (0.16, 0.47)], -0.187, -0.185, 'k_black')
    p.pipe([(0.2, 0.1, 1.54), (0.2, 0.1, 1.6), (0.2, 0.2, 1.6)], 0.03, 'k_metal', n=6); p.pipe([(-0.1, 0.24, 0.2), (-0.2, 0.3, 0.04), (-0.5, 0.26, 0.03)], 0.02, 'k_black', n=5)
    for i in range(6): p.bx((0.4, 0.004, 0.012), (0, -0.181, 0.16 + i * 0.03), 'k_dmetal', bev=0)

def nc_operator(p):   # THE OPERATOR. It holds the handset out to you.
    CT = kmat('kx_op_coat_fab', (0.07, 0.075, 0.09), rough=0.92); SK = kmat('kx_op_skin', (0.62, 0.6, 0.56), rough=0.35); BK = kmat('kx_bakelite', (0.025, 0.025, 0.028), rough=0.2)
    LP = kmat('kx_op_lamp_light', (1.0, 0.6, 0.15), rough=0.3, emit=(1.0, 0.5, 0.08), estr=0.25)
    p.lathe([(0.2, 0.0), (0.225, 0.04), (0.2, 0.5), (0.165, 1.0), (0.19, 1.32), (0.235, 1.52), (0.2, 1.62), (0.09, 1.68)], (0, 0.02, 0), CT, seg=14)   # a coat to the floor, too narrow for legs
    for a in (200, 235, 270, 305, 340): p.sweep([((C(a) * 0.2, 0.02 + S_(a) * 0.2, 0.02), 0.016, 0.016, None), ((C(a) * 0.185, 0.02 + S_(a) * 0.185, 0.6), 0.012, 0.012, None), ((C(a) * 0.17, 0.02 + S_(a) * 0.17, 1.1), 0.006, 0.006, None)], CT, n=5)
    p.cy(0.07, 0.16, (0, 0.0, 1.74), SK, seg=8)
    # the head: no face, a speaker where one would be, a headset grown into it
    p.sph((0.21, 0.24, 0.3), (0, -0.02, 1.96), SK, None, seg=14, rot=(12, 0, 0)); p.cy(0.17, 0.03, (0, -0.128, 1.93), 'k_dmetal', axis='y', seg=14); p.cy(0.14, 0.012, (0, -0.146, 1.93), 'k_black', axis='y', seg=12)
    for i in range(5): p.bx((0.13 - abs(i - 2) * 0.025, 0.006, 0.01), (0, -0.154, 1.882 + i * 0.024), 'k_dmetal', bev=0)
    p.pipe([(C(a) * 0.118, -0.02, 1.98 + S_(a) * 0.17) for a in range(0, 181, 20)], 0.012, 'k_dmetal', n=5)
    for sx in (-1, 1): p.cy(0.11, 0.05, (sx * 0.118, -0.02, 1.97), BK, axis='x', seg=10); p.cy(0.07, 0.02, (sx * 0.146, -0.02, 1.97), 'k_dmetal', axis='x', seg=8)
    p.pipe([(-0.13, -0.03, 1.93), (-0.15, -0.12, 1.86), (-0.08, -0.17, 1.82)], 0.006, 'k_dmetal', n=4); p.sp((0.035, 0.03, 0.03), (-0.07, -0.175, 1.82), BK, seg=6)
    p.pipe([(0.13, 0.0, 1.9), (0.2, 0.06, 1.6), (0.17, 0.1, 1.2), (0.22, 0.12, 0.7), (0.3, 0.16, 0.02), (0.5, 0.3, 0.012)], 0.007, BK, n=4)   # its cord runs off across the floor
    # the board in its chest: jacks, lamps, cords patched across it
    p.bx((0.27, 0.05, 0.32), (0, -0.2, 1.3), 'k_dmetal', bev=0.008)
    for r in range(4):
        for c in range(5): p.cy(0.022, 0.012, (-0.1 + c * 0.05, -0.228, 1.19 + r * 0.055), 'k_brass', axis='y', seg=6)
    for c in range(5): p.bx((0.022, 0.012, 0.016), (-0.1 + c * 0.05, -0.228, 1.425), LP, bev=0.003)
    for (c0, r0, c1, r1, col) in ((0, 0, 3, 2, 'k_red'), (1, 3, 4, 0, 'k_black'), (2, 1, 0, 3, 'k_fab_green'), (4, 2, 2, 0, 'k_black')):
        a = (-0.1 + c0 * 0.05, -0.236, 1.19 + r0 * 0.055); b = (-0.1 + c1 * 0.05, -0.236, 1.19 + r1 * 0.055)
        p.pipe([a, (a[0], -0.3, a[2] - 0.05), ((a[0] + b[0]) / 2, -0.33, min(a[2], b[2]) - 0.18), (b[0], -0.3, b[2] - 0.05), b], 0.005, col, n=4)
    # left arm: hangs, fingers too long
    p.sweep([((0.2, 0.0, 1.5), 0.05, 0.05, None), ((0.25, 0.01, 1.15), 0.04, 0.04, None), ((0.26, -0.02, 0.82), 0.032, 0.032, None), ((0.255, -0.04, 0.74), 0.026, 0.03, None)], CT, n=7)
    for i in range(4): p.sweep([((0.235 + i * 0.016, -0.045, 0.75), 0.008, 0.008, None), ((0.232 + i * 0.019, -0.06, 0.6), 0.007, 0.007, None), ((0.236 + i * 0.02, -0.05, 0.44 - (i % 2) * 0.04), 0.004, 0.004, None)], SK, n=4)
    # right arm: out in front of it, the handset held to you
    p.sweep([((-0.2, 0.0, 1.5), 0.05, 0.05, None), ((-0.26, -0.12, 1.3), 0.04, 0.04, None), ((-0.24, -0.4, 1.28), 0.032, 0.032, None), ((-0.2, -0.56, 1.34), 0.026, 0.03, None)], CT, n=7)
    for i in range(4): p.sweep([((-0.215 + i * 0.012, -0.56, 1.33), 0.008, 0.008, None), ((-0.23 + i * 0.018, -0.66, 1.37 + i * 0.006), 0.007, 0.007, None), ((-0.225 + i * 0.02, -0.7, 1.44), 0.005, 0.005, None)], SK, n=4)
    p.cyl((0.036, 0.036, 0.19), (-0.19, -0.7, 1.41), BK, None, seg=8, rot=(0, 90, 0)); p.sph((0.075, 0.06, 0.075), (-0.29, -0.71, 1.415), BK, None, seg=8); p.sph((0.075, 0.06, 0.075), (-0.09, -0.71, 1.415), BK, None, seg=8)
    p.pipe([(-0.09 + 0.012 * C(i * 70), -0.7 + 0.37 * i / 29 + 0.012 * S_(i * 70), 1.38 - 0.1 * math.sin(math.pi * i / 29) - 0.07 * i / 29) for i in range(30)], 0.004, BK, n=4)   # coiled cord back to the board
    p.sph((0.5, 0.42, 0.006), (0, 0.02, 0.004), 'k_black', None, seg=10)

PIECES = [('np_lamp', np_lamp), ('np_lamp_emergency', np_lamp_emergency), ('np_desk', np_desk), ('np_shelf', np_shelf), ('np_barrel', np_barrel), ('np_cart', np_cart), ('np_pallet', np_pallet), ('np_tank', np_tank),
          ('np_generator', np_generator), ('np_terminal', np_terminal), ('np_breaker', np_breaker), ('nc_operator', nc_operator)]
