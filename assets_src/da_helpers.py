# DEAD AIR asset helpers for Blender 5.x — puppet-style low-poly builder, rig, NLA animations, GLB export
import bpy, bmesh, math, os, sys, types
from mathutils import Vector, Euler, Matrix

ROOT = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made"
MODELS = os.path.join(ROOT, 'dead-air', 'models')
PREV = os.path.join(ROOT, 'blender', 'da_scripts', 'previews')
os.makedirs(MODELS, exist_ok=True); os.makedirs(PREV, exist_ok=True)

def mat(name, color, emit=None, estr=1.0, rough=0.8, metal=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (emit[0], emit[1], emit[2], 1)
        b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        try: m.blend_method = 'BLEND'
        except Exception: pass
    m.diffuse_color = (color[0], color[1], color[2], 1)
    return m

def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    lc = bpy.context.view_layer.layer_collection.children.get(name)
    if lc: lc.exclude = False; lc.hide_viewport = False
    c.hide_viewport = False
    return c

def show_all():
    for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = False

def clear_coll(name):
    c = bpy.data.collections.get(name)
    if not c: return
    for o in list(c.all_objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        try:
            if d and d.users == 0:
                if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
                elif isinstance(d, bpy.types.Armature): bpy.data.armatures.remove(d)
        except Exception: pass
    for a in list(bpy.data.actions):
        if a.name.startswith(name + '.'): bpy.data.actions.remove(a)

def rad(t): return [math.radians(a) for a in t]

class B:
    """single-mesh builder: every primitive is baked into one bmesh with material index + bone vertex group"""
    def __init__(self, name, cname):
        self.name = name; self.cname = cname
        self.bm = bmesh.new(); self.mats = []; self.groups = []
        self.dl = self.bm.verts.layers.deform.verify()
    def _mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def _gi(self, g):
        if g not in self.groups: self.groups.append(g)
        return self.groups.index(g)
    def add(self, kind, size, loc, m, rot=(0, 0, 0), bone=None, seg=10, smooth=False, weights=None):
        bm = self.bm
        if kind == 'box': r = bmesh.ops.create_cube(bm, size=1.0)
        elif kind == 'sph': r = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=0.5)
        elif kind == 'ico': r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5)
        elif kind == 'cyl': r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=0.5, radius2=0.5, depth=1.0)
        elif kind == 'cone': r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=0.5, radius2=0.0, depth=1.0)
        elif kind == 'tcone':  # tapered: size[0] bottom dia, size[1] top dia, size[2] height
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=size[0] * 0.5, radius2=size[1] * 0.5, depth=size[2])
        else: raise ValueError(kind)
        verts = r['verts']
        if kind != 'tcone': bmesh.ops.scale(bm, vec=Vector(size), verts=verts)
        if any(rot): bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Euler(rad(rot)).to_matrix(), verts=verts)
        bmesh.ops.translate(bm, vec=Vector(loc), verts=verts)
        mi = self._mi(m)
        faces = set(f for v in verts for f in v.link_faces)
        for f in faces:
            f.material_index = mi; f.smooth = smooth
        if weights:  # list of (bone, weight) blended per vertex by z (weights[0] at bottom, weights[1] at top)
            (b0, b1), zs = weights
            g0 = self._gi(b0); g1 = self._gi(b1)
            for v in verts:
                t = 0.0 if zs[1] == zs[0] else max(0.0, min(1.0, (v.co.z - zs[0]) / (zs[1] - zs[0])))
                v[self.dl][g0] = 1.0 - t; v[self.dl][g1] = t
        elif bone:
            gi = self._gi(bone)
            for v in verts: v[self.dl][gi] = 1.0
        return verts
    def mirror(self, kind, size, loc, m, rot=(0, 0, 0), bone=None, seg=10, smooth=False):
        """add part and its x-mirror; bone names get .L / .R suffix if bone given with '%s'"""
        a = self.add(kind, size, loc, m, rot, (bone % 'L') if bone and '%' in bone else bone, seg, smooth)
        rl = (rot[0], -rot[1], -rot[2])
        b = self.add(kind, size, (-loc[0], loc[1], loc[2]), m, rl, (bone % 'R') if bone and '%' in bone else bone, seg, smooth)
        return a, b
    def build(self, arm=None, loc=(0, 0, 0)):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll(self.cname).objects.link(ob)
        for g in self.groups: ob.vertex_groups.new(name=g)
        ob.location = loc
        if arm:
            ob.parent = arm
            md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
        return ob

def armature(name, cname, bones):
    """bones: list of (name, head, tail, parent_or_None)"""
    arm = bpy.data.armatures.new(name); ob = bpy.data.objects.new(name, arm)
    coll(cname).objects.link(ob)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        eb = arm.edit_bones.new(n); eb.head = Vector(h); eb.tail = Vector(t)
        if p: eb.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones: pb.rotation_mode = 'XYZ'
    arm.display_type = 'STICK'
    return ob

