# Adds a small bevel to every model (rounded edges catch the flashlight) and re-exports all GLBs.
import bpy, math
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
H.show_all()
EXPORT={'CR_echo':'echo.glb','CR_crawler':'crawler.glb','CR_lighteater':'lighteater.glb','CR_window':'window.glb','CR_hound':'hound.glb','CR_stack':'stack.glb','CR_drifter':'drifter.glb','CR_warden':'warden.glb','CR_mourner':'mourner.glb','CR_hanger':'hanger.glb','CR_collector':'collector.glb','CR_sleeper':'sleeper.glb','PLAYER':'player.glb','VAN':'van.glb','PROPS':'props.glb','LOOT':'loot.glb'}
def bevel(ob,width):
    if ob.modifiers.get('Bevel'): return
    m=ob.modifiers.new('Bevel','BEVEL'); m.width=width; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=math.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
    try: ob.modifiers.move(len(ob.modifiers)-1,0)
    except Exception:
        for i in range(len(ob.modifiers)-1):
            try: bpy.ops.object.modifier_move_up({'object':ob},modifier='Bevel')
            except Exception: break
out=[]
for cname,fn in EXPORT.items():
    c=bpy.data.collections.get(cname)
    if not c: continue
    for ob in c.all_objects:
        if ob.type!='MESH': continue
        d=max(ob.dimensions)
        bevel(ob, 0.004 if d<0.4 else 0.01 if d<2.5 else 0.02)
    anim=cname.startswith('CR_') or cname=='PLAYER'
    out.append(H.export(cname,fn,animations=anim))
for o in out: print(o)
H.finish_all()
