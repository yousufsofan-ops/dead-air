# DEAD AIR creature runner v8. Headless:  blender --background --python build_cr.py -- <kind|all> [more kinds] [ao] [export] [save]
# Rebuilds the mesh of collection CR_<kind> from cr_<kind>.py (see cr_lib.py), keeps the rig and its NLA clips.
# Writes one contact sheet previews/cr_<kind>.png. Log: cr_<first arg>_log.txt
import bpy, math, os, sys, time, traceback, importlib
import numpy as np
from mathutils import Vector
ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
HERE = os.path.join(ROOT, 'blender', 'da_scripts')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FLAGS = set(a for a in ARGS if a in ('ao', 'export', 'save')); KINDS = [a for a in ARGS if a not in FLAGS]
ALL = ['echo', 'crawler', 'lighteater', 'window', 'hound', 'stack', 'drifter', 'warden', 'mourner', 'hanger', 'collector', 'sleeper', 'mimic', 'swarm', 'burrower', 'twin']
LOG = os.path.join(HERE, 'cr_%s_log.txt' % (KINDS[0] if KINDS else 'none'))
if KINDS == ['all']: KINDS = [k for k in ALL if os.path.exists(os.path.join(HERE, 'cr_%s.py' % k))]
open(LOG, 'w').close()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(str(s) + '\n')
    print(s)
sys.path.insert(0, HERE)

class Ctx: pass

def do_kind(kind, H, L):
    t0 = time.time(); cname = 'CR_' + kind; arm = bpy.data.objects[kind + '_rig']; col = H.coll(cname)
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for o in [o for o in col.all_objects if o.type == 'MESH']:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)
    pre = 'v8_%s_' % kind
    for m in list(bpy.data.materials):
        if m.name.startswith(pre): bpy.data.materials.remove(m)
    K = Ctx(); K.kind = kind; K.arm = arm; K.L = L; K.paint = None; K.views = None
    K.J = {b.name: (arm.matrix_world @ b.head_local, arm.matrix_world @ b.tail_local) for b in arm.data.bones}
    K.M = lambda name, color, **kw: H.mat(pre + name, color, **kw)
    K.S = lambda: L.S(kind, K.J)
    mod = importlib.import_module('cr_' + kind); importlib.reload(mod)
    s = mod.build(K); ob = s.build(col); me = ob.data
    bones = set(b.name for b in arm.data.bones); bad = [g.name for g in ob.vertex_groups if g.name not in bones]
    if bad: log('!! %s: weights name bones that do not exist: %s' % (kind, bad))
    now = sum(1 for v in me.vertices if not v.groups)
    if now: log('!! %s: %d vertices have no bone weight' % (kind, now))
    ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = ca
    ao = np.ones((len(me.loops), 4), dtype=np.float32)
    if 'ao' in FLAGS:
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.device = 'CPU'
        try: sc.world.light_settings.distance = max(0.18, 0.12 * max(ob.dimensions))
        except Exception: pass
        hidden = []
        for o in bpy.data.objects:
            if o is not ob and not o.hide_render: o.hide_render = True; hidden.append(o)
        try:
            for o in bpy.context.view_layer.objects: o.select_set(False)
            ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active = ob
            try: me.color_attributes.render_color_index = 0
            except Exception: pass
            _al = []                                                                    # translucent materials bake dark by their alpha: bake them opaque
            for _m in me.materials:
                _b = _m.node_tree.nodes.get('Principled BSDF') if _m and _m.node_tree else None
                if _b and _b.inputs['Alpha'].default_value < 1: _al.append((_b, _b.inputs['Alpha'].default_value)); _b.inputs['Alpha'].default_value = 1
            try: bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
            finally:
                for _b, _v in _al: _b.inputs['Alpha'].default_value = _v
            ca = me.color_attributes['Col']; ca.data.foreach_get('color', ao.ravel()); log('AO %s mean=%.2f min=%.2f' % (kind, float(ao[:, 0].mean()), float(ao[:, 0].min()))); ao[:, :3] = 0.22 + 0.78 * np.power(np.clip(ao[:, :3], 0, 1), 1.6); ao[:, 3] = 1
        except Exception: log('AO FAIL %s %s' % (kind, traceback.format_exc()[-400:]))
        for o in hidden: o.hide_render = False
    # paint: tint multiplied over the AO (the game multiplies vertex colour into the material colour)
    paint = K.paint or (lambda co, no, mn: None)
    emis = {}
    for i, m in enumerate(me.materials):
        b = m.node_tree.nodes.get('Principled BSDF'); emis[i] = bool(b and b.inputs['Emission Strength'].default_value > 0 and sum(b.inputs['Emission Color'].default_value[:3]) > 0.05)
    prev = np.ones((len(me.loops), 4), dtype=np.float32)
    for p in me.polygons:
        mn = me.materials[p.material_index].name[len(pre):] if me.materials[p.material_index].name.startswith(pre) else me.materials[p.material_index].name
        base = me.materials[p.material_index].diffuse_color
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            if emis[p.material_index]: ao[li, :3] = 1.0; t = None
            else: t = paint(v.co, v.normal, mn)
            if t is None and not emis[p.material_index]: g = L.mottle(v.co, 7.0, 0.86, 1.0); t = (g, g, g)
            if t is not None:
                if isinstance(t, (int, float)): t = (t, t, t)
                ao[li, 0] *= t[0]; ao[li, 1] *= t[1]; ao[li, 2] *= t[2]
            prev[li, :3] = np.clip(ao[li, :3], 0, 1) * np.array(base[:3], dtype=np.float32)
    np.clip(ao, 0, 1, out=ao); me.color_attributes['Col'].data.foreach_set('color', ao.ravel())
    pa = me.color_attributes.new(name='Prev', type='BYTE_COLOR', domain='CORNER'); pa.data.foreach_set('color', prev.ravel())
    ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    log('%s verts=%d tris=%d mats=%d dims=%s unused_bones=%s %.0fs' % (kind, len(me.vertices), tris, len(me.materials), [round(x, 2) for x in ob.dimensions], sorted(bones - set(g.name for g in ob.vertex_groups) - {'root'}), time.time() - t0))
    if tris > 30000: log('!! %s: %d tris is over the 30k budget' % (kind, tris))
    # ---- contact sheet: 4 turnaround views + close-up + one frame of every clip, rendered with the real vertex colours
    me.color_attributes.active_color = me.color_attributes['Prev']
    try: me.color_attributes.render_color_index = 1
    except Exception: pass
    sc = bpy.context.scene
    tracks = [(t.name, int(t.strips[0].frame_end)) for t in arm.animation_data.nla_tracks if t.strips] if arm.animation_data else []
    cells = [('front', None, 1, 0, 8, None, None), ('3/4', None, 1, 40, 14, None, None), ('side', None, 1, 90, 6, None, None), ('back', None, 1, 180, 12, None, None)]
    for v in (K.views or []): cells.append(v)
    for nm, end in tracks:
        cells.append((nm, nm, max(1, int(end * 0.5)), 40, 12, None, None))
        if len(tracks) <= 3: cells.append((nm + '@.8', nm, max(1, int(end * 0.8)), -50, 10, None, None))
    imgs = []; size = 400
    for nm, tr, fr, az, el, dist, tgt in cells:
        try:
            H.preview(cname, '_cr_cell_' + kind, track=tr, frame=fr, size=size, azim=az, elev=el, dist=dist, target=tgt)
        except Exception: log('preview FAIL %s %s' % (nm, traceback.format_exc()[-300:])); continue
        im = bpy.data.images.load(os.path.join(H.PREV, '_cr_cell_%s.png' % kind), check_existing=False)
        a = np.array(im.pixels[:], dtype=np.float32).reshape(size, size, 4); bpy.data.images.remove(im); imgs.append((nm, a))
    if imgs:
        cols = 4; rows = math.ceil(len(imgs) / cols); sheet = np.zeros((rows * size, cols * size, 4), dtype=np.float32); sheet[:, :, 3] = 1
        for i, (nm, a) in enumerate(imgs):
            r = rows - 1 - i // cols; c = i % cols; sheet[r * size:(r + 1) * size, c * size:(c + 1) * size] = a
        out = bpy.data.images.new('_sheet', cols * size, rows * size, alpha=False); out.pixels.foreach_set(sheet.ravel())
        out.filepath_raw = os.path.join(H.PREV, 'cr_%s.png' % kind); out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
        log('sheet cr_%s.png cells: %s' % (kind, ' | '.join(nm for nm, _ in imgs)))
    me.color_attributes.active_color = me.color_attributes['Col']
    try: me.color_attributes.render_color_index = 0
    except Exception: pass
    me.color_attributes.remove(me.color_attributes['Prev'])
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    if 'export' in FLAGS: log('export %s' % (H.export(cname, 'creatures/%s.glb' % kind),))

