# lights v300: stop the shader recompiles.
# three.js builds every shader for an exact number of lights. The game changed that number all the time: each site has a
# different count of vending, gas, wire and signal lights, a thrown flare added one, a crewmate joining or leaving added
# or removed a spotlight. Every change recompiled every shader (about 0.3 s each on Direct3D, some 60 of them), which is
# the long stalls at the start of a job and whenever something new came into view.
#  - xLight(): those lights are now plain records; eight real lights, always present, are lent each frame to the
#    nearest ones on the floors being drawn.
#  - crewmates' torches come from three spotlights that always exist.
#  - compiled shaders are pinned, so going garage -> site -> home -> site never throws one away.
#  - outside #debug the compile-status checks are off, so the driver can build shaders in parallel.
# Idempotent. Needs patch_perf260 and patch_fall290. Run from dead-air/:  python tools/patch_lights300.py && python build.py
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rd(n): return io.open(os.path.join(ROOT, 'src', n), encoding='utf-8').read()
def wr(n, s): io.open(os.path.join(ROOT, 'src', n), 'w', encoding='utf-8', newline='').write(s)
def rep(s, a, b, tag):
    if b in s: return s
    assert s.count(a) == 1, (tag, s.count(a))
    return s.replace(a, b)

s = rd('p4.js')
if 'function xLight(' not in s: s = rep(s, "function spawnObj(d){const o={", "/* ---- lights v300: a light that is only a record; cullFloors lends it one of the eight real ones ---- */\nfunction xLight(c,i,d,dec,k){const l=new THREE.PointLight(c,i,d,dec);l.userData.k=k;(G.vl||(G.vl=[])).push(l);return l;}\nfunction spawnObj(d){const o={", 'fn')
s = rep(s, "camUnshift();clearScene();const sc=G.scene,pal=map.loc.pal;",
        "camUnshift();clearScene();const sc=G.scene,pal=map.loc.pal;G.vl=[];G.xl=[];for(let i=0;i<8;i++){const l=new THREE.PointLight(0xffffff,0,1,2);sc.add(l);G.xl.push(l);}G.avSpots=[];for(let i=0;i<3;i++){const sp=new THREE.SpotLight(0xfff0d0,0,20,0.45,0.5,1.4);sp.userData.free=true;sc.add(sp);sc.add(sp.target);G.avSpots.push(sp);}", 'pool')
s = rep(s, "const gl=new THREE.PointLight(0x8fc04a,0.45,Math.max(w,d),2);gl.position.set(r.cx,y+1.2,r.cz);grp.add(gl);", "const gl=xLight(0x8fc04a,0.45,Math.max(w,d),2,k);gl.position.set(r.cx,y+1.2,r.cz);", 'gas')
s = rep(s, "const li=new THREE.PointLight(0x9fd0ff,0,4,2);li.position.set(0.15,WALL_H-1.6,0);g.add(li);const sp=glowSprite(0xbfe4ff,0.9,0.9);sp.position.copy(li.position);",
        "const li=xLight(0x9fd0ff,0,4,2,k);li.position.set(wr.x+0.15,y+WALL_H-1.6,wr.z);const sp=glowSprite(0xbfe4ff,0.9,0.9);sp.position.set(0.15,WALL_H-1.6,0);", 'wire')
s = rep(s, "const vl=new THREE.PointLight(0x5fd3c4,0.5,5,2);vl.position.set(p.x,y+1.6,p.z);grp.add(vl);", "const vl=xLight(0x5fd3c4,0.5,5,2,k);vl.position.set(p.x,y+1.6,p.z);", 'vend')
s = rep(s, "const lamp=new THREE.PointLight(0xff3020,1.2,7,2);lamp.position.set(r.cx+1.2,y+1.2,r.cz);map.layers[k].grp.add(lamp);", "const lamp=xLight(0xff3020,1.2,7,2,k);lamp.position.set(r.cx+1.2,y+1.2,r.cz);", 'signal')
s = rep(s, "o.mesh.add(new THREE.PointLight(0xff4020,2,9,2));", "o.fxL=xLight(0xff4020,2,9,2,null);o.fxL.position.copy(o.p);", 'flare')
s = rep(s, "function removeObj(o){if(!o)return;", "function removeObj(o){if(!o)return;if(o.fxL){G.vl=G.vl.filter(l=>l!==o.fxL);o.fxL=null;}", 'rmflare')
s = rep(s, "ren.shadowMap.enabled=S.set.gfx>=2;", "ren.shadowMap.enabled=S.set.gfx>=2;ren.debug.checkShaderErrors=/debug/.test(location.hash);", 'check')
wr('p4.js', s)