def anim(arm, name, keys, loop=True):
    """keys: list of (frame, {bone: {'rot':(x,y,z) deg, 'loc':(x,y,z), 'scale':(x,y,z)}}); pushes an NLA track named `name`"""
    ad = arm.animation_data or arm.animation_data_create()
    act = bpy.data.actions.new(name)
    ad.action = act
    try:
        if hasattr(act, 'slots'):
            slot = act.slots.new(id_type='OBJECT', name=arm.name) if len(act.slots) == 0 else act.slots[0]
            ad.action_slot = slot
    except Exception as e:
        print('slot warn', e)
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    last = 1
    for frame, pose in keys:
        for pb in arm.pose.bones:
            d = pose.get(pb.name, {})
            pb.rotation_euler = rad(d.get('rot', (0, 0, 0)))
            pb.location = d.get('loc', (0, 0, 0))
            pb.scale = d.get('scale', (1, 1, 1))
            pb.keyframe_insert('rotation_euler', frame=frame)
            pb.keyframe_insert('location', frame=frame)
            pb.keyframe_insert('scale', frame=frame)
        last = max(last, frame)
    try:
        act.use_frame_range = True; act.frame_start = 1; act.frame_end = last
        act.use_cyclic = loop
    except Exception: pass
    ad.action = None
    tr = ad.nla_tracks.new(); tr.name = name
    st = tr.strips.new(name, 1, act); st.name = name
    for pb in arm.pose.bones:
        pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    return act

def export(cname, filename, animations=True):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for c in bpy.context.scene.collection.children: c.hide_viewport = False
    for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = False; lc.hide_viewport = False
    objs = [o for o in coll(cname).all_objects]
    for o in objs: o.hide_set(False); o.hide_viewport = False; o.select_set(True)
    if objs: bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(MODELS, filename)
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_apply=True,
              export_animations=animations, export_skins=True, export_yup=True, export_materials='EXPORT',
              export_image_format='NONE', export_normals=True, export_texcoords=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14, export_draco_normal_quantization=10, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    if animations:
        kw.update(export_animation_mode='NLA_TRACKS', export_nla_strips=True, export_force_sampling=True,
                  export_frame_range=False, export_optimize_animation_size=False, export_reset_pose_bones=True)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print('export fallback', e)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_animations=animations)
    return path, os.path.getsize(path)

def preview(cname, filename, track=None, frame=1, size=640, dist=None, elev=18, azim=35, target=None):
    """workbench render of one collection to previews/filename.png"""
    sc = bpy.context.scene
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.exclude = (lc.name != cname) and lc.name != '_PREVIEW'
    objs = [o for o in coll(cname).all_objects if o.type == 'MESH']
    if not objs: return None
    # bounds
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v)
            mn = Vector(min(mn[i], w[i]) for i in range(3)); mx = Vector(max(mx[i], w[i]) for i in range(3))
    ctr = target and Vector(target) or (mn + mx) / 2
    rad_ = (mx - mn).length / 2 or 1
    d = dist or rad_ * 2.6
    pc = coll('_PREVIEW')
    cam = bpy.data.objects.get('_prevcam')
    if not cam:
        cam = bpy.data.objects.new('_prevcam', bpy.data.cameras.new('_prevcam')); pc.objects.link(cam)
    a = math.radians(azim); e = math.radians(elev)
    cam.location = ctr + Vector((math.sin(a) * math.cos(e) * d, -math.cos(a) * math.cos(e) * d, math.sin(e) * d))
    cam.rotation_euler = (ctr - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 40
    sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
    sc.render.resolution_x = size; sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new('W')
    # animation frame
    for o in coll(cname).all_objects:
        if o.type == 'ARMATURE' and o.animation_data:
            for t in o.animation_data.nla_tracks:
                t.is_solo = (track is not None and t.name == track)
                t.mute = (track is not None and t.name != track)
    sc.frame_set(frame)
    out = os.path.join(PREV, filename + '.png')
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    for o in coll(cname).all_objects:
        if o.type == 'ARMATURE' and o.animation_data:
            for t in o.animation_data.nla_tracks: t.is_solo = False; t.mute = False
    show_all()
    return out

def sheet(cname, filename, tracks, frames, size=420):
    """renders several (track,frame) cells and composites into one PNG row"""
    paths = []
    for t, f in zip(tracks, frames):
        paths.append(preview(cname, filename + '_' + str(len(paths)), track=t, frame=f, size=size))
    imgs = [bpy.data.images.load(p) for p in paths]
    W = size * len(imgs); H = size
    out = bpy.data.images.new(filename + '_sheet', W, H)
    px = [0.0] * (W * H * 4)
    for i, im in enumerate(imgs):
        src = list(im.pixels)
        for y in range(H):
            row = src[y * size * 4:(y + 1) * size * 4]
            s = (y * W + i * size) * 4
            px[s:s + size * 4] = row
    out.pixels = px
    outp = os.path.join(PREV, filename + '_sheet.png')
    out.filepath_raw = outp; out.file_format = 'PNG'; out.save()
    for im in imgs: bpy.data.images.remove(im)
    bpy.data.images.remove(out)
    return outp

def finish_all():
    for lc in bpy.context.view_layer.layer_collection.children: lc.exclude = False
    bpy.ops.wm.save_mainfile()

mod = types.ModuleType('da_helpers')
mod.__dict__.update(globals())
sys.modules['da_helpers'] = mod
print('da_helpers ready')
