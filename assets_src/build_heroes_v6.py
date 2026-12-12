# DEAD AIR heroes v6: anatomy-driven bodies for hound / echo / warden / crawler on their EXISTING rigs (bones + NLA clips untouched).
# Run inside dead_air_assets.blend via MCP:  WHICH=['hound'] ; exec(open(path).read())
import bpy, bmesh, math, os, re, random
from mathutils import Vector
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
WHICH_FID = []
_w = globals().get('WHICH', None)
globals()['WHICH'] = []            # fidelity_v5 defines its functions without exporting when WHICH is empty
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\fidelity_v5.py").read())
globals()['WHICH'] = _w
random.seed(6)
M = H.mat
SHARP = re.compile(r'bone|claw|teeth|tooth|plate|chitin|iron|rivet|chain|skull|hair|nail|horn|spike|cage')

def seg(b, p0, p1, r0, r1, m, seg_n=10):
    """tapered limb segment from p0 to p1 (radii at each end)"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    if L < 1e-4: return
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    b.add('tcone', (r0 * 2, r1 * 2, L), tuple((p0 + p1) * 0.5), m, rot=tuple(math.degrees(a) for a in rot), seg=seg_n, smooth=True)
def ball(b, p, r, m, s=(1, 1, 1), seg_n=12):
    b.add('sph', (r * 2 * s[0], r * 2 * s[1], r * 2 * s[2]), tuple(p), m, seg=seg_n, smooth=True)
def spike(b, p, d, L, r, m, seg_n=5):
    p = Vector(p); d = Vector(d).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    b.add('cone', (r * 2, r * 2, L), tuple(p + d * (L * 0.5)), m, rot=tuple(math.degrees(a) for a in rot), seg=seg_n)

def autoweight(ob, arm, skip=('root',)):
    """each vertex → the two nearest bone segments, inverse-square blend (a cheap automatic-weights)"""
    bones = [b for b in arm.data.bones if b.name not in skip]
    segs = [(b.name, Vector(b.head_local), Vector(b.tail_local)) for b in bones]
    for vg in list(ob.vertex_groups): ob.vertex_groups.remove(vg)
    groups = {n: ob.vertex_groups.new(name=n) for n, _, _ in segs}
    def dist(p, a, c):
        ab = c - a; t = 0.0 if ab.length_squared < 1e-9 else max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return (p - (a + ab * t)).length
    for v in ob.data.vertices:
        ds = sorted(((dist(v.co, a, c), n) for n, a, c in segs))[:2]
        w = [1.0 / (d + 0.04) ** 2 for d, _ in ds]; s = sum(w)
        for (d, n), ww in zip(ds, w):
            if ww / s > 0.02: groups[n].add([v.index], ww / s, 'REPLACE')

def crease_sharp(ob):
    sharp_idx = {i for i, m in enumerate(ob.data.materials) if m and SHARP.search(m.name)}
    bm = bmesh.new(); bm.from_mesh(ob.data)
    cl = bm.edges.layers.float.get('crease_edge') or bm.edges.layers.float.new('crease_edge')
    for e in bm.edges:
        fs = e.link_faces; e[cl] = 1.0 if (fs and all(f.material_index in sharp_idx for f in fs)) else 0.0
    bm.to_mesh(ob.data); bm.free()

def rebuild(kind, build_fn, levels=2, disp=0.05):
    cname = 'CR_' + kind
    c = bpy.data.collections[cname]
    arm = [o for o in c.all_objects if o.type == 'ARMATURE'][0]
    for o in [o for o in c.all_objects if o.type == 'MESH']:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0: bpy.data.meshes.remove(me)
    b = H.B(kind, cname); build_fn(b)
    ob = b.build(arm)
    autoweight(ob, arm)
    crease_sharp(ob)
    creature_stack(ob, levels, disp)
    wet_materials(ob, True)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
    print(kind, 'base faces', len(ob.data.polygons), '-> evaluated', len(ev.data.polygons))
    print(H.export(cname, 'creatures/' + kind + '.glb'))

# ============================== HOLLOW HOUND ==============================
def build_hound(b):
    hide = M('hound_hide', (0.16, 0.13, 0.12), rough=0.34); bone = M('hound_bone', (0.78, 0.74, 0.62), rough=0.7)
    raw = M('hound_raw', (0.42, 0.08, 0.07), rough=0.35); sinew = M('hound_sinew', (0.3, 0.16, 0.14), rough=0.34)
    dark = M('hound_dark', (0.05, 0.05, 0.05), rough=0.34); glow = M('hound_glow', (0.3, 1.0, 0.5), emit=(0.3, 1.0, 0.5), estr=4.0, rough=0.34)
    claw = M('hound_claw', (0.2, 0.18, 0.15), rough=0.34); tooth = M('v4_teeth', (0.85, 0.8, 0.7), rough=0.5)
    # starved body: deep ribcage, sucked-in belly, high sharp pelvis
    ball(b, (0, -0.18, 0.8), 0.27, hide, s=(0.8, 1.25, 0.95))          # ribcage
    ball(b, (0, 0.22, 0.7), 0.17, hide, s=(0.95, 1.4, 0.9))           # belly (tucked)
    ball(b, (0, 0.5, 0.8), 0.19, hide, s=(0.95, 0.9, 0.95))           # pelvis
    for s in (-1, 1):
        ball(b, (s * 0.2, -0.36, 0.9), 0.12, raw, s=(0.8, 1.2, 1.2))   # shoulder blades, skin torn: raw muscle
        ball(b, (s * 0.2, 0.48, 0.68), 0.14, hide, s=(0.85, 1.25, 1.35))  # haunches
        ball(b, (s * 0.21, -0.3, 0.72), 0.07, sinew, s=(0.7, 1.6, 0.8))  # sinew strap to the front leg
    # ribs showing through the skin
    for i in range(6):
        y = -0.4 + i * 0.1
        for s in (-1, 1):
            b.add('box', (0.03, 0.045, 0.34), (s * 0.19, y, 0.72), bone, rot=(0, s * 22, 0), smooth=True)
    # spine ridge
    for i in range(9):
        y = -0.45 + i * 0.12; spike(b, (0, y, 0.98 + (0.03 if 2 < i < 6 else 0)), (0, 0.35, 1), 0.11 + (0.04 if 3 < i < 7 else 0), 0.028, bone)
    # neck and skull: long, low, jaw too long for the head
    seg(b, (0, -0.42, 0.86), (0, -0.85, 1.0), 0.11, 0.085, hide)
    ball(b, (0, -0.98, 1.0), 0.16, hide, s=(1.0, 1.35, 0.95))         # skull
    b.add('box', (0.15, 0.36, 0.13), (0, -1.2, 0.93), hide, smooth=True)  # muzzle
    b.add('box', (0.13, 0.32, 0.055), (0, -1.14, 0.8), hide, smooth=True)  # jaw (jaw bone)
    b.add('box', (0.12, 0.3, 0.02), (0, -1.16, 0.865), dark)                # mouth interior
    for s in (-1, 1):
        ball(b, (s * 0.085, -1.06, 1.03), 0.032, glow)                      # eyes
        spike(b, (s * 0.1, -0.86, 1.1), (s * 0.5, -0.1, 1), 0.16, 0.035, hide)  # ears
        for i in range(5):                                                   # teeth top + bottom
            spike(b, (s * 0.05, -1.05 - i * 0.055, 0.87), (0, 0, -1), 0.07, 0.014, tooth)
            spike(b, (s * 0.045, -1.07 - i * 0.055, 0.82), (0, 0, 1), 0.06, 0.012, tooth)
    # legs: shoulder → elbow → wrist → paw, thin like a greyhound, joints knobbed
    for s in (-1, 1):
        seg(b, (s * 0.17, -0.4, 0.8), (s * 0.17, -0.35, 0.42), 0.085, 0.055, hide)
        ball(b, (s * 0.17, -0.35, 0.42), 0.06, bone)
        seg(b, (s * 0.17, -0.35, 0.42), (s * 0.17, -0.42, 0.05), 0.05, 0.04, hide)
        ball(b, (s * 0.17, -0.47, 0.05), 0.07, hide, s=(1.1, 1.5, 0.6))
        seg(b, (s * 0.18, 0.45, 0.8), (s * 0.18, 0.55, 0.42), 0.1, 0.06, hide)
        ball(b, (s * 0.18, 0.5, 0.42), 0.065, bone)
        seg(b, (s * 0.18, 0.5, 0.42), (s * 0.18, 0.43, 0.05), 0.055, 0.04, hide)
        ball(b, (s * 0.18, 0.38, 0.05), 0.07, hide, s=(1.1, 1.5, 0.6))
        for leg_y, dy in ((-0.47, -0.42), (0.38, 0.43)):
            for i in range(3):
                spike(b, (s * (0.17 + (i - 1) * 0.045), leg_y - 0.08, 0.04), (0, -1, -0.2), 0.08, 0.014, claw)
    # tail: two bony segments, ends in a rattle of vertebrae
    seg(b, (0, 0.55, 0.8), (0, 1.0, 0.9), 0.06, 0.04, hide); seg(b, (0, 1.0, 0.9), (0, 1.45, 0.8), 0.04, 0.02, hide)
    for i in range(4): ball(b, (0, 1.1 + i * 0.09, 0.88 - i * 0.025), 0.025, bone)

# ============================== THE ECHO ==============================
def build_echo(b):
    skin = M('echo_skin', (0.55, 0.6, 0.5), rough=0.34); vein = M('echo_vein', (0.25, 0.18, 0.28), rough=0.34)
    mouth = M('echo_mouth', (0.02, 0.01, 0.01), rough=0.34); teeth = M('le_teeth', (0.8, 0.78, 0.7), rough=0.5); dark = M('echo_dark', (0.12, 0.1, 0.12), rough=0.34)
    # torso: narrow ribcage high, sunken stomach, hips wide and bony
    ball(b, (0, 0, 1.55), 0.2, skin, s=(1.8, 1.1, 0.9))                 # pelvis
    seg(b, (0, 0.02, 1.62), (0, 0.02, 2.05), 0.13, 0.17, skin)           # waist (sunken)
    ball(b, (0, -0.02, 2.35), 0.24, skin, s=(1.0, 0.75, 1.15))          # ribcage
    for i in range(5):                                                   # rib bands
        z = 2.15 + i * 0.09
        b.add('box', (0.46 - i * 0.02, 0.12, 0.025), (0, -0.05, z), vein, smooth=True)
    for i in range(8): ball(b, (0, 0.14 - (0.03 if i > 4 else 0), 1.62 + i * 0.13), 0.03, vein)  # spine knobs
    for s in (-1, 1):
        ball(b, (s * 0.31, -0.06, 2.5), 0.09, skin)                     # shoulders (pointed)
        seg(b, (s * 0.3, -0.06, 2.5), (s * 0.34, -0.06, 1.85), 0.06, 0.045, skin)
        ball(b, (s * 0.34, -0.06, 1.85), 0.05, vein)
        seg(b, (s * 0.34, -0.06, 1.85), (s * 0.36, -0.06, 1.15), 0.045, 0.035, skin)
        b.add('box', (0.09, 0.05, 0.16), (s * 0.37, -0.06, 1.07), skin, smooth=True)   # palm
        for i in range(5):                                               # fingers to the knees
            spike(b, (s * (0.33 + i * 0.02), -0.09 + (i - 2) * 0.012, 1.0), (s * 0.05, -0.05, -1), 0.34 + (0.06 if i in (1, 2) else 0), 0.012, skin, seg_n=6)
        seg(b, (s * 0.14, 0, 1.5), (s * 0.14, 0, 0.78), 0.085, 0.06, skin)
        ball(b, (s * 0.14, 0, 0.78), 0.06, vein)
        seg(b, (s * 0.14, 0, 0.78), (s * 0.14, 0, 0.1), 0.055, 0.04, skin)
        b.add('box', (0.1, 0.32, 0.06), (s * 0.14, -0.14, 0.05), skin, smooth=True)
        for i in range(4): spike(b, (s * (0.1 + i * 0.027), -0.3, 0.05), (0, -1, -0.15), 0.07, 0.01, skin, seg_n=5)
    # neck and head: too long, no eyes, a wide listening mouth, ear dishes
    seg(b, (0, -0.12, 2.55), (0, -0.22, 2.78), 0.07, 0.06, skin)
    ball(b, (0, -0.25, 2.98), 0.16, skin, s=(0.9, 1.05, 1.35))
    b.add('box', (0.2, 0.05, 0.04), (0, -0.4, 2.86), mouth)               # slit mouth
    for i in range(7):
        x = -0.075 + i * 0.025
        spike(b, (x, -0.4, 2.895), (0, 0, -1), 0.05, 0.007, teeth, seg_n=4); spike(b, (x + 0.012, -0.4, 2.825), (0, 0, 1), 0.045, 0.007, teeth, seg_n=4)
    for s in (-1, 1):
        b.add('tcone', (0.16, 0.05, 0.14), (s * 0.19, -0.26, 3.02), dark, rot=(0, s * 90, 0), seg=10, smooth=True)   # ear dishes
        b.add('tcone', (0.02, 0.09, 0.05), (s * 0.24, -0.26, 3.02), skin, rot=(0, s * 90, 0), seg=8)
    ball(b, (0, -0.42, 3.0), 0.05, skin, s=(1.4, 0.6, 1.0))              # brow ridge where eyes should be

# ============================== THE WARDEN ==============================
def build_warden(b):
    iron = M('warden_iron', (0.24, 0.24, 0.26), rough=0.34, metal=0.6); rust = M('warden_rust', (0.36, 0.17, 0.08), rough=0.34)
    cloth = M('warden_cloth', (0.12, 0.1, 0.09), rough=0.34); rivet = M('warden_rivet', (0.5, 0.5, 0.52), rough=0.3, metal=0.8)
    skull = M('warden_skull', (0.75, 0.7, 0.6), rough=0.34); core = M('warden_core', (1.0, 0.3, 0.05), emit=(1.0, 0.35, 0.05), estr=5.0, rough=0.34)
    chain = M('warden_chain', (0.3, 0.3, 0.32), rough=0.34, metal=0.7)
    # a corpse welded into a furnace suit: barrel chest, tiny head, arms too long
    ball(b, (0, 0, 2.35), 0.45, iron, s=(1.0, 0.8, 1.05))               # chest plate mass
    ball(b, (0, 0.06, 1.85), 0.34, rust, s=(1.05, 0.9, 0.8))            # gut
    ball(b, (0, 0, 1.6), 0.32, iron, s=(1.1, 0.8, 0.65))                # pelvis plate
    b.add('box', (0.9, 0.3, 0.16), (0, -0.05, 1.58), chain, smooth=True)  # belt
    for i in range(12): ball(b, (0.36 * math.cos(i * 0.52), 0.2 * math.sin(i * 0.52) - 0.05, 2.35 + 0.42 * math.sin(i * 0.9)), 0.022, rivet)
    ball(b, (0, -0.44, 2.35), 0.11, core)                               # furnace core
    for s in (-1, 1):
        b.add('box', (0.06, 0.2, 0.3), (s * 0.12, -0.44, 2.35), iron)      # core grate bars
        ball(b, (s * 0.62, 0, 2.8), 0.21, iron, s=(1.0, 0.9, 0.8))       # pauldrons
        for i in range(4): ball(b, (s * (0.5 + i * 0.07), -0.1, 2.9), 0.02, rivet)
        seg(b, (s * 0.6, 0, 2.75), (s * 0.63, 0, 2.1), 0.15, 0.12, rust)
        ball(b, (s * 0.63, 0, 2.1), 0.14, iron)
        seg(b, (s * 0.63, 0, 2.1), (s * 0.65, 0, 1.5), 0.13, 0.16, iron)     # gauntlet flares out
        b.add('box', (0.3, 0.32, 0.3), (s * 0.66, -0.02, 1.32), iron, smooth=True)   # fist
        for i in range(4): b.add('box', (0.06, 0.08, 0.07), (s * (0.56 + i * 0.065), -0.19, 1.4), rivet)
        seg(b, (s * 0.27, 0, 1.6), (s * 0.27, 0, 0.83), 0.17, 0.13, rust)
        ball(b, (s * 0.27, 0, 0.83), 0.14, iron)
        seg(b, (s * 0.27, 0, 0.83), (s * 0.27, 0, 0.12), 0.13, 0.12, iron)
        b.add('box', (0.34, 0.5, 0.2), (s * 0.27, -0.1, 0.1), iron, smooth=True)    # boot
        # hanging chains and cloth from the belt
        for i in range(3):
            b.add('box', (0.03, 0.03, 0.42 + i * 0.1), (s * (0.2 + i * 0.12), 0.12, 1.3 - i * 0.05), chain)
        b.add('box', (0.22, 0.02, 0.6), (s * 0.15, -0.16, 1.25), cloth)
    # head: bare skull in an iron cage, sunk into the collar
    ball(b, (0, -0.02, 3.12), 0.17, skull, s=(0.9, 1.0, 1.05))
    for s in (-1, 1): ball(b, (s * 0.06, -0.15, 3.15), 0.035, core)     # ember eyes
    for a in range(6):
        ang = a * 1.047; b.add('box', (0.025, 0.025, 0.5), (0.2 * math.cos(ang), 0.2 * math.sin(ang) - 0.02, 3.12), iron, rot=(0, 0, 0))
    b.add('box', (0.46, 0.46, 0.03), (0, -0.02, 3.38), iron, smooth=True)  # cage top plate
    b.add('box', (0.55, 0.5, 0.06), (0, -0.02, 2.86), iron, smooth=True)   # collar

# ============================== THE CRAWLER ==============================
def build_crawler(b):
    chitin = M('crawler_chitin', (0.18, 0.15, 0.13), rough=0.48); plate = M('crawler_plate', (0.26, 0.2, 0.15), rough=0.48)
    hair = M('crawler_hair', (0.08, 0.07, 0.06), rough=0.34); pale = M('crawler_pale', (0.72, 0.66, 0.6), rough=0.34)
    gum = M('crawler_gum', (0.4, 0.1, 0.12), rough=0.3); eye = M('crawler_eye', (0.05, 0.05, 0.05), rough=0.8); lid = M('crawler_lid', (0.5, 0.42, 0.38), rough=0.34)
    teeth = M('v3_teeth', (0.85, 0.8, 0.7), rough=0.5); glow = M('crawler_glow', (0.9, 0.85, 0.5), emit=(0.9, 0.85, 0.5), estr=3.0, rough=0.34)
    # body: armoured thorax, ridged abdomen, a human face pushed through the front
    ball(b, (0, 0.0, 0.55), 0.27, chitin, s=(1.0, 1.8, 0.85))            # cephalothorax
    for i in range(4): b.add('box', (0.5 - i * 0.04, 0.1, 0.06), (0, -0.35 + i * 0.22, 0.79 - i * 0.01), plate, smooth=True)   # dorsal plates
    ball(b, (0, 0.95, 0.5), 0.25, plate, s=(1.0, 1.6, 0.85))             # abdomen
    ball(b, (0, 1.55, 0.42), 0.17, plate, s=(1.0, 1.7, 0.85))            # abdomen tip
    for i in range(5): b.add('box', (0.46 - i * 0.05, 0.05, 0.42 - i * 0.04), (0, 0.65 + i * 0.22, 0.5 - i * 0.015), chitin, smooth=True)  # abdomen rings
    seg(b, (0, -0.45, 0.55), (0, -0.85, 0.6), 0.1, 0.08, pale)          # neck (skin, not shell)
    ball(b, (0, -1.0, 0.6), 0.16, pale, s=(0.95, 1.1, 1.1))             # head: pale human skull shape
    ball(b, (0, -1.12, 0.52), 0.1, pale, s=(1.1, 0.8, 0.7))             # jaw
    b.add('box', (0.14, 0.06, 0.05), (0, -1.2, 0.55), gum)
    for i in range(6):
        x = -0.05 + i * 0.02; spike(b, (x, -1.2, 0.575), (0, 0, -1), 0.04, 0.007, teeth, seg_n=4); spike(b, (x + 0.01, -1.2, 0.53), (0, 0, 1), 0.035, 0.006, teeth, seg_n=4)
    for i, (ex, ez, er) in enumerate(((-0.07, 0.68, 0.035), (0.07, 0.68, 0.035), (-0.03, 0.73, 0.022), (0.03, 0.73, 0.022), (-0.1, 0.62, 0.02), (0.1, 0.62, 0.02))):
        ball(b, (ex, -1.13, ez), er, eye); ball(b, (ex, -1.125, ez), er * 0.5, glow); ball(b, (ex, -1.11, ez + er * 0.6), er * 1.1, lid, s=(1.0, 0.5, 0.5))
    for s in (-1, 1):
        seg(b, (s * 0.2, -0.55, 0.55), (s * 0.38, -1.05, 0.38), 0.055, 0.045, pale)    # human arms
        ball(b, (s * 0.38, -1.05, 0.38), 0.045, lid)
        for i in range(3): spike(b, (s * (0.36 + i * 0.03), -1.05, 0.36), (s * 0.15, -0.9, -0.85), 0.42 - i * 0.05, 0.016, hair)   # claws
        for tag, y, kx in (('f', -0.4, 1.0), ('m1', -0.05, 1.1), ('m2', 0.3, 1.1), ('b', 0.7, 1.0)):
            hip = (s * 0.22, y, 0.55); knee = (s * 0.65, y, 0.95); foot = (s * kx, y, 0.0)
            seg(b, hip, knee, 0.06, 0.045, chitin); ball(b, knee, 0.055, plate); seg(b, knee, foot, 0.045, 0.018, chitin)
            for i in range(4):                                                            # leg hairs
                t = 0.25 + i * 0.18; p = Vector(knee).lerp(Vector(foot), t)
                spike(b, tuple(p), (s * 0.6, 0.4 * (1 if i % 2 else -1), 0.3), 0.07, 0.008, hair, seg_n=4)

which = _w
if which is None: which = ['hound', 'echo', 'warden', 'crawler']
for w in which:
    {'hound': lambda: rebuild('hound', build_hound), 'echo': lambda: rebuild('echo', build_echo), 'warden': lambda: rebuild('warden', build_warden, disp=0.03), 'crawler': lambda: rebuild('crawler', build_crawler, levels=1, disp=0.035)}[w]()
print('DONE', which)
