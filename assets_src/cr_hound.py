# HOLLOW HOUND - starved, half-flayed sighthound. Deep ribcage you can see through, tucked hollow belly, skull face, green light in the sockets and chest.
import math
from mathutils import Vector
from cr_lib import *

def build(K):
    s = K.S(); J = K.J; M = K.M
    hide = M('hide', (0.25, 0.2, 0.185), rough=0.85); raw = M('raw', (0.62, 0.16, 0.14), rough=0.45); sinew = M('sinew', (0.55, 0.3, 0.27), rough=0.5)
    bone = M('bone', (0.86, 0.8, 0.66), rough=0.6); dark = M('dark', (0.04, 0.03, 0.03), rough=1.0); teeth = M('teeth', (0.9, 0.86, 0.72), rough=0.35)
    glow = M('glow_eye', (0.4, 1.0, 0.55), emit=(0.3, 1.0, 0.45), estr=4.0); claw = M('claw', (0.14, 0.12, 0.1), rough=0.4); gum = M('gum', (0.4, 0.1, 0.12), rough=0.4)
    SP = 'spine'
    # ---- torso: pelvis -> hollow waist -> deep keel chest.  rows: y, centre z, half width, half height, squareness
    T = [(0.66, 0.80, 0.085, 0.09, 2.0), (0.52, 0.80, 0.15, 0.135, 2.2), (0.36, 0.815, 0.135, 0.125, 2.0), (0.18, 0.845, 0.1, 0.095, 1.9), (0.02, 0.83, 0.115, 0.125, 1.9),
         (-0.14, 0.775, 0.16, 0.2, 1.8), (-0.3, 0.745, 0.18, 0.245, 1.8), (-0.44, 0.76, 0.165, 0.225, 1.9), (-0.56, 0.81, 0.12, 0.15, 2.0)]
    s.sweep([((0, y, z), ra, rb, SP, q) for y, z, ra, rb, q in T], hide, n=16, caps=('round', 'round'))
    def tor(y): return interp(T, y)                                                       # -> [z, ra, rb, sq]
    # ribs: raised bone arcs over the chest, dark hollows between them
    for i, y in enumerate([-0.46, -0.38, -0.30, -0.22, -0.14, -0.06, 0.02]):
        z, ra, rb, q = tor(y)
        for sx in (1, -1):
            pts = []
            for a in range(20, 165, 18):                                                  # angle from the spine down to the sternum
                r = math.radians(a); pts.append(((sx * math.sin(r) * (ra + 0.006), y + 0.035 * math.sin(r), z + math.cos(r) * (rb + 0.006)), 0.013, 0.012, SP))
            s.sweep(pts, bone, n=5, caps=('round', 'round'))
        if i < 6:
            for sx in (1, -1):
                s.sph((0.03, 0.05, 0.19), (sx * (tor(y + 0.04)[1] - 0.006), y + 0.055, z - 0.03), dark, SP, seg=8)
    s.sph((0.1, 0.3, 0.12), (0, -0.2, 0.62), glow, SP, seg=10)                              # the light inside the chest, seen between the ribs
    # vertebrae along the back + raw strip
    for i in range(13):
        y = 0.6 - i * 0.092; z, ra, rb, q = tor(y)
        s.spike((0, y, z + rb - 0.012), (0, y + 0.025, z + rb + 0.05 + 0.02 * math.sin(i * 1.3)), 0.022, bone, SP, n=5)
    for sx in (1, -1): s.sweep([((sx * 0.05, 0.56, 0.9), 0.03, 0.02, SP), ((sx * 0.1, 0.5, 0.93), 0.028, 0.022, SP), ((sx * 0.15, 0.42, 0.9), 0.02, 0.016, SP)], bone, n=6)   # hip bones pushing through
    # ---- hips and shoulders (muscle masses that the legs come out of)
    for sx in (1, -1):
        s.sph((0.16, 0.34, 0.36), (sx * 0.15, 0.47, 0.7), hide, {SP: 0.5, 'upbl' if sx > 0 else 'upbr': 0.5}, seg=12, rot=(18, 0, 0))
        s.sph((0.13, 0.26, 0.34), (sx * 0.165, -0.4, 0.74), hide, {SP: 0.5, 'upfl' if sx > 0 else 'upfr': 0.5}, seg=12, rot=(-12, 0, 0))
        s.sph((0.03, 0.16, 0.09), (sx * 0.085, -0.37, 0.955), hide, SP, seg=8, rot=(-25, 0, sx * 14))        # shoulder blade under the skin
    # ---- legs
    for sx, up, lo in ((1, 'upfl', 'lofl'), (-1, 'upfr', 'lofr')):
        a, b = J[up]; c = J[lo][1]
        s.sweep([(a + Vector((0, 0, 0.05)), 0.07, 0.1, {SP: 0.4, up: 0.6}), (a.lerp(b, 0.35), 0.062, 0.088, up), (a.lerp(b, 0.75), 0.045, 0.06, up), (b + Vector((0, 0.03, 0)), 0.043, 0.055, {up: 0.6, lo: 0.4}),   # elbow knob
                 (b.lerp(c, 0.2), 0.034, 0.042, lo), (b.lerp(c, 0.6), 0.026, 0.03, lo), (b.lerp(c, 0.86), 0.03, 0.034, lo), (c + Vector((0, -0.01, 0.035)), 0.036, 0.04, lo)], hide, n=9, caps=(None, 'round'))
        s.sph((0.06, 0.07, 0.06), b + Vector((0, 0.045, 0.0)), bone, {up: 0.5, lo: 0.5}, seg=8)
        paw(s, c + Vector((0, -0.03, 0.03)), lo, hide, claw, sx)
    for sx, up, lo in ((1, 'upbl', 'lobl'), (-1, 'upbr', 'lobr')):
        a, b = J[up]; c = J[lo][1]; hock = Vector((b.x, b.y + 0.13, 0.21))
        s.sweep([(a + Vector((0, 0, 0.06)), 0.085, 0.15, {SP: 0.4, up: 0.6}), (a.lerp(b, 0.4) + Vector((0, -0.02, 0)), 0.075, 0.13, up), (a.lerp(b, 0.8), 0.052, 0.08, up), (b + Vector((0, -0.02, 0)), 0.045, 0.06, {up: 0.6, lo: 0.4}),   # stifle
                 (b.lerp(hock, 0.5), 0.034, 0.045, lo), (hock, 0.03, 0.04, lo), (hock.lerp(c, 0.5), 0.024, 0.028, lo), (c + Vector((0, -0.0, 0.04)), 0.032, 0.036, lo)], hide, n=9, caps=(None, 'round'))
        s.spike(hock + Vector((0, 0.01, 0.0)), hock + Vector((0, 0.07, 0.05)), 0.022, bone, lo, n=5)               # heel bone
        paw(s, c + Vector((0, -0.03, 0.03)), lo, hide, claw, sx)
    # ---- neck: thick at the shoulders, a rope of sinew
    na, nb = J['neck']
    s.sweep([((0, -0.5, 0.8), 0.115, 0.15, SP), (na.lerp(nb, 0.25) + Vector((0, 0, 0.0)), 0.095, 0.125, {'neck': 0.7, SP: 0.3}), (na.lerp(nb, 0.65), 0.075, 0.095, 'neck'), (nb + Vector((0, -0.02, 0.0)), 0.07, 0.085, {'neck': 0.5, 'head': 0.5})], hide, n=12, caps=(None, None))
    for sx in (1, -1): s.sweep([((sx * 0.06, -0.5, 0.72), 0.018, 0.018, SP), ((sx * 0.07, -0.68, 0.84), 0.016, 0.016, 'neck'), ((sx * 0.05, -0.86, 0.95), 0.014, 0.014, 'head')], sinew, n=5)
    # ---- skull: cranium -> long snout.  rows: y, z, half width, half height
    HD = 'head'
    SK = [(-0.8, 1.0, 0.07, 0.075), (-0.87, 1.015, 0.096, 0.09), (-0.95, 1.01, 0.094, 0.082), (-1.02, 0.985, 0.07, 0.06), (-1.1, 0.965, 0.05, 0.044), (-1.2, 0.95, 0.043, 0.036), (-1.275, 0.942, 0.04, 0.03)]
    s.sweep([((0, y, z), ra, rb, HD, 2.4) for y, z, ra, rb in SK], bone, n=12, caps=(None, 0.03))
    for sx in (1, -1):
        s.sph((0.058, 0.075, 0.062), (sx * 0.07, -0.985, 1.02), dark, HD, seg=8)              # socket
        s.sph((0.03, 0.03, 0.03), (sx * 0.086, -0.995, 1.022), glow, HD, seg=8)               # the light in it
        s.sweep([((sx * 0.05, -0.93, 1.085), 0.02, 0.014, HD), ((sx * 0.088, -0.985, 1.062), 0.018, 0.013, HD), ((sx * 0.07, -1.05, 1.02), 0.012, 0.01, HD)], bone, n=6)   # brow ridge over the socket
        s.sweep([((sx * 0.088, -0.92, 0.975), 0.012, 0.016, HD), ((sx * 0.098, -1.0, 0.965), 0.012, 0.018, HD), ((sx * 0.07, -1.09, 0.955), 0.01, 0.012, HD)], bone, n=5)  # cheekbone
        s.sweep([((sx * 0.06, -0.84, 1.06), 0.034, 0.012, HD), ((sx * 0.09, -0.79, 1.14), 0.03, 0.01, HD), ((sx * 0.105, -0.74, 1.2), 0.012, 0.006, HD)], hide, n=6)       # torn ear
        s.sph((0.024, 0.05, 0.022), (sx * 0.017, -1.275, 0.962), dark, HD, seg=6)             # nasal opening
        s.sweep([((sx * 0.06, -1.0, 0.928), 0.01, 0.012, HD), ((sx * 0.046, -1.14, 0.922), 0.009, 0.011, HD), ((sx * 0.028, -1.27, 0.922), 0.008, 0.01, HD)], gum, n=5)    # gum line
    s.sweep([((0, -0.88, 1.095), 0.012, 0.016, HD), ((0, -0.98, 1.08), 0.01, 0.012, HD), ((0, -1.08, 1.005), 0.008, 0.008, HD)], bone, n=5)   # sagittal crest
    jaw_teeth(s, (0, -1.0, 0.922), 0.046, 0.285, teeth, HD, count=19, length=0.04, r=0.0095, down=True, arc=(-66, 66), seed=2)
    for sx in (1, -1): s.spike((sx * 0.036, -1.25, 0.93), (sx * 0.04, -1.268, 0.835), 0.014, teeth, HD)   # canines
    # lower jaw
    JW = 'jaw'
    for sx in (1, -1):
        s.sweep([((sx * 0.07, -0.88, 0.93), 0.016, 0.03, {HD: 0.5, JW: 0.5}), ((sx * 0.062, -0.98, 0.875), 0.014, 0.022, JW), ((sx * 0.045, -1.12, 0.84), 0.013, 0.018, JW), ((sx * 0.02, -1.26, 0.825), 0.014, 0.016, JW)], bone, n=6)
    s.sweep([((0, -1.0, 0.855), 0.04, 0.008, JW), ((0, -1.13, 0.835), 0.03, 0.008, JW), ((0, -1.25, 0.822), 0.018, 0.008, JW)], gum, n=6)                      # floor of the mouth
    s.sweep([((0, -0.98, 0.875), 0.022, 0.01, JW), ((0, -1.1, 0.86), 0.02, 0.01, JW), ((0, -1.22, 0.85), 0.012, 0.006, JW)], raw, n=6)                         # tongue
    jaw_teeth(s, (0, -1.0, 0.845), 0.04, 0.262, teeth, JW, count=15, length=0.03, r=0.008, down=False, arc=(-58, 58), seed=5)
    for sx in (1, -1): s.spike((sx * 0.026, -1.235, 0.83), (sx * 0.028, -1.25, 0.9), 0.009, teeth, JW)
    # ---- tail: bare vertebrae
    s.limb(['tail', 'tail2'], [0.04, 0.026, 0.008], bone, n=7, caps=(None, 0.05), extra={SP: 0.6, 'tail': 0.4})
    for i in range(9):
        t = i / 9; b = 'tail' if t < 0.5 else 'tail2'; p = (J['tail'][0].lerp(J['tail'][1], t * 2) if t < 0.5 else J['tail2'][0].lerp(J['tail2'][1], t * 2 - 1))
        s.sph((0.06 - t * 0.04,) * 3, p, bone, b, seg=6)
    s.rough(0.006, 9.0, mats=[hide]); s.rough(0.002, 20.0, mats=[bone])
    def paint(co, no, mn):
        if mn == 'hide':
            g = mottle(co, 5.0, 0.62, 1.0) * mottle(co, 17.0, 0.85, 1.0, 3); low = 0.55 + 0.45 * fade(co.z, 0.0, 0.45)      # filthy lower legs
            red = fade(mottle(co, 3.2, 0, 1, 7), 0.62, 0.8)                                                                  # raw patches showing through
            return (g * low, g * low * (1 - 0.45 * red), g * low * (1 - 0.5 * red))
        if mn == 'bone':
            g = mottle(co, 11.0, 0.7, 1.0); blood = fade(co.y, -1.08, -1.26) * fade(co.z, 1.0, 0.94)                        # blood on the muzzle
            return (g * (1 - 0.45 * blood), g * (1 - 0.85 * blood), g * (0.9 - blood * 0.8))
        if mn == 'teeth': return (1.0, 0.92 - 0.3 * fade(co.y, -1.0, -1.3) * 0.3, 0.8)
        return None
    K.paint = paint
    K.views = [('head', None, 1, 55, 8, 1.1, (0, -1.0, 0.95)), ('ribs', None, 1, 90, 4, 1.5, (0, -0.2, 0.75))]
    return s

def paw(s, p, bone_, hide, claw, sx):
    """four splayed toes with claws, heel pad"""
    s.sph((0.075, 0.1, 0.05), p + Vector((0, 0.0, -0.005)), hide, bone_, seg=8)
    for i in range(4):
        f = (i - 1.5) / 1.5; b = p + Vector((f * 0.03, -0.03, -0.005)); t = p + Vector((f * 0.05, -0.1 + abs(f) * 0.02, -0.018))
        s.sweep([(b, 0.015, 0.016, bone_), (b.lerp(t, 0.55) + Vector((0, 0, 0.012)), 0.016, 0.017, bone_), (t, 0.012, 0.012, bone_)], hide, n=6)
        s.spike(t + Vector((0, 0.005, 0.004)), t + Vector((f * 0.006, -0.045, -0.012)), 0.008, claw, bone_, n=5, bend=(0, 0, 0.008))
