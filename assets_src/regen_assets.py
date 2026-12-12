# Regenerate dead_air_assets.blend from the build scripts, headless:  blender --background --python regen_assets.py
import bpy, os, sys, traceback, time
SC = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts"
BLEND = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\dead_air_assets.blend"
LOG = os.path.join(SC, 'regen_log.txt')
def log(s):
    open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
open(LOG, 'w').write('')
def run(name, env=None):
    g = {'__name__': '__main__', '__file__': os.path.join(SC, name)}
    if env: g.update(env)
    t = time.time()
    try:
        exec(compile(open(os.path.join(SC, name), encoding='utf-8').read(), name, 'exec'), g)
        log('OK   %-32s %.0fs' % (name + (' ' + str(env) if env else ''), time.time() - t))
        return True
    except Exception:
        log('FAIL %-32s %s' % (name + (' ' + str(env) if env else ''), traceback.format_exc()[-1200:]))
        return False
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('saved empty base so finish_all() can save')
steps = [('build_player_v2.py', None), ('build_player_v3.py', None), ('build_player_v4.py', None), ('build_cosmetics_v4.py', None), ('build_cosmetics_company.py', None),
         ('build_creatures_v2.py', None), ('build_hound_v3.py', None), ('build_window_crawler_v3.py', {'WHICH': 'window'}), ('build_window_crawler_v3.py', {'WHICH': 'crawler'}),
         ('build_creatures_v3.py', None), ('build_creatures_v4.py', None), ('build_loot_v2.py', None), ('build_props.py', None), ('build_props_v2.py', None)]
for name, env in steps: run(name, env)
try:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('SAVED base ' + BLEND)
except Exception: log('SAVE FAIL ' + traceback.format_exc()[-600:])
log('collections: ' + ', '.join(sorted(c.name for c in bpy.data.collections)))
run('fidelity_v5.py', {'WHICH': None})
run('build_heroes_v6.py', {'WHICH': ['hound', 'echo', 'warden', 'crawler']})
try:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('SAVED final')
except Exception: log('SAVE FAIL ' + traceback.format_exc()[-600:])
log('DONE')
