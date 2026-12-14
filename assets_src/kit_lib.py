# DEAD AIR level kit: static modelled pieces (architecture + themed furniture) -> models/kit/kit.glb
# A module (kit_*.py) defines PIECES = [(name, fn)] with fn(p) drawing into a P builder, and for furniture FOOT = {name: (w, d, h)}.
# Space: metres, Z up, origin = centre of the footprint on the floor. FRONT faces -Y, the BACK (+Y side) goes against a wall.
import bpy, bmesh, math
from mathutils import Vector
from cr_lib import S, lerp, vlerp, interp, mottle, fade, smooth
# slot materials. k_wall / k_trim / k_floor / k_ceil are recoloured per site by the game; the rest are fixed.
MATS = {
 'k_wall': ((0.55, 0.55, 0.52), 0.9, 0), 'k_trim': ((0.6, 0.5, 0.3), 0.6, 0.2), 'k_floor': ((0.3, 0.3, 0.3), 0.85, 0), 'k_ceil': ((0.25, 0.25, 0.25), 1.0, 0),
 'k_wall_d': ((0.36, 0.36, 0.34), 0.9, 0),
 'k_metal': ((0.42, 0.44, 0.46), 0.45, 0.8), 'k_dmetal': ((0.1, 0.105, 0.11), 0.5, 0.7), 'k_rust': ((0.36, 0.17, 0.08), 0.9, 0.3), 'k_brass': ((0.7, 0.55, 0.22), 0.35, 0.9),
 'k_chrome': ((0.78, 0.8, 0.83), 0.18, 1.0), 'k_wood': ((0.34, 0.2, 0.1), 0.65, 0), 'k_wood_d': ((0.13, 0.075, 0.04), 0.6, 0), 'k_wood_l': ((0.55, 0.4, 0.24), 0.7, 0),
 'k_conc': ((0.4, 0.4, 0.38), 1.0, 0), 'k_stone': ((0.36, 0.33, 0.29), 0.95, 0), 'k_white': ((0.8, 0.8, 0.76), 0.35, 0), 'k_black': ((0.03, 0.03, 0.035), 0.8, 0),
 'k_rubber': ((0.08, 0.08, 0.08), 0.95, 0), 'k_paper': ((0.78, 0.74, 0.62), 0.9, 0), 'k_bone': ((0.8, 0.75, 0.62), 0.6, 0), 'k_fab_red': ((0.45, 0.08, 0.07), 0.95, 0),
 'k_fab_green': ((0.12, 0.3, 0.2), 0.95, 0), 'k_fab_blue': ((0.14, 0.22, 0.4), 0.95, 0), 'k_fab_grey': ((0.38, 0.38, 0.36), 0.95, 0), 'k_leather': ((0.22, 0.1, 0.06), 0.5, 0),
 'k_yellow': ((0.8, 0.6, 0.1), 0.6, 0), 'k_red': ((0.62, 0.1, 0.08), 0.55, 0), 'k_green': ((0.15, 0.4, 0.22), 0.6, 0), 'k_blue': ((0.12, 0.25, 0.5), 0.6, 0),
 'k_glass': ((0.6, 0.8, 0.85), 0.08, 0, None, 0, 0.3), 'k_water': ((0.15, 0.3, 0.28), 0.05, 0, None, 0, 0.6),
 'k_emit_w': ((1.0, 0.9, 0.7), 0.4, 0, (1.0, 0.85, 0.6), 2.5), 'k_emit_r': ((1.0, 0.2, 0.1), 0.4, 0, (1.0, 0.15, 0.05), 2.5),
 'k_emit_g': ((0.3, 1.0, 0.5), 0.4, 0, (0.2, 1.0, 0.4), 2.0), 'k_emit_b': ((0.4, 0.7, 1.0), 0.4, 0, (0.3, 0.6, 1.0), 2.0), 'k_screen': ((0.1, 0.5, 0.35), 0.2, 0, (0.08, 0.5, 0.3), 1.4),
}
def kmat(name, color=None, rough=0.8, metal=0.0, emit=None, estr=1.0, alpha=1.0):
    """a slot material by name; custom fixed colours must be named kx_<something> and pass a colour"""
    m = bpy.data.materials.get(name)
    if m: return m
    if name in MATS:
        t = MATS[name]; color, rough, metal = t[0], t[1], t[2]; emit = t[3] if len(t) > 3 else None; estr = t[4] if len(t) > 4 else 1.0; alpha = t[5] if len(t) > 5 else 1.0
    elif not (name.startswith('kx_') and color): raise ValueError('unknown kit material %r (custom ones: kmat("kx_name", (r, g, b)))' % name)
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (emit[0], emit[1], emit[2], 1); b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    m.diffuse_color = (color[0], color[1], color[2], 1); return m

