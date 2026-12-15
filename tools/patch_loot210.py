# loot v210: all 37 loot models are rebuilt as kit pieces nl_<name> (blender/da_scripts/kit_loot_a.py, kit_loot_b.py).
# Assets.node('loot', name) now prefers nl_<name> from the kit, like np_<name> for props. Needs patch_props180 applied first.
# Idempotent. Run from dead-air/:  python tools/patch_loot210.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
s = rd('p4.js')
s = rep(s, "let o=(lib==='props'&&this.g.kit&&this.g.kit.scene.getObjectByName('np_'+name))||g.scene.getObjectByName(name);",
        "let o=(this.g.kit&&(lib==='props'||lib==='loot')&&this.g.kit.scene.getObjectByName((lib==='loot'?'nl_':'np_')+name))||g.scene.getObjectByName(name);", 'node')
s = rep(s, "?v=20", "?v=21", 'key')
wr('p4.js', s)
print('patched')
