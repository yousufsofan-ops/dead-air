# view-model v190: the first-person arm is the modelled kit piece 'vm_arm' (blender/da_scripts/kit_vm.py) instead of boxes and
# cylinders (kept as the fallback if the kit failed to load). Adds a click dip when the light is toggled, a lowered carry
# while sprinting and a slow breathing drift. Idempotent. Run from dead-air/:  python tools/patch_vm190.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
s = rd('p4.js')
s = rep(s, "    add(new THREE.BoxGeometry(0.09,0.1,0.15),glove,[0,0,0]);",
  "    const vn=Assets.g.kit&&Assets.g.kit.scene.getObjectByName('vm_arm');\n"
  "    if(vn){const o=vn.clone();o.position.set(0,0,0);o.rotation.set(0,0,0);o.traverse(m=>{if(m.isMesh&&m.material&&m.material.name==='kx_vm_fab_suit'){m.material=m.material.clone();m.material.userData={};m.material.color.setHex(COS.color[S.cos.color||0]);propDetail(m.material);}});vm.add(o);}else{\n"
  "    add(new THREE.BoxGeometry(0.09,0.1,0.15),glove,[0,0,0]);", 'open')
s = rep(s, "    const lensM=new THREE.MeshBasicMaterial({color:0xfff2c8});add(new THREE.CircleGeometry(0.04,14),lensM,[0,0.005,-0.231],[0,Math.PI,0]);G.vmLens=lensM;",
  "    }const lensM=new THREE.MeshBasicMaterial({color:0xfff2c8});add(new THREE.CircleGeometry(vn?0.032:0.04,18),lensM,[0,0.005,vn?-0.2418:-0.231],[0,Math.PI,0]);G.vmLens=lensM;", 'lens')
s = rep(s, "G.vm.rotation.set(0.06+(P.swayY||0)*1.5,-0.18-(P.swayX||0)*2,0.12-(P.swayX||0)*2);",
  "G.vm.rotation.set(0.06+(P.swayY||0)*1.5,-0.18-(P.swayX||0)*2,0.12-(P.swayX||0)*2);"
  "/* v190: click dip, sprint carry, breathing */if(P.flash!==G.vmFl){if(G.vmFl!==undefined)P.vmClick=1;G.vmFl=P.flash;}P.vmClick=(P.vmClick||0)*Math.exp(-10*dt);P.vmSpr=lerp(P.vmSpr||0,(P.sprint&&il>0&&P.stamina>0.02)?1:0,1-Math.exp(-7*dt));"
  "{const ck=P.vmClick,sp=P.vmSpr,br=Math.sin(G.t*1.6);G.vm.position.y-=0.014*ck+0.035*sp-0.0025*br;G.vm.position.x-=0.02*sp;G.vm.rotation.x-=0.11*ck+0.14*sp;G.vm.rotation.z+=0.16*sp+0.006*br;}", 'motion')
s = rep(s, "?v=19", "?v=20", 'key')
wr('p4.js', s)
print('patched')
