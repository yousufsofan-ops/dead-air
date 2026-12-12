import bpy, json
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\dead_air_assets.blend")
out={}
for k in ['lighteater','window','stack','mourner','hanger','collector','sleeper','mimic','burrower','drifter','swarm','twin']:
    c=bpy.data.collections.get('CR_'+k)
    if not c: continue
    d={'bones':[],'tracks':[],'mats':[]}
    for a in c.all_objects:
        if a.type=='ARMATURE':
            d['tracks']=[t.name for t in a.animation_data.nla_tracks] if a.animation_data else []
            for b in a.data.bones: d['bones'].append([b.name,[round(v,2) for v in b.head_local],[round(v,2) for v in b.tail_local],b.parent.name if b.parent else None])
        elif a.type=='MESH':
            d['mats']=[m.name for m in a.data.materials if m]; d['dims']=[round(v,2) for v in a.dimensions]
    out[k]=d
open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\bones.json",'w').write(json.dumps(out,indent=0))
