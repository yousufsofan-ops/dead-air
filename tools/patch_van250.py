# van v250: the recovery van is the rebuilt kit model nv_van + nv_door_l / nv_door_r (blender/da_scripts/kit_van.py).
# mkVan() builds it (falling back to vehicles/van.glb) for the three places a van appears: the site, the garage, the drive home.
# The drive home had its headlights on the back of the old model; with the new one they are at the front.
# Idempotent. Run from dead-air/:  python tools/patch_van250.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
def cut(s, a, z, new, tag):
    if new in s: return s
    assert s.count(a) == 1, (tag, s.count(a)); i = s.index(a); j = s.index(z, i) + len(z)
    return s[:i] + new + s[j:]

MK = r'''/* ---- van v250 ---- */
function mkVan(){const doors=[];let van;const nv=!!(Assets.g.kit&&Assets.g.kit.scene.getObjectByName('nv_van'));
  if(nv){van=Assets.clone('kit','nv_van');for(const [n,x,oy] of [['nv_door_l',-0.99,2.0],['nv_door_r',0.99,-2.0]]){const d=Assets.clone('kit',n);d.position.set(x,0,-2.93);d.userData.openY=oy;van.add(d);doors.push(d);}}
  else{van=Assets.clone('van','Van');for(const dn of ['Door_L','Door_R']){const dd=Assets.clone('van',dn),src=Assets.node('van',dn);dd.position.copy(src.position);const q=src.quaternion;let oy=2*Math.atan2(q.y,q.w);if(oy>Math.PI)oy-=2*Math.PI;if(oy<-Math.PI)oy+=2*Math.PI;dd.userData.openY=oy;dd.rotation.set(0,0,0);van.add(dd);doors.push(dd);}}
  return {van,doors,nv};}
'''
s = rd('p4.js')
s = rep(s, "function spawnObj(d){", MK + "function spawnObj(d){", 'mk')
s = cut(s, "const van=Assets.clone('van','Van');van.position.set(map.van.x,0,map.van.z);", "G.van=van;",
        "const vp=mkVan(),van=vp.van;van.position.set(map.van.x,0,map.van.z);van.scale.setScalar(1.35);sc.add(van);G.vanDoors=vp.doors;for(const dd of vp.doors)dd.rotation.y=vanLocked()?0:dd.userData.openY;G.van=van;", 'site')
s = rep(s, "?v=21", "?v=22", 'key')
wr('p4.js', s)
s = rd('p7.js')
s = cut(s, "const van=Assets.clone('van','Van');van.position.set(2,0,-2);", "dd.rotation.copy(src.rotation);van.add(dd);}",
        "const vp=mkVan(),van=vp.van;van.position.set(2,0,-2);van.rotation.y=-0.7;sc.add(van);for(const dd of vp.doors)dd.rotation.y=dd.userData.openY;", 'hub')
s = cut(s, "const van=Assets.clone('van','Van');van.scale.setScalar(1.35);const doors=[];", "van.add(dd);doors.push(dd);}",
        "const vp=mkVan(),van=vp.van,doors=vp.doors;van.scale.setScalar(1.35);", 'home')
s = rep(s, "sp.position.set(sx,0.9,-1.6);sp.target.position.set(sx*1.5,0,-14);", "sp.position.set(vp.nv?sx*1.6:sx,0.9,vp.nv?2.95:-1.6);sp.target.position.set(sx*1.5,0,vp.nv?14:-14);", 'hl')
s = rep(s, "tail.position.set(0,0.8,2.2);", "tail.position.set(0,0.8,vp.nv?-3.1:2.2);", 'tail')
wr('p7.js', s)
print('patched')
