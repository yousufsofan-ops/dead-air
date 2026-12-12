# Bakes cavity "dirt" into a vertex color layer on every model and re-exports all GLBs (with Draco + bevel).
import bpy, math
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
H.show_all()
EXPORT={'CR_echo':'echo.glb','CR_crawler':'crawler.glb','CR_lighteater':'lighteater.glb','CR_window':'window.glb','CR_hound':'hound.glb','CR_stack':'stack.glb','CR_drifter':'drifter.glb','CR_warden':'warden.glb','CR_mourner':'mourner.glb','CR_hanger':'hanger.glb','CR_collector':'collector.glb','CR_sleeper':'sleeper.glb','PLAYER':'player.glb','VAN':'van.glb','PROPS':'props.glb','LOOT':'loot.glb'}
def dirt(ob):
    me=ob.data
    if not me.color_attributes.get('Col'):
        me.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    me.color_attributes.active_color=me.color_attributes['Col']
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    try:
        bpy.ops.object.mode_set(mode='VERTEX_PAINT')
        bpy.ops.paint.vertex_color_dirt(blur_strength=1.0,blur_iterations=1,clean_angle=math.radians(180),dirt_angle=0.0,dirt_only=False,normalize=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        return True
    except Exception as e:
        try: bpy.ops.object.mode_set(mode='OBJECT')
        except Exception: pass
        print('dirt failed',ob.name,e); return False
n=0
for cname in EXPORT:
    c=bpy.data.collections.get(cname)
    if not c: continue
    for ob in c.all_objects:
        if ob.type=='MESH' and dirt(ob): n+=1
print('dirt applied to',n,'meshes')
out=[]
for cname,fn in EXPORT.items():
    if not bpy.data.collections.get(cname): continue
    out.append(H.export(cname,fn,animations=cname.startswith('CR_') or cname=='PLAYER'))
for o in out: print(o)
H.finish_all()
