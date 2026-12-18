# hub v230: the garage behind the contract board.
#  - floor and back wall use the real surfaces (they were the old 512px canvases stretched over 40 m)
#  - on wide screens the camera's centre moves into the free space right of the panel, so the van and crew are visible
#    instead of sitting behind the board
#  - the daily sandbox job says what it is (it read "NORMAL ... 0 cr")
# Idempotent. Needs patch_surf170. Run from dead-air/:  python tools/patch_hub230.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)
s = rd('p7.js')
s = rep(s, "const fl=new THREE.Mesh(new THREE.PlaneGeometry(40,40),new THREE.MeshStandardMaterial({map:mkTex('concrete','#20242a'),roughness:1}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;sc.add(fl);",
  "disposeSurf(G.wallTex);disposeSurf(G.floorTex);disposeSurf(G.ceilTex);G.ceilTex=null;const hft=G.floorTex=mkFloorTex('concrete',0x2a2e33,312),hwt=G.wallTex=mkWallTex('block',0x4a5258,312);"
  "const hsm=t=>new THREE.MeshStandardMaterial({map:t.map,normalMap:t.normalMap,roughnessMap:t.roughnessMap,roughness:1,metalness:0});"
  "const hfm=hsm(hft);enhanceSurf(hfm,{su:FLOOR_S,sv:FLOOR_S,dep:hft.dep});const fl=new THREE.Mesh(new THREE.PlaneGeometry(40,40),hfm);fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;sc.add(fl);", 'floor')
s = rep(s, "const wall=new THREE.Mesh(new THREE.BoxGeometry(30,5,0.4),new THREE.MeshStandardMaterial({map:mkTex('panel','#3a4046'),roughness:0.9}));wall.position.set(0,2.5,-9);sc.add(wall);",
  "const hwm=hsm(hwt);enhanceSurf(hwm,{wall:true,su:2*WALL_H,sv:WALL_H,dep:hwt.dep});const wall=new THREE.Mesh(new THREE.BoxGeometry(34,WALL_H,0.4),hwm);wall.position.set(0,WALL_H/2,-9);wall.receiveShadow=true;sc.add(wall);"
  "{const up=new THREE.Mesh(new THREE.BoxGeometry(34,5-WALL_H,0.5),new THREE.MeshStandardMaterial({color:0x15181b,roughness:0.95}));up.position.set(0,WALL_H+(5-WALL_H)/2,-9);sc.add(up);const bm=new THREE.Mesh(new THREE.BoxGeometry(34,0.18,0.62),new THREE.MeshStandardMaterial({color:0x2a2622,roughness:0.6,metalness:0.6}));bm.position.set(0,WALL_H+0.02,-9);sc.add(bm);"
  "const wb=Assets.clone('props','workbench');wb.position.set(10.8,0,-8.2);sc.add(wb);}", 'wall')
s = rep(s, "G.cam.position.lerp(new THREE.Vector3(Math.sin(h.t*0.08)*1.5,2.2,6.5),1-Math.exp(-1.2*dt));G.cam.lookAt(0.5,1.2,-2);}",
  "G.cam.position.lerp(new THREE.Vector3(Math.sin(h.t*0.08)*1.5,2.2,6.5),1-Math.exp(-1.2*dt));G.cam.lookAt(0.5,1.2,-2);}"
  "/* v230: on a wide screen, centre the garage in the space right of the panel */{const pn=$('hubPane').firstElementChild,rr=hubPane!=='locker'&&pn?pn.getBoundingClientRect():null,free=rr?innerWidth-rr.right:0,sh=free>260?Math.round(rr.right+free/2-innerWidth/2):0;if(sh>0)G.cam.setViewOffset(innerWidth+2*sh,innerHeight,0,0,innerWidth,innerHeight);else camUnshift();}", 'shift')
s = rep(s, "function titleTick(dt){const h=G.hub;", "function camUnshift(){if(G.cam&&G.cam.view&&G.cam.view.enabled){G.cam.clearViewOffset();G.cam.aspect=innerWidth/innerHeight;G.cam.updateProjectionMatrix();}}\nfunction titleTick(dt){camUnshift();const h=G.hub;", 'title')
s = rep(s, "function buildHomeScene(){clearScene();", "function buildHomeScene(){camUnshift();clearScene();", 'home')
s = rep(s, "'<span>'+d.n+(c.daily?' · daily':'')+(loc.zero?' · final':'')+'</span></div></div><div class=\"py\">'+fmt(c.pay)+' cr</div></div>';}",
  "'<span>'+(c.mode==='sandbox'?'Sandbox · no timer':d.n+(c.daily?' · daily':'')+(loc.zero?' · final':''))+'</span></div></div><div class=\"py\">'+(c.mode==='sandbox'?'practice':fmt(c.pay)+' cr')+'</div></div>';}", 'row')
s = rep(s, "<span class=\"eyebrow\">Contract pay</span><b class=\"amb\">'+fmt(c.pay)+' cr</b></div>'", "<span class=\"eyebrow\">Contract pay</span><b class=\"amb\">'+(c.mode==='sandbox'?'None · practice':fmt(c.pay)+' cr')+'</b></div>'", 'card')
wr('p7.js', s)
s = rd('p4.js')
s = rep(s, "function buildWorld(map){\n  clearScene();", "function buildWorld(map){\n  camUnshift();clearScene();", 'world')
wr('p4.js', s)
print('patched')
