# DEAD AIR — "Company Man" set (unlocked by the ending): Outfit_Company, Face_Company, Acc_Badge. Adds to the PLAYER rig and re-exports player.glb.
import bpy, math as _m, random
exec(open(r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts\da_helpers.py").read())
import da_helpers as H
H.show_all(); random.seed(9)
M=H.mat
C='PLAYER'
arm=bpy.data.objects['player_rig']
def part(name):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    return H.B(name,C)
def finish(names):
    for n in names:
        ob=bpy.data.objects.get(n)
        if not ob or ob.type!='MESH': continue
        if not any(m.type=='BEVEL' for m in ob.modifiers):
            m=ob.modifiers.new('Bevel','BEVEL'); m.width=0.008; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=_m.radians(28); m.use_clamp_overlap=True; m.miter_outer='MITER_ARC'
        me=ob.data
        if not me.color_attributes.get('Col'): me.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
        me.color_attributes.active_color=me.color_attributes['Col']
        for o in bpy.context.view_layer.objects: o.select_set(False)
        ob.hide_set(False); ob.select_set(True); bpy.context.view_layer.objects.active=ob
        try:
            bpy.ops.object.mode_set(mode='VERTEX_PAINT')
            bpy.ops.paint.vertex_color_dirt(blur_strength=1.0,blur_iterations=1,clean_angle=_m.radians(180),dirt_angle=0.0,dirt_only=False,normalize=True)
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception as e:
            try: bpy.ops.object.mode_set(mode='OBJECT')
            except Exception: pass
            print('dirt failed',ob.name,e)
grey=M('co_grey',(0.32,0.33,0.36),rough=0.7); white=M('co_white',(0.93,0.93,0.9),rough=0.5); red=M('co_red',(0.8,0.08,0.1),rough=0.5,emit=(0.5,0.03,0.04),estr=0.4)
black=M('co_black',(0.04,0.04,0.045),rough=0.6); mask=M('co_mask',(0.96,0.95,0.92),rough=0.25); silver=M('co_silver',(0.8,0.82,0.85),metal=0.9,rough=0.3)
HZ=1.76
made=[]
# suit: grey jacket, white shirt, red tie, company diamond on the shoulder, grey trousers
p=part('Outfit_Company'); p.add('box',(0.44,0.3,0.5),(0,0,1.28),grey,weights=(('hips','chest'),(1.0,1.5))); p.add('box',(0.16,0.03,0.42),(0,-0.155,1.3),white,weights=(('hips','chest'),(1.0,1.5)))
p.mirror('box',(0.09,0.02,0.32),(0.1,-0.165,1.36),grey,rot=(0,0,-12),bone='chest'); p.add('box',(0.05,0.02,0.34),(0,-0.17,1.3),red,weights=(('spine','chest'),(1.15,1.5)))
p.mirror('box',(0.06,0.06,0.06),(0.23,-0.05,1.55),red,rot=(0,0,45),bone='chest'); p.mirror('box',(0.12,0.3,0.26),(0.14,0.0,0.92),grey,bone='hips'); p.add('box',(0.46,0.32,0.04),(0,0,1.02),black,bone='hips')
p.build(arm); made.append('Outfit_Company')
# mask: smooth white face plate with a red diamond where a mouth would be, strap round the back
p=part('Face_Company'); p.add('sph',(0.3,0.18,0.36),(0,-0.19,HZ+0.02),mask,bone='head',seg=14,smooth=True); p.add('box',(0.06,0.02,0.06),(0,-0.37,HZ-0.1),red,rot=(0,0,45),bone='head')
p.mirror('box',(0.05,0.01,0.012),(0.065,-0.37,HZ+0.05),black,bone='head'); p.add('box',(0.36,0.02,0.02),(0,0.08,HZ+0.03),black,bone='head'); p.build(arm); made.append('Face_Company')
# badge: silver plate on the chest with the red diamond and two "text" lines
p=part('Acc_Badge'); p.add('box',(0.14,0.015,0.07),(0.12,-0.16,1.6),silver,bone='chest'); p.add('box',(0.035,0.012,0.035),(0.08,-0.17,1.6),red,rot=(0,0,45),bone='chest'); p.add('box',(0.06,0.01,0.008),(0.13,-0.17,1.61),black,bone='chest'); p.add('box',(0.05,0.01,0.008),(0.13,-0.17,1.59),black,bone='chest')
p.build(arm); made.append('Acc_Badge')
finish(made)
print('made',made)
print(H.export(C,'player.glb'))
H.finish_all()