s = rd('p5.js')
s = rep(s, "const fl=new THREE.SpotLight(0xfff0d0,0,20,0.45,0.5,1.4);r.root.add(fl);fl.position.set(-0.29,1.3,-0.2);const tg=new THREE.Object3D();tg.position.set(-0.2,1.1,-6);r.root.add(tg);fl.target=tg;",
        "/* v300: the torch is one of three spotlights that always exist; the rig only carries where it sits and points */const fs=new THREE.Object3D();fs.position.set(-0.29,1.3,-0.2);r.root.add(fs);const tg=new THREE.Object3D();tg.position.set(-0.2,1.1,-6);r.root.add(tg);const fl=(G.avSpots||[]).find(q=>q.userData.free)||new THREE.SpotLight(0xfff0d0,0,20,0.45,0.5,1.4);fl.userData.free=false;fl.userData.sock=fs;fl.userData.tgt=tg;", 'avspot')
s = rep(s, "a.fl.intensity=a.flash?1.8:0;", "a.fl.intensity=a.flash&&a.rig.root.visible?1.8:0;if(a.fl.parent){a.fl.userData.sock.getWorldPosition(a.fl.position);a.fl.userData.tgt.getWorldPosition(a.fl.target.position);}", 'avtick')
s = rep(s, "function removeAvatar(id){const a=G.avatars[id];if(!a)return;", "function removeAvatar(id){const a=G.avatars[id];if(!a)return;if(a.fl){a.fl.intensity=0;a.fl.userData.free=true;}", 'avfree')
wr('p5.js', s)

s = rd('p7.js')
s = rep(s, "const l=f.mesh.children.find(c=>c.isPointLight);if(l)l.intensity=1.5+Math.random()*1.2;", "const l=f.fxL;if(l){l.intensity=1.5+Math.random()*1.2;l.position.copy(f.p);l.position.y+=0.15;}", 'flaretick')
s = rep(s, "  const sl=G.shadowLamp;if(sl&&sl.castShadow){",
        "  /* lend the eight real lights to the nearest records on the floors being drawn */{const xl=G.xl,c=[];if(xl&&xl.length&&xl[0].parent===G.scene){for(const l of G.vl){if(l.intensity<=0)continue;const k=l.userData.k;if(k!=null&&!(m._warm<4||vis[k]))continue;c.push([l.position.distanceTo(_cfV)-l.distance,l]);}c.sort((a,b)=>a[0]-b[0]);for(let i=0;i<xl.length;i++){const r=xl[i],q=c[i]&&c[i][1];if(q){r.color.copy(q.color);r.intensity=q.intensity;r.distance=q.distance;r.decay=q.decay;r.position.copy(q.position);}else r.intensity=0;}}}\n"
        "  const sl=G.shadowLamp;if(sl&&sl.castShadow){", 'lend')
s = rep(s, "function renderFrame(){if(G.state==='play')cullFloors();", "let _pinN=0;\nfunction renderFrame(){/* keep every compiled shader for the whole session */if((++_pinN&63)===1)for(const p of G.ren.info.programs)if(!p._pin){p._pin=1;p.usedTimes++;}if(G.state==='play')cullFloors();", 'pin')
wr('p7.js', s)
# the flashlight: one for the whole session. A new one was hung on the camera at every job and the old ones never
# removed, so each job added another 2048 px shadow pass and another light to every shader.
s = rd('p4.js')
s = rep(s, "function xLight(c,i,d,dec,k){", "function ensureFlash(){if(!G.flash){const fl=new THREE.SpotLight(0xfff2d8,0,26,0.45,0.65,1.6);fl.shadow.bias=-0.002;fl.position.set(0.18,-0.12,0.1);fl.target.position.set(0.05,-0.15,-4);G.cam.add(fl);G.cam.add(fl.target);G.flash=fl;}const fl=G.flash,sz=S.set.gfx>=3?2048:1024;if(fl.shadow.mapSize.x!==sz){fl.shadow.mapSize.set(sz,sz);if(fl.shadow.map){fl.shadow.map.dispose();fl.shadow.map=null;}}return fl;}\nfunction xLight(c,i,d,dec,k){", 'ensure')
s = rep(s, "const fl=new THREE.SpotLight(0xfff2d8,0,26,0.45,0.65,1.6);fl.castShadow=S.set.gfx>=2;fl.shadow.mapSize.set(S.set.gfx>=3?2048:1024,S.set.gfx>=3?2048:1024);fl.shadow.bias=-0.002;fl.position.set(0.18,-0.12,0.1);fl.target.position.set(0.05,-0.15,-4);G.cam.add(fl);G.cam.add(fl.target);sc.add(G.cam);G.flash=fl;",
        "const fl=ensureFlash();fl.castShadow=S.set.gfx>=2;sc.add(G.cam);", 'useflash')
wr('p4.js', s)
s = rd('p7.js')
s = rep(s, "function buildHubScene(){clearScene();", "function buildHubScene(){clearScene();{const f=ensureFlash();f.castShadow=false;f.intensity=0;}", 'hubflash')
s = rep(s, "function buildHomeScene(){camUnshift();clearScene();", "function buildHomeScene(){camUnshift();clearScene();{const f=ensureFlash();f.castShadow=false;f.intensity=0;}", 'homeflash')
wr('p7.js', s)
print('patched')
