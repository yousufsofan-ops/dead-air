import bpy, os, sys, time, traceback
SC = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\da_scripts"
BLEND = r"C:\Users\Yousuf\OneDrive\Desktop\Games that I made\blender\dead_air_assets.blend"
LOG = os.path.join(SC, 'run_v7_log.txt'); open(LOG, 'w').write('')
def log(s): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
which = sys.argv[sys.argv.index('--') + 1].split(',')
bpy.ops.wm.open_mainfile(filepath=BLEND)
ok = []
for k in which:
    t = time.time(); g = {'__name__': '__main__', 'WHICH': [k]}
    try:
        exec(compile(open(os.path.join(SC, 'build_heroes_v7.py'), encoding='utf-8').read(), 'build_heroes_v7.py', 'exec'), g); log('OK   %s %.0fs' % (k, time.time() - t)); ok.append(k)
    except Exception:
        log('FAIL %s %s' % (k, traceback.format_exc()[-1200:]))
if ok: bpy.ops.wm.save_as_mainfile(filepath=BLEND); log('SAVED')
log('DONE ' + ','.join(ok))
