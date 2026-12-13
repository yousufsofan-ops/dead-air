# Swaps the hand-boxed ride-home house for the modelled asset models/home/house.glb. Scene source: tools/home_scene_{a,b}.js
import subprocess, sys, os, re
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
s = open('src/p7.js', encoding='utf-8').read()
new = open('tools/home_scene_a.js', encoding='utf-8').read() + open('tools/home_scene_b.js', encoding='utf-8').read()
i = s.index('function buildHomeScene(){'); j = s.index('  /* ---- van ---- */', i) + len('  /* ---- van ---- */\n')
s = s[:i] + new + s[j:]
a = "return {van,doors,hl,tail,tv:tvM,tvC,tvTex,hinge,cabHinge,pill,pillCap,wl,cols,lr};}"
if a in s: s = s.replace(a, "return {van,doors,hl,tail,tvC,tvTex,hinge,cabHinge,pill,pillCap,wl,cols,lr};}")
a = "return {van,doors,hl,tail,tvC,tvTex,hinge,cabHinge,pill,pillCap,wl,cols,lr};}"
if a in s: s = s.replace(a, "return {van,doors,hl,tail,tvC,tvTex,hinge,cabHinge,pill,pillCap,wl,cols,lr,sl};}")
a = "  const van=sc.van;\n  if(H.phase==='drive'){"
b2 = "  /* static shadow maps: redraw only while something that casts into that lamp is moving */{const door=Math.abs(H.fdoor-(H.fdPrev||0))>0.0015||H.phase==='walk'||H.t<0.2,cab=(H.cabOpen>0&&H.cabOpen<1)||H.t<0.2;H.fdPrev=H.fdoor;for(const l of sc.sl)if(l.userData.dyn==='cab'?cab:door)l.shadow.needsUpdate=true;}\n"
s = re.sub(r'  /\* static shadow maps:[^\n]*?\}\\n', '', s)
s = re.sub(r'  /\* static shadow maps:[^\n]*\n', '', s)
assert a in s; s = s.replace(a, b2 + a)
a = "{id:'clock',x:-3.8,z:-4.2,"
if a in s: s = s.replace(a, "{id:'clock',x:-4.9,z:-4.4,")
a = "{id:'bed',x:-3.9,z:-8.9,r:1.9,"
if a in s: s = s.replace(a, "{id:'bed',x:-4.4,z:-9.0,r:1.9,")
a = "{id:'phone',x:2.0,z:-4.0,"
if a in s: s = s.replace(a, "{id:'phone',x:0.05,z:-4.0,")
open('src/p7.js', 'w', encoding='utf-8').write(s)
p = open('src/p4.js', encoding='utf-8').read()
if "home:'home/house.glb'" not in p:
    a = "twin:'creatures/twin.glb'},"; assert a in p; p = p.replace(a, "twin:'creatures/twin.glb',home:'home/house.glb'},")
p = p.replace("'?v=11'", "'?v=12'"); open('src/p4.js', 'w', encoding='utf-8').write(p)
r = subprocess.run([sys.executable, 'build.py'], capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()); sys.exit(r.returncode)