def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'blender', 'dead_air_assets.blend'))
    exec(open(os.path.join(HERE, 'da_helpers.py')).read(), globals())
    import da_helpers as H, cr_lib as L
    H.show_all()
    def preview(cname, filename, track=None, frame=1, size=400, dist=None, elev=18, azim=35, target=None):
        """workbench render of one collection using the vertex colours (material colour x AO x paint)"""
        sc = bpy.context.scene
        for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = (lc.name != cname) and lc.name != '_PREVIEW'
        objs = [o for o in H.coll(cname).all_objects if o.type == 'MESH']
        mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
        for o in objs:
            for v in o.bound_box:
                w = o.matrix_world @ Vector(v); mn = Vector(min(mn[i], w[i]) for i in range(3)); mx = Vector(max(mx[i], w[i]) for i in range(3))
        ctr = Vector(target) if target else (mn + mx) / 2; d = dist or ((mx - mn).length / 2 or 1) * 1.95
        pc = H.coll('_PREVIEW'); cam = bpy.data.objects.get('_prevcam')
        if not cam: cam = bpy.data.objects.new('_prevcam', bpy.data.cameras.new('_prevcam')); pc.objects.link(cam)
        a = math.radians(azim); e = math.radians(elev)
        cam.location = ctr + Vector((math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d))
        cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40; sc.camera = cam
        sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = False; sh.show_cavity = True
        try: sh.cavity_type = 'BOTH'
        except Exception: pass
        sc.render.resolution_x = size; sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.film_transparent = False
        for o in H.coll(cname).all_objects:
            if o.type == 'ARMATURE' and o.animation_data:
                for t in o.animation_data.nla_tracks: t.is_solo = (track is not None and t.name == track); t.mute = (track is not None and t.name != track)
        sc.frame_set(frame); out = os.path.join(H.PREV, filename + '.png'); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
        for o in H.coll(cname).all_objects:
            if o.type == 'ARMATURE' and o.animation_data:
                for t in o.animation_data.nla_tracks: t.is_solo = False; t.mute = False
        H.show_all(); return out
    H.preview = preview
    try:
        w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.color = (0.3, 0.32, 0.36)
    except Exception: pass
    ok = 0
    for kind in KINDS:
        try: do_kind(kind, H, L); ok += 1
        except Exception: log('FAIL-KIND %s %s' % (kind, traceback.format_exc()))
    if 'save' in FLAGS and ok == len(KINDS): H.finish_all(); log('saved .blend')
    log('DONE %d/%d' % (ok, len(KINDS)))

try: main()
except Exception: log('FAIL ' + traceback.format_exc())
