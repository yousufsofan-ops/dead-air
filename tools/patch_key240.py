# red key v240: every site with a locked red door contains a red key.
# The key was only ever a 1-in-100 cursed loot roll, so about one site in four had a vault nobody could open.
# levelDesignPass now adds one (seeded, so every player in a crew gets the same one) in an ordinary room on a floor
# at or above the shallowest vault, when the loot roll did not already produce one. Idempotent.
# Run from dead-air/:  python tools/patch_key240.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
s = rd('p3.js')
s = rep(s, "/* hazards: cracked floor tiles",
  "/* v240: a red door always has a red key somewhere outside it */if(keyTpl>=0&&!map.items.some(it=>it.tpl===keyTpl)){const red=map.doors.filter(d=>d.locked&&d.red&&!d.blast);if(red.length){const top=Math.min.apply(null,red.map(d=>d.k)),kr=mulberry((map.seed||1)*53+9),pool=[];"
  "for(let k=0;k<=top;k++)for(const r of map.layers[k].rooms)if(r.type!=='vault'&&r.type!=='hall'&&r.w>=2&&r.h>=2)pool.push([k,r]);"
  "if(pool.length){const pk=pool[Math.floor(kr()*pool.length)],r=pk[1];map.items.push({tpl:keyTpl,value:ITEMS[keyTpl].v,x:r.cx+0.6,z:r.cz-0.4,k:pk[0],id:'i'+map.items.length,room:r.id,rot:kr()*TAU});}}}\n"
  "  /* hazards: cracked floor tiles", 'key')
wr('p3.js', s)
print('patched')
