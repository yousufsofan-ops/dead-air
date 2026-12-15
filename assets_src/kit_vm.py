# DEAD AIR first-person arm: gloved right hand in a thumb-forward grip on a tactical flashlight, suit sleeve with a wrist tracker.
# One static kit piece, 'vm_arm'. NOT furniture: it is drawn in the view-model's own space, where the flashlight points +Y
# (the game's -Z, away from the camera), +X is right and +Z is up. The barrel's axis is the line x=0, z=AX.
# The game recolours 'kx_vm_fab_suit' to the player's suit colour and puts its own glowing lens disc just in front of the bezel (y=0.2415).
import math
from kit_lib import *
AX = 0.005; R = 0.026

def vm_arm(p):
    BODY = kmat('kx_vm_metal_body', (0.15, 0.155, 0.165), rough=0.42, metal=0.85); GL = kmat('kx_vm_leather', (0.21, 0.175, 0.13), rough=0.75); PAD = kmat('kx_vm_rubber_pad', (0.05, 0.05, 0.055), rough=0.6)
    SUIT = kmat('kx_vm_fab_suit', (0.85, 0.64, 0.25), rough=0.85); STRAP = kmat('kx_vm_leather_strap', (0.06, 0.055, 0.05), rough=0.9)
    REFL = kmat('kx_vm_refl', (0.74, 0.74, 0.6), rough=0.4, emit=(0.27, 0.27, 0.19), estr=1.0)
    cy = lambda d, y0, y1, m, d2=None, seg=16: p.cy(d, y1 - y0, (0, (y0 + y1) / 2, AX), m, axis='y', seg=seg, d2=d2)
    # ---- flashlight
    cy(0.03, -0.098, -0.086, 'k_rubber', seg=10)                                          # tail switch boot
    cy(0.058, -0.086, -0.052, BODY)
    for i in range(4): cy(0.061, -0.082 + i * 0.008, -0.078 + i * 0.008, BODY)            # tail cap knurl
    cy(0.052, -0.052, 0.125, BODY)                                                        # barrel
    for i in range(9): cy(0.055, -0.04 + i * 0.017, -0.032 + i * 0.017, 'k_black')        # grip rings
    cy(0.052, 0.125, 0.165, BODY, d2=0.078)                                               # neck flares into the head
    cy(0.082, 0.165, 0.232, BODY)
    for i in range(4): cy(0.088, 0.172 + i * 0.012, 0.177 + i * 0.012, BODY)              # cooling fins
    cy(0.09, 0.226, 0.24, 'k_metal')                                                      # strike bezel with teeth
    for i in range(8):
        a = i * math.pi / 4; p.bx((0.016, 0.008, 0.008), (math.cos(a) * 0.041, 0.243, AX + math.sin(a) * 0.041), 'k_metal', rot=(0, -(math.degrees(a) + 90), 0), bev=0)
    cy(0.076, 0.2395, 0.2405, 'k_chrome')                                                 # reflector face
    p.bx((0.016, 0.03, 0.008), (0, 0.142, AX + 0.036), 'k_rubber', bev=0.002)             # side switch and its charge light
    p.bx((0.005, 0.005, 0.003), (0, 0.162, AX + 0.0395), 'k_emit_g', bev=0)
    p.pipe([(0, -0.094, AX - 0.012), (0.008, -0.112, AX - 0.05), (0.03, -0.106, AX - 0.066), (0.05, -0.1, AX - 0.064)], 0.0025, 'k_black', n=5)   # lanyard to the wrist
    # ---- hand: four fingers wrap under the barrel from the right and come up on the left; the thumb lies along the top
    def at(y, th, rr): t = math.radians(th); return (math.cos(t) * rr, y, AX + math.sin(t) * rr)
    for y, r0, end in ((0.052, 0.0112, -212), (0.029, 0.0116, -218), (0.006, 0.0110, -212), (-0.016, 0.0096, -200)):
        angs = [24, -15, -55, -95, -135, -172, end]; k = len(angs)
        p.sweep([(at(y + 0.006 * i / (k - 1), th, R + r0 * (1 - 0.18 * i / (k - 1))), r0 * (1 - 0.18 * i / (k - 1)), r0 * (1 - 0.18 * i / (k - 1)), None) for i, th in enumerate(angs)], GL, n=8, caps=('round', 'round'))
        p.sph((0.027, 0.021, 0.023), at(y, 27, R + r0 + 0.004), PAD, None, seg=8)         # padded knuckle
        p.sph((0.0235, 0.0225, 0.0235), at(y + 0.002, -75, R + r0 * 0.93), GL, None, seg=8)   # the bulge of the middle joint
    th = [((0.034, -0.045, AX + 0.016), 0.015), ((0.026, -0.012, AX + 0.034), 0.0135), ((0.012, 0.022, AX + 0.0395), 0.0125), ((-0.002, 0.052, AX + 0.038), 0.0115), ((-0.010, 0.074, AX + 0.033), 0.010)]
    p.sweep([(pt, r, r, None) for pt, r in th], GL, n=8, caps=('round', 'round'))
    p.sph((0.052, 0.108, 0.082), (0.047, 0.012, AX - 0.004), GL, None, seg=12)            # back of the hand
    p.sph((0.046, 0.06, 0.05), (0.036, -0.045, AX + 0.004), GL, None, seg=10)             # ball of the thumb
    p.sph((0.05, 0.07, 0.06), (0.04, -0.06, AX - 0.02), GL, None, seg=10)                 # heel of the hand
    p.bx((0.01, 0.052, 0.04), (0.071, 0.01, AX - 0.002), PAD, rot=(0, 0, 4), bev=0.004)   # moulded plate on the back
    # ---- wrist: glove cuff with a strap, then the suit sleeve
    p.sweep([((0.040, -0.062, AX - 0.016), 0.034, 0.03, None), ((0.046, -0.10, AX - 0.03), 0.037, 0.033, None), ((0.05, -0.125, AX - 0.038), 0.039, 0.035, None)], GL, n=12, caps=('round', None))
    p.sweep([((0.044, -0.088, AX - 0.026), 0.0395, 0.0355, None), ((0.047, -0.108, AX - 0.032), 0.0405, 0.0365, None)], STRAP, n=12, caps=(None, None))
    p.bx((0.03, 0.022, 0.006), (0.03, -0.098, AX + 0.008), STRAP, rot=(18, 0, 20), bev=0.002)
    sl = [((0.050, -0.118, AX - 0.036), 0.046), ((0.056, -0.16, AX - 0.05), 0.05), ((0.07, -0.27, AX - 0.088), 0.054), ((0.092, -0.4, AX - 0.135), 0.06), ((0.118, -0.56, AX - 0.19), 0.066)]
    p.sweep([(pt, r, r * 0.92, None) for pt, r in sl], SUIT, n=14, caps=('round', None))
    L = lambda t: tuple(sl[1][0][i] + (sl[2][0][i] - sl[1][0][i]) * t for i in range(3)); rr = lambda t: sl[1][1] + (sl[2][1] - sl[1][1]) * t
    p.sweep([(L(0.42), rr(0.42) + 0.002, rr(0.42) * 0.92 + 0.002, None), (L(0.62), rr(0.62) + 0.002, rr(0.62) * 0.92 + 0.002, None)], REFL, n=14, caps=(None, None))   # reflective band
    for t in (0.92, 1.25):                                                                # folds in the cloth
        a = L(t); p.sweep([((a[0], a[1] + 0.008, a[2] + 0.003), rr(t), rr(t) * 0.92, None), (a, rr(t) + 0.004, rr(t) * 0.92 + 0.004, None), ((a[0], a[1] - 0.008, a[2] - 0.003), rr(t), rr(t) * 0.92, None)], SUIT, n=14, caps=(None, None))
    # company tracker strapped over the sleeve
    p.sweep([(L(-0.02), rr(-0.02) + 0.002, rr(-0.02) * 0.92 + 0.002, None), (L(0.2), rr(0.2) + 0.002, rr(0.2) * 0.92 + 0.002, None)], STRAP, n=14, caps=(None, None))
    c = L(0.09); top = c[2] + rr(0.09) * 0.92
    p.bx((0.042, 0.048, 0.014), (c[0], c[1], top + 0.006), 'k_dmetal', rot=(18, 0, 0), bev=0.003); p.bx((0.03, 0.03, 0.003), (c[0], c[1] + 0.003, top + 0.0135), 'k_screen', rot=(18, 0, 0), bev=0)
    p.cy(0.007, 0.006, (c[0] + 0.023, c[1] - 0.008, top + 0.006), 'k_metal', axis='x', seg=6)

PIECES = [('vm_arm', vm_arm)]
