# Second pass on the regenerated .blend: bevel + cavity dirt on every model (as the shipped set had), then re-export statics via fidelity_v5.
import bpy, os, time, traceback
SC = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts"
BLEND = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\dead_air_assets.blend"
LOG = os.path.join(SC, 'regen_bevel_log.txt'); open(LOG, 'w').write('')
def log(s): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
def run(name, env=None):
    g = {'__name__': '__main__'}; g.update(env or {}); t = time.time()
    try: exec(compile(open(os.path.join(SC, name), encoding='utf-8').read(), name, 'exec'), g); log('OK   %s %.0fs' % (name, time.time() - t))
    except Exception: log('FAIL %s %s' % (name, traceback.format_exc()[-900:]))
bpy.ops.wm.open_mainfile(filepath=BLEND)
run('bevel_export_all.py'); run('dirt_export_all.py')
run('fidelity_v5.py', {'WHICH': ['player', 'props', 'loot', 'van']})
bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('SAVED'); log('DONE')
