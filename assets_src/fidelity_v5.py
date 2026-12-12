# DEAD AIR fidelity v5: subdivision + skin displacement + wet materials on every creature, smoothing on props/loot/van/player,
# exported into models/<folder>/. Run inside dead_air_assets.blend via the MCP socket:  WHICH=['hound','echo'] ; exec(open(path).read())
import bpy, math, os
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
H.show_all()
MODELS = H.MODELS
for d in ('creatures', 'player', 'props', 'loot', 'vehicles'):
    os.makedirs(os.path.join(MODELS, d), exist_ok=True)

HERO = {'hound': 2, 'echo': 2, 'warden': 2, 'crawler': 2, 'sleeper': 2, 'collector': 2, 'mourner': 2, 'lighteater': 2}
NO_DISP = {'swarm', 'twin', 'drifter'}          # bugs, a copy of a person, a spore cloud: keep their surfaces clean
WET = {'hound', 'echo', 'warden', 'crawler', 'sleeper', 'collector', 'lighteater', 'burrower', 'hanger', 'mimic', 'stack', 'mourner', 'window'}

def noise_tex(name, scale, depth):
    t = bpy.data.textures.get(name)
    if not t:
        t = bpy.data.textures.new(name, 'CLOUDS')
    t.noise_scale = scale; t.noise_depth = depth
    return t

def smooth_by_angle(ob, deg):
    for p in ob.data.polygons: p.use_smooth = True
    try:
        for o in bpy.context.view_layer.objects: o.select_set(False)
        ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(deg))
    except Exception as e:
        print('smooth_by_angle', ob.name, e)

def creature_stack(ob, levels, disp):
    for m in list(ob.modifiers):
        if m.type in ('BEVEL', 'SUBSURF', 'DISPLACE'): ob.modifiers.remove(m)
    sub = ob.modifiers.new('Subd', 'SUBSURF'); sub.levels = levels; sub.render_levels = levels; sub.quality = 3
    if disp > 0:
        d1 = ob.modifiers.new('Skin', 'DISPLACE'); d1.texture = noise_tex('skin_noise', 0.12, 3); d1.strength = disp; d1.mid_level = 0.5; d1.texture_coords = 'LOCAL'
        d2 = ob.modifiers.new('Pores', 'DISPLACE'); d2.texture = noise_tex('pore_noise', 0.035, 2); d2.strength = disp * 0.35; d2.mid_level = 0.5; d2.texture_coords = 'LOCAL'
    # the armature must deform last
    names = [m.name for m in ob.modifiers]
    for i, m in enumerate(list(ob.modifiers)):
        if m.type == 'ARMATURE':
            ob.modifiers.move(i, len(ob.modifiers) - 1); break
    smooth_by_angle(ob, 42)

def wet_materials(ob, wet):
    for m in ob.data.materials:
        if not m or not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        b = m.node_tree.nodes['Principled BSDF']
        n = m.name.lower()
        if 'teeth' in n or 'tooth' in n or 'eye' in n or 'bone' in n: continue
        r = b.inputs['Roughness'].default_value
        if wet and r > 0.4: b.inputs['Roughness'].default_value = 0.34
        elif r > 0.85: b.inputs['Roughness'].default_value = 0.7
        if 'eye' in n and b.inputs['Emission Strength'].default_value > 0:
            b.inputs['Emission Strength'].default_value *= 1.4

def do_creature(kind):
    c = bpy.data.collections.get('CR_' + kind)
    if not c: print('no collection for', kind); return
    for ob in c.all_objects:
        if ob.type != 'MESH': continue
        creature_stack(ob, HERO.get(kind, 1), 0 if kind in NO_DISP else (0.05 if kind in HERO else 0.035))
        wet_materials(ob, kind in WET)
        dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
        print(kind, 'faces', len(ob.data.polygons), '->', len(ev.data.polygons))
    print(H.export('CR_' + kind, 'creatures/' + kind + '.glb'))

def do_player():
    c = bpy.data.collections['PLAYER']
    for ob in c.all_objects:
        if ob.type != 'MESH': continue
        if ob.name.startswith('Body') or ob.name.startswith('Flashlight'):
            creature_stack(ob, 1, 0)
        else:
            smooth_by_angle(ob, 36)
    print(H.export('PLAYER', 'player/player.glb'))

def do_static(cname, out):
    c = bpy.data.collections[cname]
    for ob in c.all_objects:
        if ob.type != 'MESH': continue
        bev = [m for m in ob.modifiers if m.type == 'BEVEL']
        if bev: bev[0].width = max(bev[0].width, 0.014); bev[0].segments = 3
        smooth_by_angle(ob, 34)
    print(H.export(cname, out, animations=False))

which = globals().get('WHICH', None)
tmp = bpy.data.objects.get('HOUND_TEST')
if tmp: bpy.data.objects.remove(tmp, do_unlink=True)
kinds = ['echo', 'crawler', 'lighteater', 'window', 'hound', 'stack', 'drifter', 'warden', 'mourner', 'hanger', 'collector', 'sleeper', 'mimic', 'swarm', 'burrower', 'twin']
if which is None: which = kinds + ['player', 'props', 'loot', 'van']
for w in which:
    if w in kinds: do_creature(w)
    elif w == 'player': do_player()
    elif w == 'props': do_static('PROPS', 'props/props.glb')
    elif w == 'loot': do_static('LOOT', 'loot/loot.glb')
    elif w == 'van': do_static('VAN', 'vehicles/van.glb')
print('DONE', which)
