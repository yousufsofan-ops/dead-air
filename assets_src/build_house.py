# DEAD AIR: the house you drive home to. One real asset on the game's floor plan (three.js coords: x right, y up, z toward the street).
# Headless:  blender --background --python build_house.py -- [ao]
import bpy, bmesh, math, os, random, sys, time, traceback
from mathutils import Vector
SC = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts"
BLEND = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\dead_air_assets.blend"
LOG = os.path.join(SC, 'build_house_log.txt'); open(LOG, 'w').write('')
def log(s): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + str(s) + '\n')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
try:
    if not bpy.data.filepath: bpy.ops.wm.open_mainfile(filepath=BLEND)
    exec(open(os.path.join(SC, 'da_helpers.py')).read())
    import da_helpers as H
    random.seed(1979); M = H.mat; C = 'HOME'; H.show_all(); H.clear_coll(C)
    for m_ in [m_ for m_ in bpy.data.materials if m_.name.startswith('hm_')]: bpy.data.materials.remove(m_)      # H.mat reuses by name: drop last build's palette
    D2 = math.degrees

    class K:
        """builder in three.js coordinates on top of H.B (Blender: x, -z, y)"""
        def __init__(s, name): s.b = H.B(name, C); s.name = name; s.n = 0
        def box(s, w, h, d, x, y, z, m, ry=0, rx=0, rz=0, smooth=False):
            s.b.add('box', (w, d, h), (x, -z, y), m, rot=(rx, -rz, ry), smooth=smooth); s.n += 1
        def cyl(s, r, h, x, y, z, m, axis='y', seg=12, r2=None):
            rot = (0, 0, 0) if axis == 'y' else (0, 90, 0) if axis == 'x' else (90, 0, 0)
            if r2 is None: s.b.add('cyl', (2 * r, 2 * r, h), (x, -z, y), m, rot=rot, seg=seg, smooth=True)
            else: s.b.add('tcone', (2 * r, 2 * r2, h), (x, -z, y), m, rot=rot, seg=seg, smooth=True)
            s.n += 1
        def ecyl(s, sx, h, sz, x, y, z, m, seg=10): s.b.add('cyl', (sx, sz, h), (x, -z, y), m, seg=seg, smooth=True); s.n += 1
        def sph(s, w, h, d, x, y, z, m, seg=12): s.b.add('sph', (w, d, h), (x, -z, y), m, seg=seg, smooth=True); s.n += 1
        def cone(s, r, h, x, y, z, m, seg=8, smooth=False): s.b.add('cone', (2 * r, 2 * r, h), (x, -z, y), m, seg=seg, smooth=smooth); s.n += 1
        def seg(s, p0, p1, r, m, r2=None, n=8):
            a = Vector((p0[0], -p0[2], p0[1])); c = Vector((p1[0], -p1[2], p1[1])); d = c - a; L = d.length
            if L < 1e-4: return
            e = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
            s.b.add('tcone', (2 * r, 2 * (r if r2 is None else r2), L), tuple((a + c) * 0.5), m, rot=tuple(D2(v) for v in e), seg=n, smooth=True); s.n += 1
        def prism(s, pts, z0, z1, m):
            bm = s.b.bm; mi = s.b._mi(m); a = [bm.verts.new((x, -z0, y)) for (x, y) in pts]; c = [bm.verts.new((x, -z1, y)) for (x, y) in pts]; n = len(pts)
            fs = [bm.faces.new(a), bm.faces.new(c[::-1])] + [bm.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i])) for i in range(n)]
            for f in fs: f.material_index = mi
            bmesh.ops.recalc_face_normals(bm, faces=fs); s.n += 1
        def build(s, loc=(0, 0, 0)): return s.b.build(None, (loc[0], -loc[2], loc[1]))

    S = K('HM_Shell'); R = K('HM_Rooms'); E = K('HM_Ext'); D = K('HM_Detail'); F = K('HM_Soft'); G = K('HM_Glass'); Y = K('HM_Yard')

    # ------------------------------------------------ materials
    sid = [M('hm_siding%d' % i, c, rough=0.85) for i, c in enumerate([(0.27, 0.26, 0.21), (0.24, 0.23, 0.19), (0.30, 0.28, 0.23), (0.25, 0.25, 0.21)])]
    trim = M('hm_trim', (0.50, 0.48, 0.42), rough=0.7); trimd = M('hm_trim_dark', (0.09, 0.07, 0.06), rough=0.7)
    found = M('hm_foundation', (0.25, 0.25, 0.24), rough=1.0); conc = M('hm_concrete', (0.33, 0.33, 0.31), rough=1.0)
    shin = [M('hm_shingle%d' % i, c, rough=0.95) for i, c in enumerate([(0.06, 0.05, 0.055), (0.08, 0.065, 0.065), (0.05, 0.045, 0.05), (0.095, 0.075, 0.07)])]
    brick = [M('hm_brick%d' % i, c, rough=0.95) for i, c in enumerate([(0.30, 0.12, 0.08), (0.25, 0.10, 0.07), (0.34, 0.15, 0.10), (0.22, 0.11, 0.09)])]
    mortar = M('hm_mortar', (0.42, 0.40, 0.37), rough=1.0); metal = M('hm_metal', (0.28, 0.29, 0.30), rough=0.4, metal=0.8)
    dmetal = M('hm_dmetal', (0.06, 0.06, 0.065), rough=0.5, metal=0.6); brass = M('hm_brass', (0.70, 0.55, 0.22), rough=0.3, metal=0.9)
    steel = M('hm_steel', (0.62, 0.64, 0.66), rough=0.3, metal=0.8); chrome = M('hm_chrome', (0.8, 0.82, 0.85), rough=0.15, metal=1.0)
    pl_liv = M('hm_plaster_living', (0.36, 0.31, 0.23), rough=0.95); pl_kit = M('hm_plaster_kitchen', (0.42, 0.35, 0.22), rough=0.95)
    pl_bed = M('hm_plaster_bedroom', (0.20, 0.24, 0.30), rough=0.95); pl_bath = M('hm_plaster_bath', (0.30, 0.38, 0.36), rough=0.9)
    attic = M('hm_attic', (0.05, 0.045, 0.04), rough=1.0); ceilm = M('hm_ceiling', (0.50, 0.48, 0.43), rough=1.0)
    woodf = [M('hm_floorwood%d' % i, c, rough=0.55) for i, c in enumerate([(0.22, 0.12, 0.06), (0.26, 0.15, 0.08), (0.19, 0.10, 0.05), (0.24, 0.13, 0.065)])]
    wood = M('hm_wood', (0.20, 0.11, 0.06), rough=0.6); woodl = M('hm_wood_light', (0.42, 0.28, 0.15), rough=0.6); woodd = M('hm_wood_dark', (0.10, 0.055, 0.03), rough=0.55)
    tile_a = M('hm_tile_a', (0.62, 0.60, 0.52), rough=0.35); tile_b = M('hm_tile_b', (0.20, 0.30, 0.28), rough=0.35); grout = M('hm_grout', (0.10, 0.10, 0.10), rough=1.0)
    tile_w = M('hm_tile_white', (0.62, 0.66, 0.66), rough=0.25); tile_o = M('hm_tile_offwhite', (0.52, 0.55, 0.50), rough=0.3); tile_c = M('hm_tile_aqua', (0.35, 0.55, 0.56), rough=0.25)
    carpet = M('hm_carpet', (0.20, 0.23, 0.30), rough=1.0); rug1 = M('hm_rug_red', (0.33, 0.07, 0.06), rough=1.0); rug2 = M('hm_rug_cream', (0.55, 0.47, 0.33), rough=1.0); rug3 = M('hm_rug_navy', (0.07, 0.09, 0.18), rough=1.0)
    sofa = M('hm_sofa', (0.16, 0.20, 0.27), rough=0.95); sofa2 = M('hm_sofa_cushion', (0.22, 0.27, 0.36), rough=0.95); pillow = M('hm_pillow_rust', (0.45, 0.16, 0.08), rough=1.0)
    white = M('hm_white', (0.60, 0.60, 0.56), rough=0.5); enamel = M('hm_enamel', (0.70, 0.71, 0.69), rough=0.18); cream = M('hm_cream', (0.70, 0.64, 0.50), rough=0.6)
    avocado = M('hm_avocado', (0.30, 0.34, 0.12), rough=0.4); harvest = M('hm_harvest_gold', (0.62, 0.42, 0.10), rough=0.4); formica = M('hm_formica', (0.55, 0.42, 0.25), rough=0.35)
    cab = M('hm_cabinet', (0.24, 0.14, 0.07), rough=0.55); black = M('hm_black', (0.02, 0.02, 0.02), rough=0.6); paper = M('hm_paper', (0.75, 0.72, 0.60), rough=1.0)
    sheet = M('hm_sheet', (0.72, 0.70, 0.64), rough=1.0); duvet = M('hm_duvet', (0.14, 0.20, 0.34), rough=1.0); towel = M('hm_towel', (0.30, 0.48, 0.42), rough=1.0)
    leaf = M('hm_leaf', (0.08, 0.22, 0.09), rough=0.8); pine = [M('hm_pine%d' % i, c, rough=1.0) for i, c in enumerate([(0.03, 0.08, 0.04), (0.04, 0.10, 0.05), (0.025, 0.065, 0.035)])]
    bark = M('hm_bark', (0.09, 0.06, 0.04), rough=1.0); terra = M('hm_terracotta', (0.45, 0.20, 0.10), rough=0.9); door_red = M('hm_door_red', (0.30, 0.045, 0.04), rough=0.45)
    glass_warm = M('hm_glass_warm', (0.9, 0.7, 0.4), emit=(1.0, 0.72, 0.38), estr=0.55, rough=0.1, alpha=0.32)
    glass_cold = M('hm_glass_cold', (0.25, 0.35, 0.5), emit=(0.15, 0.22, 0.4), estr=0.25, rough=0.1, alpha=0.30)
    glass_frost = M('hm_glass_frost', (0.75, 0.85, 0.9), emit=(0.6, 0.75, 0.85), estr=0.35, rough=0.6, alpha=0.75)
    glass_attic = M('hm_glass_attic', (0.2, 0.15, 0.1), emit=(1.0, 0.75, 0.42), estr=1.1, rough=0.3)
    lamp_on = M('hm_lamp_on', (1.0, 0.9, 0.7), emit=(1.0, 0.85, 0.6), estr=3.0, rough=0.4); lamp_cold = M('hm_lamp_cold', (0.85, 0.92, 1.0), emit=(0.8, 0.9, 1.0), estr=3.0, rough=0.4)
    shade = M('hm_shade', (0.85, 0.72, 0.48), emit=(1.0, 0.8, 0.5), estr=0.6, rough=0.9); mirror = M('hm_mirror', (0.75, 0.82, 0.86), emit=(0.10, 0.14, 0.17), estr=0.6, rough=0.08, metal=0.3)
    curt_red = M('hm_curtain_red', (0.36, 0.09, 0.08), rough=1.0); curt_blue = M('hm_curtain_blue', (0.12, 0.17, 0.26), rough=1.0); curt_white = M('hm_curtain_white', (0.55, 0.55, 0.48), rough=1.0)
    books = [M('hm_book%d' % i, c, rough=0.8) for i, c in enumerate([(0.30, 0.06, 0.06), (0.06, 0.14, 0.30), (0.20, 0.25, 0.07), (0.45, 0.30, 0.10), (0.12, 0.08, 0.20), (0.55, 0.50, 0.40), (0.05, 0.05, 0.05)])]
    water = M('hm_water', (0.30, 0.45, 0.50), rough=0.05, alpha=0.6); orange = M('hm_orange', (0.9, 0.42, 0.06), rough=0.4); gravel = M('hm_path', (0.30, 0.30, 0.29), rough=1.0)

    # ------------------------------------------------ wall generator with real openings
    def wall(k, axis, c, a0, a1, y0, y1, t, m, openings=(), row=None, tilt=0, gap=0.0, colw=None):
        ys = {round(y0, 4), round(y1, 4)}
        for (o0, o1, p0, p1) in openings:
            ys.add(round(max(y0, min(y1, p0)), 4)); ys.add(round(max(y0, min(y1, p1)), 4))
        if row:
            y = y0
            while y < y1 - 1e-4: ys.add(round(y, 4)); y += row
        ys = sorted(ys); bi = 0
        for ya, yb in zip(ys, ys[1:]):
            if yb - ya < 1e-3: continue
            spans = [(a0, a1)]
            for (o0, o1, p0, p1) in openings:
                if p0 < yb - 1e-3 and p1 > ya + 1e-3:
                    ns = []
                    for (s0, s1) in spans:
                        if o1 <= s0 or o0 >= s1: ns.append((s0, s1)); continue
                        if o0 > s0 + 1e-3: ns.append((s0, o0))
                        if o1 < s1 - 1e-3: ns.append((o1, s1))
                    spans = ns
            if colw:
                ns = []
                for (s0, s1) in spans:
                    n = max(1, int(round((s1 - s0) / colw))); st = (s1 - s0) / n
                    for i in range(n): ns.append((s0 + i * st, s0 + (i + 1) * st))
                spans = ns
            for si, (s0, s1) in enumerate(spans):
                L = s1 - s0 - gap; hh = yb - ya - gap + (0.02 if tilt else 0)
                if L < 0.01: continue
                mm = m(bi, si) if callable(m) else m[(bi * 7 + si * 3 + int(abs(c) * 3)) % len(m)] if isinstance(m, (list, tuple)) else m
                if axis == 'x': k.box(L, hh, t, (s0 + s1) / 2, (ya + yb) / 2, c, mm, rx=tilt)
                else: k.box(t, hh, L, c, (ya + yb) / 2, (s0 + s1) / 2, mm, rz=tilt)
            bi += 1

    HT = 4.2
    front_o = [(-1.6, -0.4, -1, 2.3), (-4.25, -2.95, 1.4, 2.6), (0.95, 2.25, 1.4, 2.6), (-1.45, -0.55, 3.55, 4.2)]
    right_o = [(-5.45, -4.55, 1.25, 2.15)]; back_o = [(-3.1, -2.1, 1.1, 2.2), (0.0, 0.7, 1.6, 2.2)]; left_o = []
    def ext_wall(axis, c, a0, a1, out, openings, segs):
        for (s0, s1, m) in segs: wall(R, axis, c, s0, s1, 0, 3.0, 0.25, m, openings)
        wall(R, axis, c, a0, a1, 3.0, HT, 0.25, attic, openings)
        wall(S, axis, c + out * 0.06, a0 - 0.05, a1 + 0.05, -0.08, 0.3, 0.3, found, [o for o in openings if o[2] < 0.1])
        wall(S, axis, c + out * 0.147, a0 - 0.17, a1 + 0.17, 0.3, HT, 0.04, sid, openings, row=0.17, tilt=(-5 * out if axis == 'x' else 5 * out))
    ext_wall('x', -3.5, -5.5, 3.5, 1, front_o, [(-5.625, -0.5, pl_liv), (-0.5, 3.625, pl_kit)])
    ext_wall('x', -10.5, -5.5, 3.5, -1, back_o, [(-5.625, -1.5, pl_bed), (-1.5, 3.625, pl_bath)])
    ext_wall('z', -5.5, -10.5, -3.5, -1, left_o, [(-10.375, -7.5, pl_bed), (-7.5, -3.625, pl_liv)])
    ext_wall('z', 3.5, -10.5, -3.5, 1, right_o, [(-10.375, -7.5, pl_bath), (-7.5, -3.625, pl_kit)])
    for (x, z) in [(-5.68, -3.32), (3.68, -3.32), (-5.68, -10.68), (3.68, -10.68)]:           # corner boards
        E.box(0.14, HT - 0.3, 0.05, x, 0.3 + (HT - 0.3) / 2, z, trim); E.box(0.05, HT - 0.3, 0.14, x, 0.3 + (HT - 0.3) / 2, z, trim)
    for z in (-3.33, -10.67): E.box(9.5, 0.1, 0.05, -1, 0.34, z, trim)                          # water table
    for x in (-5.67, 3.67): E.box(0.05, 0.1, 7.4, x, 0.34, -7, trim); E.box(0.05, 0.22, 7.4, x, HT - 0.1, -7, trim)

    # interior partitions (two skins so each room keeps its colour)
    part_o = [(-4.3, -3.3, -1, 2.2), (1.2, 2.2, -1, 2.2)]
    wall(R, 'x', -7.4625, -5.375, -0.5, 0, 3.0, 0.075, pl_liv, part_o); wall(R, 'x', -7.4625, -0.5, 3.375, 0, 3.0, 0.075, pl_kit, part_o)
    wall(R, 'x', -7.5375, -5.375, -1.5, 0, 3.0, 0.075, pl_bed, part_o); wall(R, 'x', -7.5375, -1.5, 3.375, 0, 3.0, 0.075, pl_bath, part_o)
    wall(R, 'z', -1.5375, -10.375, -7.575, 0, 3.0, 0.075, pl_bed); wall(R, 'z', -1.4625, -10.375, -7.575, 0, 3.0, 0.075, pl_bath)
    R.box(8.75, 0.12, 6.75, -1, 3.06, -7, ceilm)                                                 # ceiling
    # bathroom tile wainscot (real tiles) + cap
    for (ax, c, a0, a1, op) in [('z', 3.366, -10.375, -7.575, ()), ('x', -10.366, -1.425, 3.375, ()), ('z', -1.416, -10.375, -7.575, ()), ('x', -7.584, -1.425, 3.375, part_o)]:
        wall(R, ax, c, a0, a1, 0.0, 1.2, 0.018, (lambda bi, si: tile_c if bi == 6 else (tile_o if (bi * 31 + si * 17) % 23 == 0 else tile_w)), op, row=0.15, gap=0.008, colw=0.15)
        wall(D, ax, c, a0, a1, 1.2, 1.25, 0.03, tile_c, op)
    # kitchen backsplash behind the counter
    wall(R, 'z', 3.366, -6.6, -3.75, 0.94, 1.24, 0.018, (lambda bi, si: harvest if bi == 1 and si % 2 else tile_a), right_o, row=0.1, gap=0.006, colw=0.1)

    # ------------------------------------------------ gables, roof, chimney
    RA = math.atan2(2.8, 4.9); RAD = D2(RA); SL = 2.8 / 4.9
    for (c, out) in ((-3.5, 1), (-10.5, -1)):
        y = HT
        while y < 6.78:
            hw = (6.9 - (y + 0.085)) / SL - 0.2
            if hw < 0.12: break
            S.box(2 * hw, 0.19, 0.04, -1, y + 0.085, c + out * 0.147, sid[int(y * 13) % 4], rx=-5 * out); y += 0.17
        S.prism([(-1 - (6.9 - HT) / SL + 0.12, HT), (-1 + (6.9 - HT) / SL - 0.12, HT), (-1, 6.9 - 0.07)], c - 0.125, c + 0.127, sid[1])
    E.box(0.62, 0.5, 0.06, -1, 5.75, -3.33, trim)                                               # attic vent
    for i in range(6): E.box(0.5, 0.05, 0.05, -1, 5.56 + i * 0.075, -3.3, trimd, rx=-30)
    def sp(s, u, n=0.0): return (-1 + s * (u * math.cos(RA) + n * math.sin(RA)), 6.9 - u * math.sin(RA) + n * math.cos(RA))
    UE = 5.95
    for s in (-1, 1):
        x, y = sp(s, UE / 2, -0.06); S.box(UE + 0.05, 0.1, 8.7, x, y, -7, attic, rz=-s * RAD)             # deck
        for i in range(19):                                                                      # shingle courses, tabbed and staggered
            u = 0.12 + i * 0.31 + 0.155; z = -11.35 - (0.23 if i % 2 else 0)
            while z < -2.65:
                w = 0.46; z0 = max(z, -11.35); z1 = min(z + w, -2.65)
                if z1 - z0 > 0.06:
                    x, y = sp(s, u + random.uniform(-0.012, 0.012), 0.035)
                    S.box(0.385, 0.03, z1 - z0 - 0.012, x, y, (z0 + z1) / 2, random.choice(shin), rz=-s * (RAD - 3.2))
                z += w
        for j in range(20):                                                                      # ridge cap tabs
            x, y = sp(s, 0.14, 0.075); S.box(0.3, 0.035, 0.42, x, y, -11.13 + j * 0.435, shin[j % 2], rz=-s * RAD)
        for z in (-2.63, -11.37):                                                                 # rake boards
            x, y = sp(s, UE / 2, -0.14); E.box(UE + 0.05, 0.2, 0.045, x, y, z, trim, rz=-s * RAD)
        x, y = sp(s, UE + 0.01, -0.13); E.box(0.04, 0.2, 8.72, x, y, -7, trim)                         # fascia
        gx, gy = sp(s, UE + 0.09, -0.17); E.cyl(0.065, 8.76, gx, gy, -7, metal, axis='z', seg=10)       # gutter
        wx = -5.72 if s < 0 else 3.72
        E.cyl(0.04, gy - 0.5, wx, (gy - 0.3) / 2 + 0.2, -3.62, metal, seg=8); E.seg((gx, gy - 0.05, -3.62), (wx, gy - 0.35, -3.62), 0.04, metal); E.seg((wx, 0.2, -3.62), (wx + s * 0.25, 0.08, -3.5), 0.04, metal)
        for z in (-3.4, -7, -10.8): E.box(0.02, 0.1, 0.03, gx - s * 0.06, gy + 0.03, z, metal)
    S.box(0.84, 4.1, 0.84, 1.6, 5.1, -8.5, mortar)                                               # chimney core
    cy = 5.0; j = 0
    while cy < 7.08:
        for (ax, sg) in (('x', 1), ('x', -1), ('z', 1), ('z', -1)):
            a = -0.45 - (0.1125 if j % 2 else 0)
            while a < 0.45:
                a0 = max(a, -0.45); a1 = min(a + 0.215, 0.45)
                if a1 - a0 > 0.03:
                    m = random.choice(brick); mid = (a0 + a1) / 2
                    if ax == 'x': S.box(a1 - a0, 0.075, 0.06, 1.6 + mid, cy, -8.5 + sg * 0.42, m)
                    else: S.box(0.06, 0.075, a1 - a0, 1.6 + sg * 0.42, cy, -8.5 + mid, m)
                a += 0.225
        cy += 0.087; j += 1
    E.box(1.06, 0.09, 1.06, 1.6, 7.14, -8.5, found); E.box(0.96, 0.05, 0.96, 1.6, 7.07, -8.5, mortar)
    for dx in (-0.2, 0.2): E.cyl(0.13, 0.36, 1.6 + dx, 7.36, -8.5, terra, r2=0.1, seg=10)
    E.box(1.3, 0.02, 1.3, 1.6, 5.49, -8.5, metal, rz=-RAD)                                        # flashing

    # ------------------------------------------------ windows
    def win(axis, c, out, ac, yc, w, h, gm, curt=None, split=True):
        def bx(wa, hh, t, a, y, off, m, k=E):
            if axis == 'x': k.box(wa, hh, t, a, y, c + out * off, m)
            else: k.box(t, hh, wa, c + out * off, y, a, m)
        for sg in (-1, 1): bx(0.04, h, 0.36, ac + sg * (w / 2 - 0.02), yc, 0.03, trim)
        bx(w, 0.04, 0.36, ac, yc + h / 2 - 0.02, 0.03, trim); bx(w, 0.05, 0.38, ac, yc - h / 2 + 0.025, 0.04, trim)
        for sg in (-1, 1): bx(0.1, h + 0.2, 0.035, ac + sg * (w / 2 + 0.05), yc, 0.2, trim)
        bx(w + 0.3, 0.13, 0.05, ac, yc + h / 2 + 0.065, 0.205, trim); bx(w + 0.34, 0.03, 0.08, ac, yc + h / 2 + 0.145, 0.215, trim); bx(w + 0.32, 0.055, 0.13, ac, yc - h / 2 - 0.027, 0.235, trim)
        for sg in (-1, 1): bx(0.09, h + 0.18, 0.03, ac + sg * (w / 2 + 0.045), yc, -0.14, trim)
        bx(w + 0.18, 0.09, 0.03, ac, yc + h / 2 + 0.045, -0.14, trim); bx(w + 0.26, 0.04, 0.14, ac, yc - h / 2 - 0.02, -0.18, trim); bx(w + 0.14, 0.08, 0.025, ac, yc - h / 2 - 0.08, -0.138, trim)
        iw = w - 0.08
        if split:
            ih = (h - 0.08) / 2
            for (sy, off, mull) in ((yc + ih / 2, 0.06, True), (yc - ih / 2, 0.015, False)):
                for sg in (-1, 1): bx(0.045, ih, 0.035, ac + sg * (iw / 2 - 0.022), sy, off, trim)
                bx(iw, 0.045, 0.035, ac, sy + ih / 2 - 0.022, off, trim); bx(iw, 0.05, 0.035, ac, sy - ih / 2 + 0.025, off, trim)
                if mull: bx(0.022, ih - 0.08, 0.022, ac, sy, off, trim); bx(iw - 0.08, 0.022, 0.022, ac, sy, off, trim)
                bx(iw - 0.07, ih - 0.07, 0.008, ac, sy, off, gm, G)
            bx(0.06, 0.03, 0.03, ac, yc - 0.02, -0.01, brass)                                    # sash lock
        else:
            for sg in (-1, 1): bx(0.045, h - 0.08, 0.035, ac + sg * (iw / 2 - 0.022), yc, 0.04, trim)
            bx(iw, 0.045, 0.035, ac, yc + h / 2 - 0.062, 0.04, trim); bx(iw, 0.045, 0.035, ac, yc - h / 2 + 0.062, 0.04, trim)
            bx(0.022, h - 0.16, 0.022, ac, yc, 0.04, trim); bx(iw - 0.07, h - 0.15, 0.008, ac, yc, 0.04, gm, G)
        if curt:
            ry_ = yc + h / 2 + 0.17; off = -0.24; L = h + 0.5
            if axis == 'x': E.cyl(0.014, w + 0.6, ac, ry_, c + out * off, brass, axis='x', seg=6)
            else: E.cyl(0.014, w + 0.6, c + out * off, ry_, ac, brass, axis='z', seg=6)
            for sg in (-1, 1):
                E.sph(0.05, 0.05, 0.05, *( (ac + sg * (w / 2 + 0.3), ry_, c + out * off) if axis == 'x' else (c + out * off, ry_, ac + sg * (w / 2 + 0.3)) ), brass, seg=6)
                for i in range(6):
                    a = ac + sg * (w / 2 + 0.2 - i * 0.07); dz = 0.012 * (1 if i % 2 else -1); hh = L - 0.02 * (i % 3)
                    if axis == 'x': F.b.add('cyl', (0.085, 0.055, hh), (a, -(c + out * (off + dz)), ry_ - hh / 2 - 0.01), curt, seg=8, smooth=True)
                    else: F.b.add('cyl', (0.055, 0.085, hh), (c + out * (off + dz), -a, ry_ - hh / 2 - 0.01), curt, seg=8, smooth=True)
    win('x', -3.5, 1, -3.6, 2.0, 1.3, 1.2, glass_warm, curt_red); win('x', -3.5, 1, 1.6, 2.0, 1.3, 1.2, glass_cold, curt_white)
    win('x', -3.5, 1, -1.0, 3.875, 0.9, 0.65, glass_attic, None, split=False)
    win('z', 3.5, 1, -5.0, 1.7, 0.9, 0.9, glass_cold, None, split=False)
    win('x', -10.5, -1, -2.6, 1.65, 1.0, 1.1, glass_cold, curt_blue); win('x', -10.5, -1, 0.35, 1.9, 0.7, 0.6, glass_frost, None, split=False)

    # ------------------------------------------------ front door frame, porch
    for sg in (-1, 1):
        E.box(0.05, 2.3, 0.36, -1 + sg * 0.625, 1.15, -3.47, trim); E.box(0.12, 2.42, 0.04, -1 + sg * 0.69, 1.21, -3.3, trim); E.box(0.1, 2.38, 0.03, -1 + sg * 0.68, 1.19, -3.64, trim)
    E.box(1.3, 0.05, 0.36, -1, 2.325, -3.47, trim); E.box(1.62, 0.16, 0.05, -1, 2.45, -3.295, trim); E.box(1.7, 0.04, 0.09, -1, 2.55, -3.28, trim); E.box(1.5, 0.1, 0.03, -1, 2.41, -3.64, trim)
    E.box(1.2, 0.03, 0.3, -1, 0.015, -3.47, brass)                                               # threshold
    E.box(0.36, 0.22, 0.02, -0.05, 2.1, -3.31, trimd)                                            # number plate backing
    S.box(2.7, 0.14, 1.9, -1, 0.07, -2.55, conc); S.box(1.7, 0.07, 0.3, -1, 0.035, -1.45, conc)    # stoop + step
    F.box(0.9, 0.025, 0.5, -1, 0.152, -2.4, M('hm_doormat', (0.22, 0.14, 0.07), rough=1.0))
    for x in (-2.25, 0.25):
        E.box(0.13, 2.95, 0.13, x, 1.6, -1.75, trim); E.box(0.22, 0.2, 0.22, x, 0.24, -1.75, trim); E.box(0.2, 0.1, 0.2, x, 3.03, -1.75, trim)
        E.box(0.07, 0.06, 1.55, x, 0.95, -2.55, trim); E.box(0.06, 0.05, 1.55, x, 0.3, -2.55, trim)           # side rails
        for i in range(10): E.box(0.035, 0.62, 0.035, x, 0.62, -3.22 + i * 0.148, trim)
        E.box(0.12, 0.18, 1.6, x, 3.13, -2.55, trim)
    E.box(2.75, 0.18, 0.12, -1, 3.13, -1.75, trim)
    S.box(3.0, 0.07, 1.95, -1, 3.36, -2.5, attic, rx=9); E.box(3.0, 0.14, 0.04, -1, 3.21, -1.5, trim)
    for i in range(6):
        z = -3.3 + i * 0.32; y = 3.515 - (z + 0.16 + 2.5) * math.tan(math.radians(9))
        xx = -2.5 - (0.2 if i % 2 else 0)
        while xx < 0.5:
            x0 = max(xx, -2.5); x1 = min(xx + 0.42, 0.5)
            if x1 - x0 > 0.05: S.box(x1 - x0 - 0.012, 0.03, 0.38, (x0 + x1) / 2, y, z + 0.16, random.choice(shin), rx=6)
            xx += 0.42
    S.box(2.6, 0.03, 1.6, -1, 3.2, -2.55, trim)                                                  # porch ceiling
    E.box(0.16, 0.05, 0.16, -1, 3.16, -2.6, dmetal); E.box(0.12, 0.2, 0.12, -1, 3.03, -2.6, lamp_on); E.box(0.15, 0.03, 0.15, -1, 2.92, -2.6, dmetal)
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)): E.box(0.015, 0.2, 0.015, -1 + dx * 0.065, 3.03, -2.6 + dz * 0.065, dmetal)
    E.box(0.1, 0.14, 0.05, -0.1, 1.2, -3.3, brass); E.sph(0.03, 0.03, 0.03, -0.1, 1.2, -3.26, black, seg=6)      # doorbell

    # ------------------------------------------------ floors
    R.box(8.8, 0.04, 6.8, -1, -0.03, -7, grout)
    def planks(x0, x1, z0, z1, w, mats):
        z = z0
        while z < z1 - 1e-3:
            ww = min(w, z1 - z); xs = [x0]; x = x0 + random.uniform(0.7, 2.2)
            while x < x1 - 0.5: xs.append(x); x += random.uniform(1.3, 2.4)
            xs.append(x1)
            for a, b_ in zip(xs, xs[1:]): R.box(b_ - a - 0.005, 0.04, ww - 0.005, (a + b_) / 2, 0.0, z + ww / 2, random.choice(mats))
            z += w
    def tiles(x0, x1, z0, z1, nx, nz, ma, mb, gap=0.008):
        sx = (x1 - x0) / nx; sz = (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz): R.box(sx - gap, 0.03, sz - gap, x0 + (i + 0.5) * sx, 0.005, z0 + (j + 0.5) * sz, ma if (i + j) % 2 else mb)
    planks(-5.375, -0.5, -7.425, -3.625, 0.14, woodf)
    tiles(-0.5, 3.375, -7.425, -3.625, 12, 12, tile_a, tile_b)
    R.box(3.87, 0.04, 2.8, -3.44, 0.0, -8.975, carpet)
    tiles(-1.425, 3.375, -10.375, -7.575, 19, 11, tile_w, tile_c, 0.007)
    for (x, w, m) in ((-3.8, 1.0, woodd), (1.7, 1.0, steel)): D.box(w, 0.012, 0.16, x, 0.022, -7.5, m)   # door thresholds
    D.box(0.03, 0.012, 3.8, -0.5, 0.024, -5.525, brass)                                           # living/kitchen floor strip

    # ------------------------------------------------ baseboards, crown, door casings, interior doors
    def run(k, x0, z0, x1, z1, y, h, t, m):
        L = math.hypot(x1 - x0, z1 - z0)
        if abs(z1 - z0) < 1e-6: k.box(L, h, t, (x0 + x1) / 2, y, z0, m)
        else: k.box(t, h, L, x0, y, (z0 + z1) / 2, m)
    base_runs = [(-5.365, -3.635, -1.75, -3.635), (-0.25, -3.635, 3.365, -3.635), (-5.365, -7.415, -4.4, -7.415), (-3.2, -7.415, 1.1, -7.415), (2.3, -7.415, 3.365, -7.415),
                 (-5.365, -3.625, -5.365, -7.425), (3.365, -3.625, 3.365, -3.75),
                 (-5.365, -7.585, -4.4, -7.585), (-3.2, -7.585, -1.585, -7.585), (-5.365, -7.575, -5.365, -10.375), (-5.365, -10.365, -1.585, -10.365), (-1.585, -7.575, -1.585, -10.375)]
    for (x0, z0, x1, z1) in base_runs: run(D, x0, z0, x1, z1, 0.07, 0.11, 0.022, trim); run(D, x0, z0, x1, z1, 0.135, 0.02, 0.03, trim)
    crown_runs = [(-5.36, -3.64, 3.36, -3.64), (-5.36, -7.41, 3.36, -7.41), (-5.36, -3.625, -5.36, -7.425), (3.36, -3.625, 3.36, -7.425),
                  (-5.36, -7.59, 3.36, -7.59), (-5.36, -10.36, 3.36, -10.36), (-5.36, -7.575, -5.36, -10.375), (3.36, -7.575, 3.36, -10.375), (-1.59, -7.575, -1.59, -10.375), (-1.41, -7.575, -1.41, -10.375)]
    for (x0, z0, x1, z1) in crown_runs: run(D, x0, z0, x1, z1, 2.955, 0.09, 0.03, trim); run(D, x0, z0, x1, z1, 2.9, 0.03, 0.045, trim)
    for xc in (-3.8, 1.7):                                                                       # interior doorways
        for sg in (-1, 1):
            D.box(0.035, 2.2, 0.2, xc + sg * 0.5175, 1.1, -7.5, trim)
            for z in (-7.41, -7.59): D.box(0.09, 2.27, 0.025, xc + sg * 0.56, 1.135, z, trim)
        D.box(1.07, 0.035, 0.2, xc, 2.2175, -7.5, trim)
        for z in (-7.41, -7.59): D.box(1.21, 0.1, 0.025, xc, 2.3, z, trim)
    def idoor(hx, m):                                                                             # leaf lying open against the wall inside the room
        x0 = hx - 0.98; z = -7.625
        D.box(0.98, 2.16, 0.04, hx - 0.49, 1.09, z, m)
        for (px, pw) in ((hx - 0.27, 0.32), (hx - 0.71, 0.32)):
            for (py, ph) in ((0.55, 0.7), (1.5, 0.9)): D.box(pw, ph, 0.012, px, py, z - 0.024, m)
        D.sph(0.06, 0.06, 0.06, hx - 0.9, 1.02, z - 0.06, brass, seg=8); D.cyl(0.012, 0.05, hx - 0.9, 1.02, z - 0.035, brass, axis='z', seg=6)
        for y in (0.25, 1.9): D.box(0.02, 0.1, 0.045, hx - 0.01, y, z + 0.01, brass)
    idoor(-4.3, white); idoor(1.2, white)
    for (x, z, sg) in ((-0.2, -3.631, -1), (-3.1, -7.581, -1), (2.38, -7.581, -1), (0.9, -7.419, 1)):                    # light switches
        D.box(0.075, 0.12, 0.012, x, 1.25, z, cream); D.box(0.012, 0.03, 0.02, x, 1.26, z + sg * 0.008, white)
    for (x, y, z, m) in ((-3, 2.93, -5.5, lamp_on), (1.5, 2.93, -5.5, lamp_cold), (-3.5, 2.93, -9, lamp_on), (1, 2.93, -9, lamp_cold)):      # ceiling fixtures
        D.cyl(0.2, 0.03, x, 2.985, z, brass, seg=14); D.sph(0.36, 0.14, 0.36, x, 2.94, z, m, seg=14)

    # ------------------------------------------------ living room
    for (w, d, m, y) in ((2.8, 2.6, rug1, 0.026), (2.5, 2.3, rug2, 0.03), (2.2, 2.0, rug1, 0.034), (1.2, 1.0, rug3, 0.038)): F.box(w, 0.012, d, -3.4, y, -5.6, m)
    for i in range(14):
        for z in (-6.92, -4.28): D.box(0.02, 0.008, 0.08, -4.75 + i * 0.207, 0.024, z, rug2)                       # fringe
    # sofa (back to the kitchen, facing the TV)
    D.box(0.9, 0.12, 1.9, -2.3, 0.2, -5.6, sofa); F.box(0.26, 0.62, 1.9, -1.93, 0.56, -5.6, sofa)
    for z in (-6.62, -4.58): F.box(0.92, 0.5, 0.2, -2.3, 0.45, z, sofa); F.box(0.94, 0.07, 0.24, -2.3, 0.72, z, sofa)
    for z in (-6.08, -5.6, -5.12): F.box(0.68, 0.17, 0.5, -2.4, 0.36, z, sofa2); F.box(0.17, 0.42, 0.5, -2.1, 0.62, z, sofa2)
    F.box(0.14, 0.34, 0.36, -2.2, 0.62, -6.3, pillow, ry=14); F.box(0.14, 0.32, 0.34, -2.22, 0.6, -4.9, rug2, ry=-12)
    for (dx, dz) in ((-0.38, -0.88), (0.38, -0.88), (-0.38, 0.88), (0.38, 0.88)): D.cyl(0.03, 0.14, -2.3 + dx, 0.07, -5.6 + dz, woodd, r2=0.022, seg=8)
    F.box(0.5, 0.03, 0.9, -2.25, 0.47, -5.2, M('hm_blanket', (0.5, 0.42, 0.25), rough=1.0), ry=8)                   # throw blanket
    # coffee table
    D.box(0.7, 0.04, 1.1, -3.4, 0.42, -5.6, wood); D.box(0.6, 0.025, 1.0, -3.4, 0.16, -5.6, wood)
    for (dx, dz) in ((-0.3, -0.5), (0.3, -0.5), (-0.3, 0.5), (0.3, 0.5)): D.box(0.05, 0.4, 0.05, -3.4 + dx, 0.2, -5.6 + dz, wood)
    D.cyl(0.045, 0.09, -3.55, 0.485, -5.3, white, seg=12); D.cyl(0.036, 0.008, -3.55, 0.527, -5.3, M('hm_coffee', (0.07, 0.035, 0.015), rough=0.2), seg=12); D.seg((-3.505, 0.5, -5.3), (-3.48, 0.47, -5.3), 0.008, white)
    D.box(0.16, 0.025, 0.05, -3.2, 0.452, -5.65, black, ry=20); D.cyl(0.07, 0.025, -3.15, 0.452, -5.15, steel, seg=12)       # remote, ashtray
    for i in range(3): D.box(0.21, 0.012, 0.28, -3.22, 0.447 + i * 0.012, -5.95, [paper, books[1], books[3]][i], ry=5 * i - 8)
    # console TV (the code puts live static on the screen plane at x -4.762, y 0.53, z -5.65)
    TZ = -5.45
    D.box(0.55, 0.75, 1.3, -5.07, 0.515, TZ, wood); D.box(0.58, 0.04, 1.34, -5.07, 0.91, TZ, woodd); D.box(0.5, 0.03, 1.26, -5.07, 0.155, TZ, woodd)
    for (dx, dz) in ((-0.2, -0.58), (0.2, -0.58), (-0.2, 0.58), (0.2, 0.58)): D.cyl(0.025, 0.14, -5.07 + dx, 0.07, TZ + dz, woodd, r2=0.035, seg=8)
    D.box(0.02, 0.64, 0.84, -4.79, 0.53, TZ - 0.2, steel); D.box(0.03, 0.58, 0.78, -4.782, 0.53, TZ - 0.2, black)
    D.box(0.02, 0.64, 0.3, -4.79, 0.53, TZ + 0.46, woodl)
    for (y, r) in ((0.74, 0.05), (0.58, 0.05), (0.45, 0.028), (0.38, 0.028)): D.cyl(r, 0.035, -4.77, y, TZ + 0.46, steel, axis='x', seg=12); D.box(0.02, 0.012, r * 1.2, -4.748, y, TZ + 0.46, black)
    for i in range(6): D.box(0.012, 0.008, 0.22, -4.779, 0.31 - i * 0.016, TZ + 0.46, black)
    D.box(0.2, 0.03, 0.12, -5.07, 0.945, TZ + 0.1, black); D.seg((-5.07, 0.96, TZ + 0.1), (-5.2, 1.5, TZ - 0.2), 0.006, chrome); D.seg((-5.07, 0.96, TZ + 0.1), (-5.15, 1.46, TZ + 0.4), 0.006, chrome)
    D.box(0.3, 0.02, 0.4, -5.05, 0.94, TZ - 0.38, paper); D.box(0.12, 0.16, 0.03, -5.1, 1.01, TZ + 0.5, woodl); D.box(0.1, 0.14, 0.012, -5.09, 1.01, TZ + 0.515, paper)
    # floor lamp
    D.cyl(0.15, 0.03, -4.9, 0.015, -4.1, brass, seg=14); D.cyl(0.014, 1.5, -4.9, 0.77, -4.1, brass, seg=8); D.cyl(0.26, 0.34, -4.9, 1.66, -4.1, shade, r2=0.15, seg=16); D.sph(0.09, 0.12, 0.09, -4.9, 1.6, -4.1, lamp_on, seg=8)
    D.seg((-4.9, 0.03, -4.1), (-5.3, 0.02, -3.8), 0.006, black); D.box(0.07, 0.11, 0.012, -5.37, 0.3, -3.9, cream)
    # bookshelf against the back wall
    D.box(0.03, 2.0, 0.3, -3.085, 1.0, -7.27, wood); D.box(0.03, 2.0, 0.3, -1.515, 1.0, -7.27, wood); D.box(1.6, 0.03, 0.3, -2.3, 1.985, -7.27, wood); D.box(1.6, 0.08, 0.3, -2.3, 0.04, -7.27, wood); D.box(1.6, 2.0, 0.015, -2.3, 1.0, -7.4, woodd)
    for s_ in range(5):
        sy = 0.08 + s_ * 0.38
        if s_: D.box(1.54, 0.025, 0.29, -2.3, sy, -7.27, wood)
        x = -3.05
        while x < -1.6:
            if random.random() < 0.13: x += random.uniform(0.08, 0.22); continue
            t = random.uniform(0.025, 0.06); hh = random.uniform(0.2, 0.31); lean = random.choice([0, 0, 0, 0, 7, -6])
            if x + t > -1.55: break
            D.box(t, hh, random.uniform(0.16, 0.22), x + t / 2, sy + 0.0125 + hh / 2, -7.25, random.choice(books), rz=lean); x += t + 0.004 + (0.03 if lean else 0)
    D.sph(0.16, 0.16, 0.16, -1.8, 2.08, -7.27, terra, seg=10); D.box(0.2, 0.26, 0.04, -2.8, 2.13, -7.3, woodl); D.box(0.16, 0.22, 0.01, -2.8, 2.13, -7.278, paper)
    # plant
    D.cyl(0.2, 0.3, -0.95, 0.15, -7.0, terra, r2=0.26, seg=12); D.cyl(0.24, 0.03, -0.95, 0.3, -7.0, M('hm_soil', (0.05, 0.03, 0.02), rough=1.0), seg=12)
    for i in range(9):
        a = i * 0.7; r = 0.12 + 0.04 * (i % 3); tip = (-0.95 + math.cos(a) * (r + 0.3), 0.75 + 0.12 * (i % 4), -7.0 + math.sin(a) * (r + 0.3))
        D.seg((-0.95 + math.cos(a) * 0.05, 0.3, -7.0 + math.sin(a) * 0.05), tip, 0.008, leaf); F.sph(0.2, 0.03, 0.34, tip[0], tip[1], tip[2], leaf, seg=8)
    # wall things: frames behind the code's text planes, clock, shelf
    D.box(0.03, 0.72, 1.02, -5.365, 1.9, -4.6, woodd)
    D.box(0.58, 0.48, 0.03, -2.2, 1.6, -3.642, woodd)
    D.cyl(0.29, 0.04, -4.95, 2.35, -3.645, woodd, axis='z', seg=24); D.cyl(0.26, 0.02, -4.95, 2.35, -3.665, cream, axis='z', seg=24)
    D.box(0.22, 0.03, 0.6, -5.26, 1.05, -6.6, wood); D.box(0.03, 0.12, 0.03, -5.34, 0.98, -6.85, wood); D.box(0.03, 0.12, 0.03, -5.34, 0.98, -6.35, wood)
    D.cyl(0.05, 0.14, -5.26, 1.135, -6.42, terra, seg=10); D.box(0.1, 0.14, 0.02, -5.28, 1.135, -6.78, brass)

    # ------------------------------------------------ kitchen
    # base cabinets + counter, sink, stove, fridge along the right wall
    D.box(0.58, 0.82, 2.05, 3.07, 0.49, -5.575, cab); D.box(0.5, 0.08, 2.05, 3.1, 0.04, -5.575, woodd); D.box(0.64, 0.04, 2.09, 3.05, 0.92, -5.575, formica)
    for i in range(4):
        z = -6.35 + i * 0.5; D.box(0.02, 0.6, 0.46, 2.77, 0.42, z, cab); D.box(0.025, 0.014, 0.12, 2.755, 0.66, z, brass); D.box(0.02, 0.14, 0.46, 2.77, 0.82, z, cab); D.box(0.025, 0.014, 0.1, 2.755, 0.82, z, brass)
    D.box(0.42, 0.02, 0.62, 3.05, 0.94, -5.0, steel); D.box(0.32, 0.012, 0.5, 3.05, 0.952, -5.0, dmetal); D.cyl(0.03, 0.006, 3.05, 0.96, -5.0, chrome, seg=10)                 # sink
    D.cyl(0.014, 0.2, 3.27, 1.04, -5.0, chrome, seg=8); D.seg((3.27, 1.14, -5.0), (3.1, 1.12, -5.0), 0.012, chrome); D.seg((3.1, 1.12, -5.0), (3.1, 1.06, -5.0), 0.012, chrome)
    for z in (-5.12, -4.88): D.cyl(0.02, 0.04, 3.27, 0.96, z, chrome, seg=8)
    D.box(0.34, 0.7, 1.0, 3.2, 2.2, -6.1, cab)                                                                         # upper cabinets
    for z in (-6.34, -5.86): D.box(0.02, 0.62, 0.44, 3.025, 2.2, z, cab); D.box(0.025, 0.1, 0.014, 3.01, 1.98, z + 0.15, brass)
    D.box(0.24, 0.3, 0.3, 3.15, 1.09, -6.3, harvest); D.box(0.2, 0.03, 0.03, 3.05, 1.2, -6.3, black)                    # toaster
    D.cyl(0.07, 0.2, 3.15, 1.04, -5.8, orange, seg=10); D.cyl(0.05, 0.03, 3.15, 1.155, -5.8, white, seg=10)             # the juice that is not your medication
    # stove
    D.box(0.62, 0.9, 0.74, 3.05, 0.45, -4.14, avocado); D.box(0.02, 0.5, 0.6, 2.735, 0.42, -4.14, black); D.cyl(0.012, 0.56, 2.71, 0.72, -4.14, chrome, axis='z', seg=6)
    D.box(0.64, 0.03, 0.76, 3.05, 0.915, -4.14, dmetal); D.box(0.08, 0.2, 0.74, 3.32, 1.03, -4.14, avocado)
    for (dx, dz) in ((-0.14, -0.18), (0.14, -0.18), (-0.14, 0.18), (0.14, 0.18)): D.cyl(0.09, 0.015, 3.03 + dx, 0.937, -4.14 + dz, black, seg=12); D.cyl(0.05, 0.02, 3.03 + dx, 0.94, -4.14 + dz, dmetal, seg=10)
    for i in range(4): D.cyl(0.022, 0.03, 3.275, 1.06, -4.4 + i * 0.17, white, axis='x', seg=8)
    D.cyl(0.11, 0.1, 3.17, 0.995, -4.32, steel, seg=12); D.seg((3.06, 1.0, -4.32), (2.9, 1.0, -4.32), 0.012, black)        # pot
    D.box(0.5, 0.14, 0.74, 3.1, 1.78, -4.14, avocado); D.box(0.4, 0.3, 0.5, 3.15, 2.0, -4.14, avocado)                    # hood
    # fridge (front face at x 2.45 for the code's note)
    D.box(0.8, 1.86, 0.7, 2.86, 0.95, -7.02, harvest); D.box(0.03, 0.56, 0.68, 2.455, 1.58, -7.02, harvest); D.box(0.03, 1.2, 0.68, 2.455, 0.66, -7.02, harvest)
    D.box(0.03, 0.3, 0.03, 2.43, 1.5, -6.74, chrome); D.box(0.03, 0.5, 0.03, 2.43, 1.0, -6.74, chrome); D.box(0.7, 0.06, 0.6, 2.9, 0.03, -7.02, black)
    D.box(0.3, 0.2, 0.26, 2.86, 1.98, -7.02, M('hm_cereal', (0.6, 0.2, 0.1), rough=0.9))
    # table + two chairs
    D.box(1.2, 0.04, 0.9, 0.9, 0.755, -5.4, formica); D.box(1.22, 0.03, 0.92, 0.9, 0.73, -5.4, chrome)
    for (dx, dz) in ((-0.52, -0.37), (0.52, -0.37), (-0.52, 0.37), (0.52, 0.37)): D.cyl(0.02, 0.72, 0.9 + dx, 0.36, -5.4 + dz, chrome, seg=8)
    for (cz, sg) in ((-4.6, 1), (-6.2, -1)):
        F.box(0.42, 0.06, 0.42, 0.9, 0.46, cz, harvest)
        for (dx, dz) in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)): D.cyl(0.014, 0.44, 0.9 + dx, 0.22, cz + dz, chrome, seg=6)
        for dx in (-0.18, 0.18): D.cyl(0.014, 0.5, 0.9 + dx, 0.72, cz + sg * 0.2, chrome, seg=6)
        F.box(0.42, 0.26, 0.04, 0.9, 0.84, cz + sg * 0.2, harvest)
    D.cyl(0.13, 0.015, 0.9, 0.783, -5.4, white, seg=16); D.cyl(0.09, 0.006, 0.9, 0.792, -5.4, enamel, seg=16); D.box(0.015, 0.006, 0.16, 1.07, 0.778, -5.4, steel); D.box(0.015, 0.006, 0.16, 0.73, 0.778, -5.4, steel)
    D.cyl(0.035, 0.11, 1.15, 0.83, -5.6, orange, seg=10); D.cyl(0.037, 0.03, 1.15, 0.9, -5.6, white, seg=10)                # the orange bottle on the table
    D.cyl(0.12, 0.07, 0.55, 0.81, -5.15, woodl, r2=0.16, seg=12)
    for (dx, dz, m) in ((0, 0, orange), (0.07, 0.04, M('hm_apple', (0.5, 0.06, 0.05), rough=0.4)), (-0.05, 0.06, M('hm_banana', (0.75, 0.6, 0.1), rough=0.6))): F.sph(0.09, 0.09, 0.09, 0.55 + dx, 0.87, -5.15 + dz, m, seg=8)
    # wall phone, calendar backing, clock-radio
    PX = 0.0
    D.box(0.14, 0.24, 0.06, PX, 1.5, -3.655, harvest); D.cyl(0.05, 0.02, PX, 1.47, -3.695, white, axis='z', seg=12); D.box(0.05, 0.22, 0.05, PX + 0.1, 1.5, -3.71, harvest); D.sph(0.07, 0.06, 0.06, PX + 0.1, 1.61, -3.72, harvest, seg=8); D.sph(0.07, 0.06, 0.06, PX + 0.1, 1.39, -3.72, harvest, seg=8)
    pts = [(PX + 0.1, 1.36, -3.72)] + [(PX + 0.1 + 0.03 * math.sin(i * 1.7), 1.3 - i * 0.07, -3.72 + 0.02 * math.cos(i * 1.3)) for i in range(1, 9)]
    for a, b_ in zip(pts, pts[1:]): D.seg(a, b_, 0.007, black, n=5)
    D.box(0.5, 0.62, 0.02, 0.45, 2.0, -3.636, white)                                                                    # calendar backing

    # ------------------------------------------------ bedroom (bed in the back-left corner so the floor by the window is walkable)
    BX, BZ = -4.55, -9.3
    F.box(1.7, 0.012, 1.7, -2.9, 0.03, -9.0, M('hm_rug_plum', (0.2, 0.13, 0.25), rough=1.0))
    D.box(1.5, 0.22, 2.0, BX, 0.21, BZ, wood); D.box(1.5, 0.95, 0.07, BX, 0.6, BZ - 1.04, wood); D.box(1.3, 0.5, 0.02, BX, 0.72, BZ - 1.0, woodl); D.box(1.5, 0.45, 0.06, BX, 0.33, BZ + 1.03, wood)
    for (dx, dz) in ((-0.7, -0.97), (0.7, -0.97), (-0.7, 0.97), (0.7, 0.97)): D.box(0.08, 0.1, 0.08, BX + dx, 0.05, BZ + dz, woodd)
    F.box(1.42, 0.22, 1.94, BX, 0.43, BZ, sheet); F.box(1.5, 0.12, 1.35, BX, 0.56, BZ + 0.28, duvet); F.box(1.52, 0.1, 0.24, BX, 0.585, BZ - 0.42, sheet)
    for dx in (-0.36, 0.36): F.sph(0.6, 0.17, 0.4, BX + dx, 0.62, BZ - 0.73, sheet, seg=12)
    F.box(0.7, 0.05, 0.5, BX + 0.25, 0.64, BZ + 0.6, M('hm_jumpsuit', (0.55, 0.36, 0.1), rough=1.0), ry=18)                 # your other jumpsuit, folded
    NX = -3.5
    D.box(0.45, 0.56, 0.42, NX, 0.3, -9.95, wood); D.box(0.48, 0.03, 0.45, NX, 0.595, -9.95, woodd)
    for y in (0.2, 0.42): D.box(0.39, 0.17, 0.02, NX, y, -9.735, woodl); D.sph(0.035, 0.035, 0.035, NX, y, -9.72, brass, seg=6)
    D.cyl(0.06, 0.03, NX - 0.1, 0.625, -10.02, brass, seg=10); D.cyl(0.012, 0.22, NX - 0.1, 0.74, -10.02, brass, seg=6); D.cyl(0.12, 0.17, NX - 0.1, 0.9, -10.02, shade, r2=0.07, seg=12)
    D.box(0.3, 0.13, 0.1, NX + 0.15, 0.68, -9.82, woodd)                                                                 # alarm clock body behind the code's digits
    D.cyl(0.035, 0.1, NX - 0.02, 0.66, -9.82, white, seg=8)                                                              # water glass
    # wardrobe on the divider wall, doors facing the room
    D.box(0.6, 2.0, 1.2, -1.875, 1.0, -9.5, wood); D.box(0.64, 0.06, 1.26, -1.875, 2.03, -9.5, woodd); D.box(0.6, 0.08, 1.2, -1.875, 0.04, -9.5, woodd)
    for z in (-9.8, -9.2): D.box(0.02, 1.8, 0.56, -2.185, 1.02, z, woodl); D.box(0.012, 1.5, 0.4, -2.197, 1.02, z, wood)
    for z in (-9.54, -9.46): D.cyl(0.012, 0.16, -2.21, 1.05, z, brass, seg=6)
    D.box(0.5, 0.22, 0.4, -1.9, 2.17, -9.7, M('hm_box', (0.4, 0.3, 0.18), rough=1.0)); D.box(0.4, 0.14, 0.5, -1.9, 2.13, -9.2, books[5])
    # dresser + mirror
    D.box(1.2, 0.84, 0.45, -2.2, 0.47, -7.83, wood); D.box(1.24, 0.03, 0.48, -2.2, 0.905, -7.83, woodd)
    for (i, y) in enumerate((0.2, 0.47, 0.74)):
        D.box(1.12, 0.23, 0.02, -2.2, y, -8.06, woodl)
        for dx in (-0.3, 0.3): D.sph(0.04, 0.04, 0.04, -2.2 + dx, y, -8.08, brass, seg=6)
    for (dx, dz) in ((-0.55, -0.18), (0.55, -0.18), (-0.55, 0.18), (0.55, 0.18)): D.box(0.06, 0.06, 0.06, -2.2 + dx, 0.03, -7.83 + dz, woodd)
    D.box(0.9, 1.0, 0.035, -2.2, 1.55, -7.6, woodd); D.box(0.8, 0.9, 0.012, -2.2, 1.55, -7.622, mirror)
    D.cyl(0.04, 0.12, -2.6, 0.98, -7.85, M('hm_cologne', (0.2, 0.3, 0.25), rough=0.2), seg=8); D.box(0.2, 0.03, 0.14, -1.95, 0.935, -7.85, woodl); D.box(0.16, 0.12, 0.02, -2.25, 0.98, -7.7, brass)
    D.box(0.03, 0.46, 0.56, -5.365, 1.7, -9.5, woodd)                                                                   # frame behind SITE 0
    F.box(0.7, 0.3, 0.32, -3.0, 0.17, -8.55, M('hm_duffel', (0.12, 0.14, 0.1), rough=1.0), ry=15)                          # the bag you never unpack
    F.box(0.28, 0.1, 0.1, -3.55, 0.07, -8.75, black, ry=20); F.box(0.28, 0.1, 0.1, -3.42, 0.07, -8.9, black, ry=-10)       # boots by the bed

    # ------------------------------------------------ bathroom
    D.box(0.5, 0.8, 0.9, 3.1, 0.4, -9.0, white); D.box(0.54, 0.05, 0.94, 3.09, 0.825, -9.0, enamel); D.ecyl(0.38, 0.03, 0.54, 3.07, 0.86, -9.0, enamel, seg=16); D.ecyl(0.3, 0.008, 0.46, 3.07, 0.877, -9.0, M('hm_basin', (0.30, 0.36, 0.38), rough=0.15), seg=16); D.cyl(0.02, 0.006, 3.07, 0.883, -9.0, chrome, seg=8)
    for z in (-9.22, -8.78): D.box(0.02, 0.6, 0.4, 2.84, 0.4, z, white); D.sph(0.035, 0.035, 0.035, 2.82, 0.55, z + (0.14 if z < -9 else -0.14), chrome, seg=6)
    D.cyl(0.014, 0.14, 3.28, 0.92, -9.0, chrome, seg=8); D.seg((3.28, 0.99, -9.0), (3.14, 0.97, -9.0), 0.012, chrome)
    for z in (-9.12, -8.88): D.cyl(0.022, 0.04, 3.28, 0.87, z, chrome, seg=8)
    D.cyl(0.03, 0.14, 3.2, 0.92, -8.68, M('hm_soap', (0.35, 0.6, 0.4), rough=0.3), seg=8); D.cyl(0.04, 0.1, 3.22, 0.9, -9.32, white, seg=8)
    for (dx, c_) in ((-0.01, orange), (0.02, tile_c)): D.seg((3.22 + dx, 0.9, -9.32), (3.2 + dx * 3, 1.05, -9.3 + dx), 0.006, c_, n=5)        # toothbrushes
    # medicine cabinet body (open front; the door is its own object on a hinge)
    D.box(0.03, 0.64, 0.64, 3.355, 1.75, -9.0, white); D.box(0.3, 0.025, 0.64, 3.2, 1.44, -9.0, white); D.box(0.3, 0.025, 0.64, 3.2, 2.06, -9.0, white); D.box(0.3, 0.64, 0.025, 3.2, 1.75, -9.31, white); D.box(0.3, 0.64, 0.025, 3.2, 1.75, -8.69, white)
    D.box(0.26, 0.012, 0.59, 3.21, 1.55, -9.0, glass_frost); D.box(0.26, 0.012, 0.59, 3.21, 1.82, -9.0, glass_frost)
    for (z, m, hh) in ((-9.2, white, 0.1), (-8.82, M('hm_bottle_brown', (0.2, 0.09, 0.03), rough=0.2), 0.13), (-8.9, enamel, 0.08)): D.cyl(0.03, hh, 3.22, 1.826 + hh / 2, z, m, seg=8)
    D.box(0.1, 0.05, 0.16, 3.22, 1.48, -8.85, paper); D.cyl(0.028, 0.09, 3.24, 1.6, -9.22, tile_c, seg=8)
    # toilet
    D.box(0.42, 0.4, 0.2, 1.2, 0.62, -10.24, enamel); D.box(0.44, 0.04, 0.22, 1.2, 0.84, -10.24, enamel); D.box(0.02, 0.02, 0.06, 1.0, 0.76, -10.13, chrome)
    F.sph(0.4, 0.34, 0.54, 1.2, 0.26, -9.92, enamel, seg=14); D.cyl(0.15, 0.2, 1.2, 0.1, -9.98, enamel, r2=0.18, seg=12)
    F.sph(0.42, 0.05, 0.5, 1.2, 0.43, -9.9, enamel, seg=14); F.sph(0.4, 0.04, 0.48, 1.2, 0.46, -9.9, white, seg=14)
    D.cyl(0.05, 0.11, 1.75, 0.75, -10.33, paper, axis='x', seg=10); D.box(0.16, 0.02, 0.03, 1.75, 0.75, -10.36, chrome)
    D.cyl(0.012, 0.5, 0.78, 0.25, -10.25, chrome, seg=6); D.sph(0.14, 0.1, 0.14, 0.78, 0.06, -10.25, black, seg=8)        # plunger
    # tub with shower
    D.box(0.8, 0.14, 1.72, -1.0, 0.07, -9.2, enamel); D.box(0.62, 0.012, 1.54, -1.0, 0.3, -9.2, water); D.cyl(0.025, 0.01, -1.0, 0.145, -9.85, chrome, seg=8)
    for (sx_, sz_, x, z) in ((0.8, 0.1, -1.0, -10.01), (0.8, 0.1, -1.0, -8.39), (0.1, 1.72, -0.65, -9.2), (0.1, 1.72, -1.35, -9.2)): F.box(sx_, 0.56, sz_, x, 0.28, z, enamel)
    D.cyl(0.016, 0.1, -1.0, 0.72, -10.3, chrome, axis='z', seg=8); D.seg((-1.0, 0.72, -10.25), (-1.0, 0.66, -10.16), 0.018, chrome)
    for dx in (-0.12, 0.12): D.cyl(0.03, 0.04, -1.0 + dx, 0.86, -10.33, chrome, axis='z', seg=8)
    D.cyl(0.012, 1.1, -1.0, 1.55, -10.34, chrome, seg=6); D.seg((-1.0, 2.1, -10.34), (-1.0, 2.05, -10.15), 0.012, chrome); D.cyl(0.07, 0.05, -1.0, 2.03, -10.13, chrome, r2=0.03, seg=10)
    D.cyl(0.014, 1.76, -0.58, 2.15, -9.2, chrome, axis='z', seg=6)
    for i in range(11): F.b.add('cyl', (0.05, 0.1, 1.72 - 0.01 * (i % 3)), (-0.58 + 0.012 * (1 if i % 2 else -1), 9.98 - i * 0.085, 1.27), curt_white, seg=8, smooth=True)      # curtain pushed to the back
    for i in range(11): D.cyl(0.02, 0.006, -0.58, 2.15, -9.98 + i * 0.085, chrome, axis='z', seg=6)
    D.cyl(0.012, 0.6, 2.9, 1.35, -7.62, chrome, axis='x', seg=6)
    F.box(0.46, 0.6, 0.05, 2.9, 1.07, -7.63, towel); F.box(0.48, 0.14, 0.06, 2.9, 1.3, -7.64, towel)
    F.box(0.7, 0.025, 0.45, 0.1, 0.035, -9.2, towel); D.cyl(0.13, 0.3, 2.45, 0.15, -10.15, white, r2=0.15, seg=10)        # bathmat, bin
    D.box(0.05, 0.08, 0.6, 3.34, 2.35, -9.0, chrome); D.box(0.06, 0.06, 0.5, 3.28, 2.35, -9.0, lamp_cold)                    # vanity light

    # ------------------------------------------------ yard
    for (i, (z, w)) in enumerate(((-0.75, 0.85), (0.15, 0.85), (1.05, 0.9), (1.95, 0.8))): Y.box(1.3 - 0.06 * (i % 2), 0.05, w - 0.06, -1 + 0.03 * (i % 2), 0.028, z, gravel, ry=2 - i)
    def picket(x, z, along_x):
        Y.box(0.075 if along_x else 0.02, 0.78, 0.02 if along_x else 0.075, x, 0.49, z, trim)
        Y.box(0.053, 0.053, 0.02, x, 0.88, z, trim, rz=45) if along_x else Y.box(0.02, 0.053, 0.053, x, 0.88, z, trim, rx=45)
    fx = [-8 + i * 0.7 for i in range(14) if not (-2.3 < -8 + i * 0.7 < 0.3)]
    for x in fx: Y.box(0.11, 1.0, 0.11, x, 0.5, -1.2, trim); Y.cone(0.085, 0.1, x, 1.05, -1.2, trim, seg=4)
    for (x0, x1) in ((-8, -2.4), (0.4, 1.1)):
        for y in (0.3, 0.72): Y.box(x1 - x0, 0.06, 0.035, (x0 + x1) / 2, y, -1.17, trim)
        x = x0 + 0.14
        while x < x1 - 0.05:
            if min(abs(x - p) for p in fx) > 0.09: picket(x, -1.14, True)
            x += 0.14
    for i in range(9): Y.box(0.11, 1.0, 0.11, -8, 0.5, -1.2 - i * 1.5, trim); Y.cone(0.085, 0.1, -8, 1.05, -1.2 - i * 1.5, trim, seg=4)
    for y in (0.3, 0.72): Y.box(0.035, 0.06, 12.0, -7.97, y, -7.2, trim)
    z = -1.34
    while z > -13.15:
        if abs(((-1.2 - z) / 1.5) - round((-1.2 - z) / 1.5)) > 0.06: picket(-7.94, z, False)
        z -= 0.14
    # mailbox
    Y.box(0.1, 1.1, 0.1, 6.6, 0.55, 2.0, bark); Y.box(0.24, 0.03, 0.5, 6.6, 1.11, 2.0, bark); Y.box(0.2, 0.14, 0.46, 6.6, 1.2, 2.0, dmetal); Y.cyl(0.1, 0.46, 6.6, 1.27, 2.0, dmetal, axis='z', seg=12)
    Y.box(0.012, 0.16, 0.03, 6.71, 1.3, 1.9, door_red); Y.box(0.012, 0.07, 0.1, 6.71, 1.36, 1.93, door_red)
    # shrubs under the windows
    for (cx, cz) in ((-3.6, -3.0), (1.6, -3.0), (2.9, -2.95), (-4.9, -3.0)):
        for i in range(7): Y.sph(random.uniform(0.45, 0.75), random.uniform(0.4, 0.65), random.uniform(0.4, 0.6), cx + random.uniform(-0.45, 0.45), random.uniform(0.28, 0.52), cz + random.uniform(-0.12, 0.2), random.choice(pine), seg=7)
    # pines
    def tree(x, z, s):
        Y.cyl(0.26 * s, 2.2 * s, x, 1.1 * s, z, bark, r2=0.15 * s, seg=8)
        for (dx, dz) in ((0.2, 0.1), (-0.15, 0.18), (0.05, -0.22)): Y.seg((x, 0.05, z), (x + dx * s * 1.6, -0.05, z + dz * s * 1.6), 0.09 * s, bark, r2=0.03 * s, n=6)
        y = 1.5 * s; r = 2.25 * s; i = 0
        while r > 0.3 * s:
            hh = (1.9 - i * 0.12) * s
            Y.cone(r, hh, x + random.uniform(-0.06, 0.06) * s, y + hh / 2, z + random.uniform(-0.06, 0.06) * s, pine[i % 3], seg=9)
            for j in range(5):                                                                    # drooping bough tips break the cone silhouette
                a = i * 0.9 + j * 1.2566; Y.cone(0.38 * r, 0.5 * hh, x + math.cos(a) * r * 0.78, y + hh * 0.1, z + math.sin(a) * r * 0.78, pine[(i + j) % 3], seg=5)
            y += hh * 0.5; r *= 0.78; i += 1
    tree(-10, -6, 1.2); tree(7, -11, 1.0); tree(-12, 6, 0.8); tree(16, -4, 1.1)
    # street lamp
    Y.cyl(0.16, 0.5, 12.8, 0.25, 12, dmetal, r2=0.1, seg=10); Y.cyl(0.085, 4.7, 12.8, 2.6, 12, dmetal, r2=0.06, seg=10)
    arm = [(12.8, 4.9, 12), (12.6, 5.15, 12), (12.2, 5.25, 12), (11.7, 5.2, 12), (11.4, 5.08, 12)]
    for a, b_ in zip(arm, arm[1:]): Y.seg(a, b_, 0.05, dmetal, n=8)
    Y.box(0.62, 0.12, 0.26, 11.45, 5.0, 12, dmetal); Y.box(0.46, 0.05, 0.2, 11.45, 4.93, 12, lamp_cold)

    # ------------------------------------------------ exterior character
    shut = M('hm_shutter', (0.07, 0.10, 0.09), rough=0.7)
    for wx_ in (-3.6, 1.6):                                                                       # louvered shutters, one hangs crooked
        for sg in (-1, 1):
            cx = wx_ + sg * 0.97; crooked = (wx_ > 0 and sg > 0); zf = -3.29
            for dx in (-0.16, 0.16): E.box(0.045, 1.42, 0.035, cx + dx, 2.0, zf, shut, rz=(-4 if crooked else 0))
            for y in (1.31, 2.0, 2.69): E.box(0.3, 0.05, 0.035, cx, y, zf, shut, rz=(-4 if crooked else 0))
            for i in range(14):
                if abs(1.4 + i * 0.092 - 2.0) < 0.05: continue
                E.box(0.28, 0.012, 0.05, cx, 1.4 + i * 0.092, zf, shut, rx=-35, rz=(-4 if crooked else 0))
    mx_, mz_ = -1, -5.6                                                                           # TV antenna on the ridge
    E.cyl(0.02, 2.3, mx_, 8.1, mz_, metal, seg=8); E.box(0.12, 0.05, 0.12, mx_, 7.0, mz_, metal)
    E.cyl(0.012, 1.9, mx_, 8.95, mz_, chrome, axis='z', seg=6)
    for i in range(7): E.cyl(0.007, 1.15 - i * 0.12, mx_, 8.95, mz_ - 0.9 + i * 0.3, chrome, axis='x', seg=5)
    for sg in (-1, 1): E.seg((mx_, 8.6, mz_), (mx_ + sg * 0.5, 9.25, mz_ + 0.75), 0.007, chrome, n=5)
    for (dx, dz) in ((1.3, 0.9), (-1.3, 0.9), (0, -1.6)): E.seg((mx_, 8.3, mz_), (mx_ + dx, 6.9 - abs(dx) * SL + 0.06, mz_ + dz), 0.004, dmetal, n=4)      # guy wires
    E.seg((mx_, 7.2, mz_), (1.25, 6.0, -8.1), 0.006, black, n=5)                                                           # lead-in to the chimney side
    can = M('hm_trashcan', (0.20, 0.22, 0.22), rough=0.45, metal=0.7)                                                        # bins by the side wall
    for (bx_, bz_, tilt) in ((4.1, -4.4, 0), (4.15, -5.15, 0)):
        Y.cyl(0.27, 0.72, bx_, 0.36, bz_, can, r2=0.31, seg=14); Y.cyl(0.33, 0.04, bx_, 0.74, bz_, can, seg=14); Y.cyl(0.2, 0.05, bx_, 0.78, bz_, can, r2=0.12, seg=12); Y.box(0.1, 0.03, 0.03, bx_, 0.82, bz_, dmetal)
        for i in range(8): a_ = i * 0.785; Y.box(0.02, 0.6, 0.02, bx_ + math.cos(a_) * 0.295, 0.36, bz_ + math.sin(a_) * 0.295, can)
    Y.cyl(0.33, 0.04, 4.75, 0.03, -4.9, can, seg=14); F.box(0.5, 0.36, 0.4, 4.6, 0.19, -5.75, black, ry=20)                  # a lid on the ground, a bag that did not make it in
    E.box(0.05, 0.36, 0.26, 3.69, 1.5, -6.6, metal); E.cyl(0.09, 0.05, 3.73, 1.53, -6.6, glass_cold, axis='x', seg=12); E.cyl(0.02, 1.3, 3.69, 0.72, -6.6, metal, seg=6); E.cyl(0.02, 2.5, 3.69, 2.93, -6.6, metal, seg=6)   # electric meter
    Y.cyl(0.17, 0.3, -2.0, 0.29, -3.05, terra, r2=0.22, seg=12)                                                               # dead plant on the porch
    for i in range(6): a_ = i * 1.05; Y.seg((-2.0, 0.42, -3.05), (-2.0 + math.cos(a_) * 0.22, 0.62 + 0.07 * (i % 3), -3.05 + math.sin(a_) * 0.22), 0.007, bark, n=4)
    for i in range(3): F.box(0.34, 0.035, 0.26, -0.45 + i * 0.03, 0.16 + i * 0.036, -2.0 - i * 0.04, paper, ry=12 * i - 8)        # three days of newspapers
    Y.box(0.5, 0.5, 0.02, -6.4, 0.9, 1.6, M('hm_sign', (0.72, 0.68, 0.58), rough=0.8)); Y.box(0.05, 1.2, 0.05, -6.4, 0.6, 1.565, bark)    # yard sign backing (the code prints on it)

    ALL = (S, R, E, D, F, G, Y)
    obs = {k.name: k.build() for k in ALL}
    log('primitives ' + ', '.join('%s=%d' % (k.name, k.n) for k in ALL))

    # ------------------------------------------------ hinged parts (own objects, origin on the hinge)
    fd = K('HM_FrontDoor')                                                                           # hinge-local: x 0..1.17, y 0..2.28
    for (x, w) in ((0.08, 0.13), (1.105, 0.13), (0.5925, 0.1)): fd.box(w, 2.24, 0.045, x, 1.14, 0, door_red)
    for (y, hh) in ((0.14, 0.24), (1.0, 0.13), (1.62, 0.1), (2.2, 0.12)): fd.box(1.14, hh, 0.045, 0.5925, y, 0, door_red)
    for x in (0.34, 0.845):
        for (y, hh) in ((0.6, 0.66), (1.32, 0.48)): fd.box(0.4, hh, 0.022, x, y, 0, door_red); fd.box(0.28, hh - 0.12, 0.034, x, y, 0, door_red)
    for x in (0.26, 0.5925, 0.925): fd.box(0.25, 0.42, 0.012, x, 1.9, 0, glass_warm)
    for z in (-0.05, 0.05): fd.sph(0.07, 0.07, 0.07, 1.06, 1.05, z * 1.3, brass, seg=10); fd.box(0.06, 0.16, 0.012, 1.06, 1.05, z * 0.5, brass); fd.cyl(0.025, 0.012, 1.06, 1.28, z * 0.52, brass, axis='z', seg=8)
    fd.box(0.3, 0.06, 0.012, 0.5925, 0.98, 0.026, brass); fd.box(0.06, 0.1, 0.02, 0.5925, 1.55, 0.03, brass); fd.sph(0.05, 0.05, 0.03, 0.5925, 1.5, 0.04, brass, seg=8)
    for y in (0.25, 1.14, 2.0): fd.box(0.03, 0.1, 0.06, 0.005, y, 0, brass)
    obs['HM_FrontDoor'] = fd.build((-1.6, 0, -3.5))
    cd = K('HM_CabDoor')                                                                             # hinge-local: thin in x, z 0..0.62
    cd.box(0.025, 0.62, 0.62, 0, 0, 0.31, white); cd.box(0.012, 0.52, 0.52, -0.016, 0, 0.31, mirror)
    for (y, hh, z, d) in ((0.285, 0.05, 0.31, 0.62), (-0.285, 0.05, 0.31, 0.62), (0, 0.62, 0.025, 0.05), (0, 0.62, 0.595, 0.05)): cd.box(0.03, hh, d, -0.014, y, z, chrome)
    cd.box(0.03, 0.06, 0.02, -0.03, -0.12, 0.58, chrome)
    obs['HM_CabDoor'] = cd.build((3.05, 1.75, -9.31))

    # ------------------------------------------------ modifiers: chamfers and soft goods
    def bevel(ob, width, segs, weighted=False):
        m = ob.modifiers.new('Bevel', 'BEVEL'); m.width = width; m.segments = segs; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(35); m.use_clamp_overlap = True
        if weighted:
            for p in ob.data.polygons: p.use_smooth = True
            w = ob.modifiers.new('WN', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    bevel(obs['HM_Detail'], 0.006, 1); bevel(obs['HM_Ext'], 0.006, 1); bevel(obs['HM_Yard'], 0.006, 1); bevel(obs['HM_FrontDoor'], 0.006, 1); bevel(obs['HM_CabDoor'], 0.004, 1); bevel(obs['HM_Soft'], 0.03, 3, True)

    # ------------------------------------------------ optional: ambient occlusion baked to vertex colour
    if 'ao' in ARGS:
        t0 = time.time(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
        try: sc.world.light_settings.distance = 1.2
        except Exception: pass
        home = set(o.name for o in bpy.data.collections[C].all_objects); hidden = []
        for o in bpy.data.objects:
            if o.name not in home and not o.hide_render: o.hide_render = True; hidden.append(o)
        obs['HM_Glass'].hide_render = True
        for nm in ('HM_Shell', 'HM_Rooms', 'HM_Ext', 'HM_Detail', 'HM_Soft', 'HM_Yard', 'HM_FrontDoor'):
            ob = obs[nm]
            try:
                for o in bpy.context.view_layer.objects: o.select_set(False)
                ob.select_set(True); bpy.context.view_layer.objects.active = ob
                for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
                bm = bmesh.new(); bm.from_mesh(ob.data)
                for _ in range(3):
                    long = [e for e in bm.edges if e.calc_length() > 0.55]
                    if not long: break
                    bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=True)
                bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(ob.data); bm.free()
                me = ob.data; ca = me.color_attributes.get('Col') or me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = ca
                try: me.color_attributes.render_color_index = list(me.color_attributes).index(ca)
                except Exception: pass
                bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); log('AO ok %s verts=%d %.0fs' % (nm, len(me.vertices), time.time() - t0))
            except Exception: log('AO FAIL %s %s' % (nm, traceback.format_exc()[-500:]))
        obs['HM_Glass'].hide_render = False
        for o in hidden: o.hide_render = False

    os.makedirs(os.path.join(H.MODELS, 'home'), exist_ok=True)
    dg = bpy.context.evaluated_depsgraph_get(); tot = 0
    for nm, ob in obs.items():
        ev = ob.evaluated_get(dg); me = ev.to_mesh(); t = sum(len(p.vertices) - 2 for p in me.polygons); tot += t; log('%s tris %d' % (nm, t)); ev.to_mesh_clear()
    log('TOTAL tris %d' % tot)
    log('export %s' % (H.export(C, 'home/house.glb', animations=False),))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('SAVED'); log('DONE')
except Exception:
    log('FAIL ' + traceback.format_exc()[-1800:]); log('DONE')
