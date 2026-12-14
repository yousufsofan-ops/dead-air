# DEAD AIR level kit runner. Headless: blender --background --python build_kit.py -- <module> [more modules] [ao] [export] [save]
# Builds every piece of the named kit_*.py modules into a fresh scene, bakes AO to vertex colour, writes previews/<module>.png.
# 'export' (give ALL modules) -> dead-air/models/kit/kit.glb. Log: <first module>_log.txt
import bpy, math, os, sys, time, traceback, importlib
import numpy as np
from mathutils import Vector
ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
HERE = os.path.join(ROOT, 'blender', 'da_scripts'); PREV = os.path.join(HERE, 'previews')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FLAGS = set(a for a in ARGS if a in ('ao', 'export', 'save')); ONLY = [a[5:] for a in ARGS if a.startswith('only=')]; MODS = [a for a in ARGS if a not in FLAGS and not a.startswith('only=')]
LOG = os.path.join(HERE, '%s_log.txt' % (MODS[0] if MODS else 'kit')); open(LOG, 'w').close()
def log(s):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(str(s) + '\n')
    print(s)
sys.path.insert(0, HERE)

def shot(ob, out, size, azim=35, elev=20):
    sc = bpy.context.scene
    for o in bpy.data.objects: o.hide_render = (o is not ob) and o.type == 'MESH'
    bb = [ob.matrix_world @ Vector(v) for v in ob.bound_box]; mn = Vector(min(v[i] for v in bb) for i in range(3)); mx = Vector(max(v[i] for v in bb) for i in range(3))
    ctr = (mn + mx) / 2; d = max((mx - mn).length / 2, 0.15) * 2.35; cam = bpy.data.objects['_cam']; a = math.radians(azim); e = math.radians(elev)
    cam.location = ctr + Vector((math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d)); cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(out, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(size, size, 4); bpy.data.images.remove(im); return a

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kit_lib as KL
    sc = bpy.context.scene; col = bpy.data.collections.new('KIT'); sc.collection.children.link(col)
    cam = bpy.data.objects.new('_cam', bpy.data.cameras.new('_cam')); sc.collection.objects.link(cam); cam.data.lens = 40; sc.camera = cam
    w = bpy.data.worlds.new('W'); sc.world = w; w.color = (0.3, 0.32, 0.36)
    built = {}
    for mn in MODS:
        mod = importlib.import_module(mn); foot = getattr(mod, 'FOOT', {}); obs = []
        for name, fn in mod.PIECES:
            if ONLY and name not in ONLY: continue
            try:
                p = KL.P(name); fn(p); ob = p.build(col); me = ob.data; obs.append(ob)
                tris = sum(len(q.vertices) - 2 for q in me.polygons); d = ob.dimensions; bb = [Vector(v) for v in ob.bound_box]
                msg = '%s tris=%d size=%.2fx%.2fx%.2f z0=%.2f' % (name, tris, d.x, d.y, d.z, min(v.z for v in bb))
                if name in foot:
                    f = foot[name]; cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2; cy = (min(v.y for v in bb) + max(v.y for v in bb)) / 2
                    if d.x > f[0] + 0.16 or d.y > f[1] + 0.16 or abs(cx) > 0.15 or abs(cy) > 0.15: msg += '  !! outside its footprint %s (centre %.2f, %.2f)' % (f, cx, cy)
                    if abs(d.z - f[2]) > 0.5: msg += '  !! height differs from FOOT %.2f' % f[2]
                    if tris > 4500: msg += '  !! over 4500 tris'
                log(msg)
            except Exception: log('FAIL-PIECE %s %s' % (name, traceback.format_exc()))
        built[mn] = obs
    allobs = [o for obs in built.values() for o in obs]
    # ---- vertex colour: AO x soft mottle
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'
    try: w.light_settings.distance = 0.6
    except Exception: pass
    for ob in allobs:
        me = ob.data; ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER'); me.color_attributes.active_color = ca
        ao = np.ones((len(me.loops), 4), dtype=np.float32)
        if 'ao' in FLAGS:
            try:
                for o in allobs: o.hide_render = o is not ob
                for o in bpy.context.view_layer.objects: o.select_set(False)
                ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
                me.color_attributes['Col'].data.foreach_get('color', ao.ravel()); ao[:, :3] = 0.3 + 0.7 * np.power(np.clip(ao[:, :3], 0, 1), 1.3); ao[:, 3] = 1
            except Exception: log('AO FAIL %s %s' % (ob.name, traceback.format_exc()[-300:]))
        prev = np.ones((len(me.loops), 4), dtype=np.float32)
        for p in me.polygons:
            m = me.materials[p.material_index]; b = m.node_tree.nodes.get('Principled BSDF'); em = b.inputs['Emission Strength'].default_value > 0 and sum(b.inputs['Emission Color'].default_value[:3]) > 0.05
            for li in p.loop_indices:
                if em: ao[li, :3] = 1
                else: ao[li, :3] *= KL.mottle(me.vertices[me.loops[li].vertex_index].co, 5.0, 0.84, 1.0)
                prev[li, :3] = ao[li, :3] * np.array(m.diffuse_color[:3], dtype=np.float32)
        np.clip(ao, 0, 1, out=ao); me.color_attributes['Col'].data.foreach_set('color', ao.ravel())
        pa = me.color_attributes.new(name='Prev', type='BYTE_COLOR', domain='CORNER'); pa.data.foreach_set('color', prev.ravel()); me.color_attributes.active_color = pa
    # ---- contact sheets (two views of every piece)
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True; sh.show_shadows = False
    size = 300
    for mn, obs in built.items():
        cells = []
        for ob in obs:
            try: cells.append(shot(ob, os.path.join(PREV, '_kit_%s.png' % mn), size, 35, 22)); cells.append(shot(ob, os.path.join(PREV, '_kit_%s.png' % mn), size, 150, 12))
            except Exception: log('shot FAIL %s %s' % (ob.name, traceback.format_exc()[-300:]))
        per = 30; page = 0                                                              # 15 pieces (30 cells) per page
        for i0 in range(0, len(cells), per):
            part = cells[i0:i0 + per]; cols = 6; rows = math.ceil(len(part) / cols); sheet = np.zeros((rows * size, cols * size, 4), dtype=np.float32); sheet[:, :, 3] = 1
            for i, a in enumerate(part):
                r = rows - 1 - i // cols; c = i % cols; sheet[r * size:(r + 1) * size, c * size:(c + 1) * size] = a
            out = bpy.data.images.new('_sheet', cols * size, rows * size, alpha=False); out.pixels.foreach_set(sheet.ravel())
            fn = '%s%s.png' % (mn, '' if page == 0 else '_%d' % (page + 1)); out.filepath_raw = os.path.join(PREV, fn); out.file_format = 'PNG'; out.save(); bpy.data.images.remove(out)
            log('sheet %s: %s' % (fn, ', '.join(o.name for o in obs[i0 // 2:(i0 + per) // 2]))); page += 1
    for ob in allobs:
        me = ob.data; ob.hide_render = False; me.color_attributes.remove(me.color_attributes['Prev']); me.color_attributes.active_color = me.color_attributes['Col']
        try: me.color_attributes.render_color_index = 0
        except Exception: pass
    if 'export' in FLAGS:
        os.makedirs(os.path.join(ROOT, 'dead-air', 'models', 'kit'), exist_ok=True); path = os.path.join(ROOT, 'dead-air', 'models', 'kit', 'kit.glb')
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in allobs: o.select_set(True)
        bpy.context.view_layer.objects.active = allobs[0]
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_animations=False, export_yup=True, export_materials='EXPORT', export_image_format='NONE',
                                  export_normals=True, export_texcoords=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                                  export_draco_normal_quantization=10, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
        log('export %s %d bytes, %d pieces, %d tris' % (path, os.path.getsize(path), len(allobs), sum(sum(len(q.vertices) - 2 for q in o.data.polygons) for o in allobs)))
    if 'save' in FLAGS: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'dead_air_kit.blend')); log('saved dead_air_kit.blend')
    log('DONE')

try: main()
except Exception: log('FAIL ' + traceback.format_exc())