class P(S):
    """static piece builder. Materials are given by slot NAME (see MATS). All of cr_lib.S works too (sweep, spike, sheet, rough...): pass None as weights."""
    def w(s, v, wd): pass
    def mi(s, m): return S.mi(s, kmat(m) if isinstance(m, str) else m)
    def bx(s, size, loc, m, rot=(0, 0, 0), bev=0.008):
        """box: size (x, y, z), centre loc, rot degrees, bev = edge bevel (0 = sharp, cheapest)"""
        s.box(size, loc, m, None, rot=rot, bev=bev)
    def cy(s, d, h, loc, m, axis='z', seg=12, d2=None, smooth=True):
        """cylinder / cone: diameter d (d2 = diameter of the far end), length h along axis, centred at loc"""
        s.cyl((d, d, h), loc, m, None, seg=seg, rot={'z': (0, 0, 0), 'x': (0, 90, 0), 'y': (-90, 0, 0)}[axis], r2=(d2 / d if d2 is not None else 1.0), smooth=smooth)
    def sp(s, size, loc, m, seg=10): s.sph(size if isinstance(size, (tuple, list)) else (size, size, size), loc, m, None, seg=seg)
    def rod(s, a, b, r, m, n=8, r2=None):
        """straight bar between two points"""
        s.sweep([(a, r, r, None), (b, r if r2 is None else r2, r if r2 is None else r2, None)], m, n=n, caps=(0.0, 0.0))
    def pipe(s, pts, r, m, n=8, closed_ends=True):
        """round tube through a list of points (bends are mitred): handrails, cables, hoses, pipe runs"""
        s.sweep([(p, r, r, None) for p in pts], m, n=n, caps=(0.0, 0.0) if closed_ends else (None, None))
    def extrude(s, prof, x0, x1, m, smooth=False):
        """closed polygon profile [(y, z), ...] extruded along X from x0 to x1: skirting, cornices, beams, rails"""
        a = [s.bm.verts.new((x0, y, z)) for y, z in prof]; b = [s.bm.verts.new((x1, y, z)) for y, z in prof]; n = len(prof)
        fs = [s.bm.faces.new(a), s.bm.faces.new(b[::-1])] + [s.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        s._fin(fs, m, smooth)
    def prism(s, pts, y0, y1, m):
        """closed polygon [(x, z), ...] extruded along Y: gables, wedges, brackets, signs with odd outlines"""
        a = [s.bm.verts.new((x, y0, z)) for x, z in pts]; b = [s.bm.verts.new((x, y1, z)) for x, z in pts]; n = len(pts)
        fs = [s.bm.faces.new(a), s.bm.faces.new(b[::-1])] + [s.bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        s._fin(fs, m, False)
    def lathe(s, prof, loc, m, seg=14, smooth=True):
        """profile [(radius, z), ...] spun round the vertical axis at loc: columns, urns, bells, barrels, lamp shades, wheels (rotate after)"""
        rings = [((loc[0], loc[1], loc[2] + z), r, r, None) for r, z in prof]
        s.tube(rings, m, n=seg, ax='z', caps=(0.0, 0.0), smooth=smooth)
    def build(s, coll):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:])
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        ob = bpy.data.objects.new(s.name, me); coll.objects.link(ob); return ob
